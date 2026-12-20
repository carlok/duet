/-
Pair 1334705765.
A : (x ∘ (y · y)) ∘ x = y ∘ y
B : ((x ∘ y) · (x · z)) ∘ y = z
Carrier: terms over one atom e and two free binary constructors P and N.  x · y = P x y.
x ∘ y is what the laws force, and the new term N x y where they force nothing:
  (B) x = P a (P w z) and w ∘ y = a  gives  x ∘ y = z;
  (A) x = y ∘ (t·t)                  gives  x ∘ y = t ∘ t.
H is the column of a square, H x t = x ∘ (t·t); q t = t ∘ t is found by recursion on the size of t.
-/
namespace M1334705765

inductive T where
  | e : T
  | P : T → T → T
  | N : T → T → T
  deriving DecidableEq

open T

def size : T → Nat
  | e => 1
  | P a b => size a + size b + 1
  | N a b => size a + size b + 1

theorem ne_of_size {a b : T} (h : size a ≠ size b) : a ≠ b := fun h' => h (h' ▸ rfl)

theorem size_pos (a : T) : 0 < size a := by cases a <;> simp [size]

/-- `x ∘ (t·t)`, when `q` is the diagonal of ∘ -/
def H (q : T → T) : T → T → T
  | e, t => N e (P t t)
  | P a b, t => match b with
    | P w z => if H q w t = a then z else N (P a (P w z)) (P t t)
    | e => N (P a e) (P t t)
    | N c d => N (P a (N c d)) (P t t)
  | N a b, t => match b with
    | P t3 t4 => if a = P t t ∧ t3 = t4 then q t3 else N (N a (P t3 t4)) (P t t)
    | e => N (N a e) (P t t)
    | N c d => N (N a (N c d)) (P t t)

open Classical in
noncomputable def D (q : T → T) (x y : T) : T :=
  if h : ∃ t, H q y t = x then q (choose h) else N x y

/-- `x ∘ y`, when `q` is the diagonal of ∘ -/
noncomputable def G (q : T → T) : T → T → T
  | e, y => D q e y
  | P a b, y => match b with
    | P w z => if G q w y = a then z else D q (P a (P w z)) y
    | e => D q (P a e) y
    | N c d => D q (P a (N c d)) y
  | N a b, y => D q (N a b) y

noncomputable def q (t : T) : T :=
  G (fun t' => if _h : size t' < size t then q t' else e) t t
termination_by size t

noncomputable def g (x y : T) : T := G q x y
def f (x y : T) : T := P x y

/-! ### H and G use `q` only on smaller terms -/

theorem H_size (q : T → T) (t : T) : ∀ (n : Nat) (v : T), size v ≤ n → ∀ b, H q v t = b →
    size t < size v + size b := by
  intro n
  induction n with
  | zero => intro v hv; have := size_pos v; omega
  | succ n ih =>
    intro v hv b hb
    cases v with
    | e => simp only [H] at hb; subst hb; simp only [size]; omega
    | P a c =>
      cases c with
      | e => simp only [H] at hb; subst hb; simp only [size]; omega
      | N c d => simp only [H] at hb; subst hb; simp only [size]; omega
      | P w z =>
        simp only [H] at hb
        split at hb
        · rename_i h
          have := ih w (by simp only [size] at hv; omega) a h
          simp only [size]; omega
        · subst hb; simp only [size]; omega
    | N a c =>
      cases c with
      | e => simp only [H] at hb; subst hb; simp only [size]; omega
      | N c d => simp only [H] at hb; subst hb; simp only [size]; omega
      | P w z =>
        simp only [H] at hb
        split at hb
        · rename_i h
          rw [h.1]; simp only [size]; omega
        · subst hb; simp only [size]; omega

theorem H_small (q : T → T) {y t x : T} (h : H q y t = x) (hx : size x ≤ size y) :
    size t < size y := by
  cases y with
  | e => simp only [H] at h; subst h; simp only [size] at hx; omega
  | P a c =>
    cases c with
    | e => simp only [H] at h; subst h; simp only [size] at hx; omega
    | N c d => simp only [H] at h; subst h; simp only [size] at hx; omega
    | P w z =>
      simp only [H] at h
      split at h
      · rename_i h'
        have := H_size q t _ w (Nat.le_refl _) a h'
        simp only [size]; omega
      · subst h; simp only [size] at hx; omega
  | N a c =>
    cases c with
    | e => simp only [H] at h; subst h; simp only [size] at hx; omega
    | N c d => simp only [H] at h; subst h; simp only [size] at hx; omega
    | P w z =>
      simp only [H] at h
      split at h
      · rename_i h'
        rw [h'.1]; simp only [size]; omega
      · subst h; simp only [size] at hx; omega

theorem H_congr {q q' : T → T} {n : Nat} (hq : ∀ t, size t < n → q t = q' t) (t : T) :
    ∀ (m : Nat) (v : T), size v ≤ m → size v ≤ n → H q v t = H q' v t := by
  intro m
  induction m with
  | zero => intro v hv; have := size_pos v; omega
  | succ m ih =>
    intro v hv hn
    cases v with
    | e => rfl
    | P a c =>
      cases c with
      | e => rfl
      | N c d => rfl
      | P w z =>
        simp only [size] at hv hn
        simp only [H, ih w (by omega) (by omega)]
    | N a c =>
      cases c with
      | e => rfl
      | N c d => rfl
      | P w z =>
        simp only [size] at hn
        simp only [H, hq w (by omega)]

theorem D_congr {q q' : T → T} {x y : T} (hq : ∀ t, size t < size y → q t = q' t)
    (hx : size x ≤ size y) : D q x y = D q' x y := by
  have hH : ∀ t, H q y t = H q' y t := fun t => H_congr hq t _ y (Nat.le_refl _) (Nat.le_refl _)
  have hp : (fun t => H q y t = x) = (fun t => H q' y t = x) := by
    funext t; rw [hH t]
  unfold D
  by_cases h : ∃ t, H q y t = x
  · have h' : ∃ t, H q' y t = x := by
      cases h with | intro t ht => exact ⟨t, by rw [← hH t]; exact ht⟩
    rw [dite_eq_left h, dite_eq_left h']
    have e1 : Classical.choose h = Classical.choose h' := by
      congr 1
    rw [← e1]
    exact hq _ (H_small q (Classical.choose_spec h) hx)
  · have h' : ¬ ∃ t, H q' y t = x := by
      intro h'
      cases h' with | intro t ht => exact h ⟨t, by rw [hH t]; exact ht⟩
    rw [dite_eq_right h, dite_eq_right h']

theorem G_congr {q q' : T → T} {y : T} (hq : ∀ t, size t < size y → q t = q' t) :
    ∀ (m : Nat) (x : T), size x ≤ m → size x ≤ size y → G q x y = G q' x y := by
  intro m
  induction m with
  | zero => intro v hv; have := size_pos v; omega
  | succ m ih =>
    intro v hv hn
    cases v with
    | e => exact D_congr hq hn
    | N a c => exact D_congr hq hn
    | P a c =>
      cases c with
      | e => exact D_congr hq hn
      | N c d => exact D_congr hq hn
      | P w z =>
        have hD := D_congr hq hn
        simp only [size] at hv hn
        simp only [G, ih w (by omega) (by omega), hD]

theorem q_eq (t : T) : q t = G q t t := by
  rw [q]
  refine G_congr (fun t' h => ?_) _ t (Nat.le_refl _) (Nat.le_refl _)
  simp only [h, dite_true]

/-! ### The shape of the forced values -/

theorem D_cases (q : T → T) (x y : T) : D q x y = N x y ∨ ∃ t, H q y t = x ∧ D q x y = q t := by
  unfold D
  by_cases h : ∃ t, H q y t = x
  · rw [dite_eq_left h]; exact Or.inr ⟨_, Classical.choose_spec h, rfl⟩
  · rw [dite_eq_right h]; exact Or.inl rfl

theorem q_size : ∀ (n : Nat) (t : T), size t ≤ n → size (q t) ≤ 2 * size t + 1 := by
  intro n
  induction n with
  | zero => intro v hv; have := size_pos v; omega
  | succ n ih =>
    intro t ht
    have hD : size (D q t t) ≤ 2 * size t + 1 := by
      cases D_cases q t t with
      | inl h => rw [h]; simp only [size]; omega
      | inr h =>
        cases h with | intro t' h =>
        have h1 := H_small q h.1 (Nat.le_refl _)
        have h2 := ih t' (by omega)
        rw [h.2]; omega
    rw [q_eq]
    cases t with
    | e => exact hD
    | N a c => exact hD
    | P a c =>
      cases c with
      | e => exact hD
      | N c d => exact hD
      | P w z =>
        simp only [G]
        split
        · simp only [size]; omega
        · exact hD

/-- the three cases of H -/
theorem H_cases (x t : T) :
    H q x t = N x (P t t) ∨
    (∃ a w, x = P a (P w (H q x t)) ∧ H q w t = a) ∨
    (∃ t', x = N (P t t) (P t' t') ∧ H q x t = q t') := by
  cases x with
  | e => exact Or.inl rfl
  | P a c =>
    cases c with
    | e => exact Or.inl rfl
    | N c d => exact Or.inl rfl
    | P w z =>
      by_cases h : H q w t = a
      · have e : H q (P a (P w z)) t = z := by simp only [H, h, ite_true]
        rw [e]; exact Or.inr (Or.inl ⟨a, w, rfl, h⟩)
      · simp only [H, h, ite_false]; exact Or.inl trivial
  | N a c =>
    cases c with
    | e => exact Or.inl rfl
    | N c d => exact Or.inl rfl
    | P t3 t4 =>
      by_cases h : a = P t t ∧ t3 = t4
      · have e : H q (N a (P t3 t4)) t = q t3 := by simp only [H, h, and_self, ite_true]
        rw [e]; exact Or.inr (Or.inr ⟨t3, by rw [h.1, ← h.2], rfl⟩)
      · simp only [H, h, ite_false]; exact Or.inl trivial

/-- a forced value in the column of a square is smaller than its row -/
theorem H_dich (x t : T) : H q x t = N x (P t t) ∨ size (H q x t) < size x := by
  cases H_cases x t with
  | inl h => exact Or.inl h
  | inr h =>
    refine Or.inr ?_
    cases h with
    | inl h =>
      cases h with | intro a h => cases h with | intro w h =>
      have := congrArg size h.1
      simp only [size] at this; omega
    | inr h =>
      cases h with | intro t' h =>
      have h1 := q_size _ t' (Nat.le_refl _)
      have h2 := congrArg size h.1
      simp only [size] at h2
      rw [h.2]; omega

theorem H_ne (x t z : T) : H q x t ≠ P x z := by
  cases H_dich x t with
  | inl h => rw [h]; intro h; cases h
  | inr h => exact ne_of_size (by simp only [size]; omega)

/-- two forced values in the same row are equal -/
theorem H_uniq {y t t' : T} (h : size (H q y t) < size y) (h' : size (H q y t') < size y) :
    H q y t = H q y t' := by
  cases H_cases y t with
  | inl e => rw [e] at h; simp only [size] at h; omega
  | inr e =>
    cases H_cases y t' with
    | inl e' => rw [e'] at h'; simp only [size] at h'; omega
    | inr e' =>
      cases e with
      | inl e =>
        cases e with | intro a e => cases e with | intro w e =>
        cases e' with
        | inl e' =>
          cases e' with | intro a' e' => cases e' with | intro w' e' =>
          have k := e.1.symm.trans e'.1
          injection k with k1 k2
          injection k2
        | inr e' =>
          cases e' with | intro s e' =>
          have k := e.1.symm.trans e'.1
          cases k
      | inr e =>
        cases e with | intro s e =>
        cases e' with
        | inl e' =>
          cases e' with | intro a' e' => cases e' with | intro w' e' =>
          have k := e.1.symm.trans e'.1
          cases k
        | inr e' =>
          cases e' with | intro s' e' =>
          have k := e.1.symm.trans e'.1
          injection k with k1 k2
          injection k2 with k2
          rw [e.2, e'.2, k2]

/-- a row determines the square from the value -/
theorem H_inj : ∀ (n : Nat) (x : T), size x ≤ n → ∀ t t', H q x t = H q x t' → t = t' := by
  intro n
  induction n with
  | zero => intro v hv; have := size_pos v; omega
  | succ n ih =>
    intro x hx t t' h
    cases H_cases x t with
    | inl e =>
      cases H_dich x t' with
      | inl e' =>
        rw [e, e'] at h
        injection h with _ h
        injection h
      | inr e' =>
        rw [← h, e] at e'; simp only [size] at e'; omega
    | inr e =>
      have hs : size (H q x t) < size x := by
        cases H_dich x t with
        | inr e' => exact e'
        | inl e' =>
          cases e with
          | inl e =>
            cases e with | intro a e => cases e with | intro w e =>
            have := congrArg size e.1
            simp only [size] at this; omega
          | inr e =>
            cases e with | intro s e =>
            have h1 := q_size _ s (Nat.le_refl _)
            have h2 := congrArg size e.1
            simp only [size] at h2
            rw [e.2]; omega
      cases H_cases x t' with
      | inl e' => rw [h, e'] at hs; simp only [size] at hs; omega
      | inr e' =>
        cases e with
        | inl e =>
          cases e with | intro a e => cases e with | intro w e =>
          cases e' with
          | inl e' =>
            cases e' with | intro a' e' => cases e' with | intro w' e' =>
            have k := e.1.symm.trans e'.1
            injection k with k1 k2
            injection k2 with k2
            subst k1; subst k2
            refine ih w ?_ t t' (e.2.trans e'.2.symm)
            have := congrArg size e.1
            simp only [size] at this; omega
          | inr e' =>
            cases e' with | intro s e' =>
            have k := e.1.symm.trans e'.1
            cases k
        | inr e =>
          cases e with | intro s e =>
          cases e' with
          | inl e' =>
            cases e' with | intro a' e' => cases e' with | intro w' e' =>
            have k := e.1.symm.trans e'.1
            cases k
          | inr e' =>
            cases e' with | intro s' e' =>
            have k := e.1.symm.trans e'.1
            injection k with k1 k2
            injection k1

/-- square ∘ square is never forced -/
theorem H_sq (s t : T) : H q (P s s) t = N (P s s) (P t t) := by
  cases H_cases (P s s) t with
  | inl h => exact h
  | inr h =>
    cases h with
    | inl h =>
      cases h with | intro a h => cases h with | intro w h =>
      have k := h.1
      injection k with k1 k2
      exact absurd (h.2.trans (k1.symm.trans k2)) (H_ne _ _ _)
    | inr h =>
      cases h with | intro t' h =>
      have k := h.1
      cases k

theorem D_of {x y t : T} (h : H q y t = x) : D q x y = q t := by
  cases D_cases q x y with
  | inr h' =>
    cases h' with | intro t' h' =>
    rw [h'.2, H_inj _ y (Nat.le_refl _) t t' (h.trans h'.1.symm)]
  | inl h' =>
    unfold D at h' ⊢
    have hh : ∃ t, H q y t = x := ⟨t, h⟩
    rw [dite_eq_left hh]
    rw [H_inj _ y (Nat.le_refl _) t _ (h.trans (Classical.choose_spec hh).symm)]

theorem D_none {x y : T} (h : ∀ t, H q y t ≠ x) : D q x y = N x y := by
  cases D_cases q x y with
  | inl h' => exact h'
  | inr h' => cases h' with | intro t' h' => exact absurd h'.1 (h t')

/-- G and H agree on the columns of squares -/
theorem G_sq (t : T) : ∀ (n : Nat) (x : T), size x ≤ n → G q x (P t t) = H q x t := by
  intro n
  induction n with
  | zero => intro v hv; have := size_pos v; omega
  | succ n ih =>
    intro x hx
    cases x with
    | e => exact D_none (fun s => by rw [H_sq]; intro h; cases h)
    | P a c =>
      cases c with
      | e => exact D_none (fun s => by rw [H_sq]; intro h; cases h)
      | N c d => exact D_none (fun s => by rw [H_sq]; intro h; cases h)
      | P w z =>
        have hD : D q (P a (P w z)) (P t t) = N (P a (P w z)) (P t t) :=
          D_none (fun s => by rw [H_sq]; intro h; cases h)
        simp only [size] at hx
        simp only [G, H, ih w (by omega), hD]
    | N a c =>
      show D q (N a c) (P t t) = _
      cases c with
      | e => exact D_none (fun s => by rw [H_sq]; intro h; injection h with _ h; cases h)
      | N c d => exact D_none (fun s => by rw [H_sq]; intro h; injection h with _ h; cases h)
      | P t3 t4 =>
        by_cases h : a = P t t ∧ t3 = t4
        · have e : H q (N a (P t3 t4)) t = q t3 := by simp only [H, h, and_self, ite_true]
          rw [e]
          exact D_of (by rw [H_sq, h.1, ← h.2])
        · have e : H q (N a (P t3 t4)) t = N (N a (P t3 t4)) (P t t) := by
            simp only [H, h, ite_false]
          rw [e]
          refine D_none (fun s => ?_)
          rw [H_sq]
          intro k
          injection k with k1 k2
          injection k2 with k2 k3
          exact h ⟨k1.symm, k2.symm.trans k3⟩

/-- below a forced value of row y, the column y is free -/
theorem G_free {y t : T} (hs : size (H q y t) < size y) :
    ∀ (n : Nat) (w : T), size w ≤ n → size w < size (H q y t) → G q w y = N w y := by
  intro n
  induction n with
  | zero => intro v hv; have := size_pos v; omega
  | succ n ih =>
    intro w hw hlt
    have hD : D q w y = N w y := by
      refine D_none (fun t' h => ?_)
      have h2 : size (H q y t') < size y := by rw [h]; omega
      have h3 := H_uniq hs h2
      rw [h3, h] at hlt; omega
    cases w with
    | e => exact hD
    | N a c => exact hD
    | P a c =>
      cases c with
      | e => exact hD
      | N c d => exact hD
      | P w' z =>
        have h4 : G q w' y ≠ a := by
          simp only [size] at hw hlt
          rw [ih w' (by omega) (by omega)]
          exact ne_of_size (by simp only [size]; omega)
        simp only [G, h4, ite_false]
        exact hD

/-! ### The two laws, and the three goals -/

theorem A_holds : ∀ x y : T, g (g x (f y y)) x = g y y := by
  intro x t
  show G q (G q x (P t t)) x = G q t t
  rw [G_sq t _ x (Nat.le_refl _), ← q_eq]
  have key : G q (H q x t) x = D q (H q x t) x := by
    cases H_dich x t with
    | inl h => rw [h]; rfl
    | inr h =>
      have free := G_free h
      generalize H q x t = u at h free
      cases u with
      | e => rfl
      | N a c => rfl
      | P a c =>
        cases c with
        | e => rfl
        | N c d => rfl
        | P w z =>
          have h4 : G q w x ≠ a := by
            rw [free _ w (Nat.le_refl _) (by simp only [size]; omega)]
            exact ne_of_size (by simp only [size] at h ⊢; omega)
          simp only [G, h4, ite_false]
  rw [key]
  exact D_of rfl

theorem B_holds : ∀ x y z : T, g (f (g x y) (f x z)) y = z := by
  intro x y z
  show G q (P (G q x y) (P x z)) y = z
  simp only [G, ite_true]

theorem not_L52312 : ¬ ∀ x y : T, f (f (g x x) y) (f y x) = x := by
  intro h
  exact absurd (h e e) (by intro h; cases h)

theorem not_L62569 : ¬ ∀ x y z : T, f (g (f x y) (f z x)) y = z := by
  intro h
  exact absurd (h e e e) (by intro h; cases h)

theorem not_L19417 : ¬ ∀ x y : T, f (f x (f x y)) x = f x y := by
  intro h
  exact absurd (h e e) (by intro h; injection h with h _; cases h)

end M1334705765

#print axioms M1334705765.A_holds
#print axioms M1334705765.B_holds
#print axioms M1334705765.not_L52312
#print axioms M1334705765.not_L62569
#print axioms M1334705765.not_L19417


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g (g x (f y y)) x) = (g y y)
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (g (f (g x y) (f x z)) y) = z
def L52312 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f (f (g x x) y) (f y x)) = x
theorem settled_52312 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L52312 f g :=
  ⟨_, _, _, @M1334705765.A_holds, @M1334705765.B_holds, @M1334705765.not_L52312⟩
#print axioms settled_52312
def L62569 {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (g (f x y) (f z x)) y) = z
theorem settled_62569 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L62569 f g :=
  ⟨_, _, _, @M1334705765.A_holds, @M1334705765.B_holds, @M1334705765.not_L62569⟩
#print axioms settled_62569
def L19417 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f (f x (f x y)) x) = (f x y)
theorem settled_19417 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L19417 f g :=
  ⟨_, _, _, @M1334705765.A_holds, @M1334705765.B_holds, @M1334705765.not_L19417⟩
#print axioms settled_19417
end CensusCheck
