#!/usr/bin/env python3
"""Tests for wiki_check.py. Run from the repository root:

    python3 skills/switchyard/scripts/test_wiki_check.py

Uses the good and bad example projects in examples/ledger-check/, then copies
the good project to a temporary folder and breaks one wiki rule at a time.
Needs only the Python standard library.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "wiki_check.py"
EX = HERE.parent / "examples" / "ledger-check"
failures = 0


def run(project, *extra):
    p = subprocess.run([sys.executable, str(SCRIPT), str(project), *extra], capture_output=True, text=True)
    return p.returncode, p.stdout


def expect(name, ok, detail=""):
    global failures
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else "\n     " + detail.strip().replace("\n", "\n     ")))
    if not ok:
        failures += 1


def case(name, mutate, want_code, want_text):
    with tempfile.TemporaryDirectory() as tmp:
        proj = Path(tmp) / "p"
        shutil.copytree(EX / "good", proj)
        mutate(proj / ".switchyard" / "wiki")
        code, out = run(proj)
        expect(name, code == want_code and want_text in out, "exit %d, output:\n%s" % (code, out))


def edit(wiki, rel, old, new):
    p = wiki / rel
    t = p.read_text()
    assert old in t, "%r not in %s" % (old, rel)
    p.write_text(t.replace(old, new, 1))


def main():
    code, out = run(EX / "good")
    expect("good wiki passes with no findings", code == 0 and "0 error(s), 0 warning(s)" in out, out)

    code, out = run(EX / "bad")
    wanted = ["does not exist", "missing from index.md", "the limit is 60", "must be marked stale",
              "broken link", "no '## Links' section"]
    missing = [w for w in wanted if w not in out]
    expect("bad wiki fails and names each planted problem", code == 1 and not missing, "missing %s\n%s" % (missing, out))
    expect("bad wiki warns about orphans and duplicates", "orphan page" in out and "possible duplicate" in out, out)

    with tempfile.TemporaryDirectory() as tmp:
        proj = Path(tmp) / "p"
        shutil.copytree(EX / "good", proj)
        shutil.rmtree(proj / ".switchyard" / "wiki")
        code, out = run(proj)
        expect("a project without a wiki passes", code == 0 and "nothing to check" in out, out)
    code, out = run(Path(tempfile.gettempdir()) / "switchyard-no-such-project")
    expect("missing .switchyard exits 2", code == 2, out)

    case("a page missing from the index is caught",
         lambda w: edit(w, "index.md", "- [row-count](pages/row-count.md): light-lane row count label, built. Sources: CHG-row-count@1\n", ""),
         1, "missing from index.md")
    case("an index entry with no page is caught",
         lambda w: edit(w, "index.md", "## Decisions\n", "## Decisions\n- [ghost](pages/ghost.md): nothing. Sources: none\n"),
         1, "which does not exist")
    case("a broken link between pages is caught",
         lambda w: edit(w, "pages/overview.md", "(row-count.md)", "(row-counts.md)"),
         1, "broken link row-counts.md")
    case("an oversized page is caught",
         lambda w: edit(w, "pages/row-count.md", "\n## Links", "\n" + "\n".join(["line"] * 60) + "\n\n## Links"),
         1, "the limit is 60")
    case("a missing Links section is caught",
         lambda w: edit(w, "pages/row-count.md", "## Links", "## See also"),
         1, "no '## Links' section")
    case("a page citing a missing artifact is caught",
         lambda w: edit(w, "pages/row-count.md", "sources: [CHG-row-count@1]", "sources: [CHG-nowhere@1]"),
         1, "does not exist")
    case("an id that differs from the file name is caught",
         lambda w: edit(w, "pages/row-count.md", "id: row-count", "id: rows"),
         1, "does not match the file name")
    case("an outdated citation on a page already marked stale is only a warning",
         lambda w: (edit(w, "pages/row-count.md", "sources: [CHG-row-count@1]", "sources: [CHG-row-count@0]"),
                    edit(w, "pages/row-count.md", "status: current", "status: stale")),
         0, "already marked stale")

    with tempfile.TemporaryDirectory() as tmp:
        proj = Path(tmp) / "p"
        shutil.copytree(EX / "good", proj)
        edit(proj / ".switchyard" / "wiki", "pages/overview.md", "- [row-count](row-count.md): related\n", "")
        code, out = run(proj)
        expect("an orphan page is a warning, not an error", code == 0 and "orphan page" in out, out)
        code, out = run(proj, "--strict")
        expect("--strict turns wiki warnings into a failing exit", code == 1, out)

    print("%d failure(s)" % failures)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
