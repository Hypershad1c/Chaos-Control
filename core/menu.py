import questionary
from rich.console import Console
from modules import recon, phishing, social_eng

console = Console()

MENU = {
    "Recon / Nmap": recon.menu,
    "Phishing Toolkit": phishing.menu,
    "Social Engineering": social_eng.menu,
    "Exit": None,
}

def run_menu():
    console.rule("[bold red]CHAOS-CONTROL[/bold red]")
    while True:
        choice = questionary.select(
            "Choose a module:",
            choices=list(MENU.keys())
        ).ask()
        if choice is None or choice == "Exit":
            console.print("[green]Bye.[/green]")
            break
        MENU[choice]()
