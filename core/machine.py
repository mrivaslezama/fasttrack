"""Machine definition system for FastTrack v4.0.

Defines the core classes for representing pentesting challenge scenarios:
- AttackPath: The intended solution chain for validation
- Machine: A complete pentesting challenge with phases, flags, and configuration
- MachineRegistry: Registry of all available machines
"""

import os


class AttackPath:
    """The intended solution chain. Used for validation, not shown to player."""

    def __init__(self):
        self.steps = []  # list of (action_type, detail) tuples

    def add_step(self, action_type, detail):
        """
        action_type: str - e.g. "scan", "enum", "vuln", "exploit", "privesc", "flag"
        detail: str - e.g. "nmap reveals port 80, 22"
        """
        self.steps.append((action_type, detail))

    def describe(self):
        """Return human-readable attack path."""
        lines = []
        for i, (atype, detail) in enumerate(self.steps, 1):
            lines.append(f"  {i}. [{atype.upper()}] {detail}")
        return "\n".join(lines)


class Machine:
    """A complete pentesting challenge (like an HTB box)."""

    def __init__(self, id, name, difficulty, os_type, description, attack_vectors=None,
                 target_ip="10.10.10.1", flag_user="", flag_root=""):
        """
        id: str - unique identifier like "box_01"
        name: str - display name like "Pitstop"
        difficulty: str - "easy", "medium", "hard"
        os_type: str - "linux" or "windows"
        description: str - flavor text / scenario description
        attack_vectors: list[str] - e.g. ["vulnerable_versions", "misconfigurations"]
        target_ip: str - simulated target IP
        flag_user: str - user flag string
        flag_root: str - root flag string
        """
        self.id = id
        self.name = name
        self.difficulty = difficulty
        self.os_type = os_type
        self.description = description
        self.attack_vectors = attack_vectors or []
        self.target_ip = target_ip
        self.flag_user = flag_user
        self.flag_root = flag_root
        self.phases = {}  # phase_name -> PentestPhase instance (set later)
        self.attack_path = AttackPath()  # populated by machine definition
        self.filesystem_setup = None  # callable(fs) to set up the virtual FS
        self.shell_hooks = {}  # phase_name -> callable(cmd, args, result, state)
        self.tools_allowed = []  # list of tool names allowed in this machine
        self.hints = {}  # phase_name -> list[str] of general phase hints

    def set_phase(self, phase_name, phase_instance):
        """Register a phase for this machine."""
        self.phases[phase_name] = phase_instance

    def get_phase_order(self):
        """Return ordered list of phase names that exist for this machine."""
        try:
            from core.checkpoint import PHASE_ORDER
            return [p for p in PHASE_ORDER if p in self.phases]
        except ImportError:
            return list(self.phases.keys())

    def get_difficulty_color(self):
        """Return ANSI color code for difficulty."""
        colors = {"easy": "\033[32m", "medium": "\033[33m", "hard": "\033[31m"}
        return colors.get(self.difficulty, "\033[37m")

    def get_points_possible(self):
        """Total points across all phases."""
        total = 0
        for phase in self.phases.values():
            if hasattr(phase, 'checkpoints'):
                total += sum(cp.points for cp in phase.checkpoints)
        return total

    def describe(self):
        """Return machine info string."""
        diff_color = self.get_difficulty_color()
        rst = "\033[0m"
        lines = [
            f"  {diff_color}{self.difficulty.upper()}{rst} | {self.os_type.upper()} | {self.name}",
            f"  {self.description}",
            f"  target: {self.target_ip}",
            f"  vectors: {', '.join(self.attack_vectors)}",
        ]
        return "\n".join(lines)


class MachineRegistry:
    """Registry of all available machines."""

    def __init__(self):
        self.machines = {}  # machine_id -> Machine
        self.order = []     # ordered machine_ids

    def register(self, machine):
        """Register a machine."""
        self.machines[machine.id] = machine
        self.order.append(machine.id)

    def get(self, machine_id):
        return self.machines.get(machine_id)

    def get_next(self, current_id):
        """Return the next machine after current_id."""
        if current_id in self.order:
            idx = self.order.index(current_id)
            if idx + 1 < len(self.order):
                return self.machines[self.order[idx + 1]]
        return None

    def get_first(self):
        if self.order:
            return self.machines[self.order[0]]
        return None

    def list_all(self):
        """Return list of (machine_id, Machine) in order."""
        return [(mid, self.machines[mid]) for mid in self.order]

    def is_unlocked(self, machine_id, completed_machines):
        """Check if a machine is unlocked based on completed machines."""
        if machine_id not in self.order:
            return False
        idx = self.order.index(machine_id)
        if idx == 0:
            return True
        prev_id = self.order[idx - 1]
        return prev_id in completed_machines
