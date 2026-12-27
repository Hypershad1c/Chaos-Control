import questionary
import nmap
from core.utils import console, run_cmd

def menu():
    action = questionary.select(
        "Recon:",
        choices=[
            "Nmap scan",
            "Ping sweep (host discovery)",
            "Whois",
            "DNS lookup",
            "Port scan (naabu / netcat)",
            "Back",
        ],
    ).ask()

    if action == "Nmap scan":
        nmap_scan()
    elif action == "Ping sweep (host discovery)":
        target = questionary.text("Subnet (e.g. 192.168.1.0/24):").ask()
        if target:
            run_cmd(["nmap", "-sn", target])
    elif action == "Whois":
        target = questionary.text("Domain:").ask()
        if target:
            run_cmd(["whois", target])
    elif action == "DNS lookup":
        target = questionary.text("Host:").ask()
        if target:
            run_cmd(["nslookup", target])
    elif action == "Port scan (naabu / netcat)":
        target = questionary.text("Target host:").ask()
        ports = questionary.text("Ports (e.g. 1-1000):", default="1-1000").ask()
        if target:
            run_cmd(["nmap", "-p", ports, "-Pn", target])

def nmap_scan():
    target = questionary.text("Target IP/host:").ask()
    if not target:
        return

    profile = questionary.select(
        "Scan profile:",
        choices=[
            "Quick (-T4 -F)",
            "Full (-A)",
            "Service / version (-sV -sC)",
            "OS detection (-O, needs root)",
            "Stealth (-sS, needs root)",
            "UDP top ports (-sU --top-ports 50, needs root)",
        ],
    ).ask()

    args_map = {
        "Quick (-T4 -F)":                "-T4 -F",
        "Full (-A)":                     "-A",
        "Service / version (-sV -sC)":   "-sV -sC",
        "OS detection (-O, needs root)": "-O",
        "Stealth (-sS, needs root)":     "-sS",
        "UDP top ports (-sU --top-ports 50, needs root)": "-sU --top-ports 50",
    }
    args = args_map[profile].split()

    output_file = questionary.text(
        "Save output to (leave blank for none):",
        default=""
    ).ask()

    cmd = ["nmap"] + args + [target]
    if output_file:
        cmd += ["-oN", output_file]

    console.print(f"[bold]Scanning [green]{target}[/green] …[/bold]")
    run_cmd(cmd)
