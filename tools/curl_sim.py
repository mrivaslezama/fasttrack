import shlex
import random
import time


class CurlSimulator:
    def __init__(self, name, machine_context):
        self.name = name
        self.context = machine_context

    def run(self, args):
        try:
            tokens = shlex.split(args)
        except ValueError:
            return self._usage()

        url = None
        method = "GET"
        headers = {}
        cookies = {}
        data = None
        verbose = False
        headers_only = False
        silent = False
        insecure = False
        follow_redirects = False

        i = 0
        while i < len(tokens):
            tok = tokens[i]
            if tok == "-X" and i + 1 < len(tokens):
                i += 1
                method = tokens[i].upper()
            elif tok == "-H" and i + 1 < len(tokens):
                i += 1
                if ":" in tokens[i]:
                    key, val = tokens[i].split(":", 1)
                    headers[key.strip()] = val.strip()
            elif tok == "-b" and i + 1 < len(tokens):
                i += 1
                for part in tokens[i].split(";"):
                    if "=" in part:
                        k, v = part.split("=", 1)
                        cookies[k.strip()] = v.strip()
            elif tok == "-d" and i + 1 < len(tokens):
                i += 1
                data = tokens[i]
                if method == "GET":
                    method = "POST"
            elif tok == "-v":
                verbose = True
            elif tok == "-I":
                headers_only = True
            elif tok == "-s":
                silent = True
            elif tok == "-k":
                insecure = True
            elif tok == "-L":
                follow_redirects = True
            elif not tok.startswith("-"):
                url = tok
            i += 1

        if not url:
            return self._usage()

        http_responses = self.context.get("http_responses", {})
        resp = http_responses.get(url)

        if not resp:
            for key in http_responses:
                if url in key or key in url:
                    resp = http_responses[key]
                    break

        if not resp:
            status_code = random.choice([200, 404, 500])
            resp = {
                "status_code": status_code,
                "headers": {"Content-Type": "text/html", "Server": "nginx/1.24.0"},
                "body": "<html><body>Not Found</body></html>" if status_code == 404 else "<html><body>OK</body></html>"
            }

        status_code = resp.get("status_code", 200)
        resp_headers = resp.get("headers", {})
        body = resp.get("body", "")
        protocol = resp.get("protocol", "HTTP/1.1")
        reason = resp.get("reason", self._reason(status_code))

        status_labels = {
            200: "OK", 201: "Created", 204: "No Content",
            301: "Moved Permanently", 302: "Found", 304: "Not Modified",
            400: "Bad Request", 401: "Unauthorized", 403: "Forbidden",
            404: "Not Found", 500: "Internal Server Error",
            502: "Bad Gateway", 503: "Service Unavailable"
        }
        if not reason:
            reason = status_labels.get(status_code, "Unknown")

        lines = []

        if verbose:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            host = parsed.hostname or "localhost"
            port = parsed.port or (443 if parsed.scheme == "https" else 80)

            if insecure:
                lines.append("* TLSv1.3 (INSECURE), ")
            elif parsed.scheme == "https":
                lines.append("* TLSv1.3 (INSECURE), ")
            lines.append(f"*   Trying {host}:{port}...")
            lines.append(f"* Connected to {host} port {port}")
            if parsed.scheme == "https":
                lines.append("* SSL connection using TLSv1.3 / TLS_AES_256_GCM_SHA384")
            lines.append(f"> {method} {parsed.path or '/'} {protocol}")
            lines.append(f"> Host: {host}")
            for k, v in headers.items():
                lines.append(f"> {k}: {v}")
            lines.append(f">")
            lines.append(f"< {protocol} {status_code} {reason}")
            for k, v in resp_headers.items():
                lines.append(f"< {k}: {v}")
            lines.append(f"<")

        if headers_only:
            for k, v in resp_headers.items():
                lines.append(f"{k}: {v}")
            if not verbose:
                lines.append(f"")
                lines.append(f"HTTP/{1.1 if status_code < 400 else 1.1} {status_code} {reason}")
        else:
            if not silent:
                if not verbose:
                    for k, v in resp_headers.items():
                        lines.append(f"{k}: {v}")
                    lines.append(f"")
                if body:
                    lines.append(body)

        if not lines and not silent:
            lines.append(f"HTTP/{1.1} {status_code} {reason}")

        return "\n".join(lines) if lines else ""

    def _reason(self, code):
        reasons = {
            200: "OK", 201: "Created", 204: "No Content",
            301: "Moved Permanently", 302: "Found",
            400: "Bad Request", 401: "Unauthorized",
            403: "Forbidden", 404: "Not Found",
            500: "Internal Server Error"
        }
        return reasons.get(code, "Unknown")

    def _usage(self):
        return (
            "curl: try 'curl --help' for more information\n"
            "Usage: curl [options...] <url>\n"
            " -H, --header <header>   Pass custom header\n"
            " -d, --data <data>       HTTP POST data\n"
            " -X, --request <method>  HTTP method\n"
            " -b, --cookie <cookie>   Send cookies\n"
            " -I, --head              Show document info only\n"
            " -k, --insecure          Allow insecure SSL\n"
            " -L, --location          Follow redirects\n"
            " -v, --verbose           Verbose output\n"
            " -s, --silent            Silent mode\n"
        )
