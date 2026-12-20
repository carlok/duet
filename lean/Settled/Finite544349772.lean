/-! A: (x · y) · z = (y · x) · z and B: x · (x ∘ (y ∘ (y · z))) = z imply, in every finite model,
L23978: ((x ∘ y) ∘ y) · z = x · z, L25805: ((x ∘ y) ∘ y) ∘ z = x ∘ z, L25794: ((x ∘ y) ∘ y) ∘ y = x ∘ y.
`f` is ·, `g` is ∘. Lean core only. -/

namespace Fin544349772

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

variable {n : Nat} {f g : Fin n → Fin n → Fin n}

theorem left_inj (B : ∀ x y z : Fin n, f x (g x (g y (f y z))) = z) (y a b : Fin n) (e : f y a = f y b) : a = b := by
  have h := B y y a
  rw [e, B] at h
  exact h.symm

/-- x · (x ∘ v) does not depend on x. -/
theorem const (B : ∀ x y z : Fin n, f x (g x (g y (f y z))) = z) (x y v : Fin n) : f x (g x v) = f y (g y v) := by
  obtain ⟨z, rfl⟩ := fin_onto (fun z => g x (f x z)) (fun a b e => by
    have e : g x (f x a) = g x (f x b) := e
    rw [← B x x a, e, B]) v
  show f x (g x (g x (f x z))) = f y (g y (g x (f x z)))
  rw [B, B]

/-- If u · a and u · b have the same left translation, so have a and b (the fact `fin4`). -/
theorem cancel (A : ∀ x y z : Fin n, f (f x y) z = f (f y x) z) (B : ∀ x y z : Fin n, f x (g x (g y (f y z))) = z)
    (u a b : Fin n) (e : ∀ z, f (f u a) z = f (f u b) z) (z : Fin n) : f a z = f b z := by
  have step : ∀ k z, f (it (f u) (k + 1) a) z = f (it (f u) (k + 1) b) z := by
    intro k
    induction k with
    | zero => exact e
    | succ k ih =>
      intro z
      show f (f u (it (f u) (k + 1) a)) z = f (f u (it (f u) (k + 1) b)) z
      rw [A u, A u, ih u]
  obtain ⟨p, hp⟩ := returns (f u) (left_inj B u) a
  obtain ⟨q, hq⟩ := returns (f u) (left_inj B u) b
  have ha := it_mul_fix (f u) (p + 1) a hp (q + 1)
  have hb := it_mul_fix (f u) (q + 1) b hq (p + 1)
  have hk : (q + 1) * (p + 1) = (q * p + q + p) + 1 := by rw [Nat.succ_mul, Nat.mul_succ]; omega
  rw [Nat.mul_comm, hk] at hb
  rw [hk] at ha
  have h := step (q * p + q + p) z
  rw [ha, hb] at h
  exact h

theorem main (A : ∀ x y z : Fin n, f (f x y) z = f (f y x) z) (B : ∀ x y z : Fin n, f x (g x (g y (f y z))) = z)
    (x y z : Fin n) : f (g (g x y) y) z = f x z := by
  refine cancel A B (g x y) _ _ (fun z => ?_) z
  rw [const B (g x y) x y, A x]

theorem main' (A : ∀ x y z : Fin n, f (f x y) z = f (f y x) z) (B : ∀ x y z : Fin n, f x (g x (g y (f y z))) = z)
    (x y z : Fin n) : g (g (g x y) y) z = g x z := by
  apply left_inj B x
  rw [← main A B x y, const B (g (g x y) y) x z]

theorem fin_L23978 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y z : Fin n, f (f x y) z = f (f y x) z) →
    (∀ x y z : Fin n, f x (g x (g y (f y z))) = z) →
    (∀ x y z : Fin n, f (g (g x y) y) z = f x z) :=
  fun _ _ _ A B => main A B

theorem fin_L25805 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y z : Fin n, f (f x y) z = f (f y x) z) →
    (∀ x y z : Fin n, f x (g x (g y (f y z))) = z) →
    (∀ x y z : Fin n, g (g (g x y) y) z = g x z) :=
  fun _ _ _ A B => main' A B

theorem fin_L25794 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y z : Fin n, f (f x y) z = f (f y x) z) →
    (∀ x y z : Fin n, f x (g x (g y (f y z))) = z) →
    (∀ x y : Fin n, g (g (g x y) y) y = g x y) :=
  fun _ _ _ A B x y => main' A B x y y

#print axioms fin_L23978
#print axioms fin_L25805
#print axioms fin_L25794

end Fin544349772


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (f x y) z) = (f (f y x) z)
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f x (g x (g y (f y z)))) = z
def L23978 {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (g (g x y) y) z) = (f x z)
theorem settled_finite_23978 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L23978 f g :=
  fun n f g hA hB => Fin544349772.fin_L23978 n f g hA hB
#print axioms settled_finite_23978
def L25805 {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (g (g (g x y) y) z) = (g x z)
theorem settled_finite_25805 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L25805 f g :=
  fun n f g hA hB => Fin544349772.fin_L25805 n f g hA hB
#print axioms settled_finite_25805
def L25794 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g (g (g x y) y) y) = (g x y)
theorem settled_finite_25794 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L25794 f g :=
  fun n f g hA hB => Fin544349772.fin_L25794 n f g hA hB
#print axioms settled_finite_25794
end CensusCheck
