#!/usr/bin/env python3
# Build RT-7 revision quizzes: 4 parallel sets x 3 subjects = 12 files, 25 Q each.
#
# RT-7 (Mon 11 Jan 2027) = P1-P14 | C1-C9 | M1-M7, M5A-C, M8A-D, M9 (except rotation &
# geometry), M10-M13.  = RT-6 + CAT-8 syllabus.
#
# Same method as build_rt6_quiz.py (result-weighted, ~40% hard), with these differences:
#   * RT-6 and CAT-8 results are in the evidence; the latest four exams count fully.
#   * base shares give the CAT-8 chapters ~1/4 of each subject: RT-5 and RT-6 both spent
#     about 7 of 25 questions per subject on the chapters taught since the previous RT.
#   * "seen" = used in ANY earlier set folder (RT5, RT6, CAT7, CAT8). Hard picks come only
#     from unseen questions; chapters with a deep hard pool carry more of the hard share.
#   * P14's bank is JSON-style ("id": 1) -> keys are unquoted on load.
import re, sys, os, glob, collections, html, unicodedata, functools
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = r"e:\Adhir\AdWinUser\Desktop\icad-dps\ICAD\BooksScanned"
QDIR = os.path.join(ROOT, "Quiz")
OUT  = os.path.join(QDIR, "RT7_Quiz")
EXAMS = os.path.join(ROOT, "YouTube_Solutions", "ExamPapers_YouTube_Solutions")
NSETS, PER_SET, HARD_FRAC = 4, 25, 0.40

# base share per subject (sums to 100): syllabus size + recency, BEFORE result weighting
BASE = {
  "Physics":   {"P13":14,"P12":12,"P14":10,"P4":10,"P8":8,"P6":8,"P7":7,"P9":7,
                "P10":6,"P11":6,"P3":4,"P5":3,"P2":3,"P1":2},
  "Chemistry": {"C7":18,"C8":14,"C5":14,"C9":12,"C6":12,"C3":10,"C1":8,"C2":6,"C4":6},
  "Maths":     {"M12":13,"M13":12,"M10":10,"M9":9,"M11":9,"M8D":8,"M7":6,"M5C":5,"M8A":5,
                "M6":4,"M8B":4,"M4":3,"M8C":2,"M5A":2,"M5B":2,"M1":2,"M2":2,"M3":2},
}
assert all(sum(b.values()) == 100 for b in BASE.values())
# recency weight of each exam's evidence (RT-3 has no result recorded)
EXW = {"RT6":1, "CAT8":1, "RT5":1, "CAT7":1}      # everything older counts 0.5
SHRINK = 4          # pseudo-questions pulling thin chapters toward the subject mean
MULT_LO, MULT_HI, FLOOR = 0.6, 1.5, 2

# ---------- 1. miss rate per chapter from the exam overlays ----------
def miss_rates():
    n, miss = collections.Counter(), collections.Counter()
    for f in glob.glob(os.path.join(EXAMS, "*.html")):
        ex = re.match(r"[A-Z]+\d", os.path.basename(f)).group(0)
        w = EXW.get(ex, 0.5)
        t = open(f, encoding="utf-8").read()
        for st, br in re.findall(r'<tr[^>]*data-st="(\w)"[^>]*>.*?class="bookref">(.*?)</td>\s*</tr>', t, re.S):
            m = re.search(r"</span>\s*([PCM]\d+[A-D]?)\b", br)
            if st == "x" or not m: continue            # cancelled / untagged
            n[m.group(1)] += w; miss[m.group(1)] += w * (st in "wu")
    return n, miss

def plan_subject(subject, n, miss):
    base = BASE[subject]
    mean = sum(miss[c] for c in base) / sum(n[c] for c in base)
    info, raw = {}, {}
    for c, b in base.items():
        r = (miss[c] + SHRINK * mean) / (n[c] + SHRINK)
        mult = min(MULT_HI, max(MULT_LO, r / mean))
        info[c] = (n[c], miss[c] / n[c] if n[c] else None, r, mult)
        raw[c] = b * mult
    scale = NSETS * PER_SET / sum(raw.values())
    want = {c: max(FLOOR, v * scale) for c, v in raw.items()}
    # largest-remainder rounding to exactly 100
    fl = {c: int(v) for c, v in want.items()}
    left = NSETS * PER_SET - sum(fl.values())
    for c in sorted(want, key=lambda c: want[c] - fl[c], reverse=True):
        if left == 0: break
        if left > 0: fl[c] += 1; left -= 1
    while left < 0:                                  # floors pushed us over: trim the biggest
        c = max(fl, key=fl.get); fl[c] -= 1; left += 1
    order = sorted(fl, key=lambda c: -fl[c])
    return [(c, fl[c]) for c in order], info, mean

# ---------- array helpers (same as build_rt5_quiz.py) ----------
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
    raise ValueError("unterminated array for " + decl)

def split_objects(body):
    chunks, depth, start, instr, esc = [], 0, None, False, False
    for k, ch in enumerate(body):
        if instr:
            if esc: esc = False
            elif ch == "\\": esc = True
            elif ch == '"': instr = False
            continue
        if ch == '"': instr = True
        elif ch == "{":
            if depth == 0: start = k
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0: chunks.append(body[start:k + 1])
    return chunks

def qtext(raw):
    """Normalised question text: older set files carry entities (&minus;, &#772;) where the
    chapter files now carry Unicode, so compare letters+digits only."""
    m = re.search(r'\bq:\s*"((?:[^"\\]|\\.)*)"', raw)
    s = html.unescape(re.sub(r"<[^>]+>", "", m.group(1) if m else raw))
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s).lower())

KEYS = re.compile(r'([{,]\s*)"(id|lec|blk|topic|t|q|opts|ans|why|sol|src)"\s*:')
def quiz_objects(path):
    t = open(path, encoding="utf-8").read()
    i, j = slice_array(t, r"const QUIZ")
    return [KEYS.sub(r"\1\2:", o) for o in split_objects(t[i + 1:j - 1])], t

# questions already drilled in any earlier exam-set folder
SEEN = {qtext(o) for d in ("RT5", "RT6", "CAT7", "CAT8")
                 for f in glob.glob(os.path.join(QDIR, f"{d}_Quiz", "*_Quiz.html"))
                 for o in quiz_objects(f)[0]}

# M9: syllabus excludes the rotation / geometry part of complex numbers
M9_GEOM = re.compile(r"locus|loci|polygon|as a triangle|equilateral|Argand plane|distance between|"
                     r"equidistant|centre|apollonius|lies on|rotat", re.I)
DROPPED = []

CHAP_NAME = {}
@functools.lru_cache(maxsize=None)
def load_chapter(code):
    objs, txt = quiz_objects(os.path.join(QDIR, f"{code}_Quiz.html"))
    CHAP_NAME[code] = re.search(r"<h1>(.*?)</h1>", txt, re.S).group(1).strip()
    qs = []
    for ch in objs:
        lec = (re.search(r'lec:\s*"([^"]*)"', ch) or [None, ""])[1]
        topic = (re.search(r'topic:\s*"([^"]*)"', ch) or [None, ""])[1]
        if code == "M9" and M9_GEOM.search(topic + " " + qtext(ch)):
            DROPPED.append(f"M9 {lec} | {topic}"); continue
        t = int((re.search(r"\bt:\s*(\d+)", ch) or [0, "90"])[1])
        qs.append({"raw": ch, "lec": lec, "hard": lec == "SB" or t >= 180,
                   "seen": qtext(ch) in SEEN})
    return qs

def spread(qs):
    groups = collections.OrderedDict()
    for q in qs: groups.setdefault(q["lec"], []).append(q)
    keys, out, idx = list(groups), [], 0
    while any(groups[k] for k in keys):
        g = groups[keys[idx % len(keys)]]
        if g: out.append(g.pop(0))
        idx += 1
    return out

def hard_plan(plan):
    """hard count per chapter: raise the per-chapter fraction (max 70%) until the subject hits HARD_FRAC
    using unseen hard questions only."""
    avail = {c: sum(q["hard"] and not q["seen"] for q in load_chapter(c)) for c, _ in plan}
    for pct in range(round(HARD_FRAC * 100), 71):
        nh = {c: min(avail[c], round(t * pct / 100)) for c, t in plan}
        if sum(nh.values()) >= HARD_FRAC * NSETS * PER_SET: break
    return nh

def pick(code, total, nh):
    """total questions, ~40% hard, unseen first, ordered fresh -> seen, hard/easy interleaved."""
    qs = list(load_chapter(code))
    hard = spread([q for q in qs if q["hard"] and not q["seen"]]) + spread([q for q in qs if q["hard"] and q["seen"]])
    easy = spread([q for q in qs if not q["hard"] and not q["seen"]]) + spread([q for q in qs if not q["hard"] and q["seen"]])
    ne = total - nh
    if ne > len(easy): nh, ne = total - len(easy), len(easy)
    if nh > len(hard): raise SystemExit(f"{code}: pool too small ({len(qs)}) for {total}")
    # easy picks fill the lectures the hard picks missed first (stable, fresh-before-seen kept)
    have = {q["lec"] for q in hard[:nh]}
    firsts, rest = [], []
    for q in easy:
        (firsts if q["lec"] not in have else rest).append(q); have.add(q["lec"])
    easy = firsts + rest
    chosen = hard[:nh] + easy[:ne]
    # coverage repair: a lecture with no pick swaps in for a duplicate-lecture pick
    if total >= len({q["lec"] for q in qs}):
        for lec in [l for l in dict.fromkeys(q["lec"] for q in qs) if l not in {q["lec"] for q in chosen}]:
            cand = [q for q in hard + easy if q["lec"] == lec and q not in chosen]
            cnt = collections.Counter(q["lec"] for q in chosen)
            for i in range(len(chosen) - 1, -1, -1):
                if cnt[chosen[i]["lec"]] > 1:
                    same = [c for c in cand if c["hard"] == chosen[i]["hard"]] or cand
                    chosen[i] = same[0]; break
    fresh = [q for q in chosen if not q["seen"]]; seen = [q for q in chosen if q["seen"]]
    def interleave(lst):          # keep the hard share even across sets
        h = [q for q in lst if q["hard"]]; e = [q for q in lst if not q["hard"]]
        N, H = len(lst), len(h)
        return [h.pop(0) if (i + 1) * H // N > i * H // N else e.pop(0) for i in range(N)]
    return interleave(fresh) + interleave(seen)

def deal(plan):
    sets, offset = [[] for _ in range(NSETS)], 0
    nhard = hard_plan(plan)
    for code, total in plan:
        qs = pick(code, total, nhard[code])
        quota = [total // NSETS + (1 if (s - offset) % NSETS < total % NSETS else 0) for s in range(NSETS)]
        offset = (offset + total % NSETS) % NSETS
        k = 0
        for s in range(NSETS):                       # Set 1 first -> seen questions fall to Set 4
            sets[s] += [(code, q) for q in qs[k:k + quota[s]]]; k += quota[s]
        lecs = {q["lec"] for q in load_chapter(code)}
        missing = lecs - {q["lec"] for q in qs}
        if total >= len(lecs) and missing:
            raise SystemExit(f"{code}: lectures in NO set: {sorted(missing)}")
    # balance hard count across sets: swap a hard/easy pair of the SAME chapter and SAME
    # seen-status between the heaviest and lightest set (chapter split per set unchanged)
    hc = lambda s: sum(q["hard"] for _, q in sets[s])
    for _ in range(200):
        hi, lo = max(range(NSETS), key=hc), min(range(NSETS), key=hc)
        if hc(hi) - hc(lo) <= 1: break
        swap = next(((i, j) for i, (c1, a) in enumerate(sets[hi]) if a["hard"]
                     for j, (c2, b) in enumerate(sets[lo])
                     if c2 == c1 and not b["hard"] and a["seen"] == b["seen"]), None)
        if not swap: break
        i, j = swap
        sets[hi][i], sets[lo][j] = sets[lo][j], sets[hi][i]
    ids = [q["raw"] for s in sets for _, q in s]
    assert len(set(ids)) == NSETS * PER_SET, "repeat across sets"
    return sets

# ---------- HTML emission ----------
TEMPLATE = open(os.path.join(QDIR, "C6_Quiz.html"), encoding="utf-8").read()
TI, TJ = slice_array(TEMPLATE, r"const QUIZ")
LI, LJ = slice_array(TEMPLATE, r"const LECTURES")
SUBCODE = {"Physics": "Phy", "Chemistry": "Chem", "Maths": "Maths"}
def js_str(s): return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
def nice(c): return CHAP_NAME[c].replace("&amp;", "&")
def short(c): return re.match(r"([A-Z])(.*)", c).expand(r"\1-\2")

def emit_set(subject, n, items, plan, info):
    order = [c for c, _ in plan]
    items = sorted(items, key=lambda ci: order.index(ci[0]))
    present = [c for c in order if any(ci[0] == c for ci in items)]
    def desc(c):
        _, raw, _, mult = info[c]
        lost = f"{raw:.0%} of exam marks lost" if raw is not None else "no exam data yet"
        return f"{lost} · weight ×{mult:.2f}"
    lectures = "[\n" + ",\n".join(f'  {{key:"{c}", name:{js_str(nice(c))}, desc:{js_str(desc(c))}}}'
                                  for c in present) + "\n]"
    q_lines, nid, cur = [], 0, None
    for code, q in items:
        if code != cur:
            cur = code; q_lines.append(f"\n/* ---------------- {nice(code)} ---------------- */")
        nid += 1
        raw = re.sub(r"\bid:\s*\d+", f"id:{nid}", q["raw"], count=1)
        raw = re.sub(r'lec:\s*"[^"]*"', f'lec:"{code}"', raw, count=1)
        if q["lec"]: raw = re.sub(r'blk:\s*"', f'blk:"{short(code)} {q["lec"]} · ', raw, count=1)
        q_lines.append(raw + ",")
    quiz = "[\n" + "\n".join(q_lines) + "\n]"
    out = TEMPLATE[:LI] + lectures + TEMPLATE[LJ:TI] + quiz + TEMPLATE[TJ:]

    nhard = sum(q["hard"] for _, q in items)
    title = f"RT-7 {subject} · Revision Quiz — Set {n}"
    hero = (f'<header class="hero">\n'
            f'    <p>ICAD · RT-7 (Mon 11 Jan 2027) · {subject} revision</p>\n'
            f'    <h1>RT-7 {subject} · Set {n}</h1>\n'
            f'    <p id="heroSub">{len(items)} questions across {len(present)} chapters · weighted by the marks you lost in past ICAD exams · '
            f'{nhard} hard · one of {NSETS} non-overlapping sets · loop until every answer is right.</p>\n'
            f'  </header>')
    foot = (f'<div class="foot">ICAD · RT-7 revision · {subject} Set {n} of {NSETS} · chapter shares weighted by your '
            f'per-chapter miss rate across RT-1…RT-6 and CAT-3…CAT-8 · every question carried verbatim from the '
            f'per-chapter mastery quizzes, where each answer was independently re-derived.</div>')
    out = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", out, count=1, flags=re.S)
    out = re.sub(r'<header class="hero">.*?</header>', lambda m: hero, out, count=1, flags=re.S)
    out = re.sub(r'<div class="foot">.*?</div>', lambda m: foot, out, count=1, flags=re.S)
    out = out.replace("Choose the lectures to be quizzed on", "Choose the chapters to be quizzed on")
    out = out.replace("All lectures are selected by default — that quizzes the whole chapter.",
                      f"All chapters are selected by default — that runs the full {len(items)}-question set.")
    out = out.replace('"Chapter C-6 mastered"', f'"RT-7 {subject} Set {n} complete"')
    out = out.replace("136 questions selected", f"{len(items)} questions selected")
    out = out.replace("Choose different lectures", "Choose different chapters")
    fn = os.path.join(OUT, f"RT7_{SUBCODE[subject]}_Set{n}_Quiz.html")
    open(fn, "w", encoding="utf-8").write(out)
    return os.path.basename(fn), items

# ---------- run ----------
n, miss = miss_rates()
rows, plans = [], {}
for subject in BASE:
    plan, info, mean = plan_subject(subject, n, miss)
    plans[subject] = (plan, info, mean)
    sets = deal(plan)
    for s in range(NSETS):
        fn, items = emit_set(subject, s + 1, sets[s], plan, info)
        rows.append(dict(subject=subject, n=s + 1, file=fn, total=len(items),
                         hard=sum(q["hard"] for _, q in items), seen=sum(q["seen"] for _, q in items),
                         dist=[(c, sum(1 for ci in items if ci[0] == c)) for c, _ in plan]))

# ---------- folder index ----------
style = re.search(r"<style>.*?</style>", open(os.path.join(QDIR, "Quiz_Index.html"), encoding="utf-8").read(), re.S).group(0)
cards = []
for subject in BASE:
    plan, info, mean = plans[subject]
    weak = ", ".join(short(c) for c, _ in sorted(plan, key=lambda ct: -info[ct[0]][3])[:4])
    cards.append(f'  <h2 class="sub">{subject} — {NSETS} parallel sets · {PER_SET} Q each · heaviest: {weak}</h2>')
    for r in [x for x in rows if x["subject"] == subject]:
        chips = " · ".join(f"{short(c)} {v}" for c, v in r["dist"] if v) + f" · {r['hard']} hard"
        if r["seen"]: chips += f" · {r['seen']} seen in earlier sets"
        cards.append(f'  <a class="card" href="{r["file"]}" target="_blank" rel="noopener">\n    <span class="tag">S{r["n"]}</span>\n'
                     f'    <span><span class="nm">RT-7 {subject} · Set {r["n"]}</span><span class="ds">{chips}</span></span>\n'
                     f'    <span class="ct">{r["total"]} Q</span>\n  </a>')
wt = []
for subject in BASE:
    plan, info, mean = plans[subject]
    tds = "".join(f"<tr><td>{short(c)}</td><td>{'—' if info[c][1] is None else f'{info[c][1]:.0%}'}</td>"
                  f"<td>{info[c][0]:.1f}</td><td>×{info[c][3]:.2f}</td><td><b>{t}</b></td></tr>" for c, t in plan)
    wt.append(f'<details><summary><b>{subject}</b> · subject miss rate {mean:.0%}</summary>'
              f'<table style="width:100%;border-collapse:collapse;font-size:.85rem">'
              f'<tr><th align=left>Chapter</th><th align=left>Marks lost</th><th align=left>Evidence (Q)</th>'
              f'<th align=left>Weight</th><th align=left>Q in 4 sets</th></tr>{tds}</table></details>')
TOTAL = sum(r["total"] for r in rows); THARD = sum(r["hard"] for r in rows); TSEEN = sum(r["seen"] for r in rows)
seen_note = f"; the {TSEEN} repeats are kept to the last sets" if TSEEN else ""
index = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>RT-7 Revision Quizzes — Set Index</title>
{style}
</head>
<body>
<div class="wrap">
  <header class="hero">
    <p>ICAD · RT-7 · exam Mon 11 Jan 2027 · cumulative P1–P14, C1–C9, M1–M13 (M9 without rotation &amp; geometry)</p>
    <h1>📕 RT-7 Revision Quizzes</h1>
    <p>{len(rows)} sets ({NSETS} per subject, {PER_SET} Q each), <b>weighted by your own exam results</b>: chapters where you lost
    the most marks in RT-1…RT-6 and CAT-3…CAT-8 get more questions. {THARD} of {TOTAL} are hard (Strong Box / 3-minute problems). The {NSETS} sets never repeat a question.</p>
  </header>

  <div class="stats">
    <div class="stat"><b>{len(rows)}</b><span>Sets</span></div>
    <div class="stat"><b>{TOTAL}</b><span>Questions</span></div>
    <div class="stat"><b>{100*THARD//TOTAL}%</b><span>Hard</span></div>
    <div class="stat"><b>0</b><span>Repeats across sets</span></div>
  </div>

  <div class="howto">
    <h2>How to use these</h2>
    <ol>
      <li>One set per subject every 2–3 days: <b>Set 1</b> ~2 Jan, <b>Set 2</b> ~5 Jan, <b>Set 3</b> ~7 Jan, <b>Set 4</b> 9–10 Jan.</li>
      <li>{TOTAL - TSEEN} of the {TOTAL} questions are ones you have <b>not</b> met in any earlier RT or CAT quiz set{seen_note}.</li>
      <li>Same loop as the chapter quizzes: Submit → compulsory review → re-quiz only what you missed, until all correct 🏆.</li>
      <li>Full-screen exam lock is on: leave the window for more than 5 s and the round restarts.</li>
      <li>Each block label carries the chapter and lecture (e.g. <code>P-10 L-3</code>) so a miss sends you straight back to the right lecture.</li>
    </ol>
  </div>

  <div class="howto">
    <h2>How the weighting was done</h2>
    <p style="font-size:.9rem">Every question of every past ICAD paper is tagged with its book chapter and your result (✓ / ✗ / blank). Blank counts as lost.
    RT-5, RT-6, CAT-7 and CAT-8 count fully, older papers half. Thin chapters are pulled toward the subject average; the weight is
    capped between ×{MULT_LO} and ×{MULT_HI}, and every chapter keeps at least {FLOOR} questions.</p>
    {"".join(wt)}
  </div>

{chr(10).join(cards)}

  <div class="foot"><a href="../Quiz_Index.html" style="color:var(--brand2)" target="_blank" rel="noopener">← All chapter mastery quizzes</a> · drawn from the per-chapter mastery quizzes · weights from ExamPapers result overlays</div>
</div>
</body>
</html>
"""
open(os.path.join(OUT, "RT7_Quiz_Index.html"), "w", encoding="utf-8").write(index)

# ---------- report ----------
for subject in BASE:
    plan, info, mean = plans[subject]
    print(f"\n== {subject}  (subject miss {mean:.0%})")
    for c, t in plan:
        nn, raw, shr, mult = info[c]
        print(f"  {c:4} base {BASE[subject][c]:2} -> {t:2}   lost {'—' if raw is None else f'{raw:4.0%}'}  n={nn:4.1f}  x{mult:.2f}")
print("\nM9 dropped (geometry/rotation):", len(DROPPED))
for d in DROPPED: print("  ", d)
print("\nFiles:")
for r in rows: print(f"  {r['file']}: {r['total']} Q · {r['hard']} hard · {r['seen']} seen · " + " ".join(f"{c}:{v}" for c, v in r["dist"] if v))
