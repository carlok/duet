/-! Law 39904 holds in every finite model of the pair 1529556819. `f x y` is `x · y`, `g x y` is `x ∘ y`.
Core Lean only. -/

namespace Fin1529556819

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

section
variable {n : Nat} {f g : Fin n → Fin n → Fin n}
  (A : ∀ x y z : Fin n, f x (f y (f z (g z y))) = x)
  (B : ∀ x y : Fin n, f (g x (g (f y x) x)) x = y)
include B

/-- `t ↦ t · x` is one-to-one. -/
theorem inj (x a b : Fin n) (e : f a x = f b x) : a = b := by rw [← B x a, e, B]

/-- The first finiteness fact: the four maps in `B` may be rotated. -/
theorem fin1 (x y : Fin n) : g (f (f (g x y) x) x) x = y := by
  obtain ⟨t, _, ht⟩ := onto_on (fun _ => True) (fun t => g (f t x) x) (fun _ _ => trivial) (fun a b _ _ e => by
    have e : g (f a x) x = g (f b x) x := e
    rw [← B x a, e, B]) y trivial
  have ht : g (f t x) x = y := ht
  rw [← ht, B]

theorem div (x b : Fin n) : g x (g (f (f b x) x) x) = b := inj B x _ _ (B x (f b x))

include A

/-- `S x b`: the element `x · b` is a right identity of `·`. -/
theorem up (x b : Fin n) (h : ∀ w, f w (f x b) = w) : ∀ w, f w (g (f (f b x) x) x) = w := by
  intro w
  have h1 := A w (g (f (f b x) x) x) x
  rwa [div B, h] at h1

theorem up' (x b : Fin n) (h : ∀ w, f w (f x b) = w) : ∀ w, f w (f x (f (f b x) x)) = w := by
  intro w
  have h1 := A w x (f (f b x) x)
  rwa [up A B x b h] at h1

/-- The second finiteness fact. -/
theorem fin2 (x b : Fin n) (h : ∀ w, f w (f x (f (f b x) x)) = w) : ∀ w, f w (f x b) = w := by
  obtain ⟨a, ha, e⟩ := onto_on (fun b => ∀ w, f w (f x b) = w) (fun b => f (f b x) x) (fun b hb => up' A B x b hb)
    (fun a b _ _ e => inj B x _ _ (inj B x _ _ e)) (f (f b x) x) h
  rwa [inj B x _ _ (inj B x _ _ e)] at ha

theorem goal (x : Fin n) : f x (g (f (g x x) x) x) = x := by
  have h1 : ∀ w, f w (f x (f (f (f (g x x) x) x) x)) = w := by
    intro w
    have h := A w x (f (f (g x x) x) x)
    rwa [fin1 B] at h
  have h2 := fin2 A B x _ h1
  obtain ⟨q, _, hq⟩ := onto_on (fun _ => True) (fun t => f t x) (fun _ _ => trivial) (fun a b _ _ e => inj B x a b e)
    (g x x) trivial
  have hq : f q x = g x x := hq
  rw [← hq] at h2
  have h3 := up A B x q (fin2 A B x q h2) x
  rwa [hq] at h3
end

theorem fin_L39904 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y z : Fin n, f x (f y (f z (g z y))) = x) →
    (∀ x y : Fin n, f (g x (g (f y x) x)) x = y) →
    (∀ x : Fin n, f x (g (f (g x x) x) x) = x) :=
  fun _ _ _ A B x => goal A B x

end Fin1529556819

#print axioms Fin1529556819.fin_L39904


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f x (f y (f z (g z y)))) = x
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f (g x (g (f y x) x)) x) = y
def L39904 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (f x (g (f (g x x) x) x)) = x
theorem settled_finite_39904 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L39904 f g :=
  fun n f g hA hB => Fin1529556819.fin_L39904 n f g hA hB
#print axioms settled_finite_39904
end CensusCheck
