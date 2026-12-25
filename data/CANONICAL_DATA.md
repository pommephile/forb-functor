# Canonical data for the Forb series (2026-12-24)

One value per fact. Every paper and News item quotes these values; numbers that
are only auxiliary (rule exception counts, sign-inventory sizes) are listed in
§5 so that nothing quoted in the papers is missing here. Provenance is fixed
here so that a reader can reproduce each number.

## 1. BOC/CLOC chemistry

- Corpus: the CLOC/BOC classification snapshot of **123.68 million compounds**.
- Encoding: 7 EEE generators (ET, α_CH, ρ_rad, ε_π, ε_LU, ν_π, ν_LP) → 2⁷ = 128
  r-vectors; **111** observed; **17** never observed (this is a statement about
  *single* r-vectors, i.e. **UniForb**, not about ordered pairs).
- Feature extraction: **43 SMARTS patterns**.
- Scaling history: 21.4 million → 123.68 million (5.8×); at 21.4 million,
  108/128 r-vectors were observed and 20 candidate absolute constraints were
  extracted; scaling to 123.68 million removed 3 of them and 111/128 r-vectors
  were observed. The remaining 17 forbidden r-vectors were compressed to 2
  Boolean axioms, of which Axiom A is: α_CH = 1 ⇒ ν_π = 1 ∨ ε_LU = 1.
- The earlier 107.8 million / 42-SMARTS snapshot is **superseded** and no
  longer quoted.

## 2. English phonotactics (CMUdict)

- Source: `cmudict.dict` from github.com/cmusphinx/cmudict (master branch,
  downloaded 2026-12-24). 135,166 entries → **126,038 distinct word spellings**
  after stripping "(n)" variant markers; **39** ARPAbet phonemes (stress digits
  stripped); **800,114** phoneme tokens.
- Bigram inventory (adjacent phonemes inside a word): 39² = **1,521** possible;
  **1,271 observed** (83.6%); **250 forbidden** (16.4%). As undirected pairs:
  718 of 780 possible.
- n-gram type counts: unigrams 39; bigrams 1,271; trigrams 17,719; 4-grams
  77,824; 5-grams 126,557.
- Candidate feature-level ("absolute") rules: each has exceptions in the full
  CMUdict (HH before a consonant: 234 tokens; ZH before a voiceless stop: 3;
  T+SH: 10; D+SH: 42). The series therefore does **not** claim exceptionless
  feature-level rules for English; the earlier "four absolute rules" claim
  (from a 33,374-word subset) is withdrawn.
- The 33,374-word / 909-forbidden-bigrams numbers came from that subset and are
  **superseded**.
- Topology (recomputed 2026-12-24 by `scripts/recompute_topology.py`): allowed-bigram
  simple graph |V| = 39, |E| = 700 (18 self-bigrams separate), cycle rank 662;
  de Bruijn β₀ = (1, 1, 260, 5,358, 25,362) and β₁/|V| = (31.62, 12.94, 3.41,
  0.70, 0.11) for k = 2..6. The cmudict master snapshot was downloaded
  2026-12-24; no commit hash of the cmudict repository is pinned (the script compares its word/phoneme/token counts, bigram-type and
  forbidden-bigram counts, simple-graph edge count and cycle rank, and the β₀
  sequence with hard-coded expected values matching this file, exiting 1 on
  mismatch; |E_k|, the de Bruijn β₁ and β₁/|V| are not checked).
- BOC graph: 111 observed r-vectors, 362 edges of the induced Q₇ subgraph
  (Hamming distance 1), cycle rank 252 (Q₇ has 321; 69 lost).

## 3. Other domains

- Peano Arithmetic: 36 Π₁ sentences; r_min(PA) ≤ 25, Con(PA) at rank 25.
- Proto-Elamite: 1,585 CDLI tablets (Susa, 3100–2900 BCE, CDLI August 2022 bulk
  dump, 3.5 million ATF lines); 1,813 distinct sign types (466 with frequency
  ≥ 5); 503 forbidden bigrams (expected-frequency ≥ 1 screen; significance claim
  withdrawn); 22 sign-function classes (numeral co-occurrence profiles). There
  is no OP entry for Proto-Elamite: the 503 screen and the 22 classes are
  discussed in the main paper §6.3 and §9.

## 5. Auxiliary numbers quoted in the papers

- English phonotactics candidate rules (main paper §1.3): R1 HH before a
  consonant 234 tokens; R2 ZH before voiceless stops 3; R3 T/D + SH/ZH:
  T+SH 10, D+SH 42, D+ZH 0, T+ZH 0; R4 heterorganic voiceless stop clusters
  2,677 tokens, 6 pairs; R5 obstruent voicing agreement 3,122 tokens, 89 types.
- 503 of the 466² − 9,791 = 207,365 unobserved bigram pairs pass the
  expected-frequency ≥ 1 screen; 4 have expected frequency ≥ 5.

## 4. Open-problem status

Single source of truth: `data/op_status.json`. `scripts/verify_op_consistency.py`
reads it and checks all 28 HTML files (7 papers + 7 News, English and `ja/`):
status table rows (exactly one status word per status cell), bracket tags
(retired words such as UNRESOLVED, CLOSED, SETTLED are rejected), English
prose (`is/are/was/were/has been/remains/=/:/parenthesis STATUS`), Japanese
prose (`OPn は/が STATUS`, Japanese status words mapped; `未解決` rejected),
and OP12 numbering.
