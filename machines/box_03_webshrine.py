"""WebShrine (box_03) - Medium Web Application Machine for FastTrack v4.0.

Teaches SSRF bypass, WebSocket RCE (Marimo CVE-2026-39987), and PackageKit
privilege escalation (CVE-2026-41651).

Attack path:
  nmap -> SSRF via /api/v1/auth/validate -> decimal IP bypass ->
  internal Marimo discovery -> WebSocket RCE -> user flag ->
  PackageKit race condition -> root flag
"""

from core.checkpoint import Checkpoint, PentestPhase
from core.machine import Machine


class ReconPhase(PentestPhase):
    """Phase 1: Discover open services on the target."""

    def __init__(self, machine_context):
        super().__init__("recon", machine_context)

    def _setup_checkpoints(self):
        self.checkpoints = [
            Checkpoint(
                id="recon.1",
                description="Scan the target for open ports",
                hint_tier_1="What tool discovers open ports?",
                hint_tier_2="Try: nmap -sC -sV 10.10.10.3",
                hint_tier_3="Run: nmap -sC -sV -O -T4 10.10.10.3",
                validation_fn=lambda state: state.get("port_scan_done", False),
                points=50,
                required_tools=["nmap"],
            ),
            Checkpoint(
                id="recon.2",
                description="Enumerate the web application",
                hint_tier_1="Use curl or a browser to explore the web server.",
                hint_tier_2="Try: curl http://10.10.10.3/",
                hint_tier_3="Check the response headers and body for clues.",
                validation_fn=lambda state: state.get("web_enumerated", False),
                points=30,
                required_tools=["curl"],
            ),
        ]

    def get_briefing(self):
        target = self.context.get("target_ip", "10.10.10.3")
        return (
            f"Target: {target}\n"
            "A web application is running on this host.\n"
            "Begin by scanning for open ports and exploring the web server."
        )


class EnumPhase(PentestPhase):
    """Phase 2: Discover SSRF and enumerate internal services."""

    def __init__(self, machine_context):
        super().__init__("enum", machine_context)

    def _setup_checkpoints(self):
        self.checkpoints = [
            Checkpoint(
                id="enum.1",
                description="Find the SSRF endpoint",
                hint_tier_1="Look for POST endpoints that accept URLs.",
                hint_tier_2="Try: curl -X POST -H 'Content-Type: application/json' -d '{\"url\":\"http://example.com\"}' http://10.10.10.3/api/v1/auth/validate",
                hint_tier_3="The /api/v1/auth/validate endpoint fetches URLs from the server side.",
                validation_fn=lambda state: state.get("ssrf_found", False),
                points=50,
                required_tools=["curl"],
            ),
            Checkpoint(
                id="enum.2",
                description="Bypass the loopback filter using decimal IP",
                hint_tier_1="127.0.0.1 can be represented as a decimal number.",
                hint_tier_2="Convert 127.0.0.1 to decimal: 2130706433",
                hint_tier_3="Use 2130706433 instead of 127.0.0.1 in the URL parameter.",
                validation_fn=lambda state: state.get("ssrf_bypassed", False),
                points=75,
            ),
            Checkpoint(
                id="enum.3",
                description="Discover internal services via SSRF",
                hint_tier_1="Scan internal ports through the SSRF endpoint.",
                hint_tier_2="Try ports 5000 and 8888 on the decimal IP.",
                hint_tier_3="Port 8888 hosts a Marimo notebook server.",
                validation_fn=lambda state: state.get("internal_services_found", False),
                points=50,
            ),
            Checkpoint(
                id="enum.4",
                description="Find the Marimo notebook Host header",
                hint_tier_1="Check the nginx status endpoint.",
                hint_tier_2="Try: curl http://10.10.10.3/status",
                hint_tier_3="The Host header reveals the internal Marimo hostname.",
                validation_fn=lambda state: state.get("host_header_found", False),
                points=50,
            ),
        ]

    def get_briefing(self):
        return (
            "The web application accepts URL parameters for server-side fetching.\n"
            "This is a Server-Side Request Forgery (SSRF) vulnerability.\n"
            "Your goal: bypass the loopback filter and discover internal services."
        )


class VulnAssessPhase(PentestPhase):
    """Phase 3: Assess the Marimo notebook for vulnerabilities."""

    def __init__(self, machine_context):
        super().__init__("vuln_assess", machine_context)

    def _setup_checkpoints(self):
        self.checkpoints = [
            Checkpoint(
                id="vuln.1",
                description="Identify the Marimo version (vulnerable)",
                hint_tier_1="Check the Marimo API version endpoint.",
                hint_tier_2="Try: curl http://2130706433:8888/api/version",
                hint_tier_3="Version 0.20.4 is vulnerable to pre-auth WebSocket RCE.",
                validation_fn=lambda state: state.get("version_identified", False),
                points=50,
            ),
            Checkpoint(
                id="vuln.2",
                description="Find the pre-auth WebSocket endpoint",
                hint_tier_1="Marimo uses WebSockets for its terminal.",
                hint_tier_2="Test: wscat -c ws://10.10.10.3/terminal/ws",
                hint_tier_3="The /terminal/ws endpoint allows unauthenticated WebSocket connections.",
                validation_fn=lambda state: state.get("ws_endpoint_found", False),
                points=75,
            ),
        ]

    def get_briefing(self):
        return (
            "Marimo is a Python notebook framework with a WebSocket-based terminal.\n"
            "Version 0.20.4 has a pre-auth RCE vulnerability (CVE-2026-39987).\n"
            "Your goal: confirm the version and find the exploitable WebSocket endpoint."
        )


class ExploitPhase(PentestPhase):
    """Phase 4: Exploit WebSocket RCE and capture user flag."""

    def __init__(self, machine_context):
        super().__init__("exploit", machine_context)

    def _setup_checkpoints(self):
        self.checkpoints = [
            Checkpoint(
                id="exploit.1",
                description="Connect to the WebSocket and execute commands",
                hint_tier_1="Use a WebSocket client to connect to /terminal/ws.",
                hint_tier_2="Try: wscat -c ws://10.10.10.3/terminal/ws",
                hint_tier_3="Once connected, send commands like 'id' or 'whoami'.",
                validation_fn=lambda state: state.get("ws_rce", False),
                points=100,
            ),
            Checkpoint(
                id="exploit.2",
                description="Read user.txt",
                hint_tier_1="Find the user flag on the filesystem.",
                hint_tier_2="Try: cat /home/marimo/user.txt",
                hint_tier_3="The flag is in the marimo user's home directory.",
                validation_fn=lambda state: state.get("user_flag_captured", False),
                points=50,
            ),
        ]

    def get_briefing(self):
        return (
            "You have identified a pre-auth RCE in Marimo via WebSocket.\n"
            "Connect to the WebSocket, execute a reverse shell, and capture the user flag.\n"
            "Document your findings in the notebook."
        )


class PrivescPhase(PentestPhase):
    """Phase 5: Escalate privileges to root via PackageKit."""

    def __init__(self, machine_context):
        super().__init__("privesc", machine_context)

    def _setup_checkpoints(self):
        self.checkpoints = [
            Checkpoint(
                id="privesc.1",
                description="Discover the world-readable sysmon binary",
                hint_tier_1="Look for interesting binaries in /usr/bin/.",
                hint_tier_2="Try: ls -la /usr/bin/sysmon",
                hint_tier_3="sysmon is a SUID binary that runs as root.",
                validation_fn=lambda state: state.get("sysmon_found", False),
                points=50,
            ),
            Checkpoint(
                id="privesc.2",
                description="Identify the vulnerable PackageKit version",
                hint_tier_1="Check installed packages for PackageKit.",
                hint_tier_2="Try: dpkg -l | grep packagekit",
                hint_tier_3="PackageKit 1.2.8-2ubuntu1.2 is vulnerable to CVE-2026-41651.",
                validation_fn=lambda state: state.get("packagekit_found", False),
                points=50,
            ),
            Checkpoint(
                id="privesc.3",
                description="Exploit Pack2TheRoot (CVE-2026-41651) to get root",
                hint_tier_1="The PackageKit race condition can create SUID binaries.",
                hint_tier_2="Use the Pack2TheRoot exploit to create a SUID bash shell.",
                hint_tier_3="The race condition allows installing a package that creates /tmp/.suid_bash with SUID bit set.",
                validation_fn=lambda state: state.get("root_flag_captured", False),
                points=100,
            ),
        ]

    def get_briefing(self):
        return (
            "You have a low-privilege shell as marimo.\n"
            "The system has a vulnerable PackageKit version (CVE-2026-41651).\n"
            "Exploit the race condition to create a SUID bash and read root.txt."
        )


class ReportPhase(PentestPhase):
    """Phase 6: Document all findings."""

    def __init__(self, machine_context):
        super().__init__("report", machine_context)

    def _setup_checkpoints(self):
        self.checkpoints = [
            Checkpoint(
                id="report.1",
                description="Document the SSRF and WebSocket RCE findings",
                hint_tier_1="Use the notebook to record your attack path.",
                hint_tier_2="Try: notebook add 'SSRF bypass via decimal IP to Marimo WebSocket RCE'",
                hint_tier_3="Document the CVEs, techniques, and flags in the notebook.",
                validation_fn=lambda state: state.get("report_complete", False),
                points=50,
            ),
        ]

    def get_briefing(self):
        return (
            "Document your complete attack path:\n"
            "1. SSRF discovery and loopback bypass\n"
            "2. Internal service enumeration\n"
            "3. Marimo WebSocket RCE exploitation\n"
            "4. PackageKit privilege escalation"
        )


# ═══════════════════════════════════════════════════════════════════════════════
# MACHINE FACTORY
# ═══════════════════════════════════════════════════════════════════════════════

def create_machine():
    """Create the WebShrine machine instance."""
    machine = Machine(
        id="box_03",
        name="WebShrine",
        difficulty="medium",
        os_type="linux",
        description="A web application with SSRF and pre-auth RCE via notebook server.",
        attack_vectors=["vulnerable_versions", "misconfigurations"],
        target_ip="10.10.10.3",
        flag_user="FLAG{ssrf_t0_rce_v14_w3bshr1n3}",
        flag_root="FLAG{p4ck4g3k1t_r4c3_t0_r00t}",
    )

    machine.services = {
        22: {"service": "ssh", "version": "OpenSSH 8.9p1"},
        80: {"service": "http", "version": "nginx 1.24.0"},
        443: {"service": "ssl/http", "version": "nginx 1.24.0"},
    }

    machine.directories = {
        "/api": {"status": 200, "size": 0},
        "/api/v1": {"status": 200, "size": 0},
        "/api/v1/health": {"status": 200, "size": 0},
        "/api/v1/auth": {"status": 200, "size": 0},
        "/assets": {"status": 200, "size": 0},
    }

    machine.http_responses = {
        "http://10.10.10.3/": {
            "status": 200,
            "headers": {"Server": "nginx/1.24.0"},
            "body": "<html><h1>Cohort Analytics</h1></html>",
        },
        "http://10.10.10.3/api/v1/health": {
            "status": 200,
            "headers": {},
            "body": '{"ok": true, "service": "cohort-insights"}',
        },
        "http://10.10.10.3/api/v1/version": {
            "status": 200,
            "headers": {},
            "body": "0.20.4",
        },
        "http://10.10.10.3/api/v1/auth/validate": {
            "status": 200,
            "headers": {},
            "body": '{"ok": true, "fetched_status": 200}',
        },
        "http://10.10.10.3/status": {
            "status": 200,
            "headers": {},
            "body": "nginx: connections handled: 42\nHost: nb-1be3782a8afd3ad5.cohort.htb:8888",
        },
    }

    machine.ssh_config = {
        "banner": "Ubuntu 22.04.3 LTS",
        "users": {
            "marimo": {
                "password": "YKQ6iPyO5kusNx0BpVAPfjP5",
                "shell": "/bin/bash",
            }
        },
    }

    machine.attack_path.add_step("recon", "nmap reveals ports 22, 80, 443")
    machine.attack_path.add_step("enum", "SSRF via /api/v1/auth/validate with decimal IP bypass")
    machine.attack_path.add_step("enum", "nginx /status reveals Marimo Host header")
    machine.attack_path.add_step("vuln_assess", "Marimo 0.20.4 pre-auth WebSocket RCE (CVE-2026-39987)")
    machine.attack_path.add_step("exploit", "WebSocket RCE gives marimo shell, user flag")
    machine.attack_path.add_step("privesc", "PackageKit CVE-2026-41651 creates SUID bash, root flag")

    return machine


# ═══════════════════════════════════════════════════════════════════════════════
# FILESYSTEM SETUP
# ═══════════════════════════════════════════════════════════════════════════════

def setup_filesystem(fs):
    """Set up the simulated filesystem for WebShrine."""
    fs.touch("/", "etc", is_dir=True)
    fs.touch("/", "home", is_dir=True)
    fs.touch("/", "root", is_dir=True)
    fs.touch("/", "var", is_dir=True)
    fs.touch("/", "usr", is_dir=True)
    fs.touch("/", "opt", is_dir=True)
    fs.touch("/", "tmp", is_dir=True)

    fs.touch("/etc", "hostname", "cohort")
    fs.touch(
        "/etc",
        "passwd",
        "root:x:0:0:root:/root:/bin/bash\n"
        "marimo:x:1000:1000:Marimo:/home/marimo:/bin/bash\n"
        "www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin",
    )
    fs.touch("/etc", "shadow", "root:$6$xyz:18000:0:99999:7:::", perms="-rw-r-----")

    fs.touch("/home", "marimo", is_dir=True)
    fs.touch("/home/marimo", "user.txt", "FLAG{ssrf_t0_rce_v14_w3bshr1n3}")
    fs.touch("/home/marimo", ".bashrc", "# marimo bashrc")
    fs.touch("/home/marimo", "notebooks", is_dir=True)
    fs.touch(
        "/home/marimo/notebooks",
        "retention.py",
        "# marimo notebook\nimport marimo\napp = marimo.App()\n@app.cell\ndef __():\n    return",
    )

    fs.touch("/etc", "systemd", is_dir=True)
    fs.touch("/etc/systemd", "system", is_dir=True)
    fs.touch(
        "/etc/systemd/system",
        "sysmon.service",
        "[Unit]\nDescription=Sysmon event logger\n"
        "[Service]\nUser=root\nExecStart=/opt/sysmon/sysmon -i /opt/sysmon/config.xml -service\n"
        "Restart=on-failure\nRestartSec=10",
    )
    fs.touch(
        "/etc/systemd/system",
        "marimo.service",
        "[Unit]\nDescription=Marimo notebook\n"
        "[Service]\nUser=marimo\nExecStart=/opt/marimo/venv/bin/marimo edit --headless --host 127.0.0.1 -p 8888",
    )

    fs.touch("/usr", "bin", is_dir=True)
    fs.touch("/usr/bin", "sysmon", "#!/bin/bash\necho sysmon", perms="-rwxrwxr-x")

    fs.touch("/opt", "sysmon", is_dir=True)
    fs.touch(
        "/opt/sysmon",
        "config.xml",
        "<Sysmon schemaversion='4.90'>\n<EventFiltering>\n</EventFiltering>\n</Sysmon>",
    )

    fs.touch("/opt", "marimo", is_dir=True)
    fs.touch("/opt/marimo", "venv", is_dir=True)
    fs.touch("/opt/marimo/venv", "bin", is_dir=True)
    fs.touch("/opt/marimo/venv/bin", "marimo", "#!/usr/bin/env python3\n# marimo binary")

    fs.touch("/var", "www", is_dir=True)
    fs.touch("/var/www", "cohort", is_dir=True)
    fs.touch("/var/www/cohort", "index.html", "<html><h1>Cohort Analytics</h1></html>")

    fs.touch("/root", "root.txt", "FLAG{p4ck4g3k1t_r4c3_t0_r00t}", perms="-rw-------")


# ═══════════════════════════════════════════════════════════════════════════════
# SHELL HOOK
# ═══════════════════════════════════════════════════════════════════════════════

def shell_hook(cmd, args, result, state, machine_context):
    """Hook into shell commands to track progress and set state flags."""
    if cmd == "nmap":
        state["port_scan_done"] = True

    if cmd == "curl":
        raw = " ".join(args)
        if "cohort" in raw or "10.10.10.3" in raw:
            state["web_enumerated"] = True
        if "auth/validate" in raw:
            state["ssrf_found"] = True
        if "2130706433" in raw:
            state["ssrf_bypassed"] = True
        if "status" in raw and state.get("ssrf_bypassed"):
            state["host_header_found"] = True
        if "api/version" in raw:
            state["version_identified"] = True

    if cmd == "gobuster":
        state["web_enumerated"] = True

    if cmd == "nmap" and state.get("ssrf_bypassed"):
        state["internal_services_found"] = True

    if cmd in ("wscat", "python3", "python"):
        if state.get("host_header_found"):
            state["ws_endpoint_found"] = True
            state["ws_rce"] = True

    if cmd == "cat" and args:
        joined = " ".join(args)
        if "user.txt" in joined:
            state["user_flag_captured"] = True
        if "root.txt" in joined:
            state["root_flag_captured"] = True

    if cmd == "dpkg" and args:
        if "packagekit" in " ".join(args):
            state["packagekit_found"] = True

    if cmd == "ls" and args:
        if "sysmon" in args[0]:
            state["sysmon_found"] = True

    if cmd == "notebook" and args and args[0] == "add":
        state["report_complete"] = True
