"""Shared utilities: paths, logging, root check, subprocess helpers."""

from __future__ import annotations

import datetime as _dt
import logging
import os
import shutil
import subprocess
import sys
from pathlib import Path

APP_NAME = "chaoscontrol"
HOME = Path.home()
DATA_DIR = HOME / ".local" / "share" / APP_NAME
LOG_DIR = DATA_DIR / "logs"
SCAN_DIR = DATA_DIR / "scans"
LOOT_DIR = DATA_DIR / "loot"
STATE_DIR = DATA_DIR / "state"
PAYLOAD_DIR = DATA_DIR / "payloads"
WORM_DIR = DATA_DIR / "worm"

_logger: logging.Logger | None = None


def ensure_dirs() -> None:
    for d in (LOG_DIR, SCAN_DIR, LOOT_DIR, STATE_DIR, PAYLOAD_DIR, WORM_DIR):
        d.mkdir(parents=True, exist_ok=True)


def get_logger(name: str = "chaos") -> logging.Logger:
    global _logger
    if _logger is not None:
        return _logger
    ensure_dirs()
    logfile = LOG_DIR / f"chaos-{_dt.datetime.now().strftime('%Y%m%d')}.log"
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    if not logger.handlers:
        fh = logging.FileHandler(logfile, encoding="utf-8")
        fh.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-7s | %(message)s"))
        logger.addHandler(fh)
    _logger = logger
    return logger


def log(msg: str, level: str = "info") -> None:
    logger = get_logger()
    getattr(logger, level if level in ("debug", "info", "warning", "error", "critical") else "info")(msg)


def is_root() -> bool:
    return os.geteuid() == 0


def sudo_check() -> bool:
    """Return True if running as root, otherwise print a friendly notice."""
    if is_root():
        return True
    return False


def require_root() -> bool:
    """Check for root; return True when elevated, else warn (never crash)."""
    from .ui import console
    if is_root():
        return True
    console.print("[yellow]![/yellow] Not running as root. Some features (SYN scans, raw sockets, system persistence) work best with [bold]sudo[/bold].")
    return False


def which(name: str) -> str | None:
    return shutil.which(name)


def run_cmd(cmd, timeout: int | None = 60, capture: bool = True, check: bool = False):
    """Run a subprocess, returning CompletedProcess or None on failure."""
    try:
        return subprocess.run(
            cmd,
            stdout=subprocess.PIPE if capture else None,
            stderr=subprocess.PIPE if capture else None,
            text=True,
            timeout=timeout,
            check=check,
        )
    except FileNotFoundError:
        return None
    except subprocess.TimeoutExpired as exc:
        return exc
    except Exception as exc:  # pragma: no cover
        log(f"run_cmd error: {exc}", "error")
        return None


def timestamp() -> str:
    return _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def safe_filename(name: str) -> str:
    return "".join(c if c.isalnum() or c in "-_." else "_" for c in name)


def expand_home(path: str | Path) -> Path:
    return Path(os.path.expanduser(str(path)))


def print_banner() -> None:
    from .ui import console
    banner = r"""
   ___ _  _   ___  ___  ___    ___ ___  _  _ ___
  / __| || | / _ \/ __|/ __|  / __/ _ \| \| |   \
 | (__|  _ | (_) \__ \ (_ | | (_| (_) | .` | |) |
  \___|_|_| \___/|___/\___|  \___\___/|_|\_|___/
"""
    console.print(f"[bold cyan]{banner}[/bold cyan]")
    console.print("[bold white]chaos control[/bold white] [dim]— all-in-one red team toolkit[/dim]\n")
