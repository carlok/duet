/-! # Pair 2398320052 (laws 10369 and 6835): an infinite model

A: ((x ∘ x) · y) ∘ (y ∘ x) = x      B: (((x · y) · x) ∘ z) ∘ x = z
`f` is `·`, `g` is `∘`. The carrier is the set of terms over one atom `e` and two free binary constructors `P`, `G`.
`·` is the free constructor `P`; `a ∘ b` is `G a b` except in the two shapes that the laws force:
`G (P (P b w) b) z ∘ b = z` and `P (G x x) y ∘ (y ∘ x) = x`. -/

namespace P2398320052

inductive T where
  | e : T
  | P : T → T → T
  | G : T → T → T
deriving DecidableEq

open T

def size : T → Nat
  | e => 1
  | P a b => size a + size b + 1
  | G a b => size a + size b + 1

def f (x y : T) : T := P x y

def g : T → T → T
  | G (P (P b₁ w) b₂) z, b => if b = b₁ ∧ b = b₂ then z else G (G (P (P b₁ w) b₂) z) b
  | P (G x x') y, b => if x = x' ∧ g y x = b then x else G (P (G x x') y) b
  | a, b => G a b

/-- A product is the default, or smaller than the left factor. -/
theorem g_shape (a b : T) : g a b = G a b ∨ size (g a b) < size a := by
  unfold g
  split
  · split
    · right; simp only [size]; omega
    · left; rfl
  · split
    · right; simp only [size]; omega
    · left; rfl
  · left; rfl

/-- Squares are always the default. -/
theorem g_self (a : T) : g a a = G a a := by
  unfold g
  split
  · rename_i b₁ w b₂ z
    split
    case isFalse => rfl
    rename_i h
    replace h := h.1
    have := congrArg size h
    simp only [size] at this
    omega
  · rename_i x x' y
    split
    case isFalse => rfl
    rename_i h
    replace h := h.2
    rcases g_shape y x with h' | h'
    · rw [h'] at h; exact T.noConfusion h
    · rw [h] at h'
      simp only [size] at h'
      omega
  · rfl

theorem A_holds : ∀ x y : T, g (f (g x x) y) (g y x) = x := by
  intro x y
  rw [g_self]
  simp [f, g]

theorem B_holds : ∀ x y z : T, g (g (f (f x y) x) z) x = z := by
  intro x y z
  simp [f, g]

theorem not_L10369 : ¬ ∀ x y : T, f x (f y (g y y)) = g y y :=
  fun h => absurd (h e e) (by decide)

theorem not_L6835 : ¬ ∀ x y : T, g (f x y) y = g y (f x y) :=
  fun h => absurd (h e e) (by decide)

end P2398320052

#print axioms P2398320052.A_holds
#print axioms P2398320052.B_holds
#print axioms P2398320052.not_L10369
#print axioms P2398320052.not_L6835


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g (f (g x x) y) (g y x)) = x
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (g (g (f (f x y) x) z) x) = z
def L10369 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f x (f y (g y y))) = (g y y)
theorem settled_10369 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L10369 f g :=
  ⟨_, _, _, @P2398320052.A_holds, @P2398320052.B_holds, @P2398320052.not_L10369⟩
#print axioms settled_10369
def L6835 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g (f x y) y) = (g y (f x y))
theorem settled_6835 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L6835 f g :=
  ⟨_, _, _, @P2398320052.A_holds, @P2398320052.B_holds, @P2398320052.not_L6835⟩
#print axioms settled_6835
end CensusCheck
