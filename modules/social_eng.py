import questionary
from core.utils import console, run_cmd

def menu():
    action = questionary.select(
        "Social Engineering (SET-style):",
        choices=[
            "Launch SET (if installed)",
            "Email spoof helper (sendmail)",
            "Back"
        ]
    ).ask()
    if action == "Launch SET (if installed)":
        run_cmd(["setoolkit"])
    elif action == "Email spoof helper (sendmail)":
        email_spoof()

def email_spoof():
    to = questionary.text("To:").ask()
    frm = questionary.text("From (spoofed):", default="admin@example.com").ask()
    subject = questionary.text("Subject:").ask()
    body = questionary.text("Body:").ask()
    msg = f"From: {frm}\nTo: {to}\nSubject: {subject}\n\n{body}"
    # Simple sendmail use (Linux). For Windows, use smtplib instead.
    run_cmd(["sendmail", "-t"], shell=False)  # replace with piped input for real use
    console.print("[yellow]Note: wire your SMTP/pipe here for real sending.[/yellow]")
