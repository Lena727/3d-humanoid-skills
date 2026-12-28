"""Ask the library. Standard library only.

  python3 code/ask.py knee jumps to the other side        best answers with the current numbers from tables/
  python3 code/ask.py --task jump climb                   everything to know before such a job, in working order
  python3 code/ask.py --tasks                             known jobs
  python3 code/ask.py --id knee-flips landing             entries by name
  python3 code/ask.py --index                             rewrite answers/INDEX.md after editing answers
"""
import csv
import os
import re
import sys
from math import log

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
STOP = set("a an the is are be do does did i my me it its of to in on at for and or not no with from how what which when where why who this that "
           "there their they he she you your so but if then than as by into out up off over can should would will was were has have too very just "
           "while after before get gets make makes one two all any some character model animation pose want need looks fine thing something somehow really seems still".split())


def words(text):
    out = []
    for w in re.findall(r"[^\W_]+", text.lower()):
        if w in STOP: continue
        if re.match(r"[а-яё]", w): out.append(w[:5]); continue
        for end in ("ings", "ing", "edly", "ed", "ies", "es", "s", "ly"):
            if w.endswith(end) and len(w)-len(end) >= 3:
                w = w[:-len(end)]+("y" if end == "ies" else ""); break
        if len(w) > 3 and w[-1] == w[-2]: w = w[:-1]
        out.append(w.rstrip("e") if len(w) > 3 else w)
    return out


def load():
    entries = []
    for name in sorted(os.listdir(os.path.join(ROOT, "answers"))):
        if not name.endswith(".md") or name == "INDEX.md": continue
        with open(os.path.join(ROOT, "answers", name), encoding="utf-8") as f:
            text = f.read()
        title = re.search(r"^# (.+)$", text, re.M).group(1)
        for block in re.split(r"^## ", text, flags=re.M)[1:]:
            e = {"id": block.split("\n", 1)[0].strip(), "file": name, "title": title}
            for key, val in re.findall(r"^(?:- )?\*\*(Q|A|Numbers|Check|More|Basis|Words):\*\* (.+)$", block, re.M): e[key] = val.strip()
            entries.append(e)
    return entries


def numbers(ref):
    """'envelope.csv hip_flexion' becomes the row as it stands today."""
    name, _, key = ref.strip().partition(" ")
    with open(os.path.join(ROOT, "tables", name), newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not key: return "tables/%s (%d rows)" % (name, len(rows))
    first = list(rows[0])[0]
    for r in rows:
        if r[first] == key: return "%s %s: %s" % (name, key, ", ".join("%s %s" % (k, v) for k, v in list(r.items())[1:] if v))
    raise KeyError(ref)


def plain(md): return re.sub(r"\[([^\]]+)\]\((?:\.\./)?([^)]+)\)", r"\2", md)


def show(e, full=True):
    print("## %s\nQ: %s\nA: %s" % (e["id"], e["Q"], e["A"]))
    if "Numbers" in e:
        for ref in e["Numbers"].split(";"): print("   number: "+numbers(ref))
    if "Check" in e: print("   check:  "+e["Check"])
    if full and "More" in e: print("   more:   "+plain(e["More"]))
    print("   basis:  "+e["Basis"]+"\n")


def search(entries, query):
    docs = [dict(id=set(words(e["id"].replace("-", " "))), q=set(words(e["Q"])), w=set(words(e.get("Words", ""))), a=set(words(e["A"]))) for e in entries]
    n = len(docs); idf = lambda w: log(1+n/(1+sum(w in d["id"] | d["q"] | d["w"] | d["a"] for d in docs)))
    q = list(dict.fromkeys(words(query))); total = sum(idf(w) for w in q) or 1
    scored = []
    for e, d in zip(entries, docs):
        s = sum(idf(w)*max(1.0*(w in d["w"]), 1.0*(w in d["q"]), 1.1*(w in d["id"]), .35*(w in d["a"])) for w in q)
        scored.append((s/total, e))
    return sorted(scored, key=lambda x: -x[0])


def tasks():
    with open(os.path.join(ROOT, "tables", "tasks.csv"), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pick(names):
    """Known jobs for the given words, in the order asked."""
    got, miss = [], []
    for n in names:
        w = set(words(n.replace("_", " ")))
        hit = [t for t in tasks() if t["task"] == n] or [t for t in tasks() if w & set(words(t["task"].replace("_", " ")+" "+t["words"]))]
        got += [t for t in hit if t not in got]
        if not hit: miss.append(n)
    return got, miss


def write_index(entries):
    out = ["# Questions this library already answers", "",
           "Made by `python3 code/ask.py --index`. %d entries. Find the question, open its answer. With a shell, `python3 code/ask.py your words` is faster and fills in the numbers." % len(entries), ""]
    last = None
    for e in entries:
        if e["file"] != last: out += ["", "## "+e["title"], ""]; last = e["file"]
        out.append("- [%s](%s#%s)" % (e["Q"], e["file"], e["id"]))
    with open(os.path.join(ROOT, "answers", "INDEX.md"), "w", encoding="utf-8") as f: f.write("\n".join(out)+"\n")


def main(argv):
    entries = load(); by = {e["id"]: e for e in entries}
    if not argv: print(__doc__); return 0
    if argv[0] == "--index": write_index(entries); print("%d questions" % len(entries)); return 0
    if argv[0] == "--tasks":
        for t in tasks(): print("%-14s %s" % (t["task"], t["when"]))
        return 0
    if argv[0] == "--id":
        for i in argv[1:]: show(by[i])
        return 0
    if argv[0] == "--task":
        got, miss = pick(argv[1:])
        for m in miss: print("No ready plan for '%s'. Write its support list first, see move-i-half-know, and search as you go.\n" % m)
        base = next(t for t in tasks() if t["task"] == "every_job")
        first, last = (part.split() for part in base["questions"].split("|"))
        ids = first+[i for t in got for i in t["questions"].split()]+last
        for i in dict.fromkeys(ids if got else first+["move-i-half-know"]+last): show(by[i], full=False)
        print("Read in this order. Longer guides: python3 code/ask.py --id NAME, line 'more'.")
        return 0 if got else 1
    best = search(entries, " ".join(argv))
    if best[0][0] < .3:
        print("No ready answer. Closest questions:")
        for s, e in best[:5]: print("  %-32s %s" % (e["id"], e["Q"]))
        print("\nSolve it with references/, then add it, see answer-is-missing."); return 1
    for s, e in best[:3]:
        if s >= .6*best[0][0]: show(e)
    rest = [e for s, e in best[3:8] if s >= .5*best[0][0]]
    if rest: print("See also: "+", ".join(e["id"] for e in rest))
    return 0


if __name__ == "__main__":
    try:
        import signal
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)          # stay quiet when the output is cut by head
    except (ImportError, AttributeError, ValueError):
        pass
    sys.exit(main(sys.argv[1:]))
