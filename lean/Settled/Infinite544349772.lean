/-! # Pair 544349772 (laws 23978, 25805 and 25794): an infinite model

A: (x · y) · z = (y · x) · z      B: x · (x ∘ (y ∘ (y · z))) = z
`f` is `·`, `g` is `∘`. The carrier is ℕ × ℕ. The first coordinate of `x · y` is the distance |q − r| of the first
coordinates, a commutative operation whose translations are onto but not one-to-one. The second coordinate makes every
left translation of `·` a bijection, which depends only on the first coordinate of the left factor. `∘` is the left
division of `·`. -/

namespace P544349772

abbrev M := Nat × Nat

def f (x y : M) : M :=
  if y.1 < x.1 then (x.1 - y.1, 2 * y.2 + 1)
  else if x.1 < y.1 ∧ y.1 ≤ 2 * x.1 then (y.1 - x.1, 2 * y.2)
  else (y.1 - x.1, y.2)

def g (x y : M) : M :=
  if 0 < y.1 ∧ y.1 ≤ x.1 then
    if y.2 % 2 = 0 then (x.1 + y.1, y.2 / 2) else (x.1 - y.1, y.2 / 2)
  else (x.1 + y.1, y.2)

/-- `∘` is the left division of `·`, on both sides. -/
theorem f_g (x y : M) : f x (g x y) = y := by
  obtain ⟨q, i⟩ := x
  obtain ⟨r, j⟩ := y
  simp only [f, g]
  grind

theorem g_f (x y : M) : g x (f x y) = y := by
  obtain ⟨q, i⟩ := x
  obtain ⟨r, j⟩ := y
  simp only [f, g]
  grind

/-- The first coordinate of a product is the distance. -/
theorem f_fst (x y : M) : (f x y).1 = (x.1 - y.1) + (y.1 - x.1) := by
  unfold f
  repeat' split
  all_goals simp only
  all_goals omega

/-- A left translation depends only on the first coordinate. -/
theorem f_congr {x x' : M} (h : x.1 = x'.1) (y : M) : f x y = f x' y := by
  simp only [f, h]

theorem A_holds : ∀ x y z : M, f (f x y) z = f (f y x) z := by
  intro x y z
  apply f_congr
  rw [f_fst, f_fst]
  omega

theorem B_holds : ∀ x y z : M, f x (g x (g y (f y z))) = z := by
  intro x y z
  rw [g_f, f_g]

theorem not_L23978 : ¬ ∀ x y z : M, f (g (g x y) y) z = f x z :=
  fun h => absurd (h (2, 0) (1, 1) (0, 0)) (by decide)

theorem not_L25805 : ¬ ∀ x y z : M, g (g (g x y) y) z = g x z :=
  fun h => absurd (h (2, 0) (1, 1) (0, 0)) (by decide)

theorem not_L25794 : ¬ ∀ x y : M, g (g (g x y) y) y = g x y :=
  fun h => absurd (h (2, 0) (1, 1)) (by decide)

end P544349772

#print axioms P544349772.A_holds
#print axioms P544349772.B_holds
#print axioms P544349772.not_L23978
#print axioms P544349772.not_L25805
#print axioms P544349772.not_L25794


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (f x y) z) = (f (f y x) z)
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f x (g x (g y (f y z)))) = z
def L23978 {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (g (g x y) y) z) = (f x z)
theorem settled_23978 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L23978 f g :=
  ⟨_, _, _, @P544349772.A_holds, @P544349772.B_holds, @P544349772.not_L23978⟩
#print axioms settled_23978
def L25805 {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (g (g (g x y) y) z) = (g x z)
theorem settled_25805 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L25805 f g :=
  ⟨_, _, _, @P544349772.A_holds, @P544349772.B_holds, @P544349772.not_L25805⟩
#print axioms settled_25805
def L25794 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g (g (g x y) y) y) = (g x y)
theorem settled_25794 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L25794 f g :=
  ⟨_, _, _, @P544349772.A_holds, @P544349772.B_holds, @P544349772.not_L25794⟩
#print axioms settled_25794
end CensusCheck
