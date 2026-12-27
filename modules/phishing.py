import os, http.server, socketserver
from pathlib import Path
import questionary
from core.utils import console

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"

def menu():
    action = questionary.select(
        "Phishing:",
        choices=["Serve local template", "List templates", "Back"]
    ).ask()
    if action == "Serve local template":
        serve_template()
    elif action == "List templates":
        list_templates()

def list_templates():
    TEMPLATES_DIR.mkdir(exist_ok=True)
    files = sorted(p.name for p in TEMPLATES_DIR.iterdir() if p.is_file())
    console.print(files or "[yellow]No templates yet – drop HTML files in templates/[/yellow]")

def serve_template():
    list_templates()
    name = questionary.text("Template filename (e.g. login.html):").ask()
    port = int(questionary.text("Port:", default="8080").ask())
    path = TEMPLATES_DIR / name
    if not path.exists():
        console.print(f"[red]Not found: {path}[/red]")
        return
    os.chdir(TEMPLATES_DIR)
    handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("", port), handler) as httpd:
        console.print(f"[green]Serving on http://0.0.0.0:{port}[/green]  (Ctrl+C to stop)")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            console.print("\n[yellow]Stopped.[/yellow]")
