"""Build per-chapter Formula & Tricks pages.

Content: src/<CODE>.html, an HTML fragment whose FIRST line is
    <!--meta title="Chapter name" lect="L-1 to L-8 + Strong Box"-->
It may contain <!--PAGE--> to start a new A4 page.
Output: <CODE>_Formula_Tricks.html in this folder (same notebook look as MockPapers/*-Formula-Tricks.html).
Usage: python build_formula_tricks.py [CODE ...]   (no args = every src/*.html)
After adding a chapter, give its card in Notes/Notes_Index.html a "🧮 Formulas ↗" pill.
"""
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = Path(__file__).resolve().parent
META = re.compile(r'^<!--meta title="([^"]+)" lect="([^"]+)"-->\s*')

CSS = """@page{size:A4;margin:0}
*{box-sizing:border-box}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;background:#e9e6dc;font-family:"Comic Sans MS","Comic Relief","Comic Neue",cursive;color:#1f2a44;font-size:8.15pt;line-height:1.3}
.page{width:210mm;height:297mm;margin:0 auto 6mm;padding:8mm 8mm 7mm 15mm;position:relative;overflow:hidden;page-break-after:always;break-after:page;
  background:linear-gradient(90deg,transparent 10.5mm,#f2a0a0 10.5mm,#f2a0a0 10.9mm,transparent 10.9mm),
  repeating-linear-gradient(180deg,#fffdf5 0,#fffdf5 5.6mm,#d5dcea 5.6mm,#d5dcea 5.8mm);background-color:#fffdf5}
.page:last-child{page-break-after:auto;break-after:auto}
@media print{body{background:none}.page{margin:0}.noprint{display:none}}
.top{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1.6px solid #d9473b;padding-bottom:1mm;margin-bottom:2mm}
.top{gap:3mm}
.top h1{margin:0;font-size:14.5pt;color:#d9473b;letter-spacing:.2px;white-space:nowrap}
.top span{font-size:7.3pt;color:#444;text-align:right;white-space:nowrap}
.top a{color:#3a5aa8}
.cols{column-count:2;column-gap:6mm;column-fill:auto;height:272mm}
h2{margin:1.6mm 0 1mm;font-size:11.5pt;color:#d9473b;text-decoration:underline wavy #f0a0a0;text-underline-offset:3px;break-after:avoid}
h3{margin:1.2mm 0 .5mm;font-size:9pt;color:#1d7a3a;break-after:avoid}
h3 b{display:inline-block;width:4.2mm;height:4.2mm;line-height:3.9mm;border:1.3px solid #1d7a3a;border-radius:50%;text-align:center;font-size:7pt;margin-right:1mm}
ul{margin:0 0 .6mm;padding-left:4.2mm}
li{margin:0 0 .35mm}
.box{border:1.4px solid #3a5aa8;border-radius:2.5mm;padding:.8mm 1.6mm;margin:.8mm 0 1mm;break-inside:avoid}
.trick{background:#fff3a6;border:1.2px solid #e7c84a;border-radius:2mm;padding:.8mm 1.6mm;margin:1mm 0;break-inside:avoid}
.trick b:first-child{color:#c0392b}
.trap{background:#fde4e1;border:1.2px solid #ef9a90;border-radius:2mm;padding:.8mm 1.6mm;margin:1mm 0;break-inside:avoid}
.trap b:first-child{color:#c0392b}
mark{background:#fff08a;padding:0 .5mm}
.st{color:#d9473b;font-weight:bold}
table.t{border-collapse:collapse;width:100%;margin:.6mm 0 1mm;break-inside:avoid;font-size:7.8pt}
table.t td,table.t th{border:1px solid #8fa6d6;padding:.25mm 1mm;vertical-align:top;text-align:left}
table.t th{background:#eef2fb;color:#1f2a44}
.foot{text-align:center;color:#d9473b;font-size:8pt;margin-top:1mm}
.colbreak{break-before:column}"""

PAGE_OPEN = """<div class="page">
<div class="top"><h1>{code} · {title}</h1><span><b class="st">✎ Formula · Tricks</b> · {lect}{pg}<br><span class="st">✱</span> = asked often in mocks<span class="noprint"> · <a href="../Notes/{code}_Notes.html" target="_blank" rel="noopener">open the full Notes ↗</a></span></span></div>
<div class="cols">
"""
PAGE_CLOSE = "</div></div>\n"


def build(code: str) -> Path:
    frag = (HERE / "src" / f"{code}.html").read_text(encoding="utf-8")
    m = META.match(frag)
    if not m:
        raise SystemExit(f"src/{code}.html: first line must be <!--meta title=\"…\" lect=\"…\"-->")
    title, lect = m.groups()
    parts = [p.strip() for p in frag[m.end():].split("<!--PAGE-->")]
    body = ""
    for i, part in enumerate(parts):
        pg = f" · page {i + 1}/{len(parts)}" if len(parts) > 1 else ""
        body += PAGE_OPEN.format(code=code, title=title, lect=lect, pg=pg) + part + "\n" + PAGE_CLOSE
    html = (f'<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            f"<title>{code} {title} — Formula &amp; Tricks</title>\n<style>\n{CSS}\n</style>\n</head>\n<body>\n"
            f"{body}</body>\n</html>\n")
    out = HERE / f"{code}_Formula_Tricks.html"
    out.write_text(html, encoding="utf-8")
    return out


if __name__ == "__main__":
    codes = sys.argv[1:] or sorted(p.stem for p in (HERE / "src").glob("*.html"))
    for c in codes:
        print("built", build(c).name)
