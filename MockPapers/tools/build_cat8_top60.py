"""CAT-8 "Top 60 must-check": the 20 mistakes per subject that keep coming back in Sets 1-8.

    python tools/build_cat8_top60.py   -> MockPapers/CAT8-Top60-Must-Check.html
                                       -> rankings/CAT8_top60.json  (codes build_final.py keeps out of the Finals)

CAT-8 sets never repeat a question, so "keep getting wrong" = the same METHOD missed again. Every one of
the misses was read and grouped by hand (2026-12-27); each entry is (lead question, mistake, rule, siblings).
Rows + solutions are lifted from the YouTube-Solutions pages; the lead answers were re-derived.
"""
import collections, glob, html, io, json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(MP)

P = [
("P13L8V4Q1", "Kepler ratio: T² ∝ r³", "T₂/T₁ = (r₂/r₁)^(3/2). Cube the distance ratio, then take the square root. Use r from the centre, so add R to any height.",
 "P13L8V2Q3 P13L8V2Q5 P13L7V3Q2 P13L8V2Q2"),
("P13L6V3Q4", "Escape speed: what it depends on", "v = √(2GM/r) = √(2gR). The angle of projection and the mass of the body do not matter; the starting height does. Left-over speed: v² = u² − v_e².",
 "P13L6VSuggQ1 P13L6V2Q4 P13L6V4Q7 P13L6V2Q1"),
("P13L8V4Q2", "Angular momentum and areal velocity", "L = m√(GMr) for a circular orbit, dA/dt = L/2m, and v₁r₁ = v₂r₂ at the two ends of an ellipse. Nearest point = fastest.",
 "P13L8V4Q6 P13L8V5Q2 P13L8V6Q3 P13L8V6Q10 P13L8VSuggQ1"),
("P13SBVPYQQ12", "Satellite energy: ratios and orbit change", "E = −GMm/2r, K = GMm/2r, U = −GMm/r. To change orbit, ΔE = (GMm/2)(1/r₁ − 1/r₂); do not forget the 2. With GM = gR² the numbers cancel.",
 "P13L7V5Q6 P13L7V3Q5 P13L7VSuggQ3 P13L7V4Q9"),
("P13L2V4Q2", "g of a different planet", "g = GM/R² = (4/3)πGρR. Same density: R ∝ M^(1/3), so g ∝ M^(1/3). Decide first what stays fixed, M or ρ.",
 "P13L2V5Q2 P13L3V2Q5 P13L3V6Q6 P13L2V5Q8"),
("P13L4V5Q8", "Shells: field and potential inside", "Inside a shell the field is 0 but the potential is −GM/R, not 0. For several shells, count only the shells you are outside of (field), but add all of them (potential).",
 "P13L4V3Q2 P13SBV9Q1 P13L3VSuggQ2"),
("P13SBV8Q2", "Ring axis: potential and speed", "V = −GM/√(R² + x²). For speed, use (1/2)v² = drop in V. This exact question came in Set 1 and again in Set 3, and the same wrong expression, with (√5 − 1), was marked both times.",
 "P13L3V5Q2 P13L4V2Q4 P13L4VSuggQ1"),
("P13L2V4Q7", "g at height h", "Big heights need g′ = g·R²/(R + h)². The short form g(1 − 2h/R) works only when h is much smaller than R.",
 "P13L2V2Q3 P13L2V4Q3"),
("P13L3V5Q8", "Sphere with a cavity", "Whole sphere minus the removed sphere. For radius R/2 the removed mass is M/8, and its distance is measured from the cavity's own centre: d − R/2.",
 "P13L3V5Q6 P13SBV9Q2"),
("P13L3V4Q7", "Rods and long wires", "Take dm = λdx and integrate. At the end of a semi-infinite wire both components are Gλ/X, so the total is √2·Gλ/X. The potential of a rod gives a logarithm.",
 "P13SBV9Q6 P13L4V4Q7"),
("P13L5V3Q1", "Potential energy over large heights", "ΔU = mgh/(1 + h/R). Never use mgh when h is comparable with R. For falling bodies use U = −GMm/r at both points.",
 "P13L5VSuggQ1 P13L5V6Q10"),
("P13L8V5Q8", "Two-star systems", "The two stars share one T and one ω. The force uses the separation r; each radius is measured from the centre of mass. T = 2π√(r³/G(m₁ + m₂)).",
 "P13L8V4Q10 P13L5V1Q3"),
("P13L5V5Q9", "Two bodies attracted from infinity", "Total energy = 0, so (1/2)μv² = Gm₁m₂/r, which gives v_rel = √(2G(m₁ + m₂)/r). Momentum stays 0.",
 "P13L5V5Q1"),
("P14L4V5Q5", "Bulk modulus and compression", "ΔV/V = Δp/B, and for a sphere ΔR/R = (1/3)·ΔV/V. The same piston question was missed in Set 1 and Set 5. Here Δp = Mg/A.",
 "P14L4V5Q4 P14L4V2Q5 P14L4V5Q2 P14L4VSuggQ1"),
("P14L2V4Q9", "Extension of joined rods", "The same force F acts through every segment: Δl = Σ FL/AY. Convert the area to m² and mm to m before anything else.",
 "P14L1V6Q8 P14SBVPYQQ16 P14L2V3Q4 P14L2V3Q5"),
("P14L3V3Q1", "Energy stored in a wire", "U = (1/2)·F·Δl = YAx²/2L; per unit volume (1/2)Y·strain². The (1/2) was dropped twice. For a non-linear force, integrate F dx.",
 "P14L3V2Q3 P14L3V5Q9 P14L3V6Q1"),
("P14SBVPYQQ10", "Wire hanging under its own weight", "Stress at a point = (weight below it)/A. Breaking length = σ/ρg. Elongation uses half the weight; energy gives the factor 6.",
 "P14L1VSuggQ5 P14L1V4Q4 P14L3VSuggQ5"),
("P14SBVPYQQ11", "Same material, different length and radius", "Y depends only on the material. Δl = FL/AY. With the same volume, L = V/A, so F ∝ A² for the same extension.",
 "P14L1V5Q9 P14L2V2Q3"),
("P14L2V5Q4", "Stretched and rotating rings", "Strain of a ring = ΔR/R. For a rotating ring the tension is T = mω²R/2π = ρAω²R².",
 "P14L2V5Q1 P14SBV11Q1"),
("P14SBV8Q4", "Poisson ratio and volume change", "ΔV/V = ε(1 − 2ν). With ν = 0.5 the volume does not change at all.",
 "P14L4V3Q2"),
]
C = [
("C9L4V3Q3", "H₂O₂: volume strength", "V litres of O₂ come from 1 litre of solution. 10 volume × 250 mL = 2500 mL. Molarity = V/11.2 (22.7 L/mol data: V/11.35), N = V/5.6, % (w/v) = 3.4 × M.",
 "C9L4V3Q2 C9L4V4Q7 C9SBVPYQQ7 C9SBV7Q10 C9L4V5Q7 C9L4V2Q1"),
("C8L1V5Q2", "Finding an oxidation number", "Write the sum = charge equation every time. An answer can be a fraction. Metal carbides and hydrides: the non-metal is negative.",
 "C8L1V2Q3 C8L1VSuggQ3 C8L2V2Q3 C8L1V5Q9 C8SBVPYQQ27"),
("C8L4V3Q5", "Balancing half-reactions", "Order: atoms, then O with H₂O, then H with H⁺, then charge with electrons. Dichromate always needs 14 H⁺, 6 e⁻ and gives 7 H₂O.",
 "C8L3VSuggQ2 C8L4V4Q10 C8L4VSuggQ5 C8L4V6Q4 C8SBV8Q11"),
("C8L6V6Q5", "Redox titration sums", "Equivalents of oxidant = equivalents of reductant. Then scale up: 20 mL was taken out of 100 mL, so multiply by 5.",
 "C8SBV9Q9 C8SBV7Q1 C8SBVPYQQ57 C8SBV8Q7 C8SBV8Q9"),
("C8L2V5Q6", "Which species is oxidised?", "Oxidation number goes up = oxidised = the reducing agent. In NaH the H is −1 and rises to 0. Mark the numbers before reading the options.",
 "C8L2V4Q7 C8L2V6Q7 C8SBV8Q2 C8SBVPYQQ33 C8SBVPYQQ26"),
("C9L1V4Q5", "Making dihydrogen", "Water-gas shift: CO + H₂O → CO₂ + H₂ adds H₂ to syngas. Purest H₂: warm Ba(OH)₂ with Ni electrodes. By-product H₂: brine electrolysis (NaOH). Cu gives no H₂ with dilute acid.",
 "C9SBVPYQQ21 C9SBVPYQQ14 C9L1V4Q1 C9L1V5Q10 C9L2V6Q1"),
("C8L2V3Q3", "MnO₄⁻ → Mn²⁺ is always 5 electrons", "+7 to +2 = 5 in acid; +7 to +4 (MnO₂) = 3 in neutral medium. This one fact cost 5 questions: write 5 / 3 / 1 (acid / neutral / strong base) at the top of the rough sheet.",
 "C8L3V2Q3 C8L3VSuggQ5 C8SBVPYQQ53 C8L4VSuggQ2"),
("C8L5V5Q8", "Equivalent mass = M / n-factor", "Find the electrons lost or gained per molecule first. For disproportionation, add the two equivalent masses: 35.5 + 7.1 = 42.6.",
 "C8L5V4Q8 C8L5V6Q5 C8L5V6Q8 C8SBV9Q3"),
("C9SBVPYQQ10", "H₂O₂: oxidising or reducing?", "If O₂ comes out, H₂O₂ is the reducing agent. If only H₂O forms, it is the oxidising agent (PbS → PbSO₄).",
 "C9L4V6Q3 C9L4V6Q7 C9L4VSuggQ4 C9L4V4Q3"),
("C9L2V3Q4", "Moles of gas from a hydride or nitride", "Balance first: Ca₃N₂ gives 2 NH₃ and Ca₃P₂ gives 2 PH₃. Then moles × 22.4 L at STP.",
 "C9L2V2Q4 C9L1V3Q1 C9L2V2Q3 C9L1V2Q1"),
("C9L2V5Q4", "Types of hydride", "Ionic: s-block, H is −1, H₂ at the anode. Covalent: B electron-deficient, C precise, N/O/F electron-rich. Metallic: non-stoichiometric. Groups 7 to 9 form none.",
 "C9L2VSuggQ2 C9L2VSuggQ3 C9L2V5Q5 C9L1V2Q4"),
("C9L3V5Q4", "Hardness in ppm of CaCO₃", "Moles of Ca²⁺ or Mg²⁺ × 100 g, then mg per litre = ppm. 1 mol of CaCl₂ is equal to 100 g of CaCO₃.",
 "C9L3V3Q1 C9SBV7Q7 C9L3V6Q8"),
("C8L4V5Q8", "Sulphur with S–S or O–O bonds", "S never goes above +6. S₄O₆²⁻ is +5, 0, 0, +5. S₂O₈²⁻ has 2 peroxide O (−1) and 6 oxide O (−2).",
 "C8L2V5Q5 C8L1V5Q6"),
("C8L5V5Q5", "Ferrous oxalate has n-factor 3", "Fe²⁺ → Fe³⁺ (1) and C₂O₄²⁻ → 2CO₂ (2) both happen, so n = 3. KMnO₄ needed per mole = 3/5 = 0.6.",
 "C8L4V5Q9 C8L5VSuggQ4"),
("C8L6VSuggQ3", "Normality = molarity × n-factor", "KMnO₄ in acid: N = 5M. SnCl₂ (Sn²⁺ → Sn⁴⁺): N = 2M. Then N₁V₁ = N₂V₂.",
 "C8L6V5Q5 C8L6V4Q5"),
("C8L3V6Q3", "Disproportionation", "The same element goes up and down. Br₂ → BrO₃⁻ loses 10 e⁻, Br₂ → 2Br⁻ gains 2 e⁻, so oxidised : reduced = 1 : 5. F₂ cannot disproportionate.",
 "C8SBVPYQQ12 C8SBVPYQQ32"),
("C8L1V4Q6", "Is it redox at all?", "Check the numbers on both sides. CrO₄²⁻ to Cr₂O₇²⁻ is NOT redox (Cr stays +6), and neither is making H₂O₂ from BaO₂.",
 "C8SBV8Q8 C8SBVPYQQ37"),
("C9SBVPYQQ18", "Removing hardness", "Boiling gives CaCO₃ and Mg(OH)₂, not MgCO₃. Clark: add only the right amount of lime. Calgon = sodium hexametaphosphate.",
 "C9L3V5Q8 C9L3V4Q9"),
("C9L4V4Q2", "H₂O₂: structure and preparation", "Open-book shape, so the two O–H bonds are in different planes. D₂O₂ comes from K₂S₂O₈ + D₂O. Na₂O₂ and water: the gas is O₂.",
 "C9SBVPYQQ11 C9L4VSuggQ1"),
("C8SBV7Q6", "Persulphate + Mn²⁺", "S₂O₈²⁻ gains 2 e⁻ and Mn²⁺ → MnO₄⁻ loses 5 e⁻, so 5 persulphate react with 2 Mn²⁺: 2.5 per mole.",
 "C8L3V6Q7"),
]
M = [
("M13L2V6Q5", "Orthocentre, centroid, circumcentre", "H, G, O lie on one line with HG : GO = 2 : 1, so HO = (3/2)·HG. In a right triangle H is the right-angle vertex and O is the mid-point of the hypotenuse.",
 "M13L2V4Q6 M13L2V5Q1 M13L2V5Q10 M13L2V5Q2 M13SBVPYQQ2 M13SBVPYQQ3"),
("M13L3V5Q5", "Locus from two distances", "Write PA = k·PB with (x, y), square BOTH sides including k, then expand slowly. Check the signs with one easy point.",
 "M13L3V3Q1 M13L3V3Q2 M13L3V3Q3 M13L3V2Q1 M13L3V5Q1 M13SBVPYQQ8"),
("M12L4V6Q6", "Heights and distances", "Draw it first. Every angle of elevation gives one right triangle: height = base × tan. An angle of depression is measured from the horizontal at the top.",
 "M12L4V4Q10 M12L4V5Q6 M12L4V2Q2 M12SBVPYQQ5 M12SBVPYQQ7"),
("M12L2V6Q1", "Napier and (A − B)/2 formulas", "tan((B − C)/2) = ((b − c)/(b + c))·cot(A/2). Also (b − c)cos(A/2) = a sin((B − C)/2). Learn the pair by heart.",
 "M12L3V3Q5 M12L3V5Q4 M12L1V5Q1 M12L3V5Q1 M12L5V3Q2"),
("M12L1V5Q8", "Half-angle formulas", "cot(A/2) = s(s − a)/Δ, so cot(A/2) : cot(B/2) : cot(C/2) = (s − a) : (s − b) : (s − c). Add the three to get s.",
 "M12L5V5Q6 M12L7V5Q2 M12L1V3Q3 M12SBVPYQQ11 M12L5V5Q7"),
("M13L1V5Q3", "Area and collinear points", "Collinear means area = 0. Area = (1/2)|x₁(y₂ − y₃) + x₂(y₃ − y₁) + x₃(y₁ − y₂)|. Keep both signs of the modulus.",
 "M13L4V6Q1 M13L3VSuggQ1 M13L1V5Q7 M13SBVPYQQ9"),
("M12L7V5Q7", "Ex-radii identities", "r₁ = Δ/(s − a) = s·tan(A/2), so r₁cot(A/2) = s for each vertex. r₁r₂ + r₂r₃ + r₃r₁ = s².",
 "M12L7V3Q3 M12L6V6Q3 M12SBV7Q1 M12L6V5Q3"),
("M12L2V3Q5", "Cosine rule", "cos A = (b² + c² − a²)/2bc. The largest angle is opposite the largest side, so find that side first. A negative cosine means an obtuse angle.",
 "M12L2V2Q5 M12L2V2Q1 M12L3V2Q4 M12SBV8Q5"),
("M12L3V5Q8", "Sine rule: angles to side ratios", "a : b : c = sin A : sin B : sin C. Put k in front, use sin 75° = (√3 + 1)/2√2, and simplify at the end.",
 "M12L1V3Q1 M12L2VSuggQ3 M12SBV7Q8 M12L1V3Q4"),
("M12SBV9Q2", "Pedal triangle and special points", "The orthocentre of ABC is the incentre of its pedal triangle. Pedal sides are a·cos A, b·cos B, c·cos C. ∠BIC = 90° + A/2, ∠BHC = 180° − A.",
 "M12SBV9Q1 M12SBV9Q6 M12SBV8Q9 M12SBV9Q8"),
("M13L4V5Q1", "Shifting the origin", "x = X + h, y = Y + k. New = old − origin. Putting the signs the wrong way round is the whole trap.",
 "M13L4V2Q2 M13L4VSuggQ2 M13L4V4Q1"),
("M12SBV9Q4", "Area and circumradius", "Δ = abc/4R = 2R² sin A sin B sin C and 2R = a/sin A. With tan values, turn each into a sine first.",
 "M12SBV9Q5 M12SBV7Q6 M12SBV7Q5"),
("M12L5V5Q1", "One angle is 60°", "C = 60° gives c² = a² + b² − ab. Put it in straight away. With area and perimeter given, use (a + b)² − 3ab = c².",
 "M12L2V4Q1 M12L3V3Q1 M12SBV8Q6"),
("M12L6V2Q2", "Triangle type from r, r₁, r₂, r₃", "r·r₁ = r₂·r₃ or r/r₁ = r₂/r₃: rewrite with Δ/(s − a), and it becomes tan²(half angle) = 1, a right angle. Larger ex-radius = larger side.",
 "M12SBV8Q8 M12L6V2Q3"),
("M12L6V4Q3", "Altitudes p₁, p₂, p₃", "p₁ = 2Δ/a. So 1/p₁ + 1/p₂ + 1/p₃ = 1/r, and altitudes in H.P. means sides in A.P.",
 "M12L6V3Q3 M12L3V5Q5"),
("M13L3V5Q3", "Locus from a parameter", "Remove t: (t + 1/t)² − (t − 1/t)² = 4. For cos θ and sin θ, square and add.",
 "M13L3V6Q7 M13L2V5Q6"),
("M13L4V3Q1", "Rotating the axes", "X = x cos θ + y sin θ, Y = −x sin θ + y cos θ. Turning by 180° changes the sign of both x and y.",
 "M13L4V2Q5"),
("M12L7VSuggQ3", "r₁, r₂, r₃ given as numbers", "1/r = 1/r₁ + 1/r₂ + 1/r₃, s² = r₁r₂ + r₂r₃ + r₃r₁, then a = s − Δ/r₁ with Δ = r·s. The same data (8, 12, 24) was missed twice in Set 8.",
 "M12L7V5Q3"),
("M13SBVPYQQ6", "Incentre", "I = (ax₁ + bx₂ + cx₃)/(a + b + c), and each side length goes with the OPPOSITE vertex.",
 "M13L2V4Q2"),
("M13L1V3Q3", "Polar co-ordinates", "Check the quadrant before writing θ. Third quadrant: θ = −π + the acute angle. A negative r means the opposite direction.",
 "M13L1V3Q4"),
]
# same question (or same data) as another entry: kept out of the Finals together with the 60 leads
TWINS = """P13L3V5Q2 P13L4V2Q4 P13L7VSuggQ3 P13L7V5Q6 P14L1V6Q8 C8L4V5Q9 C8L3V6Q7 C8L3V2Q3 C8L3VSuggQ5
C8SBVPYQQ53 M12L7V5Q3 M12L3V3Q1""".split()

# ---- every CAT-8 miss: code -> [(set, q, answer given, link)]
ROW = re.compile(r'<td class="q">(\d+)<a [^>]*?href="([^"]*)"[^>]*><span class="tag">([^<]+)</span></a></td>'
                 r'<td class="you([^"]*)">([^<]*)</td>')
MISS, ASKED = {}, collections.Counter()
CH = lambda c: re.match(r"[PCM]\d+", c).group(0)
for n in range(1, 9):
    paper = io.open(os.path.join(MP, "CAT8-Set%d-Questions.html" % n), encoding="utf-8").read()
    tags = re.findall(r'<div class="n">(\d+)\.</div><div class="b"><span class="tag">([^<]+)</span>', paper)
    ASKED.update(CH(t) for _, t in tags)
    sheet = glob.glob(os.path.join(MP, "mock-papers-result", "CAT8", "CAT8-Set%d-*.html" % n))[0]
    for q, href, code, cls, you in ROW.findall(io.open(sheet, encoding="utf-8").read()):
        if (q, code) not in tags:
            # Set 7 Chem Q25: the sheet read "...Q62 / 5" as "...Q6 / 25"; the written 5 is right
            print("not a real miss, skipped: Set %d Q%s %s" % (n, q, code)); continue
        MISS[code] = (n, int(q), "left blank" if "blank" in cls else you.strip(), href)

g = {"__file__": os.path.join(MP, "tools", "build_questions.py")}
argv = sys.argv; sys.argv = ["b", "CAT8", "1"]
exec(compile(io.open(g["__file__"], encoding="utf-8").read().split("\nfor subj, v in SETS.items():")[0], "bq", "exec"), g)
sys.argv = argv

GROUPS = [("Physics", P), ("Chemistry", C), ("Mathematics", M)]
allc = [c for _, G in GROUPS for lead, _, _, sib in G for c in [lead] + sib.split()]
assert all(len(G) == 20 for _, G in GROUPS)
assert len(allc) == len(set(allc)), [c for c, k in collections.Counter(allc).items() if k > 1]
assert not [c for c in allc + TWINS if c not in MISS], [c for c in allc + TWINS if c not in MISS]

PAGES = {}
def local(href):
    """https://ytsol.vercel.app/YouTube_Solutions/... -> (../YouTube_Solutions/...#anchor, path, anchor)"""
    rel, anchor = href.split("vercel.app/")[1].split("#")
    path = os.path.join(ROOT, rel)
    t = PAGES.setdefault(path, io.open(path, encoding="utf-8").read())
    if 'id="%s"' % anchor not in t: anchor += "i"      # a passage: the mock asked its part (i)
    assert 'id="%s"' % anchor in t, href
    return "../%s#%s" % (rel, anchor), path, anchor

END = re.compile(r'<tr(?! class="solnrow")[\s>]|</tbody>')
GF = re.compile(r'\s*(<div class="given-find">.*?</div>\s*</div>)\s*$', re.S)
def lift(code, rank):
    _, path, anchor = local(MISS[code][3])
    t = PAGES.setdefault(path, io.open(path, encoding="utf-8").read())
    a = '<span id="%s"></span>' % anchor
    assert t.count(a) == 1, (code, anchor, t.count(a))
    i = t.index(a); s = t.index('<tr class="solnrow">', i)
    q, sol = t[t.rfind("<tr", 0, i):s].strip(), t[s:END.search(t, s + 5).start()].strip()
    assert q.count("<tr") == 1, code
    m = GF.search(sol) if not sol.endswith("</tr>") else None
    if m:                       # some pages leave the Given/Find box between two rows: put it in the solution
        sol = sol[:m.start()]
        sol = sol.replace('<div class="solnbody">', m.group(1) + '<div class="solnbody">', 1)
    assert sol.endswith("</tr>"), (code, sol[-80:])
    fig = g["figure"](code)
    q = re.sub(r'(<td class="num">.*?</span>)\d+</td>', r'\g<1>%d</td>' % rank, q, count=1, flags=re.S)
    if fig: q = q.replace('<div class="meta-line">', fig + '<div class="meta-line">', 1)
    return q + "\n" + sol

def sup(s):                     # plain-text powers in the rules -> real superscripts / subscripts
    return re.sub(r"_(e|rel)", r"<sub>\1</sub>", re.sub(r"\^\(([^)]*)\)", r"<sup>\1</sup>", s))

def chip(code):
    n, q, you, href = MISS[code]
    return ('<a class="chip" href="%s" target="_blank" rel="noopener" title="%s">Set %d Q%d <i>%s</i></a>'
            % (local(href)[0], code, n, q, html.escape(you)))

first = os.path.join(ROOT, "YouTube_Solutions", "PhyV3_YouTube_Solutions", "P13_YouTube_Solutions", "P13L3_YouTube_Solutions.html")
tpl = io.open(first, encoding="utf-8").read()
head = re.sub(r"<title>.*?</title>", "<title>CAT-8 · Top 60 Must-Check</title>", tpl[:tpl.index("<body>")], flags=re.S)
head = head.replace("</head>", """<style>
tr.why-row>td{background:var(--card);border-top:3px solid var(--line);padding:14px 12px 8px}
.why-t{font-size:1.05rem;font-weight:700}.why-t .x{color:#b7332c;font-size:.85rem;font-weight:700;margin-left:8px}
.why-r{margin:5px 0 8px;max-width:780px}.chip{display:inline-block;font-size:.76rem;border:1px solid var(--line);border-radius:999px;padding:1px 9px;margin:0 5px 5px 0;color:var(--muted)}
.chip i{font-style:normal;color:#b7332c}.fig{display:block;max-width:min(320px,100%);background:#fff;margin:8px 0;border-radius:6px}
tr.done{opacity:.4}.why-t input{width:17px;height:17px;vertical-align:-3px;margin-right:8px}
table.chap{min-width:0}table.chap th,table.chap td{width:auto!important;text-align:left;padding:7px 12px;white-space:nowrap}
#bar{position:sticky;top:0;z-index:3;background:var(--bg);padding:8px 0;font-weight:700;border-bottom:1px solid var(--line)}
@media(prefers-color-scheme:dark){.why-t .x,.chip i{color:#ff8a80}}
@media print{#bar,.yt-pills,.controls{display:none}.ansval{filter:none!important}}
</style></head>""")
tail = tpl[tpl.index("</footer>") + 9:]

miss_ch = collections.Counter(CH(c) for c in MISS)
summary = "".join("<tr><td>%s</td><td>%d</td><td>%d</td><td>%d%%</td></tr>" % (n, ASKED[k], miss_ch[k], round(100 * miss_ch[k] / ASKED[k]))
                  for k, n in (("P13", "P13 Gravitation"), ("P14", "P14 Elasticity"), ("C8", "C8 Redox"), ("C9", "C9 Hydrogen"),
                               ("M12", "M12 Triangles"), ("M13", "M13 Co-ordinates")))
body, rank = [], 0
for name, G in GROUPS:
    G = sorted(G, key=lambda e: -len(e[3].split()))          # most repeated mistake first
    body.append('<section id="%s"><h2>%s · 20 questions</h2><div class="tablecard"><div class="scroll"><table><thead><tr><th>#</th>'
                '<th>Question</th><th>YouTube</th><th class="ans-h">Answer</th></tr></thead><tbody>' % (name.lower(), name))
    for lead, title, rule, sib in G:
        rank += 1; codes = [lead] + sib.split()
        body.append('<tr class="why-row" data-code="%s"><td colspan="4"><div class="why-t"><label><input type="checkbox">%d. %s</label>'
                    '<span class="x">missed %d times</span></div><div class="why-r">%s</div>%s</td></tr>\n%s'
                    % (lead, rank, title, len(codes), sup(rule), "".join(map(chip, codes)), lift(lead, rank)))
    body.append("</tbody></table></div></div></section>")

page = head + """<body><div class="wrap"><header><h1>CAT-8 · Top 60 questions to check before the exam</h1>
<p class="sub">Exam 28-12-2026 · 20 Physics · 20 Chemistry · 20 Maths · built from every wrong or blank answer in Sets 1 to 8</p>
<div class="note">No question repeats across the eight sets, so this list looks for the <b>same kind of mistake</b> coming back. Each entry has
one rule, one question to solve now, and every place the same idea went wrong (red = the answer given). These 60 entries cover %d of the %d missed questions.
Solve the question first, then show the answer. Most repeated mistakes come first in each subject.</div>
<div class="tablecard" style="max-width:520px"><table class="chap"><thead><tr><th>Chapter</th><th>Asked</th><th>Missed</th><th>Miss rate</th></tr></thead><tbody>%s</tbody></table></div>
<div class="controls"><button class="ansbtn" id="ansBtn" type="button">&#128273; Show Answers</button><span class="hint">Answers are hidden. Click one to show just that one.</span></div>
</header><nav><a href="#physics" target="_blank" rel="noopener">Physics</a> · <a href="#chemistry" target="_blank" rel="noopener">Chemistry</a> · <a href="#mathematics" target="_blank" rel="noopener">Maths</a></nav>
<div id="bar">Checked: <span id="cnt">0</span> / 60</div>%s</div>
<footer>Questions and solutions come from the YouTube Solutions pages. The answers to all 60 were worked out again on 27-12-2026.</footer>
<script>(function(){var K="cat8top60",d={};try{d=JSON.parse(localStorage.getItem(K)||"{}")}catch(e){}
var R=[].slice.call(document.querySelectorAll("tr.why-row"));function show(){R.forEach(function(r){var on=!!d[r.dataset.code];r.querySelector("input").checked=on;r.classList.toggle("done",on)});
document.getElementById("cnt").textContent=R.filter(function(r){return d[r.dataset.code]}).length}
R.forEach(function(r){r.querySelector("input").addEventListener("change",function(){d[r.dataset.code]=this.checked;try{localStorage.setItem(K,JSON.stringify(d))}catch(e){}show()})});show()})();</script>
""" % (len(allc), len(MISS), summary, "\n".join(body)) + tail
page = re.sub(r'(<a (?![^>]*rel=)[^>]*target="_blank")', r'\1 rel="noopener"', page)
out = os.path.join(MP, "CAT8-Top60-Must-Check.html")
io.open(out, "w", encoding="utf-8").write(page)
json.dump(sorted({e[0] for _, G in GROUPS for e in G} | set(TWINS)),
          io.open(os.path.join(MP, "rankings", "CAT8_top60.json"), "w", encoding="utf-8"), indent=0)
print("WROTE", os.path.basename(out), "%.0f KB" % (len(page.encode()) / 1024), "· misses", len(MISS), "· covered", len(allc))
print({k: "%d/%d" % (miss_ch[k], ASKED[k]) for k in miss_ch})
