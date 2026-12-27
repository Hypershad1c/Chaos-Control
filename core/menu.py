import questionary
from rich.console import Console
from core.banner import show_banner
from core.utils import console
from modules import recon, phishing, social_eng

MENU = {
    "Recon / Nmap":       recon.menu,
    "Phishing Toolkit":   phishing.menu,
    "Social Engineering": social_eng.menu,
    "Exit":               None,
}

def run_menu():
    show_banner()
    while True:
        choice = questionary.select(
            "Choose a module:",
            choices=list(MENU.keys()),
        ).ask()
        if choice is None or choice == "Exit":
            console.rule("[green]Goodbye[/green]")
            break
        try:
            MENU[choice]()
        except KeyboardInterrupt:
            console.print("\n[yellow]Back to main menu.[/yellow]")
        console.rule()
