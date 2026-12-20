/-! A: (x · x) · ((y · z) · y) = z and B: (((x · y) ∘ y) · x) ∘ y = x imply, in every finite model,
L13810: x · ((y · y) ∘ x) = y · y and L64061: ((x · x) ∘ (x · x)) ∘ x = x. `f` is ·, `g` is ∘. Lean core only. -/

namespace Fin2210249559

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

/-- A map from `Fin n` onto `Fin n` is injective: a section of it is injective, hence onto. -/
theorem onto_inj {n : Nat} (g : Fin n → Fin n) (onto : ∀ b, ∃ a, g a = b) (a b : Fin n) (e : g a = g b) : a = b := by
  have hs : ∀ b, g (Classical.choose (onto b)) = b := fun b => Classical.choose_spec (onto b)
  have hi := fin_onto (fun b => Classical.choose (onto b)) (fun c d e => by
    have e' : Classical.choose (onto c) = Classical.choose (onto d) := e
    rw [← hs c, ← hs d, e'])
  obtain ⟨c, hc⟩ := hi a
  obtain ⟨d, hd⟩ := hi b
  have hc : Classical.choose (onto c) = a := hc
  have hd : Classical.choose (onto d) = b := hd
  have h1 := hs c
  have h2 := hs d
  rw [hc] at h1
  rw [hd] at h2
  have h3 : c = d := by rw [← h1, ← h2, e]
  rw [← hc, ← hd, h3]

variable {n : Nat} {f g : Fin n → Fin n → Fin n}

theorem left_inj (A : ∀ x y z : Fin n, f (f x x) (f (f y z) y) = z) (y a b : Fin n) (e : f y a = f y b) : a = b := by
  rw [← A y y a, e, A]

theorem right_inj (A : ∀ x y z : Fin n, f (f x x) (f (f y z) y) = z) (y a b : Fin n) (e : f a y = f b y) : a = b := by
  obtain ⟨c, rfl⟩ := fin_onto (f y) (left_inj A y) a
  obtain ⟨d, rfl⟩ := fin_onto (f y) (left_inj A y) b
  rw [← A y y c, e, A]

/-- All squares are equal. -/
theorem squares (A : ∀ x y z : Fin n, f (f x x) (f (f y z) y) = z) (x y : Fin n) : f x x = f y y :=
  right_inj A (f (f x x) x) _ _ (by rw [A, A])

theorem circ_inj (B : ∀ x y : Fin n, g (f (g (f x y) y) x) y = x) (y a b : Fin n) (e : g a y = g b y) : a = b :=
  onto_inj (fun a => g a y) (fun x => ⟨_, B x y⟩) a b e

/-- The common square is a left identity of ∘. -/
theorem unit (A : ∀ x y z : Fin n, f (f x x) (f (f y z) y) = z) (B : ∀ x y : Fin n, g (f (g (f x y) y) x) y = x)
    (x y : Fin n) : g (f x x) y = y := by
  rw [squares A x y]
  -- with a(x) = (x · y) ∘ y: a(a(x)) · a(x) = x · y
  have h : f (g (f (g (f y y) y) y) y) (g (f y y) y) = f y y :=
    circ_inj B y _ _ (B (g (f y y) y) y)
  -- v = a(y): a(v) · v is a square, so a(v) = v = a(y), so v = y
  have h2 : g (f (g (f y y) y) y) y = g (f y y) y :=
    right_inj A (g (f y y) y) _ _ (h.trans (squares A _ _))
  exact right_inj A y _ _ (circ_inj B y _ _ h2)

theorem fin_L13810 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y z : Fin n, f (f x x) (f (f y z) y) = z) →
    (∀ x y : Fin n, g (f (g (f x y) y) x) y = x) →
    (∀ x y : Fin n, f x (g (f y y) x) = f y y) := by
  intro n f g A B x y
  rw [unit A B]
  exact squares A x y

theorem fin_L64061 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y z : Fin n, f (f x x) (f (f y z) y) = z) →
    (∀ x y : Fin n, g (f (g (f x y) y) x) y = x) →
    (∀ x : Fin n, g (g (f x x) (f x x)) x = x) := by
  intro n f g A B x
  rw [unit A B, unit A B]

#print axioms fin_L13810
#print axioms fin_L64061

end Fin2210249559


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (f x x) (f (f y z) y)) = z
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g (f (g (f x y) y) x) y) = x
def L13810 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f x (g (f y y) x)) = (f y y)
theorem settled_finite_13810 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L13810 f g :=
  fun n f g hA hB => Fin2210249559.fin_L13810 n f g hA hB
#print axioms settled_finite_13810
def L64061 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (g (g (f x x) (f x x)) x) = x
theorem settled_finite_64061 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L64061 f g :=
  fun n f g hA hB => Fin2210249559.fin_L64061 n f g hA hB
#print axioms settled_finite_64061
end CensusCheck
