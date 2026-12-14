#!/usr/bin/env python3
"""Make the tradition sections work on the live path deployment.

The sections are written for their own subdomains, but the subdomains are not live
yet. The same files are live at https://llt.rootedapp.space/<section>/.

This script rewrites, in the six section folders only:
  * cross-section links  -> root-absolute paths (/catholic/, /islam/, ...)
  * canonical and og:url -> the live path form (llt.rootedapp.space/<section>/...)

Prose is not touched. Running it twice changes nothing.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECTIONS = ["apologetics", "catholic", "judaism", "islam", "bahai", "lds"]
HOSTS = {s: "https://%s.rootedapp.space" % s for s in SECTIONS}

canon_changes = 0
link_changes = 0

for section in SECTIONS:
    folder = os.path.join(ROOT, section)
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".html"):
            continue
        path = os.path.join(folder, name)
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        original = text

        # 1. canonical + og:url -> live path
        def canon(match):
            global canon_changes
            attr, url = match.group(1), match.group(2)
            for host_section, host in HOSTS.items():
                if url.startswith(host):
                    tail = url[len(host):].lstrip("/")
                    new = "https://llt.rootedapp.space/%s/%s" % (host_section, tail)
                    if new != url:
                        canon_changes += 1
                    return '%s"%s"' % (attr, new)
            return match.group(0)

        text = re.sub(r'(rel="canonical" href=)"([^"]+)"', canon, text)
        text = re.sub(r'(property="og:url" content=)"([^"]+)"', canon, text)

        # 2. cross-section links -> root-absolute path
        def link(match):
            global link_changes
            host, tail = match.group(1), match.group(2) or ""
            link_changes += 1
            return 'href="/%s%s"' % (host, tail)

        pattern = r'href="https://(apologetics|catholic|judaism|islam|bahai|lds)\.rootedapp\.space(/[^"]*)?"'
        text = re.sub(pattern, link, text)

        if text != original:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)

print("canonical/og urls updated: %d" % canon_changes)
print("cross-section links updated: %d" % link_changes)
