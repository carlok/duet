/-
Pair 1524942442, by greedy completion on Nat.
F a b c reads "a * b = c" and G a b c reads "a o b = c" in a partial table; n bounds all elements in use.
The invariants below survive the definition of one more product with a fresh value, so the partial table
0 o 0 = 1, 0 * 1 = 2, 2 o 1 = 0 extends to total operations satisfying both laws.
-/
structure St where
  n : Nat
  F : Nat → Nat → Nat → Prop
  G : Nat → Nat → Nat → Prop

structure Good (s : St) : Prop where
  bF : ∀ {a b c}, s.F a b c → a < s.n ∧ b < s.n ∧ c < s.n
  bG : ∀ {a b c}, s.G a b c → a < s.n ∧ b < s.n ∧ c < s.n
  fF : ∀ {a b c d}, s.F a b c → s.F a b d → c = d
  fG : ∀ {a b c d}, s.G a b c → s.G a b d → c = d
  lB : ∀ {y z u k x w}, s.G y z u → s.G z y k → s.F x u w → s.G w k x
  lA : ∀ {y x c w v}, s.G y x c → s.F x c w → s.F y w v → s.F x v x
  lP : ∀ {x b c u}, s.G x b c → s.G b x u → s.F b c u → s.F x b x
  inj : ∀ {x y m z}, s.F x m z → s.F y m z → x = y

def Le (s t : St) : Prop := (∀ {a b c}, s.F a b c → t.F a b c) ∧ (∀ {a b c}, s.G a b c → t.G a b c)

theorem Le.refl (s : St) : Le s s := ⟨id, id⟩
theorem Le.trans {s t u : St} (h : Le s t) (k : Le t u) : Le s u :=
  ⟨fun x => k.1 (h.1 x), fun x => k.2 (h.2 x)⟩

/-- enlarge the bound so that two given numbers are below it -/
theorem widen {s : St} (hs : Good s) (a b : Nat) : ∃ t, Good t ∧ Le s t ∧ a < t.n ∧ b < t.n := by
  refine ⟨⟨s.n + a + b + 1, s.F, s.G⟩, ⟨?_, ?_, hs.fF, hs.fG, hs.lB, hs.lA, hs.lP, hs.inj⟩, ⟨id, id⟩, ?_, ?_⟩
  · intro a b c h; have := hs.bF h; simp only; omega
  · intro a b c h; have := hs.bG h; simp only; omega
  · simp only; omega
  · simp only; omega

/-- X * U := Z with Z fresh -/
def stepF (s : St) (X U : Nat) : St where
  n := s.n + 1
  F a b c := s.F a b c ∨ (a = X ∧ b = U ∧ c = s.n) ∨ (b = s.n ∧ c = a ∧ ∃ d, s.F a d U ∧ s.G X a d)
  G a b c := s.G a b c ∨ (a = s.n ∧ c = X ∧ ∃ y z, s.G y z U ∧ s.G z y b)

theorem stepF_inv {s : St} (hs : Good s) {X U : Nat} (hX : X < s.n) (hU : U < s.n)
    (hn : ¬ ∃ c, s.F X U c) : Good (stepF s X U) where
  bF := by
    intro a b c h
    simp only [stepF] at h ⊢
    rcases h with h | ⟨h1, h2, h3⟩ | ⟨h1, h2, d, h3, h4⟩
    · have := hs.bF h; omega
    · omega
    · have := hs.bF h3; omega
  bG := by
    intro a b c h
    simp only [stepF] at h ⊢
    rcases h with h | ⟨h1, h2, y, z, h3, h4⟩
    · have := hs.bG h; omega
    · have := hs.bG h4; omega
  fF := by
    intro a b c d h k
    simp only [stepF] at h k
    rcases h with h | ⟨h1, h2, h3⟩ | ⟨h1, h2, e, h3, h4⟩ <;>
      rcases k with k | ⟨k1, k2, k3⟩ | ⟨k1, k2, e', k3, k4⟩
    · exact hs.fF h k
    · subst k1 k2; exact absurd ⟨_, h⟩ hn
    · have := hs.bF h; omega
    · subst h1 h2; exact absurd ⟨_, k⟩ hn
    · omega
    · omega
    · have := hs.bF k; omega
    · omega
    · omega
  fG := by
    intro a b c d h k
    simp only [stepF] at h k
    rcases h with h | ⟨h1, h2, _⟩ <;> rcases k with k | ⟨k1, k2, _⟩
    · exact hs.fG h k
    · have := hs.bG h; omega
    · have := hs.bG k; omega
    · omega
  lB := by
    intro y z u k x w h1 h2 h3
    simp only [stepF] at h1 h2 h3 ⊢
    rcases h1 with h1 | ⟨e1, e2, p, q, e3, e4⟩
    · have b1 := hs.bG h1
      rcases h2 with h2 | ⟨e1, _⟩
      · rcases h3 with h3 | ⟨e1, e2, e3⟩ | ⟨e1, _⟩
        · exact Or.inl (hs.lB h1 h2 h3)
        · subst e1 e2; exact Or.inr ⟨e3, rfl, y, z, h1, h2⟩
        · omega
      · omega
    · have b4 := hs.bG e4
      rcases h2 with h2 | ⟨f1, _⟩
      · have := hs.bG h2; omega
      · omega
  lA := by
    intro y x c w v h1 h2 h3
    simp only [stepF] at h1 h2 h3 ⊢
    rcases h1 with h1 | ⟨e1, _⟩
    · have b1 := hs.bG h1
      rcases h2 with h2 | ⟨e1, e2, e3⟩ | ⟨e1, _⟩
      · have b2 := hs.bF h2
        rcases h3 with h3 | ⟨e1, e2, e3⟩ | ⟨e1, _⟩
        · exact Or.inl (hs.lA h1 h2 h3)
        · subst e1 e2; exact Or.inr (Or.inr ⟨e3, trivial, c, h2, h1⟩)
        · omega
      · subst e1 e2
        rcases h3 with h3 | ⟨_, f2, _⟩ | ⟨_, f2, d, f3, f4⟩
        · have := hs.bF h3; omega
        · omega
        · subst f2; exact Or.inl (hs.lP f4 h1 f3)
      · omega
    · rcases h3 with h3 | ⟨f1, _⟩ | ⟨_, _, d, f3, _⟩
      · have := hs.bF h3; omega
      · omega
      · have := hs.bF f3; omega
  lP := by
    intro x b c u h1 h2 h3
    simp only [stepF] at h1 h2 h3 ⊢
    rcases h1 with h1 | ⟨e1, e2, p, q, e3, e4⟩
    · have b1 := hs.bG h1
      rcases h2 with h2 | ⟨e1, _⟩
      · have b2 := hs.bG h2
        rcases h3 with h3 | ⟨_, _, e3⟩ | ⟨e1, _⟩
        · exact Or.inl (hs.lP h1 h2 h3)
        · omega
        · omega
      · omega
    · have b4 := hs.bG e4
      rcases h2 with h2 | ⟨f1, _⟩
      · have := hs.bG h2; omega
      · omega
  inj := by
    intro x y m z h k
    simp only [stepF] at h k
    rcases h with h | ⟨h1, h2, h3⟩ | ⟨h1, h2, e, h3, h4⟩ <;>
      rcases k with k | ⟨k1, k2, k3⟩ | ⟨k1, k2, e', k3, k4⟩
    · exact hs.inj h k
    · have := hs.bF h; omega
    · have := hs.bF h; omega
    · have := hs.bF k; omega
    · omega
    · omega
    · have := hs.bF k; omega
    · omega
    · omega

/-- A o B := N with N fresh -/
def stepG (s : St) (A B : Nat) : St where
  n := s.n + 1
  F := s.F
  G a b c := s.G a b c ∨ (a = A ∧ b = B ∧ c = s.n) ∨ (b = s.n ∧ ∃ m, s.G B A m ∧ s.F c m a)

theorem stepG_inv {s : St} (hs : Good s) {A B : Nat} (hA : A < s.n) (hB : B < s.n)
    (hn : ¬ ∃ c, s.G A B c) : Good (stepG s A B) where
  bF := by
    intro a b c h
    simp only [stepG] at h ⊢
    have := hs.bF h; omega
  bG := by
    intro a b c h
    simp only [stepG] at h ⊢
    rcases h with h | ⟨h1, h2, h3⟩ | ⟨h1, m, h2, h3⟩
    · have := hs.bG h; omega
    · omega
    · have := hs.bF h3; omega
  fF := hs.fF
  fG := by
    intro a b c d h k
    simp only [stepG] at h k
    rcases h with h | ⟨h1, h2, h3⟩ | ⟨h1, m, h2, h3⟩ <;>
      rcases k with k | ⟨k1, k2, k3⟩ | ⟨k1, m', k2, k3⟩
    · exact hs.fG h k
    · subst k1 k2; exact absurd ⟨_, h⟩ hn
    · have := hs.bG h; omega
    · subst h1 h2; exact absurd ⟨_, k⟩ hn
    · omega
    · omega
    · have := hs.bG k; omega
    · omega
    · have e := hs.fG h2 k2; subst e; exact hs.inj h3 k3
  lB := by
    intro y z u k x w h1 h2 h3
    simp only [stepG] at h1 h2 h3 ⊢
    have b3 := hs.bF h3
    rcases h1 with h1 | ⟨_, _, e3⟩ | ⟨e1, m, e2, e3⟩
    · have b1 := hs.bG h1
      rcases h2 with h2 | ⟨e1, e2, e3⟩ | ⟨e1, _⟩
      · exact Or.inl (hs.lB h1 h2 h3)
      · subst e1 e2; exact Or.inr (Or.inr ⟨e3, u, h1, h3⟩)
      · omega
    · omega
    · rcases h2 with h2 | ⟨f1, _⟩ | ⟨_, m', _, f3⟩
      · have := hs.bG h2; omega
      · omega
      · have := hs.bF f3; omega
  lA := by
    intro y x c w v h1 h2 h3
    simp only [stepG] at h1 h2 h3 ⊢
    have b2 := hs.bF h2
    rcases h1 with h1 | ⟨_, _, e3⟩ | ⟨e1, _⟩
    · exact hs.lA h1 h2 h3
    · omega
    · omega
  lP := by
    intro x b c u h1 h2 h3
    simp only [stepG] at h1 h2 h3 ⊢
    have b3 := hs.bF h3
    rcases h1 with h1 | ⟨_, _, e3⟩ | ⟨e1, _⟩
    · have b1 := hs.bG h1
      rcases h2 with h2 | ⟨_, _, e3⟩ | ⟨e1, _⟩
      · exact hs.lP h1 h2 h3
      · omega
      · omega
    · omega
    · omega
  inj := hs.inj

/-- one more pair of arguments -/
theorem ext {s : St} (hs : Good s) (a b : Nat) :
    ∃ t, Good t ∧ Le s t ∧ (∃ c, t.F a b c) ∧ (∃ c, t.G a b c) := by
  obtain ⟨t, ht, hst, ha, hb⟩ := widen hs a b
  have h1 : ∃ u, Good u ∧ Le t u ∧ (∃ c, u.F a b c) ∧ a < u.n ∧ b < u.n := by
    by_cases h : ∃ c, t.F a b c
    · exact ⟨t, ht, Le.refl t, h, ha, hb⟩
    · exact ⟨stepF t a b, stepF_inv ht ha hb h, ⟨Or.inl, Or.inl⟩, ⟨t.n, Or.inr (Or.inl ⟨rfl, rfl, rfl⟩)⟩,
        Nat.lt_succ_of_lt ha, Nat.lt_succ_of_lt hb⟩
  obtain ⟨u, hu, htu, hF, ha', hb'⟩ := h1
  by_cases h : ∃ c, u.G a b c
  · exact ⟨u, hu, hst.trans htu, hF, h⟩
  · exact ⟨stepG u a b, stepG_inv hu ha' hb' h, (hst.trans htu).trans ⟨id, Or.inl⟩, hF,
      ⟨u.n, Or.inr (Or.inl ⟨rfl, rfl, rfl⟩)⟩⟩

theorem row {s : St} (hs : Good s) (a : Nat) : ∀ j, ∃ t, Good t ∧ Le s t ∧
    ∀ b, b < j → (∃ c, t.F a b c) ∧ (∃ c, t.G a b c)
  | 0 => ⟨s, hs, Le.refl s, fun b h => absurd h (Nat.not_lt_zero b)⟩
  | j + 1 => by
      obtain ⟨t, ht, hst, h⟩ := row hs a j
      obtain ⟨u, hu, htu, h1, h2⟩ := ext ht a j
      refine ⟨u, hu, hst.trans htu, fun b hb => ?_⟩
      rcases Nat.lt_succ_iff_lt_or_eq.mp hb with hb | hb
      · obtain ⟨⟨c, hc⟩, ⟨d, hd⟩⟩ := h b hb
        exact ⟨⟨c, htu.1 hc⟩, ⟨d, htu.2 hd⟩⟩
      · subst hb; exact ⟨h1, h2⟩

theorem square {s : St} (hs : Good s) (j : Nat) : ∀ i, ∃ t, Good t ∧ Le s t ∧
    ∀ a b, a < i → b < j → (∃ c, t.F a b c) ∧ (∃ c, t.G a b c)
  | 0 => ⟨s, hs, Le.refl s, fun a _ h => absurd h (Nat.not_lt_zero a)⟩
  | i + 1 => by
      obtain ⟨t, ht, hst, h⟩ := square hs j i
      obtain ⟨u, hu, htu, h1⟩ := row ht i j
      refine ⟨u, hu, hst.trans htu, fun a b ha hb => ?_⟩
      rcases Nat.lt_succ_iff_lt_or_eq.mp ha with ha | ha
      · obtain ⟨⟨c, hc⟩, ⟨d, hd⟩⟩ := h a b ha hb
        exact ⟨⟨c, htu.1 hc⟩, ⟨d, htu.2 hd⟩⟩
      · subst ha; exact h1 b hb

/-- the start: 0 o 0 = 1, 0 * 1 = 2, 2 o 1 = 0 -/
def start : St where
  n := 3
  F a b c := a = 0 ∧ b = 1 ∧ c = 2
  G a b c := (a = 0 ∧ b = 0 ∧ c = 1) ∨ (a = 2 ∧ b = 1 ∧ c = 0)

theorem start_inv : Good start := by
  constructor <;> simp only [start] <;> intros <;> omega

noncomputable def chain : Nat → {s : St // Good s}
  | 0 => ⟨start, start_inv⟩
  | k + 1 =>
      ⟨Classical.choose (square (chain k).2 k k), (Classical.choose_spec (square (chain k).2 k k)).1⟩

theorem chain_succ (k : Nat) : Le (chain k).1 (chain (k + 1)).1 :=
  (Classical.choose_spec (square (chain k).2 k k)).2.1

theorem chain_def (k a b : Nat) (ha : a < k) (hb : b < k) :
    (∃ c, (chain (k + 1)).1.F a b c) ∧ (∃ c, (chain (k + 1)).1.G a b c) :=
  (Classical.choose_spec (square (chain k).2 k k)).2.2 a b ha hb

theorem chain_add (k : Nat) : ∀ d, Le (chain k).1 (chain (k + d)).1
  | 0 => Le.refl _
  | d + 1 => (chain_add k d).trans (chain_succ (k + d))

theorem chain_le {k l : Nat} (h : k ≤ l) : Le (chain k).1 (chain l).1 := by
  have := chain_add k (l - k)
  rwa [Nat.add_sub_cancel' h] at this

theorem total (a b : Nat) :
    (∃ c k, (chain k).1.F a b c) ∧ (∃ c k, (chain k).1.G a b c) := by
  obtain ⟨⟨c, hc⟩, ⟨d, hd⟩⟩ := chain_def (a + b + 1) a b (by omega) (by omega)
  exact ⟨⟨c, _, hc⟩, ⟨d, _, hd⟩⟩

noncomputable def f (a b : Nat) : Nat := Classical.choose (total a b).1
noncomputable def g (a b : Nat) : Nat := Classical.choose (total a b).2

theorem f_spec (a b : Nat) : ∃ k, (chain k).1.F a b (f a b) := Classical.choose_spec (total a b).1
theorem g_spec (a b : Nat) : ∃ k, (chain k).1.G a b (g a b) := Classical.choose_spec (total a b).2

theorem f_eq {a b c k : Nat} (h : (chain k).1.F a b c) : f a b = c := by
  obtain ⟨l, hl⟩ := f_spec a b
  exact (chain (k + l)).2.fF ((chain_le (Nat.le_add_left l k)).1 hl) ((chain_le (Nat.le_add_right k l)).1 h)

theorem g_eq {a b c k : Nat} (h : (chain k).1.G a b c) : g a b = c := by
  obtain ⟨l, hl⟩ := g_spec a b
  exact (chain (k + l)).2.fG ((chain_le (Nat.le_add_left l k)).2 hl) ((chain_le (Nat.le_add_right k l)).2 h)

theorem A_holds : ∀ x y : Nat, f x (f y (f x (g y x))) = x := by
  intro x y
  obtain ⟨k1, h1⟩ := g_spec y x
  obtain ⟨k2, h2⟩ := f_spec x (g y x)
  obtain ⟨k3, h3⟩ := f_spec y (f x (g y x))
  have l1 : k1 ≤ k1 + k2 + k3 := by omega
  have l2 : k2 ≤ k1 + k2 + k3 := by omega
  have l3 : k3 ≤ k1 + k2 + k3 := by omega
  exact f_eq ((chain (k1 + k2 + k3)).2.lA ((chain_le l1).2 h1) ((chain_le l2).1 h2) ((chain_le l3).1 h3))

theorem B_holds : ∀ x y z : Nat, g (f x (g y z)) (g z y) = x := by
  intro x y z
  obtain ⟨k1, h1⟩ := g_spec y z
  obtain ⟨k2, h2⟩ := g_spec z y
  obtain ⟨k3, h3⟩ := f_spec x (g y z)
  have l1 : k1 ≤ k1 + k2 + k3 := by omega
  have l2 : k2 ≤ k1 + k2 + k3 := by omega
  have l3 : k3 ≤ k1 + k2 + k3 := by omega
  exact g_eq ((chain (k1 + k2 + k3)).2.lB ((chain_le l1).2 h1) ((chain_le l2).2 h2) ((chain_le l3).1 h3))

theorem g00 : g 0 0 = 1 := g_eq (k := 0) (Or.inl ⟨rfl, rfl, rfl⟩)
theorem f01 : f 0 1 = 2 := f_eq (k := 0) ⟨rfl, rfl, rfl⟩
theorem g21 : g 2 1 = 0 := g_eq (k := 0) (Or.inr ⟨rfl, rfl, rfl⟩)

theorem not_L19807 : ¬ ∀ x : Nat, f (f x (g x x)) x = f x x := by
  intro h
  have e := h 0
  rw [g00, f01] at e
  have a := B_holds 2 2 1
  have b := B_holds 0 2 1
  rw [g21] at a b
  rw [e, b] at a
  exact absurd a (by decide)

#print axioms A_holds
#print axioms B_holds
#print axioms not_L19807


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f x (f y (f x (g y x)))) = x
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (g (f x (g y z)) (g z y)) = x
def L19807 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (f (f x (g x x)) x) = (f x x)
theorem settled_19807 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L19807 f g :=
  ⟨_, _, _, @A_holds, @B_holds, @not_L19807⟩
#print axioms settled_19807
end CensusCheck
