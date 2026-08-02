# HOW TO PLAY FASTTRACK v4.0

## Start the game

```bash
cd ~/fasttrack
python3 fasttrack.py
```

## What is this?

You are a penetration tester. Each "machine" is a target computer with
vulnerabilities. Your job is to find them, exploit them, and capture flags.

It works like the real OSCP/HTB exam but in a safe, simulated environment.

## Step by step

### 1. Start a machine

```
fasttrack> play
```

This starts the current machine. You begin in the RECON phase.

### 2. Follow the kill chain

Every machine has 6 phases. You MUST complete them in order:

```
RECON -> ENUM -> VULN_ASSESS -> EXPLOIT -> PRIVESC -> REPORT
```

Each phase has checkpoints (objectives). Complete all checkpoints to finish
the phase and move to the next one.

### 3. Use the right tools

Inside a phase, you have a shell prompt like:

```
[Pitstop:recon] ft$
```

Type commands like you would on a real pentest:

```
[Pitstop:recon] ft$ nmap -sC -sV 10.10.10.1
```

### 4. Get help when stuck

| Command | What it does |
|---------|--------------|
| `hints` | Get the next hint for your current objective |
| `status` | See all checkpoints and which ones you completed |
| `kōan` | Get a contemplative message |
| `exit` | Leave the current phase (progress is saved) |

### 5. Document your work

After each phase, add notes to your notebook:

```
[Pitstop:exploit] ft$ notebook add "Found SQLi in login form"
```

At the end, generate a report:

```
[Pitstop:report] ft$ notebook add "Full attack path documented"
```

### 6. Check your progress

Back at the main menu:

```
fasttrack> status
fasttrack> flags
fasttrack> machines
```

## Important tips

- **Read the phase briefing** when you enter a new phase. It tells you what
  to do.
- **Run the right commands** for each phase. The game tracks what you run.
- **Don't skip phases**. The game enforces the correct order.
- **Use hints** if you're stuck. There's no shame in learning.
- **Document everything**. Real pentesters document their findings.

## The phases explained

| Phase | What to do | Tools to use |
|-------|-----------|--------------|
| RECON | Scan for open ports and services | nmap |
| ENUM | Find hidden directories and files | gobuster, curl |
| VULN_ASSESS | Identify vulnerabilities | curl, sqlmap |
| EXPLOIT | Gain access and get user flag | curl, ssh, sqlmap |
| PRIVESC | Escalate to root and get root flag | find, cat, backup |
| REPORT | Document everything in notebook | notebook add |

## Example playthrough (Pitstop)

```
[Pitstop:recon] ft$ nmap -sC -sV 10.10.10.1
  -> Phase complete! +50 points

[Pitstop:enum] ft$ gobuster dir -u http://10.10.10.1 -w /usr/share/wordlists/dirb/common.txt
  -> Found /admin, /backup

[Pitstop:enum] ft$ cat /backup/config.ini
  -> Found credentials: admin:admin123
  -> Phase complete! +100 points

[Pitstop:vuln_assess] ft$ sqlmap -u 'http://10.10.10.1/admin/login' --data 'user=admin&pass=test' --dump
  -> Found SQL injection
  -> Phase complete! +50 points

[Pitstop:exploit] ft$ ssh admin@10.10.10.1
[Pitstop:exploit] ft$ cat /home/admin/user.txt
  -> FLAG{d3f4ult_c0d3s_ar3_d34dly}
  -> Phase complete! +100 points

[Pitstop:privesc] ft$ find / -perm -4000
  -> Found /usr/bin/backup

[Pitstop:privesc] ft$ /usr/bin/backup -f /root/root.txt
  -> FLAG{su1d_b1n4ry_g0t_r00t}
  -> Phase complete! +100 points

[Pitstop:report] ft$ notebook add "Full attack path documented"
  -> Phase complete! +50 points
  -> Machine conquered!
```

## Common mistakes

1. **Running commands outside the right phase** - Commands run in whatever
   phase you're currently in. Make sure you're in the right phase.

2. **Not reading the briefing** - Each phase tells you what to do. Read it.

3. **Skipping documentation** - The REPORT phase requires notebook entries.

4. **Using wrong command syntax** - Use the exact syntax shown in hints.
