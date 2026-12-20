/-! Pair 404263500 on the natural numbers: `x ∘ y = x + y + 1`, and `x · y` undoes `∘` where it has to.
    A holds because `·` is commutative. -/
namespace S404263500

/-- `x · y` -/
def f (x y : Nat) : Nat :=
  if 2 * x + 2 ≤ y then y - x - 1 else if 2 * y + 2 ≤ x then x - y - 1 else 0

/-- `x ∘ y` -/
def g (x y : Nat) : Nat := x + y + 1

theorem A_holds : ∀ x y z, f (g x y) z = f z (g x y) := by
  intro x y z
  unfold f g
  repeat' split
  all_goals omega

theorem B_holds : ∀ x y, f x (g x (g x y)) = g x y := by
  intro x y
  unfold f g
  repeat' split
  all_goals omega

theorem not_L15138 : ¬ ∀ x, g x (f (g x x) x) = g x x := by
  intro h
  exact absurd (h 1) (by decide)

end S404263500

#print axioms S404263500.A_holds
#print axioms S404263500.B_holds
#print axioms S404263500.not_L15138


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (g x y) z) = (f z (g x y))
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f x (g x (g x y))) = (g x y)
def L15138 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (g x (f (g x x) x)) = (g x x)
theorem settled_15138 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L15138 f g :=
  ⟨_, _, _, @S404263500.A_holds, @S404263500.B_holds, @S404263500.not_L15138⟩
#print axioms settled_15138
end CensusCheck
