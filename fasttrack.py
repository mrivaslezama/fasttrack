#!/usr/bin/env python3
"""
FASTTRACK v4.0 - Hacking Koans
===============================
Interactive penetration testing trainer inspired by Ruby Koans.

Each "machine" teaches the full HTB/OSCP kill chain through
progressive, test-driven challenges with contemplative feedback.

Architecture:
  - Machine: defines a complete pentesting scenario
  - PentestPhase: ordered checkpoints within each phase
  - VirtualShell: plugin-based command system with tool simulators
  - ArtifactNotebook: pentest documentation system
  - Feedback: Koans-style contemplative messages
"""

import os
import sys
import json
import readline
import rlcompleter
from datetime import datetime

# ── Path setup ──────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

# Enable readline autocomplete
readline.parse_and_bind("tab: complete")

from core.virtual_fs import VirtualFS
from core.virtual_shell import VirtualShell
from core.checkpoint import PentestPhase, PHASE_ORDER
from core.machine import Machine, MachineRegistry
from core.feedback import Feedback
from core.artifacts import ArtifactNotebook

# ── Tool simulators ─────────────────────────────────────────────────────────
from tools.nmap_sim import NmapSimulator
from tools.gobuster_sim import GobusterSimulator
from tools.curl_sim import CurlSimulator
from tools.ssh_sim import SshSimulator
from tools.sqlmap_sim import SqlmapSimulator

# ── Machine imports ─────────────────────────────────────────────────────────
from machines.box_01_pitstop import (
    create_machine as create_pitstop,
    setup_filesystem as setup_pitstop_fs,
    shell_hook as pitstop_hook,
    ReconPhase as PitstopRecon,
    EnumPhase as PitstopEnum,
    VulnAssessPhase as PitstopVuln,
    ExploitPhase as PitstopExploit,
    PrivescPhase as PitstopPrivesc,
    ReportPhase as PitstopReport,
)
from machines.box_02_cryptolab import (
    create_machine as create_cryptolab,
    setup_filesystem as setup_cryptolab_fs,
    shell_hook as cryptolab_hook,
    ReconPhase as CryptolabRecon,
    EnumPhase as CryptolabEnum,
    VulnAssessPhase as CryptolabVuln,
    ExploitPhase as CryptolabExploit,
    PrivescPhase as CryptolabPrivesc,
    ReportPhase as CryptolabReport,
)
from machines.box_03_webshrine import (
    create_machine as create_webshrine,
    setup_filesystem as setup_webshrine_fs,
    shell_hook as webshrine_hook,
    ReconPhase as WebshrineRecon,
    EnumPhase as WebshrineEnum,
    VulnAssessPhase as WebshrineVuln,
    ExploitPhase as WebshrineExploit,
    PrivescPhase as WebshrinePrivesc,
    ReportPhase as WebshrineReport,
)
from machines.box_04_shadowrealm import (
    create_machine as create_shadowrealm,
    setup_filesystem as setup_shadowrealm_fs,
    shell_hook as shadowrealm_hook,
    ReconPhase as ShadowrealmRecon,
    EnumPhase as ShadowrealmEnum,
    VulnAssessPhase as ShadowrealmVuln,
    ExploitPhase as ShadowrealmExploit,
    PrivescPhase as ShadowrealmPrivesc,
    ReportPhase as ShadowrealmReport,
)


# ── ANSI palette ────────────────────────────────────────────────────────────
class C:
    RST = "\033[0m"
    DIM = "\033[2m"
    RED = "\033[31m"
    GRN = "\033[32m"
    YEL = "\033[33m"
    BLU = "\033[34m"
    MAG = "\033[35m"
    CYN = "\033[36m"
    WHT = "\033[37m"
    BOLD = "\033[1m"


# ── Constants ───────────────────────────────────────────────────────────────
SAVE_FILE = os.path.join(BASE_DIR, "progreso.json")


# ═══════════════════════════════════════════════════════════════════════════════
# GAME STATE
# ═══════════════════════════════════════════════════════════════════════════════
class GameState:
    def __init__(self):
        self.data = self._defaults()
        self.load()

    def _defaults(self):
        return {
            "current_machine": "box_01",
            "completed_machines": [],
            "machines_in_progress": {},
            "total_points": 0,
            "notebooks": {},  # machine_id -> serialized notebook
            "started": datetime.now().isoformat(),
            "saved": datetime.now().isoformat(),
        }

    def save(self):
        self.data["saved"] = datetime.now().isoformat()
        with open(SAVE_FILE, "w") as f:
            json.dump(self.data, f, indent=2)

    def load(self):
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE) as f:
                    loaded = json.load(f)
                self.data.update(loaded)
                return True
            except (IOError, json.JSONDecodeError):
                pass
        return False

    def complete_machine(self, machine_id, points):
        if machine_id not in self.data["completed_machines"]:
            self.data["completed_machines"].append(machine_id)
            self.data["total_points"] += points

    def is_machine_completed(self, machine_id):
        return machine_id in self.data["completed_machines"]

    def get_machine_progress(self, machine_id):
        return self.data["machines_in_progress"].get(machine_id, {})

    def set_machine_progress(self, machine_id, progress):
        self.data["machines_in_progress"][machine_id] = progress

    def save_notebook(self, machine_id, notebook_dict):
        self.data["notebooks"][machine_id] = notebook_dict

    def load_notebook(self, machine_id):
        return self.data["notebooks"].get(machine_id)


# ═══════════════════════════════════════════════════════════════════════════════
# MACHINE BUILDER
# ═══════════════════════════════════════════════════════════════════════════════
def build_registry():
    """Build the machine registry with all machines and their phases."""
    registry = MachineRegistry()

    # ── Box 01: Pitstop ─────────────────────────────────────────────────────
    pitstop = create_pitstop()
    ctx = pitstop.__dict__
    pitstop.phases = {
        "recon": PitstopRecon(ctx),
        "enum": PitstopEnum(ctx),
        "vuln_assess": PitstopVuln(ctx),
        "exploit": PitstopExploit(ctx),
        "privesc": PitstopPrivesc(ctx),
        "report": PitstopReport(ctx),
    }
    pitstop.filesystem_setup = setup_pitstop_fs
    pitstop.shell_hook_fn = pitstop_hook
    pitstop.tools_allowed = ["nmap", "gobuster", "curl", "ssh", "sqlmap"]
    registry.register(pitstop)

    # ── Box 02: CryptoLab ───────────────────────────────────────────────────
    cryptolab = create_cryptolab()
    ctx = cryptolab.__dict__
    cryptolab.phases = {
        "recon": CryptolabRecon(ctx),
        "enum": CryptolabEnum(ctx),
        "vuln_assess": CryptolabVuln(ctx),
        "exploit": CryptolabExploit(ctx),
        "privesc": CryptolabPrivesc(ctx),
        "report": CryptolabReport(ctx),
    }
    cryptolab.filesystem_setup = setup_cryptolab_fs
    cryptolab.shell_hook_fn = cryptolab_hook
    cryptolab.tools_allowed = ["nmap", "gobuster", "curl", "ssh", "hashcat", "john"]
    registry.register(cryptolab)

    # ── Box 03: WebShrine ───────────────────────────────────────────────────
    webshrine = create_webshrine()
    ctx = webshrine.__dict__
    webshrine.phases = {
        "recon": WebshrineRecon(ctx),
        "enum": WebshrineEnum(ctx),
        "vuln_assess": WebshrineVuln(ctx),
        "exploit": WebshrineExploit(ctx),
        "privesc": WebshrinePrivesc(ctx),
        "report": WebshrineReport(ctx),
    }
    webshrine.filesystem_setup = setup_webshrine_fs
    webshrine.shell_hook_fn = webshrine_hook
    webshrine.tools_allowed = ["nmap", "gobuster", "curl", "ssh", "wscat", "python3"]
    registry.register(webshrine)

    # ── Box 04: ShadowRealm ─────────────────────────────────────────────────
    shadowrealm = create_shadowrealm()
    ctx = shadowrealm.__dict__
    shadowrealm.phases = {
        "recon": ShadowrealmRecon(ctx),
        "enum": ShadowrealmEnum(ctx),
        "vuln_assess": ShadowrealmVuln(ctx),
        "exploit": ShadowrealmExploit(ctx),
        "privesc": ShadowrealmPrivesc(ctx),
        "report": ShadowrealmReport(ctx),
    }
    shadowrealm.filesystem_setup = setup_shadowrealm_fs
    shadowrealm.shell_hook_fn = shadowrealm_hook
    shadowrealm.tools_allowed = ["nmap", "gobuster", "curl", "ssh", "docker"]
    registry.register(shadowrealm)

    return registry


# ═══════════════════════════════════════════════════════════════════════════════
# SHELL RUNNER
# ═══════════════════════════════════════════════════════════════════════════════
def run_machine_shell(machine, phase_name, game_state, registry):
    """Run the interactive shell for a specific phase of a machine."""
    phase = machine.phases.get(phase_name)
    if not phase:
        print(f"{C.RED}phase not found: {phase_name}{C.RST}")
        return False

    # Set up filesystem
    fs = VirtualFS()
    if machine.filesystem_setup:
        machine.filesystem_setup(fs)

    # Set up environment
    env = {"user": "lowpriv", "uid": "1000", "groups": "lowpriv"}

    # Set up notebook
    notebook = ArtifactNotebook(machine.id, machine.name)
    saved_nb_data = game_state.load_notebook(machine.id)
    if saved_nb_data:
        notebook = ArtifactNotebook.from_dict(saved_nb_data)

    # Machine context for tool simulators
    machine_ctx = {
        "target_ip": machine.target_ip,
        "services": getattr(machine, "services", {}),
        "directories": getattr(machine, "directories", {}),
        "http_responses": getattr(machine, "http_responses", {}),
        "ssh_config": getattr(machine, "ssh_config", {}),
        "sqli": getattr(machine, "sqli", {}),
        "os_info": "Linux fasttrack 5.15.0-91-generic #1 SMP x86_64 GNU/Linux",
    }

    # Build shell
    def on_command(cmd, args, result):
        # Track in notebook
        preview = result[:80] if result else ""
        notebook.log_command(cmd, args, preview)
        # Update state via shell hook FIRST (sets flags like port_scan_done)
        if hasattr(machine, "shell_hook_fn"):
            machine.shell_hook_fn(cmd, args, result, phase.state, machine_ctx)
        # THEN evaluate checkpoints against updated state
        phase.evaluate(cmd, args, result)

    shell = VirtualShell(fs, env, machine_ctx, on_command=on_command)

    # Register tools
    tools = []
    if "nmap" in machine.tools_allowed:
        tools.append(NmapSimulator("nmap", machine_ctx))
    if "gobuster" in machine.tools_allowed:
        tools.append(GobusterSimulator("gobuster", machine_ctx))
    if "curl" in machine.tools_allowed:
        tools.append(CurlSimulator("curl", machine_ctx))
    if "ssh" in machine.tools_allowed:
        tools.append(SshSimulator("ssh", machine_ctx))
    if "sqlmap" in machine.tools_allowed:
        tools.append(SqlmapSimulator("sqlmap", machine_ctx))
    shell.register_tools(tools)

    # Notebook callback
    def notebook_handler(args):
        if not args:
            return notebook.show()
        subcmd = args[0]
        if subcmd == "add":
            detail = " ".join(args[1:]) if len(args) > 1 else "manual entry"
            notebook.add_entry(phase_name, detail)
            return f"{C.GRN}entry added to notebook{C.RST}"
        elif subcmd == "show":
            return notebook.show()
        elif subcmd == "report":
            return notebook.generate_report()
        elif subcmd == "credentials":
            if notebook.credentials:
                lines = [f"  {u}:{p} (from {s})" for u, p, s in notebook.credentials]
                return "\n".join(lines)
            return "  no credentials found yet"
        return f"notebook: unknown subcommand '{subcmd}'"
    shell._notebook_callback = notebook_handler

    # Run phase shell
    print(Feedback.phase_intro(phase_name, machine.name))
    print(f"{C.DIM}{phase.get_briefing()}{C.RST}")
    print(f"{C.DIM}type 'help' for commands, 'exit' to leave, 'kōan' for wisdom{C.RST}")
    print(f"{C.DIM}checkpoints: {phase.get_progress()[0]}/{phase.get_progress()[1]}{C.RST}\n")

    # Set up autocomplete for shell commands
    shell_commands = [
        "ls", "cat", "cd", "pwd", "find", "grep", "head", "tail",
        "echo", "whoami", "id", "uname", "chmod", "mkdir", "touch",
        "stat", "wc", "sort", "uniq",
        "nmap", "gobuster", "curl", "ssh", "sqlmap",
        "notebook", "nb", "report", "hints", "status", "kōan", "koan",
        "exit", "help",
    ]
    def complete(text, state):
        if state == 0:
            readline.set_completer_delims(' \t\n')
            matches = [c for c in shell_commands if c.startswith(text)]
            readline.matches = matches
        return readline.matches[state] if state < len(readline.matches) else None
    readline.set_completer(complete)

    while True:
        try:
            done, total = phase.get_progress()
            prompt = f"{C.CYN}[{machine.name}:{phase_name}]{C.RST} {C.GRN}ft${C.RST} "
            raw = input(prompt).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not raw:
            continue

        if raw.lower() == "exit":
            break

        if raw.lower() == "kōan" or raw.lower() == "koan":
            print(Feedback.get_koan())
            continue

        if raw.lower() == "hints":
            hint = phase.get_hint()
            print(f"  {C.YEL}>{hint}{C.RST}")
            continue

        if raw.lower() == "status":
            done, total = phase.get_progress()
            print(f"\n  phase: {phase_name} | checkpoints: {done}/{total}")
            for cp in phase.checkpoints:
                status = f"{C.GRN}✓{C.RST}" if cp.completed else f"{C.RED}·{C.RST}"
                print(f"    {status} {cp.description}")
            print()
            continue

        if raw.lower() == "notebook" or raw.lower() == "nb":
            print(notebook.show())
            continue

        if raw.lower() == "report":
            print(notebook.generate_report())
            continue

        result = shell.execute(raw)
        if result == "__EXIT__":
            break
        if result:
            print(result)

        # Check if phase is now complete
        if phase.is_complete():
            done, total = phase.get_progress()
            points = phase.get_points_earned()
            print(Feedback.phase_complete(phase_name, done, total, points))
            # Save notebook
            game_state.save_notebook(machine.id, notebook.to_dict())
            break

    # Save state
    game_state.save_notebook(machine.id, notebook.to_dict())
    return phase.is_complete()


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN CONTROLLER
# ═══════════════════════════════════════════════════════════════════════════════
class FastTrack:
    def __init__(self):
        self.state = GameState()
        self.registry = build_registry()

    def run(self):
        self._banner()
        while True:
            try:
                lvl = self.state.data["current_machine"]
                raw = input(f"{C.CYN}[{lvl}]{C.RST} {C.BOLD}fasttrack>{C.RST} ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                self.state.save()
                break

            if not raw:
                continue

            cmd = raw.split()[0].lower()
            args = raw.split()[1:]

            if cmd in ("help", "?"):
                self._help()
            elif cmd in ("machines", "boxes", "ls"):
                self._list_machines()
            elif cmd in ("status", "info"):
                self._status()
            elif cmd in ("play", "hack", "start"):
                self._play(args[0] if args else None)
            elif cmd in ("select", "pick"):
                self._select()
            elif cmd in ("flags", "loot"):
                self._flags()
            elif cmd in ("report",):
                self._report()
            elif cmd in ("save",):
                self.state.save()
                print(f"{C.GRN}saved.{C.RST}")
            elif cmd in ("exit", "quit", "q"):
                self.state.save()
                print(f"\n  {C.DIM}The path continues. Until next time.{C.RST}\n")
                break
            elif cmd in ("reset",):
                self._reset()
            else:
                print(f"{C.RED}{cmd}: unknown command. type 'help'.{C.RST}")

    def _banner(self):
        print(f"""
{C.BOLD}{C.CYN}  ╔══════════════════════════════════════╗
  ║       FASTTRACK v4.0 — Hacking Koans  ║
  ║  Interactive Pentesting Methodology   ║
  ╚══════════════════════════════════════╝{C.RST}

  {C.DIM}"The exploit does not break the system.
   It reveals what the system already knew about itself."{C.RST}

  {C.DIM}type 'help' for commands{C.RST}
""")

    def _help(self):
        print(f"""
  {C.BOLD}commands:{C.RST}
    {C.GRN}play{C.RST} [machine]     start current or named machine
    {C.GRN}machines{C.RST}          list all machines
    {C.GRN}select{C.RST}             choose a machine
    {C.GRN}status{C.RST}             progress & points
    {C.GRN}flags{C.RST}              captured flags
    {C.GRN}report{C.RST}             view pentest report
    {C.GRN}save{C.RST}               save progress
    {C.GRN}exit{C.RST}               exit game

  {C.DIM}inside a machine shell:{C.RST}
    {C.GRN}hints{C.RST}             get next hint
    {C.GRN}status{C.RST}             phase checkpoints
    {C.GRN}kōan{C.RST}               contemplative wisdom
    {C.GRN}notebook{C.RST}           pentest notebook
    {C.GRN}report{C.RST}             generate report
""")

    def _list_machines(self):
        print(f"\n  {C.BOLD}machines:{C.RST}")
        for mid, machine in self.registry.list_all():
            done = self.state.is_machine_completed(mid)
            unlocked = self.registry.is_unlocked(mid, self.state.data["completed_machines"])
            if done:
                s = f"{C.GRN}[conquered]{C.RST}"
            elif unlocked:
                s = f"{C.YEL}[available]{C.RST}"
            else:
                s = f"{C.RED}[locked]{C.RST}"
            diff_color = machine.get_difficulty_color()
            print(f"    {mid}  {diff_color}{machine.difficulty.upper():8}{C.RST} {machine.name:15} {s}")
        print()

    def _status(self):
        d = self.state.data
        done = len(d["completed_machines"])
        total = len(self.registry.machines)
        bar_len = int((done / total) * 30) if total else 0
        bar = "█" * bar_len + "░" * (30 - bar_len)
        print(f"\n  {C.BOLD}progress:{C.RST}")
        print(f"    machines:  {done}/{total}")
        print(f"    points:    {d['total_points']}")
        print(f"    [{C.GRN}{bar}{C.RST}] {done}/{total}")
        if d["completed_machines"]:
            print(f"\n  {C.GRN}conquered:{C.RST}")
            for mid in d["completed_machines"]:
                m = self.registry.get(mid)
                if m:
                    print(f"    ✓ {m.name}")
        print()

    def _play(self, machine_id=None):
        if not machine_id:
            machine_id = self.state.data["current_machine"]

        machine = self.registry.get(machine_id)
        if not machine:
            print(f"{C.RED}machine not found: {machine_id}{C.RST}")
            return

        if self.state.is_machine_completed(machine_id):
            print(f"  {C.DIM}{machine.name} already conquered.{C.RST}")
            return

        if not self.registry.is_unlocked(machine_id, self.state.data["completed_machines"]):
            print(f"  {C.RED}{machine.name} is locked. Complete previous machines first.{C.RST}")
            return

        # Get or create phase progress
        progress = self.state.get_machine_progress(machine_id)
        current_phase = progress.get("current_phase", "recon")
        completed_phases = progress.get("completed_phases", [])

        # Show machine info
        print(f"\n  {C.BOLD}{machine.name}{C.RST} ({machine.difficulty})")
        print(f"  {C.DIM}{machine.description}{C.RST}")
        print(f"  target: {machine.target_ip}")
        print(f"  attack path:")
        print(machine.attack_path.describe())
        print()

        # Play through phases
        phase_order = machine.get_phase_order()
        phase_idx = phase_order.index(current_phase) if current_phase in phase_order else 0

        while phase_idx < len(phase_order):
            phase_name = phase_order[phase_idx]

            if phase_name in completed_phases:
                phase_idx += 1
                continue

            print(f"\n  {C.BOLD}--- Phase: {phase_name.upper()} ---{C.RST}")
            success = run_machine_shell(machine, phase_name, self.state, self.registry)

            if success:
                completed_phases.append(phase_name)
                self.state.set_machine_progress(machine_id, {
                    "current_phase": phase_order[phase_idx + 1] if phase_idx + 1 < len(phase_order) else "done",
                    "completed_phases": completed_phases,
                })
                self.state.save()
                phase_idx += 1
            else:
                # Player exited without completing — save progress
                self.state.set_machine_progress(machine_id, {
                    "current_phase": phase_name,
                    "completed_phases": completed_phases,
                })
                self.state.save()
                break

        # Check if all phases complete
        if len(completed_phases) >= len(phase_order):
            points = machine.get_points_possible()
            self.state.complete_machine(machine_id, points)
            self.state.data["current_machine"] = self._next_machine_id(machine_id)
            self.state.save()
            print(Feedback.machine_complete(machine.name))

    def _select(self):
        self._list_machines()
        try:
            choice = input("  select machine id (e.g. box_01): ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if choice in self.registry.machines:
            self.state.data["current_machine"] = choice
            self._play(choice)
        else:
            print(f"{C.RED}invalid machine: {choice}{C.RST}")

    def _flags(self):
        d = self.state.data
        if not d["completed_machines"]:
            print(f"  {C.DIM}no machines conquered yet.{C.RST}\n")
            return
        print(f"\n  {C.BOLD}captured flags:{C.RST}")
        for mid in d["completed_machines"]:
            machine = self.registry.get(mid)
            if machine:
                if machine.flag_user:
                    print(f"    {C.GRN}[user]{C.RST} {machine.flag_user}")
                if machine.flag_root:
                    print(f"    {C.GRN}[root]{C.RST} {machine.flag_root}")
        print()

    def _report(self):
        d = self.state.data
        if not d["completed_machines"]:
            print(f"  {C.DIM}no reports available.{C.RST}\n")
            return
        for mid in d["completed_machines"]:
            nb_data = d["notebooks"].get(mid)
            if nb_data:
                nb = ArtifactNotebook.from_dict(nb_data)
                print(nb.generate_report())

    def _reset(self):
        try:
            confirm = input("  reset all progress? (yes/no): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if confirm == "yes":
            self.state.data = self.state._defaults()
            self.state.save()
            print(f"{C.GRN}progress reset.{C.RST}")
        else:
            print("  cancelled.")

    def _next_machine_id(self, current_id):
        nxt = self.registry.get_next(current_id)
        return nxt.id if nxt else current_id


# ═══════════════════════════════════════════════════════════════════════════════
# ENTRY
# ═══════════════════════════════════════════════════════════════════════════════
def main():
    """Entry point for console_scripts."""
    try:
        FastTrack().run()
    except KeyboardInterrupt:
        print(f"\n{C.GRN}The path continues.{C.RST}")
        sys.exit(0)


if __name__ == "__main__":
    main()
