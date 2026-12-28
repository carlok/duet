/-! The pair 713501167: x·(y∘(z·y)) = x∘z and ((x·x)·y)·x = x·y. `f x y` is `x · y`, `g x y` is `x ∘ y`.
An infinite model in which x∘(y∘y) = x∘(z∘z) (law 4704) and x∘(x∘(y∘y)) = x∘x (law 12727) both fail.

The model is by Haobo Ma and Wenlin Zhang (ChronoAI), "A countable countermodel for two Duet implications", note of
23 December 2026, by email; the proof here is ours. Vertices come in mated pairs, each vertex has a label, each label has a
partial injection `T i`, x·y = T (h y) x and x∘y = T y x, and new vertices are added wherever a map is not defined yet.
One thing is changed. Where the note adds an infinite tree, this file adds four pairs of vertices at most, so every step is
finite.
Core Lean only. -/

namespace M713501167

/-! ## Vertices and indices -/

/-- An index of a map: a vertex, or the private label of a vertex. -/
inductive Ix where
  | v (a : Nat)
  | p (x : Nat)
deriving DecidableEq

/-- The vertex an index belongs to. -/
def Ix.base : Ix → Nat
  | .v a => a
  | .p x => x

/-- The mate of a vertex: 0 and 1, 2 and 3, and so on. -/
def m (x : Nat) : Nat := x + 1 - 2 * (x % 2)

theorem m_m (x : Nat) : m (m x) = x := by unfold m; omega
theorem m_div (x : Nat) : m x / 8 = x / 8 := by unfold m; omega
theorem m_ne (x : Nat) : m x ≠ x := by unfold m; omega
theorem m_add (N j : Nat) : m (8 * N + j) = 8 * N + m j := by unfold m; omega
theorem m_inj {x y : Nat} (h : m x = m y) : x = y := by rw [← m_m x, h, m_m]

/-- The mate inside a block of eight vertices. -/
def mm (j : Fin 8) : Fin 8 := ⟨m j.1, by have := j.2; unfold m; omega⟩

/-! ## States

Vertices come in blocks of eight, and `x / 8` is the age of `x`. -/

/-- `N` blocks of vertices, a label on each vertex, and the maps built so far (`T i x w`: the map `i` sends `x` to `w`). -/
structure St where
  N : Nat
  h : Nat → Ix
  T : Ix → Nat → Nat → Prop

/-- What holds at every step. -/
structure Inv (s : St) : Prop where
  lt : ∀ i x w, s.T i x w → x / 8 ≤ w / 8 ∧ w / 8 < s.N
  ltv : ∀ j x w, s.T (.v j) x w → j / 8 < w / 8
  ltp : ∀ y x w, s.T (.p y) x w → y / 8 ≤ w / 8
  fn : ∀ i x w w', s.T i x w → s.T i x w' → w = w'
  inj : ∀ i x x' w, s.T i x w → s.T i x' w → x = x'
  ne : ∀ i x w, s.T i x w → x ≠ w
  dom : ∀ i x w, s.T i x w → ∃ w', s.T i (m x) w'
  sw1 : ∀ x, x / 8 < s.N → s.T (s.h x) x (m x)
  sw2 : ∀ x, x / 8 < s.N → s.T (s.h (m x)) x (m x)
  lab : ∀ x, x / 8 < s.N → s.h x = .p x ∨ ∃ a, s.h x = .v a ∧ a / 8 < x / 8 ∧ s.h (m x) = .p (m x)
  one : ∀ i x u w, s.T i x u → s.T i (m x) w → s.T (s.h x) w u
  three : ∀ j y w z, s.T (.v j) y w → s.T (s.h y) z j → s.h w = .v z
  four : ∀ x e a b w, x / 8 < s.N → s.h x = .v e → s.T (.v e) a w → s.T (s.h (m x)) b w → e / 8 < a / 8 ∧ e / 8 < b / 8
  row : ∀ j j' x w, s.T (.v j) x w → s.T (.v j') x w → j = j'

/-- `t` extends `s`. -/
structure Le (s t : St) : Prop where
  N : s.N ≤ t.N
  h : ∀ x, x / 8 < s.N → t.h x = s.h x
  T : ∀ i x w, s.T i x w → t.T i x w

theorem Le.rfl {s : St} : Le s s := ⟨Nat.le_refl _, fun _ _ => Eq.refl _, fun _ _ _ h => h⟩
theorem Le.trans {s t u : St} (a : Le s t) (b : Le t u) : Le s u :=
  ⟨Nat.le_trans a.N b.N, fun x hx => (b.h x (Nat.lt_of_lt_of_le hx a.N)).trans (a.h x hx), fun i x w h => b.T i x w (a.T i x w h)⟩

/-- One block, all labels private. -/
def start : St := ⟨1, .p, fun i x w => x / 8 = 0 ∧ w = m x ∧ (i = .p x ∨ i = .p (m x))⟩

theorem start_inv : Inv start where
  lt := by rintro i x w ⟨h, rfl, -⟩; have := m_div x; simp only [start]; omega
  ltv := by rintro j x w ⟨-, -, h | h⟩ <;> simp at h
  ltp := by
    rintro y x w ⟨h, rfl, h' | h'⟩ <;> injection h' with h' <;> have := m_div x <;> omega
  fn := by rintro i x w w' ⟨-, rfl, -⟩ ⟨-, rfl, -⟩; rfl
  inj := by rintro i x x' w ⟨-, h, -⟩ ⟨-, h', -⟩; exact m_inj (h.symm.trans h')
  ne := by rintro i x w ⟨-, rfl, -⟩; exact (m_ne x).symm
  dom := by
    rintro i x w ⟨h, rfl, h'⟩
    exact ⟨x, by rw [m_div]; exact h, (m_m x).symm, by rw [m_m]; exact h'.symm⟩
  sw1 := by intro x h; exact ⟨by simp only [start] at h; omega, rfl, Or.inl rfl⟩
  sw2 := by intro x h; exact ⟨by simp only [start] at h; omega, rfl, Or.inr rfl⟩
  lab := fun x _ => Or.inl rfl
  one := by
    rintro i x u w ⟨h, rfl, -⟩ ⟨-, rfl, -⟩
    rw [m_m]; exact ⟨h, rfl, Or.inl rfl⟩
  three := by rintro j y w z ⟨-, -, h | h⟩ <;> simp at h
  four := by intro x e a b w _ h; simp [start] at h
  row := by rintro j j' x w ⟨-, -, h | h⟩ <;> simp at h

/-! ## Gluing a block of eight vertices -/

/-- A finite picture on the vertices 0, ..., 7 (mates 0 1, 2 3, 4 5, 6 7). `lab` gives the labels as names, `tab k` the map
with the name `k`. The names `k0`, `k1`, `k2` stand for the index `i` that is missing on a pair `x`, `m x` and for the labels
of `x` and `m x`. The new arrows from the old pair go to 0 and to `vv`. `fl k`: the name `k` may stand for a vertex. -/
structure Pic (K : Nat) where
  lab : Fin 8 → Fin K
  tab : Fin K → Fin 8 → Option (Fin 8)
  fl : Fin K → Bool
  vv : Fin 8
  k0 : Fin K
  k1 : Fin K
  k2 : Fin K

/-- The conditions on a picture, all decidable. -/
structure Pic.Ok {K : Nat} (P : Pic K) : Prop where
  none0 : ∀ p, P.tab P.k0 p = none
  inj : ∀ k p p' q, P.tab k p = some q → P.tab k p' = some q → p = p'
  ne : ∀ k p, P.tab k p ≠ some p
  dom : ∀ k p, (P.tab k p).isSome = true → (P.tab k (mm p)).isSome = true
  sw1 : ∀ p, P.tab (P.lab p) p = some (mm p)
  sw2 : ∀ p, P.tab (P.lab (mm p)) p = some (mm p)
  one : ∀ k p q q', P.tab k p = some q → P.tab k (mm p) = some q' → P.tab (P.lab p) q' = some q
  a : P.tab P.k1 P.vv = some 0
  b : P.tab P.k2 0 = some P.vv
  lab0 : ∀ p, P.lab p ≠ P.k0
  three : ∀ k p q, P.tab k p = some q → P.fl k = true → P.fl (P.lab p) = true → k = P.lab p ∨ k = P.k1 ∧ p = P.vv ∧ q = 0
  row : ∀ k k' p q, P.tab k p = some q → P.tab k' p = some q → P.fl k = true → P.fl k' = true → k = k'
  vv0 : P.vv ≠ 0

/-- The new arrows: those of the picture, and the map `i` on the old pair. -/
def New {K : Nat} (P : Pic K) (nm : Fin K → Ix) (N : Nat) (i : Ix) (x₀ : Nat) (j : Ix) (x w : Nat) : Prop :=
  (∃ k p q, P.tab k p = some q ∧ j = nm k ∧ x = 8 * N + p.1 ∧ w = 8 * N + q.1) ∨
  (j = i ∧ x = x₀ ∧ w = 8 * N) ∨ (j = i ∧ x = m x₀ ∧ w = 8 * N + P.vv.1)

/-- If a picture fits, the missing map can be defined on the pair. -/
theorem glue {s : St} (I : Inv s) {K : Nat} (P : Pic K) (ok : P.Ok) (i : Ix) (x₀ : Nat) (nm : Fin K → Ix)
    (hi : i.base / 8 < s.N) (hx : x₀ / 8 < s.N) (und : ∀ w, ¬ s.T i x₀ w)
    (n0 : nm P.k0 = i) (n1 : nm P.k1 = s.h x₀) (n2 : nm P.k2 = s.h (m x₀)) (hb : s.h (m x₀) = .p (m x₀))
    (ninj : ∀ k k', nm k = nm k' → k = k')
    (nv : ∀ k e, nm k = .v e → e / 8 < s.N ∧ (k = P.k0 ∨ P.fl k = true))
    (np : ∀ k y, nm k = .p y → k = P.k0 ∨ k = P.k1 ∨ k = P.k2 ∨ ∃ j : Fin 8, y = 8 * s.N + j.1 ∧ P.lab j = k)
    (nl : ∀ j : Fin 8, nm (P.lab j) = .p (8 * s.N + j.1) ∨
      (∃ e, nm (P.lab j) = .v e) ∧ nm (P.lab (mm j)) = .p (8 * s.N + (mm j).1))
    (H1 : ∀ j z, i = .v j → s.T (s.h x₀) z j → nm (P.lab 0) = .v z)
    (H2 : ∀ j z, i = .v j → s.T (s.h (m x₀)) z j → nm (P.lab P.vv) = .v z)
    (H3 : ∀ j z, s.h x₀ = .v j → s.T (nm (P.lab P.vv)) z j → nm (P.lab 0) = .v z)
    (H4 : ∀ y, i = .p y → ∀ k e, nm k = .v e → k = P.k1) :
    ∃ t : St, Inv t ∧ Le s t ∧ (∃ w, t.T i x₀ w) ∧ ∃ w, t.T i (m x₀) w := by
  have und' : ∀ w, ¬ s.T i (m x₀) w := by
    intro w h
    obtain ⟨w', h'⟩ := I.dom _ _ _ h
    rw [m_m] at h'
    exact und _ h'
  have dm := m_div x₀
  -- the new labels
  let h' : Nat → Ix := fun x => if x / 8 = s.N then nm (P.lab ⟨x % 8, by omega⟩) else s.h x
  have hold : ∀ x, x / 8 < s.N → h' x = s.h x := fun x hx => by
    have : ¬ x / 8 = s.N := by omega
    simp only [h', this, ite_false]
  have hnew : ∀ j : Fin 8, h' (8 * s.N + j.1) = nm (P.lab j) := fun j => by
    have h1 : (8 * s.N + j.1) / 8 = s.N := by have := j.2; omega
    have h2 : (8 * s.N + j.1) % 8 = j.1 := by have := j.2; omega
    simp only [h', h1, ite_true, h2]
  have hnew0 : h' (8 * s.N) = nm (P.lab 0) := hnew 0
  -- facts on the new arrows
  have nlt : ∀ j x w, New P nm s.N i x₀ j x w → x / 8 ≤ w / 8 ∧ w / 8 = s.N := by
    rintro j x w (⟨k, p, q, -, -, rfl, rfl⟩ | ⟨-, rfl, rfl⟩ | ⟨-, rfl, rfl⟩)
    · have := p.2; have := q.2; omega
    · omega
    · have := P.vv.2; omega
  have nvx : ∀ j x w, New P nm s.N i x₀ (.v j) x w → j / 8 < s.N := by
    rintro j x w (⟨k, p, q, -, h, -, -⟩ | ⟨h, -, -⟩ | ⟨h, -, -⟩)
    · exact (nv k j h.symm).1
    · rw [← h] at hi; exact hi
    · rw [← h] at hi; exact hi
  have oldtgt : ∀ j x w, w / 8 < s.N → s.T j x w ∨ New P nm s.N i x₀ j x w → s.T j x w := by
    rintro j x w hw (h | h)
    · exact h
    · have := (nlt _ _ _ h).2; omega
  have newtgt : ∀ j x w, w / 8 = s.N → s.T j x w ∨ New P nm s.N i x₀ j x w → New P nm s.N i x₀ j x w := by
    rintro j x w hw (h | h)
    · have := (I.lt _ _ _ h).2; omega
    · exact h
  -- an old source of a new arrow
  have oldsrc : ∀ j x w, x / 8 < s.N → New P nm s.N i x₀ j x w → j = i ∧ (x = x₀ ∧ w = 8 * s.N ∨ x = m x₀ ∧ w = 8 * s.N + P.vv.1) := by
    rintro j x w hx (⟨k, p, q, -, -, rfl, -⟩ | ⟨h, h1, h2⟩ | ⟨h, h1, h2⟩)
    · omega
    · exact ⟨h, Or.inl ⟨h1, h2⟩⟩
    · exact ⟨h, Or.inr ⟨h1, h2⟩⟩
  have undx : ∀ x w, x = x₀ ∨ x = m x₀ → ¬ s.T i x w := by
    rintro x w (rfl | rfl)
    · exact und w
    · exact und' w
  have newk0 : ∀ k p q, P.tab k p = some q → k ≠ P.k0 := by
    rintro k p q h rfl; rw [ok.none0] at h; simp at h
  -- labels of new vertices
  have lab' : ∀ x, x / 8 < s.N + 1 → h' x = .p x ∨ ∃ a, h' x = .v a ∧ a / 8 < x / 8 ∧ h' (m x) = .p (m x) := by
    intro x hx'
    by_cases hN : x / 8 < s.N
    · rw [hold x hN, hold (m x) (by rw [m_div]; exact hN)]; exact I.lab x hN
    · obtain ⟨j, rfl⟩ : ∃ j : Fin 8, x = 8 * s.N + j.1 := ⟨⟨x % 8, by omega⟩, by simp only; omega⟩
      have e1 : m (8 * s.N + j.1) = 8 * s.N + (mm j).1 := m_add _ _
      rw [hnew, e1, hnew]
      rcases nl j with h | ⟨⟨e, h⟩, h2⟩
      · exact Or.inl h
      · exact Or.inr ⟨e, h, by have := (nv _ _ h).1; have := j.2; omega, h2⟩
  refine ⟨⟨s.N + 1, h', fun j x w => s.T j x w ∨ New P nm s.N i x₀ j x w⟩, ?_, ⟨by simp, hold, fun _ _ _ h => Or.inl h⟩,
    ⟨8 * s.N, Or.inr (Or.inr (Or.inl ⟨rfl, rfl, rfl⟩))⟩, ⟨8 * s.N + P.vv.1, Or.inr (Or.inr (Or.inr ⟨rfl, rfl, rfl⟩))⟩⟩
  constructor <;> simp only
  case lt =>
    rintro j x w (h | h)
    · have := I.lt _ _ _ h; omega
    · have := nlt _ _ _ h; omega
  case ltv =>
    rintro j x w (h | h)
    · exact I.ltv _ _ _ h
    · have := nlt _ _ _ h; have := nvx _ _ _ h; omega
  case ltp =>
    rintro y x w (h | h)
    · exact I.ltp _ _ _ h
    · have hw := nlt _ _ _ h
      rcases h with ⟨k, p, q, ht, h, -, -⟩ | ⟨h, -, -⟩ | ⟨h, -, -⟩
      · rcases np k y h.symm with rfl | rfl | rfl | ⟨j, rfl, -⟩
        · exact absurd rfl (newk0 _ _ _ ht)
        · rw [n1] at h
          rcases I.lab x₀ hx with h1 | ⟨a, h1, -⟩ <;> rw [h1] at h <;> simp at h; omega
        · rw [n2, hb] at h; simp at h; omega
        · have := j.2; omega
      · rw [← h] at hi; simp only [Ix.base] at hi; omega
      · rw [← h] at hi; simp only [Ix.base] at hi; omega
  case fn =>
    rintro j x w w' (h | h) (h2 | h2)
    · exact I.fn _ _ _ _ h h2
    · obtain ⟨rfl, h3⟩ := oldsrc _ _ _ (by have := I.lt _ _ _ h; omega) h2
      exact absurd h (undx _ _ (h3.imp And.left And.left))
    · obtain ⟨rfl, h3⟩ := oldsrc _ _ _ (by have := I.lt _ _ _ h2; omega) h
      exact absurd h2 (undx _ _ (h3.imp And.left And.left))
    · rcases h with ⟨k, p, q, ht, rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩
      · rcases h2 with ⟨k', p', q', ht', e1, e2, rfl⟩ | ⟨-, e2, -⟩ | ⟨-, e2, -⟩
        · obtain rfl := ninj _ _ e1
          obtain rfl : p = p' := Fin.ext (by omega)
          rw [ht] at ht'; injection ht' with ht'; rw [ht']
        · omega
        · omega
      · rcases h2 with ⟨k', p', q', ht', e1, e2, rfl⟩ | ⟨-, e2, rfl⟩ | ⟨-, e2, -⟩
        · omega
        · rfl
        · exact absurd e2.symm (m_ne _)
      · rcases h2 with ⟨k', p', q', ht', e1, e2, rfl⟩ | ⟨-, e2, -⟩ | ⟨-, e2, rfl⟩
        · omega
        · exact absurd e2 (m_ne _)
        · rfl
  case inj =>
    rintro j x x' w (h | h) (h2 | h2)
    · exact I.inj _ _ _ _ h h2
    · have := I.lt _ _ _ h; have := nlt _ _ _ h2; omega
    · have := I.lt _ _ _ h2; have := nlt _ _ _ h; omega
    · have v0 : P.vv.1 ≠ 0 := fun h => ok.vv0 (Fin.ext h)
      rcases h with ⟨k, p, q, ht, rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩
      · rcases h2 with ⟨k', p', q', ht', e1, rfl, e2⟩ | ⟨e1, -, -⟩ | ⟨e1, -, -⟩
        · obtain rfl := ninj _ _ e1
          obtain rfl : q = q' := Fin.ext (by omega)
          rw [ok.inj _ _ _ _ ht ht']
        · exact absurd (ninj _ _ (e1.trans n0.symm)) (newk0 _ _ _ ht)
        · exact absurd (ninj _ _ (e1.trans n0.symm)) (newk0 _ _ _ ht)
      · rcases h2 with ⟨k', p', q', ht', e1, rfl, e2⟩ | ⟨-, rfl, -⟩ | ⟨-, -, e2⟩
        · exact absurd (ninj _ _ (e1.symm.trans n0.symm)) (newk0 _ _ _ ht')
        · rfl
        · omega
      · rcases h2 with ⟨k', p', q', ht', e1, rfl, e2⟩ | ⟨-, -, e2⟩ | ⟨-, rfl, -⟩
        · exact absurd (ninj _ _ (e1.symm.trans n0.symm)) (newk0 _ _ _ ht')
        · omega
        · rfl
  case ne =>
    rintro j x w (h | ⟨k, p, q, ht, rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩)
    · exact I.ne _ _ _ h
    · intro e
      obtain rfl : p = q := Fin.ext (by omega)
      exact ok.ne _ _ ht
    · omega
    · omega
  case dom =>
    rintro j x w (h | ⟨k, p, q, ht, rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩)
    · exact (I.dom _ _ _ h).imp fun _ h => Or.inl h
    · obtain ⟨q', hq⟩ := Option.isSome_iff_exists.1 (ok.dom k p (by rw [ht]; rfl))
      exact ⟨8 * s.N + q'.1, Or.inr (Or.inl ⟨k, mm p, q', hq, rfl, m_add _ _, rfl⟩)⟩
    · exact ⟨_, Or.inr (Or.inr (Or.inr ⟨rfl, rfl, rfl⟩))⟩
    · exact ⟨_, Or.inr (Or.inr (Or.inl ⟨rfl, m_m _, rfl⟩))⟩
  case sw1 =>
    intro x hx'
    by_cases hN : x / 8 < s.N
    · rw [hold x hN]; exact Or.inl (I.sw1 x hN)
    · obtain ⟨j, rfl⟩ : ∃ j : Fin 8, x = 8 * s.N + j.1 := ⟨⟨x % 8, by omega⟩, by simp only; omega⟩
      rw [hnew]
      exact Or.inr (Or.inl ⟨_, j, mm j, ok.sw1 j, rfl, rfl, m_add _ _⟩)
  case sw2 =>
    intro x hx'
    by_cases hN : x / 8 < s.N
    · rw [hold (m x) (by rw [m_div]; exact hN)]; exact Or.inl (I.sw2 x hN)
    · obtain ⟨j, rfl⟩ : ∃ j : Fin 8, x = 8 * s.N + j.1 := ⟨⟨x % 8, by omega⟩, by simp only; omega⟩
      have e1 : m (8 * s.N + j.1) = 8 * s.N + (mm j).1 := m_add _ _
      rw [e1, hnew]
      exact Or.inr (Or.inl ⟨_, j, mm j, ok.sw2 j, rfl, rfl, rfl⟩)
  case lab => exact lab'
  case one =>
    rintro j x u w (h | h) (h2 | h2)
    · rw [hold x (by have := I.lt _ _ _ h; omega)]; exact Or.inl (I.one _ _ _ _ h h2)
    · have hx1 : x / 8 < s.N := by have := I.lt _ _ _ h; omega
      obtain ⟨rfl, h3⟩ := oldsrc _ _ _ (by rw [m_div]; exact hx1) h2
      refine absurd h (undx _ _ ?_)
      rcases h3 with ⟨h3, -⟩ | ⟨h3, -⟩
      · exact Or.inr (by rw [← h3, m_m])
      · exact Or.inl (m_inj h3)
    · have hx1 : x / 8 < s.N := by have := I.lt _ _ _ h2; have := m_div x; omega
      obtain ⟨rfl, h3⟩ := oldsrc _ _ _ hx1 h
      refine absurd h2 (undx _ _ ?_)
      rcases h3 with ⟨h3, -⟩ | ⟨h3, -⟩
      · exact Or.inr (by rw [h3])
      · exact Or.inl (by rw [h3, m_m])
    · rcases h with ⟨k, p, q, ht, rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩ | ⟨rfl, rfl, rfl⟩
      · rcases h2 with ⟨k', p', q', ht', e1, e2, rfl⟩ | ⟨-, e2, -⟩ | ⟨-, e2, -⟩
        · obtain rfl := ninj _ _ e1
          obtain rfl : p' = mm p := Fin.ext (by rw [m_add] at e2; simp only [mm]; omega)
          rw [hnew]
          exact Or.inr (Or.inl ⟨_, q', q, ok.one _ _ _ _ ht ht', rfl, rfl, rfl⟩)
        · have := m_div (8 * s.N + p.1); omega
        · have := m_div (8 * s.N + p.1); omega
      · rcases h2 with ⟨k', p', q', ht', e1, e2, rfl⟩ | ⟨-, e2, -⟩ | ⟨-, -, rfl⟩
        · omega
        · exact absurd e2 (m_ne _)
        · rw [hold _ hx, ← n1]
          exact Or.inr (Or.inl ⟨_, _, 0, ok.a, rfl, rfl, rfl⟩)
      · rcases h2 with ⟨k', p', q', ht', e1, e2, rfl⟩ | ⟨-, -, rfl⟩ | ⟨-, e2, -⟩
        · rw [m_m] at e2; omega
        · rw [hold _ (by rw [m_div]; exact hx), ← n2]
          exact Or.inr (Or.inl ⟨_, 0, _, ok.b, rfl, rfl, rfl⟩)
        · exact absurd e2 (m_ne _)
  case three =>
    intro j y w z h h2
    have hj : j / 8 < s.N := by
      rcases h with h | h
      · have := I.ltv _ _ _ h; have := I.lt _ _ _ h; omega
      · exact nvx _ _ _ h
    have h2 := oldtgt _ _ _ hj h2
    rcases h with h | ⟨k, p, q, ht, e, rfl, rfl⟩ | ⟨e, rfl, rfl⟩ | ⟨e, rfl, rfl⟩
    · have h3 := I.lt _ _ _ h
      rw [hold y (by omega)] at h2
      rw [hold w (by omega)]; exact I.three _ _ _ _ h h2
    · rw [hnew] at h2 ⊢
      rcases nl p with h3 | ⟨⟨e', h3⟩, -⟩
      · rw [h3] at h2; have := I.ltp _ _ _ h2; have := p.2; omega
      · have f1 := ((nv k j e.symm).2).resolve_left (newk0 _ _ _ ht)
        have f2 := ((nv _ e' h3).2).resolve_left (ok.lab0 p)
        rcases ok.three _ _ _ ht f1 f2 with rfl | ⟨rfl, rfl, rfl⟩
        · rw [← e] at h2; have := I.ltv _ _ _ h2; omega
        · exact H3 j z (n1.symm.trans e.symm) h2
    · rw [hold _ hx] at h2; rw [hnew0]; exact H1 j z e.symm h2
    · rw [hold _ (by rw [m_div]; exact hx)] at h2; rw [hnew]; exact H2 j z e.symm h2
  case four =>
    intro x e a b w hx' he h h2
    -- the other label of the pair is private
    have hp : h' (m x) = .p (m x) := by
      rcases lab' x hx' with h3 | ⟨_, -, -, h3⟩
      · rw [h3] at he; simp at he
      · exact h3
    by_cases hw : w / 8 < s.N
    · have h := oldtgt _ _ _ hw h
      have h2 := oldtgt _ _ _ hw h2
      have hxo : x / 8 < s.N := by
        rw [hp] at h2; have := I.ltp _ _ _ h2; rw [m_div] at this; omega
      rw [hold x hxo] at he
      rw [hold (m x) (by rw [m_div]; exact hxo)] at h2
      exact I.four x e a b w hxo he h h2
    · have hw' : w / 8 = s.N := by
        rcases h with h | h
        · have := I.lt _ _ _ h; omega
        · exact (nlt _ _ _ h).2
      have h := newtgt _ _ _ hw' h
      have h2 := newtgt _ _ _ hw' h2
      have heN := nvx _ _ _ h
      have l1 := nlt _ _ _ h
      have l2 := nlt _ _ _ h2
      constructor
      · by_cases ha : a / 8 < s.N
        · exfalso
          obtain ⟨hi1, -⟩ := oldsrc _ _ _ ha h
          rw [hp] at h2
          rcases h2 with ⟨k, p, q, ht, e1, -, -⟩ | ⟨e1, -, -⟩ | ⟨e1, -, -⟩
          · rcases np k _ e1.symm with rfl | rfl | rfl | ⟨j, e2, rfl⟩
            · exact newk0 _ _ _ ht rfl
            · rw [n1] at e1
              rcases I.lab x₀ hx with h3 | ⟨_, h3, -⟩ <;> rw [h3] at e1 <;> simp at e1
              have : x = m x₀ := by rw [← e1, m_m]
              rw [this, hold _ (by rw [m_div]; exact hx), hb] at he; simp at he
            · rw [n2, hb] at e1; simp at e1
              have := m_inj e1
              subst this
              rw [hold _ hx, ← n1, hi1, ← n0] at he
              have := ninj _ _ he
              exact newk0 _ _ _ ok.a this
            · have e3 : x = 8 * s.N + (mm j).1 := by rw [← m_m x, e2]; exact m_add _ _
              rw [e3, hnew, hi1, ← n0] at he
              exact ok.lab0 _ (ninj _ _ he)
          · rw [← hi1] at e1; simp at e1
          · rw [← hi1] at e1; simp at e1
        · omega
      · by_cases hbo : b / 8 < s.N
        · obtain ⟨hi1, h3⟩ := oldsrc _ _ _ hbo h2
          rw [hp] at hi1
          have hk : s.h x₀ = .v e := by
            rcases h with ⟨k, p, q, ht, e1, -, -⟩ | ⟨e1, -, -⟩ | ⟨e1, -, -⟩
            · rw [← n1, ← H4 _ hi1.symm k e e1.symm, e1]
            · rw [← hi1] at e1; simp at e1
            · rw [← hi1] at e1; simp at e1
          have : e / 8 < x₀ / 8 := by
            rcases I.lab x₀ hx with h4 | ⟨a', h4, h5, -⟩ <;> rw [h4] at hk <;> simp at hk
            rw [← hk]; exact h5
          rcases h3 with ⟨rfl, -⟩ | ⟨rfl, -⟩ <;> omega
        · omega
  case row =>
    rintro j j' x w (h | h) (h2 | h2)
    · exact I.row _ _ _ _ h h2
    · have := I.lt _ _ _ h; have := nlt _ _ _ h2; omega
    · have := I.lt _ _ _ h2; have := nlt _ _ _ h; omega
    · by_cases hxo : x / 8 < s.N
      · have e1 := (oldsrc _ _ _ hxo h).1
        have e2 := (oldsrc _ _ _ hxo h2).1
        rw [← e2] at e1; injection e1
      · rcases h with ⟨k, p, q, ht, e1, rfl, rfl⟩ | ⟨-, rfl, -⟩ | ⟨-, rfl, -⟩
        · rcases h2 with ⟨k', p', q', ht', e2, e3, e4⟩ | ⟨-, e3, -⟩ | ⟨-, e3, -⟩
          · obtain rfl : p = p' := Fin.ext (by omega)
            obtain rfl : q = q' := Fin.ext (by omega)
            have f1 := ((nv k j e1.symm).2).resolve_left (newk0 _ _ _ ht)
            have f2 := ((nv k' j' e2.symm).2).resolve_left (newk0 _ _ _ ht')
            have := ok.row _ _ _ _ ht ht' f1 f2
            rw [this, ← e2] at e1; injection e1
          · omega
          · omega
        · omega
        · omega


/-! ## The three pictures -/

/-- A map of a picture from the list of its values on 0, ..., 7 (8 for "not defined"). -/
def rowOf (rows : List (List Nat)) (k : Nat) (p : Fin 8) : Option (Fin 8) :=
  let n := (rows.getD k []).getD p.1 8
  if h : n < 8 then some ⟨n, h⟩ else none

/-- The general picture, four pairs. Names: i, a, b, then the labels of 0, ..., 7. The labels of 0 and 2 are the c and d of
the note. -/
def general : Pic 11 where
  lab := fun j => ⟨j.1 + 3, by omega⟩
  tab := fun k => rowOf [[], [8, 8, 0, 4], [2, 6], [1, 0, 8, 8, 5, 4, 2, 3], [1, 0, 6, 7, 5, 4], [8, 8, 3, 2, 0, 1, 7, 6],
    [4, 5, 3, 2, 8, 8, 7, 6], [1, 0, 8, 8, 5, 4], [1, 0, 8, 8, 5, 4], [8, 8, 3, 2, 8, 8, 7, 6], [8, 8, 3, 2, 8, 8, 7, 6]] k.1
  fl := fun k => k.1 == 1 || k.1 == 3 || k.1 == 5
  vv := 2
  k0 := 0
  k1 := 1
  k2 := 2

/-- The picture for c = d, two pairs (4 5 and 6 7 are idle). Names: i, a, b, c, then the labels of 1, 3, 4, 5, 6, 7. -/
def equal : Pic 10 where
  lab := fun j => ⟨[3, 4, 3, 5, 6, 7, 8, 9].getD j.1 0, by revert j; decide⟩
  tab := fun k => rowOf [[], [8, 8, 0, 1], [2, 3], [1, 0, 3, 2], [1, 0, 3, 2], [1, 0, 3, 2], [8, 8, 8, 8, 5, 4],
    [8, 8, 8, 8, 5, 4], [8, 8, 8, 8, 8, 8, 7, 6], [8, 8, 8, 8, 8, 8, 7, 6]] k.1
  fl := fun k => k.1 == 1 || k.1 == 3
  vv := 2
  k0 := 0
  k1 := 1
  k2 := 2

/-- The picture for c = a (`t = true`) or d = a, one pair (the others are idle). Names: i, a, b, the other label of the pair
0 1, then the labels of 2, ..., 7. -/
def mates (t : Bool) : Pic 10 where
  lab := fun j => ⟨(if t then [1, 3, 4, 5, 6, 7, 8, 9] else [3, 1, 4, 5, 6, 7, 8, 9]).getD j.1 0, by revert t j; decide⟩
  tab := fun k => rowOf [[], [1, 0], [1, 0], [1, 0], [8, 8, 3, 2], [8, 8, 3, 2], [8, 8, 8, 8, 5, 4],
    [8, 8, 8, 8, 5, 4], [8, 8, 8, 8, 8, 8, 7, 6], [8, 8, 8, 8, 8, 8, 7, 6]] k.1
  fl := fun k => k.1 == 1
  vv := 1
  k0 := 0
  k1 := 1
  k2 := 2

theorem general_ok : general.Ok := by
  constructor <;> decide +kernel

theorem equal_ok : equal.Ok := by
  constructor <;> decide +kernel

theorem mates_ok (t : Bool) : (mates t).Ok := by
  cases t <;> constructor <;> decide +kernel


/-! ## One step: the choice of the labels -/

theorem ne_fresh {N : Nat} {j : Ix} (h : j.base / 8 < N) (k : Nat) : j ≠ .p (8 * N + k) := by
  rintro rfl; simp only [Ix.base] at h; omega

/-- What the three cases share: the pair `x₀`, `m x₀` with its labels, and the index `i` missing on it. -/
theorem basics {s : St} (I : Inv s) {i : Ix} {x₀ : Nat} (hx : x₀ / 8 < s.N) (und : ∀ w, ¬ s.T i x₀ w)
    (hb : s.h (m x₀) = .p (m x₀)) :
    i ≠ s.h x₀ ∧ i ≠ s.h (m x₀) ∧ s.h x₀ ≠ s.h (m x₀) ∧ (s.h x₀).base / 8 < s.N ∧ (s.h (m x₀)).base / 8 < s.N := by
  refine ⟨fun h => und _ (h ▸ I.sw1 x₀ hx), fun h => und _ (h ▸ I.sw2 x₀ hx), ?_, ?_, ?_⟩
  · rw [hb]
    rcases I.lab x₀ hx with h | ⟨a, h, -⟩ <;> rw [h]
    · intro e; injection e with e; exact m_ne _ e.symm
    · intro e; injection e
  · rcases I.lab x₀ hx with h | ⟨a, h, h', -⟩ <;> rw [h] <;> simp only [Ix.base] <;> omega
  · rw [hb]; simp only [Ix.base, m_div]; exact hx

theorem step_general {s : St} (I : Inv s) (i : Ix) (x₀ : Nat) (c d : Ix)
    (hi : i.base / 8 < s.N) (hx : x₀ / 8 < s.N) (und : ∀ w, ¬ s.T i x₀ w) (hb : s.h (m x₀) = .p (m x₀))
    (hc : (∃ e, c = .v e ∧ e / 8 < s.N) ∨ c = .p (8 * s.N + 0)) (hd : (∃ e, d = .v e ∧ e / 8 < s.N) ∨ d = .p (8 * s.N + 2))
    (cd : c ≠ d) (ic : i ≠ c) (id : i ≠ d) (ac : s.h x₀ ≠ c) (ad : s.h x₀ ≠ d)
    (H1 : ∀ j z, i = .v j → s.T (s.h x₀) z j → c = .v z) (H2 : ∀ j z, i = .v j → s.T (s.h (m x₀)) z j → d = .v z)
    (H3 : ∀ j z, s.h x₀ = .v j → s.T d z j → c = .v z) (H4 : ∀ y, i = .p y → c = .p (8 * s.N + 0) ∧ d = .p (8 * s.N + 2)) :
    ∃ t : St, Inv t ∧ Le s t ∧ (∃ w, t.T i x₀ w) ∧ ∃ w, t.T i (m x₀) w := by
  obtain ⟨ia, ib, ab, ba, bb⟩ := basics I hx und hb
  have bc : s.h (m x₀) ≠ c := by
    rcases hc with ⟨e, rfl, -⟩ | rfl
    · rw [hb]; intro h; injection h
    · exact ne_fresh bb _
  have bd : s.h (m x₀) ≠ d := by
    rcases hd with ⟨e, rfl, -⟩ | rfl
    · rw [hb]; intro h; injection h
    · exact ne_fresh bb _
  have cf : ∀ k, 0 < k → c ≠ .p (8 * s.N + k) := by
    rcases hc with ⟨e, rfl, -⟩ | rfl <;> intro k hk h <;> injection h; omega
  have df : ∀ k, 2 ≠ k → d ≠ .p (8 * s.N + k) := by
    rcases hd with ⟨e, rfl, -⟩ | rfl <;> intro k hk h <;> injection h; omega
  let L : List Ix := [i, s.h x₀, s.h (m x₀), c, .p (8 * s.N + 1), d, .p (8 * s.N + 3), .p (8 * s.N + 4), .p (8 * s.N + 5),
    .p (8 * s.N + 6), .p (8 * s.N + 7)]
  have nd : L.Nodup := by
    simp only [L, List.nodup_cons, List.mem_cons, List.not_mem_nil, not_or, or_false, List.nodup_nil, not_false_eq_true, and_true]
    exact ⟨⟨ia, ib, ic, ne_fresh hi _, id, ne_fresh hi _, ne_fresh hi _, ne_fresh hi _, ne_fresh hi _, ne_fresh hi _⟩,
      ⟨ab, ac, ne_fresh ba _, ad, ne_fresh ba _, ne_fresh ba _, ne_fresh ba _, ne_fresh ba _, ne_fresh ba _⟩,
      ⟨bc, ne_fresh bb _, bd, ne_fresh bb _, ne_fresh bb _, ne_fresh bb _, ne_fresh bb _, ne_fresh bb _⟩,
      ⟨cf _ (by omega), cd, cf _ (by omega), cf _ (by omega), cf _ (by omega), cf _ (by omega), cf _ (by omega)⟩,
      ⟨(df _ (by omega)).symm, by simp, by simp, by simp, by simp, by simp⟩,
      ⟨df _ (by omega), df _ (by omega), df _ (by omega), df _ (by omega), df _ (by omega)⟩,
      by simp, by simp, by simp, by simp⟩
  let nm : Fin 11 → Ix := fun k => L[k.1]'k.2
  refine glue I general general_ok i x₀ nm hi hx und rfl rfl rfl hb ?_ ?_ ?_ ?_ H1 H2 H3 ?_
  · intro k k' h
    exact Fin.ext (nd.getElem_inj.1 h)
  · rintro ⟨_ | _ | _ | _ | _ | _ | _ | _ | _ | _ | _ | k, hk⟩ e h
    · exact ⟨by rw [show i = .v e from h] at hi; exact hi, Or.inl rfl⟩
    · exact ⟨by rw [show s.h x₀ = .v e from h] at ba; exact ba, Or.inr rfl⟩
    · rw [show s.h (m x₀) = .v e from h] at hb; injection hb
    · rcases hc with ⟨e', h', h2⟩ | h' <;> rw [show c = .v e from h] at h'
      · injection h' with h'; exact ⟨by rw [h']; exact h2, Or.inr rfl⟩
      · injection h'
    · injection h
    · rcases hd with ⟨e', h', h2⟩ | h' <;> rw [show d = .v e from h] at h'
      · injection h' with h'; exact ⟨by rw [h']; exact h2, Or.inr rfl⟩
      · injection h'
    all_goals first | (injection h; done) | omega
  · rintro ⟨_ | _ | _ | _ | _ | _ | _ | _ | _ | _ | _ | k, hk⟩ y h
    · exact Or.inl rfl
    · exact Or.inr (Or.inl rfl)
    · exact Or.inr (Or.inr (Or.inl rfl))
    · rcases hc with ⟨e', h', h2⟩ | h' <;> rw [show c = .p y from h] at h'
      · injection h'
      · injection h' with h'; exact Or.inr (Or.inr (Or.inr ⟨0, h', rfl⟩))
    · injection h with h; exact Or.inr (Or.inr (Or.inr ⟨1, h.symm, rfl⟩))
    · rcases hd with ⟨e', h', h2⟩ | h' <;> rw [show d = .p y from h] at h'
      · injection h'
      · injection h' with h'; exact Or.inr (Or.inr (Or.inr ⟨2, h', rfl⟩))
    · injection h with h; exact Or.inr (Or.inr (Or.inr ⟨3, h.symm, rfl⟩))
    · injection h with h; exact Or.inr (Or.inr (Or.inr ⟨4, h.symm, rfl⟩))
    · injection h with h; exact Or.inr (Or.inr (Or.inr ⟨5, h.symm, rfl⟩))
    · injection h with h; exact Or.inr (Or.inr (Or.inr ⟨6, h.symm, rfl⟩))
    · injection h with h; exact Or.inr (Or.inr (Or.inr ⟨7, h.symm, rfl⟩))
    · omega
  · rintro ⟨_ | _ | _ | _ | _ | _ | _ | _ | j, hj⟩
    · rcases hc with ⟨e, h, -⟩ | h
      · exact Or.inr ⟨⟨e, h⟩, rfl⟩
      · exact Or.inl h
    · exact Or.inl rfl
    · rcases hd with ⟨e, h, -⟩ | h
      · exact Or.inr ⟨⟨e, h⟩, by rw [show mm ⟨0 + 1 + 1, hj⟩ = (3 : Fin 8) from Fin.ext (by simp [mm, m])]; rfl⟩
      · exact Or.inl h
    · exact Or.inl rfl
    · exact Or.inl rfl
    · exact Or.inl rfl
    · exact Or.inl rfl
    · exact Or.inl rfl
    · omega
  · rintro y hy ⟨_ | _ | _ | _ | _ | _ | _ | _ | _ | _ | _ | k, hk⟩ e h
    · rw [show i = .v e from h] at hy; injection hy
    · rfl
    · rw [show s.h (m x₀) = .v e from h] at hb; injection hb
    · have := (H4 y hy).1; rw [show c = .v e from h] at this; injection this
    · injection h
    · have := (H4 y hy).2; rw [show d = .v e from h] at this; injection this
    all_goals first | (injection h; done) | omega

theorem step_equal {s : St} (I : Inv s) (i : Ix) (x₀ e₀ : Nat)
    (hi : i.base / 8 < s.N) (hx : x₀ / 8 < s.N) (und : ∀ w, ¬ s.T i x₀ w) (hb : s.h (m x₀) = .p (m x₀))
    (he : e₀ / 8 < s.N) (ic : i ≠ .v e₀) (ac : s.h x₀ ≠ .v e₀)
    (H1 : ∀ j z, i = .v j → s.T (s.h x₀) z j → Ix.v e₀ = .v z) (H2 : ∀ j z, i = .v j → s.T (s.h (m x₀)) z j → Ix.v e₀ = .v z)
    (H3 : ∀ j z, s.h x₀ = .v j → s.T (.v e₀) z j → Ix.v e₀ = .v z) (H4 : ∀ y, i ≠ .p y) :
    ∃ t : St, Inv t ∧ Le s t ∧ (∃ w, t.T i x₀ w) ∧ ∃ w, t.T i (m x₀) w := by
  obtain ⟨ia, ib, ab, ba, bb⟩ := basics I hx und hb
  have bc : s.h (m x₀) ≠ .v e₀ := by rw [hb]; intro h; injection h
  let L : List Ix := [i, s.h x₀, s.h (m x₀), .v e₀, .p (8 * s.N + 1), .p (8 * s.N + 3), .p (8 * s.N + 4), .p (8 * s.N + 5),
    .p (8 * s.N + 6), .p (8 * s.N + 7)]
  have nd : L.Nodup := by
    simp only [L, List.nodup_cons, List.mem_cons, List.not_mem_nil, not_or, or_false, List.nodup_nil, not_false_eq_true, and_true]
    exact ⟨⟨ia, ib, ic, ne_fresh hi _, ne_fresh hi _, ne_fresh hi _, ne_fresh hi _, ne_fresh hi _, ne_fresh hi _⟩,
      ⟨ab, ac, ne_fresh ba _, ne_fresh ba _, ne_fresh ba _, ne_fresh ba _, ne_fresh ba _, ne_fresh ba _⟩,
      ⟨bc, ne_fresh bb _, ne_fresh bb _, ne_fresh bb _, ne_fresh bb _, ne_fresh bb _, ne_fresh bb _⟩,
      by simp, by simp, by simp, by simp, by simp, by simp⟩
  let nm : Fin 10 → Ix := fun k => L[k.1]'k.2
  refine glue I equal equal_ok i x₀ nm hi hx und rfl rfl rfl hb ?_ ?_ ?_ ?_ H1 H2 H3 ?_
  · intro k k' h
    exact Fin.ext (nd.getElem_inj.1 h)
  · rintro ⟨_ | _ | _ | _ | _ | _ | _ | _ | _ | _ | k, hk⟩ e h
    · exact ⟨by rw [show i = .v e from h] at hi; exact hi, Or.inl rfl⟩
    · exact ⟨by rw [show s.h x₀ = .v e from h] at ba; exact ba, Or.inr rfl⟩
    · rw [show s.h (m x₀) = .v e from h] at hb; injection hb
    · injection h with h; exact ⟨by rw [← h]; exact he, Or.inr rfl⟩
    all_goals first | (injection h; done) | omega
  · rintro ⟨_ | _ | _ | _ | _ | _ | _ | _ | _ | _ | k, hk⟩ y h
    · exact Or.inl rfl
    · exact Or.inr (Or.inl rfl)
    · exact Or.inr (Or.inr (Or.inl rfl))
    · injection h
    · injection h with h; exact Or.inr (Or.inr (Or.inr ⟨1, h.symm, rfl⟩))
    · injection h with h; exact Or.inr (Or.inr (Or.inr ⟨3, h.symm, rfl⟩))
    · injection h with h; exact Or.inr (Or.inr (Or.inr ⟨4, h.symm, rfl⟩))
    · injection h with h; exact Or.inr (Or.inr (Or.inr ⟨5, h.symm, rfl⟩))
    · injection h with h; exact Or.inr (Or.inr (Or.inr ⟨6, h.symm, rfl⟩))
    · injection h with h; exact Or.inr (Or.inr (Or.inr ⟨7, h.symm, rfl⟩))
    · omega
  · rintro ⟨_ | _ | _ | _ | _ | _ | _ | _ | j, hj⟩
    · exact Or.inr ⟨⟨e₀, rfl⟩, rfl⟩
    · exact Or.inl rfl
    · exact Or.inr ⟨⟨e₀, rfl⟩, by rw [show mm ⟨0 + 1 + 1, hj⟩ = (3 : Fin 8) from Fin.ext (by simp [mm, m])]; rfl⟩
    · exact Or.inl rfl
    · exact Or.inl rfl
    · exact Or.inl rfl
    · exact Or.inl rfl
    · exact Or.inl rfl
    · omega
  · intro y hy; exact absurd hy (H4 y)

theorem step_mates {s : St} (I : Inv s) (i : Ix) (x₀ a₀ : Nat) (t : Bool)
    (hi : i.base / 8 < s.N) (hx : x₀ / 8 < s.N) (und : ∀ w, ¬ s.T i x₀ w) (hb : s.h (m x₀) = .p (m x₀))
    (ha : s.h x₀ = .v a₀)
    (H1 : ∀ j z, i = .v j → s.T (s.h x₀) z j → t = true ∧ a₀ = z)
    (H2 : ∀ j z, i = .v j → s.T (s.h (m x₀)) z j → t = false ∧ a₀ = z) :
    ∃ t : St, Inv t ∧ Le s t ∧ (∃ w, t.T i x₀ w) ∧ ∃ w, t.T i (m x₀) w := by
  obtain ⟨ia, ib, ab, ba, bb⟩ := basics I hx und hb
  have haN : a₀ / 8 < s.N := by rw [ha] at ba; exact ba
  let f : Ix := .p (8 * s.N + if t then 1 else 0)
  have ff : ∀ k, 1 < k → f ≠ .p (8 * s.N + k) := by
    intro k hk h; injection h with h; cases t <;> simp at h <;> omega
  let L : List Ix := [i, s.h x₀, s.h (m x₀), f, .p (8 * s.N + 2), .p (8 * s.N + 3), .p (8 * s.N + 4), .p (8 * s.N + 5),
    .p (8 * s.N + 6), .p (8 * s.N + 7)]
  have nd : L.Nodup := by
    simp only [L, List.nodup_cons, List.mem_cons, List.not_mem_nil, not_or, or_false, List.nodup_nil, not_false_eq_true, and_true]
    exact ⟨⟨ia, ib, ne_fresh hi _, ne_fresh hi _, ne_fresh hi _, ne_fresh hi _, ne_fresh hi _, ne_fresh hi _, ne_fresh hi _⟩,
      ⟨ab, ne_fresh ba _, ne_fresh ba _, ne_fresh ba _, ne_fresh ba _, ne_fresh ba _, ne_fresh ba _, ne_fresh ba _⟩,
      ⟨ne_fresh bb _, ne_fresh bb _, ne_fresh bb _, ne_fresh bb _, ne_fresh bb _, ne_fresh bb _, ne_fresh bb _⟩,
      ⟨ff _ (by omega), ff _ (by omega), ff _ (by omega), ff _ (by omega), ff _ (by omega), ff _ (by omega)⟩,
      by simp, by simp, by simp, by simp, by simp⟩
  let nm : Fin 10 → Ix := fun k => L[k.1]'k.2
  have l0 : nm ((mates t).lab 0) = if t then .v a₀ else f := by cases t; exact rfl; exact ha
  have l1 : nm ((mates t).lab 1) = if t then f else .v a₀ := by cases t; exact ha; exact rfl
  refine glue I (mates t) (mates_ok t) i x₀ nm hi hx und rfl rfl rfl hb ?_ ?_ ?_ ?_ ?_ ?_ ?_ ?_
  · intro k k' h
    exact Fin.ext (nd.getElem_inj.1 h)
  · rintro ⟨_ | _ | _ | _ | _ | _ | _ | _ | _ | _ | k, hk⟩ e h
    · exact ⟨by rw [show i = .v e from h] at hi; exact hi, Or.inl rfl⟩
    · exact ⟨by rw [show s.h x₀ = .v e from h] at ba; exact ba, Or.inr rfl⟩
    · rw [show s.h (m x₀) = .v e from h] at hb; injection hb
    all_goals first | (injection h; done) | omega
  · rintro ⟨_ | _ | _ | _ | _ | _ | _ | _ | _ | _ | k, hk⟩ y h
    · exact Or.inl rfl
    · exact Or.inr (Or.inl rfl)
    · exact Or.inr (Or.inr (Or.inl rfl))
    · injection h with h
      refine Or.inr (Or.inr (Or.inr ⟨if t then 1 else 0, ?_, ?_⟩))
      · rw [← h]; cases t <;> rfl
      · cases t <;> rfl
    · injection h with h; exact Or.inr (Or.inr (Or.inr ⟨2, h.symm, by cases t <;> rfl⟩))
    · injection h with h; exact Or.inr (Or.inr (Or.inr ⟨3, h.symm, by cases t <;> rfl⟩))
    · injection h with h; exact Or.inr (Or.inr (Or.inr ⟨4, h.symm, by cases t <;> rfl⟩))
    · injection h with h; exact Or.inr (Or.inr (Or.inr ⟨5, h.symm, by cases t <;> rfl⟩))
    · injection h with h; exact Or.inr (Or.inr (Or.inr ⟨6, h.symm, by cases t <;> rfl⟩))
    · injection h with h; exact Or.inr (Or.inr (Or.inr ⟨7, h.symm, by cases t <;> rfl⟩))
    · omega
  · rintro ⟨_ | _ | _ | _ | _ | _ | _ | _ | j, hj⟩
    · cases t
      · exact Or.inl rfl
      · exact Or.inr ⟨⟨a₀, ha⟩, rfl⟩
    · cases t
      · exact Or.inr ⟨⟨a₀, ha⟩, rfl⟩
      · exact Or.inl rfl
    · exact Or.inl (by cases t <;> rfl)
    · exact Or.inl (by cases t <;> rfl)
    · exact Or.inl (by cases t <;> rfl)
    · exact Or.inl (by cases t <;> rfl)
    · exact Or.inl (by cases t <;> rfl)
    · exact Or.inl (by cases t <;> rfl)
    · omega
  · intro j z h h2
    obtain ⟨rfl, rfl⟩ := H1 j z h h2
    exact ha
  · intro j z h h2
    obtain ⟨rfl, rfl⟩ := H2 j z h h2
    exact ha
  · intro j z h h2
    have hj : j / 8 < s.N := by rw [ha] at h; injection h with h; rw [← h]; exact haN
    have h2 : s.T (nm ((mates t).lab 1)) z j := h2
    rw [l1] at h2
    cases t
    · rw [ha] at h; injection h with h; subst h
      have := I.ltv _ _ _ h2; omega
    · have := I.ltp _ _ _ h2; omega
  · rintro y hy ⟨_ | _ | _ | _ | _ | _ | _ | _ | _ | _ | k, hk⟩ e h
    · rw [show i = .v e from h] at hy; injection hy
    · rfl
    · rw [show s.h (m x₀) = .v e from h] at hb; injection hb
    all_goals first | (injection h; done) | omega


/-- One step: a map missing at a vertex can be defined there. `dq`, `cq` are the labels d, c of the note, when forced. -/
theorem step_pair {s : St} (I : Inv s) (i : Ix) (hi : i.base / 8 < s.N) (x₀ : Nat) (hx : x₀ / 8 < s.N)
    (und : ∀ w, ¬ s.T i x₀ w) (hb : s.h (m x₀) = .p (m x₀)) :
    ∃ t : St, Inv t ∧ Le s t ∧ (∃ w, t.T i x₀ w) ∧ ∃ w, t.T i (m x₀) w := by
  obtain ⟨ia, ib, -, -, -⟩ := basics I hx und hb
  have age : ∀ a, s.h x₀ = .v a → a / 8 < x₀ / 8 := by
    intro a ha
    rcases I.lab x₀ hx with h | ⟨a', h, h', -⟩ <;> rw [h] at ha
    · injection ha
    · injection ha with ha; rw [← ha]; exact h'
  have four : ∀ a u u' w, s.h x₀ = .v a → s.T (.v a) u w → s.T (s.h (m x₀)) u' w → a / 8 < u / 8 ∧ a / 8 < u' / 8 :=
    fun a u u' w h h1 h2 => I.four x₀ a u u' w hx h h1 h2
  -- d = the preimage of i under the map of the label of m x₀
  obtain ⟨dq, hd1, hd2⟩ : ∃ dq : Option Nat, (∀ z, dq = some z → ∃ j, i = .v j ∧ s.T (s.h (m x₀)) z j) ∧
      ∀ j z, i = .v j → s.T (s.h (m x₀)) z j → dq = some z := by
    by_cases hd : ∃ z j, i = .v j ∧ s.T (s.h (m x₀)) z j
    · obtain ⟨z, j, e, hT⟩ := hd
      refine ⟨some z, fun z' e' => ⟨j, e, ?_⟩, fun j' z' e' hT' => ?_⟩
      · injection e' with e'; rw [← e']; exact hT
      · rw [e] at e'; injection e' with e'; subst e'; rw [I.inj _ _ _ _ hT hT']
    · exact ⟨none, fun z e => by simp at e, fun j z e h => absurd ⟨z, j, e, h⟩ hd⟩
  -- c = the preimage of i under the map of the label a of x₀, or the preimage of a under d
  obtain ⟨cq, hc1, hc2, hc3⟩ : ∃ cq : Option Nat,
      (∀ z, cq = some z → (∃ j, i = .v j ∧ s.T (s.h x₀) z j) ∨ ∃ d a, dq = some d ∧ s.h x₀ = .v a ∧ s.T (.v d) z a) ∧
      (∀ j z, i = .v j → s.T (s.h x₀) z j → cq = some z) ∧
      ∀ d a z, dq = some d → s.h x₀ = .v a → s.T (.v d) z a → cq = some z := by
    by_cases h1 : ∃ z j, i = .v j ∧ s.T (s.h x₀) z j
    · obtain ⟨z, j, e, hT⟩ := h1
      refine ⟨some z, fun z' e' => Or.inl ⟨j, e, ?_⟩, fun j' z' e' hT' => ?_, fun d a z' hd ha hT' => ?_⟩
      · injection e' with e'; rw [← e']; exact hT
      · rw [e] at e'; injection e' with e'; subst e'; rw [I.inj _ _ _ _ hT hT']
      · obtain ⟨j', e', hT2⟩ := hd1 d hd
        rw [e] at e'; injection e' with e'; subst e'
        rw [ha] at hT
        have := (four a z d j ha hT hT2).2
        have := I.ltv _ _ _ hT'
        omega
    · by_cases h2 : ∃ z d a, dq = some d ∧ s.h x₀ = .v a ∧ s.T (.v d) z a
      · obtain ⟨z, d, a, hd, ha, hT⟩ := h2
        refine ⟨some z, fun z' e' => Or.inr ⟨d, a, hd, ha, ?_⟩, fun j z' e h => absurd ⟨z', j, e, h⟩ h1, fun d' a' z' hd' ha' hT' => ?_⟩
        · injection e' with e'; rw [← e']; exact hT
        · rw [hd] at hd'; injection hd' with hd'; subst hd'
          rw [ha] at ha'; injection ha' with ha'; subst ha'
          rw [I.inj _ _ _ _ hT hT']
      · exact ⟨none, fun z e => by simp at e, fun j z e h => absurd ⟨z, j, e, h⟩ h1,
          fun d a z hd ha h => absurd ⟨z, d, a, hd, ha, h⟩ h2⟩
  have dlt : ∀ z, dq = some z → z / 8 < s.N := fun z h => by
    obtain ⟨j, -, h⟩ := hd1 z h; have := I.lt _ _ _ h; omega
  have clt : ∀ z, cq = some z → z / 8 < s.N := fun z h => by
    rcases hc1 z h with ⟨j, -, h⟩ | ⟨d, a, -, -, h⟩ <;> have := I.lt _ _ _ h <;> omega
  have di : ∀ z, dq = some z → i ≠ .v z := by
    intro z h e
    obtain ⟨j, e', h⟩ := hd1 z h
    rw [e] at e'; injection e' with e'; exact I.ne _ _ _ h e'
  have ci : ∀ z, cq = some z → i ≠ .v z := by
    intro z h e
    rcases hc1 z h with ⟨j, e', h⟩ | ⟨d, a, hd, ha, h⟩
    · rw [e] at e'; injection e' with e'; exact I.ne _ _ _ h e'
    · obtain ⟨j, e', h'⟩ := hd1 d hd
      rw [e] at e'; injection e' with e'; subst e'
      rw [hb] at h'
      have := I.ltp _ _ _ h'
      have := (I.lt _ _ _ h).1
      have := age a ha
      have := m_div x₀
      omega
  -- if c = a or d = a, the other one is not forced
  have ca : ∀ z, cq = some z → s.h x₀ = .v z → dq = none := by
    intro z h ha
    rcases hdq : dq with _ | d
    · rfl
    · exfalso
      obtain ⟨j, e, hT⟩ := hd1 d hdq
      rcases hc1 z h with ⟨j', e', h⟩ | ⟨d', a, hd, ha', h⟩
      · rw [e] at e'; injection e' with e'; subst e'
        rw [ha] at h
        have := (four z z d j ha h hT).1; omega
      · rw [ha] at ha'; injection ha' with ha'; exact I.ne _ _ _ h ha'
  have da : ∀ z, dq = some z → s.h x₀ = .v z → cq = none := by
    intro z hd ha
    rcases hcq : cq with _ | c
    · rfl
    · exfalso
      obtain ⟨j, e, hT⟩ := hd1 z hd
      rcases hc1 c hcq with ⟨j', e', h⟩ | ⟨d', a, hd', ha', h⟩
      · rw [e] at e'; injection e' with e'; subst e'
        rw [ha] at h
        have := (four z c z j ha h hT).2; omega
      · rw [hd] at hd'; injection hd' with hd'; subst hd'
        rw [ha] at ha'; injection ha' with ha'; subst ha'
        have := I.ltv _ _ _ h; omega
  have fresh : ∀ k z j, s.T (.p (8 * s.N + k)) z j → j / 8 < s.N → False := by
    intro k z j h hj; have := I.ltp _ _ _ h; omega
  rcases hcq : cq with _ | c <;> rcases hdq : dq with _ | d
  · -- nothing is forced
    refine step_general I i x₀ (.p (8 * s.N + 0)) (.p (8 * s.N + 2)) hi hx und hb (Or.inr rfl) (Or.inr rfl) (by simp)
      (ne_fresh hi _) (ne_fresh hi _) (ne_fresh (basics I hx und hb).2.2.2.1 _) (ne_fresh (basics I hx und hb).2.2.2.1 _)
      (fun j z e h => ?_) (fun j z e h => ?_) (fun j z e h => ?_) (fun _ _ => ⟨rfl, rfl⟩)
    · have := hc2 j z e h; rw [hcq] at this; simp at this
    · have := hd2 j z e h; rw [hdq] at this; simp at this
    · exact (fresh _ _ _ h (by have := age j e; omega)).elim
  · -- only d is forced
    by_cases h : s.h x₀ = .v d
    · refine step_mates I i x₀ d false hi hx und hb h (fun j z e h' => ?_) (fun j z e h' => ⟨rfl, ?_⟩)
      · have := hc2 j z e h'; rw [hcq] at this; simp at this
      · have := hd2 j z e h'; rw [hdq] at this; injection this
    · refine step_general I i x₀ (.p (8 * s.N + 0)) (.v d) hi hx und hb (Or.inr rfl) (Or.inl ⟨d, rfl, dlt d hdq⟩) (by simp)
        (ne_fresh hi _) (di d hdq) (ne_fresh (basics I hx und hb).2.2.2.1 _) h
        (fun j z e h' => ?_) (fun j z e h' => ?_) (fun j z e h' => ?_) (fun y hy => ?_)
      · have := hc2 j z e h'; rw [hcq] at this; simp at this
      · have := hd2 j z e h'; rw [hdq] at this; injection this with this; rw [this]
      · have := hc3 d j z hdq e h'; rw [hcq] at this; simp at this
      · obtain ⟨j, e, -⟩ := hd1 d hdq; rw [e] at hy; injection hy
  · -- only c is forced
    have hip : ∀ y, i ≠ .p y := by
      intro y hy
      rcases hc1 c hcq with ⟨j, e, -⟩ | ⟨d, a, h, -, -⟩
      · rw [e] at hy; injection hy
      · rw [hdq] at h; simp at h
    by_cases h : s.h x₀ = .v c
    · refine step_mates I i x₀ c true hi hx und hb h (fun j z e h' => ⟨rfl, ?_⟩) (fun j z e h' => ?_)
      · have := hc2 j z e h'; rw [hcq] at this; injection this
      · have := hd2 j z e h'; rw [hdq] at this; simp at this
    · refine step_general I i x₀ (.v c) (.p (8 * s.N + 2)) hi hx und hb (Or.inl ⟨c, rfl, clt c hcq⟩) (Or.inr rfl) (by simp)
        (ci c hcq) (ne_fresh hi _) h (ne_fresh (basics I hx und hb).2.2.2.1 _)
        (fun j z e h' => ?_) (fun j z e h' => ?_) (fun j z e h' => ?_) (fun y hy => absurd hy (hip y))
      · have := hc2 j z e h'; rw [hcq] at this; injection this with this; rw [this]
      · have := hd2 j z e h'; rw [hdq] at this; simp at this
      · exact (fresh _ _ _ h' (by have := age j e; omega)).elim
  · -- both are forced
    have hip : ∀ y, i ≠ .p y := by
      intro y hy; obtain ⟨j, e, -⟩ := hd1 d hdq; rw [e] at hy; injection hy
    have ac : s.h x₀ ≠ .v c := fun h => by have := ca c hcq h; rw [hdq] at this; simp at this
    have ad : s.h x₀ ≠ .v d := fun h => by have := da d hdq h; rw [hcq] at this; simp at this
    by_cases h : c = d
    · subst h
      refine step_equal I i x₀ c hi hx und hb (clt c hcq) (ci c hcq) ac (fun j z e h' => ?_) (fun j z e h' => ?_)
        (fun j z e h' => ?_) hip
      · have := hc2 j z e h'; rw [hcq] at this; injection this with this; rw [this]
      · have := hd2 j z e h'; rw [hdq] at this; injection this with this; rw [this]
      · have := hc3 c j z hdq e h'; rw [hcq] at this; injection this with this; rw [this]
    · refine step_general I i x₀ (.v c) (.v d) hi hx und hb (Or.inl ⟨c, rfl, clt c hcq⟩) (Or.inl ⟨d, rfl, dlt d hdq⟩)
        (by simp [h]) (ci c hcq) (di d hdq) ac ad
        (fun j z e h' => ?_) (fun j z e h' => ?_) (fun j z e h' => ?_) (fun y hy => absurd hy (hip y))
      · have := hc2 j z e h'; rw [hcq] at this; injection this with this; rw [this]
      · have := hd2 j z e h'; rw [hdq] at this; injection this with this; rw [this]
      · have := hc3 d j z hdq e h'; rw [hcq] at this; injection this with this; rw [this]

theorem step {s : St} (I : Inv s) (i : Ix) (hi : i.base / 8 < s.N) (x : Nat) (hx : x / 8 < s.N) :
    ∃ t : St, Inv t ∧ Le s t ∧ ∃ w, t.T i x w := by
  by_cases h : ∃ w, s.T i x w
  · exact ⟨s, I, Le.rfl, h⟩
  · have und : ∀ w, ¬ s.T i x w := fun w hw => h ⟨w, hw⟩
    have hx' : m x / 8 < s.N := by rw [m_div]; exact hx
    rcases I.lab (m x) hx' with h1 | ⟨a, -, -, h1⟩
    · obtain ⟨t, It, l, w, -⟩ := step_pair I i hi x hx und h1
      exact ⟨t, It, l, w⟩
    · have und' : ∀ w, ¬ s.T i (m x) w := by
        intro w hw
        obtain ⟨w', hw'⟩ := I.dom _ _ _ hw
        rw [m_m] at hw'; exact und _ hw'
      obtain ⟨t, It, l, -, w⟩ := step_pair I i hi (m x) hx' und' h1
      rw [m_m] at w
      exact ⟨t, It, l, w⟩


/-! ## The limit -/

/-- A chain of states in which the `k`-th task is done at the `k`-th step. -/
theorem chain {σ : Type} (P : σ → Prop) (le : σ → σ → Prop) (re : ∀ s, le s s) (tr : ∀ a b c, le a b → le b c → le a c)
    (D : Nat → σ → σ → Prop) (st : ∀ k s, P s → ∃ t, P t ∧ le s t ∧ D k s t) (s₀ : σ) (h₀ : P s₀) :
    ∃ c : Nat → σ, c 0 = s₀ ∧ (∀ k, P (c k)) ∧ (∀ i j, i ≤ j → le (c i) (c j)) ∧ ∀ k, D k (c k) (c (k + 1)) := by
  classical
  have st' : ∀ k (s : {s : σ // P s}), ∃ t : {s : σ // P s}, le s.1 t.1 ∧ D k s.1 t.1 := fun k s =>
    let ⟨t, a, b, c⟩ := st k s.1 s.2; ⟨⟨t, a⟩, b, c⟩
  let c : Nat → {s : σ // P s} := fun n => Nat.rec ⟨s₀, h₀⟩ (fun k s => Classical.choose (st' k s)) n
  have hc : ∀ k, le (c k).1 (c (k + 1)).1 ∧ D k (c k).1 (c (k + 1)).1 := fun k => Classical.choose_spec (st' k (c k))
  refine ⟨fun k => (c k).1, rfl, fun k => (c k).2, fun i j h => ?_, fun k => (hc k).2⟩
  induction h with
  | refl => exact re _
  | step _ ih => exact tr _ _ _ ih (hc _).1

/-- All pairs of numbers, one after the other. -/
def pr : Nat → Nat × Nat
  | 0 => (0, 0)
  | k + 1 => match pr k with
    | (0, b) => (b + 1, 0)
    | (a + 1, b) => (a, b + 1)

theorem pr_surj_aux : ∀ s b, b ≤ s → ∃ k, pr k = (s - b, b) := by
  intro s
  induction s with
  | zero => intro b hb; exact ⟨0, by have : b = 0 := by omega
                                     subst this; rfl⟩
  | succ s ihs =>
    intro b
    induction b with
    | zero =>
      intro _
      obtain ⟨k, hk⟩ := ihs s (Nat.le_refl s)
      exact ⟨k + 1, by simp [pr, hk]⟩
    | succ b ihb =>
      intro hb
      obtain ⟨k, hk⟩ := ihb (by omega)
      refine ⟨k + 1, ?_⟩
      rw [show s + 1 - b = (s - b) + 1 by omega] at hk
      simp [pr, hk]

theorem pr_surj (a b : Nat) : ∃ k, pr k = (a, b) := by
  obtain ⟨k, hk⟩ := pr_surj_aux (a + b) b (by omega)
  exact ⟨k, by rw [hk]; simp⟩

theorem pr_le : ∀ k, (pr k).2 ≤ k
  | 0 => Nat.le_refl _
  | k + 1 => by
    have := pr_le k
    unfold pr
    split <;> rename_i h <;> rw [h] at this <;> simp only at this ⊢ <;> omega

/-- The `k`-th task: an index and a vertex. Every pair comes back infinitely often. -/
def task (k : Nat) : Ix × Nat :=
  let q := pr (pr k).1
  (if q.1 % 2 = 0 then .v (q.1 / 2) else .p (q.1 / 2), q.2)

theorem task_often (i : Ix) (x k₀ : Nat) : ∃ k, k₀ ≤ k ∧ task k = (i, x) := by
  obtain ⟨n, hn⟩ : ∃ n, (if n % 2 = 0 then Ix.v (n / 2) else .p (n / 2)) = i := by
    cases i with
    | v a => exact ⟨2 * a, by rw [ite_eq_left (by omega)]; congr 1; omega⟩
    | p y => exact ⟨2 * y + 1, by rw [ite_eq_right (by omega)]; congr 1; omega⟩
  obtain ⟨r, hr⟩ := pr_surj n x
  obtain ⟨k, hk⟩ := pr_surj r k₀
  refine ⟨k, by have := pr_le k; rw [hk] at this; exact this, ?_⟩
  simp only [task, hk, hr, hn]

/-- The model. All that the note claims about it: both laws hold, `∘` is cancellative on both sides, law 4704 holds only
for y = z and law 12727 never. -/
theorem model : ∃ (M : Type) (f g : M → M → M) (_ : M),
    (∀ x y z, f x (g y (f z y)) = g x z) ∧ (∀ x y, f (f (f x x) y) x = f x y) ∧
    (∀ x y z, g x y = g x z → y = z) ∧ (∀ x y z, g y x = g z x → y = z) ∧
    (∀ x y z, g x (g y y) = g x (g z z) → y = z) ∧ (∀ x y, g x (g x (g y y)) ≠ g x x) ∧ ∃ x y : M, x ≠ y := by
  classical
  obtain ⟨c, c0, inv, mono, done⟩ := chain Inv Le (fun _ => Le.rfl) (fun _ _ _ => Le.trans)
    (fun k s t => (task k).1.base / 8 < s.N → (task k).2 / 8 < s.N → ∃ w, t.T (task k).1 (task k).2 w)
    (fun k s I => by
      by_cases h1 : (task k).1.base / 8 < s.N
      · by_cases h2 : (task k).2 / 8 < s.N
        · obtain ⟨t, It, l, w⟩ := step I _ h1 _ h2
          exact ⟨t, It, l, fun _ _ => w⟩
        · exact ⟨s, I, Le.rfl, fun _ h => absurd h h2⟩
      · exact ⟨s, I, Le.rfl, fun h _ => absurd h h1⟩) start start_inv
  let T : Ix → Nat → Nat → Prop := fun i x w => ∃ k, (c k).T i x w
  let V := {x : Nat // ∃ k, x / 8 < (c k).N}
  let l : V → Ix := fun x => (c (Classical.choose x.2)).h x.1
  have up : ∀ {k k' : Nat} {i x w}, k ≤ k' → (c k).T i x w → (c k').T i x w := fun h => (mono _ _ h).T _ _ _
  have upN : ∀ {k k' x : Nat}, k ≤ k' → x / 8 < (c k).N → x / 8 < (c k').N := fun h h' =>
    Nat.lt_of_lt_of_le h' (mono _ _ h).N
  have hl : ∀ (x : V) k, x.1 / 8 < (c k).N → (c k).h x.1 = l x := by
    intro x k h
    have h' := Classical.choose_spec x.2
    exact ((mono _ (max k (Classical.choose x.2)) (Nat.le_max_left _ _)).h _ h).symm.trans
      ((mono _ (max k (Classical.choose x.2)) (Nat.le_max_right _ _)).h _ h')
  have two : ∀ {i x w j y z}, T i x w → T j y z → ∃ k, (c k).T i x w ∧ (c k).T j y z := by
    rintro i x w j y z ⟨k, h⟩ ⟨k', h'⟩
    exact ⟨max k k', up (Nat.le_max_left _ _) h, up (Nat.le_max_right _ _) h'⟩
  have born : ∀ {i x w}, T i x w → ∃ k, w / 8 < (c k).N := by
    rintro i x w ⟨k, h⟩; exact ⟨k, ((inv k).lt _ _ _ h).2⟩
  have tot : ∀ i (x : V), (∃ k, i.base / 8 < (c k).N) → ∃ w : V, T i x.1 w.1 := by
    rintro i x ⟨k, hk⟩
    obtain ⟨k', hk'⟩ := x.2
    obtain ⟨n, hn, e⟩ := task_often i x.1 (max k k')
    have := done n
    rw [e] at this
    obtain ⟨w, hw⟩ := this (upN (Nat.le_trans (Nat.le_max_left _ _) hn) hk) (upN (Nat.le_trans (Nat.le_max_right _ _) hn) hk')
    exact ⟨⟨w, born ⟨_, hw⟩⟩, _, hw⟩
  have lb : ∀ y : V, ∃ k, (l y).base / 8 < (c k).N := by
    intro y
    obtain ⟨k, hk⟩ := y.2
    refine ⟨k, ?_⟩
    rw [← hl y k hk]
    rcases (inv k).lab y.1 hk with h | ⟨a, h, h', -⟩ <;> rw [h] <;> simp only [Ix.base] <;> omega
  have uniq : ∀ {i x} {w w' : V}, T i x w.1 → T i x w'.1 → w = w' := by
    intro i x w w' h h'
    obtain ⟨k, h1, h2⟩ := two h h'
    exact Subtype.ext ((inv k).fn _ _ _ _ h1 h2)
  let f : V → V → V := fun x y => Classical.choose (tot (l y) x (lb y))
  let g : V → V → V := fun x y => Classical.choose (tot (.v y.1) x y.2)
  have hf : ∀ x y, T (l y) x.1 (f x y).1 := fun x y => Classical.choose_spec (tot (l y) x (lb y))
  have hg : ∀ x y, T (.v y.1) x.1 (g x y).1 := fun x y => Classical.choose_spec (tot (.v y.1) x y.2)
  -- the mate, and what the label maps do to it
  let b : V → V := fun x => ⟨m x.1, by obtain ⟨k, h⟩ := x.2; exact ⟨k, by rw [m_div]; exact h⟩⟩
  have hb : ∀ x, b (b x) = x := fun x => Subtype.ext (m_m _)
  have sw : ∀ x, T (l x) x.1 (b x).1 := by
    intro x
    obtain ⟨k, h⟩ := x.2
    exact ⟨k, hl x k h ▸ (inv k).sw1 _ h⟩
  have sw' : ∀ x, T (l x) (b x).1 x.1 := by
    intro x
    obtain ⟨k, h⟩ := x.2
    have := (inv k).sw2 (m x.1) (by rw [m_div]; exact h)
    rw [m_m] at this
    exact ⟨k, hl x k h ▸ this⟩
  have three : ∀ {j y w z : V}, T (.v j.1) y.1 w.1 → T (l y) z.1 j.1 → l w = .v z.1 := by
    intro j y w z h h'
    obtain ⟨k, h1, h2⟩ := two h h'
    have hw := (inv k).lt _ _ _ h1
    rw [← hl y k (by omega)] at h2
    rw [← hl w k hw.2]
    exact (inv k).three _ _ _ _ h1 h2
  have row : ∀ x y z, g x y = g x z → y = z := by
    intro x y z h
    obtain ⟨k, h1, h2⟩ := two (hg x y) (h ▸ hg x z)
    exact Subtype.ext ((inv k).row _ _ _ _ h1 h2)
  have sq : ∀ y, l (g y y) = .v (b y).1 := fun y => three (hg y y) (sw' y)
  have sqi : ∀ y z, g y y = g z z → y = z := by
    intro y z h
    have h1 := sq y
    rw [h, sq z] at h1
    injection h1 with h1
    have : b z = b y := Subtype.ext h1
    rw [← hb y, ← this, hb]
  have nofix : ∀ x y, g x y ≠ x := by
    intro x y h
    obtain ⟨k, h1⟩ := hg x y
    exact (inv k).ne _ _ _ h1 (congrArg Subtype.val h).symm
  have v0 : ∀ n, n < 8 → ∃ k, n / 8 < (c k).N := fun n hn => ⟨0, by rw [c0]; simp only [start]; omega⟩
  refine ⟨V, f, g, ⟨0, v0 0 (by omega)⟩, ?_, ?_, row, ?_, fun x y z h => sqi _ _ (row _ _ _ h), fun x y h => nofix _ _ (row _ _ _ h),
    ⟨0, v0 0 (by omega)⟩, ⟨1, v0 1 (by omega)⟩, fun h => by simpa using congrArg Subtype.val h⟩
  · intro x y z
    have h := hf x (g y (f z y))
    rw [three (hg y (f z y)) (hf z y)] at h
    exact uniq h (hg x z)
  · intro x y
    have e : f x x = b x := uniq (hf x x) (sw x)
    rw [e]
    obtain ⟨k, h1, h2⟩ := two (hf x y) (hf (b x) y)
    have hx := (inv k).lt _ _ _ h1
    have h3 := (inv k).one _ _ _ _ h1 h2
    rw [hl x k (by omega)] at h3
    exact uniq (hf (f (b x) y) x) ⟨k, h3⟩
  · intro x y z h
    obtain ⟨k, h1, h2⟩ := two (hg y x) (h ▸ hg z x)
    exact Subtype.ext ((inv k).inj _ _ _ _ h1 h2)

/-! ## The two goals -/

noncomputable def M : Type := Classical.choose model
noncomputable def f : M → M → M := Classical.choose (Classical.choose_spec model)
noncomputable def g : M → M → M := Classical.choose (Classical.choose_spec (Classical.choose_spec model))
noncomputable def pt : M := Classical.choose (Classical.choose_spec (Classical.choose_spec (Classical.choose_spec model)))

theorem spec : (∀ x y z, f x (g y (f z y)) = g x z) ∧ (∀ x y, f (f (f x x) y) x = f x y) ∧
    (∀ x y z, g x y = g x z → y = z) ∧ (∀ x y z, g y x = g z x → y = z) ∧
    (∀ x y z, g x (g y y) = g x (g z z) → y = z) ∧ (∀ x y, g x (g x (g y y)) ≠ g x x) ∧ ∃ x y : M, x ≠ y :=
  Classical.choose_spec (Classical.choose_spec (Classical.choose_spec (Classical.choose_spec model)))

theorem A_holds : ∀ x y z : M, f x (g y (f z y)) = g x z := spec.1

theorem B_holds : ∀ x y : M, f (f (f x x) y) x = f x y := spec.2.1

theorem not_L4704 : ¬ ∀ x y z : M, g x (g y y) = g x (g z z) := by
  intro h
  obtain ⟨x, y, hxy⟩ := spec.2.2.2.2.2.2
  exact hxy (spec.2.2.2.2.1 x x y (h x x y))

theorem not_L12727 : ¬ ∀ x y : M, g x (g x (g y y)) = g x x := fun h => spec.2.2.2.2.2.1 pt pt (h pt pt)

end M713501167

#print axioms M713501167.model
#print axioms M713501167.not_L4704
#print axioms M713501167.not_L12727


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f x (g y (f z y))) = (g x z)
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f (f (f x x) y) x) = (f x y)
def L4704 {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (g x (g y y)) = (g x (g z z))
theorem settled_4704 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L4704 f g :=
  ⟨_, _, _, @M713501167.A_holds, @M713501167.B_holds, @M713501167.not_L4704⟩
#print axioms settled_4704
def L12727 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g x (g x (g y y))) = (g x x)
theorem settled_12727 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L12727 f g :=
  ⟨_, _, _, @M713501167.A_holds, @M713501167.B_holds, @M713501167.not_L12727⟩
#print axioms settled_12727
end CensusCheck
