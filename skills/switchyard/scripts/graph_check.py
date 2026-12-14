#!/usr/bin/env python3
"""Check Switchyard task graphs and requirement traces.

Usage:
    python3 graph_check.py [PROJECT_ROOT] [--strict]

Reads every .switchyard/*.md artifact (not the wiki) and looks for two
sections:

    ## Task graph
    Graph loop cap: 4
    | Node | Kind | Exit condition | Covers | Max iterations | Iterations | Next |
    |---|---|---|---|---|---|---|
    | plan | plan | tasks listed | none | 1 | 1 | do |
    | do | do | code written | none | 3 | 1 | check |
    | check | check | every covered check passes | R-01/a | 3 | 1 | done, do |
    | done | end | every covered requirement passes with evidence | R-01/a | 1 | 1 | none |

    ## Requirement trace
    | Requirement | Check | Evidence | Result |
    |---|---|---|---|
    | R-01/a | npm test -- save | save.test.ts:42, 3 passed | pass |

A GRAPH-*.md file is a task graph artifact: it holds the graph for one
artifact or track and pins it in upstream.

Exit code 0 when there are no errors, 1 when there are, 2 when .switchyard/
or the ledger is missing. With --strict, warnings also give exit code 1.

Checks:
  1. Every task graph node has an exit condition, a known kind, and loop caps
     (Max iterations on the node, Graph loop cap on the graph).
  2. No orphan nodes: every node is reachable from the first node, every Next
     entry names a node in the graph or "done", and the graph can reach an end.
  3. A node or graph over its cap needs an escalation row in the ledger's
     Status history: "<date> | <artifact> | <status> | escalation | <person>".
  4. A built or done story or change card, and a built track result, has a
     requirement trace (in its latest build report, in the track result, or in
     a graph pinned to it). Every requirement it owns appears with result pass
     and non-empty evidence. A story owns the IDs in its Covers section. A
     change card owns its CHG/<letter> checks. A track owns the Covers of its
     stories.
  5. The latest review of a built or done story or change card cannot be
     accept unless that trace passes.
  6. Every trace ID exists in the spec or change card.
  7. A build report or track result without a task graph is a warning.

Needs only the Python standard library.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

KINDS = {"plan", "do", "check", "end"}
ID_RE = re.compile(r"\b(?:R-\d+(?:/[a-z])?|C-\d+|CHG/[a-z])\b")


class Report:
    def __init__(self):
        self.items = []

    def error(self, path, line, msg):
        self.items.append(("ERROR", path, line, msg))

    def warn(self, path, line, msg):
        self.items.append(("WARN", path, line, msg))


def frontmatter(lines):
    if not lines or lines[0].strip() != "---":
        return {}, 0
    fields = {}
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return fields, i + 1
        if ":" in lines[i]:
            k, v = lines[i].split(":", 1)
            fields[k.strip()] = v.strip()
    return fields, len(lines)


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def is_sep(cs):
    return all(set(c) <= set("-: ") for c in cs)


def sections(lines, start):
    out, head, body = [], None, []
    for i in range(start, len(lines)):
        m = re.match(r"^##\s+(.*?)\s*$", lines[i])
        if m:
            if head is not None:
                out.append((head, body))
            head, body = m.group(1), []
        elif head is not None:
            body.append((i + 1, lines[i]))
    if head is not None:
        out.append((head, body))
    return out


def section(secs, name):
    for h, b in secs:
        if h.lower().startswith(name):
            return b
    return None


def table(body):
    rows, header = [], None
    for ln, t in body or []:
        if t.strip().startswith("|"):
            cs = cells(t)
            if is_sep(cs):
                continue
            if header is None:
                header = [c.lower() for c in cs]
                continue
            rows.append((ln, dict(zip(header, cs))))
    return rows


def ids_in(text):
    return ID_RE.findall(text or "")


def num(s):
    m = re.search(r"\d+", s or "")
    return int(m.group(0)) if m else None


class Art:
    def __init__(self, path, root):
        self.path = path
        self.rel = str(path.relative_to(root))
        self.lines = path.read_text(encoding="utf-8").splitlines()
        self.fm, end = frontmatter(self.lines)
        self.id = self.fm.get("id", path.stem)
        self.type = self.fm.get("type", "")
        self.status = self.fm.get("status", "")
        self.upstream = re.findall(r"([A-Za-z0-9][A-Za-z0-9._-]*)@", self.fm.get("upstream", ""))
        self.secs = sections(self.lines, end)


def check_graph(a: Art, body, escalated, rep: Report):
    cap = None
    for ln, t in body:
        m = re.match(r"^\s*Graph loop cap:\s*(.*)$", t)
        if m:
            cap = num(m.group(1))
    if cap is None:
        rep.error(a.rel, 1, "%s: task graph has no 'Graph loop cap'" % a.id)
    rows = table(body)
    if not rows:
        rep.error(a.rel, 1, "%s: task graph has no node table" % a.id)
        return
    nodes, order = {}, []
    total = 0
    for ln, r in rows:
        name = r.get("node", "").strip()
        if not name:
            rep.error(a.rel, ln, "%s: task graph row has no node name" % a.id)
            continue
        if name in nodes:
            rep.error(a.rel, ln, "%s: node %s appears twice" % (a.id, name))
        nodes[name] = (ln, r)
        order.append(name)
        kind = r.get("kind", "").lower()
        if kind not in KINDS:
            rep.error(a.rel, ln, "%s: node %s has unknown kind %r, use plan, do, check or end" % (a.id, name, kind))
        ex = r.get("exit condition", "")
        if not ex or ex.lower() in ("none", "-") or ex.startswith("<"):
            rep.error(a.rel, ln, "%s: node %s has no exit condition" % (a.id, name))
        mx, it = num(r.get("max iterations", "")), num(r.get("iterations", ""))
        if mx is None:
            rep.error(a.rel, ln, "%s: node %s has no Max iterations" % (a.id, name))
        if it is None:
            rep.warn(a.rel, ln, "%s: node %s has no Iterations count" % (a.id, name))
        if "next" not in r:
            rep.error(a.rel, ln, "%s: task graph table has no Next column" % a.id)
        if mx is not None and it is not None:
            total += it
            if it > mx and a.id not in escalated:
                rep.error(a.rel, ln, "%s: node %s ran %d times, its cap is %d, and no escalation row names %s" % (a.id, name, it, mx, a.id))
    if cap is not None and total > cap and a.id not in escalated:
        rep.error(a.rel, 1, "%s: graph ran %d iterations in total, its cap is %d, and no escalation row names %s" % (a.id, total, cap, a.id))

    # edges and orphans
    nxt = {}
    for name in order:
        ln, r = nodes[name]
        raw = r.get("next", "")
        targets = [x.strip() for x in re.split(r"[,;]", raw) if x.strip() and x.strip().lower() not in ("none", "-") and not (x.strip().lower() == "done" and "done" not in nodes)]
        nxt[name] = []
        for t in targets:
            if t not in nodes:
                rep.error(a.rel, ln, "%s: node %s points to %s, which is not a node in this graph" % (a.id, name, t))
            else:
                nxt[name].append(t)
    if not order:
        return
    seen, stack = set(), [order[0]]
    while stack:
        n = stack.pop()
        if n in seen:
            continue
        seen.add(n)
        stack.extend(nxt.get(n, []))
    for name in order:
        if name not in seen:
            rep.error(a.rel, nodes[name][0], "%s: node %s is an orphan, not reachable from the first node %s" % (a.id, name, order[0]))
    ends = {n for n in order if nodes[n][1].get("kind", "").lower() == "end"}
    if not ends:
        rep.error(a.rel, 1, "%s: task graph has no end node" % a.id)
    else:
        # can an end be reached, and does every reachable node lead toward one
        rev = {}
        for n, ts in nxt.items():
            for t in ts:
                rev.setdefault(t, []).append(n)
        back, stack = set(), list(ends)
        while stack:
            n = stack.pop()
            if n in back:
                continue
            back.add(n)
            stack.extend(rev.get(n, []))
        for name in order:
            if name in seen and name not in back:
                rep.error(a.rel, nodes[name][0], "%s: node %s cannot reach an end node" % (a.id, name))
    for name in ends:
        raw = nodes[name][1].get("next", "").strip().lower()
        if raw not in ("none", "-", "done", ""):
            rep.warn(a.rel, nodes[name][0], "%s: end node %s lists a next node" % (a.id, name))


def trace_rows(a: Art):
    b = section(a.secs, "requirement trace")
    if b is None:
        return None
    out = {}
    for ln, r in table(b):
        rid = r.get("requirement", "").strip()
        if rid:
            out[rid] = (ln, r.get("check", "").strip(), r.get("evidence", "").strip(), r.get("result", "").strip().lower())
    return out


def round_of(aid):
    m = re.search(r"-r(\d+)$", aid)
    return int(m.group(1)) if m else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Check Switchyard task graphs and requirement traces.")
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    sdir = root / ".switchyard"
    if not sdir.is_dir() or not (sdir / "ledger.md").is_file():
        print("ERROR %s: no .switchyard/ folder with a ledger" % args.root)
        return 2
    rep = Report()
    arts = {}
    for p in sorted(sdir.glob("*.md")):
        if p.name in ("ledger.md", "context.md"):
            continue
        a = Art(p, root)
        arts[a.id] = a

    # escalations
    escalated = set()
    in_hist = False
    for line in (sdir / "ledger.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            in_hist = line.strip().lower() == "## status history"
            continue
        if in_hist and line.strip().startswith("|"):
            cs = cells(line)
            if len(cs) >= 5 and cs[3].lower() == "escalation":
                if cs[4] and not cs[4].lower().startswith("switchyard"):
                    escalated.add(cs[1])
                else:
                    rep.error(".switchyard/ledger.md", 0, "escalation on %s must name the person it went to" % cs[1])

    # known requirement IDs
    known = set()
    for a in arts.values():
        if a.type in ("spec", "change"):
            known |= set(ids_in("\n".join(a.lines)))

    graphs_for = {}  # owner id -> graph artifact
    graph_count = 0
    for a in arts.values():
        body = section(a.secs, "task graph")
        if body is None:
            if a.type == "graph":
                rep.error(a.rel, 1, "%s is a graph artifact but has no '## Task graph' section" % a.id)
            continue
        graph_count += 1
        # escalation may name the graph file or its owner
        owners = [a.id] + a.upstream
        esc = escalated | ({a.id} if any(o in escalated for o in owners) else set())
        check_graph(a, body, esc, rep)
        if a.type == "graph":
            for u in a.upstream:
                graphs_for[u] = a
        else:
            graphs_for[a.id] = a

    latest = {}
    for a in arts.values():
        if a.type == "build":
            key = re.sub(r"-r\d+$", "", a.id)
            if key not in latest or round_of(a.id) > round_of(latest[key].id):
                latest[key] = a
    current = {a.id for a in latest.values()}
    for a in arts.values():
        if a.type == "build" and a.id not in current:
            continue
        if a.type in ("build", "track-result") and section(a.secs, "task graph") is None and a.id not in graphs_for:
            rep.warn(a.rel, 1, "%s has no task graph" % a.id)

    # traces: validate IDs everywhere
    for a in arts.values():
        tr = trace_rows(a)
        if tr is None:
            continue
        for rid, (ln, chk, ev, res) in tr.items():
            if rid not in known:
                rep.error(a.rel, ln, "%s: trace names %s, which is not in the spec or change card" % (a.id, rid))
            if res not in ("pass", "fail"):
                rep.error(a.rel, ln, "%s: trace result for %s is %r, use pass or fail" % (a.id, rid, res))

    def trace_for(owner_ids):
        for oid in owner_ids:
            if oid in arts:
                tr = trace_rows(arts[oid])
                if tr is not None:
                    return arts[oid], tr
                g = graphs_for.get(oid)
                if g is not None:
                    tr = trace_rows(g)
                    if tr is not None:
                        return g, tr
        return None, None

    def require(owner: Art, owned, holder_ids, label):
        src, tr = trace_for(holder_ids)
        if tr is None:
            rep.error(owner.rel, owner_line(owner), "%s is %s but has no requirement trace" % (label, owner.status))
            return False
        ok = True
        for rid in owned:
            if rid not in tr:
                rep.error(src.rel, 1, "%s: requirement %s is owned by %s but missing from the trace" % (src.id, rid, label))
                ok = False
                continue
            ln, chk, ev, res = tr[rid]
            if res != "pass":
                rep.error(src.rel, ln, "%s: requirement %s is %s in the trace, so %s cannot be %s" % (src.id, rid, res or "unset", label, owner.status))
                ok = False
            if not ev or ev.lower() in ("none", "-") or ev.startswith("<"):
                rep.error(src.rel, ln, "%s: requirement %s has no evidence in the trace" % (src.id, rid))
                ok = False
        return ok

    def owner_line(a):
        return 4

    def covers(story: Art):
        b = section(story.secs, "covers")
        return ids_in("\n".join(t for _, t in b)) if b else []

    builds = {}
    for a in arts.values():
        if a.type == "build":
            for u in a.upstream:
                builds.setdefault(u, []).append(a)
    reviews = {}
    for a in arts.values():
        if a.type == "review":
            tgt = None
            for u in a.upstream:
                if u in arts and arts[u].type in ("story", "change"):
                    tgt = u
            if tgt is None:
                for u in a.upstream:
                    if u in arts and arts[u].type == "build":
                        for v in arts[u].upstream:
                            if v in arts and arts[v].type in ("story", "change"):
                                tgt = v
            if tgt:
                reviews.setdefault(tgt, []).append(a)

    def verdict(rv: Art):
        b = section(rv.secs, "verdict") or []
        for _, t in b:
            s = t.strip().strip("*").lower()
            if s:
                return re.split(r"[\s|,.:]+", s)[0]
        return None

    for a in arts.values():
        if a.type in ("story", "change") and a.status in ("built", "done"):
            if a.type == "story":
                owned = covers(a)
            else:
                owned = sorted(set(i for i in ids_in("\n".join(t for _, t in (section(a.secs, "checks") or []))) if i.startswith("CHG/")))
            bs = sorted(builds.get(a.id, []), key=lambda x: round_of(x.id))
            holders = [b.id for b in reversed(bs)] + [a.id]
            ok = require(a, owned, holders, a.id)
            rvs = sorted(reviews.get(a.id, []), key=lambda x: round_of(x.id))
            if rvs and verdict(rvs[-1]) == "accept" and not ok:
                rep.error(rvs[-1].rel, 1, "%s accepts %s, but its requirement trace is missing or failing" % (rvs[-1].id, a.id))

    # tracks
    for plan in sorted(sdir.glob("WAVES-*.md")):
        lines = plan.read_text(encoding="utf-8").splitlines()
        wave, track, status = None, None, None
        tracks = []
        for line in lines:
            m = re.match(r"^##\s+Wave\s+(\d+)", line.strip())
            if m:
                wave, track = int(m.group(1)), None
                continue
            m = re.match(r"^###\s+Track\s+([A-Za-z0-9]+)", line.strip())
            if m:
                track = {"wave": wave, "name": m.group(1).upper(), "stories": [], "status": "planned"}
                tracks.append(track)
                continue
            if track is None:
                continue
            m = re.match(r"^-\s+Stories:\s*(.*)$", line.strip())
            if m:
                track["stories"] = [s.strip() for s in m.group(1).split(",") if s.strip() and s.strip().lower() != "none"]
            m = re.match(r"^-\s+Status:\s*(\S+)", line.strip())
            if m:
                track["status"] = m.group(1).lower()
        for t in tracks:
            if t["status"] not in ("built", "done"):
                continue
            rid = "RESULT-W%d%s" % (t["wave"], t["name"])
            if rid not in arts:
                continue  # waves_check reports the missing result
            owned, missing = [], []
            for s in t["stories"]:
                if s in arts:
                    owned += covers(arts[s])
                else:
                    missing.append(s)
            label = "wave %d track %s" % (t["wave"], t["name"])
            src, tr = trace_for([rid])
            if tr is None:
                rep.error(arts[rid].rel, 1, "%s is %s but has no requirement trace" % (label, t["status"]))
                continue
            if missing and not tr:
                rep.error(src.rel, 1, "%s: requirement trace is empty, and its stories %s have no files to read Covers from" % (label, ", ".join(missing)))
            for r in owned:
                if r not in tr:
                    rep.error(src.rel, 1, "%s: requirement %s is owned by %s but missing from the trace" % (src.id, r, label))
                else:
                    ln, chk, ev, res = tr[r]
                    if res != "pass":
                        rep.error(src.rel, ln, "%s: requirement %s is %s in the trace, so %s cannot be %s" % (src.id, r, res or "unset", label, t["status"]))
                    if not ev or ev.lower() in ("none", "-"):
                        rep.error(src.rel, ln, "%s: requirement %s has no evidence in the trace" % (src.id, r))

    order = {"ERROR": 0, "WARN": 1}
    for level, path, line, msg in sorted(rep.items, key=lambda i: (i[1], i[2], order[i[0]])):
        print("%-5s %s: %s" % (level, "%s:%d" % (path, line) if line else path, msg))
    errors = sum(1 for i in rep.items if i[0] == "ERROR")
    warns = len(rep.items) - errors
    print("%d task graph(s) checked, %d error(s), %d warning(s)" % (graph_count, errors, warns))
    return 1 if errors or (args.strict and warns) else 0


if __name__ == "__main__":
    sys.exit(main())
