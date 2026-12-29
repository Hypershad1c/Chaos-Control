"""SET (Social-Engineer Toolkit) INTEGRATION — wrappers around common SET workflows."""

from __future__ import annotations

import os
import subprocess
import tempfile

import click

from chaos_control import ui, utils

WORKFLOWS = {
    "harvester": "Credential harvester attack",
    "mass-mailer": "Mass mailer attack",
    "clone": "Website clone attack",
    "qr": "QR code generator",
    "powershell": "PowerShell alphanumeric payload",
}


def _find_set() -> str | None:
    for candidate in ("setoolkit", "set", "/opt/set/setoolkit"):
        if candidate.startswith("/") and os.path.exists(candidate):
            return candidate
        path = utils.which(candidate)
        if path:
            return path
    return None


def _run_set(workflow: str, menu_sequence: list[str], timeout: int = 900) -> None:
    exe = _find_set()
    if not exe:
        ui.warn("SET (Social-Engineer Toolkit) not detected.")
        ui.info("Install it with: sudo apt install set")
        ui.info("Or clone: git clone https://github.com/trustedsec/social-engineer-toolkit")
        return
    ui.step(f"Launching SET workflow: [bold]{workflow}[/bold]")
    ui.info(f"Binary: {exe}")
    ui.info("Menu sequence: " + " -> ".join(menu_sequence))
    script = "\n".join(menu_sequence) + "\nexit\n"
    try:
        proc = subprocess.run([exe], input=script, text=True, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        ui.warn("SET timed out.")
        return
    except Exception as exc:
        ui.err(f"SET failed to launch: {exc}")
        return
    out = (proc.stdout or "") + "\n" + (proc.stderr or "")
    ui.panel(f"SET output — {workflow}", out.strip() or "(no output)", color="cyan")
    utils.log(f"SET workflow {workflow} exit={proc.returncode}")


@click.group("set", help="Social-Engineer Toolkit integration.")
def set_group() -> None:
    pass


@set_group.command("harvester", help="Launch SET credential harvester workflow.")
def set_harvester() -> None:
    _run_set("credential harvester", ["1", "2"])


@set_group.command("mass-mailer", help="Launch SET mass mailer workflow.")
def set_mass_mailer() -> None:
    _run_set("mass mailer", ["1", "1"])


@set_group.command("clone", help="Launch SET website clone workflow.")
def set_clone() -> None:
    _run_set("website clone", ["1", "1", "2"])


@set_group.command("qr", help="Launch SET QR code generator workflow.")
def set_qr() -> None:
    _run_set("QR code generator", ["1", "5"])


@set_group.command("powershell", help="Launch SET PowerShell alphanumeric payload workflow.")
def set_powershell() -> None:
    _run_set("powershell alphanumeric payload", ["1", "6"])


@set_group.command("list", help="List wrapped SET workflows.")
def set_list() -> None:
    rows = [[name, desc] for name, desc in WORKFLOWS.items()]
    ui.table("SET workflows", ["Workflow", "Description"], rows, color="cyan")
    exe = _find_set()
    if exe:
        ui.ok(f"SET detected at: {exe}")
    else:
        ui.warn("SET not detected. Install with: sudo apt install set")


def register(cli: click.Group) -> None:
    cli.add_command(set_group)
