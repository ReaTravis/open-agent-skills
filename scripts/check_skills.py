#!/usr/bin/env python3
"""Validate every skills/*/SKILL.md and lint Markdown for em and en dashes.

Usage: python3 scripts/check_skills.py
Exit code 0 when everything passes, 1 otherwise. Needs only the standard library.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def parse_frontmatter(text):
    if not text.startswith("---\n"):
        return None, "file does not start with a --- line"
    end = text.find("\n---\n", 4)
    if end == -1:
        return None, "frontmatter is not closed with a --- line"
    fields = {}
    for line in text[4:end].splitlines():
        if not line.strip():
            continue
        m = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if not m:
            return None, f"cannot parse frontmatter line: {line!r}"
        fields[m.group(1)] = m.group(2).strip()
    return fields, None


def main():
    problems = []
    skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
    if not skills:
        problems.append("no skills found")
    for path in skills:
        folder = path.parent.name
        fields, err = parse_frontmatter(path.read_text(encoding="utf-8"))
        if err:
            problems.append(f"{folder}: {err}")
            continue
        name, desc = fields.get("name", ""), fields.get("description", "")
        if not NAME_RE.match(name) or len(name) > 64:
            problems.append(f"{folder}: invalid name {name!r}")
        if name != folder:
            problems.append(f"{folder}: name {name!r} does not match the folder")
        if not desc:
            problems.append(f"{folder}: description is empty")
        elif len(desc) > 1024:
            problems.append(f"{folder}: description is {len(desc)} characters, limit 1024")
        if ": " in desc and not (desc.startswith('"') or desc.startswith("'")):
            problems.append(f"{folder}: description contains ': ' and is not quoted, which breaks YAML")
        if " #" in desc:
            problems.append(f"{folder}: description contains ' #', which starts a YAML comment")
        extra = set(fields) - {"name", "description", "license", "metadata", "allowed-tools"}
        if extra:
            problems.append(f"{folder}: unexpected frontmatter keys {sorted(extra)}")
        print(f"ok  {folder}: description {len(desc)} chars")
    for md in ROOT.rglob("*.md"):
        text = md.read_text(encoding="utf-8")
        for n, line in enumerate(text.splitlines(), 1):
            if "\u2014" in line or "\u2013" in line:
                problems.append(f"{md.relative_to(ROOT)}:{n}: em or en dash")
    for p in problems:
        print("FAIL", p)
    print(f"{len(skills)} skills checked, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
