#!/usr/bin/env python3
"""Tests for ledger_check.py. Run from the switchyard skill folder:

    python3 scripts/test_ledger_check.py

Uses the good and bad example projects in examples/ledger-check/, then copies
the good project to a temporary folder and breaks one rule at a time.
Needs only the Python standard library.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "ledger_check.py"
GOOD = HERE.parent / "examples" / "ledger-check" / "good"
BAD = HERE.parent / "examples" / "ledger-check" / "bad"

failures = 0


def run(project: Path, *extra):
    p = subprocess.run([sys.executable, str(SCRIPT), str(project), *extra], capture_output=True, text=True)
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
        expect(name, code == want_code and want_text in out, f"exit {code}, output:\n{out}")


def main() -> int:
    code, out = run(GOOD)
    expect("good example passes with no findings", code == 0 and "0 error(s), 0 warning(s)" in out, out)

    code, out = run(BAD)
    wanted = [
        "missing '## Handoff' block",
        "so DESIGN-saved-views is stale",
        "approved_by names a skill",
        "fix verdicts (limit 2)",
        "read list has 9 entries",
        "must name the person",
        "must be made by a person",
        "ledger rev '1' differs",
    ]
    missing = [w for w in wanted if w not in out]
    expect("bad example fails and names each planted problem", code == 1 and not missing, f"exit {code}, missing {missing}\n{out}")

    code, out = run(Path(tempfile.gettempdir()) / "switchyard-no-such-project")
    expect("missing .switchyard exits 2", code == 2, out)

    case("illegal status change is caught",
         lambda p: edit(p, ".switchyard/ledger.md", "| BRIEF-saved-views | new | draft |", "| BRIEF-saved-views | new | approved |"),
         1, "is not a legal status change")
    case("history that does not end at the current status is caught",
         lambda p: edit(p, ".switchyard/SPEC-saved-views.md", "status: approved", "status: stale"),
         1, "ledger history ends at")
    case("done set by a skill is caught",
         lambda p: edit(p, ".switchyard/ledger.md", "| STORY-01-save-view | built | done | Travis |", "| STORY-01-save-view | built | done | switchyard-review |"),
         1, "must be made by a person")
    case("approved without approved_by is caught",
         lambda p: edit(p, ".switchyard/DESIGN-saved-views.md", "approved_by: Travis", "approved_by:"),
         1, "approved_by is empty")

    def stale_marked(p):
        edit(p, ".switchyard/SPEC-saved-views.md", "rev: 1", "rev: 2")
        led = p / ".switchyard" / "ledger.md"
        lt = led.read_text().replace("| SPEC-saved-views | spec | approved | 1 |", "| SPEC-saved-views | spec | approved | 2 |")
        for f, was in (("DESIGN-saved-views", "approved"), ("UX-saved-views", "approved"), ("STORY-01-save-view", "done"), ("STORY-02-list-views", "built"), ("STORY-C1-view-model", "done"), ("STORY-C2-url-format", "done"), ("WAVES-saved-views", "approved"), ("GATE-W1-saved-views", "approved"), ("RESULT-W1A", "built"), ("RESULT-W1B", "built"), ("RESULT-W2A", "built"), ("RESULT-W2B", "built")):
            lt = lt.replace(f"| {f} | ", f"| {f} | ", 1)
            import re as _re
            lt = _re.sub(rf"^\| {f} \| ([\w-]+) \| {was} \|", rf"| {f} | \1 | stale |", lt, flags=_re.M)
            lt = lt.replace("\n## Notes", f"\n| 2026-12-15 | {f} | {was} | stale | switchyard-replan |\n\n## Notes", 1)
            fp = p / ".switchyard" / f"{f}.md"
            t = fp.read_text()
            import re
            t = re.sub(r"^status: .*$", "status: stale", t, count=1, flags=re.M)
            fp.write_text(t)
        led.write_text(lt)
        # wiki pages that cite the stale artifacts are marked stale too
        for wp in (p / ".switchyard" / "wiki" / "pages").glob("*.md"):
            wp.write_text(wp.read_text().replace("status: current", "status: stale", 1))
        # a stale gate must be revalidated before the next wave builds, so the
        # every track goes back to planned for this ledger-only case
        plan = p / ".switchyard" / "WAVES-saved-views.md"
        pt = plan.read_text()
        plan.write_text(pt.replace("- Status: built", "- Status: planned").replace("- Status: done", "- Status: planned"))
    with tempfile.TemporaryDirectory() as tmp:
        proj = Path(tmp) / "p"
        shutil.copytree(GOOD, proj)
        stale_marked(proj)
        code, out = run(proj)
        expect("a revision mismatch already marked stale is only a warning", code == 0 and "already marked stale" in out, out)
        code, out = run(proj, "--strict")
        expect("--strict turns warnings into a failing exit", code == 1, out)

    def spread(p):
        edit(p, ".switchyard/SPEC-saved-views.md", "status: approved", "status: stale")
    case("staleness must spread to downstream artifacts", spread, 1, "must be stale too")

    case("missing Summary for downstream is caught",
         lambda p: edit(p, ".switchyard/UX-saved-views.md", "## Summary for downstream", "## Overview"),
         1, "missing '## Summary for downstream'")
    case("unknown verdict is caught",
         lambda p: edit(p, ".switchyard/REVIEW-STORY-01-save-view-r1.md", "\nfix\n", "\nmaybe\n"),
         1, "unknown verdict")
    case("light lane with a no answer and no person is caught",
         lambda p: edit(p, ".switchyard/ledger.md", "| row-count | light | yes, yes, yes, yes, yes, yes |", "| row-count | light | yes, no, yes, yes, yes, yes |"),
         1, "this is an override")
    case("ledger row without a file is caught",
         lambda p: (p / ".switchyard" / "UX-saved-views.md").unlink(),
         1, "no artifact file has that id")
    case("upstream pointing at a missing artifact is caught",
         lambda p: edit(p, ".switchyard/DESIGN-saved-views.md", "upstream: [SPEC-saved-views@1]", "upstream: [SPEC-nowhere@1]"),
         1, "has no artifact file")

    def third_build_after_two_fixes(p):
        s = p / ".switchyard"
        (s / "REVIEW-STORY-01-save-view-r2.md").write_text((s / "REVIEW-STORY-01-save-view-r2.md").read_text().replace("\naccept\n", "\nfix\n"))
        (s / "BUILD-STORY-01-save-view-r3.md").write_text((s / "BUILD-STORY-01-save-view-r2.md").read_text().replace("BUILD-STORY-01-save-view-r2", "BUILD-STORY-01-save-view-r3"))
        led = s / "ledger.md"
        t = led.read_text()
        t = t.replace("| BUILD-CHG-row-count-r1 | build | built | 1 | CHG-row-count@1 |  |",
                      "| BUILD-CHG-row-count-r1 | build | built | 1 | CHG-row-count@1 | |\n| BUILD-STORY-01-save-view-r3 | build | built | 1 | STORY-01-save-view@1 | |")
        t = t.replace("| 2026-12-13 | BUILD-CHG-row-count-r1 | new | built | switchyard-build |",
                      "| 2026-12-13 | BUILD-CHG-row-count-r1 | new | built | switchyard-build |\n| 2026-12-14 | BUILD-STORY-01-save-view-r3 | new | built | switchyard-build |")
        led.write_text(t)
        # the story itself goes back to built, since no review accepted it
        st = s / "STORY-01-save-view.md"
        st.write_text(st.read_text().replace("status: done", "status: built", 1))
        lt = led.read_text().replace("| STORY-01-save-view | story | done |", "| STORY-01-save-view | story | built |")
        lt = lt.replace("| 2026-12-14 | STORY-01-save-view | built | done | Travis |\n", "")
        led.write_text(lt)
    case("a third build round after two fix verdicts needs a takeover", third_build_after_two_fixes, 1, "needs a takeover row")

    def third_build_with_takeover(p):
        third_build_after_two_fixes(p)
        led = p / ".switchyard" / "ledger.md"
        led.write_text(led.read_text().replace("| 2026-12-14 | BUILD-STORY-01-save-view-r3 | new | built | switchyard-build |",
                                               "| 2026-12-14 | BUILD-STORY-01-save-view-r3 | new | built | switchyard-build |\n| 2026-12-14 | STORY-01-save-view | built | takeover | Travis |"))
    case("a takeover by a person allows the third build round", third_build_with_takeover, 0, "0 error(s)")

    print(f"{failures} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
