#!/usr/bin/env python3
"""Tests for graph_check.py. Run from the switchyard skill folder:

    python3 scripts/test_graph_check.py

Uses the good and bad example projects in examples/ledger-check/, then copies
the good project to a temporary folder and breaks one graph or trace rule at a
time. Needs only the Python standard library.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "graph_check.py"
LEDGER = HERE / "ledger_check.py"
GOOD = HERE.parent / "examples" / "ledger-check" / "good"
BAD = HERE.parent / "examples" / "ledger-check" / "bad"
S = ".switchyard/"
R2 = S + "BUILD-STORY-01-save-view-r2.md"
W2A = S + "RESULT-W2A.md"

failures = 0


def run(project, script=SCRIPT):
    p = subprocess.run([sys.executable, str(script), str(project)], capture_output=True, text=True)
    return p.returncode, p.stdout


def expect(name, ok, detail=""):
    global failures
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else "\n     " + detail.strip().replace("\n", "\n     ")))
    if not ok:
        failures += 1


def edit(project, rel, old, new):
    p = project / rel
    t = p.read_text()
    assert old in t, "%r not in %s" % (old, rel)
    p.write_text(t.replace(old, new, 1))


def case(name, mutate, want_code, want_text):
    with tempfile.TemporaryDirectory() as tmp:
        proj = Path(tmp) / "p"
        shutil.copytree(GOOD, proj)
        mutate(proj)
        code, out = run(proj)
        ok = code == want_code and (want_text in out if want_text else "0 error(s), 0 warning(s)" in out)
        expect(name, ok, "exit %d, output:\n%s" % (code, out))


TRACE_ROW = "| R-01/a | npm test -- save-view | src/views/save/save.test.ts:42, 3 passed | pass |"


def main():
    code, out = run(GOOD)
    expect("good example graphs and traces pass with no findings", code == 0 and "0 error(s), 0 warning(s)" in out, out)

    code, out = run(BAD)
    wanted = ["has no exit condition", "is an orphan", "ran 4 times, its cap is 2", "graph ran 8 iterations",
              "is fail in the trace", "has no evidence in the trace", "which is not in the spec or change card",
              "has no requirement trace"]
    missing = [w for w in wanted if w not in out]
    expect("bad example reports graph and trace problems", code == 1 and not missing, "exit %d, missing %s, output:\n%s" % (code, missing, out))

    case("a node without an exit condition fails",
         lambda p: edit(p, W2A, "| do | do | the change is written and the narrow tests run |", "| do | do |  |"),
         1, "node do has no exit condition")
    case("a node without Max iterations fails",
         lambda p: edit(p, W2A, "| do | do | the change is written and the narrow tests run | R-01/a | 3 |", "| do | do | the change is written and the narrow tests run | R-01/a |  |"),
         1, "node do has no Max iterations")
    case("a graph without a loop cap fails",
         lambda p: edit(p, W2A, "Graph loop cap: 4\n", ""), 1, "no 'Graph loop cap'")
    case("an orphan node fails",
         lambda p: edit(p, W2A, "| done | end |", "| stray | do | unused | none | 1 | 1 | done |\n| done | end |"),
         1, "node stray is an orphan")
    case("a Next entry that names no node fails",
         lambda p: edit(p, W2A, "| 3 | 1 | check |", "| 3 | 1 | nowhere |"), 1, "points to nowhere")
    case("a node that cannot reach the end fails",
         lambda p: edit(p, W2A, "| 3 | 1 | done, do |", "| 3 | 1 | do |"), 1, "cannot reach an end node")

    def over_cap(p):
        edit(p, W2A, "| check | check | every covered requirement passes with evidence | R-01/a | 3 | 1 |", "| check | check | every covered requirement passes with evidence | R-01/a | 3 | 4 |")
    case("a node over its cap without an escalation fails", over_cap, 1, "ran 4 times, its cap is 3")

    def over_cap_escalated(p):
        over_cap(p)
        led = p / S / "ledger.md"
        t = led.read_text()
        i = t.index("\n## Notes")
        led.write_text(t[:i].rstrip("\n") + "\n| 2026-12-15 | RESULT-W2A | built | escalation | Travis |\n" + t[i:])
    case("a node over its cap with an escalation to a person passes", over_cap_escalated, 0, "")

    def graph_over_cap(p):
        edit(p, W2A, "Graph loop cap: 4", "Graph loop cap: 2")
    case("a graph over its total cap fails", graph_over_cap, 1, "iterations in total, its cap is 2")

    case("a failing trace entry blocks done",
         lambda p: edit(p, R2, TRACE_ROW, TRACE_ROW.replace("| pass |", "| fail |")), 1, "is fail in the trace")
    case("a trace entry without evidence blocks done",
         lambda p: edit(p, R2, TRACE_ROW, "| R-01/a | npm test -- save-view |  | pass |"), 1, "has no evidence")
    case("a missing owned requirement blocks done",
         lambda p: edit(p, R2, TRACE_ROW + "\n", ""), 1, "missing from the trace")
    case("a trace ID that is not in the spec fails",
         lambda p: edit(p, R2, TRACE_ROW, TRACE_ROW + "\n| R-07/a | npm test | out | pass |"), 1, "which is not in the spec or change card")

    def no_trace(p):
        f = p / W2A
        t = f.read_text()
        s = t.index("## Requirement trace")
        e = t.index("## Handoff")
        f.write_text(t[:s] + t[e:])
    case("a built track without a trace fails", no_trace, 1, "wave 2 track A is built but has no requirement trace")
    case("a track trace missing an owned requirement fails",
         lambda p: edit(p, S + "RESULT-W2B.md", "| R-01/b | npm test -- list-views reload | src/views/list/list.test.ts:31, view still listed | pass |\n", ""),
         1, "requirement R-01/b is owned by wave 2 track B")

    def separate_graph(p):
        f = p / R2
        t = f.read_text()
        s = t.index("## Task graph")
        e = t.index("## Requirement trace")
        block = t[s:e]
        f.write_text(t[:s] + t[e:])
        (p / S / "GRAPH-STORY-01-save-view.md").write_text(
            "---\nid: GRAPH-STORY-01-save-view\ntype: graph\nstatus: draft\nrev: 1\nupstream: [BUILD-STORY-01-save-view-r2@1]\n---\n\n# Graph\n\n"
            + block.replace("| do | do | the change is written and the narrow tests run |", "| do | do |  |")
            + "## Summary for downstream\nx\n\n## Handoff\n- Decided in conversation:\n- Options rejected, and why:\n- Open questions:\n- Assumptions:\n")
    case("a separate GRAPH file is checked", separate_graph, 1, "node do has no exit condition")

    code, out = run(BAD, LEDGER)
    expect("ledger_check runs the graph check and still reports waves", code == 1 and "--- graphs and traces" in out and "which overlap" in out, out)
    code, out = run(GOOD, LEDGER)
    expect("ledger_check passes the good example including graphs", code == 0 and "--- graphs and traces" in out, out)

    print("%d failure(s)" % failures)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
