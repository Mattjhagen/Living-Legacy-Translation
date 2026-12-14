#!/usr/bin/env python3
"""Check the tradition sections (apologetics, catholic, judaism, islam, bahai, lds).

Checks, per HTML file:
  - internal links and asset paths resolve on disk
  - every footnote marker resolves to a note in the same page
  - no duplicate id
  - one h1, a title, a meta description, a canonical url, the shared stylesheet
  - block tags are balanced

Exit code 1 when anything fails. No dependencies.
"""
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECTIONS = ["apologetics", "catholic", "judaism", "islam", "bahai", "lds"]
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "param", "source", "track", "wbr"}


class Checker(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errors = []
        self.ids = {}
        self.h1 = 0
        self.title = False
        self.desc = False
        self.canonical = False
        self.css = False
        self.js = False
        self.markers = []
        self.notes = set()
        self.links = []
        self.assets = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            if a["id"] in self.ids:
                self.errors.append(f"duplicate id #{a['id']}")
            self.ids[a["id"]] = True
        if tag == "h1":
            self.h1 += 1
        if tag == "title":
            self.title = True
        if tag == "meta" and a.get("name") == "description":
            self.desc = True
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = True
        if tag == "link" and a.get("rel") == "stylesheet" and "compare.css" in (a.get("href") or ""):
            self.css = True
        if tag == "script" and "compare.js" in (a.get("src") or ""):
            self.js = True
        cls = a.get("class") or ""
        if "fn" in cls.split() and a.get("data-note"):
            self.markers.append(a["data-note"])
        if "diff" in cls.split() and a.get("data-diff"):
            self.markers.append(a["data-diff"])
        if "note" in cls.split() and "id" in a:
            self.notes.add(a["id"][len("note-"):] if a["id"].startswith("note-") else a["id"])
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if tag in ("link", "script", "img") and a.get("src"):
            self.assets.append(a.get("src"))
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.stack and self.stack[-1] == tag:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack:
            self.errors.append(f"stray </{tag}>")
            return
        if self.stack[-1] == tag:
            self.stack.pop()
        elif tag in self.stack:
            while self.stack and self.stack[-1] != tag:
                self.errors.append(f"unclosed <{self.stack.pop()}> before </{tag}>")
            if self.stack:
                self.stack.pop()
        else:
            self.errors.append(f"unexpected </{tag}>")


def check_file(path):
    rel = os.path.relpath(path, ROOT)
    with open(path, encoding="utf-8") as fh:
        html = fh.read()
    c = Checker()
    c.feed(html)
    problems = list(c.errors)
    for leftover in c.stack:
        problems.append(f"unclosed <{leftover}>")
    for marker in c.markers:
        if marker not in c.notes:
            problems.append(f"marker data-note=\"{marker}\" has no note-{marker}")
    for note_id in c.notes:
        if note_id not in c.markers:
            problems.append(f"note-{note_id} is not referenced by any marker")
    if c.h1 != 1:
        problems.append(f"{c.h1} h1 elements (want 1)")
    if not c.title:
        problems.append("no <title>")
    if not c.desc:
        problems.append("no meta description")
    if not c.canonical:
        problems.append("no canonical link")
    if not c.css:
        problems.append("missing assets/compare.css")
    if not c.js:
        problems.append("missing assets/compare.js")
    base = os.path.dirname(path)
    for href in c.links + c.assets:
        if href.startswith(("http://", "https://", "mailto:", "tel:", "#", "data:")):
            continue
        target = href.split("#")[0].split("?")[0]
        if not target:
            continue
        # A leading slash means the repository root, which is what the host serves.
        resolved = os.path.join(ROOT, target.lstrip("/")) if target.startswith("/") else os.path.join(base, target)
        if not os.path.exists(resolved):
            problems.append(f"broken link: {href}")
    if os.path.getsize(path) < 1500:
        problems.append("page is suspiciously small")
    return rel, problems


def main():
    total, failed = 0, 0
    for section in SECTIONS:
        folder = os.path.join(ROOT, section)
        if not os.path.isdir(folder):
            print(f"!! missing section folder: {section}")
            failed += 1
            continue
        pages = sorted(f for f in os.listdir(folder) if f.endswith(".html"))
        print(f"\n{section}/  ({len(pages)} pages)")
        for page in pages:
            total += 1
            rel, problems = check_file(os.path.join(folder, page))
            if problems:
                failed += 1
                print(f"  FAIL {page}")
                for p in problems:
                    print(f"       - {p}")
        for asset in ("compare.css", "compare.js"):
            if not os.path.exists(os.path.join(folder, "assets", asset)):
                print(f"  FAIL missing assets/{asset}")
                failed += 1
    print(f"\n{total - failed}/{total} pages clean, {failed} problem(s)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
