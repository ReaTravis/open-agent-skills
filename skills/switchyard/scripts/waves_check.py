#!/usr/bin/env python3
"""Check a Switchyard project's wave plans, gates and track results.

Usage:
    python3 waves_check.py [PROJECT_ROOT] [--strict]

Reads .switchyard/WAVES-*.md, GATE-*.md and RESULT-*.md and reports problems as
"ERROR path:line: message" or "WARN path:line: message".

Exit code 0 when there are no errors, 1 when there are, and 2 when the project
has no .switchyard/ folder. A project without a wave plan passes with a note.
With --strict, warnings also give exit code 1.

Checks:
  1. No two tracks in the same wave own the same file or folder. A folder owns
     everything under it.
  2. Every "Depends on waves" entry names an earlier wave.
  3. A track consumes only contracts produced by a track in an earlier wave, or
     marked "existing".
  4. Each track's context pack has 8 entries or fewer and states a budget.
  5. Tracks in the same wave use different worktrees.
  6. Wave 1 is marked as the contracts wave, unless the plan says nothing is
     shared.
  7. Each wave names an integration owner and a merge order that lists each of
     its tracks once.
  8. The plan is approved by a person before any track moves past planned.
  9. Before any track in wave N+1 moves past approved, the gate for wave N is
     approved by a person.
 10. Every track whose status is built or done has a track result file
     RESULT-W<wave><track>.md with the fixed sections.
 11. Track statuses use known values, and track names are unique in a wave.

Needs only the Python standard library.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

PACK_MAX = 8
TRACK_STATUSES = {"planned", "approved", "built", "done", "stale"}
PAST_APPROVED = {"built", "done"}
RESULT_SECTIONS = ["what changed", "decisions", "open issues", "wiki updates"]


class Report:
    def __init__(self):
        self.items = []

    def error(self, path, line, msg):
        self.items.append(("ERROR", path, line, msg))

    def warn(self, path, line, msg):
        self.items.append(("WARN", path, line, msg))


def frontmatter(lines):
    if not lines or lines[0].strip() != "---":
        return {}
    fields = {}
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return fields
        m = re.match(r"^([A-Za-z_]+):\s*(.*)$", lines[i])
        if m:
            fields[m.group(1)] = m.group(2).strip()
    return {}


def is_person(name):
    n = name.strip()
    return bool(n) and not n.startswith("<") and not n.lower().startswith("switchyard")


def split_list(raw):
    raw = raw.strip()
    if raw.lower() in ("", "none", "-"):
        return []
    return [x.strip() for x in re.split(r"[,;]", raw) if x.strip() and x.strip().lower() != "none"]


def norm(path):
    p = path.strip().strip(chr(96)).strip()
    p = re.sub(r"^\./", "", p)
    return p.rstrip("/")


def overlaps(a, b):
    a, b = norm(a), norm(b)
    if not a or not b:
        return False
    return a == b or b.startswith(a + "/") or a.startswith(b + "/")


class Track:
    def __init__(self, wave, name, line):
        self.wave, self.name, self.line = wave, name, line
        self.stories, self.owns, self.consumes, self.produces = [], [], [], []
        self.deps, self.worktree, self.pack, self.budget = [], "", [], ""
        self.status = "planned"
        self.status_line = line


class Wave:
    def __init__(self, num, line, heading):
        self.num, self.line, self.heading = num, line, heading
        self.owner, self.merge = "", ""
        self.tracks = []


def parse_plan(path: Path):
    lines = path.read_text(encoding="utf-8").splitlines()
    fm = frontmatter(lines)
    waves, wave, track, field = [], None, None, None
    for i, raw in enumerate(lines):
        s = raw.strip()
        m = re.match(r"^##\s+Wave\s+(\d+)\b(.*)$", s)
        if m:
            wave = Wave(int(m.group(1)), i + 1, s)
            waves.append(wave)
            track, field = None, None
            continue
        if s.startswith("## "):
            wave, track, field = None, None, None
            continue
        if wave is None:
            continue
        m = re.match(r"^###\s+Track\s+([A-Za-z0-9]+)\b", s)
        if m:
            track = Track(wave.num, m.group(1).upper(), i + 1)
            wave.tracks.append(track)
            field = None
            continue
        if track is None:
            m = re.match(r"^Integration owner:\s*(.*)$", s)
            if m:
                wave.owner = m.group(1).strip()
            m = re.match(r"^Merge order:\s*(.*)$", s)
            if m:
                wave.merge = m.group(1).strip()
            continue
        m = re.match(r"^-\s+([A-Za-z ]+?)(?:\s*\([^)]*\))?:\s*(.*)$", s)
        if m:
            field = m.group(1).strip().lower()
            val = m.group(2).strip()
            if field == "stories":
                track.stories = split_list(val)
            elif field == "owns":
                track.owns += split_list(val)
            elif field == "consumes":
                track.consumes = split_list(val)
            elif field == "produces":
                track.produces = split_list(val)
            elif field == "depends on waves":
                track.deps = split_list(val)
            elif field == "worktree":
                track.worktree = val
            elif field == "budget":
                track.budget = val
            elif field == "status":
                track.status = val.lower()
                track.status_line = i + 1
            continue
        m = re.match(r"^(?:[-*]|\d+[.)])\s+(\S.*)$", s)
        if m and field == "owns":
            track.owns.append(m.group(1).strip())
        elif m and field == "context pack":
            track.pack.append(m.group(1).strip())
    return fm, waves, lines


def check_plan(path: Path, root: Path, sdir: Path, gates, results, rep: Report):
    rel = str(path.relative_to(root))
    fm, waves, lines = parse_plan(path)
    plan_id = fm.get("id", path.stem)
    plan_status = fm.get("status", "")

    if not waves:
        rep.error(rel, 1, "wave plan has no '## Wave N' sections")
        return

    nums = [w.num for w in waves]
    if nums != sorted(nums) or len(set(nums)) != len(nums):
        rep.error(rel, waves[0].line, "waves must be numbered once each, in order")

    w1 = waves[0]
    text = "\n".join(lines).lower()
    if w1.num != 1 or ("contract" not in w1.heading.lower() and "nothing is shared" not in text and "no shared" not in text):
        rep.warn(rel, w1.line, "wave 1 should be the contracts wave, or the plan should say nothing is shared")

    produced = {}  # contract -> earliest wave that produces it
    for w in waves:
        for t in w.tracks:
            for c in t.produces:
                produced[c] = min(produced.get(c, w.num), w.num)

    any_started = False
    for w in waves:
        if w.tracks:
            if not w.owner or w.owner.startswith("<"):
                rep.error(rel, w.line, "wave %d names no integration owner" % w.num)
            order = [x.strip().upper().replace("TRACK ", "") for x in split_list(w.merge)]
            names = [t.name for t in w.tracks]
            if sorted(order) != sorted(names):
                rep.error(rel, w.line, "wave %d merge order %s does not list each of its tracks once (%s)" % (w.num, order, ", ".join(names)))
        if len(set(t.name for t in w.tracks)) != len(w.tracks):
            rep.error(rel, w.line, "wave %d has two tracks with the same name" % w.num)

        # overlap
        for i, a in enumerate(w.tracks):
            for b in w.tracks[i + 1:]:
                for pa in a.owns:
                    for pb in b.owns:
                        if overlaps(pa, pb):
                            rep.error(rel, b.line, "wave %d: track %s owns %s and track %s owns %s, which overlap; move one to another wave" % (w.num, a.name, pa, b.name, pb))
            if not a.owns:
                rep.warn(rel, a.line, "wave %d track %s lists no owned paths" % (w.num, a.name))
        wts = {}
        for t in w.tracks:
            if t.worktree and not t.worktree.startswith("<"):
                if t.worktree in wts:
                    rep.error(rel, t.line, "wave %d: tracks %s and %s share the worktree %s" % (w.num, wts[t.worktree], t.name, t.worktree))
                wts[t.worktree] = t.name
            elif w.tracks and len(w.tracks) > 1:
                rep.warn(rel, t.line, "wave %d track %s names no worktree" % (w.num, t.name))

        for t in w.tracks:
            if t.status not in TRACK_STATUSES:
                rep.error(rel, t.status_line, "wave %d track %s: unknown status %r" % (w.num, t.name, t.status))
            if t.status in ("approved", "built", "done"):
                any_started = True
            for d in t.deps:
                if not d.isdigit():
                    rep.error(rel, t.line, "wave %d track %s: dependency %r is not a wave number" % (w.num, t.name, d))
                elif int(d) >= w.num:
                    rep.error(rel, t.line, "wave %d track %s depends on wave %s, which is not an earlier wave" % (w.num, t.name, d))
                elif int(d) not in nums:
                    rep.error(rel, t.line, "wave %d track %s depends on wave %s, which the plan does not have" % (w.num, t.name, d))
            for c in t.consumes:
                if c.lower().startswith("existing"):
                    continue
                if c not in produced:
                    rep.error(rel, t.line, "wave %d track %s consumes %s, which no track produces" % (w.num, t.name, c))
                elif produced[c] >= w.num:
                    rep.error(rel, t.line, "wave %d track %s consumes %s, which is produced in wave %d, not an earlier wave" % (w.num, t.name, c, produced[c]))
            if len(t.pack) > PACK_MAX:
                rep.error(rel, t.line, "wave %d track %s: context pack has %d entries, the limit is %d" % (w.num, t.name, len(t.pack), PACK_MAX))
            if not t.pack:
                rep.warn(rel, t.line, "wave %d track %s has an empty context pack" % (w.num, t.name))
            if not t.budget or t.budget.startswith("<"):
                rep.error(rel, t.line, "wave %d track %s states no context budget" % (w.num, t.name))
            elif not re.search(r"\d", t.budget):
                rep.error(rel, t.line, "wave %d track %s: budget %r has no number" % (w.num, t.name, t.budget))

            # track results
            if t.status in PAST_APPROVED:
                rid = "RESULT-W%d%s" % (w.num, t.name)
                rp = results.get(rid)
                if rp is None:
                    rep.error(rel, t.status_line, "wave %d track %s is %s but %s.md is missing" % (w.num, t.name, t.status, rid))
                else:
                    rtext = rp.read_text(encoding="utf-8").lower()
                    for sec in RESULT_SECTIONS:
                        if not re.search(r"^##\s+" + sec, rtext, re.M):
                            rep.error(str(rp.relative_to(root)), 1, "%s has no '## %s' section" % (rid, sec.capitalize()))

    if any_started and (plan_status != "approved" or not is_person(fm.get("approved_by", ""))):
        rep.error(rel, 1, "a track has moved past planned but the wave plan is not approved by a person")

    # gates
    by_num = {w.num: w for w in waves}
    for w in waves:
        if w.num == 1:
            continue
        advanced = [t for t in w.tracks if t.status in PAST_APPROVED]
        if not advanced:
            continue
        prev = w.num - 1
        g = None
        for gid, gp in gates.items():
            gfm = frontmatter(gp.read_text(encoding="utf-8").splitlines())
            if gid.startswith("GATE-W%d-" % prev) or gid == "GATE-W%d" % prev:
                g = (gp, gfm)
        if g is None:
            rep.error(rel, advanced[0].status_line, "wave %d has a track past approved, but there is no gate record for wave %d" % (w.num, prev))
        elif g[1].get("status") not in ("approved", "done") or not is_person(g[1].get("approved_by", "")):
            rep.error(str(g[0].relative_to(root)), 1, "wave %d has a track past approved, but the wave %d gate is not approved by a person" % (w.num, prev))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Check Switchyard wave plans.")
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    sdir = root / ".switchyard"
    if not sdir.is_dir():
        print("ERROR %s: no .switchyard/ folder found" % args.root)
        return 2
    plans = sorted(sdir.glob("WAVES-*.md"))
    if not plans:
        print("no wave plan in .switchyard/, nothing to check")
        return 0
    gates = {p.stem: p for p in sdir.glob("GATE-*.md")}
    results = {p.stem: p for p in sdir.glob("RESULT-*.md")}
    rep = Report()
    for p in plans:
        check_plan(p, root, sdir, gates, results, rep)

    # out-of-pack log rows, if the table exists
    ledger = sdir / "ledger.md"
    if ledger.is_file():
        in_table = False
        for i, line in enumerate(ledger.read_text(encoding="utf-8").splitlines()):
            if line.startswith("## "):
                in_table = line.strip().lower() == "## out-of-pack reads"
                continue
            if in_table and line.strip().startswith("|"):
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) >= 2 and cells[0].lower() != "date" and not set(cells[0]) <= set("-: "):
                    if len(cells) < 4 or not all(cells[:4]):
                        rep.warn(".switchyard/ledger.md", i + 1, "out-of-pack row needs Date, Track, Opened and Why")

    order = {"ERROR": 0, "WARN": 1}
    for level, path, line, msg in sorted(rep.items, key=lambda i: (i[1], i[2], order[i[0]])):
        print("%-5s %s: %s" % (level, "%s:%d" % (path, line) if line else path, msg))
    errors = sum(1 for i in rep.items if i[0] == "ERROR")
    warns = len(rep.items) - errors
    print("%d wave plan(s) checked, %d error(s), %d warning(s)" % (len(plans), errors, warns))
    return 1 if errors or (args.strict and warns) else 0


if __name__ == "__main__":
    sys.exit(main())
