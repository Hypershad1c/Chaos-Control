"""Rich terminal UI helpers."""

from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.syntax import Syntax
from rich.markdown import Markdown
from rich import box

console = Console()

CYAN = "cyan"
GREEN = "green"
YELLOW = "yellow"
RED = "red"
MAGENTA = "magenta"
BLUE = "blue"
BOLD = "bold"


def banner() -> None:
    art = r"""
   ___ _  _   ___  ___  ___    ___ ___  _  _ ___
  / __| || | / _ \/ __|/ __|  / __/ _ \| \| |   \
 | (__|  _ | (_) \__ \ (_ | | (_| (_) | .` | |) |
  \___|_|_| \___/|___/\___|  \___\___/|_|\_|___/
"""
    console.print(f"[bold cyan]{art}[/bold cyan]")
    console.print("[bold white]chaos control[/bold white] [dim]— all-in-one red team toolkit[/dim]\n")


def info(msg: str) -> None:
    console.print(f"[cyan][*][/cyan] {msg}")


def ok(msg: str) -> None:
    console.print(f"[green][+][/green] {msg}")


def warn(msg: str) -> None:
    console.print(f"[yellow][!][/yellow] {msg}")


def err(msg: str) -> None:
    console.print(f"[red][-][/red] {msg}")


def step(msg: str) -> None:
    console.print(f"[bold magenta][>][/bold magenta] {msg}")


def panel(title: str, body: str, color: str = CYAN) -> None:
    console.print(Panel(body, title=title, border_style=color, box=box.ROUNDED))


def table(title: str, columns: list[str], rows: list[list[str]], color: str = CYAN) -> None:
    t = Table(title=title, border_style=color, box=box.SIMPLE_HEAVY, show_lines=False)
    for col in columns:
        t.add_column(col, style="bold white", overflow="fold")
    for row in rows:
        t.add_row(*[str(c) for c in row])
    console.print(t)


def make_table(title: str, columns: list[str], color: str = CYAN) -> Table:
    t = Table(title=title, border_style=color, box=box.SIMPLE_HEAVY)
    for col in columns:
        t.add_column(col, style="bold white", overflow="fold")
    return t


def progress(text: str):
    return Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TimeElapsedColumn(),
        console=console,
    )


def syntax(text: str, lang: str = "bash") -> None:
    console.print(Syntax(text, lang, theme="monokai", line_numbers=False, word_wrap=True))


def kv_table(title: str, data: dict[str, str], color: str = CYAN) -> None:
    t = make_table(title, ["Field", "Value"], color)
    for k, v in data.items():
        t.add_row(str(k), str(v))
    console.print(t)
