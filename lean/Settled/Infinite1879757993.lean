/-
Pair 1879757993. Carrier: binary trees with three kinds of node F, A, P and one leaf o.
x · y = F x y (free). x ∘ y is given by four rules, tried in this order:
  x ∘ (A x z) = z
  (F u v) ∘ (F u u) = A u v
  (F u v) ∘ (v ∘ (v ∘ u)) = u
  x ∘ y = P x y otherwise
The recursion is on the left argument.
-/

namespace P1879757993

inductive T where
  | o : T
  | F : T → T → T
  | A : T → T → T
  | P : T → T → T
deriving DecidableEq

open T

def size : T → Nat
  | o => 1
  | F a b => size a + size b + 1
  | A a b => size a + size b + 1
  | P a b => size a + size b + 1

/-- the first rule; `d` is the value when it does not apply -/
def pre (x y d : T) : T :=
  match y with
  | A x' z => if x' = x then z else d
  | _ => d

/-- `x · y` -/
def f (x y : T) : T := F x y

/-- `x ∘ y` -/
def g : T → T → T
  | F u v => fun y =>
      pre (F u v) y (if y = F u u then A u v else if y = g v (g v u) then u else P (F u v) y)
  | o => fun y => pre o y (P o y)
  | A a b => fun y => pre (A a b) y (P (A a b) y)
  | P a b => fun y => pre (P a b) y (P (P a b) y)

theorem pre_hit (x z d : T) : pre x (A x z) d = z := by simp [pre]

theorem pre_cases (x y d : T) : (∃ z, y = A x z ∧ pre x y d = z) ∨ pre x y d = d := by
  cases y with
  | A x' z =>
    by_cases h : x' = x
    · subst h; exact Or.inl ⟨z, rfl, pre_hit _ _ _⟩
    · right; simp [pre, h]
  | _ => right; rfl

theorem g_F (u v y : T) : g (F u v) y =
    pre (F u v) y (if y = F u u then A u v else if y = g v (g v u) then u else P (F u v) y) := rfl

theorem g_A (x z : T) : g x (A x z) = z := by
  cases x <;> exact pre_hit _ _ _

/-- which rule computes `x ∘ y` -/
theorem g_spec (x y : T) :
    (∃ z, y = A x z ∧ g x y = z) ∨
    (∃ u v, x = F u v ∧ y = F u u ∧ g x y = A u v) ∨
    (∃ u v, x = F u v ∧ y = g v (g v u) ∧ g x y = u) ∨
    g x y = P x y := by
  cases x with
  | F u v =>
    rw [g_F]
    rcases pre_cases (F u v) y
      (if y = F u u then A u v else if y = g v (g v u) then u else P (F u v) y) with h | h
    · exact Or.inl h
    · rw [h]
      by_cases h1 : y = F u u
      · right; left; exact ⟨u, v, rfl, h1, by simp [h1]⟩
      · by_cases h2 : y = g v (g v u)
        · right; right; left
          refine ⟨u, v, rfl, h2, ?_⟩
          rw [ite_eq_right h1, ite_eq_left h2]
        · right; right; right
          rw [ite_eq_right h1, ite_eq_right h2]
  | o =>
    rcases pre_cases o y (P o y) with h | h
    · exact Or.inl h
    · exact Or.inr (Or.inr (Or.inr h))
  | A a b =>
    rcases pre_cases (A a b) y (P (A a b) y) with h | h
    · exact Or.inl h
    · exact Or.inr (Or.inr (Or.inr h))
  | P a b =>
    rcases pre_cases (P a b) y (P (P a b) y) with h | h
    · exact Or.inl h
    · exact Or.inr (Or.inr (Or.inr h))

theorem size_eq {a b : T} (h : a = b) : size a = size b := by rw [h]

/-- `y ∘ x = A y t` only when `x` is larger than `t` -/
theorem g_eq_A {y x t : T} (h : g y x = A y t) : size t < size x := by
  rcases g_spec y x with ⟨z, h1, h2⟩ | ⟨u, v, h1, h2, h3⟩ | ⟨u, v, h1, h2, h3⟩ | h1
  · have := size_eq h1; have := size_eq (h2.symm.trans h); simp only [size] at *; omega
  · have e := h3.symm.trans h
    injection e with e1 e2
    have := size_eq h1; have := size_eq e1; simp only [size] at *; omega
  · have := size_eq h1; have := size_eq (h3.symm.trans h); simp only [size] at *; omega
  · rw [h1] at h; cases h

theorem W_ne_A (x y z : T) : g y (g y x) ≠ A (F x y) z := by
  intro h
  rcases g_spec y (g y x) with ⟨z', h1, h2⟩ | ⟨u, v, h1, _, h3⟩ | ⟨u, v, h1, _, h3⟩ | h1
  · have := g_eq_A h1; have := size_eq (h2.symm.trans h); simp only [size] at *; omega
  · have e := h3.symm.trans h
    injection e with e1 e2
    have := size_eq h1; have := size_eq e1; simp only [size] at *; omega
  · have := size_eq h1; have := size_eq (h3.symm.trans h); simp only [size] at *; omega
  · rw [h1] at h; cases h

/-- if `v ∘ (v ∘ u) = P y x` then `y` is not larger than both `u` and `v` -/
theorem W_ne_P (u v y x : T) (hu : size u < size y) (hv : size v < size y) :
    g v (g v u) ≠ P y x := by
  intro h
  rcases g_spec v (g v u) with ⟨z', h1, h2⟩ | ⟨a, b, _, _, h3⟩ | ⟨a, b, h1, _, h3⟩ | h1
  · have := g_eq_A h1; have := size_eq (h2.symm.trans h); simp only [size] at *; omega
  · have e := h3.symm.trans h; cases e
  · have := size_eq h1; have := size_eq (h3.symm.trans h); simp only [size] at *; omega
  · have e := h1.symm.trans h
    injection e with e1 e2
    have := size_eq e1; omega

theorem W_ne_F (x y : T) : g y (g y x) ≠ F x x := by
  intro h
  rcases g_spec y (g y x) with ⟨z', h1, h2⟩ | ⟨u, v, _, _, h3⟩ | ⟨u, v, h1, h2, h3⟩ | h1
  · have := g_eq_A h1; have := size_eq (h2.symm.trans h); simp only [size] at *; omega
  · have e := h3.symm.trans h; cases e
  · have hu : u = F x x := h3.symm.trans h
    have su := size_eq hu
    have sy := size_eq h1
    simp only [size] at su sy
    rcases g_spec y x with ⟨z, k1, _⟩ | ⟨u', v', k1, k2, _⟩ | ⟨u', v', k1, k2, k3⟩ | k1
    · have := size_eq k1; simp only [size] at *; omega
    · have e := k1.symm.trans h1
      injection e with e1 e2
      have := size_eq k2; have := size_eq e1; simp only [size] at *; omega
    · have e := k1.symm.trans h1
      injection e with e1 e2
      subst e1; subst e2
      have : u' = x := by rw [← k3, h2, ← k2]
      have := size_eq this; omega
    · exact W_ne_P u v y x (by omega) (by omega) (h2.symm.trans k1)
  · rw [h1] at h; cases h

/-- x ∘ ((x · y) ∘ (x · x)) = y -/
theorem A_holds : ∀ x y : T, g x (g (f x y) (f x x)) = y := by
  intro x y
  have h : g (F x y) (F x x) = A x y := by
    rw [g_F]; simp [pre]
  show g x (g (F x y) (F x x)) = y
  rw [h, g_A]

/-- (x · y) ∘ (y ∘ (y ∘ x)) = x -/
theorem B_holds : ∀ x y : T, g (f x y) (g y (g y x)) = x := by
  intro x y
  show g (F x y) (g y (g y x)) = x
  rw [g_F]
  rcases pre_cases (F x y) (g y (g y x))
    (if g y (g y x) = F x x then A x y else if g y (g y x) = g y (g y x) then x
      else P (F x y) (g y (g y x))) with ⟨z, h, _⟩ | h
  · exact absurd h (W_ne_A x y z)
  · rw [h, ite_eq_right (W_ne_F x y), ite_eq_left rfl]

/-- (x ∘ ((x ∘ x) · x)) ∘ x = x fails at x = o -/
theorem not_L61016 : ¬ ∀ x : T, g (g x (f (g x x) x)) x = x := by
  intro h
  exact absurd (h o) (by decide)

end P1879757993

#print axioms P1879757993.A_holds
#print axioms P1879757993.B_holds
#print axioms P1879757993.not_L61016


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g x (g (f x y) (f x x))) = y
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g (f x y) (g y (g y x))) = x
def L61016 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (g (g x (f (g x x) x)) x) = x
theorem settled_61016 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L61016 f g :=
  ⟨_, _, _, @P1879757993.A_holds, @P1879757993.B_holds, @P1879757993.not_L61016⟩
#print axioms settled_61016
end CensusCheck
