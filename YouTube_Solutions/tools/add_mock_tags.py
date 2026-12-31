"""Mark real-exam questions that were in our mock papers / repeated from earlier ICAD exams.

Reads tools/mock_tags.json (hand-reviewed) and writes, on every
ExamPapers_YouTube_Solutions page: a CSS block, a legend entry, a summary bar with
exact/near totals + jump links, and badges inside each tagged question cell.
Idempotent: everything it writes sits between <!--mk..--> markers and is replaced on rerun.
Run after any rebuild of an exam page:  python YouTube_Solutions/tools/add_mock_tags.py
"""
import json, re, sys, glob, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "ExamPapers_YouTube_Solutions")
TAGS = json.load(open(os.path.join(ROOT, "tools", "mock_tags.json"), encoding="utf-8"))
HAS_MOCK = {"CAT4", "RT3", "CAT5", "RT4", "CAT6", "RT5", "CAT7", "RT6", "CAT8"}

PAGES = {}
for f in glob.glob(os.path.join(DIR, "*_YouTube_Solutions.html")):
    stem = os.path.basename(f)[:-len("_YouTube_Solutions.html")]
    PAGES[stem.split("-")[0]] = (f, stem)

def nice(e):  # RT4 -> RT-4
    return re.sub(r"(\D+)(\d+)", r"\1-\2", e)

CSS = """/*mk*/
  .mk{display:flex;flex-wrap:wrap;gap:6px;margin-top:7px;font-size:.76rem;font-weight:600}
  .mkp{display:inline-block;padding:2px 10px;border-radius:999px;white-space:nowrap;text-decoration:none}
  .mkp.own{background:rgba(16,185,129,.15);color:#047857}
  .mkp.rep{background:rgba(245,158,11,.17);color:#b45309}
  .mkp.old{background:rgba(14,165,233,.14);color:#0369a1}
  .mkp.near{background:transparent;border:1.5px dashed currentColor}
  a.mkp:hover{text-decoration:underline}
  .mksum{margin:12px 0 6px;padding:10px 14px;border-radius:12px;background:var(--card,rgba(127,127,127,.06));border:1px solid rgba(127,127,127,.18);font-size:.86rem;line-height:1.7}
  .mksum b.t{font-size:.92rem}
  .mksum .qs a{margin-right:6px;text-decoration:none}
  .mksum .qs a.n{opacity:.7;border-bottom:1px dashed currentColor}
  @media (prefers-color-scheme: dark){ .mkp.own{background:rgba(52,211,153,.16);color:#6ee7b7} .mkp.rep{background:rgba(251,191,36,.16);color:#fcd34d} .mkp.old{background:rgba(56,189,248,.16);color:#7dd3fc} .mkp.near{background:transparent} }
/*/mk*/"""

LABEL = {"own": "&#127919;", "oldexam": "&#128257;", "oldmock": "&#128450;"}

def pills(exam, items):
    out = []
    for d in items:
        near = d["kind"] == "N"
        cls = {"own": "own", "oldexam": "rep", "oldmock": "old"}[d["rel"]] + (" near" if near else "")
        if d["rel"] == "oldexam":
            f, stem = PAGES[d["exam"]]
            txt = f'{LABEL["oldexam"]} {"Near repeat" if near else "Repeat"} of {nice(d["exam"])} Q{d["q"]}'
            tip = "same setup, numbers or ask changed" if near else "same question in an earlier ICAD exam"
            out.append(f'<a class="mkp {cls}" href="{stem}_YouTube_Solutions.html#q-{stem}-{d["q"]}" target="_blank" rel="noopener" title="{tip}">{txt}</a>')
        else:
            where = ", ".join(d["at"][:3])
            who = "our" if d["rel"] == "own" else "our earlier"
            txt = f'{LABEL[d["rel"]]} {"Near" if near else "In"} {who} {nice(d["exam"])} mock &middot; {where}'
            tip = f'{d["code"]}' + (" &middot; same setup, numbers or ask changed" if near else " &middot; same question")
            out.append(f'<span class="mkp {cls}" title="{tip}">{txt}</span>')
    return '<!--mk--><div class="mk">' + "".join(out) + "</div><!--/mk-->"

def bucket(tags, rels):
    """question -> 'E' or 'N' for the given relation set"""
    out = {}
    for q, L in tags.items():
        ks = {d["kind"] for d in L if d["rel"] in rels}
        if ks: out[int(q)] = "E" if "E" in ks else "N"
    return out

def qlinks(stem, b):
    return " ".join(f'<a class="{"n" if k == "N" else ""}" href="#q-{stem}-{q}" target="_blank" rel="noopener" title="{"near" if k == "N" else "exact"}">Q{q}</a>'
                    for q, k in sorted(b.items()))

def line(icon, title, b, stem, extra=""):
    e = sum(v == "E" for v in b.values()); n = len(b) - e
    tot = f"<b>{e}</b> exact + <b>{n}</b> near = <b>{e + n}</b>" if b else "<b>0</b>"
    qs = f' <span class="qs">{qlinks(stem, b)}</span>' if b else ""
    return f"<div>{icon} {title}: {tot}{extra}{qs}</div>"

def summary(exam, stem, tags):
    own, rep, old = bucket(tags, {"own"}), bucket(tags, {"oldexam"}), bucket(tags, {"oldmock"})
    anym = bucket(tags, {"own", "oldmock"})
    rows = [f'<b class="t">Where these 75 questions came from</b> <span style="color:var(--muted)">(hand-checked; dashed link = near: same setup, numbers or ask changed)</span>']
    if exam in HAS_MOCK:
        rows.append(line(LABEL["own"], f"In our {nice(exam)} mock papers", own, stem))
    else:
        rows.append(f'<div>{LABEL["own"]} In our {nice(exam)} mock papers: <span style="color:var(--muted)">no mock sets were made for this exam</span></div>')
    rows.append(line(LABEL["oldexam"], "Repeated from an earlier ICAD exam", rep, stem))
    rows.append(line(LABEL["oldmock"], "In the mock papers of an earlier exam", old, stem))
    rows.append(line("&#9989;", "Practised in <i>any</i> of our mocks before this exam", anym, stem))
    return '<!--mksum--><div class="mksum">' + "".join(rows) + "</div><!--/mksum-->"

LEGEND = ('<!--mkleg--><span class="mk" style="margin:0;display:contents"><span class="mkp own">&#127919; our mock</span>'
          '<span class="mkp rep">&#128257; earlier ICAD exam</span><span class="mkp old">&#128450; earlier exam&rsquo;s mock</span></span>'
          '<span style="color:var(--muted);font-size:.82rem">where the question was seen before (dashed = near)</span><!--/mkleg-->')

def strip(s):
    s = re.sub(r"/\*mk\*/.*?/\*/mk\*/\n?", "", s, flags=re.S)
    s = re.sub(r"<!--mksum-->.*?<!--/mksum-->\n*", "", s, flags=re.S)
    for m in ("mk", "mkleg"):
        s = re.sub(rf"<!--{m}-->.*?<!--/{m}-->", "", s, flags=re.S)
    return s

def run():
  for exam, (f, stem) in sorted(PAGES.items()):
    s = strip(open(f, encoding="utf-8").read())
    tags = TAGS.get(exam, {})
    s = s.replace("</style>", CSS + "\n</style>", 1)
    s = s.replace("<!--/pyqleg-->", "<!--/pyqleg-->" + LEGEND, 1)
    i = s.index("<h2>")
    s = s[:i] + summary(exam, stem, tags) + "\n\n" + s[i:]
    done = 0
    for q, items in tags.items():
        if q.startswith("_"): continue
        pat = re.compile(rf'(<span id="q-{re.escape(stem)}-{q}"></span>.*?<td class="q">.*?)(</td><td class="topic">)', re.S)
        s, k = pat.subn(lambda m: m.group(1) + pills(exam, items) + m.group(2), s, count=1)
        assert k == 1, (exam, q)
        done += 1
    open(f, "w", encoding="utf-8", newline="").write(s)
    print(f"{exam:5} tagged {done:2} rows")

if __name__ == "__main__":
  if "--test" not in sys.argv:
    run()
  else:
    for exam, (f, stem) in PAGES.items():
        s = open(f, encoding="utf-8").read()
        assert s.count("/*mk*/") == 1 and s.count("<!--mksum-->") == 1 and s.count("<!--mkleg-->") == 1, exam
        assert not [x for x in re.findall(r"<a\b[^>]*>", s) if "href=" in x and "_blank" not in x], exam + " link without new tab"
        assert s.count('<div class="mk">') == len([q for q in TAGS.get(exam, {}) if not q.startswith("_")]), exam
    print("test ok")
