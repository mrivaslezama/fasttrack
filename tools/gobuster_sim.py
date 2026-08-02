import shlex
import random
import time


class GobusterSimulator:
    def __init__(self, name, machine_context):
        self.name = name
        self.context = machine_context

    def run(self, args):
        try:
            tokens = shlex.split(args)
        except ValueError:
            return self._usage()

        url = None
        wordlist = None
        extensions = []
        threads = 10
        mode = None
        status_blacklist = []
        status_whitelist = []

        i = 0
        while i < len(tokens):
            tok = tokens[i]
            if tok in ("dir", "dns", "vhost"):
                mode = tok
            elif tok == "-u" and i + 1 < len(tokens):
                i += 1
                url = tokens[i]
            elif tok == "-w" and i + 1 < len(tokens):
                i += 1
                wordlist = tokens[i]
            elif tok == "-x" and i + 1 < len(tokens):
                i += 1
                extensions = [e.strip() for e in tokens[i].split(",")]
            elif tok == "-t" and i + 1 < len(tokens):
                i += 1
                try:
                    threads = int(tokens[i])
                except ValueError:
                    pass
            elif tok == "--wildcard":
                pass
            elif tok == "-b" and i + 1 < len(tokens):
                i += 1
                status_blacklist = [int(x) for x in tokens[i].split(",")]
            elif tok == "--wildcard-forced":
                pass
            i += 1

        if not mode:
            return self._usage()

        if not url:
            return self._usage()

        directories = self.context.get("directories", [])

        scan_time = round(random.uniform(1.0, 15.0), 2)
        lines = []

        lines.append(f"===============================================================")
        lines.append(f"Gobuster v3.6")
        lines.append(f"by OJ Reeves (@TheColonial) & Christian Mehlmauer (@firefart)")
        lines.append(f"===============================================================")
        lines.append(f"[+] Url:             {url}")
        lines.append(f"[+] Method:          GET")
        lines.append(f"[+] Threads:         {threads}")
        if extensions:
            lines.append(f"[+] Extensions:      {', '.join(extensions)}")
        lines.append(f"[+] Wordlist:        {wordlist or 'default-wordlist.txt'}")
        lines.append(f"[+] Status codes:    {status_blacklist if status_blacklist else '200,204,301,302,307,401,403'}")
        lines.append(f"[+] Timeout:         10s")
        lines.append(f"===============================================================")
        lines.append(f"Starting gobuster in directory enumeration mode")
        lines.append(f"===============================================================")
        lines.append(f"")

        found = 0
        for entry in directories:
            path = entry.get("path", "")
            status = entry.get("status_code", 200)
            size = entry.get("size", 0)

            if extensions:
                if not any(path.endswith("." + ext) for ext in extensions) and "/" not in path.rstrip("/").split("/")[-1]:
                    base_path = path.rstrip("/")
                    for ext in extensions:
                        dir_entry = {
                            "path": base_path + "." + ext,
                            "status_code": status,
                            "size": size
                        }
                        lines.append(f"/{dir_entry['path'].strip('/')}     (Status: {dir_entry['status_code']}) [Size: {dir_entry['size']}]")
                        found += 1
                    continue

            if status not in status_blacklist:
                lines.append(f"/{path.strip('/')}     (Status: {status}) [Size: {size}]")
                found += 1

        lines.append(f"")
        lines.append(f"===============================================================")
        lines.append(f"Finished")
        lines.append(f"===============================================================")

        return "\n".join(lines)

    def _usage(self):
        return (
            "Usage:\n"
            "  gobuster dir [flags]\n"
            "  gobuster dns [flags]\n"
            "  gobuster vhost [flags]\n"
            "\n"
            "Flags:\n"
            "  -u, --url string       The target URL (required)\n"
            "  -w, --wordlist string  Path to the wordlist\n"
            "  -x, --extensions string File extensions to search for\n"
            "  -t, --threads int      Number of concurrent threads (default 10)\n"
            "  -b, --exclude status   Status codes to exclude\n"
        )
