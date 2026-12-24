# Forb: Forbidden Pattern Functor

**UniForb, BiForb: CSS → BoolAlg** — universal constraint extraction from combinatorial symbol systems.

Research series by Shin UOTA. Two covariant functors (UniForb for single signs, BiForb for adjacent pairs) from combinatorial symbol systems to Boolean algebras, with 12 open problems (OP1–OP12, the locality horizon being OP12) tracked in `data/op_status.json`.

## Scope

Chemistry (BOC/CLOC, 123.68M compounds), English phonotactics (CMUdict, 126K word spellings), undeciphered scripts (Indus, Linear A, Proto-Elamite), physics across five scales (Standard Model → organic chemistry), Peano arithmetic, and LLM constrained decoding.

## Checks

- `python3 scripts/verify_op_consistency.py` — every OP status mention in all 14 HTML files is checked against `data/op_status.json`.

- `lean lean/Forb.lean` — machine-checked core (Thm 3.1 functoriality, Cor 3.1.1 monotonicity, Axiom A counts) — Lean 4, no Mathlib.

## Papers

| Paper | Focus |
|-------|-------|
| `Forbidden_Pattern_Functor.html` | Core functor theory (144 KB) |
| `Forb_Functor_Tower.html` | Functor tower: physics, five scales |
| `Forb_Topological_Grammar.html` | Betti numbers and locality horizon |
| `Forb_Survey.html` | Survey and status of the open problems |
| `Forb_LLM_Constrained_Decoding.html` | LLM constrained decoding (experiment) |
| `Forb_PA_Godel.html` | Peano arithmetic / Gödel encoding |
| `OP11_Categorical_Unification.html` | Categorical unification (OP10 + OP11) |

→ [Read the Papers](./) · [News & Views](./News/)

`Forb_Spectrum_Classification.html` (Indus spectrum) is postponed and not included.

## Licence

CC BY 4.0 (`LICENSE`).

---

*All content is the author's version.*
