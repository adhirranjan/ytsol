"""Generate MockPapers/MockPapers_Index.html by scanning the folder.

    python build_index.py

Reads what is actually on disk rather than a hardcoded list, so re-running it picks up newly
completed sets. A set counts as ready-to-sit when its question paper carries at least one figure
and every MCQ prints its options; otherwise it is listed as still needing the figure/options pass.
"""
import glob, io, json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Ask the paper builder itself which questions print choices, rather than re-deriving it here -
# this file guessed from the rendered HTML and got five questions wrong: the two whose options ARE
# the cropped figure, and three numerical items whose answer merely starts with "a = ...".
_BQ = os.path.join(MP, "tools", "build_questions.py")
# everything above the render step: META, SETS, stem(), has_choices(), repartition()
_SRC = io.open(_BQ, encoding="utf-8").read().split(chr(10) + "paper = (")[0]

def _builder(exam, n):
    g = {"__file__": _BQ}
    sys.argv = ["build_questions", exam, str(n)]
    exec(compile(_SRC, _BQ, "exec"), g)
    return g

def set_state(exam, n):
    """(questions_file, key_file, figures, part-A questions with no printed choices), or None"""
    stem = "%s-%s" % (exam, n if isinstance(n, str) else "Set%d" % n)   # n = 3 or "Final-A"
    q = os.path.join(MP, stem + "-Questions.html")
    if not os.path.exists(q): return None
    k = stem + "-Key.html"
    figs = io.open(q, encoding="utf-8").read().count('class="fig"')
    g = _builder(exam, n)
    noopt = len(g["missing_options"]())
    return (os.path.basename(q), k if os.path.exists(os.path.join(MP, k)) else None, figs, noopt)

EXAMS = [
    ("RT-7",  "RT7",  "11-01-2027", "next",    "RT7-Mock-Sets.html",
     [("RT7-PastICAD-Pack.html", "Past-ICAD revision pack - every in-syllabus question from the twelve real "
                                 "ICAD papers that isn't in the 10 sets (622 Q, the ones you got wrong or "
                                 "left blank first), each with its re-derived answer"),
      ("RT7-Final-A.html", "Final Set A - your top-priority wrong/blank questions from Sets 1-10"),
      ("RT7-Final-B.html", "Final Set B - the next tier of misses plus Final-A's, no repeats of A")]),
    ("RT-6",  "RT6",  "14-12-2026", "past",    "RT6-Mock-Sets.html",
     [("RT6-Final-A.html", "Final Set A - your top-priority wrong/blank questions from Sets 1-10"),
      ("RT6-Final-B.html", "Final Set B - the next tier of misses plus Final-A's, no repeats of A")]),
    ("CAT-8", "CAT8", "28-12-2026", "past",    "CAT8-Mock-Sets.html",
     [("CAT8-Strategy.html", "Strategy - what the 8 mocks show, the plan for the last day and for the exam"),
      ("CAT8-Top60-Must-Check.html", "Top 60 must-check - the 20 mistakes per subject that keep coming back in Sets 1-8"),
      ("CAT8-Final-A.html", "Final Set A - your top-priority wrong/blank questions from Sets 1-8"),
      ("CAT8-Final-B.html", "Final Set B - the next tier of misses plus Final-A's, no repeats of A")]),
    ("CAT-7", "CAT7", "30-11-2026", "past",    "CAT7-Mock-Sets.html",
     [("CAT7-Final-A.html", "Final Set A - your top-priority wrong/blank questions from Sets 1-8"),
      ("CAT7-Final-B.html", "Final Set B - the next tier of misses plus Final-A's, no repeats of A")]),
    ("RT-5",  "RT5",  "16-11-2026", "past", "RT5-Mock-Sets.html",
     [("RT5-Final-A.html", "Final Set A - your top-priority wrong/blank questions from Sets 1-10"),
      ("RT5-Final-B.html", "Final Set B - the next tier of misses plus Final-A's, no repeats of A")]),
    ("CAT-6", "CAT6", "26-10-2026", "past",    "CAT6-Mock-Sets.html",
     [("CAT6-Final-A.html", "Final Set A - your top-priority wrong/blank questions from Sets 1-6"),
      ("CAT6-Final-B.html", "Final Set B - the next tier of misses plus Final-A's, no repeats of A")]),
    ("RT-4",  "RT4",  "12-10-2026", "past",    "RT4-Mock-Sets.html",
     [("RT4-Final-A.html", "Final Set A - your top-priority wrong/blank questions from Sets 1-9"),
      ("RT4-Final-B.html", "Final Set B - the next tier of misses plus Set 10's, no repeats of A")]),
    ("CAT-5", "CAT5", "28-09-2026", "past",    "CAT5-Mock-Sets.html", []),
    ("RT-3",  "RT3",  "21-09-2026", "past",    "RT3-Mock-Sets.html",
     [("RT3-Final-Set.html", "Final Set - one last paper built from the wrong/blank questions of "
                             "Sets 1-8 plus Sets 9-10")]),
    ("CAT-4", "CAT4", "31-08-2026", "past",    "CAT4-Mock-Sets.html", []),
]

CSS = open(os.path.join(MP, "CAT4-Mock-Sets.html"), encoding="utf-8", errors="replace").read()
CSS = CSS[CSS.find("<style>"):CSS.find("</style>")] + """
 .exam{border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin:16px 0;background:var(--card)}
 .exam h2{margin:0;font-size:1.2rem;display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
 .when{font-size:.82rem;color:var(--mut);font-weight:400}
 .badge{font-size:.68rem;font-weight:700;border-radius:20px;padding:2px 9px;letter-spacing:.03em}
 .badge.now{background:var(--accent);color:#fff}
 .badge.past{background:var(--line);color:var(--mut)}
 .master{margin:8px 0 2px;font-size:.9rem}
 table{width:100%;border-collapse:collapse;margin-top:8px;font-size:.87rem}
 th{text-align:left;font-size:.72rem;text-transform:uppercase;letter-spacing:.04em;color:var(--mut);
    border-bottom:1px solid var(--line);padding:4px 6px}
 td{padding:4px 6px;border-bottom:1px solid var(--line)}
 td.n{width:3.2em;color:var(--mut);font-variant-numeric:tabular-nums}
 .ready{color:var(--code);font-weight:600}
 .pending{color:var(--warn)}
 .meta{font-size:.76rem;color:var(--mut)}
 a{color:var(--accent)}
</style>"""

body = []
for name, pre, date, when, master, extras in EXAMS:
    if not os.path.exists(os.path.join(MP, master)): continue
    rows = []
    for n in list(range(1, 11)) + ["Final-A", "Final-B"]:
        st = set_state(pre, n)
        if not st: continue
        q, k, figs, noopt = st
        ready = figs > 0 and noopt == 0
        rows.append('<tr><td class="n">%s</td><td><a href="%s" target="_blank" rel="noopener">Question paper</a></td>'
                    '<td>%s</td><td class="%s">%s</td><td class="meta">%s</td></tr>'
                    % (n if isinstance(n, int) else n.replace("Final-", "Final "), q, '<a href="%s" target="_blank" rel="noopener">Key</a>' % k if k else "&#8212;",
                       "ready" if ready else "pending",
                       "ready to sit" if ready else "needs figures / options",
                       "%d figures" % figs if figs else ""))
    body.append('<div class="exam"><h2>%s <span class="when">exam %s</span>'
                '<span class="badge %s">%s</span></h2>'
                '<p class="master">Master sheet: <a href="%s" target="_blank" rel="noopener">%s</a> '
                '<span class="meta">&#8212; all sets as book-code grids with a collapsible key</span></p>%s%s</div>'
                % (name, date, "past" if when == "past" else "now", when, master, master,
                   "".join('<p class="master"><a href="%s" target="_blank" rel="noopener">%s</a> <span class="meta">&#8212; %s</span></p>'
                           % (f, f, d) for f, d in extras if os.path.exists(os.path.join(MP, f))),
                   ('<table><tr><th>Set</th><th>Paper</th><th>Key</th><th>State</th><th></th></tr>%s</table>'
                    % "".join(rows)) if rows else ""))

# homework-assignment mocks (Assignments/tools/build_<ch>_mock.py): one row per chapter, found by name
asg = []
for q in sorted(glob.glob(os.path.join(MP, "*-Assignment-Mock-Questions.html"))):
    qn = os.path.basename(q); kn = qn.replace("-Questions.html", "-Key.html"); chap = qn.split("-")[0]
    nq = io.open(q, encoding="utf-8").read().count('<div class="q">')
    asg.append('<tr><td class="n">%s</td><td><a href="%s" target="_blank" rel="noopener">Question paper</a></td><td>%s</td>'
               '<td class="meta">%d Q &#183; worked solutions: <a href="../Assignments/%s_Assignment.html" target="_blank" rel="noopener">%s_Assignment.html</a></td></tr>'
               % (chap, qn, '<a href="%s" target="_blank" rel="noopener">Key</a>' % kn if os.path.exists(os.path.join(MP, kn)) else "&#8212;",
                  nq, chap, chap))
if asg:
    body.append('<div class="exam"><h2>Assignment mocks</h2>'
                '<p class="master"><span class="meta">Every question from a homework assignment list, as one paper: '
                'Part A single correct (+4 / &#8722;1), Part B numerical (+4 / 0), Part C proofs (5 marks each)</span></p>'
                '<table><tr><th>Chapter</th><th>Paper</th><th>Key</th><th></th></tr>%s</table></div>' % "".join(asg))

ch = os.path.join(MP, "ChapterPapers", "Chapter_Index.html")
if os.path.exists(ch):
    nch = len(set(os.path.basename(p).split("-")[0]
                  for p in glob.glob(os.path.join(MP, "ChapterPapers", "*-Coverage.html"))))
    body.append('<div class="exam"><h2>Chapter drills</h2>'
                '<p class="master"><a href="ChapterPapers/Chapter_Index.html" target="_blank" rel="noopener">Chapter_Index.html</a> '
                '<span class="meta">&#8212; %d chapters, each as Coverage (every lecture at every '
                'level) and Mock (that chapter\'s mock-paper picks)</span></p></div>' % nch)

html = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<base target="_blank">'   # every link opens in a new tab (page has no in-page anchors)
        '<title>ICAD Mock Papers</title>' + CSS +
        '</head><body><div class="wrap"><header id="top"><h1>ICAD Mock Papers</h1>'
        '<p>75 Q per set &#183; 25 Physics &#183; 25 Chemistry &#183; 25 Mathematics &#183; '
        'Part A 20 MCQ + Part B 5 numerical &#183; 300 marks &#183; 3 hours &#183; +4 / &#8722;1</p>'
        '</header><div class="legend">A question paper is <b class="ready">ready to sit</b> once it '
        'carries the book\'s figures and every MCQ prints its options. The others are readable but '
        'not yet complete. Answer keys are separate files so they need not be printed.</div>'
        + "".join(body) + '</div></body></html>')

out = os.path.join(MP, "MockPapers_Index.html")
open(out, "w", encoding="utf-8").write(html)
print("WROTE %s (%.0f KB)" % (os.path.basename(out), os.path.getsize(out) / 1024))
for name, pre, date, when, master, _ in EXAMS:
    sts = [set_state(pre, n) for n in range(1, 11)]
    have = [s for s in sts if s]
    if have:
        print("  %-6s %d sets, %d ready to sit" % (name, len(have),
              sum(1 for s in have if s[2] > 0 and s[3] == 0)))
