"""RT-7 (11-01-2027) mock sets - 10 sets dealt from four book-checked sources.

    python tools/build_rt7.py            -> MockPapers/RT7-Mock-Sets.html
    then per set: python tools/build_questions.py RT7 <N>

Per subject per set (25), set from the real RT-5 paper (2026-12-01 analysis):
  Physics   6 past-ICAD + 5 Strong Box + 2 JEE PYQ + 12 lecture   (RT-5 Physics: 8 of 25 Strong Box)
  Chemistry 5 past-ICAD + 3 Strong Box + 3 JEE PYQ + 14 lecture
  Maths    10 past-ICAD + 1 Strong Box + 2 JEE PYQ + 12 lecture   (RT-5 Maths: 13 of 25 from old papers)
  * past-ICAD = questions of the ten real ICAD papers (codes <CH>XV<EXAM>Q<n>). RT-3 is ICAD's master pool
    (RT-4 took 10 from it, RT-5 took 11), then RT-5, RT-4, CAT-7; ones the student got wrong / left blank first.
  * lecture: each chapter's remaining quota, round-robin over lectures and level bands.
Only book-checked rows (verified "ok") are used; nothing the student has seen in an earlier mock.
Chapter quotas: select_rt6.W (RT-5's real shares; the CAT-7 block ~23%).
"""
import collections, glob, io, json, os, re, sys, zlib

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CK = os.path.join(MP, "pool_check")
nat = lambda s: [int(t) if t.isdigit() else t for t in re.findall(r"\d+|\D+", s)]
CH = lambda c: re.match(r"[PCM]\d+[A-D]?", c).group(0)
hsh = lambda c: zlib.crc32(c.encode())

# chapter weights and the 'already seen' set come from the shortlist step
src = io.open(os.path.join(MP, "tools", "select_rt7.py"), encoding="utf-8").read()
sel = {"__file__": os.path.join(MP, "tools", "select_rt7.py")}
exec(compile(src.split('\nif __name__ == "__main__":')[0], "select_rt7", "exec"), sel)
W, target, used, exact, TAG, BANDS, SRC = (sel[k] for k in ("W", "target", "used", "exact", "TAG", "BANDS", "SRC"))
NSETS = 10
PASTCAP = {"P": .5, "C": .5, "M": .8}          # past-ICAD share of one chapter's quota, at most

# printed-paper helpers (stem, has_choices, ans, repartition) - same judgement the paper will make
bq = os.path.join(MP, "tools", "build_questions.py")
g = {"__file__": bq}
argv = sys.argv; sys.argv = ["b", "CAT6", "1"]
exec(compile(io.open(bq, encoding="utf-8").read().split("\nfor subj, v in SETS.items():")[0], bq, "exec"), g)
sys.argv = argv
META, has_choices, ans = g["META"], g["has_choices"], g["ans"]

PAST = json.load(io.open(os.path.join(CK, "past_meta.json"), encoding="utf-8"))
RECENT = {"RT3": 3, "RT6": 2.8, "RT5": 2.5, "RT4": 2, "CAT8": 1.5, "CAT7": 1.5, "CAT6": 1.2,
          "CAT5": 1, "CAT4": .6, "RT2": .6, "CAT3": .5, "RT1": .5}
OWN = {"u": 2.2, "w": 2, "": 2, "c": .6}             # '' = RT-3 (no result on file) / unmarked rows

def kind(c):
    l = META[c]["lec"]
    return "past" if l.endswith("X") else "sb" if l.endswith("SB") else "pyq" if c in TAG else "lec"

# checked "ok" but flagged by the RT-6 checkers: a rounding trap, a duplicate of C3L6V5Q7, an unstated assumption
SKIP = {"C5SBVPYQQ51", "C3L6V6Q6", "C3L12V5Q7"}

# ---- near-duplicates. The 'used' set is by CODE, but the same question lives under several codes: a real-paper
# question (P7XVRT5Q14) is the book's P7L3V5Q6, an AIEEE question sits in three M11 lectures. First RT-6 build
# had 3 within-set repeats and 14 questions already seen under another code. Same question = stem (before the
# options, source tags dropped) shares >= 60% word-3-shingles AND one stem's numbers are a subset of the other's
# (so "sum 225" vs "sum 255", "mass M/4" vs "M/2" stay distinct).
def _pre(c):
    s = re.split(r"\(a\)|\(A\)", (META[c].get("stem") or ""))[0]
    return re.sub(r"\[(?:JEE|AIEEE|IIT)[^\]]*\]|\((?:JEE|AIEEE|IIT|Level)[^)]*\)", " ", s)
def _sh(c):
    w = re.findall(r"[a-z0-9]+", _pre(c).lower()); return frozenset(zip(w, w[1:], w[2:]))
_num = lambda c: frozenset(re.findall(r"\d+(?:\.\d+)?", _pre(c)))
_SH, _NU = {}, {}
def same_q(a, b):
    for c in (a, b):
        if c not in _SH: _SH[c], _NU[c] = _sh(c), _num(c)
    x, y = _SH[a], _SH[b]
    if len(x) < 6 or len(y) < 6: return False
    return len(x & y) / len(x | y) >= .6 and (_NU[a] <= _NU[b] or _NU[b] <= _NU[a])
_post = collections.defaultdict(set)                  # shingle -> seen codes, to prune the comparisons
for u in used:
    if u in META:
        for t in _sh(u): _post[t].add(u)
_nearseen = {}
def near_seen(c):
    if c not in _nearseen:
        hit = collections.Counter(u for t in _sh(c) for u in _post.get(t, ()))
        _nearseen[c] = next((u for u, n in hit.most_common(8) if same_q(c, u)), None)
    return _nearseen[c]

def usable(c):
    r = META[c]; a = ans(c); past = kind(c) == "past"
    base = (r.get("verified") == "ok" and r["sec"] != "Recap" and c not in SKIP
            and CH(c) in W[c[0]] and W[c[0]][CH(c)] > 0 and "⚠" not in a and a.strip() not in ("", "-", "—")
            and (has_choices(c) or r.get("integer")))
    # RULE 2 (2026-12-23): past-ICAD (X) codes are EXEMPT from the "seen in an earlier exam's mock" filter -
    # ICAD repeats past questions and RT-6 barred 17 of its 24 repeats this way. Lecture/SB/PYQ rows stay unseen.
    # Within-series dedup (take() stemkey + same_q) still keeps exactly one copy across RT-7's own sets.
    return base and (past or (c not in used and c not in exact and not near_seen(c)))

def score(c):
    k = kind(c)
    if k == "past":
        m = PAST.get(c) or PAST.get(META[c].get("orig", ""), {})
        return OWN.get(m.get("st", ""), 1) + RECENT.get(m.get("exam"), .4) + (.3 if m.get("pyq") else 0)
    if k in ("sb", "pyq"):
        p = TAG.get(c, ""); yr = re.search(r"(19|20)\d\d", p)
        return ((2 if re.search(r"JEE Main|AIEEE", p) else 1 if p else 0) + (.5 if yr and int(yr.group(0)) >= 2015 else 0)
                + {"7": 1.5, "8": 1.5, "9": 1, "10": .5, "11": .5}.get(META[c]["sec"], 0))
    return 0

stemkey = lambda c: re.sub(r"[^a-z0-9]", "", (META[c]["stem"] or "").lower())[:80]

SETS = {}
report = []
for subj, name in (("P", "Physics"), ("C", "Chemistry"), ("M", "Mathematics")):
    T = target(subj, 25 * NSETS)
    PER = SRC[subj]
    cand = collections.defaultdict(list)
    for c in META:
        if c[0] == subj and usable(c): cand[kind(c)].append(c)
    for k in ("past", "sb", "pyq"): cand[k].sort(key=lambda c: (-score(c), hsh(c)))
    chosen, have, seen = [], collections.Counter(), set()
    noch = lambda c: not has_choices(c)
    def take(c):
        k = stemkey(c)
        if k in seen or any(same_q(c, x) for x in chosen): return False
        if noch(c) and sum(map(noch, chosen)) >= 5 * NSETS: return False     # Part B holds 5 per set
        seen.add(k); chosen.append(c); have[CH(c)] += 1; return True
    # past / SB / PYQ: best first, never past a chapter's quota (past at most 40% of it)
    for k in ("past", "sb", "pyq"):
        n = 0
        for c in cand[k]:
            if n >= PER[k] * NSETS: break
            cap = T[CH(c)] if k != "past" else max(1, int(PASTCAP[subj] * T[CH(c)] + .5))
            if have[CH(c)] < cap and sum(CH(x) == CH(c) and kind(x) == k for x in chosen) < cap and take(c): n += 1
    # lecture rows fill each chapter's quota: round-robin over its lectures, level bands in BANDS order
    lec = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
    for c in sorted(cand["lec"], key=hsh): lec[CH(c)][META[c]["lec"]][META[c]["sec"]].append(c)
    def fill(ch, n):
        got, i = 0, 0
        while got < n and any(any(b.values()) for b in lec[ch].values()):
            for L in sorted(lec[ch], key=nat):
                for j in range(len(BANDS)):
                    b = lec[ch][L].get(BANDS[(i + j) % len(BANDS)])
                    if b:
                        if take(b.pop(0)): got += 1
                        break
                if got >= n: break
            i += 1
        return got
    short = 0
    for ch in sorted(T, key=nat):
        short += max(0, T[ch] - have[ch]) - fill(ch, max(0, T[ch] - have[ch]))
    # a chapter that ran dry hands its slots to the rest, one at a time, largest quota first
    while short > 0:
        got = 0
        for ch in sorted(T, key=lambda k: -T[k]):
            if short <= 0: break
            n = fill(ch, 1); short -= n; got += n
        if not got: break
    assert len(chosen) == 25 * NSETS, (subj, len(chosen), short)
    # Part B needs 5 numericals per set: swap choice-only lecture rows for integer-answer lecture rows of the
    # SAME chapter until there are 5 per set plus 10% slack (Chemistry ran short; CAT-7 needed the same pre-pass)
    bcap0 = lambda c: not has_choices(c) or bool(META[c].get("integer"))
    need = 5 * NSETS + NSETS - sum(map(bcap0, chosen))
    for c in sorted((c for c in cand["lec"] if c not in chosen and META[c].get("integer") and has_choices(c)
                     and stemkey(c) not in seen), key=hsh):
        if need <= 0: break
        out = next((x for x in chosen if kind(x) == "lec" and CH(x) == CH(c) and not bcap0(x)), None)
        if out is None or any(same_q(c, x) for x in chosen if x != out): continue
        chosen[chosen.index(out)] = c; seen.add(stemkey(c)); need -= 1

    # ---- deal: best first, each set gets PER[source] of each source, chapters spread evenly
    sets = [[] for _ in range(NSETS)]
    order = sorted(chosen, key=lambda c: (["past", "sb", "pyq", "lec"].index(kind(c)), -score(c), hsh(c)))
    for c in order:
        k = kind(c)
        cap = lambda s: sum(kind(x) == k for x in s) < PER[k] or k == "lec"
        s = min((s for s in sets if len(s) < 25 and cap(s)),
                key=lambda s: (noch(c) and sum(map(noch, s)) >= 5, sum(CH(x) == CH(c) for x in s), len(s)),
                default=None)
        if s is None: s = min((s for s in sets if len(s) < 25), key=len)
        s.append(c)
    # ---- Part B needs 5 numericals; at most 5 questions may lack printed choices (they all go to B)
    bcap = lambda c: noch(c) or META[c].get("integer")
    for _ in range(200):
        bad = [s for s in sets if sum(map(noch, s)) > 5 or sum(1 for x in s if bcap(x)) < 5]
        if not bad: break
        s = bad[0]
        # try EVERY candidate to swap out, not just the first (RT-6 Chemistry stalled on a past-ICAD first pick)
        if sum(map(noch, s)) > 5:
            outs = [x for x in s if noch(x)]
            pick = lambda t, y, o: not noch(y) and kind(y) == kind(o) and sum(map(noch, t)) < 5
        else:
            outs = [x for x in s if not bcap(x)]
            pick = lambda t, y, o: bcap(y) and not noch(y) and kind(y) == kind(o) and sum(1 for z in t if bcap(z)) > 5
        sw = [(o, t, y) for o in outs for t in sets if t is not s for y in t if pick(t, y, o)]
        if not sw:
            raise SystemExit("cannot balance Part B in %s: no-choice per set %s, B-capable %s, by source %s" % (
                name, [sum(map(noch, x)) for x in sets], [sum(1 for z in x if bcap(z)) for x in sets],
                dict(collections.Counter(kind(c) for c in chosen if noch(c)))))
        out, t, y = min(sw, key=lambda oty: (CH(oty[2]) != CH(oty[0]), hsh(oty[0] + oty[2])))
        s[s.index(out)], t[t.index(y)] = y, out
    for i, s in enumerate(sets):
        a, b = g["repartition"](sorted(s, key=nat))
        assert len(a) == 20 and len(b) == 5, (name, i + 1, len(a), len(b))
        SETS.setdefault(i + 1, {})[name] = (sorted(a, key=nat), sorted(b, key=nat))
    mix = collections.Counter(kind(c) for c in chosen)
    report.append("%-11s %s · %s" % (name, dict(mix), " ".join("%s %d" % (k, have[k]) for k in sorted(have, key=nat))))

# ---- render, in the CAT-6 sheet's format (build_questions / build_final read it)
master = io.open(os.path.join(MP, "CAT6-Mock-Sets.html"), encoding="utf-8").read()
head = master[:master.index("<body>")].replace("CAT-6 Mock Sets", "RT-7 Mock Sets")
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
legend = ("Every set, per subject: questions from the twelve real ICAD papers (codes <code>{Ch}XV{Exam}Q{n}</code>, "
          "e.g. <code>M7XVRT3Q53</code> = RT-3 Q53; RT-3 the master pool first, then RT-6 / RT-5 / RT-4, the ones you "
          "got wrong or left blank ahead of the rest) - Physics 6, Chemistry 5, Maths 10 - plus Strong Box (<code>SB</code>: "
          "Physics 5, Chemistry 3, Maths 1), 2-3 JEE previous-year questions and the rest lecture exercises "
          "(<code>{Lecture}V{Level}Q{n}</code>). Why this mix: ICAD repeats past questions heavily in every RT (RT-4 16, "
          "RT-5 ~20, RT-6 24 of 75) - so every in-syllabus question from the twelve earlier papers, <b>including the real "
          "RT-6 and CAT-8</b>, is in this series even when it appeared in an earlier mock. Every question was checked "
          "against the printed book or paper and its answer re-derived; no question repeats across these ten sets. The "
          "newest chapters - <b>P13 Gravitation, P14 Elasticity, C8 Redox, C9 Hydrogen, M12 Properties of Triangle, "
          "M13 Cartesian coordinates</b> - take about a quarter of each subject, no chapter left out. Sit each set as the "
          "real exam: 3 hours, one sitting, no notes; note when you finish each subject. Re-solving the real RT-6, RT-3 "
          "and RT-5 papers in full is still the best use of spare time.")
html = (head + '<body><div class="wrap"><header id="top"><h1>ICAD RT-7 Mock Sets</h1><p>Exam 11-01-2027 · '
        '%d sets × 75 Q (25 Phy · 25 Chem · 25 Maths) · Part A 20 MCQ + Part B 5 Numerical · 4R−1W</p></header>'
        '<div class="legend">%s</div>%s</div></body></html>' % (NSETS, legend, "".join(cards)))
io.open(os.path.join(MP, "RT7-Mock-Sets.html"), "w", encoding="utf-8").write(html)
print("\n".join(report))
allc = [c for i in SETS for a, b in SETS[i].values() for c in a + b]
assert len(allc) == len(set(allc)) == 75 * NSETS
print("WROTE RT7-Mock-Sets.html · %d questions, no repeats" % len(allc))
