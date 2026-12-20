/-! Pair 1595417363, `·` = `f`, `∘` = `g`. Carrier: terms over one generator `o` and two free binary constructors
`f` (this is `·`) and `d`. `g u v` is the value forced by `(x·y)∘(z·(y∘x)) = x` or `x∘(x·(y·(y∘x))) = x` when one of
them matches, and the free term `d u v` otherwise. The two rules never disagree (`key`). -/
namespace Pair1595417363

inductive T where
  | o : T
  | f : T → T → T
  | d : T → T → T
deriving DecidableEq

open T

def size : T → Nat
  | o => 1
  | f a b => size a + size b + 1
  | d a b => size a + size b + 1

def g : T → T → T
  | f x y, f z w =>
    if g y x = w then x else
      match w with
      | f y' w' => if z = f x y ∧ g y' (f x y) = w' then f x y else d (f x y) (f z (f y' w'))
      | w => d (f x y) (f z w)
  | o, f z (f y' w') => if z = o ∧ g y' o = w' then o else d o (f z (f y' w'))
  | d p q, f z (f y' w') => if z = d p q ∧ g y' (d p q) = w' then d p q else d (d p q) (f z (f y' w'))
  | u, v => d u v
termination_by u v => size u + size v
decreasing_by all_goals simp only [size]; omega

theorem g_cases (u v : T) :
    (∃ x y z, u = f x y ∧ v = f z (g y x) ∧ g u v = x) ∨
    (∃ y, v = f u (f y (g y u)) ∧ g u v = u) ∨ g u v = d u v := by
  generalize hr : g u v = r
  unfold g at hr
  split at hr
  · rename_i x y z w
    split at hr
    · rename_i h
      exact Or.inl ⟨x, y, z, rfl, by rw [h], hr.symm⟩
    · split at hr
      · rename_i y' w' _
        split at hr
        · rename_i h
          exact Or.inr (Or.inl ⟨y', by rw [h.1, h.2], hr.symm⟩)
        · exact Or.inr (Or.inr hr.symm)
      · exact Or.inr (Or.inr hr.symm)
  · rename_i z y' w'
    split at hr
    · rename_i h
      exact Or.inr (Or.inl ⟨y', by rw [h.1, h.2], hr.symm⟩)
    · exact Or.inr (Or.inr hr.symm)
  · rename_i p q z y' w'
    split at hr
    · rename_i h
      exact Or.inr (Or.inl ⟨y', by rw [h.1, h.2], hr.symm⟩)
    · exact Or.inr (Or.inr hr.symm)
  · exact Or.inr (Or.inr hr.symm)

theorem size_pos (a : T) : 0 < size a := by cases a <;> simp only [size] <;> omega

/-- `l∘l` is never `l`. -/
theorem g_self_ne (l : T) : g l l ≠ l := fun h => by
  rcases g_cases l l with ⟨x, y, z, e1, _, e3⟩ | ⟨y, e1, _⟩ | e
  · rw [h] at e3
    have := congrArg size (e1.trans (by rw [← e3])); simp only [size] at this; omega
  · have := congrArg size e1; simp only [size] at this; omega
  · have := congrArg size (h.symm.trans e); simp only [size] at this; omega

/-- The two rules never apply to the same product. -/
theorem key (a b y : T) : g b a ≠ f y (g y (f a b)) := fun h => by
  -- `b` is a product by `·`, and it is larger than `y` and `c = y∘(a·b)`
  have hb : (∃ p q, b = f p q) ∧ size y + size (g y (f a b)) < size b := by
    rcases g_cases b a with ⟨p, q, z, e1, _, e3⟩ | ⟨y', _, e⟩ | e
    · rw [h] at e3
      refine ⟨⟨p, q, e1⟩, ?_⟩
      have h1 := congrArg size e1
      have h2 := congrArg size e3
      simp only [size] at h1 h2; omega
    · rw [h] at e
      refine ⟨⟨_, _, e.symm⟩, ?_⟩
      have h2 := congrArg size e
      simp only [size] at h2; omega
    · rw [h] at e; cases e
  obtain ⟨⟨p, q, hb1⟩, hb2⟩ := hb
  rcases g_cases y (f a b) with ⟨p', q', z', e1, e2, e3⟩ | ⟨y'', e1, e2⟩ | e
  · -- first rule for `y∘(a·b)`: then `b = q'∘p'`, too large
    injection e2 with _ e2
    have h1 := congrArg size e1
    have h2 := congrArg size e2
    have h3 := size_pos p'
    simp only [size] at h1
    rcases g_cases q' p' with ⟨_, _, _, e4, _, e5⟩ | ⟨_, _, e5⟩ | e5
    · rw [e5] at h2
      have h4 := congrArg size e4; simp only [size] at h4; omega
    · rw [e5] at h2; omega
    · rw [← e2, hb1] at e5; cases e5
  · -- second rule: `a = y`
    injection e1 with ha e1
    subst ha
    rw [e2] at h hb2
    rcases g_cases b a with ⟨p1, q1, z, e3, e4, e5⟩ | ⟨y', e, _⟩ | e
    · rw [h] at e5
      rw [e3] at e1
      injection e1 with e6 e7
      subst e6
      subst e5
      -- `q1 = (a·a)∘a`, `a = z·(q1∘(a·a))`
      rcases g_cases (f a a) a with ⟨x, w, z2, e8, e9, e10⟩ | ⟨w, e8, _⟩ | e8
      · injection e8 with e11 e12
        rw [← e11] at e10; rw [← e12, ← e11] at e9; clear e11 e12
        rw [e10] at e7
        subst e7
        -- here `q1 = a = z2·(a∘a)`, so `a = l·l` with `l = a∘a`, and the rule gives `l∘l = l`
        rcases g_cases q1 q1 with ⟨l, r, z', e1, e2, e3⟩ | ⟨w, e1, _⟩ | e1
        · have e6 := e9.symm.trans e1
          injection e6 with _ e6
          have e7 := e1.symm.trans e2
          injection e7 with _ e7
          have e8 : r = l := e6.symm.trans e3
          rw [e8] at e7
          exact g_self_ne l e7.symm
        · have := congrArg size e1; simp only [size] at this; omega
        · rw [e1] at e9
          have := congrArg size e9; simp only [size] at this; omega
      · have := congrArg size e8; simp only [size] at this; omega
      · rw [e8] at e7
        subst e7
        rcases g_cases (d (f a a) a) (f a a) with ⟨_, _, _, e9, _⟩ | ⟨_, e9, _⟩ | e9
        · cases e9
        · injection e9 with e9 _
          have := congrArg size e9; simp only [size] at this; omega
        · rw [e9] at e4
          have := congrArg size e4; simp only [size] at this; omega
    · have := congrArg size e; simp only [size] at this; omega
    · rw [h] at e; cases e
  · have := congrArg size e
    simp only [size] at this; omega

theorem B_holds : ∀ x y z : T, g (f x y) (f z (g y x)) = x := fun x y z => by
  unfold g; simp

theorem A_holds : ∀ x y : T, g x (f x (f y (g y x))) = x := fun x y => by
  cases x with
  | o => rw [g]; simp
  | d p q => rw [g]; simp
  | f a b =>
    rw [g]
    rw [ite_eq_right (key a b y)]
    simp

theorem not_L66251 : ¬ ∀ x y z : T, f (g (g x (f y z)) z) x = x := fun h => by
  have := congrArg size (h o o o); simp only [size] at this
  have h3 := size_pos (g (g o (f o o)) o)
  omega

theorem not_L1777 : ¬ ∀ x : T, g x (g (g x x) x) = x := fun h => by
  have := h o
  simp [g] at this

theorem not_L38139 : ¬ ∀ x y : T, g x (g (f y (f x y)) x) = x := fun h => by
  have := h o o
  simp [g] at this

#print axioms A_holds
#print axioms B_holds
#print axioms not_L66251
#print axioms not_L1777
#print axioms not_L38139

end Pair1595417363


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g x (f x (f y (g y x)))) = x
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (g (f x y) (f z (g y x))) = x
def L66251 {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (g (g x (f y z)) z) x) = x
theorem settled_66251 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L66251 f g :=
  ⟨_, _, _, @Pair1595417363.A_holds, @Pair1595417363.B_holds, @Pair1595417363.not_L66251⟩
#print axioms settled_66251
def L1777 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (g x (g (g x x) x)) = x
theorem settled_1777 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L1777 f g :=
  ⟨_, _, _, @Pair1595417363.A_holds, @Pair1595417363.B_holds, @Pair1595417363.not_L1777⟩
#print axioms settled_1777
def L38139 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g x (g (f y (f x y)) x)) = x
theorem settled_38139 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L38139 f g :=
  ⟨_, _, _, @Pair1595417363.A_holds, @Pair1595417363.B_holds, @Pair1595417363.not_L38139⟩
#print axioms settled_38139
end CensusCheck
