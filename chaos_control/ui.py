"""Rich terminal UI helpers, CHAOS-CONTROL theme."""

from __future__ import annotations

import time
import shlex

from rich import box
from rich.align import Align
from rich.console import Console, Group
from rich.live import Live
from rich.panel import Panel
from rich.progress import BarColumn, Progress, SpinnerColumn, TextColumn, TimeElapsedColumn
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text



console = Console()

SHADOW = r"""
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣤⣤⣤⣤⣄⣀⣀⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⢻⣿⣿⣿⣿⣿⣿⣿⣷⣶⣤⣄⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠹⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣷⣤⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣀⡀⠀⠘⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣷⣤⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⣀⣤⣶⣾⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣦⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⣠⣶⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣷⣄⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⣠⣾⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣆⠀⠀⠀⠀⠀⠀⠀⠀
⠘⠛⠿⠿⢿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣆⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠉⠙⠻⢿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠿⠿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡄⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣙⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠏⠀⠀⠀⠀⠙⣿⣿⣿⣿⣿⣿⣿⣿⣿⣧⣤⣤⣤⣤⣀⡀
⠀⠀⠀⠀⠀⠀⠀⢀⣴⣾⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡏⠀⠀⠀⠀⠀⠀⢸⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡿⠁
⠀⠀⠀⠀⠀⠀⣰⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡇⠀⠀⠀⠀⠀⠀⢸⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡿⠋⠀⠀
⠀⠀⠀⠀⠀⣼⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣧⠀⠀⢸⣿⡇⠀⢸⣿⣿⣿⣿⣿⣿⣿⢿⣿⣿⠋⠀⠀⠀⠁
⠀⠀⠀⠀⣼⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⢡⢠⣍⣻⣄⠀⠀⠀⠀⠘⣿⣿⣿⣿⣿⠛⢡⣾⠟⠁⠀⠀⠀⠀⠀
⠀⠀⠀⢰⣿⣿⣿⣿⣿⠿⠟⠛⠋⠉⠉⠉⠉⠉⠉⠙⢿⣷⣌⠻⠿⣿⣶⣶⣤⣤⣝⣻⣿⡿⢃⠴⠋⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⣿⡿⠟⠋⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠛⠿⣿⣿⣿⣿⣿⣿⣿⣿⣥⣒⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠉⠙⠛⠛⠛⠋⠙⠻⠿⠿⠂⠀⠀⠀⠀⠀⠀⠀⠀⠀
"""




# Old names kept so existing calls still work
CYAN = "bright_red"  # main accent is now red
GREEN = "green"
YELLOW = "yellow"
RED = "red"
MAGENTA = "magenta"
BLUE = "blue"
BOLD = "bold"

FRAMES = ["bright_red", "red", "dark_red", "bright_red"]


def _banner_frame(color: str) -> Panel:
    content = Group(
        Align.center(Text(SHADOW, style=color)),
        Align.center(Text("CHAOS-CONTROL", style="bold bright_red")),
        Align.center(Text("ALL-IN-ONE CLI SECURITY TOOLKIT", style="dim white")),
    )
    return Panel(
        content,
        title="[bold red]☠ CHAOS-CONTROL ☠[/bold red]",
        subtitle="[dim red]WELCOME TO THE CHAOS[/dim red]",
        border_style=color,
        box=box.DOUBLE,
        padding=(1, 2),
    )


def banner() -> None:
    with Live(_banner_frame(FRAMES[0]), console=console, auto_refresh=False) as live:
        for i in range(12):
            live.update(_banner_frame(FRAMES[i % len(FRAMES)]), refresh=True)
            time.sleep(0.15)


def info(msg: str) -> None:
    console.print(f"[bright_red]☠[/bright_red] {msg}")


def ok(msg: str) -> None:
    console.print(f"[bold green]✔[/bold green] {msg}")


def warn(msg: str) -> None:
    console.print(f"[bold yellow]⚠[/bold yellow] {msg}")


def err(msg: str) -> None:
    console.print(f"[bold white on red] ✖ [/bold white on red] [red]{msg}[/red]")


def step(msg: str) -> None:
    console.print(f"[bold red]»[/bold red] [bold]{msg}[/bold]")


def panel(title: str, body: str, color: str = CYAN) -> None:
    console.print(
        Panel(
            body,
            title=f"[bold red]☠ {title} ☠[/bold red]",
            border_style=color,
            box=box.DOUBLE,
            padding=(1, 2),
        )
    )


def make_table(title: str, columns: list[str], color: str = CYAN) -> Table:
    t = Table(
        title=f"[bold red]☠ {title} ☠[/bold red]",
        border_style=color,
        header_style="bold bright_red",
        box=box.DOUBLE_EDGE,
    )
    for col in columns:
        t.add_column(col, style="white", overflow="fold")
    return t


def table(title: str, columns: list[str], rows: list[list[str]], color: str = CYAN) -> None:
    t = make_table(title, columns, color)
    for row in rows:
        t.add_row(*[str(c) for c in row])
    console.print(t)


def progress(text: str) -> Progress:
    return Progress(
        SpinnerColumn(style="bright_red"),
        TextColumn("[red]{task.description}"),
        BarColumn(style="dark_red", complete_style="bright_red", finished_style="red"),
        TimeElapsedColumn(),
        console=console,
    )


def syntax(text: str, lang: str = "bash") -> None:
    console.print(Syntax(text, lang, theme="monokai", line_numbers=False, word_wrap=True))


def kv_table(title: str, data: dict[str, str], color: str = CYAN) -> None:
    t = make_table(title, ["Field", "Value"], color)
    for k, v in data.items():
        t.add_row(str(k), str(v))
    console.print(t)




def interactive_loop() -> int:
    ui.banner()
    ui.info("Type a command (e.g. 'recon domain example.com --subdomains'), 'help', or 'exit'.")
    while True:
        try:
            raw = console.input("[bold red]cc>[/bold red] ").strip()
        except (EOFError, KeyboardInterrupt):
            ui.warn("Bye.")
            return 0
        if not raw:
            continue
        if raw in ("exit", "quit", "q"):
            return 0
        if raw in ("help", "?"):
            raw = "--help"

        args = shlex.split(raw)
        try:
            cli.main(args=args, prog_name="cc", standalone_mode=False)
        except click.ClickException as exc:
            exc.show()
        except SystemExit:
            pass  # click's internal exits (e.g. --help) shouldn't kill the loop
        except KeyboardInterrupt:
            ui.warn("Interrupted.")
        except Exception as exc:
            ui.err(str(exc))


def main(argv: list[str] | None = None) -> int:
    utils.ensure_dirs()
    config.ensure_config()
    load_plugins()

    if argv is None and len(sys.argv) == 1:
        return interactive_loop()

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