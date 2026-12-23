#!/usr/bin/env python3
# Build CAT-8 revision quizzes: 3 parallel sets x 3 subjects = 9 files, 25 Q each.
#
# CAT-8 (exam Mon 28 Dec 2026): P13 Gravitation, P14 Elasticity | C8 Redox, C9 Hydrogen |
# M12 Properties of Triangle, M13 Cartesian Co-ordinates.
#
# Unlike CAT-7 (dealt from the chapter mastery quizzes), these are FRESH book exercises:
# five of the six CAT-8 chapter quizzes were built from the Notes, so re-dealing them would
# re-serve what has already been drilled. cat8_bank.json holds 225 LEVEL-2..6 / Board /
# Suggested / Strong Box rows, each re-derived and turned into a 4-option MCQ (book options
# kept in book order where the book printed them). Rows already in a chapter quiz, rows that
# need a figure and rows whose key was flagged defective were excluded at selection.
#
# Hard-weighted like CAT-7: 7 per chapter per set from LEVEL-5/6 and the Strong Box -> 14/25.
import json, re, os, sys, collections
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
QDIR = os.path.dirname(HERE)
NSETS, PER_SET, HARD_PER_CH = 3, 25, 7
PLAN = {"Physics":   [("P13", 13), ("P14", 12)],
        "Chemistry": [("C8", 13), ("C9", 12)],
        "Maths":     [("M12", 13), ("M13", 12)]}
NAME = {"P13": "P-13 Gravitation", "P14": "P-14 Elasticity", "C8": "C-8 Redox Reactions",
        "C9": "C-9 Hydrogen", "M12": "M-12 Properties of Triangle",
        "M13": "M-13 Review of Cartesian Co-ordinates"}
SUBCODE = {"Physics": "Phy", "Chemistry": "Chem", "Maths": "Maths"}

BANK = json.load(open(os.path.join(HERE, "cat8_bank.json"), encoding="utf-8"))


def lec_key(r):
    return 99 if r["lec"] == "SB" else int(r["lec"][2:])


def spread(rows):
    """Order rows so consecutive picks walk across lectures (round-robin), book order within."""
    by = collections.OrderedDict()
    for r in sorted(rows, key=lambda r: (lec_key(r), r["code"])):
        by.setdefault(r["lec"], []).append(r)
    out, keys, i = [], list(by), 0
    while any(by.values()):
        g = by[keys[i % len(keys)]]
        if g: out.append(g.pop(0))
        i += 1
    return out


def deal(ch, per):
    rows = [r for r in BANK if r["ch"] == ch]
    sets = [[] for _ in range(NSETS)]
    for hard, n in ((True, HARD_PER_CH), (False, per - HARD_PER_CH)):
        q = spread([r for r in rows if r["hard"] == hard])
        if len(q) < n * NSETS:
            raise SystemExit(f"{ch}: need {n * NSETS} {'hard' if hard else 'easy'}, bank has {len(q)}")
        for i, r in enumerate(q[:n * NSETS]):         # cyclic deal: every set gets a cross-lecture slice
            sets[i % NSETS].append(r)
    gone = sorted({r["lec"] for r in rows} - {r["lec"] for s in sets for r in s})
    if gone:
        raise SystemExit(f"{ch}: these lectures appear in NO set: {gone}")
    return sets


# ---------- HTML emission (template = a v2 chapter quiz; engine copied untouched) ----------
def slice_array(text, decl):
    m = re.search(decl + r"\s*=\s*\[", text)
    i = text.index("[", m.start())
    depth, j, instr, esc = 0, i, False, False
    while j < len(text):
        ch = text[j]
        if instr:
            if esc: esc = False
            elif ch == "\\": esc = True
            elif ch == '"': instr = False
        else:
            if ch == '"': instr = True
            elif ch == "[": depth += 1
            elif ch == "]":
                depth -= 1
                if depth == 0: return i, j + 1
        j += 1
    raise ValueError(decl)


TEMPLATE = open(os.path.join(QDIR, "C6_Quiz.html"), encoding="utf-8").read()
TI, TJ = slice_array(TEMPLATE, r"const QUIZ")
LI, LJ = slice_array(TEMPLATE, r"const LECTURES")
js = lambda s: json.dumps(s, ensure_ascii=False)


def short_src(r):
    m = re.search(r"LEVEL[- :]*(\d+)", r["src"])
    band = f"L{m.group(1)}" if m else ("SB" if r["lec"] == "SB" else
                                       "Board" if "BOARD" in r["src"].upper() else "Sugg")
    return f'{NAME[r["ch"]].split()[0]} {r["lec"]} {band}'


def emit_set(subject, n, items):
    order = [c for c, _ in PLAN[subject]]
    items = sorted(items, key=lambda r: (order.index(r["ch"]), lec_key(r), r["code"]))
    lectures = "[\n" + ",\n".join(
        f'  {{key:"{c}", name:{js(NAME[c])}, desc:{js(f"CAT-8 {subject.lower()}, part {k+1} of 2")}}}'
        for k, c in enumerate(order)) + "\n]"
    lines, cur = [], None
    for nid, r in enumerate(items, 1):
        if r["ch"] != cur:
            cur = r["ch"]
            lines.append(f"\n/* ---------------- {NAME[cur]} ---------------- */")
        pyq = re.sub(r"^\W*PYQ:\s*", "", r["pyq"])     # source label may already carry "📝 PYQ:"
        q = r["q"] + (f' <i>(&#128221; PYQ: {pyq})</i>' if pyq else "")
        lines.append(
            f'{{id:{nid}, lec:"{r["ch"]}", blk:{js(short_src(r) + " · " + r["blk"])}, '
            f'topic:{js(r["topic"])}, t:{r["t"]},\n q:{js(q)},\n opts:{js(r["opts"])},\n'
            f' ans:{r["ans"]},\n why:{js(r["why"])},\n sol:{js(r["sol"])}, src:{js(r["code"])}}},')
    quiz = "[\n" + "\n".join(lines) + "\n]"
    out = TEMPLATE[:LI] + lectures + TEMPLATE[LJ:TI] + quiz + TEMPLATE[TJ:]

    nhard = sum(r["hard"] for r in items)
    npyq = sum(bool(r["pyq"]) for r in items)
    hero = (f'<header class="hero">\n'
            f'    <p>ICAD · CAT-8 (Mon 28 Dec 2026) · {subject} revision</p>\n'
            f'    <h1>CAT-8 {subject} · Set {n}</h1>\n'
            f'    <p id="heroSub">{len(items)} fresh book exercises · {nhard} from LEVEL-5/6 and the Strong Box '
            f'· {npyq} JEE PYQs · one of {NSETS} non-overlapping sets · loop until every answer is right.</p>\n'
            f'  </header>')
    foot = (f'<div class="foot">ICAD · CAT-8 revision · {subject} Set {n} of {NSETS} · '
            f'every question is an ICAD book exercise not used in the chapter mastery quizzes; each answer '
            f'was independently re-derived — mismatches against the printed key are flagged &#9888; in the working.</div>')
    out = re.sub(r"<title>.*?</title>", f"<title>CAT-8 {subject} · Revision Quiz — Set {n}</title>",
                 out, count=1, flags=re.S)
    out = re.sub(r'<header class="hero">.*?</header>', lambda m: hero, out, count=1, flags=re.S)
    out = re.sub(r'<div class="foot">.*?</div>', lambda m: foot, out, count=1, flags=re.S)
    out = out.replace("Choose the lectures to be quizzed on", "Choose the chapters to be quizzed on")
    out = out.replace("All lectures are selected by default — that quizzes the whole chapter.",
                      f"All chapters are selected by default — that runs the full {len(items)}-question set.")
    assert '"Chapter C-6 mastered"' in out
    out = out.replace('"Chapter C-6 mastered"', f'"CAT-8 {subject} Set {n} complete"')
    out = out.replace("Choose different lectures", "Choose different chapters")
    fn = f"CAT8_{SUBCODE[subject]}_Set{n}_Quiz.html"
    with open(os.path.join(HERE, fn), "w", encoding="utf-8", newline="") as f:
        f.write(out)
    return fn, items


rows = []
for subject, plan in PLAN.items():
    dealt = {c: deal(c, per) for c, per in plan}
    for n in range(1, NSETS + 1):
        fn, items = emit_set(subject, n, [r for c, _ in plan for r in dealt[c][n - 1]])
        rows.append(dict(subject=subject, n=n, file=fn, total=len(items),
                         hard=sum(r["hard"] for r in items), pyq=sum(bool(r["pyq"]) for r in items),
                         dist=[(c, sum(r["ch"] == c for r in items)) for c, _ in plan],
                         lecs=collections.Counter(f'{r["ch"]} {r["lec"]}' for r in items)))

# ---------- folder index ----------
style = re.search(r"<style>.*?</style>",
                  open(os.path.join(QDIR, "Quiz_Index.html"), encoding="utf-8").read(), re.S).group(0)
cards = []
for subject, plan in PLAN.items():
    cards.append(f'  <h2 class="sub">{subject} — {" + ".join(NAME[c] for c, _ in plan)} — '
                 f'{NSETS} parallel sets · {PER_SET} Q each</h2>')
    for r in [x for x in rows if x["subject"] == subject]:
        chips = " · ".join(f"{NAME[c].split()[0]} {v}" for c, v in r["dist"])
        chips += f" · {r['hard']} hard · {r['pyq']} JEE PYQ"
        cards.append(f'  <a class="card" href="{r["file"]}" target="_blank" rel="noopener">\n    <span class="tag">S{r["n"]}</span>\n'
                     f'    <span><span class="nm">CAT-8 {subject} · Set {r["n"]}</span>'
                     f'<span class="ds">{chips}</span></span>\n    <span class="ct">{r["total"]} Q</span>\n  </a>')
TOTAL, THARD, TPYQ = (sum(r[k] for r in rows) for k in ("total", "hard", "pyq"))
index = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>CAT-8 Revision Quizzes — Set Index</title>
{style}
</head>
<body>
<div class="wrap">
  <header class="hero">
    <p>ICAD · CAT-8 · exam Mon 28 Dec 2026 · P-13 Gravitation · P-14 Elasticity · C-8 Redox Reactions · C-9 Hydrogen · M-12 Properties of Triangle · M-13 Cartesian Co-ordinates</p>
    <h1>📘 CAT-8 Revision Quizzes</h1>
    <p>{len(rows)} sets ({NSETS} per subject, {PER_SET} Q each), all <b>fresh book exercises</b> — none of them appears in the
    chapter mastery quizzes. Hard-weighted: {THARD} of {TOTAL} come from LEVEL-5/6 and the Strong Box; {TPYQ} are JEE PYQs.
    The {NSETS} sets never repeat a question.</p>
  </header>

  <div class="stats">
    <div class="stat"><b>{len(rows)}</b><span>Sets</span></div>
    <div class="stat"><b>{TOTAL}</b><span>Questions</span></div>
    <div class="stat"><b>{100*THARD//TOTAL}%</b><span>Level-5/6 &amp; Strong Box</span></div>
    <div class="stat"><b>{TPYQ}</b><span>JEE PYQs</span></div>
  </div>

  <div class="howto">
    <h2>How to use these</h2>
    <ol>
      <li>Do the <a href="../Quiz_Index.html" target="_blank" rel="noopener">chapter mastery quizzes</a> first (concepts), then these (book-exercise practice).</li>
      <li>One set a day: <b>Phy / Chem / Maths, Set 1</b> first, then Set 2, then Set 3.</li>
      <li>Same loop as the chapter quizzes: Submit → compulsory review → re-quiz only what you missed, until all correct 🏆.</li>
      <li>Full-screen exam lock is on: leave the window for more than 5 s and the round restarts.</li>
      <li>Each block label carries the book address (e.g. <code>P-13 L4 L5</code> = Lecture 4, LEVEL-5) so a wrong answer sends you straight back to the right exercise.</li>
    </ol>
  </div>

{chr(10).join(cards)}

  <div class="foot"><a href="../Quiz_Index.html" style="color:var(--brand2)" target="_blank" rel="noopener">← All chapter mastery quizzes</a> · drawn from the ICAD exercise lists of the six CAT-8 chapters, every answer independently re-derived</div>
</div>
</body>
</html>
"""
open(os.path.join(HERE, "CAT8_Quiz_Index.html"), "w", encoding="utf-8").write(index)

print("Built:")
for r in rows:
    print(f"  {r['file']:30} {r['total']} Q  hard {r['hard']}  pyq {r['pyq']}  {dict(r['dist'])}")
    print(f"       lectures {dict(sorted(r['lecs'].items()))}")
print(f"\n{len(rows)} files + index | {TOTAL} questions | hard {THARD} | pyq {TPYQ}")
