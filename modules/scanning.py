"""NMAP / SCANNING — subprocess nmap integration with XML parsing and JSON persistence."""

from __future__ import annotations

import datetime as dt
import json
import xml.etree.ElementTree as ET

import click

from chaos_control import ui, utils

PROFILES = {
    "stealth": ["-sS", "-Pn", "-T2", "--top-ports", "100"],
    "quick": ["-sT", "-Pn", "-T4", "-F"],
    "full": ["-sS", "-Pn", "-T4", "-p-"],
    "udp": ["-sU", "-Pn", "-T4", "--top-ports", "100"],
    "vuln": ["-sV", "-Pn", "-T4", "--script", "vuln"],
    "sv": ["-sV", "-sC", "-Pn", "-T4", "--top-ports", "1000"],
}

PROFILE_HELP = {
    "stealth": "SYN scan, slow timing, top 100 ports (needs root)",
    "quick": "Fast TCP connect scan, top 100 ports",
    "full": "All 65535 TCP ports",
    "udp": "UDP top 100 ports",
    "vuln": "Service version + NSE vuln scripts",
    "sv": "Service/version + default scripts",
}


def _parse_nmap_xml(xml_text: str) -> dict:
    root = ET.fromstring(xml_text)
    result: dict = {"scanner": root.attrib.get("scanner"), "args": root.attrib.get("args"), "hosts": []}
    for host in root.findall("host"):
        entry: dict = {"addresses": [], "hostnames": [], "ports": [], "os_matches": [], "scripts": []}
        for addr in host.findall("address"):
            entry["addresses"].append({"addr": addr.attrib.get("addr"), "type": addr.attrib.get("addrtype")})
        for hn in host.findall("hostnames/hostname"):
            entry["hostnames"].append(hn.attrib.get("name"))
        status = host.find("status")
        if status is not None:
            entry["status"] = status.attrib.get("state")
        for port in host.findall("ports/port"):
            p: dict = {
                "port": int(port.attrib.get("portid", "0")),
                "protocol": port.attrib.get("protocol"),
                "state": None,
                "service": None,
                "product": None,
                "version": None,
                "extrainfo": None,
                "scripts": [],
            }
            state = port.find("state")
            if state is not None:
                p["state"] = state.attrib.get("state")
            svc = port.find("service")
            if svc is not None:
                p["service"] = svc.attrib.get("name")
                p["product"] = svc.attrib.get("product")
                p["version"] = svc.attrib.get("version")
                p["extrainfo"] = svc.attrib.get("extrainfo")
                for scr in svc.findall("script"):
                    p["scripts"].append({"id": scr.attrib.get("id"), "output": scr.attrib.get("output", "")})
            entry["ports"].append(p)
        for osm in host.findall("os/osmatch"):
            entry["os_matches"].append({"name": osm.attrib.get("name"), "accuracy": osm.attrib.get("accuracy")})
        for scr in host.findall("hostscript/script"):
            entry["scripts"].append({"id": scr.attrib.get("id"), "output": scr.attrib.get("output", "")})
        result["hosts"].append(entry)
    return result


def _build_cmd(target: str, profile: str, ports: str | None, top: int | None, extra: list[str], root: bool) -> list[str]:
    flags = list(PROFILES.get(profile, PROFILES["quick"]))
    if not root:
        flags = ["-sT" if f == "-sS" else f for f in flags]
    if ports:
        flags = [f for f in flags if f not in ("-F", "--top-ports")]
        flags += ["-p", ports]
    if top:
        flags = [f for f in flags if f != "--top-ports"]
        flags += ["--top-ports", str(top)]
    flags += extra
    return ["nmap", *flags, "-oX", "-", target]


def _run_scan(target: str, profile: str, ports: str | None, top: int | None, extra: list[str]) -> dict | None:
    nmap = utils.which("nmap")
    if not nmap:
        ui.warn("nmap is not installed. Install with: sudo apt install nmap")
        return None
    cmd = _build_cmd(target, profile, ports, top, extra, utils.is_root())
    utils.log(f"nmap cmd: {' '.join(cmd)}")
    ui.info(f"Running: {' '.join(cmd)}")
    res = utils.run_cmd(cmd, timeout=3600)
    if res is None:
        ui.err("Failed to launch nmap.")
        return None
    if isinstance(res, Exception):
        ui.err(f"nmap timed out: {res}")
        return None
    if res.returncode != 0:
        ui.warn(f"nmap exited with code {res.returncode}: {(res.stderr or '').strip()[:200]}")
    if not (res.stdout or "").strip():
        ui.err("nmap produced no XML output.")
        return None
    try:
        return _parse_nmap_xml(res.stdout)
    except ET.ParseError as exc:
        ui.err(f"XML parse error: {exc}")
        return None


def _display(data: dict, target: str) -> None:
    for host in data.get("hosts", []):
        addr = ", ".join(a["addr"] for a in host.get("addresses", []) if a.get("addr")) or target
        names = ", ".join(host.get("hostnames") or []) or "-"
        ui.kv_table(f"Host {addr}", {"Address": addr, "Hostnames": names, "Status": str(host.get("status", "-"))})
        rows = []
        for p in host.get("ports", []):
            if p.get("state") not in ("open", "open|filtered"):
                continue
            ver = " ".join(x for x in (p.get("product"), p.get("version"), p.get("extrainfo")) if x) or "-"
            scripts = "; ".join(f"{s['id']}: {s['output'][:80]}" for s in p.get("scripts", [])) or "-"
            rows.append([str(p["port"]), p.get("protocol") or "-", p.get("state") or "-", p.get("service") or "-", ver, scripts])
        if rows:
            ui.table(f"Open ports on {addr}", ["Port", "Proto", "State", "Service", "Version", "Scripts"], rows, color="green")
        else:
            ui.warn(f"No open ports found on {addr}.")
        for scr in host.get("scripts", []):
            ui.panel(f"Host script: {scr['id']}", scr["output"], color="magenta")
        if host.get("os_matches"):
            os_rows = [[m["name"], m["accuracy"]] for m in host["os_matches"]]
            ui.table("OS matches", ["OS", "Accuracy"], os_rows, color="yellow")


def _save(data: dict, target: str) -> str:
    utils.ensure_dirs()
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    fname = f"{utils.safe_filename(target)}_{stamp}.json"
    path = utils.SCAN_DIR / fname
    path.write_text(json.dumps({"target": target, "timestamp": stamp, "data": data}, indent=2), encoding="utf-8")
    return str(path)


@click.group("scan", help="NMAP scanning: stealth, quick, full, UDP, vuln, service detection.")
def scan() -> None:
    pass


@scan.command("run", help="Scan a target with an nmap profile.")
@click.argument("target")
@click.option("--profile", "-p", type=click.Choice(list(PROFILES.keys())), default="quick", show_default=True, help="Scan profile.")
@click.option("--ports", default=None, help="Custom port list (e.g. 22,80,443 or 1-1000).")
@click.option("--top", type=int, default=None, help="Override --top-ports count.")
@click.option("--extra", "-x", multiple=True, help="Extra nmap arguments (repeatable).")
@click.option("--save", is_flag=True, help="Save structured JSON to the scans directory.")
@click.option("--json", "as_json", is_flag=True, help="Print structured JSON to stdout.")
def scan_run(target: str, profile: str, ports: str | None, top: int | None, extra: tuple[str, ...], save: bool, as_json: bool) -> None:
    ui.step(f"Scanning [bold]{target}[/bold] with profile [bold]{profile}[/bold] — {PROFILE_HELP.get(profile, '')}")
    data = _run_scan(target, profile, ports, top, list(extra))
    if data is None:
        return
    if as_json:
        click.echo(json.dumps(data, indent=2))
    else:
        _display(data, target)
    if save:
        path = _save(data, target)
        ui.ok(f"Saved scan to {path}")
    utils.log(f"scan {target} profile={profile} hosts={len(data.get('hosts', []))}")


@scan.command("profiles", help="List available nmap profiles.")
def scan_profiles() -> None:
    rows = [[name, " ".join(PROFILES[name]), PROFILE_HELP.get(name, "")] for name in PROFILES]
    ui.table("NMAP profiles", ["Name", "Flags", "Description"], rows, color="cyan")


@scan.command("parse", help="Parse an nmap XML file into structured JSON.")
@click.argument("xmlfile", type=click.Path(exists=True))
@click.option("--save", is_flag=True, help="Save parsed JSON to the scans directory.")
def scan_parse(xmlfile: str, save: bool) -> None:
    try:
        xml_text = open(xmlfile, encoding="utf-8", errors="ignore").read()
        data = _parse_nmap_xml(xml_text)
    except Exception as exc:
        ui.err(f"Parse error: {exc}")
        return
    _display(data, xmlfile)
    if save:
        ui.ok(f"Saved: {_save(data, xmlfile)}")


def register(cli: click.Group) -> None:
    cli.add_command(scan)
