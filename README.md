# FASTTRACK v4.0 - Hacking Koans

Interactive pentesting trainer inspired by Ruby Koans. Each machine teaches the full HTB/OSCP kill chain through progressive, test-driven challenges with contemplative feedback.

## Installation

### Termux (Android)

```bash
# Option 1: Direct install (recommended)
pkg install git python
git clone https://github.com/mrivaslezama/fasttrack.git
cd fasttrack
chmod +x install.sh
./install.sh
fasttrack

# Option 2: With TUR repository
pkg install tur-repo
pkg install fasttrack
fasttrack
```

### Linux / macOS

```bash
git clone https://github.com/mrivaslezama/fasttrack.git
cd fasttrack
chmod +x install.sh
./install.sh
fasttrack
```

### pip install

```bash
git clone https://github.com/mrivaslezama/fasttrack.git
cd fasttrack
pip install .
fasttrack
```

## Why not `pkg install` from official Termux repos?

Termux's official package repository does not accept pentesting/security training tools. FastTrack is available through:
- **Termux User Repository (TUR)** - `pkg install tur-repo && pkg install fasttrack`
- **Direct install** - Clone and run `./install.sh`
- **pip** - `pip install .`

## Quick Start

```bash
cd ~/fasttrack
python3 fasttrack.py
```

## Architecture

```
fasttrack.py              Main controller (game loop, menus, persistence)
core/
  checkpoint.py           Checkpoint + PentestPhase ABC (ordered objectives)
  machine.py              Machine + AttackPath + MachineRegistry
  feedback.py             Koans-style contemplative messages
  artifacts.py            ArtifactNotebook + pentest report generation
  virtual_fs.py           In-memory filesystem with SUID/permission support
  virtual_shell.py        Plugin-based command system with tool simulators
tools/
  nmap_sim.py             Nmap port scanner simulator
  gobuster_sim.py         Directory brute-force simulator
  curl_sim.py             HTTP client simulator
  ssh_sim.py              SSH client simulator
  sqlmap_sim.py           SQL injection scanner simulator
machines/
  box_01_pitstop.py       Easy Linux - enumeration, default creds, SUID privesc
  box_02_cryptolab.py     Easy Crypto - hash cracking, encoding, password spray
  box_03_webshrine.py     Medium Web - SSRF, WebSocket RCE, PackageKit privesc
  box_04_shadowrealm.py   Medium Privesc - path traversal, Docker escape
```

## Main Menu Commands

| Command | Description |
|---------|-------------|
| `play [machine]` | Start current or named machine |
| `machines` | List all machines with difficulty and status |
| `select` | Choose a machine from the list |
| `status` | View progress, points, and conquered machines |
| `flags` | View captured flags |
| `report` | View pentest reports from conquered machines |
| `save` | Save progress to disk |
| `exit` | Exit game (auto-saves) |

## Machine Shell Commands (Inside `play`)

### Pentesting Tools
```
nmap [options] <target>       Port scan and service detection
gobuster dir [options]        Directory brute-forcing
curl [options] <url>          HTTP requests
ssh <user>@<host>             SSH connection
sqlmap [options]              SQL injection testing
```

### Built-in Commands
```
ls [-la] [path]               List directory
cat <file>                    Read file
find [-name x] [-perm x]      Search files (supports SUID: -perm -4000)
grep <pattern>                Search file contents
cd <path>                     Change directory
pwd                           Print working directory
whoami / id                   User information
```

### Game Commands
```
hints                         Get next progressive hint for current checkpoint
status                        View phase checkpoints and completion
koan                          Receive contemplative wisdom
notebook / nb                 View pentest notebook
notebook add <description>    Add entry to notebook
report                        Generate pentest report
exit                          Leave current phase
```

## Machines

| ID | Name | Difficulty | Key Techniques |
|----|------|------------|----------------|
| box_01 | Pitstop | Easy | Directory enum, default creds, SQLi, SUID backup |
| box_02 | CryptoLab | Easy | Hash cracking, encoding, password spray |
| box_03 | WebShrine | Medium | SSRF bypass, Marimo WebSocket RCE, PackageKit race |
| box_04 | ShadowRealm | Medium | Path traversal, /etc/shadow, Docker escape |

## Pentest Methodology

Each machine follows the OSCP/HTB kill chain:

1. **Recon** - Port scanning and service discovery
2. **Enum** - Directory enumeration, credential extraction
3. **Vuln Assessment** - Identify vulnerabilities and weaknesses
4. **Exploit** - Gain initial access and capture user flag
5. **Privesc** - Escalate to root and capture root flag
6. **Report** - Document findings in pentest notebook

## Koans-Style Learning

- Each checkpoint has 3 tiers of progressive hints
- Contemplative feedback celebrates completion
- The notebook system teaches documentation habits
- Reports follow professional pentest format

## Requirements

- Python 3.8+
- Terminal with ANSI color support
