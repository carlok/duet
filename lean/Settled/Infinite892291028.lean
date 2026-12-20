/-
Pair 892291028.  Carrier Nat, x · y = x - 2 (truncated), x ∘ y = y + 1.
A : x · ((y · z) ∘ x) = x · z
B : (x ∘ (y ∘ z)) · (y · z) = z
-/
namespace M892291028

def f (x _y : Nat) : Nat := x - 2
def g (_x y : Nat) : Nat := y + 1

theorem A_holds : ∀ x y z : Nat, f x (g (f y z) x) = f x z := fun _ _ _ => rfl

theorem B_holds : ∀ x y z : Nat, f (g x (g y z)) (f y z) = z := fun _ _ _ => rfl

theorem not_L47212 : ¬ ∀ x : Nat, g (f x x) (f (g x x) x) = x := by
  intro h
  exact absurd (h 0) (by decide)

theorem not_L47275 : ¬ ∀ x y : Nat, g (f x y) (f (g x y) x) = y := by
  intro h
  exact absurd (h 0 0) (by decide)

end M892291028

#print axioms M892291028.A_holds
#print axioms M892291028.B_holds
#print axioms M892291028.not_L47212
#print axioms M892291028.not_L47275


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f x (g (f y z) x)) = (f x z)
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (g x (g y z)) (f y z)) = z
def L47212 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (g (f x x) (f (g x x) x)) = x
theorem settled_47212 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L47212 f g :=
  ⟨_, _, _, @M892291028.A_holds, @M892291028.B_holds, @M892291028.not_L47212⟩
#print axioms settled_47212
def L47275 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g (f x y) (f (g x y) x)) = y
theorem settled_47275 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L47275 f g :=
  ⟨_, _, _, @M892291028.A_holds, @M892291028.B_holds, @M892291028.not_L47275⟩
#print axioms settled_47275
end CensusCheck
