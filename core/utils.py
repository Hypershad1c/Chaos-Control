import subprocess
from rich.console import Console

console = Console()

def run_cmd(cmd, shell=False):
    """Run a shell command and stream output."""
    console.print(f"[cyan]$ {' '.join(cmd) if isinstance(cmd, list) else cmd}[/cyan]")
    try:
        subprocess.run(cmd, shell=shell, check=False)
    except FileNotFoundError:
        console.print("[red]Command not found.[/red]")
