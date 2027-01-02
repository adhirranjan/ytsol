"""RT-7 (11-01-2027) candidate shortlist - what must still be book-checked before the 10 sets can be dealt.

    python tools/select_rt7.py            -> dry run: per chapter need / already-checked / to-check
    python tools/select_rt7.py --write    -> pool_check/manifest_patch/<LEC>.json (older lectures: lecture + PYQ)
                                             pool_check/manifest/<CH>SB.json      (older Strong Boxes, union with
                                                                                   the codes already checked)

Syllabus = RT-6 + CAT-8: P1-P14, C1-C9, M1-M13 (all of M9; new block P13/P14 C8/C9 M12/M13 ~24%).
Fully book-checked already: P9-P12, C6, C7, M8D, M9, M10, M11. Older chapters: only a shortlist is checked,
and only for what the checked-but-unused rows left in pool/ cannot cover.

Mix per subject per set (from the real RT-5 paper, 2026-12-01 analysis):
  Physics   6 past-ICAD + 5 Strong Box + 2 JEE PYQ + 12 lecture   (RT-5 Physics: 8/25 Strong Box)
  Chemistry 5 past-ICAD + 3 Strong Box + 3 JEE PYQ + 14 lecture
  Maths    10 past-ICAD + 1 Strong Box + 2 JEE PYQ + 12 lecture   (RT-5 Maths: 13/25 repeated from old papers)
Chapter weights W: RT-5's real shares (P8 8, C5 7, C3 5, Maths spread over every chapter) with the new CAT-7
block (P12, C7, M10+M11) at ~23% - RT-5 gave its newest block 24%.
"""
import collections, glob, io, json, os, re, sys, zlib

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(MP)
CK = os.path.join(MP, "pool_check")
nat = lambda s: [int(t) if t.isdigit() else t for t in re.findall(r"\d+|\D+", s)]
CH = lambda c: re.match(r"[PCM]\d+[A-D]?", c).group(0)

W = {"P": {"P1": 0, "P2": .5, "P3": .5, "P4": 3, "P5": 1, "P6": 3, "P7": 2, "P8": 4,
           "P9": 2, "P10": 2.5, "P11": 2, "P12": 6, "P13": 5.5, "P14": 3},
     "C": {"C1": 2.5, "C2": 3, "C3": 4, "C4": 3, "C5": 5, "C6": 4, "C7": 6.5, "C8": 5, "C9": 4},
     "M": {"M1": .5, "M2": 1.5, "M3": 1.5, "M4": 1.5, "M5A": 1.5, "M5B": .5, "M5C": 1, "M6": 1.5, "M7": 2.5,
           "M8A": 1, "M8B": 1.5, "M8C": .5, "M8D": 2, "M9": 3, "M10": 3.5, "M11": 2.5, "M12": 5, "M13": 3.5}}
CHECKED = {"P9", "P10", "P11", "P12", "C6", "C7", "M8D", "M9", "M10", "M11",
           "P13", "P14", "C8", "C9", "M12", "M13"}                           # whole pool book-checked
NSETS = 10
SRC = {"P": {"past": 6, "sb": 5, "pyq": 2, "lec": 12},
       "C": {"past": 5, "sb": 3, "pyq": 3, "lec": 14},
       "M": {"past": 10, "sb": 1, "pyq": 2, "lec": 12}}
FINALS = 6                                                     # SB/PYQ slack per subject for Final-A/B

def target(subj, n):
    """largest-remainder split of n over the subject's chapters by W"""
    w = W[subj]; tot = sum(w.values())
    raw = {k: n * v / tot for k, v in w.items()}
    q = {k: int(raw[k]) for k in w}
    for k in sorted(w, key=lambda k: raw[k] - q[k], reverse=True)[:n - sum(q.values())]: q[k] += 1
    return q

# ---- what the student has already seen: every earlier mock set, Final and chapter paper
used = set()
for f in glob.glob(os.path.join(MP, "*.html")) + glob.glob(os.path.join(MP, "ChapterPapers", "*.html")):
    if os.path.basename(f).startswith("RT7-"): continue          # RT-7's own sets and Finals
    used |= set(re.findall(r'<span class="code">([^<]+)</span>', io.open(f, encoding="utf-8").read()))
# lecture questions a real ICAD paper asked word for word - they come in as past-ICAD questions instead
exact = set()
for v in json.load(io.open(os.path.join(CK, "past_meta.json"), encoding="utf-8")).values():
    m = re.match(r"exact\s*([PCM]\d+[A-D]?)\s*·\s*(L[\dL]+)\s*·\s*(?:Lvl|Level)\s*(\w+)\s*·\s*Q(\d+)", v["bookref"])
    if m: exact.add("%s%sV%sQ%s" % m.groups())

POOL = {}
for f in glob.glob(os.path.join(MP, "pool", "*.json")):
    for r in json.load(io.open(f, encoding="utf-8")): POOL[r["code"]] = r

def secnorm(s):
    s = s.upper(); m = re.search(r"LEVEL[\s:-]*(\d+)", s)
    return m.group(1) if m else "PYQ" if "PREVIOUS" in s else "Sugg" if "SUGG" in s else "Board" if "BOARD" in s else None
TAG = {}
for p in glob.glob(os.path.join(ROOT, "YouTube_Solutions", "pyq_tags", "*.json")):
    if not re.fullmatch(r"[PCM]\d+[A-D]?", os.path.basename(p)[:-5]): continue
    for x in json.load(io.open(p, encoding="utf-8")):
        TAG["%sV%sQ%s" % (x["page"], secnorm(x["section"]), x["num"])] = x["paper"]

def askable(r):        # older pools hold paraphrased one-line stems; a letter key means the book prints options,
                       # and the book check restores the full printed question
    a = (r.get("answer") or "").strip()
    return (r["sec"] != "Recap" and a and "⚠" not in a and (r.get("has_opts") or re.match(r"^-?[\d.]+|^[a-dA-D][\s).,]", a))
            and not re.search(r"\b(prove|show that|derive|explain)\b", r["stem"] or "", re.I))

def pscore(c):
    p = TAG.get(c, ""); yr = re.search(r"(19|20)\d\d", p)
    return (2 if re.search(r"JEE Main|AIEEE", p) else 1) + (.5 if yr and int(yr.group(0)) >= 2015 else 0)

hsh = lambda c: zlib.crc32(c.encode())                         # deterministic, spread across a section
BANDS = ["Sugg", "5", "3", "4", "6", "Board", "2", "1"]        # CAT-6: easy Sugg/Board rows were under-picked
fresh = lambda c, r: c not in used and c not in exact          # not seen, not a lecture copy of a real-paper Q
okrow = lambda r: r.get("verified") == "ok"

if __name__ == "__main__":
    WRITE = "--write" in sys.argv
    patch = collections.defaultdict(list)
    report = []
    for subj in "PCM":
        need = {s: target(subj, n * NSETS + (FINALS if s in ("sb", "pyq") else 0)) for s, n in SRC[subj].items()}
        for ch in sorted(W[subj], key=nat):
            if ch in CHECKED or not W[subj][ch]: continue
            rows = [r for c, r in POOL.items() if CH(c) == ch and "SB" not in c and "X" not in r["lec"][len(ch):]
                    and fresh(c, r)]
            have_pyq = sum(1 for r in rows if okrow(r) and r["code"] in TAG)
            have_lec = sum(1 for r in rows if okrow(r) and r["code"] not in TAG and r["sec"] != "Recap")
            todo = [r for r in rows if not r.get("verified") and askable(r)]
            # tagged PYQs first; 1.5x what the chapter's PYQ quota still needs
            want_pyq = max(0, int(need["pyq"][ch] * 1.5 + .999) - have_pyq)
            pyq = sorted((r for r in todo if r["code"] in TAG), key=lambda r: (-pscore(r["code"]), hsh(r["code"])))[:want_pyq]
            # lecture rows: round-robin over lectures, level bands in BANDS order, 1.3x what is still needed
            rest = [r for r in todo if r["code"] not in TAG]
            bylec = collections.defaultdict(lambda: collections.defaultdict(list))
            for r in rest: bylec[r["lec"]][r["sec"]].append(r)
            for l in bylec.values():
                for s in l: l[s].sort(key=lambda r: hsh(r["code"]))
            want, lec = max(0, int(need["lec"][ch] * 1.3 + .999) - have_lec), []
            i = 0
            while len(lec) < want and any(any(b.values()) for b in bylec.values()):
                for L in sorted(bylec, key=nat):
                    for k in range(len(BANDS)):
                        b = bylec[L].get(BANDS[(i + k) % len(BANDS)])
                        if b: lec.append(b.pop(0)); break
                    if len(lec) >= want: break
                i += 1
            for r in pyq + lec:
                patch[r["lec"]].append({"code": r["code"], "sec": r["sec"], "num": r["num"],
                                        "key": r["answer"], "stem": r["stem"]})
            report.append("%-4s lec need %3d have %3d check %3d · PYQ need %2d have %2d check %2d" % (
                ch, need["lec"][ch], have_lec, len(lec), need["pyq"][ch], have_pyq, len(pyq)))

    # ---- older Strong Boxes: keep every code already checked, add the best unseen ones (Level 7-9, recent JEE Main)
    exec(compile(io.open(os.path.join(MP, "tools", "pool_check.py"), encoding="utf-8").read().split('\nif __name__')[0],
                 "pool_check", "exec"), pc := {"__file__": os.path.join(MP, "tools", "pool_check.py")})
    old_sb = [ch for s in W for ch in W[s] if ch not in CHECKED and W[s][ch]
              and glob.glob(os.path.join(ROOT, "YouTube_Solutions", "**", ch + "SB_YouTube_Solutions.html"), recursive=True)]
    sbnew = {}
    prev = {ch: json.load(io.open(os.path.join(CK, "manifest", ch + "SB.json"), encoding="utf-8"))
            if os.path.exists(os.path.join(CK, "manifest", ch + "SB.json")) else [] for ch in old_sb}
    if WRITE: pc["sbmanifest"](set(old_sb))                    # full manifests, trimmed below
    for ch in old_sb:
        q = target(ch[0], SRC[ch[0]]["sb"] * NSETS + FINALS)[ch]
        have = sum(1 for c, r in POOL.items() if c.startswith(ch + "SBV") and okrow(r) and fresh(c, r))
        p = os.path.join(CK, "manifest", ch + "SB.json")
        full = json.load(io.open(p, encoding="utf-8")) if WRITE else prev[ch]
        old = {r["code"] for r in prev[ch]}
        sc = lambda r: ({"7": 2, "8": 2, "9": 1.5, "10": .5, "11": .5}.get(r["sec"], 0)
                        + (pscore(r["code"]) if r["code"] in TAG else 0), -hsh(r["code"]))
        add, per = [], collections.Counter()
        for r in sorted(full, key=sc, reverse=True):
            if len(add) >= max(0, int(1.5 * q + .999) - have): break
            if r["code"] in old or r["code"] in used or per[r["sec"]] >= max(4, q): continue
            add.append(r); per[r["sec"]] += 1
        sbnew[ch] = len(add)
        if WRITE:
            if not full: raise SystemExit("sbmanifest read 0 questions for %s - not overwriting" % ch)
            keep = prev[ch] + add                              # old entries verbatim: their rows used those stems
            json.dump(sorted(keep, key=lambda r: nat(r["code"])), io.open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        report.append("%-4s SB need %2d have %2d check %2d" % (ch, q, have, len(add)))

    if WRITE:
        d = os.path.join(CK, "manifest_patch"); os.makedirs(d, exist_ok=True)
        for lec, rows in patch.items():
            p = os.path.join(d, lec + ".json")
            old = json.load(io.open(p, encoding="utf-8")) if os.path.exists(p) else []
            codes = {r["code"] for r in old}
            json.dump(sorted(old + [r for r in rows if r["code"] not in codes], key=lambda r: nat(r["code"])),
                      io.open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump({l: [r["code"] for r in rows] for l, rows in patch.items()},
                  io.open(os.path.join(CK, "rt7_patch_codes.json"), "w", encoding="utf-8"), indent=0)
    print("\n".join(report))
    print("lecture/PYQ to check: %d questions in %d lectures · SB to check: %d" % (
        sum(map(len, patch.values())), len(patch), sum(sbnew.values())))
    print("by subject:", dict(collections.Counter(l[0] for l, rows in patch.items() for _ in rows)),
          "SB", {s: sum(v for k, v in sbnew.items() if k[0] == s) for s in "PCM"})
    if not WRITE: print("(dry run - add --write)")
