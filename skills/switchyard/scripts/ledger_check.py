#!/usr/bin/env python3
"""Check a Switchyard project's ledger and artifacts.

Usage:
    python3 ledger_check.py [PROJECT_ROOT] [--strict]

PROJECT_ROOT is the folder that contains .switchyard/ (default: the current
folder). The script reads .switchyard/ledger.md and every .switchyard/*.md
artifact and reports problems as:

    ERROR .switchyard/SPEC-saved-views.md:4: message
    WARN  .switchyard/ledger.md:12: message

Exit code 0 when there are no errors, 1 when there are (warnings alone keep
exit code 0), 2 when .switchyard/ or the ledger is missing. With --strict,
warnings also give exit code 1.

Checks:
  1. Artifact frontmatter is present and well formed: id, type, status, rev,
     upstream. The id is unique and matches the file name.
  2. Type and status use known values, and the status fits the type (only a
     story or change card is built or done, only a build report starts built).
  3. Every status change in the ledger's Status history is legal, and the
     history is a continuous chain that ends at the artifact's current status.
  4. Only a person sets approved or done. An artifact in approved or done has
     approved_by and approved_on filled in, and they do not name a skill.
  5. Each pinned upstream revision matches the upstream artifact's current rev.
     A mismatch means the artifact is stale. It is an error when the artifact
     is not marked stale, and a warning when it is.
  6. Staleness spreads down: an artifact whose upstream is stale is stale too.
  7. A downstream artifact that is built on an upstream artifact still waiting
     for approval is reported as a warning.
  8. Every artifact has a Summary for downstream and ends with a Handoff block.
  9. Each story's read list has at most 8 entries.
 10. The fix-round limit: after two fix verdicts on one story, a further build
     round needs a takeover row by a person in the Status history.
 11. Every lane override records who made it, and a light lane needs six yes
     answers unless a person overrode it.
 12. The ledger's artifact table agrees with the files (status, rev, type),
     every file has a row, and every row has a file.
 13. Every "wiki:<page-id>" entry in a read list names a page that exists.
When .switchyard/wiki/ exists, ledger_check.py also runs wiki_check.py on it
and fails if the wiki has errors. When a WAVES-*.md plan exists, it also runs
waves_check.py and fails if the wave plan has errors.

ledger_check.py always runs graph_check.py, which checks task graphs and
requirement traces, and fails if it finds errors.

Wave plans (type waves) and wave gates (type gate) follow the approval path.
Track results (type track-result) start as built, like build reports.

Needs only the Python standard library (Python 3.8 or later).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

TYPES = {"brief", "spec", "design", "interaction", "story", "change", "build",
         "review", "retro", "replan", "waves", "gate", "track-result", "graph"}
STATUSES = {"draft", "awaiting-approval", "approved", "stale", "built", "done"}
BUILDABLE = {"story", "change"}
REPORT_LIKE = {"build", "track-result"}  # records that start as built
REQUIRED_UPSTREAM = {
    "spec": {"brief"},
    "design": {"spec"},
    "interaction": {"spec"},
    "story": {"spec"},
    "build": {"story", "change"},
    "review": {"build"},
}
HANDOFF_FIELDS = ["Decided in conversation", "Options rejected", "Open questions", "Assumptions"]
READ_LIST_MAX = 8
FIX_LIMIT = 2
VERDICTS = {"accept", "fix", "reslice", "redesign", "respec", "rebrief"}

# (from, to) pairs that are legal. Moving to stale from any other status is legal too.
LEGAL = {
    ("new", "draft"), ("new", "built"), ("new", "awaiting-approval"),
    ("draft", "awaiting-approval"),
    ("awaiting-approval", "draft"), ("awaiting-approval", "approved"),
    ("approved", "built"),
    ("built", "done"),
    ("stale", "draft"), ("stale", "awaiting-approval"), ("stale", "approved"),
    ("stale", "built"),
}
PERSON_ONLY = {"approved", "done"}


class Report:
    def __init__(self) -> None:
        self.items: list = []

    def error(self, path: str, line: int, msg: str) -> None:
        self.items.append(("ERROR", path, line, msg))

    def warn(self, path: str, line: int, msg: str) -> None:
        self.items.append(("WARN", path, line, msg))

    def counts(self):
        e = sum(1 for i in self.items if i[0] == "ERROR")
        return e, len(self.items) - e


def is_skill(name: str) -> bool:
    return name.strip().lower().startswith("switchyard")


def blank(value: str) -> bool:
    v = value.strip()
    return v == "" or v.startswith("<")


def split_frontmatter(lines):
    if not lines or lines[0].strip() != "---":
        return None, None, 0
    fields, key_lines = {}, {}
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return fields, key_lines, i + 1
        m = re.match(r"^([A-Za-z_]+):\s*(.*)$", lines[i])
        if m:
            fields[m.group(1)] = m.group(2).strip()
            key_lines[m.group(1)] = i + 1
    return None, None, 0


def parse_upstream(raw: str):
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        raw = raw[1:-1]
    pins, bad = [], []
    for part in [p.strip() for p in raw.split(",") if p.strip()]:
        m = re.match(r"^([A-Za-z0-9_.\-]+)@(\d+)$", part)
        if m:
            pins.append((m.group(1), int(m.group(2))))
        else:
            bad.append(part)
    return pins, bad


def sections(lines, start):
    out, cur = [], None
    for i in range(start, len(lines)):
        m = re.match(r"^##\s+(.*?)\s*$", lines[i])
        if m:
            cur = [m.group(1), i, []]
            out.append(cur)
        elif cur is not None:
            cur[2].append((i, lines[i]))
    return out


def read_tables(lines):
    tables, heads = {}, {}
    for heading, idx, body in sections(lines, 0):
        key = heading.lower()
        heads[key] = idx + 1
        rows = []
        for i, text in body:
            s = text.strip()
            if s.startswith("|"):
                cells = [c.strip() for c in s.strip("|").split("|")]
                if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                    continue
                rows.append((i + 1, cells))
        tables[key] = rows
    return tables, heads


class Artifact:
    def __init__(self, path: Path, rel: str):
        self.path, self.rel = path, rel
        self.lines = path.read_text(encoding="utf-8").splitlines()
        self.fields, self.key_lines, self.body = split_frontmatter(self.lines)
        self.id = self.type = self.status = ""
        self.rev = 0
        self.pins = []


def load_artifacts(sdir: Path, root: Path, rep: Report):
    arts = {}
    skip = {"ledger.md", "context.md"}
    for path in sorted(p for p in sdir.rglob("*.md") if "wiki" not in p.relative_to(sdir).parts[:-1]):
        if path.name in skip:
            continue
        rel = str(path.relative_to(root))
        a = Artifact(path, rel)
        if a.fields is None:
            rep.error(rel, 1, "no frontmatter block, so this file is not a Switchyard artifact")
            continue
        missing = [k for k in ("id", "type", "status", "rev", "upstream") if k not in a.fields]
        if missing:
            rep.error(rel, 1, "frontmatter is missing " + ", ".join(missing))
            continue
        a.id, a.type, a.status = a.fields["id"], a.fields["type"], a.fields["status"]
        if blank(a.id) or "<" in a.id:
            rep.error(rel, a.key_lines["id"], "id is empty or still a placeholder: %r" % a.id)
            continue
        if path.stem != a.id:
            rep.error(rel, a.key_lines["id"], "id %r does not match the file name %r" % (a.id, path.stem))
        if a.id in arts:
            rep.error(rel, a.key_lines["id"], "duplicate id %r, also in %s" % (a.id, arts[a.id].rel))
            continue
        if a.type not in TYPES:
            rep.error(rel, a.key_lines["type"], "unknown type %r" % a.type)
        if a.status not in STATUSES:
            rep.error(rel, a.key_lines["status"], "unknown status %r" % a.status)
        try:
            a.rev = int(a.fields["rev"])
            if a.rev < 1:
                raise ValueError
        except ValueError:
            rep.error(rel, a.key_lines["rev"], "rev must be a whole number of 1 or more, got %r" % a.fields["rev"])
            a.rev = 0
        a.pins, bad = parse_upstream(a.fields["upstream"])
        for b in bad:
            rep.error(rel, a.key_lines["upstream"], "upstream entry %r is not in the form ID@rev" % b)
        arts[a.id] = a
    return arts


def check_status_fits_type(a: Artifact, rep: Report) -> None:
    if a.status in ("built", "done") and a.type not in BUILDABLE and not (a.type in REPORT_LIKE and a.status == "built"):
        rep.error(a.rel, a.key_lines["status"], "a %s cannot be %s; only a story or change card can" % (a.type, a.status))
    if a.type in REPORT_LIKE and a.status not in ("built", "stale"):
        rep.error(a.rel, a.key_lines["status"], "a %s is built or stale, not %s" % ("build report" if a.type == "build" else "track result", a.status))
    if a.status in ("approved", "done"):
        for key in ("approved_by", "approved_on"):
            if key not in a.fields or blank(a.fields[key]):
                rep.error(a.rel, a.key_lines["status"], "status is %s but %s is empty; a person fills it in" % (a.status, key))
        by = a.fields.get("approved_by", "")
        if not blank(by) and is_skill(by):
            rep.error(a.rel, a.key_lines.get("approved_by", 1), "approved_by names a skill (%s); only a person approves" % by)


def check_history(ledger_rel, rows, arts, rep):
    hist, takeovers = {}, {}
    for ln, cells in rows:
        if len(cells) < 5:
            rep.error(ledger_rel, ln, "status history row needs 5 columns: Date, Artifact, From, To, By")
            continue
        date, aid, frm, to, by = cells[:5]
        if aid.lower() == "artifact":
            continue
        if to == "escalation":
            if blank(by) or is_skill(by):
                rep.error(ledger_rel, ln, "escalation on %s must name the person it went to" % aid)
            continue
        if to == "takeover":
            if blank(by) or is_skill(by):
                rep.error(ledger_rel, ln, "takeover of %s must name the person who took over" % aid)
            takeovers.setdefault(aid, []).append(ln)
            continue
        if aid not in arts:
            rep.error(ledger_rel, ln, "status history names %r, which has no artifact file" % aid)
            continue
        hist.setdefault(aid, []).append((ln, frm, to, by))

    for aid, a in arts.items():
        entries = hist.get(aid, [])
        if not entries:
            rep.error(ledger_rel, 0, "no status history for %s; add a row for each status change" % aid)
            continue
        prev = None
        for ln, frm, to, by in entries:
            if frm not in STATUSES and frm != "new":
                rep.error(ledger_rel, ln, "%s: unknown status %r in From" % (aid, frm))
            if to not in STATUSES:
                rep.error(ledger_rel, ln, "%s: unknown status %r in To" % (aid, to))
                prev = to
                continue
            if prev is None:
                if frm != "new":
                    rep.error(ledger_rel, ln, "%s: the first history row must start from new, not %r" % (aid, frm))
            elif frm != prev:
                rep.error(ledger_rel, ln, "%s: history jumps; this row starts from %r but the last row ended at %r" % (aid, frm, prev))
            legal = (frm, to) in LEGAL or (to == "stale" and frm in STATUSES and frm != "stale")
            if not legal:
                rep.error(ledger_rel, ln, "%s: %s to %s is not a legal status change" % (aid, frm, to))
            if to in ("built", "done") and a.type not in BUILDABLE and not (a.type in REPORT_LIKE and to == "built"):
                rep.error(ledger_rel, ln, "%s: a %s cannot move to %s" % (aid, a.type, to))
            if to == "built" and frm == "new" and a.type not in REPORT_LIKE:
                rep.error(ledger_rel, ln, "%s: only a build report or track result starts as built" % aid)
            if to == "built" and frm == "approved" and a.type not in BUILDABLE:
                rep.error(ledger_rel, ln, "%s: only a story or change card moves from approved to built" % aid)
            if to in PERSON_ONLY:
                if blank(by) or is_skill(by):
                    rep.error(ledger_rel, ln, "%s: %s to %s must be made by a person, but By is %r" % (aid, frm, to, by))
            elif blank(by):
                rep.error(ledger_rel, ln, "%s: By is empty" % aid)
            prev = to
        if prev in STATUSES and a.status in STATUSES and prev != a.status:
            rep.error(a.rel, a.key_lines["status"], "status is %r but the ledger history ends at %r" % (a.status, prev))
    return takeovers


def check_upstream(arts, rep) -> None:
    for a in arts.values():
        for uid, pinned in a.pins:
            up = arts.get(uid)
            if up is None:
                rep.error(a.rel, a.key_lines["upstream"], "upstream %s has no artifact file" % uid)
                continue
            if up.rev and pinned != up.rev:
                msg = "pins %s@%d but %s is now at rev %d, so %s is stale" % (uid, pinned, uid, up.rev, a.id)
                if a.status == "stale":
                    rep.warn(a.rel, a.key_lines["upstream"], msg + " (already marked stale)")
                else:
                    rep.error(a.rel, a.key_lines["upstream"], msg + "; status is %s, mark it stale or revalidate it" % a.status)
            if up.status == "stale" and a.status != "stale" and a.type not in ("build", "review", "retro", "replan"):
                rep.error(a.rel, a.key_lines["status"], "upstream %s is stale, so %s must be stale too (status is %s)" % (uid, a.id, a.status))
            if a.status in ("approved", "built", "done") and up.status in ("draft", "awaiting-approval"):
                rep.warn(a.rel, a.key_lines["status"], "%s is %s but upstream %s is %s" % (a.id, a.status, uid, up.status))
        need = REQUIRED_UPSTREAM.get(a.type)
        if need and not any(arts[u].type in need for u, _ in a.pins if u in arts):
            rep.warn(a.rel, a.key_lines["upstream"], "a %s normally pins a %s, none is listed" % (a.type, " or ".join(sorted(need))))

    state = {}

    def visit(aid, trail):
        state[aid] = 1
        for uid, _ in arts[aid].pins:
            if uid not in arts:
                continue
            if state.get(uid) == 1:
                rep.error(arts[aid].rel, arts[aid].key_lines["upstream"], "upstream links form a cycle: " + " -> ".join(trail + [aid, uid]))
            elif not state.get(uid):
                visit(uid, trail + [aid])
        state[aid] = 2

    for aid in arts:
        if not state.get(aid):
            visit(aid, [])


def check_sections(a: Artifact, rep: Report) -> None:
    secs = sections(a.lines, a.body)
    heads = [s[0].lower() for s in secs]
    if not any(h.startswith("summary for downstream") for h in heads):
        rep.error(a.rel, 1, "missing '## Summary for downstream'")
    handoff = [s for s in secs if s[0].lower() == "handoff"]
    if not handoff:
        rep.error(a.rel, len(a.lines), "missing '## Handoff' block")
    else:
        h = handoff[-1]
        if secs[-1] is not h:
            rep.error(a.rel, h[1] + 1, "the Handoff block must be the last section")
        text = "\n".join(t for _, t in h[2]).lower()
        for f in HANDOFF_FIELDS:
            if f.lower() not in text:
                rep.error(a.rel, h[1] + 1, "Handoff block is missing the line '%s'" % f)


def check_read_lists(arts, rep) -> None:
    for a in arts.values():
        if a.type not in ("story", "change"):
            continue
        found = False
        for heading, idx, body in sections(a.lines, a.body):
            if heading.lower().startswith("read list"):
                found = True
                n = sum(1 for _, t in body if re.match(r"^\s*(\d+[.)]|[-*+])\s+\S", t))
                if n > READ_LIST_MAX:
                    rep.error(a.rel, idx + 1, "read list has %d entries, the limit is %d" % (n, READ_LIST_MAX))
                if n == 0:
                    rep.warn(a.rel, idx + 1, "read list is empty")
                for i, t in body:
                    m = re.match(r"^\s*(?:\d+[.)]|[-*+])\s+wiki:([A-Za-z0-9_\-]+)", t)
                    if not m:
                        continue
                    wdir = Path(a.path).parent / "wiki"
                    if not wdir.is_dir():
                        rep.error(a.rel, i + 1, "read list names wiki:%s but the project has no .switchyard/wiki/" % m.group(1))
                    elif not (wdir / "pages" / (m.group(1) + ".md")).is_file():
                        rep.error(a.rel, i + 1, "read list names wiki:%s, which has no page" % m.group(1))
        if a.type == "story" and not found:
            rep.error(a.rel, 1, "story has no '## Read list' section")


def verdict_of(a: Artifact):
    for heading, idx, body in sections(a.lines, a.body):
        if heading.lower() == "verdict":
            for i, t in body:
                s = t.strip().strip("*").strip(chr(96)).lower()
                if s:
                    return re.split(r"[\s|,.:]+", s)[0], i + 1
    return None, 0


def review_target(a: Artifact, arts):
    for uid, _ in a.pins:
        if uid in arts and arts[uid].type in BUILDABLE:
            return uid
    for uid, _ in a.pins:
        if uid in arts and arts[uid].type == "build":
            for v, _ in arts[uid].pins:
                if v in arts and arts[v].type in BUILDABLE:
                    return v
    return None


def round_of(aid: str, default: int) -> int:
    m = re.search(r"-r(\d+)$", aid)
    return int(m.group(1)) if m else default


def check_reviews(arts, takeovers, rep) -> None:
    fixes, accepted = {}, set()
    for a in arts.values():
        if a.type != "review":
            continue
        v, ln = verdict_of(a)
        if v is None:
            rep.error(a.rel, 1, "review has no '## Verdict' section with a verdict")
            continue
        if v not in VERDICTS:
            rep.error(a.rel, ln, "unknown verdict %r; use one of %s" % (v, ", ".join(sorted(VERDICTS))))
            continue
        tgt = review_target(a, arts)
        if tgt is None:
            rep.warn(a.rel, 1, "cannot tell which story or change card this review is about")
            continue
        if v == "fix":
            fixes.setdefault(tgt, []).append(a)
        if v == "accept":
            accepted.add(tgt)

    builds = {}
    for a in arts.values():
        if a.type == "build":
            tgt = review_target(a, arts)
            if tgt:
                builds.setdefault(tgt, []).append(a)

    for tgt, fx in fixes.items():
        if len(fx) < FIX_LIMIT or tgt in takeovers:
            continue
        later = [b for b in builds.get(tgt, []) if round_of(b.id, 1) >= FIX_LIMIT + 1]
        if later:
            b = sorted(later, key=lambda x: round_of(x.id, 1))[0]
            rep.error(b.rel, 1, "%s already has %d fix verdicts (limit %d); build round %d needs a takeover row by a person in the ledger's Status history" % (tgt, len(fx), FIX_LIMIT, round_of(b.id, 1)))
        elif len(fx) > FIX_LIMIT:
            rep.error(arts[tgt].rel, 1, "%s has %d fix verdicts, the limit is %d; a person must take over and record a takeover row" % (tgt, len(fx), FIX_LIMIT))

    for a in arts.values():
        if a.type in BUILDABLE and a.status == "done" and a.id not in accepted:
            rep.error(a.rel, a.key_lines["status"], "%s is done but no review of it has an accept verdict" % a.id)


def check_work_items(ledger_rel, rows, rep) -> None:
    for ln, cells in rows:
        if len(cells) < 5:
            rep.error(ledger_rel, ln, "work item row needs at least 5 columns")
            continue
        item, lane, triage, set_by, loops = cells[:5]
        if item.lower() == "item" or not item:
            continue
        lane = lane.lower()
        if lane not in ("light", "full"):
            rep.error(ledger_rel, ln, "%s: lane %r is not light or full" % (item, lane))
            continue
        answers = [x.strip().lower() for x in re.split(r"[,/ ]+", triage) if x.strip()]
        if len(answers) != 6 or any(x not in ("yes", "no", "y", "n") for x in answers):
            rep.error(ledger_rel, ln, "%s: triage needs six yes or no answers, got %r" % (item, triage))
            continue
        expected = "light" if all(x in ("yes", "y") for x in answers) else "full"
        by_person = not blank(set_by) and set_by.lower() != "triage" and not is_skill(set_by)
        if blank(set_by):
            rep.error(ledger_rel, ln, "%s: 'Lane set by' is empty; write triage or the person's name" % item)
        elif lane != expected and not by_person:
            rep.error(ledger_rel, ln, "%s: lane is %s but the triage answers say %s, so this is an override and 'Lane set by' must name the person (got %r)" % (item, lane, expected, set_by))
        elif set_by.lower() != "triage" and not by_person:
            rep.error(ledger_rel, ln, "%s: 'Lane set by' is %r, which is neither triage nor a person's name" % (item, set_by))
        if not re.fullmatch(r"\d+", loops):
            rep.error(ledger_rel, ln, "%s: loop count %r is not a whole number" % (item, loops))
        elif int(loops) >= 3:
            rep.warn(ledger_rel, ln, "%s: loop count is %s; a replan needs a checkpoint at three or more" % (item, loops))


def check_ledger_table(ledger_rel, rows, arts, rep) -> None:
    seen = set()
    for ln, cells in rows:
        if len(cells) < 6:
            rep.error(ledger_rel, ln, "artifact row needs 6 columns: ID, Type, Status, Rev, Upstream, Approved by")
            continue
        aid, typ, status, rev, _up, by = cells[:6]
        if aid.lower() == "id" or not aid:
            continue
        if aid in seen:
            rep.error(ledger_rel, ln, "%s is listed twice in the ledger" % aid)
        seen.add(aid)
        a = arts.get(aid)
        if a is None:
            rep.error(ledger_rel, ln, "ledger lists %s, but no artifact file has that id" % aid)
            continue
        if typ != a.type:
            rep.error(ledger_rel, ln, "%s: ledger type %r differs from the file's %r" % (aid, typ, a.type))
        if status != a.status:
            rep.error(ledger_rel, ln, "%s: ledger status %r differs from the file's %r" % (aid, status, a.status))
        if rev != str(a.rev):
            rep.error(ledger_rel, ln, "%s: ledger rev %r differs from the file's %d" % (aid, rev, a.rev))
        if a.status in ("approved", "done") and by != a.fields.get("approved_by", ""):
            rep.warn(ledger_rel, ln, "%s: ledger 'Approved by' %r differs from the file's %r" % (aid, by, a.fields.get("approved_by", "")))
    for aid, a in arts.items():
        if aid not in seen:
            rep.error(a.rel, 1, "%s has no row in the ledger's Artifacts table" % aid)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Check a Switchyard project's ledger and artifacts.")
    ap.add_argument("root", nargs="?", default=".", help="folder containing .switchyard/ (default: current folder)")
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    args = ap.parse_args(argv)

    root = Path(args.root).resolve()
    sdir = root / ".switchyard"
    ledger = sdir / "ledger.md"
    if not sdir.is_dir():
        print("ERROR %s: no .switchyard/ folder found" % args.root)
        return 2
    if not ledger.is_file():
        print("ERROR .switchyard/ledger.md: ledger is missing")
        return 2

    rep = Report()
    ledger_rel = str(ledger.relative_to(root))
    tables, heads = read_tables(ledger.read_text(encoding="utf-8").splitlines())
    for name in ("work items", "artifacts", "status history"):
        if name not in tables:
            rep.error(ledger_rel, heads.get(name, 0), "ledger has no '## %s' table" % name.capitalize())

    arts = load_artifacts(sdir, root, rep)
    for a in arts.values():
        check_status_fits_type(a, rep)
        check_sections(a, rep)
    takeovers = check_history(ledger_rel, tables.get("status history", []), arts, rep)
    check_upstream(arts, rep)
    check_read_lists(arts, rep)
    check_reviews(arts, takeovers, rep)
    check_work_items(ledger_rel, tables.get("work items", []), rep)
    check_ledger_table(ledger_rel, tables.get("artifacts", []), arts, rep)

    ctx = sdir / "context.md"
    if ctx.is_file():
        n = len(ctx.read_text(encoding="utf-8").splitlines())
        if n > 120:
            rep.warn(".switchyard/context.md", 1, "context file is %d lines, the cap is 120" % n)

    waves_failed = False
    wiki_failed = False
    order = {"ERROR": 0, "WARN": 1}
    for level, path, line, msg in sorted(rep.items, key=lambda i: (i[1], i[2], order[i[0]])):
        loc = "%s:%d" % (path, line) if line else path
        print("%-5s %s: %s" % (level, loc, msg))
    errors, warns = rep.counts()
    print("%d artifact(s) checked, %d error(s), %d warning(s)" % (len(arts), errors, warns))
    if any(sdir.glob("WAVES-*.md")):
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import waves_check
        wargs = [str(root)] + (["--strict"] if args.strict else [])
        print("--- waves")
        if waves_check.main(wargs) == 1:
            waves_failed = True
    if (sdir / "wiki").is_dir():
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import wiki_check
        wargs = [str(root)] + (["--strict"] if args.strict else [])
        print("--- wiki")
        if wiki_check.main(wargs) == 1:
            wiki_failed = True
    failed = bool(errors or (args.strict and warns)) or waves_failed or wiki_failed
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import graph_check
    print("--- graphs and traces")
    if graph_check.main([str(root)] + (["--strict"] if args.strict else [])) == 1:
        failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
