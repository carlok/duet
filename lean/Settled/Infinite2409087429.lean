/-
Pair 2409087429.
A : ((x ∘ y) ∘ x) ∘ (x · x) = y
B : ((x ∘ (x ∘ y)) ∘ z) · z = y
Carrier: terms over two atoms e, o with a free unary S and a free binary N.  x · x = S x.
x ∘ S v = w if x = N (v ∘ w) v;  otherwise x ∘ y = N x y.
m · z = y if m = (x ∘ (x ∘ y)) ∘ z and m ≠ z;  any other product of two different elements is o.
-/
namespace M2409087429

inductive T where
  | e : T
  | o : T
  | S : T → T
  | N : T → T → T
  deriving DecidableEq

open T

def size : T → Nat
  | e => 1
  | o => 1
  | S a => size a + 1
  | N a b => size a + size b + 1

theorem size_pos (a : T) : 0 < size a := by cases a <;> simp [size]

theorem ne_of_size {a b : T} (h : size a ≠ size b) : a ≠ b := fun h' => h (h' ▸ rfl)

open Classical in
noncomputable def g : T → T → T
  | e, y => N e y
  | o, y => N o y
  | S a, y => N (S a) y
  | N a v, y => if y = S v then (if h : ∃ w, g v w = a then choose h else N (N a v) y) else N (N a v) y

/-- either x ∘ y is free, or y = S v and x = N (v ∘ (x ∘ y)) v -/
theorem g_cases (x y : T) : g x y = N x y ∨ ∃ v, y = S v ∧ x = N (g v (g x y)) v := by
  cases x with
  | e => exact Or.inl rfl
  | o => exact Or.inl rfl
  | S a => exact Or.inl rfl
  | N a v =>
    by_cases hy : y = S v
    · by_cases h : ∃ w, g v w = a
      · have e : g (N a v) y = Classical.choose h := by
          simp only [g, hy, ite_true, dite_eq_left h]
        refine Or.inr ⟨v, hy, ?_⟩
        rw [e, Classical.choose_spec h]
      · refine Or.inl ?_
        simp only [g, hy, ite_true, dite_eq_right h]
    · refine Or.inl ?_
      simp only [g, hy, ite_false]

theorem g_free (x : T) {y : T} (h : ∀ v, y ≠ S v) : g x y = N x y := by
  cases g_cases x y with
  | inl h' => exact h'
  | inr h' => cases h' with | intro v h' => exact absurd h'.1 (h v)

/-- left translations of ∘ are one-to-one -/
theorem g_inj {x y y' : T} (h : g x y = g x y') : y = y' := by
  have aux : ∀ y y' : T, g x y = g x y' → g x y = N x y → ∀ v, y' = S v → x = N (g v (g x y')) v → False := by
    intro y y' h h1 v _ h3
    have h4 : g x y' = N x y := h.symm.trans h1
    rw [h4, g_free v (fun u hu => by cases hu)] at h3
    have := congrArg size h3
    simp only [size] at this; omega
  cases g_cases x y with
  | inl h1 =>
    cases g_cases x y' with
    | inl h2 => rw [h1, h2] at h; injection h
    | inr h2 => cases h2 with | intro v h2 => exact (aux y y' h h1 v h2.1 h2.2).elim
  | inr h1 =>
    cases h1 with | intro v h1 =>
    cases g_cases x y' with
    | inl h2 => exact (aux y' y h.symm h2 v h1.1 h1.2).elim
    | inr h2 =>
      cases h2 with | intro v' h2 =>
      have k := h1.2.symm.trans h2.2
      injection k with _ k
      rw [h1.1, h2.1, k]

/-- (v ∘ w) ∘ v is always free -/
theorem g_K (v w : T) : g (g v w) v = N (g v w) v := by
  cases g_cases (g v w) v with
  | inl h => exact h
  | inr h =>
    exfalso
    cases h with | intro u h =>
    cases g_cases v w with
    | inr h' =>
      cases h' with | intro u' h' =>
      have k := h.1.symm.trans h'.2
      cases k
    | inl h' =>
      have h2 := h.2
      generalize g (g v w) v = w' at h2
      rw [h'] at h2
      injection h2 with h3 h4
      -- v = S u, w = u, v = u ∘ w'
      cases g_cases u w' with
      | inl h5 => rw [h5, h.1] at h3; cases h3
      | inr h5 =>
        cases h5 with | intro u2 h5 =>
        have h6 := h5.2
        rw [← h3, h.1] at h6
        cases g_cases u2 (S u) with
        | inl h7 =>
          rw [h7] at h6
          have := congrArg size h6
          simp only [size] at this; omega
        | inr h7 =>
          cases h7 with | intro u3 h7 =>
          have h8 := h7.1
          injection h8 with h8
          have s1 := congrArg size h6
          have s2 := congrArg size h7.2
          rw [← h8] at s2
          simp only [size] at s1 s2; omega

theorem g_A (v w : T) : g (g (g v w) v) (S v) = w := by
  rw [g_K]
  have h : ∃ w', g v w' = g v w := ⟨w, rfl⟩
  have e : g (N (g v w) v) (S v) = Classical.choose h := by
    simp only [g, ite_true, dite_eq_left h]
  rw [e]
  exact g_inj (Classical.choose_spec h)

/-- p = x ∘ (x ∘ y) is free, or y = p is an S -/
theorem p_cases (x y : T) : g x (g x y) = N x (g x y) ∨ (g x (g x y) = y ∧ ∃ v, y = S v) := by
  cases g_cases x (g x y) with
  | inl h => exact Or.inl h
  | inr h =>
    cases h with | intro v h =>
    cases g_cases x y with
    | inl h' => rw [h'] at h; cases h.1
    | inr h' =>
      cases h' with | intro v' h' =>
      have k := h.2.symm.trans h'.2
      injection k with k1 k2
      subst k2
      rw [h.1] at k1
      have k3 := g_inj k1
      refine Or.inr ⟨?_, v, h'.1⟩
      rw [h'.1, k3, k3]

theorem p_inj {x y x' y' : T} (h : g x (g x y) = g x' (g x' y')) : y = y' := by
  cases p_cases x y with
  | inl h1 =>
    cases p_cases x' y' with
    | inl h2 =>
      rw [h1, h2] at h
      injection h with h3 h4
      subst h3
      exact g_inj h4
    | inr h2 =>
      cases h2.2 with | intro v h3 =>
      rw [h1, h2.1, h3] at h; cases h
  | inr h1 =>
    cases p_cases x' y' with
    | inl h2 =>
      cases h1.2 with | intro v h3 =>
      rw [h2, h1.1, h3] at h; cases h
    | inr h2 => rw [h1.1, h2.1] at h; exact h

/-- when p ∘ S v is not free: v = x ∘ y and v ∘ m = x -/
theorem coll {x y v m : T} (h : g x (g x y) = N (g v m) v) : g x y = v ∧ g v m = x := by
  cases p_cases x y with
  | inl h1 => rw [h1] at h; injection h with h2 h3; exact ⟨h3, h2.symm⟩
  | inr h1 =>
    cases h1.2 with | intro u h3 =>
    rw [h1.1, h3] at h; cases h

theorem coll_N {x y v p : T} (h : g x (g x y) = N (g v (N p (S v))) v) : False := by
  have c := coll h
  have h1 := c.2
  rw [g_free v (fun u hu => by cases hu)] at h1
  cases g_cases x y with
  | inl h2 =>
    rw [c.1] at h2
    have s1 := congrArg size h1
    have s2 := congrArg size h2
    simp only [size] at s1 s2; omega
  | inr h2 =>
    cases h2 with | intro v1 h2 =>
    have h3 := h2.2
    rw [c.1, ← h1] at h3
    injection h3 with h4 h5
    cases g_cases v1 v with
    | inl h6 =>
      rw [← h4] at h6
      have s1 := congrArg size h6
      simp only [size] at s1; omega
    | inr h6 =>
      cases h6 with | intro v2 h6 =>
      have h7 := h6.2
      rw [← h5] at h7
      injection h7 with _ h8
      have s1 := congrArg size h6.1
      have s2 := congrArg size h8
      simp only [size] at s1 s2; omega

theorem coll_S {x y v : T} (h : g x (g x y) = N (g v (S v)) v) : False := by
  have c := coll h
  cases g_cases v (S v) with
  | inr h1 =>
    cases h1 with | intro u h1 =>
    have h2 := h1.1
    injection h2 with h2
    have s1 := congrArg size h1.2
    rw [← h2] at s1
    simp only [size] at s1; omega
  | inl h1 =>
    have h2 := c.2
    rw [h1] at h2
    cases g_cases x y with
    | inl h3 =>
      rw [c.1] at h3
      have s1 := congrArg size h2
      have s2 := congrArg size h3
      simp only [size] at s1 s2; omega
    | inr h3 =>
      cases h3 with | intro v1 h3 =>
      have h4 := h3.2
      rw [c.1, ← h2] at h4
      injection h4 with h5 h6
      cases g_cases v1 v with
      | inl h7 =>
        rw [← h5] at h7
        have s1 := congrArg size h7
        simp only [size] at s1; omega
      | inr h7 =>
        cases h7 with | intro v2 h7 =>
        have h8 := h7.2
        rw [← h6] at h8
        cases h8

/-- m = (x ∘ (x ∘ y)) ∘ z and z determine y -/
theorem B_inj {x y x' y' z : T} (h : g (g x (g x y)) z = g (g x' (g x' y')) z) : y = y' := by
  have aux : ∀ x y x' y' : T, g (g x (g x y)) z = g (g x' (g x' y')) z →
      g (g x (g x y)) z = N (g x (g x y)) z →
      (∃ v, z = S v ∧ g x' (g x' y') = N (g v (g (g x' (g x' y')) z)) v) → False := by
    intro x y x' y' h h1 h2
    cases h2 with | intro v h2 =>
    have h3 := h2.2
    rw [← h, h1, h2.1] at h3
    exact coll_N h3
  cases g_cases (g x (g x y)) z with
  | inl h1 =>
    cases g_cases (g x' (g x' y')) z with
    | inl h2 =>
      rw [h1, h2] at h
      injection h with h3 _
      exact p_inj h3
    | inr h2 => exact (aux x y x' y' h h1 h2).elim
  | inr h1 =>
    cases g_cases (g x' (g x' y')) z with
    | inl h2 => exact (aux x' y' x y h.symm h2 h1).elim
    | inr h2 =>
      cases h1 with | intro v h1 =>
      cases h2 with | intro v' h2 =>
      have k := h1.1.symm.trans h2.1
      injection k with k
      subst k
      refine p_inj (x := x) (x' := x') (h1.2.trans ?_)
      rw [h]
      exact h2.2.symm

theorem B_diag (x y z : T) : g (g x (g x y)) z ≠ z := by
  intro h
  cases g_cases (g x (g x y)) z with
  | inl h1 =>
    rw [h] at h1
    have s1 := congrArg size h1
    simp only [size] at s1; omega
  | inr h1 =>
    cases h1 with | intro v h1 =>
    have h2 := h1.2
    rw [h, h1.1] at h2
    exact coll_S h2

open Classical in
noncomputable def f (m z : T) : T :=
  if m = z then S z else if h : ∃ y x, g (g x (g x y)) z = m then choose h else o

theorem f_diag (x : T) : f x x = S x := by simp only [f, ite_true]

theorem f_default {m z : T} (h : m ≠ z) (hm : ∀ a b, m ≠ N a b) (hz : ∀ v, z ≠ S v) : f m z = o := by
  have h' : ¬ ∃ y x, g (g x (g x y)) z = m := by
    intro k
    cases k with | intro y k => cases k with | intro x k =>
    rw [g_free _ hz] at k
    exact hm _ _ k.symm
  simp only [f, h, ite_false, dite_eq_right h']

theorem A_holds : ∀ x y : T, g (g (g x y) x) (f x x) = y := by
  intro x y
  rw [f_diag]
  exact g_A x y

theorem B_holds : ∀ x y z : T, f (g (g x (g x y)) z) z = y := by
  intro x y z
  have h : ∃ y' x', g (g x' (g x' y')) z = g (g x (g x y)) z := ⟨y, x, rfl⟩
  have e : f (g (g x (g x y)) z) z = Classical.choose h := by
    simp only [f, B_diag x y z, ite_false, dite_eq_left h]
  rw [e]
  cases Classical.choose_spec h with | intro x' h' => exact B_inj h'

theorem not_L58385 : ¬ ∀ x y : T, f (f x (f (f x x) y)) y = x := by
  intro h
  have h1 := h e (N e e)
  rw [f_diag, f_default (m := S e) (z := N e e) (by decide) (by intro a b k; cases k) (by intro v k; cases k),
    f_default (m := e) (z := o) (by decide) (by intro a b k; cases k) (by intro v k; cases k),
    f_default (m := o) (z := N e e) (by decide) (by intro a b k; cases k) (by intro v k; cases k)] at h1
  cases h1

theorem not_L55135 : ¬ ∀ x y : T, f (f x (f x (f x y))) x = y := by
  intro h
  have h1 := h e (N e e)
  rw [f_default (m := e) (z := N e e) (by decide) (by intro a b k; cases k) (by intro v k; cases k),
    f_default (m := e) (z := o) (by decide) (by intro a b k; cases k) (by intro v k; cases k),
    f_default (m := e) (z := o) (by decide) (by intro a b k; cases k) (by intro v k; cases k),
    f_default (m := o) (z := e) (by decide) (by intro a b k; cases k) (by intro v k; cases k)] at h1
  cases h1

theorem not_L37080 : ¬ ∀ x y : T, f x (g (g x (g y x)) y) = x := by
  intro h
  have h1 := h e e
  have h2 : g (g e (g e e)) e = N (N e (N e e)) e := rfl
  rw [h2, f_default (by decide) (by intro a b k; cases k) (by intro v k; cases k)] at h1
  cases h1

end M2409087429

#print axioms M2409087429.A_holds
#print axioms M2409087429.B_holds
#print axioms M2409087429.not_L58385
#print axioms M2409087429.not_L55135
#print axioms M2409087429.not_L37080


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g (g (g x y) x) (f x x)) = y
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (g (g x (g x y)) z) z) = y
def L58385 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f (f x (f (f x x) y)) y) = x
theorem settled_58385 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L58385 f g :=
  ⟨_, _, _, @M2409087429.A_holds, @M2409087429.B_holds, @M2409087429.not_L58385⟩
#print axioms settled_58385
def L55135 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f (f x (f x (f x y))) x) = y
theorem settled_55135 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L55135 f g :=
  ⟨_, _, _, @M2409087429.A_holds, @M2409087429.B_holds, @M2409087429.not_L55135⟩
#print axioms settled_55135
def L37080 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f x (g (g x (g y x)) y)) = x
theorem settled_37080 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L37080 f g :=
  ⟨_, _, _, @M2409087429.A_holds, @M2409087429.B_holds, @M2409087429.not_L37080⟩
#print axioms settled_37080
end CensusCheck
