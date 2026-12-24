# Forbidden Pattern Functor Series

> UniForb, BiForb: CSS → BoolAlg — universal constraint extraction from combinatorial symbol systems

**Status:** 7 papers + 7 News & Views pages (HTML) | Author: Shin UOTA | Language: English | Licence: CC BY 4.0

## Papers

| File | Size |
|------|:---:|
| `Forbidden_Pattern_Functor.html` | 144KB |
| `OP11_Categorical_Unification.html` | 51KB |
| `Forb_PA_Godel.html` | 31KB |
| `Forb_Survey.html` | 29KB |
| `Forb_Functor_Tower.html` | 28KB |
| `Forb_Topological_Grammar.html` | 25KB |
| `Forb_LLM_Constrained_Decoding.html` | 24KB |

## News & Views

| File | Size |
|------|:---:|
| `News/Forb_News_Fundamental.html` | 10KB |
| `News/Forb_News_Tower.html` | 9KB |
| `News/Forb_News_LLM.html` | 8KB |
| `News/Forb_News_Survey.html` | 8KB |
| `News/Forb_News_Unification.html` | 7KB |
| `News/Forb_News_PA_Encoding.html` | 6KB |
| `News/Forb_News_Topology.html` | 6KB |

## Checks

- `python3 scripts/verify_op_consistency.py` — every OP status mention in all 14 HTML files is checked against `data/op_status.json`.
- `python3 scripts/verify_external.py` — optional Qwen-Max audit (needs `DASHSCOPE_API_KEY`).
- `scripts/pre-commit` — runs the local check (and the external check when the key is set).

## Lean

- `lean lean/Forb.lean` — machine-checked core (Thm 3.1, Cor 3.1.1, Axiom A counts). Lean 4, no Mathlib.

## Notes

- `Forb_Spectrum_Classification.html` (Indus spectrum paper) was removed from this repository (postponed); the remaining papers do not link to it.
- `Final_PreSubmission_Review.md` is the review record of 2026-06-25; the open items in it were fixed in the following commits.
- `AGENTS.md` (this file) lists only files in this repository; local data paths are not included.
