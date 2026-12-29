"""RECON — subdomain enumeration, WHOIS/DNS/ASN, tech fingerprinting, Shodan/Censys."""

from __future__ import annotations

import concurrent.futures
import json
import re
import socket
from typing import Any

import click
import requests

from chaos_control import config, ui, utils

DEFAULT_SUBDOMAINS = [
    "www", "mail", "webmail", "smtp", "pop", "imap", "ns1", "ns2", "ns3", "dns",
    "dev", "staging", "stage", "test", "testing", "qa", "uat", "beta", "demo",
    "api", "api-dev", "api-staging", "app", "apps", "portal", "admin", "administrator",
    "login", "auth", "sso", "vpn", "remote", "blog", "shop", "store", "cdn", "static",
    "assets", "media", "img", "images", "docs", "doc", "wiki", "support", "help",
    "status", "monitor", "metrics", "grafana", "kibana", "jenkins", "git", "gitlab",
    "github", "ci", "build", "deploy", "internal", "intranet", "corp", "office",
    "m", "mobile", "wap", "ftp", "files", "download", "uploads", "db", "database",
    "mysql", "redis", "mongo", "elastic", "search", "proxy", "gateway", "gw",
    "mx", "mx1", "mx2", "smtp1", "smtp2", "autodiscover", "autoconfig", "owa",
    "lync", "meet", "chat", "forum", "community", "news", "events", "secure",
    "cloud", "k8s", "kubernetes", "docker", "registry", "vault", "consul",
]

FINGERPRINT_HEADERS = {
    "Server": None,
    "X-Powered-By": None,
    "X-Generator": None,
    "X-AspNet-Version": None,
    "X-AspNetMvc-Version": None,
    "X-Drupal-Cache": "Drupal",
    "X-Drupal-Dynamic-Cache": "Drupal",
    "X-WordPress-Cache": "WordPress",
    "Via": "Proxy/CDN",
    "X-Cache": "CDN/Cache",
    "X-Amz-Cf-Id": "Amazon CloudFront",
    "CF-Ray": "Cloudflare",
    "X-Varnish": "Varnish",
    "X-Served-By": "Fastly/CDN",
    "X-Rack-Cache": "Rack",
    "X-Mod-Pagespeed": "mod_pagespeed",
    "X-Page-Speed": "mod_pagespeed",
}

FINGERPRINT_BODY = [
    (r"wp-content|wp-includes|wordpress", "WordPress"),
    (r"drupal\.js|Drupal\.settings|sites/default/files", "Drupal"),
    (r"joomla|/media/jui/|com_content", "Joomla"),
    (r"magento|Mage\.|/static/frontend/", "Magento"),
    (r"shopify", "Shopify"),
    (r"wix\.com|wixstatic", "Wix"),
    (r"react(-dom)?\.(production|development)?\.min\.js|__REACT_DEVTOOLS", "React"),
    (r"vue(\.min)?\.js|__VUE__|v-cloak", "Vue.js"),
    (r"angular(\.min)?\.js|ng-app|ng-version", "Angular"),
    (r"jquery(\.min)?\.js", "jQuery"),
    (r"bootstrap(\.min)?\.(css|js)", "Bootstrap"),
    (r"tailwind", "Tailwind CSS"),
    (r"next\.js|__NEXT_DATA__|/_next/static", "Next.js"),
    (r"nuxt|__NUXT__", "Nuxt"),
    (r"laravel|csrf-token", "Laravel"),
    (r"django|csrftoken", "Django"),
    (r"flask|werkzeug", "Flask/Werkzeug"),
    (r"express|connect\.sid", "Express"),
    (r"php", "PHP"),
    (r"asp\.net|__VIEWSTATE|__EVENTVALIDATION", "ASP.NET"),
    (r"struts|struts2", "Struts"),
    (r"tomcat|jsessionid", "Tomcat"),
    (r"cloudflare|cf-", "Cloudflare"),
    (r"google-analytics|gtag\(|googletagmanager", "Google Analytics"),
    (r"sentry", "Sentry"),
    (r"stripe\.js", "Stripe"),
]

HEADER_TECH = {
    "nginx": "Nginx",
    "apache": "Apache",
    "iis": "Microsoft IIS",
    "microsoft-iis": "Microsoft IIS",
    "caddy": "Caddy",
    "lighttpd": "Lighttpd",
    "gunicorn": "Gunicorn",
    "uvicorn": "Uvicorn",
    "werkzeug": "Werkzeug",
    "cloudflare": "Cloudflare",
    "php": "PHP",
    "asp.net": "ASP.NET",
    "tomcat": "Tomcat",
    "jetty": "Jetty",
    "express": "Express",
    "node": "Node.js",
    "openresty": "OpenResty",
    "litespeed": "LiteSpeed",
    "squid": "Squid",
}


def _resolve(host: str) -> list[str]:
    try:
        infos = socket.getaddrinfo(host, None)
        ips = sorted({i[4][0] for i in infos if i[4] and i[4][0]})
        return ips
    except Exception:
        return []


def _crt_sh(domain: str, timeout: int) -> list[str]:
    names: set[str] = set()
    url = f"https://crt.sh/?q=%25.{domain}&output=json"
    try:
        resp = requests.get(url, timeout=timeout, headers={"User-Agent": config.get("network", "user_agent")})
        if resp.status_code != 200:
            return []
        data = resp.json()
        for entry in data:
            value = entry.get("name_value", "") or ""
            for name in value.splitlines():
                name = name.strip().lower().lstrip("*.")
                if name.endswith(domain):
                    names.add(name)
    except Exception as exc:
        utils.log(f"crt.sh error: {exc}", "warning")
    return sorted(names)


def _brute(domain: str, wordlist: list[str], workers: int = 40) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}

    def check(sub: str):
        fqdn = f"{sub}.{domain}"
        ips = _resolve(fqdn)
        return fqdn, ips

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(check, w): w for w in wordlist}
        for fut in concurrent.futures.as_completed(futures):
            try:
                fqdn, ips = fut.result()
                if ips:
                    found[fqdn] = ips
            except Exception:
                continue
    return found


def _load_wordlist(path: str | None) -> list[str]:
    if path:
        try:
            with open(path, encoding="utf-8", errors="ignore") as fh:
                return [line.strip().split(".")[0] for line in fh if line.strip()]
        except Exception as exc:
            ui.warn(f"Could not read wordlist: {exc}")
    return DEFAULT_SUBDOMAINS


@click.group("recon", help="Reconnaissance: subdomains, DNS, WHOIS, ASN, fingerprinting, Shodan/Censys.")
def recon() -> None:
    pass


@recon.command("subdomains", help="Enumerate subdomains via crt.sh and DNS brute force.")
@click.argument("domain")
@click.option("--wordlist", "-w", default=None, help="Custom subdomain wordlist file.")
@click.option("--threads", "-t", default=40, show_default=True, help="DNS brute-force worker threads.")
@click.option("--no-brute", is_flag=True, help="Only query crt.sh, skip brute force.")
@click.option("--json", "as_json", is_flag=True, help="Output results as JSON.")
def recon_subdomains(domain: str, wordlist: str | None, threads: int, no_brute: bool, as_json: bool) -> None:
    domain = domain.strip().lower().strip(".")
    ui.step(f"Enumerating subdomains for [bold]{domain}[/bold]")
    timeout = int(config.get("network", "timeout", 10))
    crt_names = _crt_sh(domain, timeout)
    ui.info(f"crt.sh returned {len(crt_names)} candidate names")
    brute: dict[str, list[str]] = {}
    if not no_brute:
        words = _load_wordlist(wordlist)
        ui.info(f"DNS brute-forcing {len(words)} candidates...")
        brute = _brute(domain, words, workers=threads)
    results: dict[str, list[str]] = {}
    for name in crt_names:
        ips = _resolve(name)
        results[name] = ips
    for name, ips in brute.items():
        results.setdefault(name, ips)
    if as_json:
        click.echo(json.dumps(results, indent=2))
        return
    rows = [[name, ", ".join(ips) if ips else "(unresolved)"] for name, ips in sorted(results.items())]
    if rows:
        ui.table(f"Subdomains of {domain}", ["Hostname", "IP Addresses"], rows, color="cyan")
    else:
        ui.warn("No subdomains found.")
    utils.log(f"recon subdomains {domain}: {len(results)} results")


@recon.command("whois", help="WHOIS lookup for a domain.")
@click.argument("domain")
def recon_whois(domain: str) -> None:
    ui.step(f"WHOIS lookup for [bold]{domain}[/bold]")
    tool = utils.which("whois")
    if not tool:
        ui.warn("whois not installed. Install with: sudo apt install whois")
        return
    res = utils.run_cmd([tool, domain], timeout=30)
    if res is None or res.returncode != 0:
        ui.err(f"WHOIS failed: {getattr(res, 'stderr', 'unknown error')}")
        return
    ui.panel(f"WHOIS: {domain}", res.stdout or "(no data)", color="cyan")


@recon.command("dns", help="Enumerate DNS records (A, AAAA, MX, NS, TXT, CNAME, SOA).")
@click.argument("domain")
def recon_dns(domain: str) -> None:
    ui.step(f"DNS records for [bold]{domain}[/bold]")
    try:
        import dns.resolver  # type: ignore
    except Exception:
        ui.warn("dnspython not installed. pip install dnspython")
        return
    resolver = dns.resolver.Resolver()
    resolver.timeout = 3
    resolver.lifetime = 5
    rows: list[list[str]] = []
    for rtype in ("A", "AAAA", "MX", "NS", "TXT", "CNAME", "SOA"):
        try:
            answers = resolver.resolve(domain, rtype)
            for ans in answers:
                rows.append([rtype, ans.to_text()])
        except Exception:
            continue
    if rows:
        ui.table(f"DNS records: {domain}", ["Type", "Value"], rows, color="cyan")
    else:
        ui.warn("No DNS records found.")


@recon.command("rdns", help="Reverse DNS lookup for an IP address.")
@click.argument("ip")
def recon_rdns(ip: str) -> None:
    ui.step(f"Reverse DNS for [bold]{ip}[/bold]")
    try:
        import dns.resolver  # type: ignore
        import dns.reversename  # type: ignore
        rev = dns.reversename.from_address(ip)
        answers = dns.resolver.resolve(rev, "PTR", lifetime=5)
        for ans in answers:
            ui.ok(f"{ip} -> {ans.to_text()}")
        return
    except Exception:
        pass
    try:
        host, aliases, ips = socket.gethostbyaddr(ip)
        ui.ok(f"{ip} -> {host} (aliases: {', '.join(aliases) or '-'}; ips: {', '.join(ips)})")
    except Exception:
        ui.warn(f"No PTR record for {ip}")


@recon.command("asn", help="ASN / network owner lookup for an IP or ASN (e.g. AS15169).")
@click.argument("target")
def recon_asn(target: str) -> None:
    ui.step(f"ASN lookup for [bold]{target}[/bold]")
    timeout = int(config.get("network", "timeout", 10))
    headers = {"User-Agent": config.get("network", "user_agent")}
    rows: list[list[str]] = []
    try:
        if target.upper().startswith("AS"):
            url = f"https://api.bgpview.io/asn/{target[2:]}"
            resp = requests.get(url, timeout=timeout, headers=headers)
            data = resp.json().get("data", {})
            rows.append(["ASN", str(data.get("asn", target))])
            rows.append(["Name", str(data.get("name", "-"))])
            rows.append(["Description", str(data.get("description", "-"))])
            rows.append(["Country", str(data.get("country_code", "-"))])
            rows.append(["Website", str(data.get("website", "-"))])
            for prefix in data.get("prefixes", [])[:50]:
                rows.append(["Prefix", f"{prefix.get('prefix')} ({prefix.get('name', '')})"])
        else:
            url = f"https://api.bgpview.io/ip/{target}"
            resp = requests.get(url, timeout=timeout, headers=headers)
            payload = resp.json()
            data = payload.get("data", {})
            for prefix in data.get("prefixes", []):
                asn = prefix.get("asn", {})
                rows.append(["Prefix", prefix.get("prefix", "-")])
                rows.append(["ASN", f"AS{asn.get('asn')} — {asn.get('name', '')} ({asn.get('country_code', '')})"])
                rows.append(["Description", asn.get("description", "-")])
            if not rows:
                ipinfo = requests.get(f"https://ipinfo.io/{target}/json", timeout=timeout, headers=headers).json()
                for k in ("ip", "org", "city", "region", "country", "hostname"):
                    if ipinfo.get(k):
                        rows.append([k, str(ipinfo[k])])
    except Exception as exc:
        ui.warn(f"ASN lookup failed: {exc}")
        return
    if rows:
        ui.table(f"ASN: {target}", ["Field", "Value"], rows, color="cyan")
    else:
        ui.warn("No ASN data found.")


@recon.command("fingerprint", help="HTTP tech fingerprinting (header/body heuristics).")
@click.argument("url")
def recon_fingerprint(url: str) -> None:
    if not url.startswith(("http://", "https://")):
        url = "http://" + url
    ui.step(f"Fingerprinting [bold]{url}[/bold]")
    timeout = int(config.get("network", "timeout", 10))
    headers = {"User-Agent": config.get("network", "user_agent")}
    try:
        resp = requests.get(url, timeout=timeout, headers=headers, allow_redirects=True, verify=False)
    except Exception as exc:
        ui.err(f"Request failed: {exc}")
        return
    detected: dict[str, list[str]] = {}
    for hname, hval in resp.headers.items():
        lname = hname.lower()
        lval = str(hval).lower()
        for key, tech in HEADER_TECH.items():
            if key in lname or key in lval:
                detected.setdefault(tech, []).append(f"header {hname}: {hval}")
        if hname in FINGERPRINT_HEADERS and FINGERPRINT_HEADERS[hname]:
            detected.setdefault(FINGERPRINT_HEADERS[hname], []).append(f"header {hname}: {hval}")
    body = resp.text or ""
    for pattern, tech in FINGERPRINT_BODY:
        if re.search(pattern, body, re.IGNORECASE):
            detected.setdefault(tech, []).append(f"body pattern: {pattern}")
    rows = [[tech, "; ".join(evidence[:3])] for tech, evidence in sorted(detected.items())]
    if rows:
        ui.table(f"Technologies: {url}", ["Technology", "Evidence"], rows, color="cyan")
    else:
        ui.warn("No technologies detected.")
    ui.kv_table(
        "HTTP response",
        {"Status": str(resp.status_code), "Server": resp.headers.get("Server", "-"), "Length": str(len(body)), "URL": resp.url},
    )


@recon.command("shodan", help="Shodan API query (requires key in config).")
@click.argument("query")
def recon_shodan(query: str) -> None:
    key = config.get("api", "shodan_key", "")
    if not key:
        ui.warn("Shodan API key not configured. Set [api] shodan_key in ~/.config/chaoscontrol/config.toml")
        return
    ui.step(f"Shodan query: [bold]{query}[/bold]")
    try:
        resp = requests.get("https://api.shodan.io/shodan/host/search", params={"key": key, "query": query}, timeout=20)
        data = resp.json()
    except Exception as exc:
        ui.err(f"Shodan request failed: {exc}")
        return
    if "error" in data:
        ui.err(f"Shodan error: {data['error']}")
        return
    rows = []
    for match in data.get("matches", [])[:50]:
        rows.append([
            match.get("ip_str", "-"),
            str(match.get("port", "-")),
            match.get("org", "-") or "-",
            match.get("product", "-") or "-",
            (match.get("data", "") or "")[:80],
        ])
    ui.table(f"Shodan: {query}", ["IP", "Port", "Org", "Product", "Banner"], rows, color="cyan")
    ui.info(f"Total results: {data.get('total', 0)}")


@recon.command("censys", help="Censys API query (requires id/secret in config).")
@click.argument("query")
def recon_censys(query: str) -> None:
    cid = config.get("api", "censys_id", "")
    secret = config.get("api", "censys_secret", "")
    if not cid or not secret:
        ui.warn("Censys API credentials not configured. Set [api] censys_id and censys_secret in config.toml")
        return
    ui.step(f"Censys query: [bold]{query}[/bold]")
    try:
        resp = requests.post(
            "https://search.censys.io/api/v2/hosts/search",
            auth=(cid, secret),
            json={"q": query, "per_page": 50},
            timeout=20,
        )
        data = resp.json()
    except Exception as exc:
        ui.err(f"Censys request failed: {exc}")
        return
    if resp.status_code != 200:
        ui.err(f"Censys error: {data}")
        return
    rows = []
    for hit in data.get("result", {}).get("hits", []):
        rows.append([
            hit.get("ip", "-"),
            ", ".join(str(p.get("port")) for p in hit.get("services", [])[:5]) or "-",
            str(hit.get("autonomous_system", {}).get("name", "-")),
            str(hit.get("location", {}).get("country", "-")),
        ])
    ui.table(f"Censys: {query}", ["IP", "Ports", "ASN Name", "Country"], rows, color="cyan")


def register(cli: click.Group) -> None:
    cli.add_command(recon)
