"""The library has to answer: python3 -m unittest discover tests"""
import csv
import io
import re
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/"code"))
import ask  # noqa: E402

E = ask.load()
IDS = [e["id"] for e in E]
BASIS = {"measured", "sourced", "specification", "physics", "handbook method", "default choice"}


def slug(h): return re.sub(r"[^\w\- ]", "", h.lower()).strip().replace(" ", "-")


def run(*args):
    out = io.StringIO()
    with redirect_stdout(out): code = ask.main(list(args))
    return code, out.getvalue()


class Library(unittest.TestCase):
    def test_entries_are_complete(self):
        self.assertEqual(len(IDS), len(set(IDS)))
        for e in E:
            self.assertTrue(e["Q"].rstrip().endswith((".", "?")), e["id"])
            self.assertIn(e["Basis"], BASIS, e["id"])
            self.assertTrue(e.get("A") and e.get("Words"), e["id"])
            self.assertLess(len(e["A"].split()), 100, "%s is a chapter, not an answer" % e["id"])

    def test_numbers_exist(self):
        for e in E:
            for ref in filter(str.strip, e.get("Numbers", "").split(";")):
                with self.subTest(e["id"]): ask.numbers(ref)

    def test_every_guide_section_has_a_question(self):
        used = set(re.findall(r"\(\.\./(references/[^)#]+)(?:#([^)]+))?\)", " ".join(e.get("More", "") for e in E)))
        for p in (ROOT/"references").rglob("*.md"):
            name = p.relative_to(ROOT).as_posix(); heads = [slug(l.lstrip("#").strip()) for l in p.read_text(encoding="utf-8").splitlines() if l.startswith("#")]
            self.assertIn(name, {u[0] for u in used})
            for h in heads[1:]: self.assertIn((name, h), used, "no question leads to this section")
            for f, h in used:
                if f == name and h: self.assertIn(h, heads, "dead link")

    def test_every_table_is_used(self):
        text = " ".join(p.read_text(encoding="utf-8") for d in ("answers", "code", "references") for p in (ROOT/d).rglob("*.*") if p.suffix in (".md", ".py"))
        for t in (ROOT/"tables").glob("*.csv"): self.assertTrue(t.name in text, t.name)

    def test_index_is_current(self):
        now = (ROOT/"answers"/"INDEX.md").read_text(encoding="utf-8")
        self.assertTrue(all("(%s#%s)" % (e["file"], e["id"]) in now and e["Q"] in now for e in E) and "%d entries" % len(E) in now, "run code/ask.py --index")

    def test_jobs_know_their_questions(self):
        for t in ask.tasks():
            for i in t["questions"].replace("|", " ").split(): self.assertIn(i, IDS, t["task"])

    def test_the_typical_request(self):
        for words in (("jump", "climb"), ("прыжок", "карабкание")):
            code, out = run("--task", *words)
            self.assertEqual(code, 0)
            for i in ("jump-plan", "jump-height-and-time", "landing", "climb-plan", "hand-on-a-hold", "foot-on-a-hold", "from-plan-to-keys", "how-do-i-know-it-is-right"): self.assertIn("## %s\n" % i, out)
            self.assertLess(out.index("## which-way-is-forward"), out.index("## jump-plan"))

    def test_unknown_job_and_question_say_so(self):
        code, out = run("--task", "origami")
        self.assertEqual(code, 1); self.assertIn("## move-i-half-know", out)
        code, out = run("quarterly", "tax", "report", "deadline")
        self.assertEqual(code, 1); self.assertIn("No ready answer", out)

    def test_other_words_find_the_answer(self):
        with open(ROOT/"tests"/"questions.csv", encoding="utf-8") as f: rows = list(csv.DictReader(f))
        miss = [r["question"] for r in rows if r["answer"] not in [e["id"] for _, e in ask.search(E, r["question"])[:3]]]
        self.assertLessEqual(len(miss), len(rows)*.05, miss)


if __name__ == "__main__":
    unittest.main()
