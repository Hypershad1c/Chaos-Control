from rich.console import Console
from rich.panel import Panel

console = Console()

def show_banner():
    banner = r"""
   ______ __                      ______            __             __
  / ____// /_   ____ _  ____  ___/ ____/___  ____  / /____  _____/ /
 / /    / __ \ / __ `/ / __ \/ ___/ /   / __ \/ __ \/ __/ _ \/ ___/ /
/ /___ / / / // /_/ / / /_/ (__  ) /___/ /_/ / / / / /_/  __/ /  / /
\____//_/ /_/ \__,_/ / .___/____/\____/\____/_/ /_/\__/\___/_/  /_/
                    /_/
    """
    console.print(Panel.fit(banner, title="[bold red]CHAOS-CONTROL[/bold red]",
                              subtitle="[dim]all-in-one CLI security toolkit[/dim]"))
