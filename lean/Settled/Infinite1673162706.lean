/-! Pair 1673162706 on finite binary trees with one leaf: `x ∘ y` is the tree with children `x`, `y`.
    Rule 1: `(x ∘ ((y ∘ z) ∘ w)) · y = x`.
    Rule 2: `b · x = x` when `x = (a ∘ b) ∘ (((a ∘ b) ∘ z) ∘ w)`.
    Otherwise `x · y = x`. -/
namespace S1673162706

inductive T where
  | e : T
  | n : T → T → T
deriving DecidableEq

open T

def size : T → Nat
  | e => 1
  | n a b => size a + size b + 1

/-- Rule 2 and the default. -/
def h (b x : T) : T :=
  match x with
  | n (n a b') (n (n c _) _) => if b' = b ∧ c = n a b' then x else b
  | _ => b

/-- `x · y` -/
def f (t y : T) : T :=
  match t with
  | n x (n (n y' _) _) => if y' = y then x else h t y
  | _ => h t y

/-- `x ∘ y` -/
def g (x y : T) : T := n x y

theorem h_cases (b x : T) :
    (∃ a z w, x = n (n a b) (n (n (n a b) z) w) ∧ h b x = x) ∨ h b x = b := by
  unfold h
  split
  · split
    · rename_i a b' c z w c'
      obtain ⟨h1, h2⟩ := c'
      subst h1; subst h2
      exact Or.inl ⟨a, z, w, rfl, rfl⟩
    · exact Or.inr rfl
  · exact Or.inr rfl

theorem f_rule1 (x y z w : T) : f (n x (n (n y z) w)) y = x := by simp [f]

theorem h_rule2 (a b z w : T) :
    h b (n (n a b) (n (n (n a b) z) w)) = n (n a b) (n (n (n a b) z) w) := by simp [h]

theorem f_cases (t y : T) : (∃ x z w, t = n x (n (n y z) w) ∧ f t y = x) ∨ f t y = h t y := by
  unfold f
  split
  · split
    · rename_i x y' z w c
      subst c
      exact Or.inl ⟨x, z, w, rfl, rfl⟩
    · exact Or.inr rfl
  · exact Or.inr rfl

/-- The three cases of `x · y`. -/
theorem cases3 (t y : T) :
    (∃ x z w, t = n x (n (n y z) w) ∧ f t y = x) ∨
    (∃ a z w, y = n (n a t) (n (n (n a t) z) w) ∧ f t y = y) ∨ f t y = t := by
  rcases f_cases t y with c | c
  · exact Or.inl c
  · rcases h_cases t y with ⟨a, z, w, e1, e2⟩ | d
    · exact Or.inr (Or.inl ⟨a, z, w, e1, c.trans e2⟩)
    · exact Or.inr (Or.inr (c.trans d))

/-- If `size t ≤ size y`, rule 1 does not apply. -/
theorem f_small {t y : T} (l : size t ≤ size y) : f t y = h t y := by
  rcases f_cases t y with ⟨x, z, w, e1, _⟩ | c
  · have := congrArg size e1
    simp only [size] at this
    omega
  · exact c

theorem f_self (x : T) : f x x = x := by
  rcases cases3 x x with ⟨a, z, w, e1, _⟩ | ⟨a, z, w, e1, _⟩ | c
  · have := congrArg size e1; simp only [size] at this; omega
  · have := congrArg size e1; simp only [size] at this; omega
  · exact c

theorem A_holds : ∀ x y, f x (f x (g (f y x) y)) = x := by
  intro x y
  unfold g
  rcases cases3 x (n (f y x) y) with ⟨x', z, w, e1, e2⟩ | ⟨a, z, w, e1, _⟩ | c
  · -- rule 1: x = x' ∘ (((y·x) ∘ y) ∘ z) ∘ w) and x·p = x'
    rw [e2]
    have s1 := congrArg size e1
    simp only [size] at s1
    rcases cases3 x x' with ⟨x'', z', w', e3, _⟩ | ⟨a, z', w', e3, _⟩ | c
    · -- then x' = (y·x) ∘ y, and rule 2 gives y·x = x
      rw [e1] at e3
      injection e3 with e4 e5
      injection e5 with e6 _
      injection e6 with e7 _
      have e8 : x = n (n (f y x) y) (n (n (n (f y x) y) z) w) := e1.trans (by rw [e7])
      have l : size y ≤ size x := by omega
      have e9 : f y x = x := by
        rw [f_small l]
        have r := h_rule2 (f y x) y z w
        rw [← e8] at r
        exact r
      have := congrArg size e9
      omega
    · have := congrArg size e3; simp only [size] at this; omega
    · exact c
  · -- rule 2 for x·p is impossible
    injection e1 with e2 e3
    have s3 := congrArg size e3
    simp only [size] at s3
    rcases cases3 y x with ⟨u, z', w', e4, e5⟩ | ⟨b, z', w', e4, _⟩ | c
    · rw [e3] at e4
      injection e4 with e6 _
      have e7 : n a x = n (n a x) z := (e2.symm.trans e5).trans e6.symm
      have := congrArg size e7; simp only [size] at this; omega
    · have := congrArg size e4; simp only [size] at this; omega
    · rw [c] at e2
      have := congrArg size e2; simp only [size] at this; omega
  · rw [c, f_self]

theorem B_holds : ∀ x y z w, f (g x (g (g y z) w)) y = x := fun x y z w => f_rule1 x y z w

theorem not_L2817 : ¬ ∀ x, f (g (g x x) x) x = x := by
  intro k
  exact absurd (k e) (by decide)

theorem not_L34052 : ¬ ∀ x y z, g x (f (f x y) (f z x)) = x := by
  intro k
  exact absurd (k e e e) (by decide)

theorem not_L35659 : ¬ ∀ x y, f x (f (f x (f y x)) y) = x := by
  intro k
  exact absurd (k (n e (n (n e e) e)) e) (by decide)

end S1673162706

#print axioms S1673162706.A_holds
#print axioms S1673162706.B_holds
#print axioms S1673162706.not_L2817
#print axioms S1673162706.not_L34052
#print axioms S1673162706.not_L35659


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f x (f x (g (f y x) y))) = x
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y z w : M, (f (g x (g (g y z) w)) y) = x
def L2817 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (f (g (g x x) x) x) = x
theorem settled_2817 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L2817 f g :=
  ⟨_, _, _, @S1673162706.A_holds, @S1673162706.B_holds, @S1673162706.not_L2817⟩
#print axioms settled_2817
def L34052 {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (g x (f (f x y) (f z x))) = x
theorem settled_34052 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L34052 f g :=
  ⟨_, _, _, @S1673162706.A_holds, @S1673162706.B_holds, @S1673162706.not_L34052⟩
#print axioms settled_34052
def L35659 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f x (f (f x (f y x)) y)) = x
theorem settled_35659 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L35659 f g :=
  ⟨_, _, _, @S1673162706.A_holds, @S1673162706.B_holds, @S1673162706.not_L35659⟩
#print axioms settled_35659
end CensusCheck
