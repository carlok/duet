/-! A: x · (y · (x · (y ∘ x))) = x and B: (x · (y ∘ z)) ∘ (z ∘ y) = x imply L19807: (x · (x ∘ x)) · x = x · x
in every finite model. `f` is ·, `g` is ∘. Lean core only. -/

namespace Fin1524942442

/-- No injective map from {0, …, n} to {0, …, n-1}. -/
theorem no_injection : ∀ (n : Nat) (g : Nat → Nat), (∀ i, i < n + 1 → g i < n) →
    (∀ i j, i < n + 1 → j < n + 1 → g i = g j → i = j) → False := by
  intro n
  induction n with
  | zero => intro g h _; exact absurd (h 0 (by omega)) (by omega)
  | succ n ih =>
    intro g h inj
    have hv := h (n + 1) (by omega)
    refine ih (fun i => if g i = n then g (n + 1) else g i) (fun i hi => ?_) (fun i j hi hj e => ?_)
    · have h1 := h i (by omega)
      have h2 : g (n + 1) = g i → n + 1 = i := inj _ _ (by omega) (by omega)
      split <;> omega
    · have h1 : g (n + 1) = g i → n + 1 = i := inj _ _ (by omega) (by omega)
      have h2 : g (n + 1) = g j → n + 1 = j := inj _ _ (by omega) (by omega)
      apply inj i j (by omega) (by omega)
      split at e <;> split at e <;> omega

/-- The pigeonhole principle: an injective map on `Fin n` is onto. -/
theorem fin_onto {n : Nat} (g : Fin n → Fin n) (inj : ∀ a b, g a = g b → a = b) (b : Fin n) : ∃ a, g a = b := by
  apply Classical.byContradiction
  intro hb
  have hb : ∀ a, g a ≠ b := fun a e => hb ⟨a, e⟩
  obtain ⟨m, rfl⟩ : ∃ m, n = m + 1 := ⟨n - 1, by have := b.2; omega⟩
  let G : Nat → Nat := fun i => if h : i < m + 1 then (g ⟨i, h⟩).1 else 0
  have hG : ∀ i (h : i < m + 1), G i = (g ⟨i, h⟩).1 := fun i h => by simp [G, h]
  refine no_injection m (fun i => if G i = m then b.1 else G i) (fun i hi => ?_) (fun i j hi hj e => ?_)
  · have h1 := (g ⟨i, hi⟩).2
    have h2 : (g ⟨i, hi⟩).1 ≠ b.1 := fun e => hb _ (Fin.ext e)
    have h3 := b.2
    rw [hG i hi]; split <;> omega
  · have h1 : (g ⟨i, hi⟩).1 ≠ b.1 := fun e => hb _ (Fin.ext e)
    have h2 : (g ⟨j, hj⟩).1 ≠ b.1 := fun e => hb _ (Fin.ext e)
    have h3 : (g ⟨i, hi⟩).1 = (g ⟨j, hj⟩).1 → i = j := fun e => congrArg Fin.val (inj _ _ (Fin.ext e))
    rw [hG i hi, hG j hj] at e
    split at e <;> split at e <;> omega

/-- `it h k x` = h applied k times to x. -/
def it {α : Type} (h : α → α) : Nat → α → α
  | 0, x => x
  | k + 1, x => h (it h k x)

theorem it_add {α : Type} (h : α → α) (i j : Nat) (x : α) : it h (i + j) x = it h i (it h j x) := by
  induction i with
  | zero => simp [it]
  | succ i ih => rw [Nat.succ_add]; simp [it, ih]

/-- A sequence in `Fin n` repeats a value. -/
theorem repeats {n : Nat} (s : Nat → Fin n) : ∃ i j, i < j ∧ s i = s j := by
  apply Classical.byContradiction
  intro hc
  refine no_injection n (fun i => (s i).1) (fun i _ => (s i).2) (fun i j _ _ e => ?_)
  have e : s i = s j := Fin.ext e
  rcases Nat.lt_trichotomy i j with h | h | h
  · exact absurd ⟨i, j, h, e⟩ hc
  · exact h
  · exact absurd ⟨j, i, h, e.symm⟩ hc

/-- Every point returns under an injective map on `Fin n`. -/
theorem returns {n : Nat} (h : Fin n → Fin n) (inj : ∀ a b, h a = h b → a = b) (w : Fin n) : ∃ p, it h (p + 1) w = w := by
  obtain ⟨i, j, hij, e⟩ := repeats (fun k => it h k w)
  have e : it h i w = it h j w := e
  obtain ⟨p, rfl⟩ : ∃ p, j = i + (p + 1) := ⟨j - i - 1, by omega⟩
  have key : ∀ (i : Nat) (a b : Fin n), it h i a = it h i b → a = b := by
    intro i
    induction i with
    | zero => intro a b e; exact e
    | succ i ih => intro a b e; exact ih a b (inj _ _ e)
  rw [it_add] at e
  exact ⟨p, (key i _ _ e).symm⟩

theorem it_mul_fix {α : Type} (h : α → α) (p : Nat) (w : α) (e : it h p w = w) (k : Nat) : it h (k * p) w = w := by
  induction k with
  | zero => simp [it]
  | succ k ih => rw [Nat.succ_mul, it_add, e, ih]

/-! ## The equational part: y ∘ z determines z ∘ y, by an involution t -/

section Quotient
variable {α : Type} {f g : α → α → α} {t : α → α}

theorem quotient_law (a0 : ∀ x y, f x (f y (f x (g y x))) = x) (a1 : ∀ x u, g (f x u) (t u) = x)
    (a2 : ∀ x u, f (g x (t u)) u = x) (t1 : ∀ x y, t (g x y) = g y x) (t2 : ∀ x, t (t x) = x) (x : α) :
    f x (g x x) = x := by
  have l6 : ∀ x y, f (g x y) (t y) = x := fun x y => by
    have h := a2 x (t y); rwa [t2] at h
  have l7 : ∀ x y, f (t x) (t (f x y)) = t y := fun x y => by
    have h := l6 (t y) (f x y); rwa [← t1 (f x y) (t y), a1] at h
  have l8 : ∀ x y z, g (f x (g y z)) (g z y) = x := fun x y z => by rw [← t1 y z, a1]
  have l9 : ∀ x y, t (f x (f y (g x y))) = f (t y) (t y) := fun x y => by
    rw [← l7 y (f x (f y (g x y))), a0]
  have l10 : ∀ x y z, f (f x (g y z)) (f (g z y) x) = t (f (g y z) (g y z)) := fun x y z => by
    have h := congrArg t (l9 (f x (g y z)) (g z y))
    rwa [t2, t1, l8] at h
  have l11 : ∀ x y, f x (t (f (t x) y)) = t y := fun x y => by
    have h := l7 (t x) y; rwa [t2] at h
  have l12 : ∀ x y, f (g x y) (f (g x y) (g y x)) = g y x := fun x y => by
    -- with a = x ∘ y and t a = y ∘ x
    have h1 := l10 (g x y) y x
    have h2 := l7 (g y x) (g y x)
    rw [t1, ← h1] at h2
    have h3 := l9 (t (f (g x y) (g y x))) (t (g x y))
    rw [t2] at h3
    rw [← h3, l11, l11, t1, t1] at h2
    have h4 := a2 (g y x) (f (g x y) (g y x))
    rw [h2] at h4
    exact h4
  have l13 : ∀ x, f (f (t x) (g x x)) x = f (g x x) (g x x) := fun x => by
    have h1 := l10 (t x) x x
    rw [l6] at h1
    have h2 := l7 (g x x) (f (g x x) (g x x))
    rw [l12, t1] at h2
    exact h1.trans h2.symm
  have l14 : ∀ x, f (t x) (g x x) = t x := fun x => by
    have h1 := a0 (f (t x) (g x x)) (f x (t (f (t x) (g x x))))
    have h2 := a1 x (t (f (t x) (g x x)))
    rw [t2] at h2
    rw [h2, l13, l11, t1, l12] at h1
    have h3 := a1 (f (t x) (g x x)) (g x x)
    rw [h1, a1] at h3
    exact h3.symm
  have l15 : ∀ x, g x x = f x x := fun x => by
    have h := l7 (t x) (g x x)
    rw [l14, t2, t1] at h
    exact h.symm
  have h1 := a0 (t x) (f (t (f x (g x x))) x)
  rw [a1] at h1
  have h2 := l6 (g x x) (f x (g x x))
  rw [← t1 (f x (g x x)) (g x x), l8] at h2
  rw [h2] at h1
  have h3 := l7 (t x) (f (f (t (f x (g x x))) x) (g x x))
  rw [h1, t2, ← l15 x] at h3
  have h3 := congrArg t h3
  rw [t1, t2] at h3
  have h4 := a1 (f (t (f x (g x x))) x) (g x x)
  rw [← h3, t1, l15 (g x x), ← l13] at h4
  have h5 := a1 (t (f x (g x x))) x
  rw [← h4, a1, l14] at h5
  have h6 := congrArg t h5
  rw [t2, t2] at h6
  exact h6.symm

end Quotient

/-! ## The congruence -/

variable {n : Nat} {f g : Fin n → Fin n → Fin n}

/-- An edge joins y ∘ z to z ∘ y. -/
def Edge (g : Fin n → Fin n → Fin n) (u k : Fin n) : Prop := ∃ y z, u = g y z ∧ k = g z y

theorem Edge.symm {u k : Fin n} : Edge g u k → Edge g k u := fun ⟨y, z, h1, h2⟩ => ⟨z, y, h2, h1⟩

/-- A walk of even length. -/
inductive Even (g : Fin n → Fin n → Fin n) : Fin n → Fin n → Prop
  | refl (u : Fin n) : Even g u u
  | step {u v w k : Fin n} : Even g u v → Edge g v w → Edge g w k → Even g u k

theorem Even.trans {u v w : Fin n} (h : Even g u v) (k : Even g v w) : Even g u w := by
  induction k with
  | refl => exact h
  | step _ e1 e2 ih => exact ih.step e1 e2

theorem Even.symm {u v : Fin n} (h : Even g u v) : Even g v u := by
  induction h with
  | refl => exact .refl _
  | step _ e1 e2 ih => exact ((Even.refl _).step e2.symm e1.symm).trans ih

/-- An odd walk followed by its first edge: neighbours of equivalent elements are equivalent. -/
theorem Even.flip {u v u' v' : Fin n} (h : Even g u v) (e : Edge g u u') (e' : Edge g v v') : Even g u' v' := by
  induction h generalizing v' with
  | refl => exact (Even.refl _).step e.symm e'
  | step _ e1 e2 ih => exact (ih e1).step e2 e'

section Model
variable (B : ∀ x y z : Fin n, g (f x (g y z)) (g z y) = x)
include B

theorem b1 {u k : Fin n} (e : Edge g u k) (x : Fin n) : g (f x u) k = x := by
  obtain ⟨y, z, rfl, rfl⟩ := e; exact B x y z

/-- The rotation of B, true in finite models. -/
theorem b2 {u k : Fin n} (e : Edge g u k) (x : Fin n) : f (g x k) u = x := by
  obtain ⟨a, rfl⟩ := fin_onto (fun x => f x u) (fun a b h => by
    have h : f a u = f b u := h
    rw [← b1 B e a, h, b1 B e]) x
  show f (g (f a u) k) u = f a u
  rw [b1 B e]

theorem edge (u : Fin n) : ∃ k, Edge g u k := ⟨_, _, _, (B u u u).symm, rfl⟩

/-- Equivalent elements have the same right translations. -/
theorem same {u v : Fin n} (h : Even g u v) : ∀ x, f x u = f x v ∧ g x u = g x v := by
  induction h with
  | refl => exact fun _ => ⟨rfl, rfl⟩
  | @step v w k _ e1 e2 ih =>
    intro x
    refine ⟨(ih x).1.trans ?_, (ih x).2.trans ?_⟩
    · have h := b2 B e2.symm (f x v)
      rw [b1 B e1] at h
      exact h.symm
    · have h := b1 B e2 (g x v)
      rw [b2 B e1.symm] at h
      exact h.symm

theorem g_left {u v : Fin n} (h : Even g u v) (x : Fin n) : Even g (g u x) (g v x) := by
  refine (Even.refl _).step (w := g x u) ⟨u, x, rfl, rfl⟩ ?_
  rw [(same B h x).2]
  exact ⟨x, v, rfl, rfl⟩

theorem g_iter {u v : Fin n} (h : Even g u v) (k : Fin n) (m : Nat) :
    Even g (it (fun x => g x k) m u) (it (fun x => g x k) m v) := by
  induction m with
  | zero => exact h
  | succ m ih => exact g_left B ih k

theorem g_inj (k : Fin n) (a b : Fin n) (h : g a k = g b k) : a = b := by
  obtain ⟨u, e⟩ := edge B k
  rw [← b2 B e.symm a, h, b2 B e.symm]

/-- Right translations of ∘ can be cancelled modulo the congruence. -/
theorem g_cancel {a b : Fin n} (k : Fin n) (h : Even g (g a k) (g b k)) : Even g a b := by
  obtain ⟨p, hp⟩ := returns (fun x => g x k) (g_inj B k) a
  obtain ⟨q, hq⟩ := returns (fun x => g x k) (g_inj B k) b
  have ha := it_mul_fix (fun x => g x k) (p + 1) a hp (q + 1)
  have hb := it_mul_fix (fun x => g x k) (q + 1) b hq (p + 1)
  have hk : (q + 1) * (p + 1) = (q * p + q + p) + 1 := by rw [Nat.succ_mul, Nat.mul_succ]; omega
  rw [Nat.mul_comm, hk, it_add] at hb
  rw [hk, it_add] at ha
  have h2 := g_iter B h k (q * p + q + p)
  rwa [show g a k = it (fun x => g x k) 1 a from rfl, show g b k = it (fun x => g x k) 1 b from rfl, ha, hb] at h2

theorem f_left {u v : Fin n} (h : Even g u v) (x : Fin n) : Even g (f u x) (f v x) := by
  obtain ⟨k, e⟩ := edge B x
  apply g_cancel B k
  rwa [b1 B e, b1 B e]

/-- Left translations of · can be cancelled modulo the congruence. -/
theorem f_cancel {u v : Fin n} (x : Fin n) (h : Even g (f x u) (f x v)) : Even g u v := by
  obtain ⟨k, e⟩ := edge B u
  obtain ⟨l, e'⟩ := edge B v
  -- (x · u) ∘ k = x = (x · v) ∘ l
  have h1 : Even g (g (f x v) k) (g (f x v) l) := by
    have := (g_left B h k).symm
    rw [b1 B e] at this
    exact this.trans (by rw [b1 B e' x]; exact .refl _)
  have h2 : Even g (g k (f x v)) (g l (f x v)) := h1.flip ⟨_, _, rfl, rfl⟩ ⟨_, _, rfl, rfl⟩
  exact (g_cancel B _ h2).flip e.symm e'.symm

/-- The quotient satisfies x · (x ∘ x) = x. -/
theorem modulo (A : ∀ x y : Fin n, f x (f y (f x (g y x))) = x) (x : Fin n) : Even g (f x (g x x)) x := by
  let S : Setoid (Fin n) := ⟨Even g, ⟨.refl, .symm, .trans⟩⟩
  let F : Quotient S → Quotient S → Quotient S := Quotient.lift₂ (fun a b => Quotient.mk S (f a b))
    (fun a b c d h k => Quotient.sound (by
      have h1 : Even g (f a b) (f c b) := f_left B h b
      rwa [(same B k c).1] at h1))
  let G : Quotient S → Quotient S → Quotient S := Quotient.lift₂ (fun a b => Quotient.mk S (g a b))
    (fun a b c d h k => Quotient.sound (by
      have h1 : Even g (g a b) (g c b) := g_left B h b
      rwa [(same B k c).2] at h1))
  let r : Fin n → Fin n := fun u => Classical.choose (edge B u)
  have hr : ∀ u, Edge g u (r u) := fun u => Classical.choose_spec (edge B u)
  let t : Quotient S → Quotient S := Quotient.lift (fun a => Quotient.mk S (r a))
    (fun a b h => Quotient.sound (Even.flip h (hr a) (hr b)))
  have key := quotient_law (f := F) (g := G) (t := t)
    (fun x y => Quotient.inductionOn₂ x y fun a b => congrArg (Quotient.mk S) (A a b))
    (fun x y => Quotient.inductionOn₂ x y fun a b => congrArg (Quotient.mk S) (b1 B (hr b) a))
    (fun x y => Quotient.inductionOn₂ x y fun a b => congrArg (Quotient.mk S) (b2 B (hr b) a))
    (fun x y => Quotient.inductionOn₂ x y fun a b => Quotient.sound
      (Even.flip (.refl (g a b)) (hr (g a b)) ⟨a, b, rfl, rfl⟩))
    (fun x => Quotient.inductionOn x fun a => Quotient.sound
      (Even.flip (.refl (r a)) (hr (r a)) (hr a).symm))
    (Quotient.mk S x)
  exact Quotient.exact key

end Model

theorem fin_L19807 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y : Fin n, f x (f y (f x (g y x))) = x) →
    (∀ x y z : Fin n, g (f x (g y z)) (g z y) = x) →
    (∀ x : Fin n, f (f x (g x x)) x = f x x) := by
  intro n f g A B x
  -- x · v = x for v = x · (x · (x ∘ x)), and x · (x ∘ x) ~ x, so v ~ x ∘ x
  have h := modulo B A x
  have h1 : Even g (f x (f x (f x (g x x)))) (f x (g x x)) := by rw [A]; exact h.symm
  have h2 := (same B (f_cancel B x h1) x).1
  rw [A] at h2
  rw [← h2]

#print axioms fin_L19807

end Fin1524942442


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f x (f y (f x (g y x)))) = x
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (g (f x (g y z)) (g z y)) = x
def L19807 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (f (f x (g x x)) x) = (f x x)
theorem settled_finite_19807 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L19807 f g :=
  fun n f g hA hB => Fin1524942442.fin_L19807 n f g hA hB
#print axioms settled_finite_19807
end CensusCheck
