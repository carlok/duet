/-! Laws 66251, 1777 and 38139 hold in every finite model of the pair 1595417363. `f x y` is `x · y`, `g x y` is `x ∘ y`.
Core Lean only. `S u` is the set of all `z · u`; the proof shows that all these sets have the same size. -/

namespace Fin1595417363

/-! ## Finite sets -/

section Finite
open Classical

/-- A map that is one-to-one on `P` and maps `P` into `P` maps `P` onto `P`, if a list contains every element. -/
theorem onto_on {α : Type} (all : List α) (nd : all.Nodup) (mem : ∀ a, a ∈ all) (P : α → Prop) (h : α → α)
    (maps : ∀ a, P a → P (h a)) (inj : ∀ a b, P a → P b → h a = h b → a = b) (w : α) (pw : P w) :
    ∃ a, P a ∧ h a = w := by
  apply Classical.byContradiction
  intro hw
  let l := all.filter (fun a => decide (P a))
  have hl (a : α) : a ∈ l ↔ P a := by simp [l, List.mem_filter, mem]
  have nl : l.Nodup := nd.sublist List.filter_sublist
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

def pairs (n : Nat) : List (Fin n × Fin n) :=
  (List.finRange n).flatMap (fun a => (List.finRange n).map (fun b => (a, b)))

theorem mem_pairs {n : Nat} (p : Fin n × Fin n) : p ∈ pairs n := by
  simp only [pairs, List.mem_flatMap, List.mem_map]
  exact ⟨p.1, List.mem_finRange _, p.2, List.mem_finRange _, rfl⟩

theorem nodup_pairs (n : Nat) : (pairs n).Nodup := by
  refine List.pairwise_flatMap.2 ⟨fun a _ => ?_, ?_⟩
  · exact List.pairwise_map.2 ((List.nodup_finRange n).imp (fun hab e => hab (congrArg Prod.snd e)))
  · refine (List.nodup_finRange n).imp (fun hab x hx y hy e => ?_)
    obtain ⟨_, _, rfl⟩ := List.mem_map.1 hx
    obtain ⟨_, _, rfl⟩ := List.mem_map.1 hy
    exact hab (congrArg Prod.fst e)

variable {n : Nat}

noncomputable def elems (P : Fin n → Prop) : List (Fin n) := (List.finRange n).filter (fun a => decide (P a))

/-- The number of elements of `P`. -/
noncomputable def size (P : Fin n → Prop) : Nat := (elems P).length

theorem mem_elems (P : Fin n → Prop) (a : Fin n) : a ∈ elems P ↔ P a := by
  simp [elems, List.mem_filter, List.mem_finRange]

theorem nodup_elems (P : Fin n → Prop) : (elems P).Nodup := (List.nodup_finRange n).sublist List.filter_sublist

theorem size_le {P Q : Fin n → Prop} (h : Fin n → Fin n) (maps : ∀ a, P a → Q (h a))
    (inj : ∀ a b, P a → P b → h a = h b → a = b) : size P ≤ size Q := by
  have nd : ((elems P).map h).Nodup :=
    List.pairwise_map.2 (List.Pairwise.imp_of_mem
      (fun ha hb hab e => hab (inj _ _ ((mem_elems P _).1 ha) ((mem_elems P _).1 hb) e)) (nodup_elems P))
  have := nd.length_le_of_subset (l₂ := elems Q) (fun a ha => by
    obtain ⟨b, hb, rfl⟩ := List.mem_map.1 ha
    exact (mem_elems Q _).2 (maps b ((mem_elems P b).1 hb)))
  simpa [size] using this

theorem exists_inj {P Q : Fin n → Prop} (le : size P ≤ size Q) :
    ∃ h : Fin n → Fin n, (∀ a, P a → Q (h a)) ∧ ∀ a b, P a → P b → h a = h b → a = b := by
  have lt (a : Fin n) (ha : P a) : (elems P).idxOf a < (elems Q).length :=
    Nat.lt_of_lt_of_le (List.idxOf_lt_length_iff.2 ((mem_elems P a).2 ha)) le
  refine ⟨fun a => if h : (elems P).idxOf a < (elems Q).length then (elems Q)[(elems P).idxOf a] else a, ?_, ?_⟩
  · intro a ha
    simp only [lt a ha, dite_eq_left]
    exact (mem_elems Q _).1 (List.getElem_mem _)
  · intro a b ha hb e
    simp only [lt a ha, lt b hb, dite_eq_left] at e
    have e := (nodup_elems Q).getElem_inj.1 e
    have h1 := List.getElem_idxOf (List.idxOf_lt_length_iff.2 ((mem_elems P a).2 ha))
    have h2 := List.getElem_idxOf (List.idxOf_lt_length_iff.2 ((mem_elems P b).2 hb))
    rw [← h1, ← h2]
    simp only [e]

theorem exists_min (c : Fin n → Nat) (x : Fin n) : ∃ u, ∀ y, c u ≤ c y := by
  generalize hm : c x = m
  induction m using Nat.strongRecOn generalizing x with
  | ind m ih =>
    by_cases h : ∀ y, c x ≤ c y
    · exact ⟨x, h⟩
    · obtain ⟨y, hy⟩ := Classical.not_forall.1 h
      exact ih (c y) (by omega) y rfl

end Finite

/-! ## The two finiteness facts -/

section Facts
variable {n : Nat} (f g : Fin n → Fin n → Fin n)

def S (u : Fin n) : Fin n → Prop := fun s => ∃ k, f k u = s

/-- `S u` has the least size. -/
def K (u : Fin n) : Prop := ∀ y, size (S f u) ≤ size (S f y)

variable {f g} (A : ∀ x y : Fin n, g x (f x (f y (g y x))) = x) (B : ∀ x y z : Fin n, g (f x y) (f z (g y x)) = x)
include B

/-- For `x` in `K` the map `(y, t) ↦ (ι y t, y · x)` on pairs with `t` in `S x` is one-to-one, hence onto. -/
theorem step (x : Fin n) (hx : K f x) : ∃ ι : Fin n → Fin n → Fin n,
    (∀ y t, S f x t → S f (g x y) (ι y t)) ∧
    ∀ p s, S f x p → f (g p s) x = p ∧ ∃ t, S f x t ∧ ι (g p s) t = s := by
  obtain ⟨ι, hι⟩ := Classical.axiomOfChoice (fun y => exists_inj (hx (g x y)))
  refine ⟨ι, fun y => (hι y).1, ?_⟩
  have maps (y : Fin n) := (hι y).1
  have inj (y : Fin n) := (hι y).2
  have val (y t : Fin n) (ht : S f x t) : g (f y x) (ι y t) = y := by
    obtain ⟨k, hk⟩ := maps y t ht
    rw [← hk, B]
  intro p s hp
  obtain ⟨⟨y, t⟩, ht, e⟩ := onto_on (pairs n) (nodup_pairs n) mem_pairs (fun q => S f x q.2)
    (fun q => (ι q.1 q.2, f q.1 x)) (fun q _ => ⟨q.1, rfl⟩) (fun a b ha hb e => by
      have e1 : ι a.1 a.2 = ι b.1 b.2 := congrArg Prod.fst e
      have e2 : f a.1 x = f b.1 x := congrArg Prod.snd e
      have e3 : a.1 = b.1 := by rw [← val a.1 a.2 ha, e1, e2, val b.1 b.2 hb]
      refine Prod.ext e3 (inj a.1 _ _ ha hb ?_)
      rw [e1, e3]) (s, p) hp
  have e1 : ι y t = s := congrArg Prod.fst e
  have e2 : f y x = p := congrArg Prod.snd e
  have e3 : g p s = y := by rw [← e1, ← e2, val y t ht]
  rw [e3]
  exact ⟨e2, t, ht, e1⟩

theorem K_of (u a b : Fin n) (hu : K f u) (h : S f u (f a b)) : K f (g b a) := by
  obtain ⟨ι, _, hι⟩ := step B u hu
  have ex (s : Fin n) (hs : S f (g b a) s) : ∃ t, S f u t ∧ ι a t = s := by
    obtain ⟨k, hk⟩ := hs
    have e : g (f a b) s = a := by rw [← hk, B]
    have := (hι (f a b) s h).2
    rwa [e] at this
  intro y
  refine Nat.le_trans ?_ (hu y)
  classical
  refine size_le (fun s => if hs : S f (g b a) s then Classical.choose (ex s hs) else s) (fun s hs => ?_)
    (fun s s' hs hs' e => ?_)
  · simp only [hs, dite_eq_left]
    exact (Classical.choose_spec (ex s hs)).1
  · simp only [hs, hs', dite_eq_left] at e
    rw [← (Classical.choose_spec (ex s hs)).2, e, (Classical.choose_spec (ex s' hs')).2]

include A

theorem K_all (w : Fin n) : K f w := by
  obtain ⟨x, hx⟩ := exists_min (fun u => size (S f u)) w
  have cover (p : Fin n) : ∃ u, K f u ∧ S f u p := by
    obtain ⟨ι, maps, hι⟩ := step B x hx
    obtain ⟨_, t, ht, e⟩ := hι (f x x) p ⟨x, rfl⟩
    refine ⟨g x (g (f x x) p), K_of B x _ x hx ?_, ?_⟩
    · rw [(hι (f x x) p ⟨x, rfl⟩).1]
      exact ⟨x, rfl⟩
    · have h := maps (g (f x x) p) t ht
      rwa [e] at h
  obtain ⟨u, hu, h⟩ := cover (f (f w (f w (g w w))) w)
  have h := K_of B u _ _ hu h
  rwa [A] at h

theorem f1 (y x s : Fin n) : f (g (f y x) s) x = f y x := by
  obtain ⟨_, _, hι⟩ := step B x (K_all A B x)
  exact (hι (f y x) s ⟨y, rfl⟩).1

theorem f2 (p x s : Fin n) : ∃ k, f k (g x (g (f p x) s)) = s := by
  obtain ⟨ι, maps, hι⟩ := step B x (K_all A B x)
  obtain ⟨_, t, ht, e⟩ := hι (f p x) s ⟨p, rfl⟩
  have h := maps (g (f p x) s) t ht
  rwa [e] at h

/-! ## Equational consequences -/

theorem c7 (s t x p : Fin n) : f (g s t) (g x (g (f p x) s)) = s := by
  obtain ⟨k, hk⟩ := f2 A B p x s
  have h := f1 A B k (g x (g (f p x) s)) t
  rwa [hk] at h

theorem c12 (x a : Fin n) : g (g x a) (f (g x a) a) = g x a := by
  have h := c7 A B a (g (f a a) x) (g a (g (f a a) x)) (g x x)
  rw [c7 A B x x a a] at h
  have h' := A (g x a) (g a (g (f a a) x))
  rwa [h] at h'

theorem c11 (x y z w : Fin n) : f x (g y (g (f z y) (f x w))) = f x w := by
  have h := c7 A B (f x w) (f x (g w x)) y z
  rwa [B] at h

theorem c14 (x y z : Fin n) : g x (f x (f y (g z x))) = x := by
  have h := c12 A B (f x z) (f y (g z x))
  rwa [B] at h

theorem c15 (x y z w v : Fin n) : f x (g (g y (g (f z y) x)) x) = f x (f w (g v x)) := by
  have h := c11 A B x (g y (g (f z y) x)) (g x x) (f w (g v x))
  rwa [c7 A B, c14 A B] at h

theorem c18 (x y z w v : Fin n) : f x (f y (g z x)) = f x (f w (g v x)) := by
  rw [← c15 A B x x x y z, c15 A B x x x w v]

theorem c17 (x y : Fin n) : f (f x y) y = f x y := by
  have h := f1 A B x y (f (f x y) (f x (g x (f x y))))
  rwa [A] at h

theorem c20 (x y z : Fin n) : f x (g y (g (f z y) x)) = x := by
  obtain ⟨k, hk⟩ := f2 A B z y x
  have h := c17 A B k (g y (g (f z y) x))
  rwa [hk] at h

theorem c21 (x y z w : Fin n) : f (g x y) (f z (g w (g x y))) = f (g x y) y := by
  obtain ⟨k, hk⟩ := f2 A B (g x x) (g x (g (f x x) x)) y
  rw [c7 A B] at hk
  rw [c18 A B (g x y) z w k (g x (g (f x x) x)), hk]

theorem c22 (x y : Fin n) : g (g (f x y) y) (f x y) = g (f x y) y := by
  have h := A (g (f x y) y) y
  rwa [c20 A B, f1 A B] at h

theorem c23 (x y : Fin n) : f (g (f x y) y) (f x y) = f x y := by
  have h := c21 A B (g (f x y) y) (f x y) x x
  rw [c22 A B, c21 A B, f1 A B] at h
  exact h.symm

theorem idem (x : Fin n) : f x x = x := by
  obtain ⟨k, hk⟩ := f2 A B x x x
  have h := c17 A B (g (f k (g x (g (f x x) x))) (g x (g (f x x) x))) (f k (g x (g (f x x) x)))
  rwa [c23 A B, hk] at h

theorem c28 (x : Fin n) : g x (g x x) = x := by
  have h := c7 A B x (g x x) x x
  rwa [idem A B x, idem A B] at h

theorem c31 (x y : Fin n) : f (g x y) x = x := by
  have h := f1 A B x x y
  rwa [idem A B] at h

theorem c32 (x y : Fin n) : f (g x x) (f y x) = x := by
  have h := c21 A B x x y x
  rwa [c28 A B, c31 A B] at h

theorem c33 (x y : Fin n) : f x (f y x) = x := by
  have h := c17 A B (g x x) (f y x)
  rwa [c32 A B] at h

theorem c35 (x y : Fin n) : g x (f y x) = g x x := by
  have h := B (g x x) x y
  rwa [c31 A B, c28 A B] at h

theorem c36 (x y z : Fin n) : f (g x y) (f z x) = x := by
  have h := f1 A B (g x x) (f z x) y
  rwa [c32 A B] at h

theorem c38 (x y : Fin n) : g (f x y) (g y y) = f x y := by
  have h := B (f x y) y (g y (f x y))
  rwa [idem A B, c17 A B, c35 A B] at h

theorem c39 (x y z : Fin n) : f x (f y (f x z)) = f x z := by
  have h := c36 A B (f x z) (f x (g z x)) y
  rwa [B] at h

theorem c40 (x y z : Fin n) : f (f x y) (f z y) = f x y := by
  have h := c20 A B (f x y) (f z y) y
  rwa [c33 A B, c35 A B, c38 A B] at h

theorem c41 (x y z : Fin n) : f x (f y z) = f x z := by
  have h := c39 A B x (f y z) z
  rwa [c40 A B] at h

theorem c43 (x y z : Fin n) : f x (g y (g y z)) = f x z := by
  have h := c7 A B z z y y
  rw [idem A B] at h
  rw [← c41 A B x (g z z) (g y (g y z)), h]

theorem c46 (x y z : Fin n) : g x (f y z) = g x z := by
  have h := B (g x z) x y
  rwa [c31 A B, c43 A B] at h

theorem c48 (x y : Fin n) : g x (g y x) = x := by
  have h := c14 A B x x y
  rwa [c46 A B, c46 A B] at h

theorem c49 (x y : Fin n) : g (g x y) y = g x y := by
  have h := c12 A B x y
  rwa [c46 A B] at h
end Facts

theorem fin_L66251 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y : Fin n, g x (f x (f y (g y x))) = x) →
    (∀ x y z : Fin n, g (f x y) (f z (g y x)) = x) →
    (∀ x y z : Fin n, f (g (g x (f y z)) z) x = x) :=
  fun _ _ _ A B x y z => by rw [c46 A B, c49 A B, c31 A B]

theorem fin_L1777 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y : Fin n, g x (f x (f y (g y x))) = x) →
    (∀ x y z : Fin n, g (f x y) (f z (g y x)) = x) →
    (∀ x : Fin n, g x (g (g x x) x) = x) :=
  fun _ _ g A B x => c48 A B x (g x x)

theorem fin_L38139 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y : Fin n, g x (f x (f y (g y x))) = x) →
    (∀ x y z : Fin n, g (f x y) (f z (g y x)) = x) →
    (∀ x y : Fin n, g x (g (f y (f x y)) x) = x) :=
  fun _ f _ A B x y => c48 A B x (f y (f x y))

end Fin1595417363

#print axioms Fin1595417363.fin_L66251
#print axioms Fin1595417363.fin_L1777
#print axioms Fin1595417363.fin_L38139


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g x (f x (f y (g y x)))) = x
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (g (f x y) (f z (g y x))) = x
def L66251 {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (g (g x (f y z)) z) x) = x
theorem settled_finite_66251 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L66251 f g :=
  fun n f g hA hB => Fin1595417363.fin_L66251 n f g hA hB
#print axioms settled_finite_66251
def L1777 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (g x (g (g x x) x)) = x
theorem settled_finite_1777 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L1777 f g :=
  fun n f g hA hB => Fin1595417363.fin_L1777 n f g hA hB
#print axioms settled_finite_1777
def L38139 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g x (g (f y (f x y)) x)) = x
theorem settled_finite_38139 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L38139 f g :=
  fun n f g hA hB => Fin1595417363.fin_L38139 n f g hA hB
#print axioms settled_finite_38139
end CensusCheck
