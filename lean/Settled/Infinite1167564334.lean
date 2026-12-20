/-
Pair 1167564334.
A : (x ∘ y) ∘ (x · x) = y ∘ y
B : ((x ∘ y) ∘ z) · (y · y) = y
Carrier: terms over two atoms a0, a1 with a free unary S and a free binary N.
x ∘ S u = N v v if x = N u v, and a0 otherwise;   x ∘ y = N x y if y is not an S.
x · x = S x;  m · S y = y for m ≠ S y, except at two places that B never reaches.
-/
namespace M1167564334

inductive T where
  | a0 : T
  | a1 : T
  | S : T → T
  | N : T → T → T
  deriving DecidableEq

open T

def g (x y : T) : T :=
  match y with
  | S u => match x with
    | N u' v => if u' = u then N v v else a0
    | _ => a0
  | _ => N x y

def f (x y : T) : T :=
  if x = y then S x else
  match y with
  | S v => if v = a1 ∧ (x = N a0 a0 ∨ x = N (N a0 a0) a0) then a0 else v
  | _ => a0

theorem fdiag (x : T) : f x x = S x := by simp [f]

theorem N_ne_right : ∀ (b a : T), N a b ≠ b := by
  intro b
  induction b with
  | a0 => intro a h; cases h
  | a1 => intro a h; cases h
  | S _ _ => intro a h; cases h
  | N c d _ ihd => intro a h; injection h with h1 h2; exact ihd c h2

/-- the values of ∘ are never an S -/
theorem g_ne_S (x y u : T) : g x y ≠ S u := by
  unfold g
  split
  · split
    · split <;> intro h <;> cases h
    · intro h; cases h
  · intro h; cases h

theorem A_holds : ∀ x y : T, g (g x y) (f x x) = g y y := by
  intro x y
  rw [fdiag]
  cases y with
  | a0 => simp [g]
  | a1 => simp [g]
  | N c d => simp [g]
  | S u =>
    cases x with
    | a0 => simp [g]
    | a1 => simp [g]
    | S _ => simp [g]
    | N u' v =>
      by_cases h : u' = u
      · have h2 : ¬ v = N u v := fun e => N_ne_right v u e.symm
        simp [g, h, h2]
      · simp [g, h]

/-- the two exceptional elements are not of the form (x ∘ a1) ∘ z -/
theorem exc (x z : T) : ¬ (g (g x a1) z = N a0 a0 ∨ g (g x a1) z = N (N a0 a0) a0) := by
  have h1 : g x a1 = N x a1 := rfl
  rw [h1]
  cases z with
  | a0 => simp [g]
  | a1 => simp [g]
  | N c d => simp [g]
  | S u => by_cases h : x = u <;> simp [g, h]

theorem B_holds : ∀ x y z : T, f (g (g x y) z) (f y y) = y := by
  intro x y z
  rw [fdiag]
  unfold f
  rw [ite_eq_right (g_ne_S _ _ _)]
  show (if y = a1 ∧ _ then a0 else y) = y
  by_cases hy : y = a1
  · subst hy
    rw [ite_eq_right (fun h => exc x z h.2)]
  · rw [ite_eq_right (fun h => hy h.1)]

theorem not_L53144 : ¬ ∀ x y z : T, f (g (g x x) y) (f z z) = z := by
  intro h
  exact absurd (h a0 a0 a1) (by decide)

theorem not_L1942 : ¬ ∀ x y : T, f (g x x) (f y y) = y := by
  intro h
  exact absurd (h a0 a1) (by decide)

end M1167564334

#print axioms M1167564334.A_holds
#print axioms M1167564334.B_holds
#print axioms M1167564334.not_L53144
#print axioms M1167564334.not_L1942


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g (g x y) (f x x)) = (g y y)
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (g (g x y) z) (f y y)) = y
def L53144 {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (g (g x x) y) (f z z)) = z
theorem settled_53144 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L53144 f g :=
  ⟨_, _, _, @M1167564334.A_holds, @M1167564334.B_holds, @M1167564334.not_L53144⟩
#print axioms settled_53144
def L1942 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f (g x x) (f y y)) = y
theorem settled_1942 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L1942 f g :=
  ⟨_, _, _, @M1167564334.A_holds, @M1167564334.B_holds, @M1167564334.not_L1942⟩
#print axioms settled_1942
end CensusCheck
