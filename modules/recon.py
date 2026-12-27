import questionary
import nmap
from core.utils import console, run_cmd

def menu():
    action = questionary.select(
        "Recon:",
        choices=["Nmap scan", "Whois", "Ping sweep", "Back"]
    ).ask()
    if action == "Nmap scan":
        nmap_scan()
    elif action == "Whois":
        target = questionary.text("Domain:").ask()
        run_cmd(["whois", target])
    elif action == "Ping sweep":
        target = questionary.text("Subnet (e.g. 192.168.1.0/24):").ask()
        run_cmd(["nmap", "-sn", target])
    # "Back" -> return

def nmap_scan():
    target = questionary.text("Target IP/host:").ask()
    if not target:
        return
    profile = questionary.select(
        "Profile:",
        choices=[
            "Quick (-T4 -F)",
            "Full (-A)",
            "Service/version (-sV)",
            "OS detect (-O)",
        ]
    ).ask()
    args = {
        "Quick (-T4 -F)": "-T4 -F",
        "Full (-A)": "-A",
        "Service/version (-sV)": "-sV",
        "OS detect (-O)": "-O",
    }[profile]
    console.print(f"[bold]Scanning {target} …[/bold]")
    run_cmd(["nmap"] + args.split() + [target])
