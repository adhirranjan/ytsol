# Pool check — addendum for SHORTLISTS of older lectures (read after BRIEF.md)

The RT-6 mock papers (exam 14-12-2026) re-use questions from the older chapters, whose pool was never
book-checked. Only a shortlist is checked. Everything in `BRIEF.md` applies, with these differences.

- **Manifests:** `MockPapers\pool_check\manifest_patch\<LEC>.json` (NOT `manifest\`). Each holds only the
  1–7 shortlisted questions of that lecture. Check exactly those codes; rows go to
  `MockPapers\pool_check\rows\<LEC>\<CODE>.json` as usual.
- **Skip the "Questions the manifest is missing" section of BRIEF.md** — a shortlist is incomplete on
  purpose. Never add rows for other questions.
- **The stored stems are often one-line paraphrases** ("At NTP a gas occupies 5.6 L — calculate moles")
  without the options. Expect `stem_ok: false` for most: write the full printed question with its
  options `(a) … (d)` into `stem_book`.
- **Pages:** `python MockPapers\tools\figtool.py pages <LEC> 170` renders the lecture. The exercises are
  at the back of the lecture; find the question by its section (Suggested / Board / Level-n) and number.
- **Answer keys:** `PhyV1\P-V1-Answer Key.pdf` (P1–P5), `PhyV2\P-V2-Answer Key.pdf` (P6–P10),
  `ChemV1\C-V1-Answer Key.pdf` (C1–C3), `ChemV2\C-V2-Answer Key.pdf` (C4–C6), `MathV1\M-V1-Answer Key.pdf`
  (M1–M7), `MathV2\M-V2-Answer Key.pdf` (M8A–M11).
- `in_scope` is true for every question here.
- When done, list your manifests and confirm every code has a row file. Do NOT run `pool_check.py patch`
  or `merge` — they write the pool; the coordinator runs them after every agent has reported.

## RT-6 batch (2026-12-01)
- **Your codes:** `MockPapers\pool_check\rt6_assign\<BATCH>.json` = `{lecture: [codes]}` — check exactly these
  (every other code of those manifests already has a row file). Lecture codes come from
  `manifest_patch\<LEC>.json`; Strong Box codes (`<CH>SBV<7..11|PYQ>Q<n>`) from `manifest\<CH>SB.json`.
- **Strong Box:** `python MockPapers\tools\figtool.py pages <CH>SB 170` renders it (Level-7 … Level-11 sections,
  then Previous-Year Questions). Its answer key is printed at the end of the Strong Box PDF; our worked page
  `YouTube_Solutions\**\<CH>SB_YouTube_Solutions.html` is a cross-check only. Stems may still carry a trailing
  "(Level-n)" tag or paraphrased options — give the printed question in `stem_book`.
- `in_scope` is true for every question (the RT-6 syllabus covers P1–P12, C1–C7, M1–M11, all of M9).
