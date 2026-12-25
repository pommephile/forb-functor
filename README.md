# Forb: Forbidden Pattern Functor

**UniForb, BiForb: CSS → BoolAlg** — universal constraint extraction from combinatorial symbol systems.

Research series by Shin UOTA. Two covariant functors (UniForb for single signs, BiForb for adjacent pairs) from combinatorial symbol systems to Boolean algebras, with 12 open problems (OP1–OP12, the locality horizon being OP12) tracked in `data/op_status.json`.

## Scope

Two empirical analyses: BOC/CLOC chemistry (123.68M compounds; UniForb: 111 observed, 17 absent r-vectors of 128; Axiom A) and English phonotactics (cmudict, 126,038 word spellings; BiForb: 250 forbidden bigrams of 1,521). Also a Proto-Elamite case study (analysed in §6.3; no OP entry — see the limitations §9). The physical "tower" and the LLM decoding experiment are withdrawn (kept as an exploratory note and a retraction note). Indus and Linear A are future work, not implemented.

## 日本語版（ja/）

英語版の日本語版を `ja/`（論文7本）と `ja/News/`（ニュース7本）に置いた。英語版が正本。本編 `ja/Forbidden_Pattern_Functor.html` は要約訳（抄訳）で、英語版にある表・枠の一部（FINDING 1, 7, 8, 13–16 など）は収録していない。英語版が正本で、日本語版には各ページ右上の byline / フッターから `English` へ戻るリンクがある（英語版には `日本語版` リンクを追加）。数値・定理番号・OP 状態は英語版と同一の正本 `data/CANONICAL_DATA.md` / `data/op_status.json` に従う。

## Checks

- `python3 scripts/verify_op_consistency.py` — every OP status mention in all 28 HTML files (English + `ja/`) is checked against `data/op_status.json` (table rows, bracket tags, status-tag spans, English and Japanese prose, block by block; listed retired or malformed status words such as `Unresolved` are rejected — the exact patterns are in the script docstring and `data/CANONICAL_DATA.md` §4).

- `lean lean/Forb.lean` — machine-checked core for a fixed-n bigram model (functoriality and monotonicity of the bigram algebra map; Unigram objects are defined but not developed; Cor 3.1.1 is formalised as set inclusion; Axiom A counts) — Lean 4, no Mathlib.
- `python3 data/fca_counterexample.py` — checks the FCA counterexample {1b,2b}.
- `python3 scripts/recompute_topology.py [cmudict.dict]` — recomputes the de Bruijn G2–G6 table.

Canonical numbers: `data/CANONICAL_DATA.md`. OP status: `data/op_status.json`.

## Papers

| Paper | Focus |
|-------|-------|
| `Forbidden_Pattern_Functor.html` | Core functor theory (152 KB) |
| `Forb_Functor_Tower.html` | Exploratory: tower of CSS objects (June empirical claims withdrawn) |
| `Forb_Topological_Grammar.html` | Graph invariants and locality sequence (recomputed 2026-12-24) |
| `Forb_Survey.html` | Survey and status of the open problems |
| `Forb_LLM_Constrained_Decoding.html` | Methodological note + retraction (OP7 Open) |
| `Forb_PA_Godel.html` | Peano arithmetic note (Set-valued; rank not invariant) |
| `OP11_Categorical_Unification.html` | Structural analogy note (OP11 Withdrawn; OP10 remains) |

→ Papers: [`Forbidden_Pattern_Functor.html`](Forbidden_Pattern_Functor.html) · [`Forb_Survey.html`](Forb_Survey.html) · News: [`News/Forb_News_Fundamental.html`](News/Forb_News_Fundamental.html)

`Forb_Spectrum_Classification.html` (Indus spectrum) is postponed and not included.

## Licence

CC BY 4.0 (`LICENSE`).

---

*All content is the author's version.*
