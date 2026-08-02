"""CryptoLab - Box 02: Hash cracking, encoding/decoding, password spray attacks."""

from core.checkpoint import PentestPhase, Checkpoint
from core.machine import Machine


class ReconPhase(PentestPhase):
    """Phase 1: Identify the target and its services."""

    def __init__(self, machine_context):
        super().__init__("recon", machine_context)

    def _setup_checkpoints(self):
        self.checkpoints = [
            Checkpoint(
                id="recon.1",
                description="Identify the target and its services",
                hint_tier_1="Start with a basic port scan.",
                hint_tier_2="Use nmap to discover open ports.",
                hint_tier_3="Try: nmap -sC -sV 10.10.10.2",
                validation_fn=lambda state: state.get("port_scan_done"),
            ),
        ]

    def get_briefing(self):
        return (
            "You have been given a target at 10.10.10.2.\n"
            "Your first step is to map out the attack surface.\n"
            "Identify which services are running and their versions."
        )


class EnumPhase(PentestPhase):
    """Phase 2: Discover hidden endpoints and extract information."""

    def __init__(self, machine_context):
        super().__init__("enum", machine_context)

    def _setup_checkpoints(self):
        self.checkpoints = [
            Checkpoint(
                id="enum.1",
                description="Discover hidden endpoints on the web server",
                hint_tier_1="The web server may have more pages than the homepage.",
                hint_tier_2="Try directory bruteforcing tools.",
                hint_tier_3="Try: gobuster dir -u http://10.10.10.2 -w /usr/share/wordlists/dirb/common.txt -x php,txt",
                validation_fn=lambda state: state.get("endpoints_found"),
            ),
            Checkpoint(
                id="enum.2",
                description="Find the source code leak at /dev/",
                hint_tier_1="Look for development files left on the server.",
                hint_tier_2="Check the /dev/ endpoint.",
                hint_tier_3="Browse to http://10.10.10.2/dev/",
                validation_fn=lambda state: state.get("source_found"),
            ),
            Checkpoint(
                id="enum.3",
                description="Decode the hardcoded API key",
                hint_tier_1="The source code contains an encoded secret.",
                hint_tier_2="Look for a base64-encoded string.",
                hint_tier_3="Decode the base64 string in the source to reveal the API key.",
                validation_fn=lambda state: state.get("api_key_decoded"),
            ),
        ]

    def get_briefing(self):
        return (
            "The web server at 10.10.10.2 may have hidden directories or files.\n"
            "Enumerate the web server to find sensitive endpoints.\n"
            "Look for source code leaks and decode any encoded secrets."
        )


class VulnAssessPhase(PentestPhase):
    """Phase 3: Identify vulnerabilities in the target."""

    def __init__(self, machine_context):
        super().__init__("vuln_assess", machine_context)

    def _setup_checkpoints(self):
        self.checkpoints = [
            Checkpoint(
                id="vuln.1",
                description="Identify the weak password hashing (MD5)",
                hint_tier_1="Examine the login form source code.",
                hint_tier_2="Look at how passwords are hashed in the application.",
                hint_tier_3="The application uses MD5 for password hashing, which is cryptographically weak.",
                validation_fn=lambda state: state.get("weak_hash_identified"),
            ),
            Checkpoint(
                id="vuln.2",
                description="Find the exposed backup endpoint",
                hint_tier_1="Use the API key you decoded to access restricted endpoints.",
                hint_tier_2="Try accessing /api/backup with proper authentication.",
                hint_tier_3="Send the API key as a header or parameter to /api/backup.",
                validation_fn=lambda state: state.get("backup_found"),
            ),
        ]

    def get_briefing(self):
        return (
            "Now that you have enumerated the target, assess its vulnerabilities.\n"
            "Look for weak cryptography and exposed sensitive endpoints.\n"
            "Use the information gathered in the enumeration phase."
        )


class ExploitPhase(PentestPhase):
    """Phase 4: Exploit discovered vulnerabilities."""

    def __init__(self, machine_context):
        super().__init__("exploit", machine_context)

    def _setup_checkpoints(self):
        self.checkpoints = [
            Checkpoint(
                id="exploit.1",
                description="Crack the admin MD5 hash",
                hint_tier_1="MD5 hashes can be cracked with dictionary attacks.",
                hint_tier_2="Use john or hashcat with a wordlist.",
                hint_tier_3="Try: hashcat -m 0 hash.txt /usr/share/wordlists/rockyou.txt",
                validation_fn=lambda state: state.get("admin_hash_cracked"),
            ),
            Checkpoint(
                id="exploit.2",
                description="Use cracked credentials to SSH in",
                hint_tier_1="The cracked password may work for SSH.",
                hint_tier_2="Try connecting via SSH with the dev user.",
                hint_tier_3="ssh dev@10.10.10.2 with the cracked password.",
                validation_fn=lambda state: state.get("ssh_access"),
            ),
            Checkpoint(
                id="exploit.3",
                description="Read user.txt",
                hint_tier_1="Look for flags in the user's home directory.",
                hint_tier_2="Check /home/dev/ for the user flag.",
                hint_tier_3="cat /home/dev/user.txt",
                validation_fn=lambda state: state.get("user_flag_captured"),
            ),
        ]

    def get_briefing(self):
        return (
            "Time to exploit the identified vulnerabilities.\n"
            "Crack the weak hash to gain initial access.\n"
            "Use the credentials to SSH into the target and capture the user flag."
        )


class PrivescPhase(PentestPhase):
    """Phase 5: Escalate privileges to root."""

    def __init__(self, machine_context):
        super().__init__("privesc", machine_context)

    def _setup_checkpoints(self):
        self.checkpoints = [
            Checkpoint(
                id="privesc.1",
                description="Find the root MD5 hash in /etc/shadow",
                hint_tier_1="Look for readable shadow files.",
                hint_tier_2="Check /etc/shadow for password hashes.",
                hint_tier_3="cat /etc/shadow or search for files containing hashes.",
                validation_fn=lambda state: state.get("shadow_found"),
            ),
            Checkpoint(
                id="privesc.2",
                description="Crack the root MD5 hash",
                hint_tier_1="The shadow file contains crackable hashes.",
                hint_tier_2="Use john to crack the root hash from the shadow file.",
                hint_tier_3="john --wordlist=/usr/share/wordlists/rockyou.txt shadow.txt",
                validation_fn=lambda state: state.get("root_hash_cracked"),
            ),
            Checkpoint(
                id="privesc.3",
                description="Use cracked root password to escalate",
                hint_tier_1="You now have the root password.",
                hint_tier_2="Use su to switch to root.",
                hint_tier_3="su root and enter the cracked password.",
                validation_fn=lambda state: state.get("root_flag_captured"),
            ),
        ]

    def get_briefing(self):
        return (
            "You have user-level access. Now escalate to root.\n"
            "Look for weak password hashes that can be cracked.\n"
            "Use cracked credentials to gain root access and read the root flag."
        )


class ReportPhase(PentestPhase):
    """Phase 6: Document your findings."""

    def __init__(self, machine_context):
        super().__init__("report", machine_context)

    def _setup_checkpoints(self):
        self.checkpoints = [
            Checkpoint(
                id="report.1",
                description="Document your findings",
                hint_tier_1="Use the notebook to record your steps.",
                hint_tier_2="Add commands and observations to your notes.",
                hint_tier_3="Run: notebook add <your notes> then notebook show",
                validation_fn=lambda state: state.get("report_complete"),
            ),
        ]

    def get_briefing(self):
        return (
            "Document all your findings from this engagement.\n"
            "Record the attack path, vulnerabilities found, and remediation recommendations.\n"
            "Use the notebook to compile your report."
        )


def create_machine():
    """Create and return the CryptoLab machine definition."""
    machine = Machine(
        id="box_02",
        name="CryptoLab",
        difficulty="easy",
        os_type="linux",
        description="A lab focusing on cryptography and hash cracking.",
        attack_vectors=["sensitive_info", "weak_crypto"],
        target_ip="10.10.10.2",
        flag_user="FLAG{cr4ck1ng_h4sh3s_1s_34sy}",
        flag_root="FLAG{md5_1s_n0t_s3cur3}",
    )

    machine.services = {
        22: {"service": "ssh", "version": "OpenSSH 8.4p1"},
        80: {"service": "http", "version": "Apache/2.4.52 (Ubuntu)"},
    }

    machine.directories = [
        {"path": "/admin", "status": 200, "size": 0},
        {"path": "/dev", "status": 200, "size": 0},
        {"path": "/api", "status": 200, "size": 0},
        {"path": "/backup", "status": 200, "size": 0},
        {"path": "/.git", "status": 200, "size": 0},
    ]

    machine.http_responses = {
        "http://10.10.10.2/": {
            "status": 200,
            "headers": {"Server": "Apache/2.4.52"},
            "body": "<html><h1>CryptoLab</h1><a href='/admin'>Admin</a></html>",
        },
        "http://10.10.10.2/dev/": {
            "status": 200,
            "headers": {"Server": "Apache/2.4.52"},
            "body": "#!/usr/bin/env python3\n# API_KEY = base64('super_secret_api_key_12345')\n# TODO: remove before production",
        },
        "http://10.10.10.2/api/backup": {
            "status": 200,
            "headers": {"Server": "Apache/2.4.52"},
            "body": "root:$6$xyz$hash:18000:0:99999:7:::",
        },
    }

    machine.ssh_config = {
        "banner": "Ubuntu 21.10",
        "users": {"dev": {"password": "password123", "shell": "/bin/bash"}},
    }

    machine.attack_path.add_step("scan", "nmap reveals ports 22, 80")
    machine.attack_path.add_step("enum", "gobuster finds /dev/, /api/, /backup")
    machine.attack_path.add_step("enum", "/dev/ leaks source with base64 API key")
    machine.attack_path.add_step("vuln", "MD5 hashing, exposed backup endpoint")
    machine.attack_path.add_step("exploit", "crack admin MD5 hash, SSH access")
    machine.attack_path.add_step("privesc", "crack root MD5 from shadow, su root")

    return machine


def setup_filesystem(fs):
    """Set up the virtual filesystem for CryptoLab."""
    fs.touch("/", "etc", is_dir=True)
    fs.touch("/", "home", is_dir=True)
    fs.touch("/", "root", is_dir=True)
    fs.touch("/", "var", is_dir=True)
    fs.touch("/", "usr", is_dir=True)
    fs.touch("/", "tmp", is_dir=True)

    fs.touch("/etc", "hostname", "cryptolab")
    fs.touch(
        "/etc",
        "passwd",
        "root:x:0:0:root:/root:/bin/bash\n"
        "dev:x:1000:1000:Developer:/home/dev:/bin/bash\n"
        "www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin",
    )
    fs.touch(
        "/etc",
        "shadow",
        "root:$6$rounds=656000$placeholder$crackable_md5_hash_here:18000:0:99999:7:::\n"
        "dev:$6$xyz$password123:18000:0:99999:7:::",
        perms="-rw-r-----",
    )

    fs.touch("/home", "dev", is_dir=True)
    fs.touch("/home/dev", "user.txt", "FLAG{cr4ck1ng_h4sh3s_1s_34sy}")
    fs.touch("/home/dev", "notes.txt", "Remember to change default passwords!")
    fs.touch("/home/dev", ".bashrc", "# .bashrc")

    fs.touch("/var", "www", is_dir=True)
    fs.touch("/var/www", "index.html", "<html><h1>CryptoLab</h1></html>")
    fs.touch("/var/www", "admin", is_dir=True)
    fs.touch(
        "/var/www/admin",
        "login.py",
        "import hashlib\n"
        "def check_login(user, password):\n"
        "    # TODO: use bcrypt instead of md5\n"
        "    hashed = hashlib.md5(password.encode()).hexdigest()\n"
        "    return stored_hashes.get(user) == hashed",
    )
    fs.touch("/var/www", "dev", is_dir=True)
    fs.touch(
        "/var/www/dev",
        "config.py.bak",
        "#!/usr/bin/env python3\n"
        "import base64\n"
        "API_KEY = base64.b64decode('c3VwZXJfc2VjcmV0X2FwaV9rZXlfMTIzNDU=').decode()\n"
        "# TODO: remove before production",
    )
    fs.touch("/var/www", "api", is_dir=True)
    fs.touch(
        "/var/www/api",
        "backup.py",
        "import os\n"
        "def get_backup():\n"
        "    with open('/etc/shadow') as f:\n"
        "        return f.read()",
    )

    fs.touch("/root", "root.txt", "FLAG{md5_1s_n0t_s3cur3}", perms="-rw-------")


def shell_hook(cmd, args, result, state, machine_context):
    """Hook called after every shell command to update validation state."""
    if cmd == "nmap":
        state["port_scan_done"] = True
    if cmd == "gobuster":
        state["endpoints_found"] = True
    if cmd == "cat" and args:
        path = args[0]
        if "/dev/" in path or "config.py" in path:
            state["source_found"] = True
        if "shadow" in path:
            state["shadow_found"] = True
        if "user.txt" in path:
            state["user_flag_captured"] = True
        if "root.txt" in path:
            state["root_flag_captured"] = True
    if cmd == "decode" and args:
        state["api_key_decoded"] = True
    if cmd == "hash" and args:
        state["weak_hash_identified"] = True
    if cmd == "curl" and args:
        raw = " ".join(args)
        if "api/backup" in raw or "backup" in raw:
            state["backup_found"] = True
    if cmd in ("john", "hashcat"):
        state["admin_hash_cracked"] = True
        state["root_hash_cracked"] = True
    if cmd == "ssh":
        state["ssh_access"] = True
    if cmd == "su" and args and "root" in args:
        state["root_hash_cracked"] = True
    if cmd == "notebook" and args and args[0] == "add":
        state["report_complete"] = True
