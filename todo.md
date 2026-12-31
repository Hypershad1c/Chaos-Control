# CHAOS-CONTROL TODO / ROADMAP

## NEW ATTACK MODULES TO IMPLEMENT

### 1. Android Exploitation Module
- [ ] ADB exploitation - Connect, install APKs, execute commands via ADB
- [ ] Frida integration - Runtime instrumentation, hook detection bypass
- [ ] Drozer modules - Attack surface analysis, content provider exploitation
- [ ] APK analysis - Static analysis, manifest parsing, certificate extraction
- [ ] Reverse shell payloads - msfvenom Android payloads, Metasploit integration
- [ ] Root detection bypass - Magisk detection, root hiding techniques

### 2. OSINT Module (Enhance existing recon)
- [ ] Social media enumeration - LinkedIn, Twitter, GitHub employee enumeration
- [ ] Email harvesting - Hunter.io, Clearbit, HaveIBeenPwned integration
- [ ] Document metadata extraction - PDF, Office docs from target domains
- [ ] Breach data lookup - DeHashed, IntelX, BreachDirectory APIs
- [ ] Infrastructure mapping - SSL certs, subdomain takeover detection
- [ ] Employee enumeration - LinkedIn Sales Navigator, RocketReach alternatives

### 3. Botnet Attack Module
- [ ] C2 framework enhancements - Extend existing c2_server.py & bot.py
- [ ] Multi-protocol C2 - HTTP, HTTPS, DNS, WebSocket, Telegram
- [ ] Agent deployment - Linux/Windows/macOS payload generation
- [ ] Lateral movement - SMB, SSH, WinRM, WMI execution
- [ ] Persistence mechanisms - systemd, cron, registry, scheduled tasks
- [ ] DDoS attack types - UDP/TCP/SYN/HTTP/SLOWLORIS/DNS amplification (partial exists)
- [ ] Botnet management UI - Dashboard for monitoring/controlling bots

### 4. Ransomware Attack Module (SIMULATION/EDUCATIONAL ONLY)
- [ ] File encryption simulation - AES-256 + RSA hybrid encryption demo
- [ ] Key management - Key generation, escrow, recovery simulation
- [ ] Target selection - File type filtering, directory traversal controls
- [ ] Ransom note generation - Customizable templates
- [ ] Decryption tool generation - Educational recovery demonstration
- [ ] Detection evasion - Process hollowing, API unhooking (educational)
- [ ] SAFETY: Strict sandbox, dry-run mode, no actual file destruction

### 5. Worm Attack Module (EXISTS - wormattack.py)
- [ ] Enhance propagation - Network share spreading, USB autorun simulation
- [ ] Exploit integration - EternalBlue, SMBGhost, PrintNightmare modules
- [ ] Polymorphic code - Code mutation on each replication
- [ ] C2 callback - Worm reports to central controller
- [ ] Kill switch - Domain-based killswitch like WannaCry

### 6. RAT (Remote Access Trojan) Module
- [ ] Multi-platform agent - Windows (primary), Linux, macOS
- [ ] Command & Control - Extend existing C2 with RAT-specific commands
- [ ] Capabilities:
  - [ ] File manager (upload/download/execute)
  - [ ] Process manager (list/kill/inject)
  - [ ] Keylogger / clipboard monitor
  - [ ] Screen capture / webcam / microphone
  - [ ] Registry manipulation (Windows)
  - [ ] Shell / command execution
  - [ ] Persistence installation
  - [ ] Privilege escalation helpers
- [ ] Obfuscation - String encryption, control flow flattening
- [ ] Anti-analysis - VM detection, debugger detection, sandbox evasion
- [ ] Communication - HTTPS, DNS tunneling, domain fronting



## 🎯 ADDITIONAL ATTACK MODULES TO CONSIDER

### 7. Active Directory / Kerberos Attacks
- [ ] **Kerberoasting** - Request SPN tickets, crack offline (impacket, Rubeus)
- [ ] **AS-REP Roasting** - Identify AS-REP roastable accounts, crack hashes
- [ ] **Golden/Silver Ticket** - Forge TGT/TGS tickets with krbtgt/service hashes
- [ ] **DCSync** - Domain controller replication for credential dumping
- [ ] **BloodHound Integration** - Graph-based AD attack path analysis
- [ ] **GPO Abuse** - Group Policy Object modification for persistence/lateral movement
- [ ] **Certificate Abuse** - ESC1-ESC15, NTLM relay to AD CS, PetitPotam
- [ ] **Delegation Attacks** - Unconstrained/Constrained/Resource-based constrained

### 8. Cloud Exploitation (AWS/Azure/GCP)
- [ ] **Cloud Enumeration** - IAM users/roles/policies, S3 buckets, EC2, Lambda, RDS
- [ ] **IAM Privilege Escalation** - Policy analysis, permission boundary bypass
- [ ] **Metadata Service SSRF** - IMDSv1/v2 exploitation for instance credentials
- [ ] **Container Escape** - Docker/K8s breakout, CVE-2024-21626, runc exploits
- [ ] **Serverless Exploitation** - Lambda layer injection, event injection
- [ ] **Storage Misconfig** - Public S3/Blob/Bucket enumeration, data exfiltration
- [ ] **CI/CD Pipeline Attacks** - GitHub Actions, GitLab CI, Azure DevOps abuse

### 9. Wireless & Bluetooth Attacks
- [ ] **WiFi Cracking** - WPA2/WPA3 handshake capture, PMKID attack, dictionary/rule-based
- [ ] **Evil Twin / Rogue AP** - Hostapd-mana, captive portal credential harvesting
- [ ] **WPS Pixie Dust** - Offline WPS PIN recovery (Reaver, Pixiewps)
- [ ] **Bluetooth LE** - GATT enumeration, pairing bypass, beacon tracking
- [ ] **RF Analysis** - SDR integration (HackRF, RTL-SMR), signal identification

### 10. Supply Chain & Dependency Attacks
- [ ] **Dependency Confusion** - Private package namespace squatting
- [ ] **Typosquatting Detection** - Similar package name enumeration
- [ ] **CI/CD Poisoning** - Malicious workflow injection, artifact poisoning
- [ ] **SBOM Analysis** - Software Bill of Materials vulnerability scanning
- [ ] **Git History Secrets** - TruffleHog, Gitleaks integration for repo scanning

### 11. Post-Exploitation Toolkit
- [ ] **Credential Dumping** - LSASS (comsvcs.dll, procdump), SAM, DPAPI, Chrome/Firefox
- [ ] **Token Manipulation** - Token theft, make token, token impersonation
- [ ] **Lateral Movement** - SMB (psexec, wmiexec, smbexec), SSH, WinRM, RDP
- [ ] **Persistence** - Registry run keys, scheduled tasks, services, WMI, COM
- [ ] **Defense Evasion** - AMSI bypass, ETW patching, PPID spoofing, syscalls

### 12. Hardware / Physical Access
- [ ] **BadUSB / Rubber Ducky** - Payload generation, encoding, deployment
- [ ] **RFID/NFC** - Card cloning, UID emulation, encryption downgrade
- [ ] **UART/JTAG** - Firmware extraction, bootloader unlock, debug access
- [ ] **iButton / 1-Wire** - Dallas key emulation, temperature sensor abuse



### 13. Rootkit / Kernel-Level Persistence
- [ ] **Userland Rootkit** - LD_PRELOAD hooking, function interposition, API hooking (Windows: IAT/EAT/DLL proxy)
- [ ] **Kernel Rootkit (Linux)** - LKM development, syscall table hooking, ftrace/kprobes, kernel module hiding
- [ ] **Kernel Rootkit (Windows)** - Driver development (WDM/KMDF), SSDT hooking, DKOM, Direct Kernel Object Manipulation
- [ ] **Bootkit / Firmware** - MBR/VBR infection, UEFI bootkit, SPI flash persistence, Option ROM
- [ ] **Memory-Only Rootkit** - Reflective DLL injection, process hollowing, thread execution hijacking
- [ ] **eBPF Rootkit** - eBPF programs for stealth tracing, socket filtering, kernel function hooking
- [ ] **Hypervisor Rootkit** - Virtualization-based rootkit (Blue Pill), VT-x/AMD-V, SMM rootkit
- [ ] **Rootkit Detection Evasion** - Anti-debug, anti-VM, timing checks, hardware breakpoint detection
- [ ] **Covert Channels** - ICMP/DNS/HTTP tunneling, steganography, timing channels, hardware covert channels

## CORE IMPROVEMENTS

### UI/UX Fixes
- [ ] Interactive menu improvements - Better navigation, search, favorites
- [ ] Color theme consistency - Fix mixed color schemes (cyan/red/green)
- [ ] Progress indicators - Spinners for long-running operations
- [ ] Better error messages - Actionable suggestions, not stack traces
- [ ] Help system - Context-sensitive help, command examples
- [ ] Output formatting - Consistent tables, JSON/CSV export options
- [ ] Banner animation - Fix flickering, smooth transitions

### Root/Privilege Handling
- [ ] Mandatory root check at startup - Exit with clear message if not root
- [ ] SET integration as root - Ensure SET commands run with sudo
- [ ] Capability detection - Check CAP_NET_RAW, CAP_SYS_ADMIN per feature
- [ ] Graceful degradation - Disable root-only features with warnings, not crashes

### Configuration & Persistence
- [ ] Config validation - Schema validation for config.toml
- [ ] Profile system - Save/load scan profiles, attack configurations
- [ ] History/autocomplete - Command history, tab completion in interactive mode

## BUGS TO FIX (Priority Order)

### CRITICAL (Fix Immediately)
1. No root enforcement - cli.py, utils.py - Tool runs without root but many features require it
2. SET integration doesn't use sudo - set_integration.py - _run_set() launches SET binary directly without elevation
3. Duplicate slowloris function - bot.py - slowloris defined twice (lines ~95 and ~130)
4. Missing interactive_loop in cli.py - cli.py - References interactive_loop() at line 69 but defined at line 178
5. Import error risk - cli.py - interactive_loop uses cli before load_plugins() populates commands

### HIGH (Fix Soon)
6. Banner encoding issues - banner.py, ui.py - Shadow art uses corrupted Unicode (mojibake)
7. Inconsistent color constants - ui.py - CYAN = bright_red - misleading constant names
8. Hardcoded secrets - bot.py, c2_server.py - SECRET = bchange-this-signing-key - same hardcoded key
9. No input validation - Multiple - User inputs not validated/sanitized
10. Exception swallowing - Multiple - Broad except Exception without logging

### MEDIUM (Fix When Possible)
11. SSL verify=False - phishing.py, recon.py - verify=False disables cert validation
12. Temp file cleanup - set_integration.py - Creates temp files but doesn't clean up
13. Race condition - wormattack.py - count_copies() check then copy - TOCTOU race
14. Blocking Flask in thread - phishing.py - app.run() blocks; tunnel thread may not start properly
15. No requirements version pinning - requirements.txt - Unpinned deps can break on updates

### LOW (Nice to Have)
16. Dead code - ui.py - interactive_loop() and main() defined twice
17. Unused imports - Multiple - shlex imported but not used
18. Type hint inconsistencies - Multiple - Mix of str | None and Optional[str]
19. Missing docstrings - Multiple - Several public functions lack docstrings
20. Test coverage - Project - No unit/integration tests


