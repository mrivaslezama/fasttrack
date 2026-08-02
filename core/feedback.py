"""Koans-style contemplative feedback system for FastTrack v4.0."""

import random


class Feedback:
    """Koans-style contemplative feedback after completing phases."""

    # Phase-specific success messages (contemplative, Zen-like)
    PHASE_SUCCESS = {
        "recon": [
            "The target reveals itself through silence. You have mapped the terrain.",
            "Before the storm, there is calm. Your recon is that calm.",
            "To know the enemy, you must first know the landscape.",
        ],
        "enum": [
            "Every service tells a story. You have listened well.",
            "The port is not the door. The port is the whisper of what lies behind it.",
            "Enumeration is patience made actionable. You have been patient.",
        ],
        "vuln_assess": [
            "You see the cracks others walk past. This is the way.",
            "The vulnerability was always there. You simply chose to look.",
            "A weakness named is a weakness conquered.",
        ],
        "exploit": [
            "The door opens. But the journey is not over.",
            "The exploit is not force. It is knowledge applied with precision.",
            "What was locked is now open. What was hidden is now seen.",
        ],
        "privesc": [
            "From lowly user to root. The mountain was climbed one step at a time.",
            "The highest privilege was always one binary away.",
            "Root is not a destination. It is a state of understanding.",
        ],
        "report": [
            "A finding undocumented is a finding unrealized. You have spoken truth.",
            "The report is the proof that you were here.",
            "Knowledge shared is knowledge multiplied. Your report endures.",
        ],
    }

    # Failure/incomplete messages
    PHASE_INCOMPLETE = {
        "recon": "You rushed past shadows. Re-examine what you have not yet seen.",
        "enum": "A closed door is not a wall. Enumeration is patience made actionable.",
        "vuln_assess": "The vulnerability was in front of you. Slow down. Read the banners.",
        "exploit": "An exploit is not a guess. It is knowledge applied with precision.",
        "privesc": "Root is not given. It is earned through enumeration.",
        "report": "The best hackers are the best communicators. Write it down.",
    }

    # Machine completion messages
    MACHINE_COMPLETE = [
        "The box is conquered. But the path continues. Each machine is a new koan.",
        "You have walked the path from recon to root. This is the way.",
        "The machine falls. Your methodology endures. Onward.",
    ]

    # Game over / enlightenment
    ENLIGHTENMENT = [
        "You have completed all machines. The path to enlightenment is complete.",
        "Every vulnerability you found, every flag you captured — this is the practice.",
        "The master has failed more times than the beginner has tried. You have mastered.",
    ]

    @classmethod
    def phase_complete(cls, phase_name, checkpoints_hit, total_checkpoints, points):
        """Generate contemplative feedback for completing a phase."""
        ratio = checkpoints_hit / total_checkpoints if total_checkpoints > 0 else 0

        messages = cls.PHASE_SUCCESS.get(phase_name, ["Phase complete."])
        msg = random.choice(messages)

        result = f"\n  {msg}\n"
        if ratio < 1.0:
            result += f"  {checkpoints_hit}/{total_checkpoints} objectives completed.\n"
            result += f"  {cls.PHASE_INCOMPLETE.get(phase_name, 'The unexamined path is the one not taken.')}\n"
        else:
            result += f"  All {total_checkpoints} objectives completed. +{points} points.\n"

        return result

    @classmethod
    def phase_intro(cls, phase_name, machine_name):
        """Generate intro text for entering a phase."""
        intros = {
            "recon": f"  Entering RECON phase for {machine_name}.\n  Before you act, you must understand.",
            "enum": f"  Entering ENUMERATION phase.\n  Map every service. Leave no port unturned.",
            "vuln_assess": f"  Entering VULNERABILITY ASSESSMENT.\n  Find the weakness. Name it.",
            "exploit": f"  Entering EXPLOITATION phase.\n  The door is before you. Find the key.",
            "privesc": f"  Entering PRIVILEGE ESCALATION.\n  You have a foothold. Now climb.",
            "report": f"  Entering REPORTING phase.\n  Document everything. This is how findings become real.",
        }
        return intros.get(phase_name, f"  Entering {phase_name} phase.")

    @classmethod
    def machine_complete(cls, machine_name):
        """Generate message for completing an entire machine."""
        msg = random.choice(cls.MACHINE_COMPLETE)
        return f"\n  {'='*50}\n  {msg}\n  Machine '{machine_name}' conquered.\n  {'='*50}\n"

    @classmethod
    def enlightenment(cls):
        """Generate message for completing all machines."""
        return "\n  ".join(cls.ENLIGHTENMENT)

    @classmethod
    def get_koan(cls):
        """Return a random contemplative koan for the 'koan' command."""
        koans = [
            "The password is not the vulnerability. The assumption that it is secure — that is the vulnerability.",
            "A port open is a question asked. A port closed is a question unanswered.",
            "The exploit does not break the system. It reveals what the system already knew about itself.",
            "You cannot escalate what you have not yet enumerated.",
            "The flag is not the goal. The methodology is the goal.",
            "In the world of bits, the only constant is change. Patches come. Versions update. But misconfigurations endure.",
            "The root shell is not power. It is responsibility.",
            "What is hidden behind the filter? The filter itself.",
            "The SSRF does not reach the internal network. It reveals that the internal network was always reachable.",
            "To exploit a race condition, you must be both fast and patient.",
        ]
        return f"\n  \033[2m{random.choice(koans)}\033[0m\n"
