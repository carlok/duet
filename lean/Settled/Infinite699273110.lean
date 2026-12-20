/-
Pair 699273110. Carrier Nat, x · y = 0 (constant).
x ∘ 0 = x - 1 for x ≥ 1 and 0 ∘ 0 = 1; x ∘ y = x + 1 for y ≥ 1.
-/

namespace P699273110

/-- `x · y` -/
def f (_ _ : Nat) : Nat := 0

/-- `x ∘ y` -/
def g (x y : Nat) : Nat := if y = 0 then (if x = 0 then 1 else x - 1) else x + 1

/-- x · (y ∘ (y · z)) = y · x -/
theorem A_holds : ∀ x y z : Nat, f x (g y (f y z)) = f y x := by
  intro x y z
  rfl

/-- (x ∘ (y ∘ y)) ∘ (z · y) = x -/
theorem B_holds : ∀ x y z : Nat, g (g x (g y y)) (f z y) = x := by
  intro x y z
  have h : g y y ≠ 0 := by
    unfold g
    split <;> (try split) <;> omega
  have h1 : g x (g y y) = x + 1 := by
    generalize g y y = w at h
    unfold g
    rw [ite_eq_right h]
  rw [h1]
  show g (x + 1) 0 = x
  unfold g
  rw [ite_eq_left rfl, ite_eq_right (by omega)]
  omega

/-- (x ∘ (y · y)) ∘ (z · y) = x fails -/
theorem not_L51182 : ¬ ∀ x y z : Nat, g (g x (f y y)) (f z y) = x := by
  intro h
  exact absurd (h 2 0 0) (by decide)

/-- (x ∘ (y · y)) ∘ (z · x) = x fails -/
theorem not_L51178 : ¬ ∀ x y z : Nat, g (g x (f y y)) (f z x) = x := by
  intro h
  exact absurd (h 2 0 0) (by decide)

/-- (x ∘ (y · x)) ∘ (z · x) = x fails -/
theorem not_L51141 : ¬ ∀ x y z : Nat, g (g x (f y x)) (f z x) = x := by
  intro h
  exact absurd (h 2 0 0) (by decide)

end P699273110

#print axioms P699273110.A_holds
#print axioms P699273110.B_holds
#print axioms P699273110.not_L51182
#print axioms P699273110.not_L51178
#print axioms P699273110.not_L51141


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f x (g y (f y z))) = (f y x)
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (g (g x (g y y)) (f z y)) = x
def L51182 {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (g (g x (f y y)) (f z y)) = x
theorem settled_51182 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L51182 f g :=
  ⟨_, _, _, @P699273110.A_holds, @P699273110.B_holds, @P699273110.not_L51182⟩
#print axioms settled_51182
def L51178 {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (g (g x (f y y)) (f z x)) = x
theorem settled_51178 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L51178 f g :=
  ⟨_, _, _, @P699273110.A_holds, @P699273110.B_holds, @P699273110.not_L51178⟩
#print axioms settled_51178
def L51141 {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (g (g x (f y x)) (f z x)) = x
theorem settled_51141 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L51141 f g :=
  ⟨_, _, _, @P699273110.A_holds, @P699273110.B_holds, @P699273110.not_L51141⟩
#print axioms settled_51141
end CensusCheck
