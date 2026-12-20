/-! Laws 18386, 23261 and 9350 hold in every finite model of the pair 500275963. `f x y` is `x · y`, `g x y` is `x ∘ y`.
Core Lean only. -/

namespace Fin500275963

/-- An injective map of `Fin n` to itself is onto. -/
theorem onto {n : Nat} (h : Fin n → Fin n) (inj : ∀ a b, h a = h b → a = b) (w : Fin n) : ∃ a, h a = w := by
  apply Classical.byContradiction
  intro hw
  have nd : (w :: (List.finRange n).map h).Nodup := by
    refine List.nodup_cons.2 ⟨fun hm => ?_, ?_⟩
    · obtain ⟨a, _, e⟩ := List.mem_map.1 hm
      exact hw ⟨a, e⟩
    · exact List.Pairwise.map h (fun a b hab e => hab (inj a b e)) (List.nodup_finRange n)
  have := nd.length_le_of_subset (l₂ := List.finRange n) (fun a _ => List.mem_finRange a)
  simp at this
  omega

section
variable {n : Nat} {f g : Fin n → Fin n → Fin n}
  (A : ∀ x y z : Fin n, f (g x x) y = g z (g z z))
  (B : ∀ x y : Fin n, g (g x x) (g (f x y) y) = y)
include B

/-- The finiteness fact: `y ↦ (x · y) ∘ y` is one-to-one, hence onto, so `(x ∘ x) ∘ _` is also its right inverse. -/
theorem fin (x h : Fin n) : g (f x (g (g x x) h)) (g (g x x) h) = h := by
  obtain ⟨y, hy⟩ := onto (fun y => g (f x y) y) (fun a b e => by
    have e : g (f x a) a = g (f x b) b := e
    rw [← B x a, e, B]) h
  have hy : g (f x y) y = h := hy
  rw [← hy, B]

include A

omit B in
theorem cube (x y : Fin n) : g x (g x x) = g y (g y y) := (A x x x).symm.trans (A x x y)

theorem c6 (x y z : Fin n) : g (g x (g x x)) (g (g (g y y) (g y y)) z) = z := by
  have h := fin B (g y y) z
  rwa [A y _ x] at h

theorem c7 (x y : Fin n) : g (g x x) (g x x) = g y (g y y) := by
  have h1 := c6 A B y x (g (g (g x x) (g x x)) (g (g x x) (g x x)))
  rw [cube A (g (g x x) (g x x)) y] at h1
  have h2 := c6 A B y x (g (g x x) (g x x))
  rw [← h1, cube A (g y (g y y)) y] at h2
  exact h2.symm

/-- All squares are equal, and equal to all cubes. -/
theorem square (x y : Fin n) : g x x = g y (g y y) := by
  have h1 := fin B x (g x x)
  have h2 := fin B x (g (g x x) (g x x))
  rw [cube A (g x x) x, ← c7 A B x x, h1] at h2
  exact h2.trans (c7 A B x y)

theorem key (x y z : Fin n) : g (f x y) y = g (g z z) y := by
  have h := c6 A B x x y
  rw [← square A B x x, square A B (g x x) x, ← square A B x x] at h
  have h' := fin B x (g (g x x) y)
  rw [h] at h'
  rw [h', square A B x x, ← square A B z x]
end

theorem fin_L18386 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y z : Fin n, f (g x x) y = g z (g z z)) →
    (∀ x y : Fin n, g (g x x) (g (f x y) y) = y) →
    (∀ x : Fin n, g (f x x) (g x x) = g x x) :=
  fun _ f g A B x => by
    have h := square A B x (f x x)
    rw [square A B (f x x) x, ← square A B x x] at h
    exact h.symm

theorem fin_L23261 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y z : Fin n, f (g x x) y = g z (g z z)) →
    (∀ x y : Fin n, g (g x x) (g (f x y) y) = y) →
    (∀ x y : Fin n, f (f (g x x) x) x = g y y) :=
  fun _ _ _ A B x y => by rw [A x x x, ← square A B x x, A x x y, ← square A B y y]

theorem fin_L9350 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y z : Fin n, f (g x x) y = g z (g z z)) →
    (∀ x y : Fin n, g (g x x) (g (f x y) y) = y) →
    (∀ x y : Fin n, g (f x x) x = g (g y y) x) :=
  fun _ _ _ A B x y => key A B x x y

end Fin500275963

#print axioms Fin500275963.fin_L18386
#print axioms Fin500275963.fin_L23261
#print axioms Fin500275963.fin_L9350


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (g x x) y) = (g z (g z z))
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g (g x x) (g (f x y) y)) = y
def L18386 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (g (f x x) (g x x)) = (g x x)
theorem settled_finite_18386 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L18386 f g :=
  fun n f g hA hB => Fin500275963.fin_L18386 n f g hA hB
#print axioms settled_finite_18386
def L9350 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g (f x x) x) = (g (g y y) x)
theorem settled_finite_9350 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L9350 f g :=
  fun n f g hA hB => Fin500275963.fin_L9350 n f g hA hB
#print axioms settled_finite_9350
def L23261 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f (f (g x x) x) x) = (g y y)
theorem settled_finite_23261 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L23261 f g :=
  fun n f g hA hB => Fin500275963.fin_L23261 n f g hA hB
#print axioms settled_finite_23261
end CensusCheck
