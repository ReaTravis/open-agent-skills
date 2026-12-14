#!/usr/bin/env python3
"""Tests for waves_check.py. Run from the switchyard skill folder:

    python3 scripts/test_waves_check.py

Uses the good and bad example projects in examples/ledger-check/, then copies
the good project to a temporary folder and breaks one wave rule at a time.
Needs only the Python standard library.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "waves_check.py"
LEDGER = HERE / "ledger_check.py"
GOOD = HERE.parent / "examples" / "ledger-check" / "good"
BAD = HERE.parent / "examples" / "ledger-check" / "bad"
PLAN = ".switchyard/WAVES-saved-views.md"

failures = 0


def run(project: Path, script=SCRIPT, *extra):
    p = subprocess.run([sys.executable, str(script), str(project), *extra], capture_output=True, text=True)
    return p.returncode, p.stdout


def expect(name, ok, detail=""):
    global failures
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else "\n     " + detail.strip().replace("\n", "\n     ")))
    if not ok:
        failures += 1


def edit(project: Path, rel: str, old: str, new: str):
    p = project / rel
    t = p.read_text()
    assert old in t, f"{old!r} not in {rel}"
    p.write_text(t.replace(old, new, 1))


def case(name, mutate, want_code, want_text):
    with tempfile.TemporaryDirectory() as tmp:
        proj = Path(tmp) / "p"
        shutil.copytree(GOOD, proj)
        mutate(proj)
        code, out = run(proj)
        ok = code == want_code and (want_text in out if want_text else "0 error(s), 0 warning(s)" in out)
        expect(name, ok, f"exit {code}, output:\n{out}")


W2A_PACK = """  3. UX-saved-views section M-01
- Budget: 600 lines"""


def main() -> int:
    code, out = run(GOOD)
    expect("good example wave plan passes with no findings", code == 0 and "0 error(s), 0 warning(s)" in out, out)

    code, out = run(BAD)
    wanted = [
        "which overlap",
        "depends on wave 2, which is not an earlier wave",
        "context pack has 9 entries",
        "the wave 1 gate is not approved by a person",
        "RESULT-W2A.md is missing",
    ]
    missing = [w for w in wanted if w not in out]
    expect("bad example reports overlap, dependency, pack, gate and missing result", code == 1 and not missing,
           f"exit {code}, missing {missing}, output:\n{out}")

    case("exact same file owned twice in a wave fails",
         lambda p: edit(p, PLAN, "  - src/views/url.ts\n", "  - src/views/types.ts\n"), 1, "which overlap")
    case("a file inside a folder owned by another track fails",
         lambda p: edit(p, PLAN, "  - src/views/list/\n", "  - src/views/save/dialog.tsx\n"), 1, "which overlap")
    case("a dependency on a later wave fails",
         lambda p: edit(p, PLAN, "- Depends on waves: none\n- Worktree: ../app-w1a", "- Depends on waves: 2\n- Worktree: ../app-w1a"),
         1, "not an earlier wave")
    case("a contract consumed from the same wave fails",
         lambda p: edit(p, PLAN, "- Consumes: none\n- Produces: CONTRACT-view-url", "- Consumes: CONTRACT-storage\n- Produces: CONTRACT-view-url"),
         1, "not an earlier wave")
    case("a contract nobody produces fails",
         lambda p: edit(p, PLAN, "- Consumes: CONTRACT-storage, CONTRACT-view-url", "- Consumes: CONTRACT-storage, CONTRACT-missing"),
         1, "which no track produces")
    case("a pack of 9 entries fails",
         lambda p: edit(p, PLAN, W2A_PACK, W2A_PACK.replace("- Budget", "".join("  %d. extra-%d\n" % (k, k) for k in range(4, 10)) + "- Budget")),
         1, "context pack has 9 entries")
    case("a missing budget fails",
         lambda p: edit(p, PLAN, "- Budget: 400 lines\n", ""), 1, "states no context budget")
    case("a shared worktree in one wave fails",
         lambda p: edit(p, PLAN, "../app-w1b", "../app-w1a"), 1, "share the worktree")
    case("a missing integration owner fails",
         lambda p: edit(p, PLAN, "Integration owner: Travis\nMerge order: A, B\n\n### Track A\n- Stories: STORY-01", "Integration owner:\nMerge order: A, B\n\n### Track A\n- Stories: STORY-01"),
         1, "names no integration owner")
    case("a merge order that skips a track fails",
         lambda p: edit(p, PLAN, "Merge order: A, B\n\n### Track A\n- Stories: STORY-C1", "Merge order: A\n\n### Track A\n- Stories: STORY-C1"),
         1, "does not list each of its tracks once")
    case("an unapproved wave 1 gate blocks wave 2",
         lambda p: (edit(p, ".switchyard/GATE-W1-saved-views.md", "status: approved", "status: awaiting-approval"),
                    edit(p, ".switchyard/GATE-W1-saved-views.md", "approved_by: Travis", "approved_by:")),
         1, "not approved by a person")
    case("a wave 1 gate approved by a skill does not count",
         lambda p: edit(p, ".switchyard/GATE-W1-saved-views.md", "approved_by: Travis", "approved_by: switchyard-waves"),
         1, "not approved by a person")

    def no_gate(p):
        (p / ".switchyard/GATE-W1-saved-views.md").unlink()
    case("a missing gate record blocks the next wave", no_gate, 1, "no gate record for wave 1")

    def wave2_approved_only(p):
        (p / ".switchyard/GATE-W1-saved-views.md").unlink()
        edit(p, PLAN, "- Status: built\n\n### Track B\n- Stories: STORY-02", "- Status: approved\n\n### Track B\n- Stories: STORY-02")
        edit(p, PLAN, "- Status: built\n\n## Wave 3", "- Status: approved\n\n## Wave 3")
    case("next-wave tracks may be approved before the gate", wave2_approved_only, 0, "")

    def missing_result(p):
        (p / ".switchyard/RESULT-W1B.md").unlink()
    case("a built track without a result fails", missing_result, 1, "RESULT-W1B.md is missing")
    case("a track result without its Decisions section fails",
         lambda p: edit(p, ".switchyard/RESULT-W2B.md", "## Decisions", "## Choices"), 1, "no '## Decisions' section")
    case("a track past planned under an unapproved plan fails",
         lambda p: (edit(p, PLAN, "status: approved", "status: awaiting-approval"), edit(p, PLAN, "approved_by: Travis", "approved_by:")),
         1, "wave plan is not approved by a person")
    case("an unknown track status fails",
         lambda p: edit(p, PLAN, "- Status: done\n\n### Track B", "- Status: finished\n\n### Track B"), 1, "unknown status")
    case("an incomplete out-of-pack row warns",
         lambda p: edit(p, ".switchyard/ledger.md", "| 2026-12-14 | W2A | src/views/list/ | wanted to see how the list reads a view |",
                        "| 2026-12-14 | W2A | src/views/list/ |  |"),
         0, "out-of-pack row needs")

    def no_plan(p):
        for f in (p / ".switchyard").glob("WAVES-*.md"):
            f.unlink()
    case("a project without a wave plan passes", no_plan, 0, "nothing to check")

    code, out = run(BAD, LEDGER)
    expect("ledger_check runs the wave check on the bad example", code == 1 and "--- waves" in out and "which overlap" in out, out)
    code, out = run(GOOD, LEDGER)
    expect("ledger_check passes the good example including waves", code == 0 and "--- waves" in out, out)

    print("%d failure(s)" % failures)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
