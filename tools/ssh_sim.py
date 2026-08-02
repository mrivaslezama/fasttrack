import shlex
import os
import random


class SshSimulator:
    def __init__(self, name, machine_context):
        self.name = name
        self.context = machine_context

    def run(self, args):
        try:
            tokens = shlex.split(args)
        except ValueError:
            return self._usage()

        target = None
        port = 22
        user = None
        key_file = None
        options = {}

        i = 0
        while i < len(tokens):
            tok = tokens[i]
            if tok.startswith("-") and "@" in tok:
                parts = tok.lstrip("-").split("@", 1)
                if len(parts) == 2:
                    user = parts[0] if parts[0] else None
                    target = parts[1]
            elif "@" in tok:
                user, target = tok.split("@", 1)
            elif tok == "-p" and i + 1 < len(tokens):
                i += 1
                try:
                    port = int(tokens[i])
                except ValueError:
                    pass
            elif tok == "-i" and i + 1 < len(tokens):
                i += 1
                key_file = tokens[i]
            elif tok == "-o" and i + 1 < len(tokens):
                i += 1
                if "=" in tokens[i]:
                    k, v = tokens[i].split("=", 1)
                    options[k.strip()] = v.strip()
            elif not tok.startswith("-") and not target:
                target = tok
            elif not tok.startswith("-") and not user:
                user = tok
            i += 1

        if not target:
            return self._usage()

        ssh_config = self.context.get("ssh_config", {})
        banner = ssh_config.get("banner", "OpenSSH_8.9p1 Ubuntu-3ubuntu0.6, OpenSSL 3.0.2 15 Mar 2022")
        valid_users = ssh_config.get("users", ["root", "admin"])
        auth_method = ssh_config.get("auth_method", "password")
        auth_success = ssh_config.get("auth_success", True)
        shell_prompt = ssh_config.get("shell_prompt", f"{user or 'user'}@{target}:~$ ")
        motd = ssh_config.get("motd", "")
        home_dir = ssh_config.get("home_dir", f"/home/{user or 'user'}")
        filesystem = self.context.get("filesystem", {})

        lines = []
        lines.append(f"OpenSSH_{banner.split()[0].replace('OpenSSH_', '') if 'OpenSSH' in banner else banner}")
        lines.append(f"SSH-2.0-OpenSSH_{banner.split()[0].replace('OpenSSH_', '') if 'OpenSSH' in banner else banner}")
        lines.append("")

        if key_file:
            if not os.path.exists(key_file) and key_file not in filesystem:
                lines.append(f"Warning: Identity file {key_file} not accessible: No such file or directory")
                lines.append("Permission denied (publickey).")
                return "\n".join(lines)
            else:
                lines.append(f"Authenticated to {target} ([{target}]:{port}) using \"{auth_method}\".")
        else:
            if auth_method == "password" and auth_success:
                lines.append(f"Authenticated to {target} ([{target}]:{port}) using \"password\".")
            elif auth_method == "publickey" and auth_success:
                lines.append(f"Authenticated to {target} ([{target}]:{port}) using \"publickey\".")
            elif not auth_success:
                lines.append(f"{target}: Permission denied ({auth_method}).")
                return "\n".join(lines)

        lines.append(f"Welcome to Ubuntu 22.04.3 LTS (GNU/Linux 5.15.0-91-generic x86_64)")
        lines.append("")
        if motd:
            lines.append(motd)
        lines.append(f"Last login: {random.choice(['Mon','Tue','Wed','Thu','Fri','Sat','Sun'])} {random.randint(1,28):>2} {random.choice(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'])} {random.randint(0,23):02d}:{random.randint(0,59):02d}:{random.randint(0,59):02d} {random.randint(2023,2025)}")
        lines.append("")
        lines.append(f" * Documentation:  https://help.ubuntu.com")
        lines.append(f" * Management:     https://landscape.canonical.com")
        lines.append(f" * Support:        https://ubuntu.com/advantage")
        lines.append("")
        lines.append(f" * Canonical Livepatch is enabled.")
        lines.append(f"   - Kernel security patches automatically applied.")
        lines.append("")
        lines.append(f"System information as of {random.choice(['Mon','Tue','Wed','Thu','Fri','Sat','Sun'])} {random.randint(1,28):>2} {random.choice(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'])}  {random.randint(0,23):02d}:{random.randint(0,59):02d}:{random.randint(0,59):02d} UTC")
        lines.append("")
        lines.append(f"  System load:  {random.uniform(0.0, 2.0):.2f}")
        lines.append(f"  Usage of /:   {random.randint(15,85)}% of {random.choice([20,40,80,100,200])}GB")
        lines.append(f"  Memory usage: {random.randint(15,85)}%")
        lines.append(f"  Swap usage:   {random.randint(0,30)}%")
        lines.append(f"  Processes:    {random.randint(100,300)}")
        lines.append("")
        lines.append(f"0 updates can be applied immediately.")
        lines.append("")
        lines.append(f"Last system restart:   {random.randint(1,30)} days ago")
        lines.append("")
        lines.append(shell_prompt)

        return "\n".join(lines)

    def _usage(self):
        return (
            "usage: ssh [-46AaCfGgKkMNnqsTtVvXxYy] [-B bind_interface] "
            "[-b bind_address] [-c cipher_spec] [-D [bind_address:]port] "
            "[-E log_file] [-e escape_char] [-F configfile] [-I pkcs11] "
            "[-i identity_file] [-J [user@]host[:port]] [-L address] "
            "[-l login_name] [-m mac_spec] [-O ctl_cmd] [-o option] "
            "[-p port] [-Q query_option] [-R address] "
            "[-S ctl_path] [-W host:port] [-w local_tun[:remote_tun]] "
            "destination [command [argument ...]]\n"
            "       ssh [-p port] [user@]hostname\n"
        )
