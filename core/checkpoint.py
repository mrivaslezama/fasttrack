"""Checkpoint and phase system for FastTrack v4.0.

Inspired by Ruby Koans — progressive, test-driven learning where each
checkpoint is a mini-koan that the player must satisfy through commands.
"""

from abc import ABC, abstractmethod


PHASE_ORDER = ["recon", "enum", "vuln_assess", "exploit", "privesc", "report"]


class Checkpoint:
    """A single objective the player must achieve (like one Ruby Koan test)."""

    def __init__(
        self,
        id,
        description,
        hint_tier_1,
        hint_tier_2,
        hint_tier_3,
        validation_fn,
        points=50,
        required_tools=None,
    ):
        """
        Args:
            id: Unique identifier like "enum.1".
            description: What the player must do.
            hint_tier_1: Gentle nudge (shown after 1 'koan' call).
            hint_tier_2: More specific (shown after 2).
            hint_tier_3: Nearly the answer (shown after 3).
            validation_fn: callable(state_dict) -> bool — checks if checkpoint
                is achieved.
            points: Points awarded when completed.
            required_tools: Tools the player should use (for hints).
        """
        self.id = id
        self.description = description
        self.hint_tier_1 = hint_tier_1
        self.hint_tier_2 = hint_tier_2
        self.hint_tier_3 = hint_tier_3
        self.validation_fn = validation_fn
        self.points = points
        self.required_tools = required_tools or []
        self.completed = False
        self.commands_used = []
        self.hint_level = 0  # 0 = no hints, 1 = tier_1, 2 = tier_2, 3 = tier_3

    def check(self, state):
        """Validate if this checkpoint is achieved. Returns bool."""
        if self.completed:
            return True
        try:
            if self.validation_fn(state):
                self.completed = True
                return True
        except Exception:
            pass
        return False

    def get_hint(self):
        """Return next progressive hint (Koans-style escalation)."""
        self.hint_level = min(self.hint_level + 1, 3)
        hints = {1: self.hint_tier_1, 2: self.hint_tier_2, 3: self.hint_tier_3}
        return hints.get(self.hint_level, self.hint_tier_3)

    def record_command(self, cmd, args):
        """Track commands used for reporting."""
        self.commands_used.append({"cmd": cmd, "args": args})

    def reset(self):
        """Reset for replay."""
        self.completed = False
        self.commands_used = []
        self.hint_level = 0


class PentestPhase(ABC):
    """Abstract phase of a machine. Each phase contains ordered checkpoints."""

    def __init__(self, phase_name, machine_context):
        """
        Args:
            phase_name: One of PHASE_ORDER.
            machine_context: Shared state about the machine (target_ip, services, etc.).
        """
        self.phase_name = phase_name
        self.context = machine_context
        self.checkpoints = []  # ordered list of Checkpoint
        self.state = {}  # mutable state that validation_fn reads from
        self._setup_checkpoints()

    @abstractmethod
    def _setup_checkpoints(self):
        """Define the ordered checkpoints for this phase."""
        ...

    @abstractmethod
    def get_briefing(self):
        """Return the phase's intro text (what the player needs to do)."""
        ...

    def get_current_checkpoint(self):
        """Return the first incomplete checkpoint."""
        for cp in self.checkpoints:
            if not cp.completed:
                return cp
        return None

    def evaluate(self, cmd, args, result):
        """Called after every shell command. Check all incomplete checkpoints."""
        newly_completed = []
        for cp in self.checkpoints:
            if not cp.completed:
                cp.record_command(cmd, args)
                if cp.check(self.state):
                    newly_completed.append(cp)
        return newly_completed

    def is_complete(self):
        """All checkpoints done?"""
        return all(cp.completed for cp in self.checkpoints)

    def get_progress(self):
        """Return (completed_count, total_count)."""
        done = sum(1 for cp in self.checkpoints if cp.completed)
        return done, len(self.checkpoints)

    def get_hint(self):
        """Get hint for current (first incomplete) checkpoint."""
        cp = self.get_current_checkpoint()
        if cp:
            return cp.get_hint()
        return "All objectives complete. Proceed to the next phase."

    def get_completed_checkpoints(self):
        return [cp for cp in self.checkpoints if cp.completed]

    def get_points_earned(self):
        return sum(cp.points for cp in self.checkpoints if cp.completed)

    def reset(self):
        for cp in self.checkpoints:
            cp.reset()
        self.state = {}


class PhaseResult:
    """Result of completing a phase."""

    def __init__(self, phase_name, checkpoints_hit, total_checkpoints, points_earned):
        self.phase_name = phase_name
        self.checkpoints_hit = checkpoints_hit
        self.total_checkpoints = total_checkpoints
        self.points_earned = points_earned
        self.complete = checkpoints_hit == total_checkpoints
