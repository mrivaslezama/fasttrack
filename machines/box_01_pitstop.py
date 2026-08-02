"""Pitstop (box_01) - Easy Linux Machine for FastTrack v4.0.

Teaches basic enumeration, hidden files, default credentials, and SUID privesc.
"""

from core.checkpoint import Checkpoint, PentestPhase
from core.machine import Machine


class ReconPhase(PentestPhase):
    """Phase 1: Discover open services on the target."""

    def __init__(self, machine_context):
        super().__init__("recon", machine_context)

    def _setup_checkpoints(self):
        self.checkpoints.append(
            Checkpoint(
                id="recon.1",
                description="Run a port scan to discover open services",
                hint_tier_1="What tool discovers open ports?",
                hint_tier_2="Try: nmap -sC -sV 10.10.10.1",
                hint_tier_3="Run: nmap -sC -sV -O -T4 10.10.10.1",
                validation_fn=lambda state: state.get("port_scan_done", False),
                points=50,
                required_tools=["nmap"],
            )
        )

    def get_briefing(self):
        return (
            "Target: " + self.context.get("target_ip", "10.10.10.1") + "\n"
            "Begin by scanning the target to discover open services."
        )


class EnumPhase(PentestPhase):
    """Phase 2: Enumerate web directories and find credentials."""

    def __init__(self, machine_context):
        super().__init__("enum", machine_context)

    def _setup_checkpoints(self):
        self.checkpoints.append(
            Checkpoint(
                id="enum.1",
                description="Find hidden directories on the web server",
                hint_tier_1="Use a directory brute-force tool like gobuster",
                hint_tier_2="Try: gobuster dir -u http://10.10.10.1 -w /usr/share/wordlists/dirb/common.txt",
                hint_tier_3="Run: gobuster dir -u http://10.10.10.1 -w /usr/share/wordlists/dirb/common.txt -x php,txt,ini",
                validation_fn=lambda state: state.get("dirs_found", False),
                points=50,
                required_tools=["gobuster"],
            )
        )
        self.checkpoints.append(
            Checkpoint(
                id="enum.2",
                description="Read the backup config file to find credentials",
                hint_tier_1="Check the /backup directory you just found",
                hint_tier_2="Try: cat /backup/config.ini",
                hint_tier_3="Look in /var/www/backup/ for config.ini",
                validation_fn=lambda state: state.get("creds_found", False),
                points=50,
                required_tools=["cat"],
            )
        )

    def get_briefing(self):
        return (
            "Enumerate the web server for hidden directories.\n"
            "One of them contains a backup configuration file with credentials."
        )


class VulnAssessPhase(PentestPhase):
    """Phase 3: Identify the SQL injection vulnerability."""

    def __init__(self, machine_context):
        super().__init__("vuln_assess", machine_context)

    def _setup_checkpoints(self):
        self.checkpoints.append(
            Checkpoint(
                id="vuln.1",
                description="Identify the SQL injection in the login form",
                hint_tier_1="Try entering special characters in the login form",
                hint_tier_2="Try entering a single quote (') in the username field",
                hint_tier_3="Use ' OR 1=1 -- as the username to bypass authentication",
                validation_fn=lambda state: state.get("sqli_identified", False),
                points=50,
                required_tools=["curl"],
            )
        )

    def get_briefing(self):
        return (
            "The /admin page has a login form.\n"
            "Test it for SQL injection vulnerabilities."
        )


class ExploitPhase(PentestPhase):
    """Phase 4: Exploit SQLi to gain access and capture user flag."""

    def __init__(self, machine_context):
        super().__init__("exploit", machine_context)

    def _setup_checkpoints(self):
        self.checkpoints.append(
            Checkpoint(
                id="exploit.1",
                description="Use SQLi bypass to gain initial access",
                hint_tier_1="Inject the SQLi payload into the username field",
                hint_tier_2="Use curl to POST ' OR 1=1 -- to the login endpoint",
                hint_tier_3="Run: curl -d \"user=' OR 1=1 --&pass=anything\" http://10.10.10.1/admin/login",
                validation_fn=lambda state: state.get("shell_obtained", False),
                points=50,
                required_tools=["curl"],
            )
        )
        self.checkpoints.append(
            Checkpoint(
                id="exploit.2",
                description="Read user.txt",
                hint_tier_1="The user flag is in the admin home directory",
                hint_tier_2="Try: cat /home/admin/user.txt",
                hint_tier_3="Run: cat /home/admin/user.txt",
                validation_fn=lambda state: state.get("user_flag_captured", False),
                points=50,
                required_tools=["cat"],
            )
        )

    def get_briefing(self):
        return (
            "Exploit the SQLi vulnerability to gain admin access.\n"
            "Then read the user flag from the admin's home directory."
        )


class PrivescPhase(PentestPhase):
    """Phase 5: Find and exploit SUID binary for root access."""

    def __init__(self, machine_context):
        super().__init__("privesc", machine_context)

    def _setup_checkpoints(self):
        self.checkpoints.append(
            Checkpoint(
                id="privesc.1",
                description="Find SUID binaries on the system",
                hint_tier_1="Use the find command to search for SUID files",
                hint_tier_2="Try: find / -perm -4000",
                hint_tier_3="Run: find / -perm -4000 -type f 2>/dev/null",
                validation_fn=lambda state: state.get("suid_found", False),
                points=50,
                required_tools=["find"],
            )
        )
        self.checkpoints.append(
            Checkpoint(
                id="privesc.2",
                description="Exploit the SUID backup binary to read root.txt",
                hint_tier_1="The backup binary can read files as root",
                hint_tier_2="Try: /usr/bin/backup -f /root/root.txt",
                hint_tier_3="Run: /usr/bin/backup -f /root/root.txt",
                validation_fn=lambda state: state.get("root_flag_captured", False),
                points=50,
                required_tools=["backup"],
            )
        )

    def get_briefing(self):
        return (
            "You have user-level access. Look for SUID binaries to escalate.\n"
            "One of them can read files as root."
        )


class ReportPhase(PentestPhase):
    """Phase 6: Document findings in the notebook."""

    def __init__(self, machine_context):
        super().__init__("report", machine_context)

    def _setup_checkpoints(self):
        self.checkpoints.append(
            Checkpoint(
                id="report.1",
                description="Document your findings in the notebook",
                hint_tier_1="Use the notebook command to record your findings",
                hint_tier_2="Try: notebook add \"found default creds in /backup/config.ini\"",
                hint_tier_3="Run: notebook add \"found default creds\" && notebook show && notebook report",
                validation_fn=lambda state: state.get("report_complete", False),
                points=50,
                required_tools=["notebook"],
            )
        )

    def get_briefing(self):
        return (
            "Document your findings to complete the engagement.\n"
            "Record each major discovery in the notebook."
        )


def create_machine():
    """Create and return the Pitstop machine with all phases."""
    machine = Machine(
        id="box_01",
        name="Pitstop",
        difficulty="easy",
        os_type="linux",
        description="A simple Linux box with hidden directories and default credentials.",
        attack_vectors=["misconfigurations", "sensitive_info"],
        target_ip="10.10.10.1",
        flag_user="FLAG{d3f4ult_c0d3s_ar3_d34dly}",
        flag_root="FLAG{su1d_b1n4ry_g0t_r00t}",
    )

    machine.services = {
        22: {"service": "ssh", "version": "OpenSSH 8.9p1 Ubuntu 3ubuntu0.6"},
        80: {"service": "http", "version": "nginx 1.24.0"},
        443: {"service": "ssl/http", "version": "nginx 1.24.0"},
    }

    machine.directories = [
        {"path": "/admin", "status": 301, "size": 0},
        {"path": "/backup", "status": 403, "size": 0},
        {"path": "/uploads", "status": 200, "size": 0},
    ]

    machine.http_responses = {
        "http://10.10.10.1/": {
            "status": 200,
            "headers": {"Server": "nginx/1.24.0"},
            "body": "<html>Welcome to Pitstop</html>",
        },
        "http://10.10.10.1/admin": {
            "status": 200,
            "headers": {"Server": "nginx/1.24.0"},
            "body": "<html><form>Username: <input name='user'> Password: <input name='pass' type='password'></form></html>",
        },
        "http://10.10.10.1/backup": {
            "status": 403,
            "headers": {"Server": "nginx/1.24.0"},
            "body": "403 Forbidden",
        },
    }

    machine.ssh_config = {
        "banner": "Ubuntu 22.04.3 LTS",
        "users": {"admin": {"password": "admin123", "shell": "/bin/bash"}},
    }

    machine.sqli = {
        "endpoint": "http://10.10.10.1/admin/login",
        "parameter": "user",
        "db_type": "SQLite",
        "databases": ["pitstop"],
        "tables": {"pitstop": ["users", "sessions"]},
        "columns": {"users": ["id", "username", "password", "role"]},
        "dump": {
            "users": [
                {"id": 1, "username": "admin", "password": "admin123", "role": "admin"}
            ]
        },
    }

    machine.attack_path.add_step("scan", "nmap reveals ports 22, 80, 443")
    machine.attack_path.add_step("enum", "gobuster finds /admin, /backup")
    machine.attack_path.add_step("enum", "cat /backup/config.ini reveals admin:admin123")
    machine.attack_path.add_step("vuln", "login form vulnerable to SQLi: ' OR 1=1 --")
    machine.attack_path.add_step("exploit", "SQLi bypass gives admin session, access to admin panel")
    machine.attack_path.add_step("privesc", "SUID /usr/bin/backup reads /root/root.txt")

    return machine


def setup_filesystem(fs):
    """Set up the virtual filesystem for Pitstop."""
    fs.touch("/", "etc", is_dir=True)
    fs.touch("/", "home", is_dir=True)
    fs.touch("/", "root", is_dir=True)
    fs.touch("/", "var", is_dir=True)
    fs.touch("/", "usr", is_dir=True)
    fs.touch("/", "tmp", is_dir=True)
    fs.touch("/", "opt", is_dir=True)

    fs.touch("/etc", "hostname", "pitstop")
    fs.touch(
        "/etc",
        "passwd",
        "root:x:0:0:root:/root:/bin/bash\n"
        "admin:x:1000:1000:Admin:/home/admin:/bin/bash\n"
        "www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin",
    )
    fs.touch("/etc", "shadow", "root:$6$xyz:18000:0:99999:7:::", perms="-rw-r-----")

    fs.touch("/home", "admin", is_dir=True)
    fs.touch("/home/admin", ".bashrc", "# .bashrc\nexport PS1='\\u@\\h:\\w$ '")
    fs.touch("/home/admin", ".profile", "# .profile")
    fs.touch(
        "/home/admin",
        "notes.txt",
        "TODO: backup config is in /backup\n"
        "Default credentials should be changed!\n"
        "admin:admin123",
    )
    fs.touch("/home/admin", "user.txt", "FLAG{d3f4ult_c0d3s_ar3_d34dly}")

    # /backup - accessible at root level
    fs.touch("/", "backup", is_dir=True)
    fs.touch(
        "/backup",
        "config.ini",
        "[database]\n"
        "host=localhost\n"
        "port=5432\n"
        "user=admin\n"
        "password=admin123\n"
        "dbname=pitstop\n\n"
        "[admin]\n"
        "username=admin\n"
        "password=admin123\n"
        "role=administrator",
    )

    fs.touch("/var", "www", is_dir=True)
    fs.touch("/var/www", "index.html", "<html><h1>Welcome to Pitstop</h1></html>")
    fs.touch("/var/www", "admin", is_dir=True)
    fs.touch(
        "/var/www/admin",
        "login.html",
        "<form method='POST'>\n"
        "Username: <input name='user'><br>\n"
        "Password: <input name='pass' type='password'><br>\n"
        "<input type='submit' value='Login'>\n"
        "</form>",
    )

    fs.touch("/var/www", "backup", is_dir=True)
    fs.touch(
        "/var/www/backup",
        "config.ini",
        "[database]\n"
        "host=localhost\n"
        "port=5432\n"
        "user=admin\n"
        "password=admin123\n"
        "dbname=pitstop\n\n"
        "[admin]\n"
        "username=admin\n"
        "password=admin123\n"
        "role=administrator",
    )

    fs.touch("/usr", "bin", is_dir=True)
    fs.touch(
        "/usr/bin",
        "normal_tool",
        "#!/bin/bash\necho 'I am a normal tool'",
        perms="-rwxr-xr-x",
    )
    fs.touch(
        "/usr/bin",
        "backup",
        "#!/bin/bash\n"
        "# Backup utility - reads files as root\n"
        'if [ "$1" = "-f" ]; then\n'
        "  cat $2\n"
        "else\n"
        "  echo 'Usage: backup -f <file>'\n"
        "fi",
        perms="-rwsr-xr-x",
    )

    fs.touch("/root", "root.txt", "FLAG{su1d_b1n4ry_g0t_r00t}", perms="-rw-------")
    fs.touch("/root", ".bash_history", "cat /root/root.txt\nexit")

    fs.touch("/tmp", ".placeholder", "nothing here")


def shell_hook(cmd, args, result, state, machine_context):
    """Track player actions for checkpoint validation."""
    # Recon phase
    if cmd == "nmap":
        state["port_scan_done"] = True

    # Enum phase
    if cmd == "gobuster":
        state["dirs_found"] = True
    if cmd == "cat" and args:
        path = " ".join(args)
        if "/backup" in path or "config.ini" in path:
            state["creds_found"] = True

    # Vuln assessment
    if cmd == "curl" and args:
        raw = " ".join(args)
        if ("OR" in raw or "or" in raw) and "1=1" in raw:
            state["sqli_identified"] = True
    if cmd == "sqlmap":
        state["sqli_identified"] = True

    # Exploit
    if cmd == "curl" and args:
        raw = " ".join(args)
        if "' OR 1=1" in raw or "' OR 1=1 --" in raw:
            state["shell_obtained"] = True
    if cmd == "ssh":
        state["shell_obtained"] = True
    if cmd == "cat" and args:
        path = " ".join(args)
        if "user.txt" in path:
            state["user_flag_captured"] = True

    # Privesc
    if cmd == "find" and args:
        if "4000" in " ".join(args):
            state["suid_found"] = True
    if cmd in ("backup", "/usr/bin/backup"):
        state["suid_found"] = True
        # If backup is reading root.txt, capture root flag
        args_str = " ".join(args)
        if "root.txt" in args_str:
            state["root_flag_captured"] = True
    if cmd == "cat" and args:
        path = " ".join(args)
        if "root.txt" in path:
            state["root_flag_captured"] = True

    # Report
    if cmd == "notebook" and args and args[0] == "add":
        state["report_complete"] = True
