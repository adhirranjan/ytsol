#!/usr/bin/env bash
# Usage: bash fit_check.sh CODE [PROFILE_DIR]
# Prints, per page, how full the two columns are (out of ~1028 px). OVERFLOW = content is cut off.
CODE="$1"; PROF="${2:-$TEMP/fx_chrome_$CODE}"
HERE="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"
TMP="$(mktemp -d)"
sed 's#</body>#<script>document.body.setAttribute("data-of",[...document.querySelectorAll(".cols")].map((c,i)=>{let r=c.getBoundingClientRect();let all=[...c.querySelectorAll("*")];let mx=Math.max(...all.map(e=>e.getBoundingClientRect().right));let b1=Math.max(0,...all.filter(e=>e.getBoundingClientRect().left-r.left<350).map(e=>e.getBoundingClientRect().bottom-r.top));let b2=Math.max(0,...all.filter(e=>e.getBoundingClientRect().left-r.left>350).map(e=>e.getBoundingClientRect().bottom-r.top));let h=c.parentElement.querySelector(".top h1").getBoundingClientRect().height;return "page"+(i+1)+(h>34?" HDR-WRAP":"")+(c.parentElement.querySelector(".top").scrollWidth>c.parentElement.querySelector(".top").clientWidth+1?" HDR-WIDE":"")+": col1="+Math.round(b1)+" col2="+Math.round(b2)+"/"+c.clientHeight+(mx-r.left>c.clientWidth+2?" OVERFLOW":" ok")}).join(" | "))</script></body>#' "$HERE/${CODE}_Formula_Tricks.html" > "$TMP/p.html"
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --disable-gpu --user-data-dir="$PROF" --virtual-time-budget=2000 --dump-dom "file:///$(cygpath -m "$TMP/p.html")" 2>/dev/null | grep -o 'data-of="[^"]*"' | sed "s/^/$CODE /"
rm -rf "$TMP"
