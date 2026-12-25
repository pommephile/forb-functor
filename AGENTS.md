# Forbidden Pattern Functor Series

> UniForb, BiForb: CSS → BoolAlg — universal constraint extraction from combinatorial symbol systems

**Status:** 7 papers + 7 News & Views pages (HTML) | Author: Shin UOTA | Language: English (canonical) + Japanese (`ja/`, abridged main paper) | Licence: CC BY 4.0

Sizes below are file size in KiB rounded down.

## Papers

| File | Size |
|------|:---:|
| `Forbidden_Pattern_Functor.html` | 152KB |
| `OP11_Categorical_Unification.html` | 14KB |
| `Forb_PA_Godel.html` | 16KB |
| `Forb_Survey.html` | 18KB |
| `Forb_Functor_Tower.html` | 11KB |
| `Forb_Topological_Grammar.html` | 19KB |
| `Forb_LLM_Constrained_Decoding.html` | 12KB |

## News & Views

| File | Size |
|------|:---:|
| `News/Forb_News_Fundamental.html` | 4KB |
| `News/Forb_News_Tower.html` | 4KB |
| `News/Forb_News_LLM.html` | 4KB |
| `News/Forb_News_Survey.html` | 5KB |
| `News/Forb_News_Unification.html` | 3KB |
| `News/Forb_News_PA_Encoding.html` | 4KB |
| `News/Forb_News_Topology.html` | 4KB |

## Japanese edition (ja/)

- `ja/` — Japanese versions of the 7 papers, same filenames as the English originals (the main paper is an abridged translation; English is canonical).
- `ja/News/` — Japanese versions of the 7 News pages.
- English is the canonical text; every ja page links back to its English original and every English page now links to its Japanese version.

## Checks

- `python3 scripts/verify_op_consistency.py` — every OP status mention in all 28 HTML files (English + `ja/`) is checked against `data/op_status.json` (table rows, bracket tags, status-tag spans, English and Japanese prose; retired or malformed status words rejected — exact rules in the script docstring).
- `python3 scripts/verify_external.py` — optional Qwen-Max audit (needs `DASHSCOPE_API_KEY`).
- `scripts/pre-commit` — runs the local check (and the external check when the key is set).

## Lean

- `lean lean/Forb.lean` — machine-checked core for a fixed-n bigram model (functoriality, monotonicity, Axiom A counts; Cor 3.1.1 as set inclusion; Unigram objects defined only). Lean 4, no Mathlib.

## Notes

- `Forb_Spectrum_Classification.html` (Indus spectrum paper) was removed from this repository (postponed); the remaining papers do not link to it.
- `Final_PreSubmission_Review.md` is the review record of 2026-06-25; some of its claims were later retracted — see the correction notes in each paper and `data/op_status.json` (revised 2026-12-24).
- `AGENTS.md` (this file) lists only files in this repository; local data paths are not included.
