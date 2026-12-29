"""CLOUDFLARE TUNNEL — expose localhost ports via cloudflared trycloudflare quick tunnels."""

from __future__ import annotations

import json
import os
import re
import signal
import subprocess
import time

import click
import requests

from chaos_control import config, ui, utils

URL_RE = re.compile(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com")
STATE_FILE = utils.STATE_DIR / "tunnels.json"


def _load_state() -> dict:
    try:
        if STATE_FILE.exists():
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {}


def _save_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def _pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except Exception:
        return False


def _find_cloudflared() -> str | None:
    configured = config.get("tunnel", "cloudflared_path", "cloudflared")
    path = utils.which(configured) if configured and "/" not in configured else (configured if os.path.exists(configured or "") else None)
    if path:
        return path
    for candidate in ("cloudflared",):
        p = utils.which(candidate)
        if p:
            return p
    local = utils.DATA_DIR / "bin" / "cloudflared"
    if local.exists() and os.access(local, os.X_OK):
        return str(local)
    return None


def _install_cloudflared() -> str | None:
    ui.info("cloudflared not found — downloading Linux amd64 binary...")
    bin_dir = utils.DATA_DIR / "bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    dest = bin_dir / "cloudflared"
    url = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64"
    try:
        resp = requests.get(url, timeout=120, allow_redirects=True, stream=True)
        if resp.status_code != 200:
            ui.err(f"Download failed (HTTP {resp.status_code})")
            return None
        with open(dest, "wb") as fh:
            for chunk in resp.iter_content(chunk_size=65536):
                if chunk:
                    fh.write(chunk)
        os.chmod(dest, 0o755)
        ui.ok(f"cloudflared installed to {dest}")
        return str(dest)
    except Exception as exc:
        ui.err(f"Could not install cloudflared: {exc}")
        return None


def start_tunnel(port: int, wait: int = 40) -> dict | None:
    exe = _find_cloudflared()
    if not exe:
        exe = _install_cloudflared()
    if not exe:
        ui.warn("cloudflared unavailable — tunnel not started.")
        return None
    utils.ensure_dirs()
    log_path = utils.LOG_DIR / f"cloudflared_{port}.log"
    cmd = [exe, "tunnel", "--no-autoupdate", "--url", f"http://localhost:{port}"]
    utils.log(f"tunnel cmd: {' '.join(cmd)}")
    try:
        log_fh = open(log_path, "ab")
        proc = subprocess.Popen(cmd, stdout=log_fh, stderr=subprocess.STDOUT, start_new_session=True)
    except Exception as exc:
        ui.err(f"Failed to start cloudflared: {exc}")
        return None
    url = None
    deadline = time.time() + wait
    while time.time() < deadline:
        try:
            text = log_path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            text = ""
        match = URL_RE.search(text)
        if match:
            url = match.group(0)
            break
        if proc.poll() is not None:
            break
        time.sleep(0.5)
    if not url:
        ui.warn(f"Tunnel started (pid {proc.pid}) but no URL captured yet; check {log_path}")
        url = ""
    state = _load_state()
    state[str(port)] = {"pid": proc.pid, "port": port, "url": url, "log": str(log_path), "started": time.time()}
    _save_state(state)
    return state[str(port)]


@click.group("tunnel", help="Cloudflare Tunnel port forwarding (cloudflared quick tunnels).")
def tunnel() -> None:
    pass


@tunnel.command("start", help="Expose http://localhost:<port> via a trycloudflare.com URL.")
@click.option("--port", "-p", default=None, type=int, help="Local port to expose (default from config).")
def tunnel_start(port: int | None) -> None:
    port = port or int(config.get("phishing", "default_port", 8080))
    ui.step(f"Starting Cloudflare tunnel for localhost:[bold]{port}[/bold]")
    info = start_tunnel(port)
    if not info:
        return
    if info["url"]:
        ui.ok(f"Tunnel is live: {info['url']} -> http://localhost:{port}")
        ui.info(f"PID {info['pid']} | log: {info['log']}")
    else:
        ui.warn(f"PID {info['pid']} | log: {info['log']}")


@tunnel.command("stop", help="Stop a running tunnel (by port, or all).")
@click.option("--port", "-p", default=None, type=int, help="Port of tunnel to stop (default: all).")
def tunnel_stop(port: int | None) -> None:
    state = _load_state()
    if not state:
        ui.warn("No active tunnels.")
        return
    keys = [str(port)] if port is not None else list(state.keys())
    for key in keys:
        info = state.get(key)
        if not info:
            continue
        pid = info.get("pid")
        try:
            os.kill(pid, signal.SIGTERM)
            ui.ok(f"Stopped tunnel on port {key} (pid {pid})")
        except Exception as exc:
            ui.warn(f"Could not stop pid {pid}: {exc}")
        state.pop(key, None)
    _save_state(state)


@tunnel.command("ls", help="List active tunnels.")
def tunnel_ls() -> None:
    state = _load_state()
    rows = []
    for key, info in state.items():
        alive = _pid_alive(info.get("pid", 0))
        if not alive:
            continue
        rows.append([key, str(info.get("pid")), info.get("url") or "(pending)", str(info.get("log"))])
    if rows:
        ui.table("Active tunnels", ["Port", "PID", "URL", "Log"], rows, color="cyan")
    else:
        ui.warn("No active tunnels.")


def register(cli: click.Group) -> None:
    cli.add_command(tunnel)
