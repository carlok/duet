/-! # Eight implications that hold in every finite model and fail in an infinite one

Three pairs of laws from the census of pairs (REPORT, "Deep"), `·` = `f` and `∘` = `g`. The finite half is E's
(`notes/deep_fin.out`); this file is the infinite half. The models on trees are by Wenlin Zhang and Haobo Ma (ChronoAI; by email, Dec 2026);
the proofs here are ours. General proofs, no `decide` on tables, and no Mathlib.

* `pair407886234`: ordered full binary trees with leaves 0 and 1; refutes its three goals.
* `pair461635251`: the same trees, another `∘`; refutes its two goals.
* `pair471060994`: the argument for unordered trees with an identity adjoined, stated for every type with a
  commutative cancellative `p` that increases a size (unordered trees under "join" are one, sized by leaves).
* `pair471060994_nat`: a simpler model of the same pair, ℕ with `x ∘ y = x + y` and `x · y = |x − y|`.
* `pair407886234_nat`: the two operations exchanged, a model of the first pair that refutes goal 8030.
-/

namespace Duet.FiniteOnly

inductive Tree where
  | zero : Tree
  | one : Tree
  | node : Tree → Tree → Tree
deriving DecidableEq

open Tree

def size : Tree → Nat
  | zero => 1
  | one => 1
  | node a b => size a + size b + 1

theorem ne_of_size {a b : Tree} (h : size a ≠ size b) : a ≠ b := fun e => h (e ▸ rfl)

/-! ## Pair 407886234 -/

/-- `(a·b)∘0 = a·b`, `(a·b)∘b = a·0`, `b∘(a·b) = a`, and 0 otherwise. -/
def g₁ (x y : Tree) : Tree :=
  match x, y with
  | node a b, zero => node a b
  | node a b, one => if b = one then node a zero else zero
  | node a b, node c d => if b = node c d then node a zero else if d = node a b then c else zero
  | zero, node c d => if d = zero then c else zero
  | one, node c d => if d = one then c else zero
  | _, _ => zero

theorem g₁_zero (a b : Tree) : g₁ (node a b) zero = node a b := rfl

theorem g₁_right (a b : Tree) : g₁ (node a b) b = node a zero := by
  cases b <;> simp [g₁]

theorem g₁_left (a b : Tree) : g₁ b (node a b) = a := by
  cases b with
  | zero => simp [g₁]
  | one => simp [g₁]
  | node c d =>
    have h : d ≠ node a (node c d) := ne_of_size (by simp only [size]; omega)
    simp [g₁, h]

theorem g₁_self (x : Tree) : g₁ x x = zero := by
  cases x with
  | zero => rfl
  | one => rfl
  | node a b =>
    have h : b ≠ node a b := ne_of_size (by simp only [size]; omega)
    simp [g₁, h]

theorem pair407886234 :
    (∀ x y, node x (g₁ x x) = g₁ (node x y) y) ∧
    (∀ x y z, g₁ x (g₁ (node y x) (g₁ z z)) = y) ∧
    (¬ ∀ x y z, node (node x x) y = node (node z z) y) ∧
    (¬ ∀ x y, g₁ x (node y (g₁ x (g₁ x x))) = y) ∧
    (¬ ∀ x y, g₁ x (node y (node (g₁ x x) x)) = y) := by
  refine ⟨fun x y => ?_, fun x y z => ?_, fun h => ?_, fun h => ?_, fun h => ?_⟩
  · rw [g₁_self, g₁_right]
  · rw [g₁_self, g₁_zero, g₁_left]
  · exact absurd (h one one zero) (by decide)
  · exact absurd (h one one) (by decide)
  · exact absurd (h one one) (by decide)

/-! ## Pair 461635251 -/

/-- `x∘((y·(z·x))·z) = y`, and 0 otherwise. -/
def g₂ (x w : Tree) : Tree :=
  match w with
  | node (node y (node z x')) z' => if z' = z ∧ x' = x then y else zero
  | _ => zero

theorem g₂_rule (x y z : Tree) : g₂ x (node (node y (node z x)) z) = y := by simp [g₂]

/-- `∘` is 0 unless its second argument matches the rule. -/
theorem g₂_else {x w : Tree} (h : ∀ y z, w ≠ node (node y (node z x)) z) : g₂ x w = zero := by
  unfold g₂
  split
  · rename_i y z x' z'
    split
    · rename_i e
      exact absurd (by rw [e.1, e.2]) (h y z)
    · rfl
  · rfl

theorem pair461635251 :
    (∀ x y, g₂ (node x y) x = g₂ x (node x y)) ∧
    (∀ x y z, g₂ x (node (node y (node z x)) z) = y) ∧
    (¬ ∀ x, node (node x (node x x)) x = g₂ x x) ∧
    (¬ ∀ x y, g₂ (g₂ x y) (g₂ (g₂ y x) y) = y) := by
  refine ⟨fun x y => ?_, g₂_rule, fun h => ?_, fun h => ?_⟩
  · rw [g₂_else, g₂_else]
    · intro u z e
      injection e with e₁ _
      have := congrArg size e₁
      simp only [size] at this
      omega
    · intro u z e
      have := congrArg size e
      simp only [size] at this
      omega
  · exact absurd (h one) (by decide)
  · exact absurd (h one one) (by decide)

/-! ## Pair 471060994 -/

section Join

variable {α : Type} (p : α → α → α)

/-- `p` with an identity (`none`, the email's 0) adjoined. -/
def join : Option α → Option α → Option α
  | none, y => y
  | x, none => x
  | some x, some y => some (p x y)

open Classical in
/-- `x·y = w` when `x = y∘w` or `y = x∘w`, and 0 otherwise; 0 is an identity. -/
noncomputable def cut : Option α → Option α → Option α
  | none, y => y
  | x, none => x
  | some x, some y =>
    if h : ∃ w, x = p y w ∨ y = p x w then some h.choose else none

variable {p}

theorem cut_eq (s : α → Nat) (hs : ∀ x y, s x < s (p x y)) (hc : ∀ x y z, p x y = p x z → y = z)
    {x y w : α} (h : x = p y w ∨ y = p x w) : cut p (some x) (some y) = some w := by
  have hex : ∃ w, x = p y w ∨ y = p x w := ⟨w, h⟩
  have hw := hex.choose_spec
  simp only [cut, dite_eq_left hex]
  congr 1
  generalize hex.choose = v at hw
  have h1 := hs y w; have h2 := hs x w; have h3 := hs y v; have h4 := hs x v
  rcases h with h | h <;> rcases hw with hw | hw
  · exact hc y v w (hw ▸ h)
  · rw [← h] at h1; rw [← hw] at h4; omega
  · rw [← h] at h2; rw [← hw] at h3; omega
  · exact hc x v w (hw ▸ h)

theorem cut_self (s : α → Nat) (hs : ∀ x y, s x < s (p x y)) (x : Option α) : cut p x x = none := by
  cases x with
  | none => rfl
  | some x =>
    have : ¬ ∃ w, x = p x w ∨ x = p x w := by
      rintro ⟨w, h | h⟩ <;> (have := hs x w; rw [← h] at this; omega)
    simp only [cut, dite_eq_right this]

open Classical in
theorem cut_comm (x y : Option α) : cut p x y = cut p y x := by
  cases x with
  | none => cases y <;> rfl
  | some x =>
    cases y with
    | none => rfl
    | some y =>
      have e : (fun w => x = p y w ∨ y = p x w) = (fun w => y = p x w ∨ x = p y w) :=
        funext fun w => propext Or.comm
      show (if h : ∃ w, (fun w => x = p y w ∨ y = p x w) w then some h.choose else none) =
        (if h : ∃ w, (fun w => y = p x w ∨ x = p y w) w then some h.choose else none)
      rw [e]

theorem join_comm (hp : ∀ x y, p x y = p y x) (x y : Option α) : join p x y = join p y x := by
  cases x <;> cases y <;> simp only [join]
  rw [hp]

theorem cut_join (s : α → Nat) (hs : ∀ x y, s x < s (p x y)) (hp : ∀ x y, p x y = p y x)
    (hc : ∀ x y z, p x y = p x z → y = z) (y z : Option α) : cut p (join p y z) z = y := by
  cases z with
  | none => cases y <;> rfl
  | some z =>
    cases y with
    | none => exact cut_self s hs (some z)
    | some y => exact cut_eq s hs hc (Or.inl (hp y z))

theorem pair471060994 [Inhabited α] (s : α → Nat) (hs : ∀ x y, s x < s (p x y))
    (hp : ∀ x y, p x y = p y x) (hc : ∀ x y z, p x y = p x z → y = z) :
    (∀ x y z, join p (cut p x y) z = join p z (cut p y x)) ∧
    (∀ x y z, cut p (cut p x x) (cut p (join p y z) z) = y) ∧
    (¬ ∀ x y z, join p x (join p (join p y (join p z y)) z) = x) ∧
    (¬ ∀ x y, join p (join p (cut p x x) y) (join p x y) = x) ∧
    (¬ ∀ x y z, join p (cut p (join p x (join p x y)) y) z = z) := by
  refine ⟨fun x y z => ?_, fun x y z => ?_, fun h => ?_, fun h => ?_, fun h => ?_⟩
  · rw [cut_comm x y, join_comm hp]
  · rw [cut_self s hs, cut_join s hs hp hc]; rfl
  · have e := h (some default) (some default) (some default)
    simp only [join, Option.some.injEq] at e
    have := congrArg s e
    have := hs default (p (p default (p default default)) default)
    omega
  · have e := h (some default) (some default)
    rw [cut_self s hs] at e
    simp only [join, Option.some.injEq] at e
    have := congrArg s e
    have := hs default (p default default)
    omega
  · have e := h (some default) (some default) (some default)
    simp only [join] at e
    rw [cut_eq s hs hc (w := p default default) (Or.inl rfl)] at e
    simp only [Option.some.injEq] at e
    have := congrArg s e
    have := hs default default
    have := hs (p default default) default
    omega

end Join

/-! ## The same on numbers -/

/-- `|x − y|` on ℕ. -/
def dist (x y : Nat) : Nat := (x - y) + (y - x)

theorem pair471060994_nat :
    (∀ x y z : Nat, dist x y + z = z + dist y x) ∧
    (∀ x y z : Nat, dist (dist x x) (dist (y + z) z) = y) ∧
    (¬ ∀ x y z : Nat, x + ((y + (z + y)) + z) = x) ∧
    (¬ ∀ x y : Nat, (dist x x + y) + (x + y) = x) ∧
    (¬ ∀ x y z : Nat, dist (x + (x + y)) y + z = z) := by
  unfold dist
  refine ⟨fun x y z => by omega, fun x y z => by omega, fun h => ?_, fun h => ?_, fun h => ?_⟩
  · exact absurd (h 1 1 1) (by omega)
  · exact absurd (h 1 1) (by omega)
  · exact absurd (h 1 1 1) (by omega)

theorem pair407886234_nat :
    (∀ x y : Nat, x + dist x x = dist (x + y) y) ∧
    (∀ x y z : Nat, dist x (dist (y + x) (dist z z)) = y) ∧
    (¬ ∀ x y z : Nat, (x + x) + y = (z + z) + y) := by
  unfold dist
  refine ⟨fun x y => by omega, fun x y z => by omega, fun h => ?_⟩
  exact absurd (h 1 1 0) (by omega)

end Duet.FiniteOnly
