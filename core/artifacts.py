from datetime import datetime


class ArtifactEntry:
    """A single discovery in the pentest notebook."""

    def __init__(self, category, detail, evidence="", command=""):
        self.timestamp = datetime.now().isoformat()
        self.category = category
        self.detail = detail
        self.evidence = evidence
        self.command = command

    def format(self, index):
        """Format for display."""
        return (
            f"  [{self.category.upper()}] #{index}\n"
            f"    {self.detail}\n"
            f"    evidence: {self.evidence[:80]}{'...' if len(self.evidence) > 80 else ''}\n"
            f"    command:  {self.command}"
        )


class ArtifactNotebook:
    """Player's pentest notes for a machine. Mirrors real documentation."""

    def __init__(self, machine_id, machine_name):
        self.machine_id = machine_id
        self.machine_name = machine_name
        self.entries = []
        self.credentials = []
        self.flags = []
        self.commands_log = []
        self.phases_completed = []

    def add_entry(self, category, detail, evidence="", command=""):
        """Add a discovery to the notebook."""
        entry = ArtifactEntry(category, detail, evidence, command)
        self.entries.append(entry)
        return entry

    def add_credential(self, username, password, source):
        """Record discovered credentials."""
        self.credentials.append((username, password, source))

    def add_flag(self, flag_type, flag_value):
        """Record a captured flag."""
        self.flags.append((flag_type, flag_value))

    def log_command(self, cmd, args, result_preview=""):
        """Log a command execution."""
        self.commands_log.append((cmd, " ".join(args), result_preview[:100]))

    def get_entries_by_category(self, category):
        """Filter entries by category."""
        return [e for e in self.entries if e.category == category]

    def show(self):
        """Display the notebook contents."""
        if not self.entries and not self.credentials and not self.flags:
            return "  Notebook is empty. Start discovering things."

        lines = [f"\n  === PENTEST NOTEBOOK: {self.machine_name} ===\n"]

        if self.entries:
            lines.append("  --- Discoveries ---")
            for i, entry in enumerate(self.entries, 1):
                lines.append(entry.format(i))
            lines.append("")

        if self.credentials:
            lines.append("  --- Credentials Found ---")
            for user, pwd, src in self.credentials:
                lines.append(f"    {user}:{pwd} (from {src})")
            lines.append("")

        if self.flags:
            lines.append("  --- Flags Captured ---")
            for ftype, fval in self.flags:
                lines.append(f"    [{ftype}] {fval}")
            lines.append("")

        return "\n".join(lines)

    def generate_report(self):
        """Generate a structured pentest report."""
        lines = [
            f"\n{'=' * 60}",
            f"  PENTEST REPORT: {self.machine_name}",
            f"{'=' * 60}\n",
            f"  1. EXECUTIVE SUMMARY",
            f"  {'-' * 40}",
            f"  Target: {self.machine_name} ({self.machine_id})",
            f"  Findings: {len(self.entries)} discoveries",
            f"  Credentials: {len(self.credentials)} sets found",
            f"  Flags: {len(self.flags)} captured",
            f"  Commands executed: {len(self.commands_log)}",
            f"",
        ]

        categories = {}
        for entry in self.entries:
            categories.setdefault(entry.category, []).append(entry)

        section_num = 2
        for cat in ["recon", "enum", "vuln", "exploit", "privesc", "credential", "flag"]:
            if cat in categories:
                lines.append(f"  {section_num}. {cat.upper()} FINDINGS")
                lines.append(f"  {'-' * 40}")
                for entry in categories[cat]:
                    lines.append(f"    - {entry.detail}")
                    if entry.evidence:
                        lines.append(f"      evidence: {entry.evidence[:60]}")
                lines.append("")
                section_num += 1

        if self.credentials:
            lines.append(f"  {section_num}. CREDENTIALS")
            lines.append(f"  {'-' * 40}")
            for user, pwd, src in self.credentials:
                lines.append(f"    {user} : {pwd} (source: {src})")
            lines.append("")
            section_num += 1

        lines.append(f"  {section_num}. REMEDIATION")
        lines.append(f"  {'-' * 40}")
        lines.append("  - Review all identified vulnerabilities")
        lines.append("  - Apply patches and updates")
        lines.append("  - Implement input validation")
        lines.append("  - Remove default credentials")
        lines.append(f"\n{'=' * 60}")
        lines.append(f"  END OF REPORT")
        lines.append(f"{'=' * 60}\n")

        return "\n".join(lines)

    def to_dict(self):
        """Serialize for JSON persistence."""
        return {
            "machine_id": self.machine_id,
            "machine_name": self.machine_name,
            "entries": [
                {
                    "timestamp": e.timestamp,
                    "category": e.category,
                    "detail": e.detail,
                    "evidence": e.evidence,
                    "command": e.command,
                }
                for e in self.entries
            ],
            "credentials": self.credentials,
            "flags": self.flags,
            "commands_log": self.commands_log,
            "phases_completed": self.phases_completed,
        }

    @classmethod
    def from_dict(cls, data):
        """Deserialize from JSON."""
        nb = cls(data["machine_id"], data["machine_name"])
        for ed in data.get("entries", []):
            entry = ArtifactEntry(
                ed["category"], ed["detail"], ed.get("evidence", ""), ed.get("command", "")
            )
            entry.timestamp = ed.get("timestamp", "")
            nb.entries.append(entry)
        nb.credentials = data.get("credentials", [])
        nb.flags = data.get("flags", [])
        nb.commands_log = data.get("commands_log", [])
        nb.phases_completed = data.get("phases_completed", [])
        return nb
