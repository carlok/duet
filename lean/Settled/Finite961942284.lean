/-! Law 22649 holds in every finite model of the pair 961942284. `f x y` is `x · y`, `g x y` is `x ∘ y`.
Core Lean only. -/

namespace Fin961942284

/-- A map of `Fin n` that is one-to-one on `P` and maps `P` into `P` maps `P` onto `P`. -/
theorem onto_on {n : Nat} (P : Fin n → Prop) (h : Fin n → Fin n) (maps : ∀ a, P a → P (h a))
    (inj : ∀ a b, P a → P b → h a = h b → a = b) (w : Fin n) (pw : P w) : ∃ a, P a ∧ h a = w := by
  classical
  apply Classical.byContradiction
  intro hw
  let l := (List.finRange n).filter (fun a => decide (P a))
  have hl (a : Fin n) : a ∈ l ↔ P a := by simp [l, List.mem_filter, List.mem_finRange]
  have nl : l.Nodup := (List.nodup_finRange n).sublist List.filter_sublist
  have nd : (w :: l.map h).Nodup := by
    refine List.nodup_cons.2 ⟨fun hm => ?_, ?_⟩
    · obtain ⟨a, ha, e⟩ := List.mem_map.1 hm
      exact hw ⟨a, (hl a).1 ha, e⟩
    · refine List.pairwise_map.2 (List.Pairwise.imp_of_mem (fun ha hb hab e => ?_) nl)
      exact hab (inj _ _ ((hl _).1 ha) ((hl _).1 hb) e)
  have hs : (w :: l.map h) ⊆ l := by
    intro a ha
    rcases List.mem_cons.1 ha with rfl | ha
    · exact (hl _).2 pw
    · obtain ⟨b, hb, rfl⟩ := List.mem_map.1 ha
      exact (hl _).2 (maps b ((hl b).1 hb))
  have := nd.length_le_of_subset hs
  simp at this
  omega

/-- A map of `Fin n` under which every element of `P` is the image of an element of `P` is one-to-one on `P`. -/
theorem inj_on {n : Nat} (P : Fin n → Prop) (h : Fin n → Fin n) (sur : ∀ w, P w → ∃ a, P a ∧ h a = w)
    (a b : Fin n) (pa : P a) (pb : P b) (e : h a = h b) : a = b := by
  classical
  let s : Fin n → Fin n := fun w => if hw : P w then Classical.choose (sur w hw) else w
  have hs (w : Fin n) (hw : P w) : P (s w) ∧ h (s w) = w := by
    have := Classical.choose_spec (sur w hw)
    simpa [s, hw] using this
  have so := onto_on P s (fun w hw => (hs w hw).1)
    (fun u v hu hv e => by rw [← (hs u hu).2, e, (hs v hv).2])
  obtain ⟨a', pa', rfl⟩ := so a pa
  obtain ⟨b', pb', rfl⟩ := so b pb
  rw [(hs a' pa').2, (hs b' pb').2] at e
  rw [e]

section
variable {n : Nat} {f g : Fin n → Fin n → Fin n}
  (A : ∀ x y z : Fin n, f x y = g y (f (g z x) y))
  (B : ∀ x y : Fin n, f (f x y) (g x (g y x)) = x)
include A

/-- `(z ∘ x) · y` does not depend on `z`, and only on the class of `x`. -/
theorem same (x x' y z w : Fin n) (h : f x y = f x' y) : f (g z x) y = f (g w x') y := by
  refine inj_on (fun v => ∃ u, f u y = v) (g y) ?_ _ _ ⟨_, rfl⟩ ⟨_, rfl⟩ ?_
  · rintro _ ⟨u, rfl⟩
    exact ⟨f (g u u) y, ⟨_, rfl⟩, (A u y u).symm⟩
  · rw [← A, ← A, h]

theorem back (x x' z w : Fin n) (h : ∀ y, f (g z x) y = f (g w x') y) (y : Fin n) : f x y = f x' y := by
  rw [A x y z, h, ← A]

include B

/-- `x ↦ x ∘ (y ∘ x)` is one-to-one, hence onto. -/
theorem sur (y v : Fin n) : ∃ x, g x (g y x) = v := by
  obtain ⟨x, _, h⟩ := onto_on (fun _ => True) (fun x => g x (g y x)) (fun _ _ => trivial) (fun a b _ _ e => by
    have e : g a (g y a) = g b (g y b) := e
    have h := back A a b y y (back A (g y a) (g y b) a b (fun t => by rw [e]))
    rw [← B a y, e, h, B]) v trivial
  exact ⟨x, h⟩

theorem goal (a : Fin n) : f (f (f a a) a) a = f a a := by
  obtain ⟨x, hx⟩ := sur A B a a
  have h1 : f (f x a) a = x := by have h := B x a; rwa [hx] at h
  have h2 : f (g a x) a = g a (f a a) := by have h := A (g a x) a x; rwa [hx] at h
  have h3 : f x a = g a (g a (f a a)) := by rw [A x a a, h2]
  have h4 : f (f a a) a = g a (g a x) := by rw [A (f a a) a a, A (g a (f a a)) a a, ← h3, h1]
  rw [h4, same A (g a x) (g a x) a a x rfl, hx]
end

theorem fin_L22649 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y z : Fin n, f x y = g y (f (g z x) y)) →
    (∀ x y : Fin n, f (f x y) (g x (g y x)) = x) →
    (∀ x : Fin n, f (f (f x x) x) x = f x x) :=
  fun _ _ _ A B x => goal A B x

end Fin961942284

#print axioms Fin961942284.fin_L22649


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f x y) = (g y (f (g z x) y))
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f (f x y) (g x (g y x))) = x
def L22649 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (f (f (f x x) x) x) = (f x x)
theorem settled_finite_22649 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L22649 f g :=
  fun n f g hA hB => Fin961942284.fin_L22649 n f g hA hB
#print axioms settled_finite_22649
end CensusCheck
