/-! Pair 961942284 on three copies of the natural numbers: the element `(c, n)` has colour `c`.
    `x · y` depends only on the colour of `x`: `x · (c, n+1) = (c, n)`, `x · (0, 0)` is `(1, 0)` when `x` has
    colour 0 and `(2, 0)` otherwise, and `x · (1, 0) = x · (2, 0) = (0, 0)`.
    `y ∘ x = x` when `y ≠ x`, and `(c, n) ∘ (c, n) = (c, n+1)`. -/
namespace S961942284

abbrev M := Fin 3 × Nat

/-- `x · y` -/
def f (x y : M) : M :=
  match y with
  | (c, n + 1) => (c, n)
  | (c, 0) => if c = 0 then (if x.1 = 0 then (1, 0) else (2, 0)) else (0, 0)

/-- `x ∘ y` -/
def g (x y : M) : M := if x = y then (y.1, y.2 + 1) else y

theorem g_colour (x y : M) : (g x y).1 = y.1 := by
  unfold g; split <;> rfl

theorem f_colour {x x' : M} (h : x.1 = x'.1) (y : M) : f x y = f x' y := by
  unfold f; rw [h]

theorem f_ne (x y : M) : y ≠ f x y := by
  obtain ⟨c, n⟩ := y
  cases n with
  | succ n =>
    intro e
    have := congrArg Prod.snd e
    simp only [f] at this
    omega
  | zero =>
    intro e
    have e1 := congrArg Prod.fst e
    simp only [f] at e1
    split at e1
    · rename_i c0
      subst c0
      split at e1 <;> exact absurd e1 (by decide)
    · rename_i c0
      exact c0 e1

theorem A_holds : ∀ x y z, f x y = g y (f (g z x) y) := by
  intro x y z
  rw [f_colour (g_colour z x) y]
  unfold g
  rw [ite_eq_right (f_ne x y)]

theorem g_twice (x y : M) : g x (g y x) = (x.1, x.2 + 1) := by
  by_cases h : y = x
  · subst h
    have e : g y y = (y.1, y.2 + 1) := by simp [g]
    have n : y ≠ (y.1, y.2 + 1) := by
      intro k
      have := congrArg Prod.snd k
      simp only at this
      omega
    rw [e]
    unfold g
    rw [ite_eq_right n]
  · have e : g y x = x := by unfold g; rw [ite_eq_right h]
    rw [e]
    simp [g]

theorem B_holds : ∀ x y, f (f x y) (g x (g y x)) = x := by
  intro x y
  rw [g_twice]
  rfl

theorem not_L22649 : ¬ ∀ x, f (f (f x x) x) x = f x x := by
  intro h
  exact absurd (h (0, 0)) (by decide)

end S961942284

#print axioms S961942284.A_holds
#print axioms S961942284.B_holds
#print axioms S961942284.not_L22649


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f x y) = (g y (f (g z x) y))
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f (f x y) (g x (g y x))) = x
def L22649 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (f (f (f x x) x) x) = (f x x)
theorem settled_22649 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L22649 f g :=
  ⟨_, _, _, @S961942284.A_holds, @S961942284.B_holds, @S961942284.not_L22649⟩
#print axioms settled_22649
end CensusCheck
