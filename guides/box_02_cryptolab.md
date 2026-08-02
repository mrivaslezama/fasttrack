# BOX 02: CRYPTOLAB - Walkthrough

Difficulty: EASY
Target: 10.10.10.2
Type: Linux + Crypto

## Overview

A box focused on hash cracking, encoding/decoding, and password spray attacks.
You'll extract hashes, crack them, and use the credentials to gain access.

## Phase 1: RECON

**Goal:** Scan the target for open ports.

**Command:**
```
nmap -sC -sV 10.10.10.2
```

**Expected output:**
```
PORT     STATE SERVICE  VERSION
22/tcp   open  ssh      OpenSSH 8.4p1
80/tcp   open  http     Apache/2.4.52
3306/tcp open  mysql    MySQL 8.0.28
```

---

## Phase 2: ENUM

**Goal:** Find hidden endpoints and extract hash data.

**Step 1 - Find directories:**
```
gobuster dir -u http://10.10.10.2 -w /usr/share/wordlists/dirb/common.txt
```

**Expected output:**
```
/api       (Status: 200)
/login     (Status: 200)
/backup    (Status: 200)
```

**Step 2 - Check the API endpoint:**
```
curl http://10.10.10.2/api/hash
```

**Expected output:**
```json
{"hash": "5f4dcc3b5aa765d61d8327deb882cf99", "type": "md5"}
```

**Step 3 - Read the backup file:**
```
cat /backup/shadow.txt
```

---

## Phase 3: VULN_ASSESS

**Goal:** Identify hash types and vulnerable versions.

**Check what you found:**
- MD5 hash from the API
- Shadow hash from backup

---

## Phase 4: EXPLOIT

**Goal:** Crack hashes and gain access.

**Step 1 - Crack the MD5 hash:**
```
hashcat -m 0 hash.txt /usr/share/wordlists/rockyou.txt
```

Or use john:
```
john --wordlist=/usr/share/wordlists/rockyou.txt hash.txt
```

**Expected result:** The MD5 hash cracks to: `password`

**Step 2 - SSH with cracked credentials:**
```
ssh developer@10.10.10.2
```

Use password: `password`

**Step 3 - Read user flag:**
```
cat /home/developer/user.txt
```

**Flag:** `FLAG{cr4ck1ng_h4sh3s_l1k3_p34nuts}`

---

## Phase 5: PRIVESC

**Goal:** Escalate to root using password spray.

The developer user may have sudo privileges or there may be other
vulnerable services. Check:
```
sudo -l
```

---

## Phase 6: REPORT

**Goal:** Document your findings.

```
notebook add "MD5 hash found at /api/hash - cracked to 'password'"
notebook add "Shadow hash extracted from /backup/shadow.txt"
notebook add "Password reuse across services"
```

---

## Summary

| Vulnerability | Impact | Fix |
|--------------|--------|-----|
| Weak hashing (MD5) | Password cracking | Use bcrypt/argon2 |
| Exposed API endpoint | Hash leakage | Restrict access |
| Password reuse | Lateral movement | Unique passwords |
