/-! Laws 4704 and 12727 hold in every finite model of the pair 713501167. `f x y` is `x · y`, `g x y` is `x ∘ y`.
Core Lean only. -/

namespace Fin713501167

/-! ## Finite sets -/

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

/-- A map of `Fin n` under which every element of `P` is the image of an element of `P` permutes `P`. -/
theorem perm_on {n : Nat} (P : Fin n → Prop) (h : Fin n → Fin n) (sur : ∀ w, P w → ∃ a, P a ∧ h a = w) :
    (∀ a, P a → P (h a)) ∧ ∀ a b, P a → P b → h a = h b → a = b := by
  classical
  let s : Fin n → Fin n := fun w => if hw : P w then Classical.choose (sur w hw) else w
  have hs (w : Fin n) (hw : P w) : P (s w) ∧ h (s w) = w := by
    have := Classical.choose_spec (sur w hw)
    simpa [s, hw] using this
  have so := onto_on P s (fun w hw => (hs w hw).1)
    (fun u v hu hv e => by rw [← (hs u hu).2, e, (hs v hv).2])
  refine ⟨fun a pa => ?_, fun a b pa pb e => ?_⟩
  · obtain ⟨a', pa', rfl⟩ := so a pa
    rwa [(hs a' pa').2]
  · obtain ⟨a', pa', rfl⟩ := so a pa
    obtain ⟨b', pb', rfl⟩ := so b pb
    rw [(hs a' pa').2, (hs b' pb').2] at e
    rw [e]

/-! ## Quasigroups with ((xx)y)x = xy; `l x y` is `x \ y`, `r y x` is `y / x` -/

section Quasigroup
variable {Q : Type} {m l r : Q → Q → Q}
  (l1 : ∀ x y, m x (l x y) = y) (l2 : ∀ x y, l x (m x y) = y)
  (r1 : ∀ x y, m (r y x) x = y) (r2 : ∀ x y, r (m y x) x = y)
  (b : ∀ x y, m (m (m x x) y) x = m x y)

include r2 b in
theorem q13 (x y : Q) : r (m x y) x = m (m x x) y := by rw [← b, r2]

include r2 b in
theorem q16 (x : Q) : m (m x x) x = x := by rw [← q13 r2 b, r2]

include l1 l2 b in
theorem q12 (x y : Q) : l (m x x) y = l x (m y x) := by
  have h := b x (l (m x x) y)
  rw [l1] at h
  rw [h, l2]

include l1 r2 in
theorem q11 (x y : Q) : r y (l x y) = x := by
  have h := r2 (l x y) x
  rwa [l1] at h

include l1 l2 r2 b

theorem q14 (x y : Q) : r y (l x (m y x)) = m x x := by rw [← q12 l1 l2 b, q11 l1 r2]

include r1

theorem q20 (x : Q) : m (l x x) (l x x) = l x x := by
  have h18 := q14 l1 l2 r2 b x (m x x)
  rw [q16 r2 b] at h18
  have h17 := q14 l1 l2 r2 b (l x x) (r (m x x) (l x x))
  rw [r1, h18, q11 l1 r2] at h17
  exact h17.symm

theorem right_id (x y : Q) : m y (l x x) = y := by
  have h := q13 r2 b (l x x) (l (l x x) y)
  rw [l1, q20 l1 l2 r1 r2 b, l1] at h
  have h' := r1 (l x x) y
  rwa [h] at h'

/-- `x \ x` is constant. -/
theorem const (x y : Q) : l x x = l y y := by
  have h := l2 y (l x x)
  rw [right_id l1 l2 r1 r2 b] at h
  exact h.symm

/-- The right identity fixes `a` from the left, if some `k` has `k(ka) = a` and `s(k(s\a)) = ka` for all `s`. -/
theorem left_id (a x k : Q) (k1 : m k (m k a) = a) (k2 : ∀ s, m s (m k (l s a)) = m k a) : m (l x x) a = a := by
  have e (y : Q) : m y (l a a) = y := right_id l1 l2 r1 r2 b a y
  have c15 : m k a = m a k := by rw [← k2 a, e]
  have c18 : m (m a a) k = k := by rw [← q13 r2 b, ← c15, r2]
  have c19 (y : Q) : r y y = m y y := by
    have h := r2 y (m y y)
    rwa [q16 r2 b] at h
  have c23 : m k k = m a a := by
    have h := r2 k (m a a)
    rwa [c18, c19] at h
  have c24 (s : Q) : m k (l s a) = l s (m a k) := by rw [← c15, ← k2 s, l2]
  have c29 (y : Q) : l (r a y) (m a k) = m k y := by
    have h := l2 (r a y) y
    rw [r1] at h
    rw [← c24, h]
  have c32 (y : Q) : m k (l a y) = m (r y a) k := by
    have h := b k (l a y)
    rw [c23, ← q13 r2 b, l1] at h
    exact h.symm
  have c33 : l a (m (m a k) a) = m a k := by rw [← q12 l1 l2 b, ← c19, c29, c15]
  have c35 : m (m a k) k = a := by
    have h := c32 (m (m a k) a)
    rw [c33, r2, ← c15, k1] at h
    rw [← c15]
    exact h.symm
  have c36 : r a k = m a k := by
    have h := r2 k (m a k)
    rwa [c35] at h
  have c38 : l (m a k) (m a k) = m a a := by rw [← c23, ← c29 k, c36]
  rw [const l1 l2 r1 r2 b x (m a k), c38, q16 r2 b]
end Quasigroup

/-! ## The classes, the map `h` and the quasigroup on its image -/

/-- A chosen element `p u` in every class of elements with equal right translations of `f`. -/
theorem exists_rep {n : Nat} (f : Fin n → Fin n → Fin n) : ∃ p : Fin n → Fin n,
    (∀ u x, f x (p u) = f x u) ∧ ∀ u v, (∀ x, f x u = f x v) → p u = p v := by
  have ex (u : Fin n) : ∃ v, ∀ x, f x v = (fun x => f x u) x := ⟨u, fun _ => rfl⟩
  have same (φ ψ : Fin n → Fin n) (h1 : ∃ v, ∀ x, f x v = φ x) (h2 : ∃ v, ∀ x, f x v = ψ x) (e : φ = ψ) :
      Classical.choose h1 = Classical.choose h2 := by subst e; rfl
  exact ⟨fun u => Classical.choose (ex u), fun u => Classical.choose_spec (ex u),
    fun u v h => same _ _ (ex u) (ex v) (funext h)⟩

section
variable {n : Nat} {f g : Fin n → Fin n → Fin n}
  (A : ∀ x y z : Fin n, f x (g y (f z y)) = g x z)
  (B : ∀ x y : Fin n, f (f (f x x) y) x = f x y)
  {p h : Fin n → Fin n} (p0 : ∀ u x, f x (p u) = f x u) (pc : ∀ u v, (∀ x, f x u = f x v) → p u = p v)
  (hh : ∀ z, h z = p (g z (f z z)))

/-- The image of `h`. -/
def H (h : Fin n → Fin n) (v : Fin n) : Prop := ∃ z, h z = v

include A p0 hh in
theorem p1 (x z : Fin n) : g x z = f x (h z) := by rw [hh, p0, A]

include A p0 pc hh

/-- `T_y(h(z · y)) = h(z)`, where `T_y(v) = p(y · v)`. -/
theorem p3 (y z : Fin n) : p (f y (h (f z y))) = h z := by
  rw [← p1 A p0 hh, hh]
  exact pc _ _ (fun x => by rw [A, A])

/-- Point 1: every `T_y` permutes `H`. -/
theorem perm (y : Fin n) : (∀ a, H h a → H h (p (f y a))) ∧
    ∀ a b, H h a → H h b → p (f y a) = p (f y b) → a = b :=
  perm_on (H h) (fun v => p (f y v)) (by
    rintro _ ⟨z, rfl⟩
    exact ⟨h (f z y), ⟨_, rfl⟩, p3 A p0 pc hh y z⟩)

/-- On `H`, `T_y` depends only on the class of `y`. -/
theorem T_cls (y y' v : Fin n) (hy : ∀ x, f x y = f x y') (hv : H h v) : p (f y v) = p (f y' v) := by
  obtain ⟨z, hz⟩ := (perm A p0 pc hh y).1 v hv
  have e : v = h (f z y) := (perm A p0 pc hh y).2 _ _ hv ⟨_, rfl⟩ (by rw [p3 A p0 pc hh, hz])
  rw [← hz, e, hy z, p3 A p0 pc hh]

theorem T_p (y v : Fin n) (hv : H h v) : p (f (p y) v) = p (f y v) :=
  T_cls A p0 pc hh _ _ v (p0 y) hv

theorem cancel (y a z : Fin n) (ha : H h a) (e : p (f y a) = h z) : h (f z y) = a :=
  (perm A p0 pc hh y).2 _ _ ⟨_, rfl⟩ ha (by rw [p3 A p0 pc hh, e])

include B

/-- `B` on `H`. -/
theorem BH (r s : Fin n) (hr : H h r) (hs : H h s) :
    p (f (p (f (p (f r r)) s)) r) = p (f r s) := by
  rw [T_p A p0 pc hh _ r hr]
  have e : ∀ x, f x (f (p (f r r)) s) = f x (f (f r r) s) := fun x => by
    rw [← p0 (f (p (f r r)) s), T_p A p0 pc hh _ s hs, p0]
  rw [T_cls A p0 pc hh _ _ r e hr, B]

/-- `B` under `h`: if the class of `t` is the class of `r`, then `r(y(r h(t · y))) = h(t)`. -/
theorem hB (t y : Fin n) : p (f t (p (f y (p (f t (h (f t y))))))) = h t := by
  rw [← B t y, p3 A p0 pc hh, p3 A p0 pc hh, p3 A p0 pc hh]

/-- Point 2: right translations on `H` are permutations. -/
theorem permR (r : Fin n) (hr : H h r) : (∀ w, H h w → ∃ a, H h a ∧ p (f a r) = w) ∧
    ∀ a b, H h a → H h b → p (f a r) = p (f b r) → a = b := by
  have sur : ∀ w, H h w → ∃ a, H h a ∧ p (f a r) = w := by
    intro w hw
    obtain ⟨s, hs, e⟩ := onto_on (H h) (fun v => p (f r v)) (perm A p0 pc hh r).1 (perm A p0 pc hh r).2 w hw
    refine ⟨p (f (p (f r r)) s), (perm A p0 pc hh _).1 s hs, ?_⟩
    rw [BH A B p0 pc hh r s hr hs]
    exact e
  exact ⟨sur, (perm_on (H h) (fun a => p (f a r)) sur).2⟩

/-- For every `a` in `H` there is `k` in `H` with `k(ka) = a` and `s(k(s\a)) = ka` for all `s` in `H`. -/
theorem exists_k (a : Fin n) (ha : H h a) : ∃ k, H h k ∧ p (f k (p (f k a))) = a ∧
    ∀ s c, H h s → H h c → p (f s c) = a → p (f s (p (f k c))) = p (f k a) := by
  obtain ⟨z, hz⟩ := (perm A p0 pc hh a).1 a ha
  have ht : h (f z a) = a := cancel A p0 pc hh a a z ha hz.symm
  have hk : H h (p (f z a)) := (perm A p0 pc hh z).1 a ha
  have Tk (v : Fin n) (hv : H h v) := T_p A p0 pc hh (f z a) v hv
  have M (y v : Fin n) (hv : H h v) := (perm A p0 pc hh y).1 v hv
  have F (s c : Fin n) (hc : H h c) (e : p (f s c) = a) :
      p (f (p (f z a)) (p (f s (p (f (p (f z a)) c))))) = a := by
    have h1 := hB A B p0 pc hh (f z a) s
    rw [ht, cancel A p0 pc hh s c (f z a) hc (by rw [ht, e])] at h1
    rwa [Tk c hc, Tk _ (M _ _ (M _ _ hc))]
  obtain ⟨c, hc, e⟩ := onto_on (H h) (fun v => p (f (p (f z a)) v)) (perm A p0 pc hh _).1 (perm A p0 pc hh _).2 a ha
  have e : p (f (p (f z a)) c) = a := e
  have F0 := F _ c hc e
  rw [e] at F0
  refine ⟨p (f z a), hk, F0, fun s c hs hc e => ?_⟩
  exact (perm A p0 pc hh (p (f z a))).2 _ _ (M _ _ (M _ _ hc)) (M _ _ ha) (by rw [F s c hc e, F0])

/-- `h(y ∘ y)` is constant, and it is a left identity on `H`. -/
theorem main (y z x : Fin n) : h (g y y) = h (g z z) ∧ p (f (h (g y y)) (h x)) = h x := by
  let Q := { v : Fin n // H h v }
  let m : Q → Q → Q := fun a c => ⟨p (f a.1 c.1), (perm A p0 pc hh a.1).1 _ c.2⟩
  have exl (a c : Q) : ∃ d, m a d = c := by
    obtain ⟨d, hd, e⟩ := onto_on (H h) (fun v => p (f a.1 v)) (perm A p0 pc hh _).1 (perm A p0 pc hh _).2 c.1 c.2
    exact ⟨⟨d, hd⟩, Subtype.ext e⟩
  have exr (a c : Q) : ∃ d, m d a = c := by
    obtain ⟨d, hd, e⟩ := (permR A B p0 pc hh a.1 a.2).1 c.1 c.2
    exact ⟨⟨d, hd⟩, Subtype.ext e⟩
  have injl (a c d : Q) (e : m a c = m a d) : c = d :=
    Subtype.ext ((perm A p0 pc hh a.1).2 _ _ c.2 d.2 (congrArg Subtype.val e))
  have injr (a c d : Q) (e : m c a = m d a) : c = d :=
    Subtype.ext ((permR A B p0 pc hh a.1 a.2).2 _ _ c.2 d.2 (congrArg Subtype.val e))
  let l : Q → Q → Q := fun a c => Classical.choose (exl a c)
  let r : Q → Q → Q := fun c a => Classical.choose (exr a c)
  have l1 (a c : Q) : m a (l a c) = c := Classical.choose_spec (exl a c)
  have r1 (a c : Q) : m (r c a) a = c := Classical.choose_spec (exr a c)
  have l2 (a c : Q) : l a (m a c) = c := injl a _ _ (l1 a _)
  have r2 (a c : Q) : r (m c a) a = c := injr a _ _ (r1 a _)
  have b (a c : Q) : m (m (m a a) c) a = m a c := Subtype.ext (BH A B p0 pc hh a.1 c.1 a.2 c.2)
  let q : Fin n → Q := fun u => ⟨h u, u, rfl⟩
  have sq (u : Fin n) : q (g u u) = l (q u) (q u) := by
    refine injl (q u) _ _ ?_
    rw [l1]
    refine Subtype.ext ?_
    show p (f (h u) (h (g u u))) = h u
    rw [p1 A p0 hh, p3 A p0 pc hh]
  have e1 : q (g y y) = q (g z z) := by rw [sq, sq, const l1 l2 r1 r2 b (q y) (q z)]
  have e2 : m (q (g y y)) (q x) = q x := by
    obtain ⟨k, hk, k1, k2⟩ := exists_k A B p0 pc hh (h x) ⟨x, rfl⟩
    rw [sq]
    exact left_id l1 l2 r1 r2 b (q x) (q y) ⟨k, hk⟩ (Subtype.ext k1) (fun s =>
      Subtype.ext (k2 s.1 (l s (q x)).1 s.2 (l s (q x)).2 (congrArg Subtype.val (l1 s (q x)))))
  exact ⟨congrArg Subtype.val e1, congrArg Subtype.val e2⟩
end

theorem fin_L4704 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y z : Fin n, f x (g y (f z y)) = g x z) →
    (∀ x y : Fin n, f (f (f x x) y) x = f x y) →
    (∀ x y z : Fin n, g x (g y y) = g x (g z z)) := by
  intro n f g A B x y z
  obtain ⟨p, p0, pc⟩ := exists_rep f
  have hh : ∀ z, (fun z => p (g z (f z z))) z = p (g z (f z z)) := fun _ => rfl
  rw [p1 A p0 hh x (g y y), p1 A p0 hh x (g z z), (main A B p0 pc hh y z x).1]

theorem fin_L12727 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n),
    (∀ x y z : Fin n, f x (g y (f z y)) = g x z) →
    (∀ x y : Fin n, f (f (f x x) y) x = f x y) →
    (∀ x y : Fin n, g x (g x (g y y)) = g x x) := by
  intro n f g A B x y
  obtain ⟨p, p0, pc⟩ := exists_rep f
  have hh : ∀ z, (fun z => p (g z (f z z))) z = p (g z (f z z)) := fun _ => rfl
  generalize (fun z => p (g z (f z z))) = h at hh
  rw [p1 A p0 hh x (g x (g y y)), p1 A p0 hh x (g y y),
    cancel A p0 pc hh (h (g y y)) (h x) x ⟨x, rfl⟩ (main A B p0 pc hh y y x).2, ← p1 A p0 hh]

end Fin713501167

#print axioms Fin713501167.fin_L4704
#print axioms Fin713501167.fin_L12727


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f x (g y (f z y))) = (g x z)
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f (f (f x x) y) x) = (f x y)
def L4704 {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (g x (g y y)) = (g x (g z z))
theorem settled_finite_4704 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L4704 f g :=
  fun n f g hA hB => Fin713501167.fin_L4704 n f g hA hB
#print axioms settled_finite_4704
def L12727 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g x (g x (g y y))) = (g x x)
theorem settled_finite_12727 : ∀ (n : Nat) (f g : Fin n → Fin n → Fin n), A f g → B f g → L12727 f g :=
  fun n f g hA hB => Fin713501167.fin_L12727 n f g hA hB
#print axioms settled_finite_12727
end CensusCheck
