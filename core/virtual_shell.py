"""Plugin-based virtual shell for FastTrack v4.0 hacking training game.

Routes commands to tool simulators or built-in handlers. All command parsing
goes through this module.
"""

from abc import ABC, abstractmethod
from core.virtual_fs import VirtualFS


class ToolSimulator(ABC):
    """Base class for simulated security tools."""

    def __init__(self, name, machine_context):
        self.name = name
        self.context = machine_context  # dict with target_ip, services, filesystem, etc.

    @abstractmethod
    def run(self, args):
        """Execute the tool with given args. Returns output string."""
        ...

    def help(self):
        """Return usage string."""
        return f"usage: {self.name} [options]"


class VirtualShell:
    """Command parser with tool plugin system."""

    BUILTIN_COMMANDS = [
        "ls", "cat", "find", "grep", "head", "tail", "cd", "pwd",
        "echo", "whoami", "id", "uname", "chmod", "mkdir", "touch",
        "stat", "wc", "sort", "uniq",
        "help", "exit", "notebook", "koan", "koan",
    ]

    def __init__(self, fs, env=None, machine_context=None, on_command=None):
        self.fs = fs
        self.env = env or {}
        self.context = machine_context or {}
        self.tool_registry = {}  # name -> ToolSimulator
        self._on_command = on_command  # hook(cmd, args, result)
        self.history = []

    def register_tool(self, tool):
        """Register a tool simulator."""
        self.tool_registry[tool.name] = tool

    def register_tools(self, tools):
        """Register multiple tools."""
        for tool in tools:
            self.register_tool(tool)

    def execute(self, raw):
        """Parse and execute a command line."""
        raw = raw.strip()
        if not raw:
            return ""
        self.history.append(raw)

        # Handle pipes
        if "|" in raw:
            return self._pipe(raw)

        # Handle semicolons
        if ";" in raw:
            results = []
            for part in raw.split(";"):
                r = self.execute(part.strip())
                if r:
                    results.append(r)
            return "\n".join(results)

        # Handle &&
        if "&&" in raw:
            left, right = raw.split("&&", 1)
            r = self.execute(left.strip())
            if r and "error" not in r.lower() and "not found" not in r.lower():
                return r + "\n" + self.execute(right.strip())
            return r

        # Parse tokens
        try:
            import shlex
            tokens = shlex.split(raw)
        except ValueError:
            tokens = raw.split()
        if not tokens:
            return ""

        cmd = tokens[0].lower()
        args = tokens[1:]

        # Route command
        result = self._dispatch(cmd, args)

        # Fire hook
        if self._on_command:
            self._on_command(cmd, args, result)

        return result

    def _pipe(self, raw):
        parts = raw.split("|")
        data = ""
        for part in parts:
            data = self.execute(part.strip())
        return data

    def _dispatch(self, cmd, args):
        # Check builtins first
        builtin = self._get_builtin(cmd)
        if builtin:
            try:
                return builtin(args)
            except Exception as e:
                return f"\033[31merror: {e}\033[0m"

        # Check tool registry
        if cmd in self.tool_registry:
            try:
                args_str = " ".join(args)
                return self.tool_registry[cmd].run(args_str)
            except Exception as e:
                return f"\033[31m{cmd}: {e}\033[0m"

        # Check if it's a known tool name but not available for this machine
        known_tools = ["nmap", "gobuster", "curl", "ssh", "nikto", "sqlmap",
                       "enum4linux", "snmpwalk", "hashcat", "john", "linpeas"]
        if cmd in known_tools:
            return f"\033[31m{cmd}: command not available for this machine\033[0m"

        # Try to execute as a file from the filesystem (SUID binaries, scripts, etc.)
        file_result = self._try_execute_file(cmd, args)
        if file_result is not None:
            return file_result

        return f"\033[31m{cmd}: command not found\033[0m"

    def _try_execute_file(self, cmd, args):
        """Try to execute a file from the filesystem (for SUID binaries, scripts)."""
        # Resolve the command path
        if "/" in cmd:
            path = cmd
        else:
            # Search PATH
            path = None
            for dir_name in ["/usr/bin", "/usr/local/bin", "/bin", "/opt"]:
                candidate = f"{dir_name}/{cmd}"
                node = self.fs._resolve(candidate)
                if node and not node.is_dir:
                    path = candidate
                    break
        if not path:
            return None
        node = self.fs._resolve(path)
        if not node or node.is_dir:
            return None
        # Check execute permission
        if len(node.perms) >= 10 and node.perms[3] == 'x' or node.perms[3] == 's':
            # Simulate execution - return a basic result
            return f"[simulated execution of {path}]"
        return None

    def _get_builtin(self, cmd):
        """Return the builtin handler for cmd, or None."""
        builtins = {
            "ls": self._ls, "cat": self._cat, "find": self._find,
            "grep": self._grep, "head": self._head, "tail": self._tail,
            "cd": self._cd, "pwd": self._pwd, "echo": self._echo,
            "whoami": self._whoami, "id": self._id, "uname": self._uname,
            "chmod": self._chmod, "mkdir": self._mkdir, "touch": self._touch,
            "stat": self._stat, "wc": self._wc, "sort": self._sort, "uniq": self._uniq,
            "help": self._help, "exit": self._exit,
            "notebook": self._notebook,
            "koan": self._koan, "koan": self._koan,
        }
        return builtins.get(cmd)

    # -- Builtin command implementations ----------------------------------------

    def _ls(self, args):
        show_hidden, long_format, path = False, False, None
        for a in args:
            if a.startswith("-"):
                if "a" in a:
                    show_hidden = True
                if "l" in a:
                    long_format = True
            else:
                path = a
        items = self.fs.ls(path, show_hidden)
        if items is None:
            return f"ls: cannot access '{path}': No such file or directory"
        if not items:
            return ""
        if long_format:
            lines = []
            for name, is_dir, perms, owner, size in items:
                if is_dir:
                    lines.append(f"\033[2m{perms}  {owner:8}  {name}/\033[0m")
                elif "s" in perms:
                    lines.append(f"\033[31m{perms}  {owner:8}  {name}\033[0m")
                elif name.startswith("."):
                    lines.append(f"\033[2m{perms}  {owner:8}  {name}\033[0m")
                else:
                    lines.append(f"{perms}  {owner:8}  {name}")
            return "\n".join(lines)
        else:
            parts = []
            for name, is_dir, perms, owner, size in items:
                if is_dir:
                    parts.append(f"\033[2m{name}/\033[0m")
                elif "s" in perms:
                    parts.append(f"\033[31m{name}\033[0m")
                elif name.startswith("."):
                    parts.append(f"\033[2m{name}\033[0m")
                else:
                    parts.append(name)
            return "  ".join(parts)

    def _cat(self, args):
        if not args:
            return "cat: missing file operand"
        results = []
        for path in args:
            content = self.fs.cat(path)
            if content is not None:
                results.append(content)
            else:
                results.append(f"cat: {path}: No such file or directory")
        return "\n".join(results)

    def _find(self, args):
        start, np, pp = None, None, None
        i = 0
        while i < len(args):
            if args[i] == "-name" and i + 1 < len(args):
                np = args[i + 1]
                i += 2
            elif args[i] == "-perm" and i + 1 < len(args):
                pp = args[i + 1]
                # Strip leading dash from permission pattern (e.g., -4000 -> 4000)
                if pp.startswith("-"):
                    pp = pp[1:]
                i += 2
            elif args[i] == "-type" and i + 1 < len(args):
                i += 2  # skip type filter for now
            elif args[i] in ("-r", "-readable"):
                i += 1  # skip readable flag
            else:
                start = args[i]
                i += 1
        results = self.fs.find(np, pp, start)
        return "\n".join(r[0] for r in results[:20]) if results else ""

    def _grep(self, args):
        if not args:
            return "grep: missing pattern"
        recursive, pattern, path = False, args[0], None
        remaining = args[1:]
        if "-r" in remaining or "-i" in remaining:
            recursive = True
            remaining = [a for a in remaining if a not in ("-r", "-i")]
        if remaining:
            path = remaining[0]
        results = self.fs.grep(pattern, path)
        if not results:
            return ""
        lines = []
        for fname, content in results[:10]:
            t = content[:80] + "..." if len(content) > 80 else content
            lines.append(f"{fname}: {t}")
        return "\n".join(lines)

    def _head(self, args):
        n, path = 10, None
        i = 0
        while i < len(args):
            if args[i] == "-n" and i + 1 < len(args):
                n = int(args[i + 1])
                i += 2
            else:
                path = args[i]
                i += 1
        if not path:
            return "head: missing file"
        c = self.fs.cat(path)
        if c is None:
            return f"head: {path}: No such file"
        return "\n".join(c.split("\n")[:n])

    def _tail(self, args):
        n, path = 10, None
        i = 0
        while i < len(args):
            if args[i] == "-n" and i + 1 < len(args):
                n = int(args[i + 1])
                i += 2
            else:
                path = args[i]
                i += 1
        if not path:
            return "tail: missing file"
        c = self.fs.cat(path)
        if c is None:
            return f"tail: {path}: No such file"
        return "\n".join(c.split("\n")[-n:])

    def _cd(self, args):
        target = args[0] if args else "/"
        ok, resolved = self.fs.chdir(target)
        return "" if ok else f"cd: {target}: No such directory"

    def _pwd(self, _a):
        return self.fs.cwd_path

    def _echo(self, args):
        return " ".join(args).strip('"').strip("'")

    def _whoami(self, _a):
        return self.env.get("user", "root")

    def _id(self, _a):
        uid = self.env.get("uid", "0")
        user = self.env.get("user", "root")
        groups = self.env.get("groups", "root")
        return f"uid={uid}({user}) gid=0({groups}) groups=0({groups})"

    def _uname(self, args):
        if "-a" in args:
            os_info = self.context.get(
                "os_info", "Linux fasttrack 5.15.0 #1 SMP x86_64 GNU/Linux"
            )
            return os_info
        return "Linux"

    def _chmod(self, args):
        if len(args) < 2:
            return "chmod: missing operand"
        node = self.fs._resolve(args[1])
        if node:
            node.perms = args[0]
            return f"chmod: changed permissions of '{args[1]}'"
        return f"chmod: cannot access '{args[1]}': No such file"

    def _mkdir(self, args):
        if not args:
            return "mkdir: missing operand"
        for name in args:
            self.fs.touch(self.fs.cwd_path, name, is_dir=True)
        return ""

    def _touch(self, args):
        if not args:
            return "touch: missing operand"
        for name in args:
            self.fs.touch(self.fs.cwd_path, name)
        return ""

    def _stat(self, args):
        if not args:
            return "stat: missing file"
        info = self.fs.stat(args[0])
        if info:
            return (
                f"  File: {info['name']}\n"
                f"  Size: {info['size']}\t\tBlocks: 8\t\tIO Block: 4096\t"
                f"{'directory' if info['is_dir'] else 'regular file'}\n"
                f"Access: ({info['perms']})\tUid: ({info['owner']})\tGid: ({info['group']})"
            )
        return f"stat: cannot stat '{args[0]}': No such file"

    def _wc(self, args):
        if not args:
            return "wc: missing file"
        c = self.fs.cat(args[0])
        if c is None:
            return f"wc: {args[0]}: No such file"
        lines = len(c.split("\n"))
        words = len(c.split())
        chars = len(c)
        return f"  {lines}  {words}  {chars} {args[0]}"

    def _sort(self, args):
        if not args:
            return "sort: missing input"
        c = self.fs.cat(args[0])
        if c is None:
            return f"sort: {args[0]}: No such file"
        return "\n".join(sorted(c.split("\n")))

    def _uniq(self, args):
        if not args:
            return "uniq: missing input"
        c = self.fs.cat(args[0])
        if c is None:
            return f"uniq: {args[0]}: No such file"
        lines = c.split("\n")
        result = []
        prev = None
        for line in lines:
            if line != prev:
                result.append(line)
                prev = line
        return "\n".join(result)

    def _notebook(self, args):
        """Handle notebook commands -- delegated to the machine phase."""
        if hasattr(self, '_notebook_callback') and self._notebook_callback:
            return self._notebook_callback(args)
        return "notebook: not available in this context"

    def _koan(self, _a):
        """Return a contemplative koan."""
        from core.feedback import Feedback
        return Feedback.get_koan()

    def _help(self, _a):
        tools = (
            ", ".join(sorted(self.tool_registry.keys()))
            if self.tool_registry else "none"
        )
        return (
            "built-in commands:\n"
            "  ls [-la] [path]          list directory\n"
            "  cat <file>               read file\n"
            "  find [-name x] [-perm x] search files\n"
            "  grep <pattern> [-r]      search contents\n"
            "  head/tail [-n N] <file>  read file lines\n"
            "  stat <file>              file metadata\n"
            "  wc <file>                word/line count\n"
            "  cd <path>                change directory\n"
            "  pwd                      print working dir\n"
            "  chmod <perm> <file>      change permissions\n"
            "  whoami / id              user info\n"
            "  notebook <cmd>           pentest notebook\n"
            "  koan                     contemplative hint\n"
            "  help                     this help\n"
            "  exit                     leave shell\n\n"
            f"available tools: {tools}\n"
            "type 'help <tool>' for tool usage"
        )

    def _exit(self, _a):
        return "__EXIT__"
