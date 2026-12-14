#!/usr/bin/env python3
"""Serve the apologetics sections by hostname, for the Cloudflare tunnel.

  catholic.rootedapp.space/      ->  ./catholic/index.html
  judaism.rootedapp.space/       ->  ./judaism/index.html
  islam.rootedapp.space/         ->  ./islam/index.html
  bahai.rootedapp.space/         ->  ./bahai/index.html
  apologetics.rootedapp.space/   ->  ./apologetics/index.html
  lds.rootedapp.space/           ->  ./lds/index.html

Links between sections are root-absolute (/islam/), so a request for a known
section path is always served from the repository root, whatever the host.
Every other hostname gets a 404.

Usage: python3 scripts/serve_sections.py [--port 8080] [--root .]
"""
import argparse
import http.server
import os
import posixpath
import sys
import urllib.parse

SECTIONS = {
    "apologetics": "apologetics",
    "catholic": "catholic",
    "judaism": "judaism",
    "islam": "islam",
    "bahai": "bahai",
    "lds": "lds",
}

HOSTS = {
    "apologetics.rootedapp.space": "apologetics",
    "catholic.rootedapp.space": "catholic",
    "judaism.rootedapp.space": "judaism",
    "islam.rootedapp.space": "islam",
    "bahai.rootedapp.space": "bahai",
    "lds.rootedapp.space": "lds",
}


class Handler(http.server.SimpleHTTPRequestHandler):
    root = "."

    def translate_path(self, path):
        host = (self.headers.get("Host") or "").split(":")[0].lower()
        clean = urllib.parse.urlsplit(path).path
        clean = posixpath.normpath(urllib.parse.unquote(clean))
        if not clean.startswith("/"):
            clean = "/" + clean
        first = clean.split("/")[1]

        # A known section path is always served from the repository root.
        if first in SECTIONS:
            local = os.path.join(self.root, clean.lstrip("/"))
        elif host in HOSTS:
            local = os.path.join(self.root, HOSTS[host], clean.lstrip("/"))
        elif host in ("localhost", "127.0.0.1") or host.endswith(".freebuff.site"):
            local = os.path.join(self.root, clean.lstrip("/"))
        else:
            local = os.path.join(self.root, "__no_such_host__")

        if os.path.isdir(local):
            local = os.path.join(local, "index.html")
        return local

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.headers.get("Host"), fmt % args))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    args = ap.parse_args()
    Handler.root = os.path.abspath(args.root)
    http.server.ThreadingHTTPServer.allow_reuse_address = True
    with http.server.ThreadingHTTPServer(("0.0.0.0", args.port), Handler) as httpd:
        print("serving %s on 0.0.0.0:%d" % (Handler.root, args.port), flush=True)
        httpd.serve_forever()


if __name__ == "__main__":
    main()
