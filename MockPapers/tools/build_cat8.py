"""CAT-8 (28-12-2026) mock sets - 8 sets dealt from the book-checked CAT-8 pool (copy of build_cat7.py).

    python tools/build_cat8.py           -> MockPapers/CAT8-Mock-Sets.html
    python tools/figtool.py paper CAT8-Mock-Sets.html
    then per set: python tools/build_questions.py CAT8 <N>

Per subject per set (25):
  every subject    3 Strong Box + 3 JEE PYQ + 19 lecture
  (M13's Strong Box has only a PYQ section, so Maths' Strong Box Level 7-11 slots come from M12)
  * Strong Box = its Level 7-11 sections; JEE PYQ = tagged lecture rows, then the Strong Box's own PYQ
  * lecture: round-robin over lectures, level bands in BANDS order; Level 1 left out (warm-up recall).
  * the rest of the Strong Box / PYQ rows stay unused for Final-A/B (build_final.py).
Only book-checked rows (verified "ok"); no corrected keys; nothing in an earlier mock.
"""
import collections, glob, io, os, re, sys, zlib

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
nat = lambda s: [int(t) if t.isdigit() else t for t in re.findall(r"\d+|\D+", s)]
CH = lambda c: re.match(r"[PCM]\d+[A-D]?", c).group(0)
hsh = lambda c: zlib.crc32(c.encode())

# 'already seen' set and the PYQ tags come from the RT-5 shortlist step
src = io.open(os.path.join(MP, "tools", "select_rt5.py"), encoding="utf-8").read()
sel = {"__file__": os.path.join(MP, "tools", "select_rt5.py")}
exec(compile(src.split("\npatch = collections")[0], "select_rt5", "exec"), sel)
TAG = sel["TAG"]
used = set()                                   # every earlier mock / Final / chapter paper, not CAT-8's own
for f in glob.glob(os.path.join(MP, "*.html")) + glob.glob(os.path.join(MP, "ChapterPapers", "*.html")):
    if not os.path.basename(f).startswith("CAT8-"):
        used |= set(re.findall(r'<span class="code">([^<]+)</span>', io.open(f, encoding="utf-8").read()))

W = {"P": {"P13": 16, "P14": 9}, "C": {"C8": 15, "C9": 10}, "M": {"M12": 15, "M13": 10}}   # per 25: lectures 8/4, 6/4, 7/4
NSETS = 8
PER = {"P": {"sb": 3, "pyq": 3}, "C": {"sb": 3, "pyq": 3}, "M": {"sb": 3, "pyq": 3}}
BANDS = ["Sugg", "5", "3", "4", "6", "Board", "2"]
# book-checked "ok" but borderline (checker's notes, 2026-12-01): two defensible answers, figure vs text clash,
# off-topic, or the stem needed an added condition / rewording / borrowed data to have one answer
SKIP = set("""
C8L2V6Q8 C8L3VSuggQ4 C8L3V1Q5 C8L3V6Q1 C8L4V6Q3 C8L5V6Q10 C8L5V6Q1 C8L5V6Q4 C8L6V4Q6 C8L6V5Q6
C8SBVPYQQ3 C8SBVPYQQ16 C8SBVPYQQ42 C8SBVPYQQ44 C8SBVPYQQ52 C8SBVPYQQ63 C8SBV8Q1 C8SBV8Q10 C8SBV7Q2 C8SBV7Q4 C8SBV7Q5 C8SBV10Q1 C8SBV10Q2
C9L1V4Q7 C9L1V5Q3 C9L2V6Q4 C9L3V6Q1 C9L4V4Q6 C9L4V4Q9 C9SBVPYQQ1 C9SBVPYQQ6
P13L1V5Q4 P13L3V5Q5 P13L3V3Q4 P13L4V5Q7 P13L4V5Q9 P13L4V5Q4 P13L4V3Q3 P13L5V2Q2 P13L5V5Q10 P13L5V4Q5
P13L6VSuggQ5 P13L6V2Q2 P13L6V1Q5 P13L7V4Q4 P13L7V3Q3 P13L7V4Q1 P13L8V5Q4 P13L8V5Q3 P13L8V6Q9
P14L1V3Q5 P14L3V4Q9
P13SBV7Q2 P13SBV9Q8 P13SBV11Q1 P13SBV9Q5 P13SBV10Q5 P13SBV8Q4 P13SBV8Q8 P13SBV10Q1
P14SBV7Q1 P14SBV7Q7 P14SBV9Q3 P14SBV9Q5 P14SBV8Q10 P14SBV11Q2 P14SBV8Q1 P14SBV8Q3 P14SBV10Q5 P14SBV11Q5 P14SBVPYQQ12
M12SBV9Q9 M12L7V5Q1 M12L3VSuggQ3 M12L3V5Q6 M12L4V6Q8 M12L4V5Q10 M12L5VSuggQ12 M12L5V2Q4 M13L3V4Q5 M13L3VSuggQ8 M13L3V1Q1
""".split())

def target(subj, n):
    w = W[subj]; tot = sum(w.values())
    raw = {k: n * v / tot for k, v in w.items()}
    q = {k: int(raw[k]) for k in w}
    for k in sorted(w, key=lambda k: raw[k] - q[k], reverse=True)[:n - sum(q.values())]: q[k] += 1
    return q

# printed-paper helpers (stem, has_choices, ans, repartition) - same judgement the paper will make
bq = os.path.join(MP, "tools", "build_questions.py")
g = {"__file__": bq}
argv = sys.argv; sys.argv = ["b", "CAT6", "1"]
exec(compile(io.open(bq, encoding="utf-8").read().split("\nfor subj, v in SETS.items():")[0], bq, "exec"), g)
sys.argv = argv
META, has_choices, ans = g["META"], g["has_choices"], g["ans"]

def kind(c):
    r = META[c]
    if r["lec"].endswith("SB"): return "pyq" if r["sec"] == "PYQ" else "sb"
    return "pyq" if c in TAG else "lec"

def usable(c):
    r = META[c]; a = ans(c)
    return (CH(c) in W[c[0]] and c not in SKIP and re.search(r"Q\d+$", c) and r.get("verified") == "ok" and r["sec"] != "Recap" and c not in used
            and "⚠" not in a and a.strip() not in ("", "-", "—") and (has_choices(c) or r.get("integer")))

def score(c):
    k = kind(c)
    if k == "lec": return 0
    p = TAG.get(c, "") or (META[c]["stem"] if META[c]["sec"] == "PYQ" else ""); yr = re.search(r"(19|20)\d\d", p)
    return ((2 if re.search(r"JEE Main|AIEEE", p) else 1 if p else 0) + (.5 if yr and int(yr.group(0)) >= 2015 else 0)
            + {"7": 1.5, "8": 1.5, "9": 1, "10": .5, "11": .5}.get(META[c]["sec"], 0)
            + (.3 if c in TAG else 0))                    # tagged lecture PYQ before the Strong Box's own PYQ section

stemkey = lambda c: re.sub(r"[^a-z0-9]", "", (META[c]["stem"] or "").lower())[:80]

SETS, report = {}, []
for subj, name in (("P", "Physics"), ("C", "Chemistry"), ("M", "Mathematics")):
    T = target(subj, 25 * NSETS)
    cand = collections.defaultdict(list)
    for c in META:
        if c[0] == subj and usable(c): cand[kind(c)].append(c)
    for k in ("sb", "pyq"): cand[k].sort(key=lambda c: (-score(c), hsh(c)))
    chosen, have, seen = [], collections.Counter(), set()
    noch = lambda c: not has_choices(c)
    def take(c):
        k = stemkey(c)
        if k in seen: return False
        if noch(c) and sum(map(noch, chosen)) >= 5 * NSETS: return False     # Part B holds 5 per set
        seen.add(k); chosen.append(c); have[CH(c)] += 1; return True
    # Strong Box first, then PYQ for its own slots plus whatever Strong Box could not fill
    need = {"sb": PER[subj]["sb"] * NSETS}
    for k in ("sb", "pyq"):
        n = 0
        if k == "pyq": need["pyq"] = (PER[subj]["sb"] + PER[subj]["pyq"]) * NSETS - got_sb
        for c in cand[k]:
            if n >= need[k]: break
            if have[CH(c)] < T[CH(c)] and take(c): n += 1
        if k == "sb": got_sb = n
    nsrc = {"sb": got_sb, "pyq": n}
    lec = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
    for c in sorted(cand["lec"], key=hsh): lec[CH(c)][META[c]["lec"]][META[c]["sec"]].append(c)
    def fill(ch, n, ok=lambda c: True):
        got, i = 0, 0
        while got < n and any(ok(c) for b in lec[ch].values() for s in BANDS for c in b.get(s, [])):
            for L in sorted(lec[ch], key=nat):
                for j in range(len(BANDS)):
                    b = [c for c in lec[ch][L].get(BANDS[(i + j) % len(BANDS)], []) if ok(c)]
                    if b:
                        lec[ch][L][BANDS[(i + j) % len(BANDS)]].remove(b[0])
                        if take(b[0]): got += 1
                        break
                if got >= n: break
            i += 1
        return got
    # Part B needs 5 integer answers per set: integer answers can be scarce, so take them before the general fill
    bneed = 5 * NSETS - sum(1 for c in chosen if not has_choices(c) or META[c].get("integer"))
    for ch in sorted(T, key=nat):
        fill(ch, max(0, -(-bneed * T[ch] // sum(T.values()))), lambda c: META[c].get("integer"))
    short = 0
    for ch in sorted(T, key=nat):
        short += max(0, T[ch] - have[ch]) - fill(ch, max(0, T[ch] - have[ch]))
    assert not short and len(chosen) == 25 * NSETS, (subj, len(chosen), short)

    # ---- deal: best first, each set gets an even share of each source, chapters spread evenly
    cap_k = {k: -(-nsrc[k] // NSETS) for k in nsrc}
    sets = [[] for _ in range(NSETS)]
    order = sorted(chosen, key=lambda c: (["sb", "pyq", "lec"].index(kind(c)), -score(c), hsh(c)))
    for c in order:
        k = kind(c)
        cap = lambda s: k == "lec" or sum(kind(x) == k for x in s) < cap_k[k]
        s = min((s for s in sets if len(s) < 25 and cap(s)),
                key=lambda s: (noch(c) and sum(map(noch, s)) >= 5, sum(kind(x) == k for x in s),
                               sum(CH(x) == CH(c) for x in s), len(s)), default=None)
        if s is None: s = min((s for s in sets if len(s) < 25), key=len)
        s.append(c)
    # ---- Part B needs 5 numericals; at most 5 questions may lack printed choices (they all go to B)
    bcap = lambda c: noch(c) or META[c].get("integer")
    for _ in range(200):
        bad = [s for s in sets if sum(map(noch, s)) > 5 or sum(1 for x in s if bcap(x)) < 5]
        if not bad: break
        s = bad[0]; sw = []
        # try every swappable question in s, not just the first: Chemistry's PYQs have no integer partner
        for out in [x for x in s if noch(x)] if sum(map(noch, s)) > 5 else [x for x in s if not bcap(x)]:
            if sum(map(noch, s)) > 5:
                pick = lambda t, y: not noch(y) and kind(y) == kind(out) and sum(map(noch, t)) < 5
            else:
                pick = lambda t, y: bcap(y) and not noch(y) and kind(y) == kind(out) and sum(1 for z in t if bcap(z)) > 5
            sw = [(t, y) for t in sets if t is not s for y in t if pick(t, y)]
            if sw: break
        if not sw: raise SystemExit("cannot balance Part B in %s: no-choice %s, B-capable %s" % (
            name, [sum(map(noch, x)) for x in sets], [sum(1 for z in x if bcap(z)) for x in sets]))
        t, y = min(sw, key=lambda ty: (CH(ty[1]) != CH(out), hsh(ty[1])))
        s[s.index(out)], t[t.index(y)] = y, out
    for i, s in enumerate(sets):
        a, b = g["repartition"](sorted(s, key=nat))
        SETS.setdefault(i + 1, {})[name] = (sorted(a, key=nat), sorted(b, key=nat))
    mix = collections.Counter(kind(c) for c in chosen)
    left = {k: len(cand[k]) - mix[k] for k in ("sb", "pyq")}
    report.append("%-11s %s · %s · left for Finals %s" % (name, dict(mix), " ".join("%s %d" % (k, have[k]) for k in sorted(have, key=nat)), left))

# ---- render, in the CAT-6 sheet's format (build_questions / build_final read it)
master = io.open(os.path.join(MP, "CAT6-Mock-Sets.html"), encoding="utf-8").read()
head = master[:master.index("<body>")].replace("CAT-6 Mock Sets", "CAT-8 Mock Sets")
def grid(codes, start, key=False):
    return '<div class="grid">%s</div>' % "".join(
        '<div class="cell"><span class="n">%d</span><span class="code">%s</span>%s</div>'
        % (n, c, '<span class="ans">%s</span>' % ans(c) if key else "") for n, c in enumerate(codes, start))
cards = []
for i in range(1, NSETS + 1):
    card = ['<div class="setcard" id="s%d"><div class="sethead"><h2>Set %d</h2><a class="top" href="#top" target="_blank" rel="noopener">top ↑</a></div>' % (i, i)]
    for s, (a, b) in SETS[i].items():
        card.append('<div class="subj"><h3>%s</h3><div class="subj"><h4>Part A · 20 MCQ (4R−1W)</h4>%s</div>'
                    '<div class="subj"><h4>Part B · 5 Numerical (4R−1W)</h4>%s</div></div>' % (s, grid(a, 1), grid(b, 21)))
    card.append('<details class="ansbox"><summary>Answer key — Set %d</summary>' % i)
    for s, (a, b) in SETS[i].items():
        for part, codes, st in (("A", a, 1), ("B", b, 21)):
            card.append('<div class="akey subj"><h4>%s · Part %s</h4>%s</div>' % (s, part, grid(codes, st, True)))
    card.append("</details></div>")
    cards.append("".join(card))
legend = ("Syllabus: P13 Gravitation, P14 Elasticity · C8 Redox Reactions, C9 Hydrogen · M12 Sine &amp; Cosine Rule / "
          "Properties of Triangle, M13 Review of Cartesian Co-ordinates. Every set = per subject 3 Strong Box "
          "(<code>{Ch}SBV{Level}Q{n}</code>) + 3 JEE previous-year questions (tagged lecture rows or the Strong Box PYQ "
          "section) + 19 lecture exercises (<code>{Lecture}V{Level}Q{n}</code>). "
          "Every question was checked against the printed book and its answer re-derived. Final-A/B come from "
          "your wrong and blank answers in Sets 1-8 plus unused Strong Box / PYQs. Sit each set as the real exam: "
          "3 hours, one sitting, no notes; note when you finish each subject.")
html = (head + '<body><div class="wrap"><header id="top"><h1>ICAD CAT-8 Mock Sets</h1><p>Exam 28-12-2026 · '
        '%d sets × 75 Q (25 Phy · 25 Chem · 25 Maths) · Part A 20 MCQ + Part B 5 Numerical · 4R−1W</p></header>'
        '<div class="legend">%s</div>%s</div></body></html>' % (NSETS, legend, "".join(cards)))
io.open(os.path.join(MP, "CAT8-Mock-Sets.html"), "w", encoding="utf-8").write(html)
print("\n".join(report))
allc = [c for i in SETS for a, b in SETS[i].values() for c in a + b]
assert len(allc) == len(set(allc)) == 75 * NSETS
print("WROTE CAT8-Mock-Sets.html · %d questions, no repeats" % len(allc))
