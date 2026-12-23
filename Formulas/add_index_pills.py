"""Give every Notes/Notes_Index.html card a "🧮 Formulas ↗" pill when Formulas/<CODE>_Formula_Tricks.html exists.

Idempotent: cards that already have a pill are left alone. Run after build_formula_tricks.py.
"""
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = Path(__file__).resolve().parent
INDEX = HERE.parent / "Notes" / "Notes_Index.html"

have = {p.name.split("_")[0] for p in HERE.glob("*_Formula_Tricks.html")}
s = INDEX.read_text(encoding="utf-8")

CARD = re.compile(r'(<div class="card (?:chem|math|phy)"><a class="cardlink" href="([A-Z]+\d+[A-Z]?)_Notes\.html"[^>]*>.*?</a><span class="qn">.*?</span>)(.*?)</div>')
added = []


def rep(m):
    head, code, tail = m.groups()
    if code not in have or 'class="fx"' in tail:
        return m.group(0)
    added.append(code)
    pill = (f' <a class="fx" href="../Formulas/{code}_Formula_Tricks.html" target="_blank" rel="noopener" '
            f'title="Formula &amp; tricks sheet (new tab)">🧮 Formulas ↗</a>')
    return head + tail + pill + "</div>"


s = CARD.sub(rep, s)
s = re.sub(r"Chapters with a <b>🧮 Formulas ↗</b> pill have their own one-page formula &amp; tricks sheet\.",
           "Every chapter with a <b>🧮 Formulas ↗</b> pill has its own formula &amp; tricks sheet (opens in a new tab).", s)
INDEX.write_text(s, encoding="utf-8")
print(f"pills added: {len(added)} {added}")
print(f"cards with pills now: {s.count('class=\"fx\"')} / formula pages: {len(have)}")
