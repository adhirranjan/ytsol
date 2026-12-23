"""M12 assignment mock paper: all 43 assigned questions as a printable paper + separate key.
Stems/answers come from Assignments/M12_Assignment.html (rows lifted from the M12 YouTube pages);
CSS is read from MockPapers/tools/build_questions.py so it stays the house print style."""
import re, html, random, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(r"e:/Adhir/AdWinUser/Desktop/icad-dps/ICAD/BooksScanned")
SRC = ROOT / "Assignments/M12_Assignment.html"
MP = ROOT / "MockPapers"
CSS = re.search(r'CSS = """(.*?)"""', (MP / "tools/build_questions.py").read_text(encoding="utf-8"), re.S).group(1)
CSS += "<style>.qlist.one{column-count:1}.space{height:30mm}.cnote{font-size:9pt;margin:2mm 0;text-align:center;font-style:italic}a{color:#000}</style>"

PAGE = {"M12L1-sugg": "p303", "M12L1-L4": "p304", "M12L1-L5": "pp304-305", "M12L2-sugg": "p310",
        "M12L2-L4": "p310", "M12L2-L5": "p311", "M12L2-L6": "p311", "M12L5-sugg": "p332",
        "M12L5-L5": "p333", "M12L6-sugg": "p347", "M12L6-L5": "pp348-349", "M12L7-sugg": "p354"}

t = SRC.read_text(encoding="utf-8")
Q = []
for m in re.finditer(r'<span id="q-(M12L\d)-(\w+)-(\d+)"></span>.*?<div class="q">(.*?)</div>.*?<td class="ans[^"]*">(.*?)</td>', t, re.S):
    lec, sec, num, stem, a = m.groups()
    stem = re.sub(r"\s*\(Level-\d+\)", "", stem).strip()
    flag = re.search(r'class="warn" title="([^"]*)"', a)
    a = re.sub(r'<span class="warn".*?</span>', "", a)
    a = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", a))).strip()
    a = re.sub(r"^([a-d]) ", r"(\1) ", a)
    proof = bool(re.search(r"\bprov|\bshow that", stem, re.I))
    part = "A" if "(a)" in stem else ("C" if proof else "B")
    tag = f"{lec[3:]}&middot;{'SP' if sec == 'sugg' else sec.replace('L', 'Lv')}&middot;Q{num}"
    Q.append(dict(id=f"q-{lec}-{sec}-{num}", stem=stem, ans=a, part=part, tag=tag,
                  page=PAGE[f"{lec}-{sec}"], flag=html.unescape(flag.group(1)) if flag else ""))
assert len(Q) == 43, len(Q)

rng = random.Random(1214)                     # fixed seed: same paper on every rebuild
parts = {p: [q for q in Q if q["part"] == p] for p in "ABC"}
for p in parts.values(): rng.shuffle(p)
order = parts["A"] + parts["B"] + parts["C"]
for i, q in enumerate(order, 1): q["n"] = i
nA, nB, nC = (len(parts[p]) for p in "ABC")
MARKS = 4 * nA + 4 * nB + 5 * nC
TITLE = "ICAD M-12 &#183; Assignment Mock"
INFO = (f"43 Q &#183; {MARKS} marks &#183; 2 h 30 min &#183; Part A +4 / &#8722;1 &#183; "
        f"Part B +4 / 0 &#183; Part C 5 marks each")
HEADS = {"A": f"Part A &#183; Q1&#8211;{nA} &#183; single correct &#183; +4 / &#8722;1",
         "B": f"Part B &#183; Q{nA+1}&#8211;{nA+nB} &#183; numerical value &#183; +4 / 0",
         "C": f"Part C &#183; Q{nA+nB+1}&#8211;43 &#183; subjective (prove / show) &#183; 5 marks each"}

def col(title, qs, kind):
    rows = [f'<div class="col"><h4>{title}</h4>']
    for q in qs:
        cell = "".join(f'<span class="bub">{L}</span>' for L in "abcd") if kind == "A" else '<span class="box"></span>'
        rows.append(f'<div class="row"><b>{q["n"]}</b>{cell}</div>')
    return "".join(rows) + "</div>"

half = (nA + 1) // 2
sheet = (f'<div class="sheet"><h1>{TITLE} &#8212; Answer Sheet</h1><p class="sub">{INFO}</p>'
         '<div class="ident">Name <span></span> Roll No <span></span> Date <span></span></div>'
         f'<div class="grid3">{col("Part A", parts["A"][:half], "A")}{col("Part A", parts["A"][half:], "A")}'
         f'{col("Part B &#183; write the value", parts["B"], "B")}</div>'
         f'<p class="cnote">Part C (Q{nA+nB+1}&#8211;43): write full proofs on separate sheets, question number in the margin.</p>'
         '<p class="nvt">Bubbles &#8212; single correct &#183; Box &#8212; write the value</p></div>')

body = []
for p in "ABC":
    body.append(f'<h3 class="part">{HEADS[p]}</h3><div class="qlist{" one" if p == "C" else ""}">')
    for q in parts[p]:
        body.append(f'<div class="q"><div class="n">{q["n"]}.</div><div class="b"><span class="tag">{q["tag"]}</span> {q["stem"]}</div></div>')
    body.append("</div>")

paper = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{TITLE}</title>{CSS}</head>'
         f'<body><div class="wrap">{sheet}<h1>{TITLE}</h1>'
         f'<p class="sub">M-12 Sine &amp; Cosine Rule, Properties of Triangle &#183; book pp. 303&#8211;354 &#183; {INFO}</p>'
         + "".join(body) + "</div></body></html>")

key = []
for p in "ABC":
    key.append(f'<div class="col"><h4>Part {p}</h4>')
    for q in parts[p]:
        warn = f' <span title="{html.escape(q["flag"])}">&#9888;</span>' if q["flag"] else ""
        key.append(f'<div class="row"><b>{q["n"]}</b> <a href="../Assignments/M12_Assignment.html#{q["id"]}" target="_blank">'
                   f'{html.escape(q["ans"])}</a>{warn} <span class="tiny">{q["tag"]} &#183; {q["page"]}</span></div>')
    key.append("</div>")
flags = "".join(f'<p class="sub">&#9888; Q{q["n"]}: {html.escape(q["flag"])}</p>' for q in order if q["flag"])
keyhtml = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{TITLE} Key</title>{CSS}</head>'
           f'<body><div class="wrap"><h1>{TITLE} &#8212; Answer Key</h1>'
           '<p class="sub">Book key, every answer re-worked independently &#183; click an answer for its full worked solution &#183; '
           f'Part C: marks for a complete, correct proof</p>{flags}<div class="grid3 keyrow">{"".join(key)}</div></div></body></html>')

for name, doc in (("M12-Assignment-Mock-Questions.html", paper), ("M12-Assignment-Mock-Key.html", keyhtml)):
    (MP / name).write_text(doc, encoding="utf-8")
    print("WROTE", name, round(len(doc.encode()) / 1024), "KB")
print(f"Part A {nA} · Part B {nB} · Part C {nC} · marks {MARKS}")
print("B:", [(q["n"], q["tag"], q["ans"]) for q in parts["B"]])
