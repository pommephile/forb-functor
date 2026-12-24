/-!
# Forb series — machine-checked core (Lean 4, no Mathlib)

Corresponds to the corrected definitions of the main paper:

* `CSS`   : combinatorial symbol system (bigram corpus), Def. 2.1 / 3.1
* `U`     : observed feature pairs; `forbidden = complement` (𝔉₂)
* `Alg`   : the Boolean algebra of subsets of 𝔉₂ (elements are predicates
            on X₂ together with a proof that they lie inside 𝔉₂)
* `AlgMap`: the action of a CSS morphism on forbidden pattern sets,
            φ ↦ φ ∩ 𝔉_B (covariant, CSS → BoolAlg)
* Thm 3.1 : `AlgMap` is a Boolean homomorphism, functorial (id, comp)
* Cor 3.1.1: antitone in the corpus (monotonicity)
* BOC Axiom A: 16 r-vectors violate Axiom A; with the residual absent vector
  there are 17 absent and 111 observed of the 128 r-vectors.

Run: `lean Forb.lean`
-/
set_option linter.unusedVariables false

namespace Forb

universe u v w

/-- A combinatorial symbol system whose signs have n-bit feature vectors and
whose corpus is a list of (ordered) adjacent pairs. Bigram version: BiForb. -/
structure CSS (S : Type u) (n : Nat) where
  feat : S → (Fin n → Bool)
  corpus : List (S × S)

/-- A unigram version: the corpus is a list of signs. UniForb. -/
structure UniCSS (S : Type u) (n : Nat) where
  feat : S → (Fin n → Bool)
  corpus : List S

/-- CSS morphism: feature-preserving map sending observed pairs to observed pairs. -/
structure Hom {S : Type u} {T : Type v} {n : Nat} (A : CSS S n) (B : CSS T n) where
  map : S → T
  feat_comm : ∀ s, B.feat (map s) = A.feat s
  corpus_mem : ∀ p, p ∈ A.corpus → (map p.1, map p.2) ∈ B.corpus

/-- Observed feature pairs U₂(A) ⊆ X₂. -/
def U {S : Type u} {n : Nat} (A : CSS S n) :
    ((Fin n → Bool) × (Fin n → Bool)) → Prop :=
  fun x => ∃ p, p ∈ A.corpus ∧ x = (A.feat p.1, A.feat p.2)

/-- Forbidden feature pairs 𝔉₂(A) = X₂ ∖ U₂(A). -/
def forbidden {S : Type u} {n : Nat} (A : CSS S n) :
    ((Fin n → Bool) × (Fin n → Bool)) → Prop :=
  fun x => ¬ U A x

/-- The Boolean algebra of forbidden pattern sets: predicates lying inside 𝔉₂(A). -/
abbrev Alg {S : Type u} {n : Nat} (A : CSS S n) :=
  {φ : ((Fin n → Bool) × (Fin n → Bool)) → Prop // ∀ x, φ x → forbidden A x}

/-- Action of a CSS morphism τ : A → B on forbidden pattern sets:
φ ↦ φ ∩ 𝔉₂(B). -/
def AlgMap {S : Type u} {T : Type v} {n : Nat}
    {A : CSS S n} {B : CSS T n} (h : Hom A B) : Alg A → Alg B :=
  fun φ => ⟨fun x => φ.1 x ∧ forbidden B x, fun x hx => hx.2⟩

theorem U_subset {S : Type u} {T : Type v} {n : Nat}
    {A : CSS S n} {B : CSS T n} (h : Hom A B) : ∀ x, U A x → U B x := by
  intro x hx
  rcases hx with ⟨p, hp, hxp⟩
  subst hxp
  exact ⟨(h.map p.1, h.map p.2), h.corpus_mem p hp, by simp [h.feat_comm]⟩

theorem forbidden_anti {S : Type u} {T : Type v} {n : Nat}
    {A : CSS S n} {B : CSS T n} (h : Hom A B) :
    ∀ x, forbidden B x → forbidden A x := by
  intro x hx hxA
  exact hx (U_subset h x hxA)

/-- Top of `Alg A` is 𝔉₂(A). -/
def top {S : Type u} {n : Nat} (A : CSS S n) : Alg A :=
  ⟨forbidden A, fun _ hx => hx⟩

/-- Meet, join, complement in `Alg A`. -/
def meet {S : Type u} {n : Nat} {A : CSS S n} (φ ψ : Alg A) : Alg A :=
  ⟨fun x => φ.1 x ∧ ψ.1 x, fun x hx => φ.2 x hx.1⟩

def join {S : Type u} {n : Nat} {A : CSS S n} (φ ψ : Alg A) : Alg A :=
  ⟨fun x => φ.1 x ∨ ψ.1 x, fun x hx => hx.elim (fun ha => φ.2 x ha) (fun hb => ψ.2 x hb)⟩

/-- Relative complement in 𝔉₂(A): x ∈ ¬φ iff x ∈ 𝔉₂(A) and x ∉ φ. -/
def compl {S : Type u} {n : Nat} {A : CSS S n} (φ : Alg A) : Alg A :=
  ⟨fun x => forbidden A x ∧ ¬ φ.1 x, fun x hx => hx.1⟩

/-- Theorem 3.1: the morphism action preserves the top element. -/
theorem AlgMap_top {S : Type u} {T : Type v} {n : Nat}
    {A : CSS S n} {B : CSS T n} (h : Hom A B) :
    AlgMap h (top A) = top B := by
  apply Subtype.ext
  funext x
  apply propext
  constructor
  · intro hx; exact hx.2
  · intro hx; exact ⟨forbidden_anti h x hx, hx⟩

theorem AlgMap_join {S : Type u} {T : Type v} {n : Nat}
    {A : CSS S n} {B : CSS T n} (h : Hom A B) (φ ψ : Alg A) :
    AlgMap h (join φ ψ) = join (AlgMap h φ) (AlgMap h ψ) := by
  apply Subtype.ext; funext x; apply propext; constructor
  · intro hx; exact hx.1.elim (fun a => Or.inl ⟨a, hx.2⟩) (fun b => Or.inr ⟨b, hx.2⟩)
  · intro hx
    refine ⟨hx.elim (fun a => Or.inl a.1) (fun b => Or.inr b.1), ?_⟩
    cases hx with
    | inl a => exact a.2
    | inr b => exact b.2

theorem AlgMap_meet {S : Type u} {T : Type v} {n : Nat}
    {A : CSS S n} {B : CSS T n} (h : Hom A B) (φ ψ : Alg A) :
    AlgMap h (meet φ ψ) = meet (AlgMap h φ) (AlgMap h ψ) := by
  apply Subtype.ext; funext x; apply propext; constructor
  · intro hx; exact ⟨⟨hx.1.1, hx.2⟩, ⟨hx.1.2, hx.2⟩⟩
  · intro hx; exact ⟨⟨hx.1.1, hx.2.1⟩, hx.1.2⟩

theorem AlgMap_compl {S : Type u} {T : Type v} {n : Nat}
    {A : CSS S n} {B : CSS T n} (h : Hom A B) (φ : Alg A) :
    AlgMap h (compl φ) = compl (AlgMap h φ) := by
  apply Subtype.ext; funext x; apply propext; constructor
  · intro hx
    exact ⟨hx.2, fun hφ => hx.1.2 hφ.1⟩
  · intro hx
    exact ⟨⟨forbidden_anti h x hx.1, fun hφ => hx.2 ⟨hφ, hx.1⟩⟩, hx.1⟩

/-- Identity morphism. -/
def idHom {S : Type u} {n : Nat} (A : CSS S n) : Hom A A where
  map := fun s => s
  feat_comm := fun _ => rfl
  corpus_mem := fun _ hp => hp

/-- Composition of morphisms. -/
def compHom {S : Type u} {T : Type v} {W : Type w} {n : Nat}
    {A : CSS S n} {B : CSS T n} {D : CSS W n}
    (g : Hom B D) (h : Hom A B) : Hom A D where
  map := fun s => g.map (h.map s)
  feat_comm := fun s => by rw [g.feat_comm, h.feat_comm]
  corpus_mem := fun p hp => g.corpus_mem _ (h.corpus_mem p hp)

theorem AlgMap_id {S : Type u} {n : Nat} (A : CSS S n) (φ : Alg A) :
    AlgMap (idHom A) φ = φ := by
  apply Subtype.ext; funext x; apply propext; constructor
  · intro hx; exact hx.1
  · intro hx; exact ⟨hx, φ.2 x hx⟩

theorem AlgMap_comp {S : Type u} {T : Type v} {W : Type w} {n : Nat}
    {A : CSS S n} {B : CSS T n} {D : CSS W n}
    (g : Hom B D) (h : Hom A B) (φ : Alg A) :
    AlgMap (compHom g h) φ = AlgMap g (AlgMap h φ) := by
  apply Subtype.ext; funext x; apply propext; constructor
  · intro hx
    exact ⟨⟨hx.1, forbidden_anti g x hx.2⟩, hx.2⟩
  · intro hx; exact ⟨hx.1.1, hx.2⟩

/-- Corollary 3.1.1: a larger corpus (same S, F) shrinks the forbidden set. -/
theorem forbidden_mono {S : Type u} {n : Nat} (A B : CSS S n)
    (hfeat : ∀ s, B.feat s = A.feat s)
    (h : ∀ p, p ∈ A.corpus → p ∈ B.corpus) :
    ∀ x, forbidden B x → forbidden A x := by
  intro x hx hxA
  rcases hxA with ⟨p, hp, hxp⟩
  subst hxp
  exact hx ⟨p, h p hp, by rw [hfeat p.1, hfeat p.2]⟩

/-- Unigram instance: observed feature vectors U₁ and forbidden vectors 𝔉₁. -/
def U1 {S : Type u} {n : Nat} (A : UniCSS S n) : (Fin n → Bool) → Prop :=
  fun x => ∃ s, s ∈ A.corpus ∧ x = A.feat s

def forbidden1 {S : Type u} {n : Nat} (A : UniCSS S n) : (Fin n → Bool) → Prop :=
  fun x => ¬ U1 A x

/-! ## BOC Axiom A counts
Coordinates: 0=ET, 1=α_CH, 2=ρ_rad, 3=ε_π, 4=ε_LU, 5=ν_π (π-nucleophile),
6=ν_LP. -/

/-- i-th 7-bit r-vector (bit j = coordinate j, j = 0..6). -/
def vec (i : Nat) : Fin 7 → Bool := fun j => Nat.testBit i j.val

/-- Axiom A violation: α_CH = 1 ∧ ν_π = 0 ∧ ε_LU = 0. -/
def violatesA (v : Fin 7 → Bool) : Bool := v 1 && !v 5 && !v 4

/-- 16 of the 128 r-vectors violate Axiom A (these are the 16 absent vectors
of the Axiom A family: three coordinates fixed, four free = Q₄). -/
theorem axiomA_count :
    ((List.range 128).filter (fun i => violatesA (vec i))).length = 16 := by
  native_decide

/-- The residual absent r-vector (bit pattern 1111010 =
ET=1, α_CH=1, ρ_rad=1, ε_π=1, ε_LU=0, ν_π=1, ν_LP=0). -/
def residualVec (v : Fin 7 → Bool) : Bool := v 0 && v 1 && v 2 && v 3 && !v 4 && v 5 && !v 6

/-- 17 absent r-vectors = 16 Axiom-A violators + the residual vector;
128 - 17 = 111 observed. -/
theorem boc_counts :
    ((List.range 128).filter
        (fun i => violatesA (vec i) || residualVec (vec i))).length = 17
    ∧ 128 - 17 = 111 := by
  constructor <;> native_decide

end Forb
