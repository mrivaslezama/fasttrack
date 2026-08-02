import shlex
import random
import time


class NmapSimulator:
    def __init__(self, name, machine_context):
        self.name = name
        self.context = machine_context

    def run(self, args):
        try:
            tokens = shlex.split(args)
        except ValueError:
            return self._usage()

        target = None
        ports_arg = None
        scan_services = False
        scan_os = False
        aggressive = False
        all_ports = False
        timing = None

        i = 0
        while i < len(tokens):
            tok = tokens[i]
            if tok == "-sV":
                scan_services = True
            elif tok == "-sC":
                scan_services = True
            elif tok == "-O":
                scan_os = True
            elif tok == "-A":
                scan_services = True
                scan_os = True
                aggressive = True
            elif tok == "-p-":
                all_ports = True
            elif tok == "-p" and i + 1 < len(tokens):
                i += 1
                ports_arg = tokens[i]
            elif tok.startswith("-T"):
                try:
                    timing = int(tok[2:])
                except ValueError:
                    pass
            elif not tok.startswith("-"):
                target = tok
            i += 1

        if not target:
            return self._usage()

        services = self.context.get("services", {})
        os_info = self.context.get("os", "Linux 5.15")

        open_ports = sorted(services.keys()) if services else []

        if ports_arg:
            requested = self._parse_ports(ports_arg)
            open_ports = [p for p in open_ports if p in requested]
        elif not all_ports:
            open_ports = [p for p in open_ports if p <= 1024 or p in [8080, 8443, 3000, 5000, 8000, 9090, 27017]]

        scan_time = round(random.uniform(2.0, 25.0), 2)

        lines = []
        lines.append(f"Starting Nmap 7.94SVN ( https://nmap.org ) at {time.strftime('%Y-%m-%d %H:%M %Z')}")
        lines.append(f"Nmap scan report for {target}")
        lines.append(f"Host is up (0.{random.randint(10,99)}s latency).")
        lines.append("")

        if open_ports:
            lines.append("PORT     STATE SERVICE" + ("  VERSION" if scan_services else ""))
            lines.append("-" * (42 if scan_services else 30))
            for port in open_ports:
                svc = services.get(port, {})
                proto = svc.get("proto", "tcp")
                service = svc.get("service", "unknown")
                version = svc.get("version", "")
                port_str = f"{port}/{proto}"
                if scan_services and version:
                    lines.append(f"{port_str:<9}open  {service:<8}{version}")
                elif scan_services:
                    lines.append(f"{port_str:<9}open  {service}")
                else:
                    lines.append(f"{port_str:<9}open  {service}")
        else:
            lines.append("All 65535 scanned ports on {} are closed".format(target))

        if scan_os:
            lines.append("")
            lines.append("OS details: " + os_info)
            lines.append(f"Network Distance: {random.randint(1,5)} hop(s)")

        lines.append("")
        lines.append(f"Nmap done: 1 IP address (1 host up) scanned in {scan_time} seconds")

        return "\n".join(lines)

    def _parse_ports(self, port_str):
        ports = set()
        for part in port_str.split(","):
            if "-" in part:
                start, end = part.split("-", 1)
                try:
                    ports.update(range(int(start), int(end) + 1))
                except ValueError:
                    pass
            else:
                try:
                    ports.add(int(part))
                except ValueError:
                    pass
        return ports

    def _usage(self):
        return (
            "Nmap 7.94SVN ( https://nmap.org )\n"
            "Usage: nmap [Scan Type(s)] [Options] <target>\n"
            "See the output of 'nmap -h' for a summary of options.\n"
        )
