"""Central command dispatcher and plugin loader for chaos control."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import click
import shlex

from chaos_control import __version__
from chaos_control import config, ui, utils

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODULES_DIR = PROJECT_ROOT / "modules"

REQUIRED_PY_PACKAGES = [
    ("click", "click"),
    ("rich", "rich"),
    ("requests", "requests"),
    ("aiohttp", "aiohttp"),
    ("flask", "flask"),
    ("lxml", "lxml"),
    ("dnspython", "dns"),
    ("pycryptodome", "Crypto"),
    ("cloudscraper", "cloudscraper"),
    ("paramiko", "paramiko"),
    ("python-nmap", "nmap"),
]

REQUIRED_TOOLS = [
    ("nmap", "nmap"),
    ("setoolkit", "set"),
    ("cloudflared", "cloudflared"),
    ("msfvenom", "msfvenom"),
    ("nc", "nc"),
    ("whois", "whois"),
    ("git", "git"),
    ("gcc", "gcc"),
    ("curl", "curl"),
]


def _pkg_available(modname: str) -> bool:
    try:
        return importlib.util.find_spec(modname) is not None
    except Exception:
        return False


def check_deps(show: bool = True) -> dict[str, bool]:
    """Verify installed dependencies. Returns mapping of name -> ok."""
    results: dict[str, bool] = {}
    rows: list[list[str]] = []
    for label, modname in REQUIRED_PY_PACKAGES:
        ok = _pkg_available(modname)
        results[label] = ok
        rows.append(["python", label, "OK" if ok else "MISSING", "-"])
    for label, binary in REQUIRED_TOOLS:
        path = utils.which(binary)
        ok = path is not None
        results[label] = ok
        rows.append(["tool", label, "OK" if ok else "MISSING", path or "-"])
    if show:
        ui.table("Dependency check", ["Type", "Name", "Status", "Path"], rows, color="cyan")
        missing = [k for k, v in results.items() if not v]
        if missing:
            ui.warn(f"Missing optional dependencies: {', '.join(missing)}")
            ui.info("Install python deps with: pip install -r requirements.txt")
            ui.info("Install system tools: sudo apt install nmap whois netcat-openbsd gcc curl")
        else:
            ui.ok("All dependencies present.")
    return results


@click.group(invoke_without_command=True)
@click.version_option(__version__, "-V", "--version", prog_name="chaos control")
@click.option("--check", is_flag=True, help="Verify installed dependencies.")
@click.pass_context
def cli(ctx: click.Context, check: bool) -> None:
    """chaos control — all-in-one Red Team / pentest toolkit."""
    if check:
        ui.banner()
        check_deps()
        ctx.exit()
    if ctx.invoked_subcommand is None:
       ctx.exit(interactive_loop()) 


def load_plugins() -> None:
    """Discover modules/*.py and register each plugin with the CLI."""
    if not MODULES_DIR.exists():
        return
    for path in sorted(MODULES_DIR.glob("*.py")):
        if path.name.startswith("_"):
            continue
        modname = f"cc_plugin_{path.stem}"
        spec = importlib.util.spec_from_file_location(modname, path)
        if spec is None or spec.loader is None:
            continue
        module = importlib.util.module_from_spec(spec)
        sys.modules[modname] = module
        try:
            spec.loader.exec_module(module)
            register = getattr(module, "register", None)
            if callable(register):
                register(cli)
        except Exception as exc:  # pragma: no cover
            ui.err(f"Failed to load plugin {path.name}: {exc}")


def main(argv: list[str] | None = None) -> int:
    utils.ensure_dirs()
    config.ensure_config()
    load_plugins()
    try:
        cli.main(args=argv, prog_name="chaos-ctl", standalone_mode=True)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 0
    except click.ClickException as exc:
        exc.show()
        return exc.exit_code
    except KeyboardInterrupt:
        ui.warn("Interrupted by user.")
        return 130
    return 0


def interactive_loop() -> int:
    ui.banner()
    click.echo(cli.get_help(click.Context(cli)))
    ui.info("Type a command, 'help', or 'exit'.")
    while True:
        try:
            raw = input("cc> ").strip()
        except (EOFError, KeyboardInterrupt):
            ui.warn("Bye.")
            return 0
        if not raw:
            continue
        if raw in ("exit", "quit", "q"):
            return 0
        if raw in ("help", "?"):
            raw = "--help"
        try:
            cli.main(args=shlex.split(raw), prog_name="cc", standalone_mode=False)
        except click.ClickException as exc:
            exc.show()
        except SystemExit:
            pass
        except Exception as exc:
            ui.err(str(exc))

if __name__ == "__main__":
    sys.exit(main())
