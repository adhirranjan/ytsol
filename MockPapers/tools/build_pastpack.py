"""RT-7 Past-ICAD pack (Rule 1): every in-syllabus past-ICAD question NOT used in the 10 RT-7 sets.

    python tools/build_pastpack.py      -> MockPapers/RT7-PastICAD-Pack.html

A single self-contained revision bank, grouped Subject -> Chapter, each question with its real printed
stem, its figure and a collapsible re-derived answer. Sorted so the ones the student got wrong or left
blank (and RT-3, ICAD's master pool) come first within each chapter. The 210 past questions already in
the mock sets are excluded; stem-duplicates (one ICAD question under several exam codes) are kept once.
Reuses build_questions (stem/ans/figure/has_choices/tag/CSS) and build_rt7 (usable/kind/score/same_q).
"""
import io, os, re, json, collections, sys, glob, difflib, html as H

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# build_questions: printable-stem machinery (set argv so its SETS parse of RT7 Set 1 is harmless)
bq = os.path.join(MP, "tools", "build_questions.py")
q = {"__file__": bq}
argv = sys.argv; sys.argv = ["b", "RT7", "1"]
exec(compile(io.open(bq, encoding="utf-8").read().split("\nbody, key = [], []")[0], bq, "exec"), q)
sys.argv = argv
stem, ans, figure, has_choices, tag, CSS = (q[k] for k in ("stem", "ans", "figure", "has_choices", "tag", "CSS"))

# build_rt7: usable()/kind()/score()/same_q() + W (syllabus), PAST meta, CH/hsh/nat
bt = os.path.join(MP, "tools", "build_rt7.py")
g = {"__file__": bt}
exec(compile(io.open(bt, encoding="utf-8").read().split("\nSETS = {}")[0], bt, "exec"), g)
META, usable, kind, score, same_q, PAST, CH, hsh, nat = (
    g[k] for k in ("META", "usable", "kind", "score", "same_q", "PAST", "CH", "hsh", "nat"))

# ---- solution links: every question -> its row on our YouTube Solutions pages
# The CAT-8 pool was built from the SUPER ALPHA paper, but the solution page and the student's result are
# for the REGULAR paper, so CAT-8 numbers, results and bookrefs in past_meta.json do not belong to these
# questions. Checked by text, 2027-01-02:
CAT8_TWIN = {4: 1, 16: 7, 21: 22, 27: 26, 29: 27, 31: 43, 33: 39, 39: 29, 40: 30, 41: 31, 43: 33, 45: 35, 47: 50,
             48: 46, 50: 48, 53: 52, 56: 58, 57: 54, 59: 56, 63: 60, 68: 62}   # same question, Regular-paper number
CAT8_BOOK = {5: "P13L8-L2-3", 9: "~P13L3-L6-3", 18: "P13L6-L5-8", 20: "P13L5-L6-9", 22: "P13SB-pyq-10",   # "~" = similar
             24: "P14L3-sugg-5", 32: "C8SB-pyq-32", 36: "C9L2-L6-1", 38: "C8L1-L6-2", 52: "M12L3-L5-4",
             54: "M12L1-L2-3", 55: "M12L5-sugg-2", 69: "M12SB-L7-1", 72: "M13L4-L5-4", 74: "M12L5-L6-3",
             1: "~P10L3-L2-4", 6: "~CAT8-20261218-25", 10: "~P13L7-L4-3", 11: "~P14L4-L3-2", 12: "~P13L6-L6-7",
             15: "~P14SB-L11-1", 19: "~P13L3-L6-3", 26: "~C9L2-L4-1", 28: "~C9L4-L6-5", 34: "~C9SB-pyq-9",
             35: "~CAT8-20261218-27", 37: "~C8L6-L4-5", 42: "~C9L3-L2-1", 46: "~C9L4-L2-4",
             49: "~CAT8-20261218-45", 51: "~M12L6-L3-1", 62: "~M12L2-L5-1", 66: "~M13L2-L4-10",
             71: "~M12L4-sugg-2", 75: "~M12L3-sugg-3"}
YS = os.path.join(os.path.dirname(MP), "YouTube_Solutions")
ROWS = {}                                            # anchor -> (href, row html)
for f in glob.glob(os.path.join(YS, "**", "*_YouTube_Solutions.html"), recursive=True):
    parts = re.split(r'(?=<span id="q-[^"]+"></span>)', io.open(f, encoding="utf-8").read())
    for i, x in enumerate(parts[1:]):
        a = re.match(r'<span id="(q-[^"]+)"', x).group(1)
        ROWS[a] = ("../YouTube_Solutions/" + os.path.relpath(f, YS).replace(os.sep, "/") + "#" + a,
                   x, re.findall(r'data-st="(\w*)"', parts[i])[-1:])
EXPAGE = {a[2:].split("-")[0]: a[:-2] for a in ROWS if re.match(r"q-(RT|CAT)\d+-.*-1$", a)}   # RT1 -> q-RT1-20260713-1A

def sol(c):
    """(anchor, is_similar) of the solution row for a past code"""
    m = PAST.get(c) or PAST[META[c]["orig"]]
    if m["exam"] != "CAT8": return "%s-%d" % (EXPAGE[m["exam"]], m["q"]), False
    if m["q"] in CAT8_TWIN: return "%s-%d" % (EXPAGE["CAT8"], CAT8_TWIN[m["q"]]), False
    b = CAT8_BOOK.get(m["q"])
    return ("q-" + b.lstrip("~"), b[0] == "~") if b else (None, False)

_st = collections.Counter()
for c, m in PAST.items():                            # CAT-8 result: only what was really marked on the same question
    if m["exam"] != "CAT8":
        live = (ROWS["%s-%d" % (EXPAGE[m["exam"]], m["q"])][2] or [""])[0]
        if live != m["st"]: _st[m["exam"]] += 1      # report only: past_meta should agree with the page overlay
    else:
        m["st"] = (ROWS["%s-%d" % (EXPAGE["CAT8"], CAT8_TWIN[m["q"]])][2] or [""])[0] if m["q"] in CAT8_TWIN else ""

# The Regular CAT-8 paper (the one the student sat): its 47 questions that no set or Super Alpha code prints, as
# <CH>XVCAT8RQ<n>. Text, key and result come from the solution page; wording, figures and every answer were checked
# against PDF pages 12-19 on 2027-01-02. The other 28 are printed as their Super Alpha twins.
REG = [2, 3, 4, 5, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 25, 32, 34, 36, 37, 38, 40, 41, 42, 44, 45, 47, 49,
       51, 53, 57, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75]
SUPS, SUBS = (str.maketrans(a, b) for a, b in (("0123456789+-−n", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻ⁿ"), ("0123456789", "₀₁₂₃₄₅₆₇₈₉")))
def plain(s):
    s = H.unescape(s)
    s = re.sub(r"<sup>([0-9+\-−n]+)</sup>", lambda m: m.group(1).translate(SUPS), s)
    s = re.sub(r"<sub>([0-9.]+)</sub>", lambda m: m.group(1).translate(SUBS), s)
    assert "<su" not in s, s
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip()
EXPAGE["CAT8R"] = EXPAGE["CAT8"]; g["RECENT"]["CAT8R"] = g["RECENT"]["CAT8"]
for n in REG:
    _, x, st = ROWS["%s-%d" % (EXPAGE["CAT8"], n)]
    cell = re.search(r'<td class="q">(.*?)(?:<div class="pyq">|<!--mk-->|</td>)', x, re.S).group(1)
    text, _, opts = cell.partition('<span class="na">')
    text = re.sub(r"\s*\[(?:Figure|Brass)[^\]]*\]", "", plain(text))          # the real figure is printed instead
    opts = plain(opts)
    opts = re.sub(r"\(([A-D])\) (?=\(A\))" if "(A) (A)" in opts else r"\(([A-D])\)(?= )", lambda m: "(%s) " % m.group(1).lower(), opts).replace(")  ", ") ")
    lt, val = re.search(r'<span class="ansval">(?:<span class="lt">(\w)</span>)?(.*?)</span>', x, re.S).groups()
    ch = {18: "P14", 72: "M13"}.get(n) or re.match(r"[PCM]\d+", plain(re.search(r'<td class="bookref">(?:<span.*?</span>)?(.*?)</td>', x, re.S).group(1))).group(0)
    assert not opts or re.search(r"\(a\).*\(b\).*\(c\).*\(d\)", opts), (n, opts)
    assert bool(opts) == bool(lt), n
    c = "%sXVCAT8RQ%d" % (ch, n)
    META[c] = q["META"][c] = {"code": c, "lec": ch + "X", "sec": "CAT8R", "num": n, "stem": (text + " " + opts).strip(),
               "answer": ((lt.lower() + " ") if lt else "") + plain(val), "verified": "ok", "integer": not opts}
    PAST[c] = {"exam": "CAT8R", "q": n, "st": (st or [""])[0], "bookref": "", "pyq": "1" if 'class="pyq"' in x else ""}

# past codes already spent in the 10 sets
used = set(re.findall(r'<span class="code">([^<]+)</span>',
                      io.open(os.path.join(MP, "RT7-Mock-Sets.html"), encoding="utf-8").read()))

# every usable, in-syllabus past-ICAD code not in the sets, best (wrong/blank/recent) first,
# keeping one copy of each question (same ICAD Q appears under several exam codes)
cand = sorted((c for c in META if kind(c) == "past" and usable(c) and c not in used),
              key=lambda c: (-score(c), hsh(c)))
covered = {c for c in used if c in META and kind(c) == "past"}
pack = []
for c in cand:
    # REG was picked by hand, and same_q stops at the first "(A)", so two different match-the-column questions look alike
    if any(same_q(c, x) for x in covered if "CAT8R" not in c + x): continue
    pack.append(c); covered.add(c)

NICE = {"RT1": "RT-1", "RT2": "RT-2", "RT3": "RT-3", "RT4": "RT-4", "RT5": "RT-5", "RT6": "RT-6",
        "CAT3": "CAT-3", "CAT4": "CAT-4", "CAT5": "CAT-5", "CAT6": "CAT-6", "CAT7": "CAT-7", "CAT8": "CAT-8", "CAT8R": "CAT-8"}
def src(c):
    m = PAST.get(c) or PAST.get(META[c].get("orig", ""), {})
    badge = {"w": ' <b class="wrong">✗ wrong</b>', "u": ' <b class="blank">○ blank</b>'}.get(m.get("st"), "")
    paper = " (Super Alpha)" if m.get("exam") == "CAT8" else ""
    return "%s%s Q%s%s" % (NICE.get(m.get("exam"), m.get("exam", "")), paper, m.get("q", "?"), badge)

SUBJ = {"P": "Physics", "C": "Chemistry", "M": "Mathematics"}
CHNAME = {"P1": "Basic Maths Tools-1", "P2": "Basic Maths Tools-2", "P3": "Vectors", "P4": "Motion 1D & 2D",
          "P5": "Force System", "P6": "Newton's Laws", "P7": "Friction", "P8": "Work, Energy & Power",
          "P9": "Collision", "P10": "Circular Motion", "P11": "Centre of Mass", "P12": "Rotational Motion",
          "P13": "Gravitation", "P14": "Elasticity",
          "C1": "States of Matter", "C2": "Atomic Structure", "C3": "Mole Concept & Stoichiometry",
          "C4": "Periodicity", "C5": "Chemical Bonding", "C6": "Thermodynamics", "C7": "Thermochemistry",
          "C8": "Redox Reactions", "C9": "Hydrogen",
          "M1": "Angle Measurement", "M2": "Sets", "M3": "Trigonometric Ratios", "M4": "Functions-I",
          "M5A": "Compound Angles-A", "M5B": "Compound Angles-B", "M5C": "Compound Angles-C",
          "M6": "Functions-II (Inequalities)", "M7": "Exponential & Logarithm", "M8A": "Sequences & Series (AP)",
          "M8B": "Sequences & Series (GP)", "M8C": "Sequences & Series (HP)", "M8D": "AGP & Special Series",
          "M9": "Complex Numbers-I", "M10": "Quadratic Equations", "M11": "Theory of Equations",
          "M12": "Properties of Triangle", "M13": "Cartesian Coordinates"}

by = collections.defaultdict(lambda: collections.defaultdict(list))
for c in pack: by[c[0]][CH(c)].append(c)

EXTRA = """<style>
.lead{font-size:9pt;line-height:1.45;color:#222;margin:0 0 4mm;padding:2.5mm 3mm;background:#f6f6f6;border-left:3px solid #000}
.nav{font-size:8.4pt;margin:0 0 4mm}
.nav a{color:#0645ad;text-decoration:none;margin-right:2.5mm;white-space:nowrap}
.q .src{font-size:7.4pt;color:#555;font-weight:700;white-space:nowrap}
.wrong{color:#b00}.blank{color:#a60}
details.ansd{margin:.8mm 0 0;font-size:8.8pt}
details.ansd summary{cursor:pointer;color:#0645ad;font-size:7.8pt;list-style:none;display:inline-block}
details.ansd summary::-webkit-details-marker{display:none}
details.ansd summary::before{content:"▸ answer"}
details.ansd[open] summary::before{content:"▾ answer"}
details.ansd .a{margin:.6mm 0 0;padding:1mm 2mm;background:#f0f4f0;border-left:2px solid #487048}
a.sol{font-size:7.8pt;color:#0645ad;text-decoration:none;white-space:nowrap}a.sol:hover{text-decoration:underline}a.sol.sim{color:#7a5a00}
.also{font-weight:400}
.flt{position:sticky;top:0;z-index:5;background:#fff;padding:2mm 0;margin:0 0 3mm;border-bottom:1px solid #ccc;font-size:9pt}
.flt button{font:inherit;padding:1mm 3mm;margin:0 1.5mm 1mm 0;border:1px solid #888;border-radius:4mm;background:#fff;color:#222;cursor:pointer}
.flt button[aria-pressed=true]{background:#000;color:#fff;border-color:#000}
h2.ch,h2.sec{scroll-margin-top:14mm}[hidden]{display:none!important}
@media print{.flt{display:none}}
details.ansd{display:inline}details.ansd[open]{display:block}
h2.ch{font-size:11pt;margin:5mm 0 1.5mm;padding:1mm 2mm;background:#000;color:#fff}
h2.ch .cn{font-weight:400;font-size:8.6pt;opacity:.85;margin-left:2mm}
@media print{details.ansd{open:open}details.ansd .a{display:block!important}details.ansd summary::before{content:"answer:"}}
</style>"""

# RT / CAT misses for the filter. A repeated question is kept once, so look at every paper it came in.
# CAT-8 codes are left out of the copy search: their META stem is not the question printed here.
missed = lambda c: PAST[c].get("st") in ("w", "u")
# Copies = same text (same_q) or the checked "Repeat of RT-3 Q5" tags on the solution pages; tags also catch a
# question printed with options in one paper and without in the other. Groups are joined through any shared copy.
BYQ = {(m["exam"], m["q"]): c for c, m in PAST.items() if m["exam"] != "CAT8"}
REP = collections.defaultdict(set)
for (e, n), c in BYQ.items():
    for x, y in re.findall(r"(?<!Near )Repeat of ((?:RT|CAT)-\d+) Q(\d+)", H.unescape(re.sub(r"<[^>]+>", "", ROWS["%s-%d" % (EXPAGE[e], n)][1]))):
        o = BYQ.get((x.replace("-", ""), int(y)))
        if o: REP[c].add(o); REP[o].add(c)
def group(c):
    seen, todo = {c}, [c]
    while todo:
        new = REP[todo.pop()] - seen; seen |= new; todo += new
    return seen | {x for x in BYQ.values() if x in META and same_q(c, x)}
COPIES = {c: sorted((x for x in group(c) if x != c and missed(x)), key=nat) if PAST[c]["exam"] != "CAT8" else [] for c in pack}
def misses(c):
    ex = {PAST[x]["exam"] for x in COPIES[c] + ([c] if missed(c) else [])}
    return [k for k in ("rt", "cat") if any(e.startswith(k.upper()) for e in ex)]
def also(c):
    return "".join(' <span class="also">also missed: %s</span>' % src(x) for x in COPIES[c])

def link(c):
    a, similar = sol(c)
    return ' <a class="sol%s" href="%s" target="_blank" rel="noopener">%s ↗</a>' % (
        " sim" if similar else "", ROWS[a][0], "similar question's solution" if similar else "solution")

nav, body = [], []
for subj in "PCM":
    if not by[subj]: continue
    chs = sorted(by[subj], key=nat)
    nav.append('<span><b>%s:</b> %s</span>' % (SUBJ[subj],
               " ".join('<a href="#%s" target="_blank" rel="noopener">%s</a>' % (ch, ch) for ch in chs)))
    body.append('<h2 class="sec" id="%s">%s</h2>' % (subj, SUBJ[subj]))
    for ch in chs:
        codes = by[subj][ch]
        body.append('<h2 class="ch" id="%s">%s<span class="cn">%s · %d questions</span></h2>'
                    % (ch, ch, CHNAME.get(ch, ""), len(codes)))
        body.append('<div class="qlist">')
        for n, c in enumerate(codes, 1):
            nv = "" if has_choices(c) else ' <span class="tiny">(write the value)</span>'
            body.append('<div class="q%s"><div class="n">%d.</div><div class="b">'
                        '<span class="tag">%s</span> <span class="src">%s</span> %s%s%s'
                        '<details class="ansd"><summary></summary><div class="a">%s</div></details>'
                        '%s</div></div>' % ("".join(" m-" + k for k in misses(c)), n, tag(c), src(c) + also(c), H.escape(stem(c)), nv, figure(c), H.escape(ans(c)), link(c)))
        body.append('</div>')

total = len(pack)
counts = " · ".join("%s %d" % (SUBJ[s], sum(len(v) for v in by[s].values())) for s in "PCM" if by[s])
lead = ("The <b>%d</b> in-syllabus questions from the twelve real ICAD papers (RT-1/2/3/4/5/6, CAT-3…8) that did "
        "<b>not</b> fit the ten RT-7 mock sets. ICAD repeats past questions heavily in every RT (RT-6 repeated 24 "
        "of 75), so working this whole bank is the single highest-value revision before 11 Jan. Within each chapter "
        "the ones you got <b class='wrong'>✗ wrong</b> or left <b class='blank'>○ blank</b> come first, then RT-3 "
        "(ICAD's master pool) and the most recent papers. Each answer was re-derived from the printed page — ICAD's "
        "own keys are ~1-in-14 defective. <b>solution ↗</b> opens the question's own worked solution; the few marked "
        "<b>similar question's solution</b> open the closest one we have. %s." % (total, counts))
top = ('<h1>ICAD RT-7 · Past-ICAD Revision Pack</h1>'
       '<p class="sub">Every in-syllabus question from the twelve real ICAD papers, beyond the 10 mock sets · '
       'exam 11-01-2027</p><div class="lead">%s</div><div class="nav">%s</div>' % (lead, " &nbsp; ".join(nav)))

N = {k: sum(k in misses(c) for c in pack) for k in ("rt", "cat")}
N["both"] = sum(bool(misses(c)) for c in pack)
flt = ('<div class="flt" role="group" aria-label="Show questions">Show: ' + "".join(
       '<button type="button" data-f="%s" aria-pressed="%s">%s (%d)</button>' % (k, "true" if k == "all" else "false", lab, n)
       for k, lab, n in (("all", "All", total), ("rt", "RT misses", N["rt"]), ("cat", "CAT misses", N["cat"]),
                         ("both", "Both: RT + CAT misses", N["both"]))) + '</div>')
JS = """<script>(function(){
var B=[].slice.call(document.querySelectorAll('.flt button')),KEY='rt7pack-filter';
function set(f){
  if(!B.some(function(b){return b.dataset.f===f}))f='all';
  B.forEach(function(b){b.setAttribute('aria-pressed',b.dataset.f===f)});
  var sec={};
  document.querySelectorAll('h2.ch').forEach(function(h){
    var l=h.nextElementSibling,q=l.querySelectorAll('.q'),n=0;
    q.forEach(function(d){var on=f==='all'||(f==='both'?/ m-/.test(d.className):d.classList.contains('m-'+f));d.hidden=!on;if(on)n++});
    h.hidden=l.hidden=!n;sec[h.id[0]]=(sec[h.id[0]]||0)+n;
    var c=h.querySelector('.cn');c.dataset.t=c.dataset.t||c.textContent;
    c.textContent=f==='all'?c.dataset.t:c.dataset.t.replace(/(\\d+ questions)$/,n+' of $1');
    var a=document.querySelector('.nav a[href="#'+h.id+'"]');if(a)a.hidden=!n;
  });
  document.querySelectorAll('h2.sec').forEach(function(h){h.hidden=!sec[h.id]});
  try{localStorage.setItem(KEY,f)}catch(e){}
}
B.forEach(function(b){b.onclick=function(){set(b.dataset.f);scrollTo(0,0)}});
var s='all';try{s=localStorage.getItem(KEY)||s}catch(e){}
set(s);if(location.hash){var t=document.getElementById(location.hash.slice(1));if(t)t.scrollIntoView()}
})();</script>"""
html = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<title>ICAD RT-7 Past-ICAD Pack</title>' + CSS + EXTRA +
        '</head><body><div class="wrap">' + top + flt + "".join(body) + '</div>' + JS + '</body></html>')
out = os.path.join(MP, "RT7-PastICAD-Pack.html")
io.open(out, "w", encoding="utf-8").write(html)

figs = sum(1 for c in pack if os.path.exists(os.path.join(MP, "figures", c + ".png")))
print("WROTE RT7-PastICAD-Pack.html  %.0f KB  · %d questions · %s · %d figures"
      % (os.path.getsize(out) / 1024, total, counts, figs))
# self-check: no code repeats, none already in a set, every code in syllabus
assert len(pack) == len(set(pack)), "duplicate codes"
assert not (set(pack) & used), "pack overlaps the mock sets"
assert all(CH(c) in g["W"][c[0]] and g["W"][c[0]][CH(c)] > 0 for c in pack), "out-of-syllabus code"
print("checks ok: unique, disjoint from sets, all in syllabus")
# every link must land on a real row with a worked solution, and be the same question unless marked similar
_n = lambda s: re.sub(r"[^a-z0-9]", "", H.unescape(re.sub(r"<[^>]+>", "", s)).lower())
simil = []
for c in pack:
    a, similar = sol(c)
    assert a in ROWS and 'class="soln"' in ROWS[a][1], "no solution row for " + c
    if similar: simil.append(c); continue
    x = ROWS[a][1]
    r = re.search(r'<td class="q">(.*?)</td>', x, re.S) or re.search(r'<div class="q">(.*?)</div>', x, re.S)
    s1 = difflib.SequenceMatcher(None, _n(stem(c)), _n(r.group(1)), autojunk=False).ratio()
    if s1 < .5: print("  check wording by eye: %s -> %s (%.2f)" % (c, a, s1))
print("links ok: %d exact, %d similar" % (len(pack) - len(simil), len(simil)))
print("filter: RT misses %(rt)d, CAT misses %(cat)d, either %(both)d" % N, "| in both an RT and a CAT:", N["rt"] + N["cat"] - N["both"])
print("result differs between past_meta and the solution page:", dict(_st) or "none")
for c in pack:                                       # eyeball list: repeats whose other copy was missed
    for x in COPIES[c]: print("  also missed: %-16s %-60.60s | %-16s %.60s" % (c, stem(c), x, stem(x) if x in META else "[no pool text] " + re.sub(r"<[^>]+>|\s+", " ", ROWS["%s-%d" % (EXPAGE[PAST[x]["exam"]], PAST[x]["q"])][1]).strip()))
reg = [c for c in pack if PAST[c]["exam"] == "CAT8R"]
assert len(reg) == len(REG), "a Regular CAT-8 question was dropped as a duplicate"
print("CAT-8 Regular: %d added, %d missed" % (len(reg), sum(map(missed, reg))))
