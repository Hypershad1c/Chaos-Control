import subprocess
from pathlib import Path
from rich.console import Console

console = Console()

def run_cmd(cmd, shell=False):
    """Run a shell command and stream output live."""
    pretty = cmd if shell else " ".join(cmd)
    console.print(f"[cyan]$ {pretty}[/cyan]")
    try:
        subprocess.run(cmd, shell=shell, check=False)
    except FileNotFoundError:
        console.print(f"[red]Command not found: {cmd[0] if not shell else cmd}[/red]")
    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted.[/yellow]")

def check_for_updates():
    """Check git repo for updates and pull if available."""
    git_dir = Path(__file__).resolve().parent.parent / ".git"
    if not git_dir.exists():
        return  # Not a git clone, skip update check

    console.print("[dim]Checking for updates from git...[/dim]")
    try:
        # Fetch remote changes without merging yet
        subprocess.run(["git", "fetch"], capture_output=True, text=True, check=True)
        
        # Check local vs remote status
        status = subprocess.run(
            ["git", "status", "-uno"], capture_output=True, text=True, check=True
        ).stdout

        if "Your branch is behind" in status:
            console.print("[yellow]New update found! Updating Chaos-Control...[/yellow]")
            subprocess.run(["git", "pull"], check=True)
            console.print("[green]Update complete! Please restart the tool if needed.[/green]")
            console.rule()
        else:
            console.print("[dim]Tool is up to date.[/dim]")
    except Exception as e:
        console.print(f"[dim red]Could not check for updates: {e}[/dim red]")
