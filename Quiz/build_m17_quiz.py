#!/usr/bin/env python3
"""Build Quiz/M17_Quiz.html (Ellipse) from the authored row JSONs in the
scratchpad, spliced onto a copy of M16_Quiz.html (v2 engine + exam lock).

Rows: <scratch>/m17out/<UNIT>__<idx>.json, each {src,lec,blk,topic,q,opts(correct-first),why,sol}.
Correct option is opts[0]; this script shuffles opts+why together, sets ans,
assigns id/src/t, groups by unit, and rewrites title/hero/footer/selCount.
"""
import json, os, re, random, glob, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SCRATCH = r"C:/Users/adhirranjan/AppData/Local/Temp/claude/s/400338591984/scratchpad/m17out"
HERE = os.path.dirname(os.path.abspath(__file__))
TMPL = os.path.join(HERE, "M16_Quiz.html")
OUT  = os.path.join(HERE, "M17_Quiz.html")

UNIT_ORDER = ["L1", "L2", "L3", "L4", "L5", "L6", "SB"]
LEC_OF = {"L1": "L-1", "L2": "L-2", "L3": "L-3", "L4": "L-4", "L5": "L-5", "L6": "L-6", "SB": "SB"}

LECTURES = [
 {"key": "L-1", "name": "L-1 · Definition, Standard Equation, Eccentricity & the Auxiliary Circle",
  "desc": "Focus–directrix definition and the sum-of-focal-distances locus, the standard equation, eccentricity, foci, directrices, latus rectum, the auxiliary circle and parametric coordinates, and fixing an ellipse from given data."},
 {"key": "L-2", "name": "L-2 · Shifted Centre, Oblique Axes, Chords & Focal Chords",
  "desc": "Completing the square for a shifted ellipse, equations from given or oblique axes, the chord joining two eccentric angles, diameters, focal chords and inscribed triangles."},
 {"key": "L-3", "name": "L-3 · Position of a Point & Tangents",
  "desc": "Inside/outside tests with S₁, tangents in point, parametric and slope forms, the condition of tangency c² = a²m² + b², point of contact and tangents drawn under given conditions."},
 {"key": "L-4", "name": "L-4 · Normals",
  "desc": "The normal in point, parametric and slope forms, the condition of normality, feet of normals parallel to a line, co-normal points and the ratio PG : Pg."},
 {"key": "L-5", "name": "L-5 · Pair of Tangents, Chord of Contact, Mid-point Chord & Director Circle",
  "desc": "SS₁ = T², the chord of contact T = 0, the mid-point chord T = S₁, the director circle, the angle between two tangents, the reflection property and the loci that follow."},
 {"key": "L-6", "name": "L-6 · Conjugate Diameters & Geometrical Properties",
  "desc": "Conjugate diameters and the parallelogram of constant area 2ab, the director and auxiliary circles, focal perpendiculars, the reflection property and right-angle chords."},
 {"key": "SB", "name": "Strong Box · Mixed Practice & PYQs",
  "desc": "JEE Main and Advanced problems across the chapter: common tangents with a parabola or circle, confocal conics, loci, focal-triangle areas, max/min, and JEE previous-year questions."},
]

def budget_t(sol, q, sb):
    steps = sol.count("=") + sol.count("⇒")
    if (steps >= 12 and len(q) >= 80) or (sb and steps >= 6):
        return 180
    if steps <= 2 and not sb:
        return 60
    return 90

def load_rows():
    rows = {}
    for f in glob.glob(os.path.join(SCRATCH, "*.json")):
        name = os.path.basename(f)[:-5]            # e.g. L1__3
        unit, idx = name.split("__")
        r = json.load(open(f, encoding="utf-8"))
        rows.setdefault(unit, []).append((int(idx), r))
    return rows

def build_quiz(rows):
    rnd = random.Random(1717)
    quiz, qid = [], 1
    missing = []
    for unit in UNIT_ORDER:
        for idx, r in sorted(rows.get(unit, []), key=lambda x: x[0]):
            opts = list(r["opts"]); why = list(r["why"])
            pairs = list(zip(opts, why))
            correct = pairs[0]
            rnd.shuffle(pairs)
            ans = pairs.index(correct)
            sb = (r["lec"] == "SB")
            quiz.append({
                "id": qid, "lec": r["lec"], "blk": r.get("blk", r.get("topic", "")),
                "topic": r.get("topic", ""), "src": r["src"],
                "t": budget_t(r["sol"], r["q"], sb),
                "q": r["q"], "opts": [p[0] for p in pairs], "ans": ans,
                "why": [p[1] for p in pairs], "sol": r["sol"],
            })
            qid += 1
    return quiz

def jslit(s):
    return json.dumps(s, ensure_ascii=False)

def quiz_js(quiz):
    lines = ["const QUIZ = ["]
    for q in quiz:
        o = "[" + ", ".join(jslit(x) for x in q["opts"]) + "]"
        w = "[" + ", ".join(jslit(x) for x in q["why"]) + "]"
        lines.append(
            "{id:%d,lec:%s,blk:%s,topic:%s,src:%s,t:%d,q:%s,opts:%s,ans:%d,why:%s,sol:%s},"
            % (q["id"], jslit(q["lec"]), jslit(q["blk"]), jslit(q["topic"]), jslit(q["src"]),
               q["t"], jslit(q["q"]), o, q["ans"], w, jslit(q["sol"])))
    lines.append("];")
    return "\n".join(lines)

def lectures_js():
    lines = ["const LECTURES = ["]
    for L in LECTURES:
        lines.append("{key:%s,name:%s,desc:%s}," % (jslit(L["key"]), jslit(L["name"]), jslit(L["desc"])))
    lines.append("];")
    return "\n".join(lines)

def esc_lt(block):
    # protect math '<' (not part of a tag) -> &lt;, matching the chapter-quiz rule
    return re.sub(r'<(?![/a-zA-Z!])', '&lt;', block)

def main():
    rows = load_rows()
    n_by_unit = {u: len(rows.get(u, [])) for u in UNIT_ORDER}
    quiz = build_quiz(rows)
    N = len(quiz)
    print("rows per unit:", n_by_unit, "total", N)

    s = open(TMPL, encoding="utf-8").read()

    # replace LECTURES block
    a = s.index("const LECTURES = [")
    a_end = s.index("];", a) + 2
    s = s[:a] + lectures_js() + s[a_end:]
    # replace QUIZ block
    b = s.index("const QUIZ = [")
    b_end = s.index("\n];", b) + len("\n];")
    s = s[:b] + esc_lt(quiz_js(quiz)) + s[b_end:]

    # header / footer text swaps
    s = s.replace("<title>M-16 Parabola — JEE Mastery Quiz</title>",
                  "<title>M-17 Ellipse — JEE Mastery Quiz</title>")
    s = s.replace("<h1>M-16 · Parabola</h1>", "<h1>M-17 · Ellipse</h1>")
    s = s.replace(
        'Lectures L-1 to L-8 + Strong Box · 127 questions · pick the lectures you want, then loop until every answer is right.',
        'Lectures L-1 to L-6 + Strong Box · %d questions · pick the lectures you want, then loop until every answer is right.' % N)
    s = s.replace(
        'ICAD · M-16 Parabola · mastery quiz built from the book exercises of lectures L-1 to L-8 and the chapter Strong Box · every answer re-derived, not transcribed.',
        'ICAD · M-17 Ellipse · mastery quiz built from the book exercises of lectures L-1 to L-6 and the chapter Strong Box · every answer re-derived, not transcribed.')
    s = s.replace('selCount">127 questions selected', 'selCount">%d questions selected' % N)
    s = s.replace("M-16 PARABOLA — lecture units", "M-17 ELLIPSE — lecture units")

    assert "M-16" not in s, "stray M-16 reference remains"
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(s)
    print("wrote", OUT, len(s), "bytes,", N, "questions")

if __name__ == "__main__":
    main()
