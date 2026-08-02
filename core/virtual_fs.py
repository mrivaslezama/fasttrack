"""Virtual filesystem for FastTrack hacking training game.

Provides an in-memory filesystem that players navigate through a simulated shell.
"""

import copy
from collections import OrderedDict


class VirtualFile:
    """A file or directory node in the filesystem."""

    __slots__ = ("name", "is_dir", "content", "perms", "owner", "group", "children", "size")

    def __init__(self, name, is_dir=False, content="", perms="-rw-r--r--", owner="root", group="root"):
        self.name = name
        self.is_dir = is_dir
        self.content = content
        self.perms = perms
        self.owner = owner
        self.group = group
        self.children = OrderedDict() if is_dir else None
        self.size = len(content) if not is_dir else 0

    def add_child(self, child):
        if self.is_dir:
            self.children[child.name] = child

    def list_dir(self, show_hidden=False):
        if not self.is_dir:
            return []
        return [c for n, c in self.children.items() if show_hidden or not n.startswith(".")]

    def get_child(self, name):
        if self.is_dir and name in self.children:
            return self.children[name]
        return None


class VirtualFS:
    """In-memory filesystem with proper path resolution."""

    def __init__(self):
        self.root = VirtualFile("/", is_dir=True, perms="drwxr-xr-x")
        self.cwd = self.root
        self.cwd_path = "/"

    def _normalize(self, path):
        """Collapse . and .. segments, return list of parts."""
        if path.startswith("/"):
            parts = [p for p in path.split("/") if p]
            stack = []
        else:
            parts = [p for p in path.split("/") if p]
            stack = [p for p in self.cwd_path.split("/") if p]
        for p in parts:
            if p == ".":
                continue
            if p == "..":
                if stack:
                    stack.pop()
            else:
                stack.append(p)
        return stack

    def _resolve(self, path):
        """Return VirtualFile node for path, or None."""
        if not path:
            return self.cwd
        parts = self._normalize(path)
        node = self.root
        for p in parts:
            if not node.is_dir or p not in node.children:
                return None
            node = node.children[p]
        return node

    def _full_path(self, parts):
        return "/" + "/".join(parts) if parts else "/"

    def ls(self, path=None, show_hidden=False):
        node = self._resolve(path) if path else self.cwd
        if node and node.is_dir:
            return [(f.name, f.is_dir, f.perms, f.owner, f.size) for f in node.list_dir(show_hidden)]
        return None

    def cat(self, path):
        node = self._resolve(path)
        if node and not node.is_dir:
            return node.content
        return None

    def stat(self, path):
        node = self._resolve(path)
        if node:
            return {
                "name": node.name,
                "is_dir": node.is_dir,
                "perms": node.perms,
                "owner": node.owner,
                "group": node.group,
                "size": node.size,
            }
        return None

    def mkdir(self, path, name, perms="drwxr-xr-x", owner="root"):
        parent = self._resolve(path)
        if parent and parent.is_dir:
            parent.add_child(VirtualFile(name, is_dir=True, perms=perms, owner=owner))
            return True
        return False

    def touch(self, path, name, content="", perms="-rw-r--r--", owner="root", is_dir=False):
        parent = self._resolve(path)
        if parent and parent.is_dir:
            parent.add_child(VirtualFile(name, is_dir=is_dir, content=content, perms=perms, owner=owner))
            return True
        return False

    def write_file(self, path, content):
        node = self._resolve(path)
        if node and not node.is_dir:
            node.content = content
            node.size = len(content)
            return True
        return False

    def chmod(self, path, perms):
        node = self._resolve(path)
        if node:
            node.perms = perms
            return True
        return False

    def find(self, name_pattern=None, perm_pattern=None, start_path=None):
        results = []
        start = self._resolve(start_path) if start_path else self.root
        if start:
            self._find_r(start, name_pattern, perm_pattern, results, "")
        return results

    def _find_r(self, node, np, pp, out, prefix):
        if not node.is_dir:
            match = True
            if np and np not in node.name:
                match = False
            if pp:
                # Handle SUID/SGID/sticky permission patterns
                if pp == "4000" and len(node.perms) >= 4 and node.perms[3] != 's':
                    match = False
                elif pp == "2000" and len(node.perms) >= 4 and node.perms[6] != 's':
                    match = False
                elif pp == "1000" and len(node.perms) >= 10 and node.perms[9] != 't':
                    match = False
                elif pp not in ("4000", "2000", "1000") and pp not in node.perms:
                    match = False
            if match:
                out.append((prefix + node.name, node))
            return
        for c in node.children.values():
            self._find_r(c, np, pp, out, prefix + node.name + "/")

    def grep(self, pattern, start_path=None):
        results = []
        start = self._resolve(start_path) if start_path else self.root
        if start:
            self._grep_r(start, pattern, results, "")
        return results

    def _grep_r(self, node, pat, out, prefix):
        if not node.is_dir:
            if pat.lower() in node.content.lower():
                out.append((prefix + node.name, node.content))
            return
        for c in node.children.values():
            self._grep_r(c, pat, out, prefix + node.name + "/")

    def chdir(self, path):
        if not path or path == "/":
            self.cwd = self.root
            self.cwd_path = "/"
            return True, "/"
        parts = self._normalize(path)
        node = self.root
        for p in parts:
            if not node.is_dir or p not in node.children:
                return False, path
            node = node.children[p]
        if not node.is_dir:
            return False, path
        self.cwd = node
        self.cwd_path = self._full_path(parts)
        return True, self.cwd_path

    def list_all_names(self):
        out = []
        self._list_r(self.root, "/", out)
        return out

    def _list_r(self, node, prefix, out):
        full = prefix + node.name if prefix != "/" else "/" + node.name
        if prefix == "/":
            full = "/" + node.name
        if not node.is_dir:
            out.append(full)
            return
        if node.name != "/":
            out.append(full.rstrip("/"))
        for c in node.children.values():
            self._list_r(c, full + "/", out)

    def copy_from(self, other_fs, src_path, dst_path):
        """Copy a file/dir from another VirtualFS."""
        src_node = other_fs._resolve(src_path)
        if src_node:
            dst_parent = self._resolve(dst_path)
            if dst_parent and dst_parent.is_dir:
                new_node = copy.deepcopy(src_node)
                dst_parent.add_child(new_node)
                return True
        return False
