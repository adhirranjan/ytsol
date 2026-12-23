"""Build Assignments/M12_Assignment.html in YouTube-Solutions format by lifting the
assigned rows (question row + solnrow) verbatim from the M12 lecture pages."""
import re, shutil, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"e:/Adhir/AdWinUser/Desktop/icad-dps/ICAD/BooksScanned")
YT = ROOT / "YouTube_Solutions/MathV2_YouTube_Solutions/M12_YouTube_Solutions"
OUT = ROOT / "Assignments/M12_Assignment.html"
BAK = Path(__file__).with_name("M12_Assignment_plain_backup.html")  # written only when replacing a non-YT page

LECT = {1: "Sine Rule, Triangle Basics &amp; Nature of a Triangle",
        2: "Cosine Rule, Projection Rule &amp; Solution of Triangles",
        5: "Half-Angle Formulas &amp; Heron&rsquo;s Formula",
        6: "Circum-radius, In-radius &amp; Ex-radii",
        7: "Regular Polygons, Cyclic Quadrilaterals &amp; Exradii Identities"}
SECNAME = {"sugg": "SUGGESTED PROBLEMS", "L4": "LEVEL-4", "L5": "LEVEL-5", "L6": "LEVEL-6"}
# (lecture, section, book pages, question numbers)
PLAN = [
    (1, "sugg", "p303", [3, 5, 7]),
    (1, "L4", "p304", [4, 5, 10]),
    (1, "L5", "pp304&ndash;305", [4, 5, 8, 9]),
    (2, "sugg", "p310", [4, 5, 6, 7]),
    (2, "L4", "p310", [1, 4, 5, 7, 8]),
    (2, "L5", "p311", [1, 4, 5, 6]),
    (2, "L6", "p311", [2, 3, 6, 7]),
    (5, "sugg", "p332", [6, 7, 11, 12]),
    (5, "L5", "p333", [1, 2, 3]),
    (6, "sugg", "p347", [10, 11]),
    (6, "L5", "pp348&ndash;349", [6, 8, 9, 10]),
    (7, "sugg", "p354", [10, 11, 12]),
]

pages = {n: (YT / f"M12L{n}_YouTube_Solutions.html").read_text(encoding="utf-8") for n in LECT}
NEXT_ROW = re.compile(r'<tr(?! class="solnrow")[\s>]|</tbody>')

def lift(n, sec, q):
    t = pages[n]
    aid = f'<span id="q-M12L{n}-{sec}-{q}"></span>'
    i = t.find(aid)
    assert i > 0 and t.count(aid) == 1, aid
    start = t.rfind("<tr", 0, i)
    s = t.find('<tr class="solnrow">', i)
    assert s > 0, f"no solnrow for {aid}"
    end = NEXT_ROW.search(t, s + 5).start()
    return t[start:end].rstrip() + "\n"

tpl = pages[1]
head = tpl[: tpl.index("<body>")]
tail = tpl[tpl.index("<footer>"):]
tail = tail[tail.index("</footer>") + len("</footer>"):]          # all scripts after the footer
thead = '<thead><tr><th>#</th><th>Question</th><th>YouTube</th><th class="ans-h">Answer</th></tr></thead>'

head = re.sub(r"<title>.*?</title>",
              "<title>M12 Assignment &middot; Sine/Cosine Rule &amp; Properties of Triangle &mdash; YouTube Solutions</title>",
              head, flags=re.S)

sections, nav, total, pyq = [], [], 0, 0
for k, (n, sec, pg, qs) in enumerate(PLAN):
    rows = "".join(lift(n, sec, q) for q in qs)
    total += len(qs)
    pyq += rows.count('class="pyq"')
    label = f"L{n} &middot; {SECNAME[sec]}"
    nav.append(f'<a href="#sec{k}" target="_blank" rel="noopener">{label}</a>')
    lec_h = (f'<h2 class="sec" style="margin-top:34px">LECTURE {n} &mdash; {LECT[n]}</h2>\n'
             if k == 0 or PLAN[k - 1][0] != n else "")
    sections.append(
        f'<section id="sec{k}">\n{lec_h}<h2 class="sec">{label} <span class="seccount">{len(qs)} Q &middot; {pg}</span></h2>\n'
        f'<div class="tablecard"><div class="scroll"><table>\n{thead}\n<tbody>\n{rows}</tbody>\n</table></div></div>\n</section>\n')

header = f"""<body>
<header>
<h1>M12 &middot; Assignment &mdash; Sine/Cosine Rule &amp; Properties of Triangle (book pp. 303&ndash;354)</h1>
<p>{total} assigned questions from L1, L2, L5, L6, L7 &middot; every row carries a full step-by-step worked solution &middot; pages 303 SP 3,5,7 &middot; 304 L4 4,5,10 &middot; L5 4,5,8,9 &middot; 310 SP 4&ndash;7 &middot; L4 1,4,5,7,8 &middot; L5 1,4,5,6 &middot; L6 2,3,6,7 &middot; 332 SP 6,7,11,12 &middot; 333 L5 1,2,3 &middot; 347 SP 10,11 &middot; 348 L5 6,8,9,10 &middot; 354 SP 10,11,12</p>
<div class="legend"><span><span class="dot exact"></span> Exact match &mdash; solves the same question</span>
<span><span class="dot similar"></span> Similar &mdash; closest concept / technique</span><span class="pyqleg" style="display:contents"><span class="pyqlegend">📝 JEE paper — real JEE question, with ExamGoal&rsquo;s worked solution &middot; <b>{pyq}</b> on this page</span></span><!--/pyqleg--></div>
<div class="controls"><button class="ansbtn" id="ansBtn" type="button">&#128273; Show Answers</button>
<span class="hint">Answers (letter <b>+</b> the printed option text/value, from the ICAD M-V2 Answer Key) are hidden by default &mdash; click to reveal all, or click any single blurred answer to reveal just that one. &#9888; marks an answer-key entry that does not reconcile with the working &mdash; hover it.</span></div>
</header>
<nav>
{chr(10).join(nav)}
</nav>
<div class="wrap">
"""
footer = """</div>
<footer>
  Source: <strong>MathV2/M12</strong> lecture PDFs L1, L2, L5, L6, L7 &mdash; M-12: Sine and Cosine Formula and their Applications and Properties of Triangle (book pages 303&ndash;354). M-13 has no assigned pages here (its book numbering restarts at 1 in MathV3).<br/>
  Rows are lifted unchanged from <strong>M12L1, M12L2, M12L5, M12L6, M12L7_YouTube_Solutions.html</strong>; answers keyed to the <strong>ICAD M-V2 Answer Key</strong> and independently re-worked; &#9888; marks the entries that do not reconcile.<br/>
  YouTube links point to the closest available explanation of each question or its core concept &mdash; every video ID was verified live (via the YouTube oEmbed endpoint) before publishing.
</footer>"""

if OUT.exists() and "ansBtn" not in OUT.read_text(encoding="utf-8"):
    shutil.copy2(OUT, BAK)
OUT.write_text(head + header + "".join(sections) + footer + tail, encoding="utf-8")
print("wrote", OUT, "rows", total, "pyq", pyq)
