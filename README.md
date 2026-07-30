# FASTTRACK v2.0 - Professional Cybersecurity Training Platform

Virtual Shell Environment with incremental puzzle mechanics.

## Quick Start

```bash
cd ~/fasttrack
python3 fasttrack.py
```

## Architecture

```
AbstractLevel (Base Class)
├── Level11  - Linux FS Navigation
├── Level12  - SUID/Permissions Escalation
├── Level21  - Crypto Decoding
├── Level22  - Caesar Brute Force
├── Level31  - HTTP Header Manipulation
└── Level32  - Command Injection

VirtualShell  - Command parser (pipes, redirects, complex args)
VirtualFS     - In-memory filesystem tree
GameState     - JSON persistence (progreso.json)
```

## Main Menu Commands

| Command | Description |
|---------|-------------|
| `play` | Enter level's Virtual Shell |
| `tracks` | View all tracks and levels |
| `status` | Check progress and points |
| `estudiar` | Study material for current level |
| `mirar` | Environmental hints |
| `select` | Choose a specific level |
| `inventario` | View captured flags |
| `guardar` | Save progress |
| `salir` | Exit game |

## Virtual Shell Commands (Inside `play`)

### Track 1 - Linux Pro
```
ls [-la] [path]          List directory
cat <file>               Read file
find [-name x] [-perm x]  Search files
grep <pattern>           Search file contents
head/tail [-n N] <file>  Read file lines
cd <path>                Change directory
pwd                      Print working dir
chmod <perm> <file>      Change permissions
whoami / id              User info
```

### Track 2 - Crypto Enigma
```
decode <text> <type>     Decode (base64|hex|rot13)
encode <text> <type>     Encode (base64|hex|rot13)
caesar <text> <shift> [decrypt]  Caesar cipher
bruteforce <text>        Try all 26 shifts
hash <text> [algo]       Hash (md5|sha1|sha256)
```

### Track 3 - Web Sandbox
```
curl <url> [-H k:v] [-b cookie]  HTTP request
ping <host>                       Ping host
submit FLAG{...}                  Submit flag
```

## Levels and Flags

| Level | Topic | Flag |
|-------|-------|------|
| 1.1 | Hidden file navigation | `FLAG{n4v1g4t1ng_th3_1nf0d1m3ns10n}` |
| 1.2 | SUID privilege escalation | `FLAG{p3rm1ss10ns_ar3_th3_k3y_t0_p0w3r}` |
| 2.1 | Base64/Hex/ROT13 decoding | `FLAG{d3c0d3_th3_s3cr3t_l4ngu4g3}` |
| 2.2 | Caesar cipher brute force | `FLAG{br34k_th3_c1ph3r_br1ck_by_br1ck}` |
| 3.1 | HTTP header/cookie bypass | `FLAG{h34d3rs_l13_th3_tr4uth}` |
| 3.2 | Command injection | `FLAG{1nj3ct1ng_th3_sh3ll_p1p3}` |

## Post-Exploitation Summary

Each flag capture triggers a learning summary with:
1. Vulnerability exploited
2. Mitigation (real-world defense)
3. Key concept mastered

## Requirements

- Python 3.6+
- Terminal with ANSI color support
# fasttrack
