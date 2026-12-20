/-! A: (x ∘ y) · z = z · (x ∘ y) and B: x · (x ∘ (x ∘ y)) = x ∘ y imply L15138: x ∘ ((x ∘ x) · x) = x ∘ x
in every finite model. `f` is ·, `g` is ∘. Lean core only. -/

namespace Fin404263500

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

/-- If `u` undoes `h` on the image of `h`, then `h` undoes `u` there (finite sets only). -/
theorem image_inverse {n : Nat} (h u : Fin n → Fin n) (hu : ∀ y, u (h (h y)) = h y) (y : Fin n) : h (u (h y)) = h y := by
  obtain ⟨i, j, hij, e⟩ := repeats (fun k => it h (k + 1) y)
  have e : it h (i + 1) y = it h (j + 1) y := e
  obtain ⟨p, rfl⟩ : ∃ p, j = i + (p + 1) := ⟨j - i - 1, by omega⟩
  have key : ∀ i, it h (i + 1) y = it h (i + (p + 1) + 1) y → h y = h (h (it h p y)) := by
    intro i
    induction i with
    | zero => intro e; simpa [it] using e
    | succ i ih =>
      intro e
      apply ih
      have e2 := congrArg u e
      rw [show i + 1 + (p + 1) + 1 = (i + p + 1) + 1 + 1 by omega] at e2
      rw [show i + (p + 1) + 1 = (i + p + 1) + 1 by omega]
      simpa only [it, hu] using e2
  have k := key i e
  calc h (u (h y)) = h (u (h (h (it h p y)))) := by rw [← k]
    _ = h (h (it h p y)) := by rw [hu]
    _ = h y := k.symm

theorem fin_L15138 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y z : Fin n, f (g x y) z = f z (g x y)) →
    (∀ x y : Fin n, f x (g x (g x y)) = g x y) →
    (∀ x : Fin n, g x (f (g x x) x) = g x x) := by
  intro n f g A B x
  rw [A]
  exact image_inverse (g x) (f x) (B x) x

#print axioms fin_L15138

end Fin404263500


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (g x y) z) = (f z (g x y))
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f x (g x (g x y))) = (g x y)
def L15138 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (g x (f (g x x) x)) = (g x x)
theorem settled_finite_15138 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L15138 f g :=
  fun n f g hA hB => Fin404263500.fin_L15138 n f g hA hB
#print axioms settled_finite_15138
end CensusCheck
