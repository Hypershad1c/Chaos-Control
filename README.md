# chaos control

All-in-one Red Team / offensive-security toolkit for Linux (Kali, Ubuntu, Arch; x86_64).
Command name: `chaos-ctl` (short alias: `cc`).

> Use chaos control only against systems you own or have written authorization to test.
> Unauthorized scanning, phishing or exploitation is illegal in most jurisdictions.

## Install

```bash
cd chaos-control
./install.sh
```

`install.sh` installs the Python dependencies, creates the config and data directories,
and symlinks `chaos-ctl` and `cc` into `/usr/local/bin`.

Manual run without installing:

```bash
python3 chaos-ctl --help
```

## Usage

```bash
cc --version
cc --check                          # verify python packages and system tools
cc --help                           # list all modules

cc recon --help
cc recon domain example.com --subdomains
cc recon dns example.com
cc recon whois example.com

cc scanning --help
cc scanning host 127.0.0.1 --profile quick

cc set --help
cc set workflow harvester --url http://127.0.0.1

cc phishing --help
cc phishing serve --template generic --port 8080
cc phishing creds

cc tunnel --help
cc tunnel start --port 8080
cc tunnel list

cc smoke                            # run every module once against localhost
```

## Layout

```
chaos-control/
├── chaos-ctl              executable entry point
├── install.sh             installer + symlinks
├── requirements.txt       python dependencies
├── chaos_control/         core package (cli, config, ui, utils)
└── modules/               plugin modules, auto-loaded by the CLI
```

Config: `~/.config/chaoscontrol/config.toml` (API keys are stored here — keep it private).
Data, logs and loot: `~/.local/share/chaoscontrol/`.

## Modules

- recon — subdomain enumeration, DNS, WHOIS, ASN, tech fingerprinting
- scanning — nmap profiles (stealth, quick, full, udp, vuln, sv)
- set_integration — Social-Engineer Toolkit workflows
- phishing — clone pages, capture credentials, Flask listener
- tunnel — Cloudflare quick tunnels exposed to localhost services
- payload — msfvenom payload generation, AV-evasion options, listeners
- worms — self-replicating payloads, botnet and rootkit helpers

## License

For authorized security testing only. See LICENSE.
