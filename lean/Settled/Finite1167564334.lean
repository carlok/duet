/-! A: (x ∘ y) ∘ (x · x) = y ∘ y and B: ((x ∘ y) ∘ z) · (y · y) = y imply, in every finite model,
L53144: ((x ∘ x) ∘ y) · (z · z) = z and L1942: (x ∘ x) · (y · y) = y. `f` is ·, `g` is ∘. Lean core only. -/

namespace Fin1167564334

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

variable {n : Nat} {f g : Fin n → Fin n → Fin n}

theorem lemma1 (A : ∀ x y : Fin n, g (g x y) (f x x) = g y y) (x y : Fin n) :
    g (g y y) (f (g x y) (g x y)) = g (f x x) (f x x) := by
  rw [← A x y, A]

/-- y is determined by its square. -/
theorem lemma2 (A : ∀ x y : Fin n, g (g x y) (f x x) = g y y) (B : ∀ x y z : Fin n, f (g (g x y) z) (f y y) = y)
    (y : Fin n) : f (g (f y y) (f y y)) (f y y) = y := by
  have h := B y y (f (g y y) (g y y))
  rwa [lemma1 A] at h

/-- In a finite model every element is a square. -/
theorem squares (A : ∀ x y : Fin n, g (g x y) (f x x) = g y y) (B : ∀ x y z : Fin n, f (g (g x y) z) (f y y) = y)
    (y : Fin n) : ∃ t, f t t = y := by
  refine fin_onto (fun t => f t t) (fun a b e => ?_) y
  have e : f a a = f b b := e
  rw [← lemma2 A B a, e, lemma2 A B]

theorem fin_L53144 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y : Fin n, g (g x y) (f x x) = g y y) →
    (∀ x y z : Fin n, f (g (g x y) z) (f y y) = y) →
    (∀ x y z : Fin n, f (g (g x x) y) (f z z) = z) := by
  intro n f g A B x y z
  obtain ⟨t, ht⟩ := squares A B z
  have h : g (g t x) z = g x x := by rw [← A t x, ht]
  rw [← h]
  exact B _ z y

theorem fin_L1942 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y : Fin n, g (g x y) (f x x) = g y y) →
    (∀ x y z : Fin n, f (g (g x y) z) (f y y) = y) →
    (∀ x y : Fin n, f (g x x) (f y y) = y) := by
  intro n f g A B x y
  obtain ⟨t, ht⟩ := squares A B x
  have h := lemma1 A t y
  rw [ht] at h
  rw [← h]
  exact B y y _

#print axioms fin_L53144
#print axioms fin_L1942

end Fin1167564334


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g (g x y) (f x x)) = (g y y)
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (g (g x y) z) (f y y)) = y
def L53144 {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (g (g x x) y) (f z z)) = z
theorem settled_finite_53144 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L53144 f g :=
  fun n f g hA hB => Fin1167564334.fin_L53144 n f g hA hB
#print axioms settled_finite_53144
def L1942 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f (g x x) (f y y)) = y
theorem settled_finite_1942 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L1942 f g :=
  fun n f g hA hB => Fin1167564334.fin_L1942 n f g hA hB
#print axioms settled_finite_1942
end CensusCheck
