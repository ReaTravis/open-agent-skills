#!/usr/bin/env python3
"""Check a Switchyard project's wiki.

Usage:
    python3 wiki_check.py [PROJECT_ROOT] [--strict]

Reads .switchyard/wiki/ (index.md, log.md, SCHEMA.md, pages/*.md) and reports
problems as "ERROR path:line: message" or "WARN path:line: message".

Exit code 0 when there are no errors, 1 when there are, and 2 when the project
has no .switchyard/ folder. A project without a wiki passes with a note, because
the wiki is optional. With --strict, warnings also give exit code 1.

Checks:
  1. index.md, log.md and SCHEMA.md exist.
  2. The index lists every page exactly once, and every index entry has a page.
  3. Each page has frontmatter with id, title, sources, updated and status. The
     id matches the file name, and status is current or stale.
  4. Pages are 60 lines or fewer, and the index is 150 lines or fewer.
  5. Every relative Markdown link in the wiki points to a file that exists.
  6. Every page ends with a "## Links" section.
  7. A page citing an artifact that is stale, or citing an older revision than
     the artifact's current one, must be marked stale. Otherwise it is an error.
  8. A source that names an artifact that does not exist is an error.
  9. Orphans: a page that no other page links to gets a warning.
 10. Duplicates: two pages with the same title, or with ids that differ only by
     a trailing number, get a warning.
 11. Log entries start with "## [YYYY-MM-DD]".

Needs only the Python standard library.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

PAGE_MAX_LINES = 60
INDEX_MAX_LINES = 150
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
LOG_RE = re.compile(r"^## \[\d{4}-\d{2}-\d{2}\]")


class Report:
    def __init__(self):
        self.items = []

    def error(self, path, line, msg):
        self.items.append(("ERROR", path, line, msg))

    def warn(self, path, line, msg):
        self.items.append(("WARN", path, line, msg))


def frontmatter(lines):
    if not lines or lines[0].strip() != "---":
        return None, 0
    fields = {}
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return fields, i + 1
        m = re.match(r"^([A-Za-z_]+):\s*(.*)$", lines[i])
        if m:
            fields[m.group(1)] = m.group(2).strip()
    return None, 0


def parse_list(raw):
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        raw = raw[1:-1]
    return [p.strip() for p in raw.split(",") if p.strip()]


def artifact_states(sdir: Path):
    """Map artifact id to (rev, status) for every artifact in .switchyard/."""
    out = {}
    for p in sdir.glob("*.md"):
        if p.name in ("ledger.md", "context.md"):
            continue
        fields, _ = frontmatter(p.read_text(encoding="utf-8").splitlines())
        if not fields or "id" not in fields:
            continue
        try:
            rev = int(fields.get("rev", "0"))
        except ValueError:
            rev = 0
        out[fields["id"]] = (rev, fields.get("status", ""))
    return out


def rel_links(path: Path, lines, start=0):
    for i in range(start, len(lines)):
        for m in LINK_RE.finditer(lines[i]):
            target = m.group(1)
            if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                continue
            yield i + 1, target.split("#")[0]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Check a Switchyard project's wiki.")
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args(argv)

    root = Path(args.root).resolve()
    sdir = root / ".switchyard"
    wiki = sdir / "wiki"
    if not sdir.is_dir():
        print("ERROR %s: no .switchyard/ folder found" % args.root)
        return 2
    if not wiki.is_dir():
        print("no wiki at .switchyard/wiki, nothing to check")
        return 0

    rep = Report()
    rel = lambda p: str(p.relative_to(root))

    for name in ("index.md", "log.md", "SCHEMA.md"):
        if not (wiki / name).is_file():
            rep.error(rel(wiki / name), 0, "missing " + name)

    pages = {p.stem: p for p in sorted((wiki / "pages").glob("*.md"))} if (wiki / "pages").is_dir() else {}
    if not pages:
        rep.warn(rel(wiki), 0, "the wiki has no pages")

    # index
    listed = {}
    index = wiki / "index.md"
    if index.is_file():
        ilines = index.read_text(encoding="utf-8").splitlines()
        if len(ilines) > INDEX_MAX_LINES:
            rep.error(rel(index), 1, "index is %d lines, the limit is %d" % (len(ilines), INDEX_MAX_LINES))
        for i, line in enumerate(ilines):
            for m in LINK_RE.finditer(line):
                t = m.group(1).split("#")[0]
                if t.startswith("pages/") and t.endswith(".md"):
                    stem = Path(t).stem
                    if stem in listed:
                        rep.error(rel(index), i + 1, "page %s is listed twice in the index (first at line %d)" % (stem, listed[stem]))
                    listed.setdefault(stem, i + 1)
                    if stem not in pages:
                        rep.error(rel(index), i + 1, "index lists %s, which does not exist" % t)
                    rest = line[m.end():].strip()
                    if not rest.lstrip(":").strip():
                        rep.warn(rel(index), i + 1, "index entry for %s has no one-line summary" % stem)
        for stem in pages:
            if stem not in listed:
                rep.error(rel(pages[stem]), 1, "page %s is missing from index.md" % stem)
        for ln, t in rel_links(index, ilines):
            if not (index.parent / t).exists():
                rep.error(rel(index), ln, "broken link %s" % t)

    arts = artifact_states(sdir)
    inbound = {s: 0 for s in pages}
    titles = {}

    for stem, p in pages.items():
        lines = p.read_text(encoding="utf-8").splitlines()
        if len(lines) > PAGE_MAX_LINES:
            rep.error(rel(p), 1, "page is %d lines, the limit is %d" % (len(lines), PAGE_MAX_LINES))
        fields, body = frontmatter(lines)
        status = ""
        if fields is None:
            rep.error(rel(p), 1, "page has no frontmatter block")
            fields = {}
        else:
            missing = [k for k in ("id", "title", "sources", "updated", "status") if k not in fields]
            if missing:
                rep.error(rel(p), 1, "frontmatter is missing " + ", ".join(missing))
            if fields.get("id", stem) != stem:
                rep.error(rel(p), 1, "id %r does not match the file name %r" % (fields.get("id"), stem))
            status = fields.get("status", "")
            if status and status not in ("current", "stale"):
                rep.error(rel(p), 1, "status %r is not current or stale" % status)
            title = fields.get("title", "").strip().lower()
            if title:
                titles.setdefault(title, []).append(stem)

        heads = [i for i, l in enumerate(lines) if l.strip().lower() == "## links"]
        if not heads:
            rep.error(rel(p), len(lines), "page has no '## Links' section")
        elif any(l.startswith("## ") for l in lines[heads[-1] + 1:]):
            rep.error(rel(p), heads[-1] + 1, "the Links section must be the last section")

        for ln, t in rel_links(p, lines):
            dest = (p.parent / t).resolve()
            if not dest.exists():
                rep.error(rel(p), ln, "broken link %s" % t)
            elif dest.parent == p.parent.resolve() and dest.stem in inbound and dest.stem != stem:
                inbound[dest.stem] += 1

        for src in parse_list(fields.get("sources", "")):
            m = re.match(r"^([A-Z][A-Z0-9]*-[A-Za-z0-9_.\-]+?)(?:@(\d+))?$", src)
            if not m:
                if "/" in src or "." in src:
                    if not (root / src).exists():
                        rep.warn(rel(p), 1, "source file %s does not exist" % src)
                continue
            aid, pinned = m.group(1), m.group(2)
            if aid not in arts:
                rep.error(rel(p), 1, "source %s names an artifact that does not exist" % aid)
                continue
            rev, astatus = arts[aid]
            why = None
            if astatus == "stale":
                why = "%s is stale" % aid
            elif pinned and rev and int(pinned) != rev:
                why = "cites %s@%s but %s is now at rev %d" % (aid, pinned, aid, rev)
            if why:
                if status == "stale":
                    rep.warn(rel(p), 1, why + " (page already marked stale)")
                else:
                    rep.error(rel(p), 1, why + ", so this page must be marked stale or rewritten")

    for stem, n in inbound.items():
        if n == 0 and stem != "overview":
            rep.warn(rel(pages[stem]), 1, "orphan page: no other page links to %s" % stem)

    for title, stems in titles.items():
        if len(stems) > 1:
            rep.warn(rel(pages[stems[0]]), 1, "possible duplicate: pages %s share the title %r" % (", ".join(stems), title))
    base = {}
    for stem in pages:
        base.setdefault(re.sub(r"-\d+$", "", stem), []).append(stem)
    for b, stems in base.items():
        if len(stems) > 1:
            rep.warn(rel(pages[stems[0]]), 1, "possible duplicate: %s differ only by a trailing number" % ", ".join(stems))

    log = wiki / "log.md"
    if log.is_file():
        for i, line in enumerate(log.read_text(encoding="utf-8").splitlines()):
            if line.startswith("## ") and not LOG_RE.match(line):
                rep.warn(rel(log), i + 1, "log entry does not start with '## [YYYY-MM-DD]'")

    order = {"ERROR": 0, "WARN": 1}
    for level, path, line, msg in sorted(rep.items, key=lambda i: (i[1], i[2], order[i[0]])):
        print("%-5s %s: %s" % (level, "%s:%d" % (path, line) if line else path, msg))
    errors = sum(1 for i in rep.items if i[0] == "ERROR")
    warns = len(rep.items) - errors
    print("%d wiki page(s) checked, %d error(s), %d warning(s)" % (len(pages), errors, warns))
    return 1 if errors or (args.strict and warns) else 0


if __name__ == "__main__":
    sys.exit(main())
