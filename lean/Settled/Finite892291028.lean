/-! Laws 47212 and 47275 hold in every finite model of the pair 892291028. `f x y` is `x · y`, `g x y` is `x ∘ y`.
Core Lean only. -/

namespace Fin892291028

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
  (A : ∀ x y z : Fin n, f x (g (f y z) x) = f x z)
  (B : ∀ x y z : Fin n, f (g x (g y z)) (f y z) = z)
include A

theorem l7 (x a b c : Fin n) : f x (g (f a b) c) = f x b := by
  have h := A x c (g (f a b) c)
  rw [A c a b, A x c b] at h
  exact h.symm

include B

theorem l10 (x a b c : Fin n) : f x (g a b) = f x (f c a) := by
  have h := l7 A x (g a (g c a)) (f c a) b
  rwa [B a c a] at h

theorem l12 (x a b c : Fin n) : f x (f a (g b c)) = f x b := by
  rw [l10 A B a b c a, ← l10 A B x (f a b) a a, l7 A]

theorem l16 (x a b c : Fin n) : f x (g (g a b) c) = f x a := by
  rw [l10 A B x (g a b) c x, l12 A B]

/-- The finiteness fact: `z ↦ (y · z) ∘ (t ∘ z)` keeps the class of `z` and is one-to-one, hence onto. -/
theorem fin (y t w : Fin n) : g (f y w) (g t (f w (f t w))) = w := by
  obtain ⟨z, hz⟩ := onto (fun z => g (f y z) (g t z)) (fun a b e => by
    have e : g (f y a) (g t a) = g (f y b) (g t b) := e
    have h : f t a = f t b := by rw [← l7 A t y a (g t a), e, l7 A]
    rw [← B (f y a) t a, e, h, B]) w
  have hz : g (f y z) (g t z) = w := hz
  have h (s : Fin n) : f s w = f s z := by rw [← hz, l7 A]
  have hw : f w (f t w) = z := by rw [h t, ← hz, B]
  rw [hw, h y, hz]

theorem l14 (a b c d : Fin n) : f (g a (g b c)) (g c d) = c := by rw [l10 A B _ c d b, B]

theorem l15 (a b c d : Fin n) : g (f a b) (g c (f b (g b d))) = b := by rw [l10 A B b b d c, fin A B]

theorem l18 (a b c d : Fin n) : f (g a b) c = g c (f b (g b d)) := by
  have h := l14 A B a (f a b) (g c (f b (g b d))) c
  rwa [l15 A B, l16 A B] at h

theorem key (a b c d : Fin n) : g (f a b) (f (g c b) d) = b := by rw [l18 A B c b d d, l15 A B]
end

theorem fin_L47212 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y z : Fin n, f x (g (f y z) x) = f x z) →
    (∀ x y z : Fin n, f (g x (g y z)) (f y z) = z) →
    (∀ x : Fin n, g (f x x) (f (g x x) x) = x) :=
  fun _ _ _ A B x => key A B x x x x

theorem fin_L47275 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y z : Fin n, f x (g (f y z) x) = f x z) →
    (∀ x y z : Fin n, f (g x (g y z)) (f y z) = z) →
    (∀ x y : Fin n, g (f x y) (f (g x y) x) = y) :=
  fun _ _ _ A B x y => key A B x y x x

end Fin892291028

#print axioms Fin892291028.fin_L47212
#print axioms Fin892291028.fin_L47275


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f x (g (f y z) x)) = (f x z)
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (g x (g y z)) (f y z)) = z
def L47212 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (g (f x x) (f (g x x) x)) = x
theorem settled_finite_47212 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L47212 f g :=
  fun n f g hA hB => Fin892291028.fin_L47212 n f g hA hB
#print axioms settled_finite_47212
def L47275 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g (f x y) (f (g x y) x)) = y
theorem settled_finite_47275 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L47275 f g :=
  fun n f g hA hB => Fin892291028.fin_L47275 n f g hA hB
#print axioms settled_finite_47275
end CensusCheck
