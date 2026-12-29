"""Configuration handling for chaos control (TOML at ~/.config/chaoscontrol/config.toml)."""

from __future__ import annotations

import os
import tomllib
from pathlib import Path
from typing import Any

APP_NAME = "chaoscontrol"
HOME = Path.home()
CONFIG_DIR = HOME / ".config" / APP_NAME
CONFIG_FILE = CONFIG_DIR / "config.toml"

DEFAULT_CONFIG = """# chaos control configuration
[general]
theme = "cyber"
verbose = false

[api]
shodan_key = ""
censys_id = ""
censys_secret = ""

[network]
timeout = 10
user_agent = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"

[phishing]
default_port = 8080
csv_path = "~/.local/share/chaoscontrol/loot/creds.csv"

[tunnel]
cloudflared_path = "cloudflared"
"""

_cache: dict[str, Any] | None = None


def ensure_config() -> Path:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if not CONFIG_FILE.exists():
        CONFIG_FILE.write_text(DEFAULT_CONFIG, encoding="utf-8")
    return CONFIG_FILE


def _deep_merge(base: dict, override: dict) -> dict:
    out = dict(base)
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def load_config(force: bool = False) -> dict[str, Any]:
    global _cache
    if _cache is not None and not force:
        return _cache
    path = ensure_config()
    try:
        with path.open("rb") as fh:
            data = tomllib.load(fh)
    except Exception:
        data = {}
    _cache = _deep_merge(tomllib.loads(DEFAULT_CONFIG), data)
    return _cache


def get(section: str, key: str, default: Any = None) -> Any:
    cfg = load_config()
    return cfg.get(section, {}).get(key, default)


def set_value(section: str, key: str, value: Any) -> None:
    """Persist a single value back to config.toml (simple writer)."""
    cfg = load_config(force=True)
    cfg.setdefault(section, {})[key] = value
    lines: list[str] = ["# chaos control configuration"]
    for sec, vals in cfg.items():
        if not isinstance(vals, dict):
            continue
        lines.append(f"[{sec}]")
        for k, v in vals.items():
            if isinstance(v, bool):
                lines.append(f"{k} = {'true' if v else 'false'}")
            elif isinstance(v, (int, float)):
                lines.append(f"{k} = {v}")
            else:
                lines.append(f'{k} = "{str(v)}"')
        lines.append("")
    CONFIG_FILE.write_text("\n".join(lines), encoding="utf-8")
    global _cache
    _cache = None
