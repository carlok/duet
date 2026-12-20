/-! # Pair 1681129511 (law 22655): an infinite model, built step by step

A: x · (x · ((x ∘ y) ∘ x)) = y      B: (x ∘ ((y ∘ y) ∘ x)) ∘ x = y      L: ((x · x) · x) · y = x · y
`f` is `·`, `g` is `∘`, the carrier is ℕ.

Write `T x y w` for `w = x · (x · y)`. A and B together say that every left translation of `·` is a bijection and
  (y ∘ y) ∘ x = w  iff  T x y w,        (x ∘ y) ∘ x = w  iff  T x w y.
`Inv` lists what a finite partial table has to satisfy. `inv_ext` shows that a missing product can be given the value of
a fresh element `N`: the few products of `N` that the laws then force are added at once, with more fresh elements.
`defR`, `defL` and `defG` use it to define `x · y`, to solve `x · u = v` and to define `z ∘ x`. The limit of the states,
started from a table with `((0 · 0) · 0) · 0 = 11` and `0 · 0 = 1`, satisfies A and B and not L. -/

namespace P1681129511

/-- Two steps of `R x`. -/
def T (R : Nat → Nat → Nat → Prop) (x y w : Nat) : Prop := ∃ m, R x y m ∧ R x m w

/-- A partial table: `R x y v` is `x · y = v`, `G x y z` is `x ∘ y = z`, all entries below `N`. -/
structure Inv (N : Nat) (R G : Nat → Nat → Nat → Prop) : Prop where
  rb : ∀ x y v, R x y v → x < N ∧ y < N ∧ v < N
  gb : ∀ x y z, G x y z → x < N ∧ y < N ∧ z < N
  r1 : ∀ x y v v', R x y v → R x y v' → v = v'
  r2 : ∀ x y y' v, R x y v → R x y' v → y = y'
  act : ∀ x y v, R x y v → ∃ a b c, R x x a ∧ R x a b ∧ R x b c ∧ R x c x
  g1 : ∀ x y z z', G x y z → G x y z' → z = z'
  g2 : ∀ x y y' z, G x y z → G x y' z → y = y'
  tc : ∀ x x' y w, T R x y w → T R x' y w → x = x'
  s1 : ∀ y z x w, G y y z → (G z x w ↔ T R x y w)
  s2 : ∀ x y z w, G x y z → (G z x w ↔ T R x w y)
  s3 : ∀ u z x y, G u u z → G x y z → ∃ b, T R x u b ∧ T R x b y
  s4 : ∀ u u' z, G u u z → G u' u' z → u = u'
  s5 : ∀ u q, ¬ G u q u
  s6 : ∀ x y, ¬ T R x y y

section Ext

variable (N : Nat) (R G : Nat → Nat → Nat → Prop) (K D Ep Em : Nat → Nat → Prop)

/-- Chain starts: `r ∘ r = s` and `N ∘ o = s` will hold. -/
def Q (r o : Nat) : Prop := ∃ s, D o s ∧ G r r s

/-- The new translation by `N`: a 4-cycle through `N` and the chains. -/
inductive C (y w : Nat) : Prop where
  | c0 : y = N → w = N + 1 → C y w
  | c1 : y = N + 1 → w = N + 2 → C y w
  | c2 : y = N + 2 → w = N + 3 → C y w
  | c3 : y = N + 3 → w = N → C y w
  | t0 (r o) : Q G D r o → r < N ∧ o < N → y = r → w = N + 4 + 3 * o → C y w
  | t1 (r o) : Q G D r o → r < N ∧ o < N → y = N + 4 + 3 * o → w = N + 5 + 3 * o → C y w
  | t2 (r o) : Q G D r o → r < N ∧ o < N → y = N + 5 + 3 * o → w = N + 6 + 3 * o → C y w
  | t3 (r o) : Q G D r o → r < N ∧ o < N → y = N + 6 + 3 * o → w = o → C y w

inductive R' (x y v : Nat) : Prop where
  | old : R x y v → R' x y v
  | ep : Ep x y → v = N → R' x y v
  | em : Em x v → y = N → R' x y v
  | c : x = N → C N G D y v → R' x y v

inductive G' (x y z : Nat) : Prop where
  | old : G x y z → G' x y z
  | k : K x y → z = N → G' x y z
  | d : x = N → D y z → G' x y z
  | b (r o) : D o x → G r r x → y = N → z = N + 5 + 3 * o → G' x y z

structure Hyp : Prop where
  hK : ∀ z x z' x', K z x → K z' x' → z = z' ∧ x = x'
  hKb : ∀ z x, K z x → z < N ∧ x < N
  hKG : ∀ z x w, K z x → ¬ G z x w
  hD1 : ∀ o w w', D o w → D o w' → w = w'
  hD2 : ∀ o o' w, D o w → D o' w → o = o'
  hDb : ∀ o w, D o w → o < N ∧ w < N
  hEp : ∀ x y, Ep x y → x < N ∧ y < N ∧ (∀ v, ¬ R x y v) ∧ (∃ p q, R x p q)
  hEm : ∀ x y, Em x y → x < N ∧ y < N ∧ (∀ u, ¬ R x u y) ∧ (∃ p q, R x p q)
  hEp1 : ∀ x y x' y', Ep x y → Ep x' y' → x = x' ∧ y = y'
  hEm1 : ∀ x y x' y', Em x y → Em x' y' → x = x' ∧ y = y'
  hEpm : ∀ x y x' y', Ep x y → Em x' y' → False
  h1 : ∀ z x y, K z x → G y y z → ∃ p, Ep x p ∧ R x y p
  h2 : ∀ x p y z, Ep x p → R x y p → G y y z → K z x
  h3 : ∀ u x w, K u u → (D x w ↔ T R x u w)
  h4 : ∀ u x p, K u u → Ep x p → ¬ R x u p
  h5 : ∀ z x y, K z x → G x y z → ∃ p, Em x p ∧ R x p y
  h6 : ∀ x p y z, Em x p → R x p y → G x y z → K z x
  h7 : ∀ x y w, K x y → (D x w ↔ T R x w y)
  h8 : ∀ x y p, K x y → Em x p → ¬ R x p y
  h9 : ∀ o w p, D o w → ¬ Ep w p
  h10 : ∀ u, K u u → ∃ b, T R u u b ∧ T R u b u

end Ext

section Proofs
variable {N : Nat} {R G : Nat → Nat → Nat → Prop} {K D Ep Em : Nat → Nat → Prop}

theorem Qb (I : Inv N R G) (H : Hyp N R G K D Ep Em) {r o} (q : Q G D r o) : r < N ∧ o < N := by
  obtain ⟨s, h1, h2⟩ := q
  exact ⟨(I.gb _ _ _ h2).1, (H.hDb _ _ h1).1⟩

theorem Q1 (I : Inv N R G) (H : Hyp N R G K D Ep Em) {r o o'} (q : Q G D r o) (q' : Q G D r o') : o = o' := by
  obtain ⟨s, h1, h2⟩ := q
  obtain ⟨s', h1', h2'⟩ := q'
  have := I.g1 _ _ _ _ h2 h2'
  subst this
  exact H.hD2 _ _ _ h1 h1'

theorem Q2 (I : Inv N R G) (H : Hyp N R G K D Ep Em) {r r' o} (q : Q G D r o) (q' : Q G D r' o) : r = r' := by
  obtain ⟨s, h1, h2⟩ := q
  obtain ⟨s', h1', h2'⟩ := q'
  have := H.hD1 _ _ _ h1 h1'
  subst this
  exact I.s4 _ _ _ h2 h2'

theorem C1 (I : Inv N R G) (H : Hyp N R G K D Ep Em) {y v v'} (h : C N G D y v) (h' : C N G D y v') : v = v' := by
  have q1 := @Q1 _ _ _ _ _ _ _ I H
  cases h <;> cases h' <;> first | omega | grind

theorem C2 (I : Inv N R G) (H : Hyp N R G K D Ep Em) {y y' v} (h : C N G D y v) (h' : C N G D y' v) : y = y' := by
  have q1 := @Q2 _ _ _ _ _ _ _ I H
  cases h <;> cases h' <;> first | omega | grind

theorem RN (I : Inv N R G) (H : Hyp N R G K D Ep Em) {a b} (h : R' N R G D Ep Em N a b) : C N G D a b := by
  cases h with
  | old h => have := (I.rb _ _ _ h).1; omega
  | ep h => have := (H.hEp _ _ h).1; omega
  | em h => have := (H.hEm _ _ h).1; omega
  | c _ h => exact h

/-- Two steps of the new translation by `N`. -/
theorem TN (I : Inv N R G) (H : Hyp N R G K D Ep Em) {y w} (h : T (R' N R G D Ep Em) N y w) :
    (y < N → ∃ o, Q G D y o ∧ w = N + 5 + 3 * o) ∧ (w < N → ∃ r, Q G D r w ∧ y = N + 5 + 3 * w) ∧ y ≠ w ∧
    (y = N → w = N + 2) ∧ (w = N → y = N + 2) ∧ (∀ o, y = N + 5 + 3 * o → w = o) ∧
    (∀ o, w = N + 5 + 3 * o → y < N ∧ Q G D y o) := by
  obtain ⟨m, h1, h2⟩ := h
  replace h1 := RN I H h1
  replace h2 := RN I H h2
  cases h1 <;> cases h2 <;> first | omega | grind

theorem TN_intro (I : Inv N R G) (H : Hyp N R G K D Ep Em) {r o} (q : Q G D r o) :
    T (R' N R G D Ep Em) N r (N + 5 + 3 * o) ∧ T (R' N R G D Ep Em) N (N + 5 + 3 * o) o :=
  ⟨⟨N + 4 + 3 * o, .c rfl (.t0 _ _ q (Qb I H q) rfl rfl), .c rfl (.t1 _ _ q (Qb I H q) rfl rfl)⟩,
   ⟨N + 6 + 3 * o, .c rfl (.t2 _ _ q (Qb I H q) rfl rfl), .c rfl (.t3 _ _ q (Qb I H q) rfl rfl)⟩⟩

theorem Tx (I : Inv N R G) (H : Hyp N R G K D Ep Em) {x y w} (hx : x < N) :
    T (R' N R G D Ep Em) x y w ↔
      T R x y w ∨ (w = N ∧ ∃ p, Ep x p ∧ R x y p) ∨ (y = N ∧ ∃ p, Em x p ∧ R x p w) := by
  constructor
  · rintro ⟨m, h1, h2⟩
    cases h1 with
    | old h1 =>
      have := I.rb _ _ _ h1
      cases h2 with
      | old h2 => exact .inl ⟨m, h1, h2⟩
      | ep h2 e => exact .inr (.inl ⟨e, m, h2, h1⟩)
      | em h2 e => omega
      | c e h2 => omega
    | ep h1 e =>
      cases h2 with
      | old h2 => have := I.rb _ _ _ h2; omega
      | ep h2 _ => have := (H.hEp _ _ h2).2.1; omega
      | em h2 _ => exact (H.hEpm _ _ _ _ h1 h2).elim
      | c e h2 => omega
    | em h1 e =>
      cases h2 with
      | old h2 => exact .inr (.inr ⟨e, m, h1, h2⟩)
      | ep h2 _ => exact (H.hEpm _ _ _ _ h2 h1).elim
      | em h2 _ => have := (H.hEm _ _ h1).2.1; omega
      | c e h2 => omega
    | c e h1 => omega
  · rintro (⟨m, h1, h2⟩ | ⟨e, p, h1, h2⟩ | ⟨e, p, h1, h2⟩)
    · exact ⟨m, .old h1, .old h2⟩
    · exact ⟨p, .old h2, .ep h1 e⟩
    · exact ⟨p, .em h1 e, .old h2⟩

theorem Tb (I : Inv N R G) {x y w} (h : T R x y w) : x < N ∧ y < N ∧ w < N := by
  obtain ⟨m, h1, h2⟩ := h
  exact ⟨(I.rb _ _ _ h1).1, (I.rb _ _ _ h1).2.1, (I.rb _ _ _ h2).2.2⟩

/-- Left factors of the new `·` are old or `N`. -/
theorem Rx (I : Inv N R G) (H : Hyp N R G K D Ep Em) {x y w} (h : R' N R G D Ep Em x y w) : x < N ∨ x = N := by
  cases h with
  | old h => exact .inl (I.rb _ _ _ h).1
  | ep h => exact .inl (H.hEp _ _ h).1
  | em h => exact .inl (H.hEm _ _ h).1
  | c e _ => exact .inr e

theorem Tx' (I : Inv N R G) (H : Hyp N R G K D Ep Em) {x y w} (h : T (R' N R G D Ep Em) x y w) : x < N ∨ x = N := by
  obtain ⟨m, h1, _⟩ := h
  exact Rx I H h1

end Proofs
end P1681129511

namespace P1681129511
section Proofs
variable {N : Nat} {R G : Nat → Nat → Nat → Prop} {K D Ep Em : Nat → Nat → Prop}

theorem inv_rb (I : Inv N R G) (H : Hyp N R G K D Ep Em) :
    ∀ x y v, R' N R G D Ep Em x y v → x < 4*N+7 ∧ y < 4*N+7 ∧ v < 4*N+7 := by
  intro x y v h
  cases h with
  | old h => have := I.rb _ _ _ h; omega
  | ep h e => have := H.hEp _ _ h; omega
  | em h e => have := H.hEm _ _ h; omega
  | c e h => cases h <;> omega

theorem inv_gb (I : Inv N R G) (H : Hyp N R G K D Ep Em) :
    ∀ x y z, G' N G K D x y z → x < 4*N+7 ∧ y < 4*N+7 ∧ z < 4*N+7 := by
  intro x y v h
  cases h with
  | old h => have := I.gb _ _ _ h; omega
  | k h e => have := H.hKb _ _ h; omega
  | d e h => have := H.hDb _ _ h; omega
  | b r o h h' e e' => have := H.hDb _ _ h; omega

theorem inv_r1 (I : Inv N R G) (H : Hyp N R G K D Ep Em) :
    ∀ x y v v', R' N R G D Ep Em x y v → R' N R G D Ep Em x y v' → v = v' := by
  intro x y v v' h h'
  rcases Rx I H h with hx | rfl
  · have := I.rb; have := I.r1; have := H.hEp; have := H.hEm; have := H.hEpm; have := H.hEm1
    cases h <;> cases h' <;> grind
  · exact C1 I H (RN I H h) (RN I H h')

theorem inv_r2 (I : Inv N R G) (H : Hyp N R G K D Ep Em) :
    ∀ x y y' v, R' N R G D Ep Em x y v → R' N R G D Ep Em x y' v → y = y' := by
  intro x y v v' h h'
  rcases Rx I H h with hx | rfl
  · have := I.rb; have := I.r2; have := H.hEp; have := H.hEm; have := H.hEpm; have := H.hEp1
    cases h <;> cases h' <;> grind
  · exact C2 I H (RN I H h) (RN I H h')

theorem inv_act (I : Inv N R G) (H : Hyp N R G K D Ep Em) :
    ∀ x y v, R' N R G D Ep Em x y v → ∃ a b c, R' N R G D Ep Em x x a ∧ R' N R G D Ep Em x a b ∧
      R' N R G D Ep Em x b c ∧ R' N R G D Ep Em x c x := by
  intro x y v h
  have key : (∃ p q, R x p q) → ∃ a b c, R' N R G D Ep Em x x a ∧ R' N R G D Ep Em x a b ∧
      R' N R G D Ep Em x b c ∧ R' N R G D Ep Em x c x := by
    rintro ⟨p, q, h⟩
    obtain ⟨a, b, c, h1, h2, h3, h4⟩ := I.act _ _ _ h
    exact ⟨a, b, c, .old h1, .old h2, .old h3, .old h4⟩
  cases h with
  | old h => exact key ⟨_, _, h⟩
  | ep h e => exact key (H.hEp _ _ h).2.2.2
  | em h e => exact key (H.hEm _ _ h).2.2.2
  | c e h =>
    subst e
    exact ⟨_, _, _, .c rfl (.c0 rfl rfl), .c rfl (.c1 rfl rfl), .c rfl (.c2 rfl rfl), .c rfl (.c3 rfl rfl)⟩

theorem inv_g1 (I : Inv N R G) (H : Hyp N R G K D Ep Em) :
    ∀ x y z z', G' N G K D x y z → G' N G K D x y z' → z = z' := by
  intro x y z z' h h'
  have := I.gb; have := I.g1; have := H.hKb; have := H.hDb; have := H.hKG; have := H.hD1; have := H.hD2
  cases h <;> cases h' <;> grind

theorem inv_g2 (I : Inv N R G) (H : Hyp N R G K D Ep Em) :
    ∀ x y y' z, G' N G K D x y z → G' N G K D x y' z → y = y' := by
  intro x y z z' h h'
  have := I.gb; have := I.g2; have := H.hKb; have := H.hDb; have := H.hK; have := H.hD2
  cases h <;> cases h' <;> grind

theorem inv_tc (I : Inv N R G) (H : Hyp N R G K D Ep Em) :
    ∀ x x' y w, T (R' N R G D Ep Em) x y w → T (R' N R G D Ep Em) x' y w → x = x' := by
  have key : ∀ x y w, x < N → T (R' N R G D Ep Em) x y w → ¬ T (R' N R G D Ep Em) N y w := by
    intro x y w hx h h'
    have h' := TN I H h'
    have := I.rb
    rcases (Tx I H hx).1 h with h | ⟨e, p, h1, h2⟩ | ⟨e, p, h1, h2⟩
    · have := Tb I h; grind
    · have := I.rb _ _ _ h2; omega
    · have := I.rb _ _ _ h2; omega
  intro x x' y w h h'
  rcases Tx' I H h with hx | rfl
  · rcases Tx' I H h' with hx' | rfl
    · rcases (Tx I H hx).1 h with h | ⟨e, p, h1, h2⟩ | ⟨e, p, h1, h2⟩ <;>
      rcases (Tx I H hx').1 h' with h' | ⟨e', p', h1', h2'⟩ | ⟨e', p', h1', h2'⟩
      · exact I.tc _ _ _ _ h h'
      · have := Tb I h; omega
      · have := Tb I h; omega
      · have := Tb I h'; omega
      · exact (H.hEp1 _ _ _ _ h1 h1').1
      · exact (H.hEpm _ _ _ _ h1 h1').elim
      · have := Tb I h'; omega
      · exact (H.hEpm _ _ _ _ h1' h1).elim
      · exact (H.hEm1 _ _ _ _ h1 h1').1
    · exact (key _ _ _ hx h h').elim
  · rcases Tx' I H h' with hx' | rfl
    · exact (key _ _ _ hx' h' h).elim
    · rfl

theorem inv_s4 (I : Inv N R G) (H : Hyp N R G K D Ep Em) :
    ∀ u u' z, G' N G K D u u z → G' N G K D u' u' z → u = u' := by
  intro u u' z h h'
  have := I.gb; have := I.s4; have := H.hKb; have := H.hDb; have := H.hK
  cases h <;> cases h' <;> grind

theorem inv_s5 (I : Inv N R G) (H : Hyp N R G K D Ep Em) : ∀ u q, ¬ G' N G K D u q u := by
  intro u q h
  have := I.gb; have := I.s5; have := H.hKb; have := H.hDb
  cases h <;> grind

theorem inv_s6 (I : Inv N R G) (H : Hyp N R G K D Ep Em) : ∀ x y, ¬ T (R' N R G D Ep Em) x y y := by
  intro x y h
  rcases Tx' I H h with hx | rfl
  · rcases (Tx I H hx).1 h with h | ⟨e, p, h1, h2⟩ | ⟨e, p, h1, h2⟩
    · exact I.s6 _ _ h
    · have := I.rb _ _ _ h2; omega
    · have := I.rb _ _ _ h2; omega
  · exact (TN I H h).2.2.1 rfl

/-- Squares of the new `∘`. -/
theorem sq (_ : Inv N R G) (H : Hyp N R G K D Ep Em) {y z} (h : G' N G K D y y z) :
    G y y z ∨ (K y y ∧ z = N) := by
  have := H.hDb
  cases h <;> grind

theorem inv_s1 (I : Inv N R G) (H : Hyp N R G K D Ep Em) :
    ∀ y z x w, G' N G K D y y z → (G' N G K D z x w ↔ T (R' N R G D Ep Em) x y w) := by
  intro y z x w h0
  rcases sq I H h0 with h | ⟨h, rfl⟩
  · have b := I.gb _ _ _ h
    constructor
    · intro h'
      cases h' with
      | old h' =>
        have b' := I.gb _ _ _ h'
        exact (Tx I H b'.2.1).2 (.inl ((I.s1 _ _ _ _ h).1 h'))
      | k h' e =>
        obtain ⟨p, h1, h2⟩ := H.h1 _ _ _ h' h
        exact (Tx I H (H.hKb _ _ h').2).2 (.inr (.inl ⟨e, p, h1, h2⟩))
      | d e h' => omega
      | b r o h1 h2 e e' =>
        have := I.s4 _ _ _ h h2
        subst this; subst e; subst e'
        exact (TN_intro I H ⟨_, h1, h2⟩).1
    · intro h'
      rcases Tx' I H h' with hx | rfl
      · rcases (Tx I H hx).1 h' with h' | ⟨e, p, h1, h2⟩ | ⟨e, p, h1, h2⟩
        · exact .old ((I.s1 _ _ _ _ h).2 h')
        · exact .k (H.h2 _ _ _ _ h1 h2 h) e
        · omega
      · obtain ⟨o, ⟨s, h1, h2⟩, h3⟩ := (TN I H h').1 b.1
        have := I.g1 _ _ _ _ h h2
        subst this
        exact .b _ _ h1 h rfl h3
  · have b := H.hKb _ _ h
    constructor
    · intro h'
      cases h' with
      | old h' => have b' := I.gb _ _ _ h'; omega
      | k h' e => have b' := H.hKb _ _ h'; omega
      | d e h' =>
        exact (Tx I H (H.hDb _ _ h').1).2 (.inl ((H.h3 _ _ _ h).1 h'))
      | b r o h1 h2 e e' => have b' := I.gb _ _ _ h2; omega
    · intro h'
      rcases Tx' I H h' with hx | rfl
      · rcases (Tx I H hx).1 h' with h' | ⟨e, p, h1, h2⟩ | ⟨e, p, h1, h2⟩
        · exact .d rfl ((H.h3 _ _ _ h).2 h')
        · exact (H.h4 _ _ _ h h1 h2).elim
        · omega
      · obtain ⟨o, ⟨s, h1, h2⟩, h3⟩ := (TN I H h').1 b.1
        exact (H.hKG _ _ _ h h2).elim

theorem inv_s2 (I : Inv N R G) (H : Hyp N R G K D Ep Em) :
    ∀ x y z w, G' N G K D x y z → (G' N G K D z x w ↔ T (R' N R G D Ep Em) x w y) := by
  intro x y z w h
  cases h with
  | old h =>
    have b := I.gb _ _ _ h
    constructor
    · intro h'
      cases h' with
      | old h' => exact (Tx I H b.1).2 (.inl ((I.s2 _ _ _ _ h).1 h'))
      | k h' e =>
        obtain ⟨p, h1, h2⟩ := H.h5 _ _ _ h' h
        exact (Tx I H b.1).2 (.inr (.inr ⟨e, p, h1, h2⟩))
      | d e h' => omega
      | b r o h1 h2 e e' => omega
    · intro h'
      rcases (Tx I H b.1).1 h' with h' | ⟨e, p, h1, h2⟩ | ⟨e, p, h1, h2⟩
      · exact .old ((I.s2 _ _ _ _ h).2 h')
      · omega
      · exact .k (H.h6 _ _ _ _ h1 h2 h) e
  | k h e =>
    subst e
    have b := H.hKb _ _ h
    constructor
    · intro h'
      cases h' with
      | old h' => have b' := I.gb _ _ _ h'; omega
      | k h' e => have b' := H.hKb _ _ h'; omega
      | d e h' => exact (Tx I H b.1).2 (.inl ((H.h7 _ _ _ h).1 h'))
      | b r o h1 h2 e e' => have b' := I.gb _ _ _ h2; omega
    · intro h'
      rcases (Tx I H b.1).1 h' with h' | ⟨e, p, h1, h2⟩ | ⟨e, p, h1, h2⟩
      · exact .d rfl ((H.h7 _ _ _ h).2 h')
      · omega
      · exact (H.h8 _ _ _ h h1 h2).elim
  | d e h =>
    subst e
    have b := H.hDb _ _ h
    constructor
    · intro h'
      cases h' with
      | old h' => have b' := I.gb _ _ _ h'; omega
      | k h' e => have b' := H.hKb _ _ h'; omega
      | d e h' => omega
      | b r o h1 h2 e e' =>
        have := H.hD2 _ _ _ h h1
        subst this; subst e'
        exact (TN_intro I H ⟨_, h1, h2⟩).2
    · intro h'
      obtain ⟨r, ⟨s, h1, h2⟩, h3⟩ := (TN I H h').2.1 b.1
      have := H.hD1 _ _ _ h h1
      subst this
      exact .b _ _ h1 h2 rfl h3
  | b r o h1 h2 e e' =>
    subst e; subst e'
    have b := I.gb _ _ _ h2
    have b1 := H.hDb _ _ h1
    constructor
    · intro h'
      cases h' with
      | old h' => have b' := I.gb _ _ _ h'; omega
      | k h' e => have b' := H.hKb _ _ h'; omega
      | d e h' => omega
      | b r o h1 h2 e e' => omega
    · intro h'
      rcases (Tx I H b.2.2).1 h' with h' | ⟨e, p, h3, h4⟩ | ⟨e, p, h3, h4⟩
      · have := Tb I h'; omega
      · exact (H.h9 _ _ _ h1 h3).elim
      · have := I.rb _ _ _ h4; omega

theorem inv_s3 (I : Inv N R G) (H : Hyp N R G K D Ep Em) :
    ∀ u z x y, G' N G K D u u z → G' N G K D x y z →
      ∃ b, T (R' N R G D Ep Em) x u b ∧ T (R' N R G D Ep Em) x b y := by
  intro u z x y h0 h'
  rcases sq I H h0 with h | ⟨h, rfl⟩
  · have b := I.gb _ _ _ h
    cases h' with
    | old h' =>
      obtain ⟨b, h1, h2⟩ := I.s3 _ _ _ _ h h'
      have bx := (I.gb _ _ _ h').1
      exact ⟨b, (Tx I H bx).2 (.inl h1), (Tx I H bx).2 (.inl h2)⟩
    | k h' e => omega
    | d e h' => subst e; exact ⟨_, TN_intro I H ⟨_, h', h⟩⟩
    | b r o h1 h2 e e' => omega
  · cases h' with
    | old h' => have := I.gb _ _ _ h'; omega
    | k h' e =>
      obtain ⟨rfl, rfl⟩ := H.hK _ _ _ _ h h'
      obtain ⟨b, h1, h2⟩ := H.h10 _ h
      have bx := (H.hKb _ _ h).1
      exact ⟨b, (Tx I H bx).2 (.inl h1), (Tx I H bx).2 (.inl h2)⟩
    | d e h' => have := H.hDb _ _ h'; omega
    | b r o h1 h2 e e' => omega

end Proofs
end P1681129511

namespace P1681129511

theorem inv_ext {N : Nat} {R G : Nat → Nat → Nat → Prop} {K D Ep Em : Nat → Nat → Prop}
    (I : Inv N R G) (H : Hyp N R G K D Ep Em) : Inv (4*N+7) (R' N R G D Ep Em) (G' N G K D) where
  rb := inv_rb I H
  gb := inv_gb I H
  r1 := inv_r1 I H
  r2 := inv_r2 I H
  act := inv_act I H
  g1 := inv_g1 I H
  g2 := inv_g2 I H
  tc := inv_tc I H
  s1 := inv_s1 I H
  s2 := inv_s2 I H
  s3 := inv_s3 I H
  s4 := inv_s4 I H
  s5 := inv_s5 I H
  s6 := inv_s6 I H

structure St where
  N : Nat
  R : Nat → Nat → Nat → Prop
  G : Nat → Nat → Nat → Prop
  inv : Inv N R G

/-- `S'` extends `S`. -/
structure Le (S S' : St) : Prop where
  n : S.N ≤ S'.N
  r : ∀ x y v, S.R x y v → S'.R x y v
  g : ∀ x y v, S.G x y v → S'.G x y v

theorem Le.refl (S : St) : Le S S := ⟨Nat.le_refl _, fun _ _ _ h => h, fun _ _ _ h => h⟩
theorem Le.trans {S S' S'' : St} (h : Le S S') (h' : Le S' S'') : Le S S'' :=
  ⟨Nat.le_trans h.n h'.n, fun _ _ _ a => h'.r _ _ _ (h.r _ _ _ a), fun _ _ _ a => h'.g _ _ _ (h.g _ _ _ a)⟩

theorem step (S : St) {K D Ep Em : Nat → Nat → Prop} (H : Hyp S.N S.R S.G K D Ep Em) :
    ∃ S', Le S S' ∧ (∀ z x, K z x → ∃ w, S'.G z x w) ∧ (∀ x y, Ep x y → ∃ v, S'.R x y v) ∧
      (∀ x y, Em x y → ∃ v, S'.R x v y) :=
  ⟨⟨4*S.N+7, _, _, inv_ext S.inv H⟩, ⟨by simp only; omega, fun _ _ _ h => .old h, fun _ _ _ h => .old h⟩,
    fun _ _ h => ⟨_, .k h rfl⟩, fun _ _ h => ⟨_, .ep h rfl⟩, fun _ _ h => ⟨_, .em h rfl⟩⟩

theorem raise (S : St) (M : Nat) : ∃ S', Le S S' ∧ M ≤ S'.N := by
  refine ⟨⟨S.N + M, S.R, S.G, ?_⟩, ⟨by simp only; omega, fun _ _ _ h => h, fun _ _ _ h => h⟩, by simp only; omega⟩
  have I := S.inv
  exact { I with
    rb := fun x y v h => by have := I.rb _ _ _ h; omega
    gb := fun x y v h => by have := I.gb _ _ _ h; omega }

/-- The 4-cycle through `x` in the translation by `x`, with three fresh elements. -/
inductive Ra (N x₀ : Nat) (R : Nat → Nat → Nat → Prop) (x y v : Nat) : Prop where
  | old : R x y v → Ra N x₀ R x y v
  | c0 : x = x₀ → y = x₀ → v = N → Ra N x₀ R x y v
  | c1 : x = x₀ → y = N → v = N + 1 → Ra N x₀ R x y v
  | c2 : x = x₀ → y = N + 1 → v = N + 2 → Ra N x₀ R x y v
  | c3 : x = x₀ → y = N + 2 → v = x₀ → Ra N x₀ R x y v

theorem Ta {N x₀ : Nat} {R G : Nat → Nat → Nat → Prop} (I : Inv N R G) (hx : x₀ < N) (h₀ : ∀ p q, ¬ R x₀ p q)
    {x y w : Nat} : T (Ra N x₀ R) x y w ↔ T R x y w ∨ (x = x₀ ∧ ((y = x₀ ∧ w = N + 1) ∨ (y = N ∧ w = N + 2) ∨
      (y = N + 1 ∧ w = x₀) ∨ (y = N + 2 ∧ w = N))) := by
  have rb := I.rb
  constructor
  · rintro ⟨m, h1, h2⟩
    cases h1 <;> cases h2 <;> first | omega | grind [T]
  · rintro (⟨m, h1, h2⟩ | ⟨rfl, ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩⟩)
    · exact ⟨m, .old h1, .old h2⟩
    · exact ⟨_, .c0 rfl rfl rfl, .c1 rfl rfl rfl⟩
    · exact ⟨_, .c1 rfl rfl rfl, .c2 rfl rfl rfl⟩
    · exact ⟨_, .c2 rfl rfl rfl, .c3 rfl rfl rfl⟩
    · exact ⟨_, .c3 rfl rfl rfl, .c0 rfl rfl rfl⟩

theorem activate (S : St) (x₀ : Nat) (hx : x₀ < S.N) : ∃ S', Le S S' ∧ ∃ p q, S'.R x₀ p q := by
  by_cases h₀ : ∃ p q, S.R x₀ p q
  · exact ⟨S, Le.refl S, h₀⟩
  have h₀ : ∀ p q, ¬ S.R x₀ p q := fun p q h => h₀ ⟨p, q, h⟩
  have I := S.inv
  have rb := I.rb
  have gb := I.gb
  have hg : ∀ z, ¬ S.G x₀ x₀ z := by
    intro z h
    obtain ⟨b, ⟨m, h1, _⟩, _⟩ := I.s3 _ _ _ _ h h
    exact h₀ _ _ h1
  have tb : ∀ x y w, T S.R x y w → x < S.N ∧ y < S.N ∧ w < S.N := fun x y w h => Tb I h
  refine ⟨⟨S.N + 3, Ra S.N x₀ S.R, S.G, ?_⟩, ⟨by simp only; omega, fun _ _ _ h => .old h, fun _ _ _ h => h⟩,
    _, _, .c0 rfl rfl rfl⟩
  constructor
  case rb => intro x y v h; cases h <;> grind
  case gb => intro x y v h; have := I.gb _ _ _ h; omega
  case r1 => intro x y v v' h h'; have := I.r1; cases h <;> cases h' <;> first | omega | grind
  case r2 => intro x y v v' h h'; have := I.r2; cases h <;> cases h' <;> first | omega | grind
  case act =>
    intro x y v h
    by_cases e : x = x₀
    · subst e
      exact ⟨_, _, _, .c0 rfl rfl rfl, .c1 rfl rfl rfl, .c2 rfl rfl rfl, .c3 rfl rfl rfl⟩
    · cases h with
      | old h =>
        obtain ⟨a, b, c, h1, h2, h3, h4⟩ := I.act _ _ _ h
        exact ⟨a, b, c, .old h1, .old h2, .old h3, .old h4⟩
      | c0 | c1 | c2 | c3 => exact (e ‹_›).elim
  case g1 => exact I.g1
  case g2 => exact I.g2
  case tc =>
    intro x x' y w h h'
    rw [Ta I hx h₀] at h h'
    have := I.tc x x' y w
    rcases h with h | h <;> rcases h' with h' | h'
    · exact this h h'
    · have := tb _ _ _ h; omega
    · have := tb _ _ _ h'; omega
    · omega
  case s1 =>
    intro y z x w h
    rw [Ta I hx h₀, I.s1 _ _ _ _ h]
    have := gb _ _ _ h
    constructor
    · exact .inl
    · rintro (h' | ⟨-, ⟨rfl, -⟩ | h' | h' | h'⟩)
      · exact h'
      · exact (hg _ h).elim
      all_goals omega
  case s2 =>
    intro x y z w h
    rw [Ta I hx h₀, I.s2 _ _ _ _ h]
    have := gb _ _ _ h
    constructor
    · exact .inl
    · rintro (h' | ⟨rfl, h' | h' | ⟨-, rfl⟩ | h'⟩)
      · exact h'
      · omega
      · omega
      · exact (hg _ h).elim
      · omega
  case s3 =>
    intro u z x y h h'
    obtain ⟨b, h1, h2⟩ := I.s3 _ _ _ _ h h'
    exact ⟨b, (Ta I hx h₀).2 (.inl h1), (Ta I hx h₀).2 (.inl h2)⟩
  case s4 => exact I.s4
  case s5 => exact I.s5
  case s6 =>
    intro x y h
    rw [Ta I hx h₀] at h
    rcases h with h | h
    · exact I.s6 _ _ h
    · omega

/-- An active `u` has `u ∘ u`-ready data: two double steps from `u` to `u`. -/
theorem two {N : Nat} {R G : Nat → Nat → Nat → Prop} (I : Inv N R G) {u : Nat} (h : ∃ p q, R u p q) :
    ∃ b, T R u u b ∧ T R u b u := by
  obtain ⟨p, q, h⟩ := h
  obtain ⟨a, b, c, h1, h2, h3, h4⟩ := I.act _ _ _ h
  exact ⟨b, ⟨a, h1, h2⟩, ⟨c, h3, h4⟩⟩

theorem T1 {N : Nat} {R G : Nat → Nat → Nat → Prop} (I : Inv N R G) {x y w w'} (h : T R x y w) (h' : T R x y w') :
    w = w' := by
  obtain ⟨m, h1, h2⟩ := h
  obtain ⟨m', h1', h2'⟩ := h'
  have := I.r1 _ _ _ _ h1 h1'
  subst this
  exact I.r1 _ _ _ _ h2 h2'

theorem T2 {N : Nat} {R G : Nat → Nat → Nat → Prop} (I : Inv N R G) {x y y' w} (h : T R x y w) (h' : T R x y' w) :
    y = y' := by
  obtain ⟨m, h1, h2⟩ := h
  obtain ⟨m', h1', h2'⟩ := h'
  have := I.r2 _ _ _ _ h2 h2'
  subst this
  exact I.r2 _ _ _ _ h1 h1'

/-- The requirements for a product `z ∘ x := N` with `z ≠ x`, with new entries of `·` described by `Ep`, `Em`. -/
theorem hypI {N : Nat} {R G : Nat → Nat → Nat → Prop} {Ep Em : Nat → Nat → Prop} (I : Inv N R G) {z x : Nat}
    (hz : z < N) (hx : x < N) (hzx : z ≠ x) (hn : ∀ w, ¬ G z x w)
    (hEpx : ∀ a b, Ep a b → a = x)
    (hEp : ∀ x y, Ep x y → x < N ∧ y < N ∧ (∀ v, ¬ R x y v) ∧ (∃ p q, R x p q))
    (hEm : ∀ x y, Em x y → x < N ∧ y < N ∧ (∀ u, ¬ R x u y) ∧ (∃ p q, R x p q))
    (hEp1 : ∀ x y x' y', Ep x y → Ep x' y' → x = x' ∧ y = y')
    (hEm1 : ∀ x y x' y', Em x y → Em x' y' → x = x' ∧ y = y')
    (hEpm : ∀ x y x' y', Ep x y → Em x' y' → False)
    (h1 : ∀ y, G y y z → ∃ p, Ep x p ∧ R x y p)
    (h2 : ∀ a p y c, Ep a p → R a y p → G y y c → c = z ∧ a = x)
    (h5 : ∀ y, G x y z → ∃ p, Em x p ∧ R x p y)
    (h6 : ∀ a p y c, Em a p → R a p y → G a y c → c = z ∧ a = x)
    (h8 : ∀ p, Em z p → ¬ R z p x) :
    Hyp N R G (fun a b => a = z ∧ b = x) (fun o w => o = z ∧ T R z w x) Ep Em where
  hK := by rintro _ _ _ _ ⟨rfl, rfl⟩ ⟨rfl, rfl⟩; exact ⟨rfl, rfl⟩
  hKb := by rintro _ _ ⟨rfl, rfl⟩; exact ⟨hz, hx⟩
  hKG := by rintro _ _ w ⟨rfl, rfl⟩; exact hn w
  hD1 := by rintro _ _ _ ⟨rfl, h⟩ ⟨-, h'⟩; exact T2 I h h'
  hD2 := by rintro _ _ _ ⟨rfl, h⟩ ⟨rfl, h'⟩; rfl
  hDb := by rintro _ _ ⟨rfl, h⟩; exact ⟨hz, (Tb I h).2.1⟩
  hEp := hEp
  hEm := hEm
  hEp1 := hEp1
  hEm1 := hEm1
  hEpm := hEpm
  h1 := by rintro _ _ y ⟨rfl, rfl⟩ h; exact h1 y h
  h2 := by intro a p y c h h' h''; exact h2 a p y c h h' h''
  h3 := by rintro u _ _ ⟨e, e'⟩; exact (hzx (e.symm.trans e')).elim
  h4 := by rintro u _ _ ⟨e, e'⟩; exact (hzx (e.symm.trans e')).elim
  h5 := by rintro _ _ y ⟨rfl, rfl⟩ h; exact h5 y h
  h6 := by intro a p y c h h' h''; exact h6 a p y c h h' h''
  h7 := by rintro _ _ w ⟨rfl, rfl⟩; exact ⟨fun h => h.2, fun h => ⟨rfl, h⟩⟩
  h8 := by rintro _ _ p ⟨rfl, rfl⟩; exact h8 p
  h9 := by
    rintro _ w p ⟨rfl, h⟩ h'
    have := hEpx _ _ h'
    subst this
    exact I.s6 _ _ h
  h10 := by rintro u ⟨e, e'⟩; exact (hzx (e.symm.trans e')).elim

/-- The requirements for a square `u ∘ u := N`. -/
theorem hypII {N : Nat} {R G : Nat → Nat → Nat → Prop} {Ep : Nat → Nat → Prop} (I : Inv N R G) {u : Nat}
    (hu : u < N) (hn : ∀ w, ¬ G u u w) (ha : ∃ p q, R u p q)
    (hEpx : ∀ a b, Ep a b → a = u)
    (hEp : ∀ x y, Ep x y → x < N ∧ y < N ∧ (∀ v, ¬ R x y v) ∧ (∃ p q, R x p q))
    (hEp1 : ∀ x y x' y', Ep x y → Ep x' y' → x = x' ∧ y = y')
    (h1 : ∀ y, G y y u → ∃ p, Ep u p ∧ R u y p)
    (h2 : ∀ a p y c, Ep a p → R a y p → G y y c → c = u ∧ a = u)
    (h4 : ∀ a p, Ep a p → ¬ R a u p) :
    Hyp N R G (fun a b => a = u ∧ b = u) (fun o w => T R o u w) Ep (fun _ _ => False) where
  hK := by rintro _ _ _ _ ⟨rfl, rfl⟩ ⟨rfl, rfl⟩; exact ⟨rfl, rfl⟩
  hKb := by rintro _ _ ⟨rfl, rfl⟩; exact ⟨hu, hu⟩
  hKG := by rintro _ _ w ⟨rfl, rfl⟩; exact hn w
  hD1 := by intro _ _ _ h h'; exact T1 I h h'
  hD2 := by intro _ _ _ h h'; exact I.tc _ _ _ _ h h'
  hDb := by intro _ _ h; exact ⟨(Tb I h).1, (Tb I h).2.2⟩
  hEp := hEp
  hEm := by intro _ _ h; exact h.elim
  hEp1 := hEp1
  hEm1 := by intro _ _ _ _ h; exact h.elim
  hEpm := by intro _ _ _ _ _ h; exact h
  h1 := by rintro _ _ y ⟨rfl, rfl⟩ h; exact h1 y h
  h2 := by intro a p y c h h' h''; exact h2 a p y c h h' h''
  h3 := by rintro _ x w ⟨rfl, -⟩; exact Iff.rfl
  h4 := by rintro _ x p ⟨rfl, -⟩ h; exact h4 x p h
  h5 := by rintro _ _ y ⟨rfl, rfl⟩ h; exact (I.s5 _ _ h).elim
  h6 := by intro _ _ _ _ h; exact h.elim
  h7 := by
    rintro _ _ w ⟨rfl, rfl⟩
    obtain ⟨b, h1, h2⟩ := two I ha
    constructor
    · intro h; exact T1 I h1 h ▸ h2
    · intro h; exact T2 I h2 h ▸ h1
  h8 := by intro _ _ _ _ h; exact h.elim
  h9 := by
    intro o w p h h'
    have := hEpx _ _ h'
    subst this
    exact I.s6 _ _ h
  h10 := by rintro _ ⟨rfl, -⟩; exact two I ha

/-- The requirements for a new entry of `·` that forces no product. -/
theorem hypIII {N : Nat} {R G : Nat → Nat → Nat → Prop} {Ep Em : Nat → Nat → Prop}
    (hEp : ∀ x y, Ep x y → x < N ∧ y < N ∧ (∀ v, ¬ R x y v) ∧ (∃ p q, R x p q))
    (hEm : ∀ x y, Em x y → x < N ∧ y < N ∧ (∀ u, ¬ R x u y) ∧ (∃ p q, R x p q))
    (hEp1 : ∀ x y x' y', Ep x y → Ep x' y' → x = x' ∧ y = y')
    (hEm1 : ∀ x y x' y', Em x y → Em x' y' → x = x' ∧ y = y')
    (hEpm : ∀ x y x' y', Ep x y → Em x' y' → False)
    (h2 : ∀ a p y c, Ep a p → R a y p → ¬ G y y c)
    (h6 : ∀ a p y c, Em a p → R a p y → ¬ G a y c) :
    Hyp N R G (fun _ _ => False) (fun _ _ => False) Ep Em where
  hK := by intro _ _ _ _ h; exact h.elim
  hKb := by intro _ _ h; exact h.elim
  hKG := by intro _ _ _ h; exact h.elim
  hD1 := by intro _ _ _ h; exact h.elim
  hD2 := by intro _ _ _ h; exact h.elim
  hDb := by intro _ _ h; exact h.elim
  hEp := hEp
  hEm := hEm
  hEp1 := hEp1
  hEm1 := hEm1
  hEpm := hEpm
  h1 := by intro _ _ _ h; exact h.elim
  h2 := by intro a p y c h h' h''; exact h2 a p y c h h' h''
  h3 := by intro _ _ _ h; exact h.elim
  h4 := by intro _ _ _ h; exact h.elim
  h5 := by intro _ _ _ h; exact h.elim
  h6 := by intro a p y c h h' h''; exact h6 a p y c h h' h''
  h7 := by intro _ _ _ h; exact h.elim
  h8 := by intro _ _ _ h; exact h.elim
  h9 := by intro _ _ _ h; exact h.elim
  h10 := by intro _ h; exact h.elim

/-- `x · y` can be defined. -/
theorem defR (S : St) (x y : Nat) (hx : x < S.N) (hy : y < S.N) : ∃ S', Le S S' ∧ ∃ v, S'.R x y v := by
  obtain ⟨S₁, l₁, ha⟩ := activate S x hx
  have hx := Nat.lt_of_lt_of_le hx l₁.n
  have hy := Nat.lt_of_lt_of_le hy l₁.n
  have I := S₁.inv
  by_cases hv : ∃ v, S₁.R x y v
  · exact ⟨S₁, l₁, hv⟩
  have hv : ∀ v, ¬ S₁.R x y v := fun v h => hv ⟨v, h⟩
  suffices ∃ K D Em, Hyp S₁.N S₁.R S₁.G K D (fun a b => a = x ∧ b = y) Em by
    obtain ⟨K, D, Em, H⟩ := this
    obtain ⟨S₂, l₂, -, h, -⟩ := step S₁ H
    exact ⟨S₂, l₁.trans l₂, h _ _ ⟨rfl, rfl⟩⟩
  have e1 : ∀ a b, (a = x ∧ b = y) → a < S₁.N ∧ b < S₁.N ∧ (∀ v, ¬ S₁.R a b v) ∧ (∃ p q, S₁.R a p q) := by
    rintro _ _ ⟨rfl, rfl⟩; exact ⟨hx, hy, hv, ha⟩
  have e2 : ∀ a b a' b', (a = x ∧ b = y) → (a' = x ∧ b' = y) → a = a' ∧ b = b' := by
    rintro _ _ _ _ ⟨rfl, rfl⟩ ⟨rfl, rfl⟩; exact ⟨rfl, rfl⟩
  by_cases hs : ∃ y' z, S₁.R x y' y ∧ S₁.G y' y' z
  · obtain ⟨y', z, h1, h2⟩ := hs
    have hn : ∀ w, ¬ S₁.G z x w := by
      intro w h
      obtain ⟨m, h3, h4⟩ := (I.s1 _ _ _ _ h2).1 h
      have := I.r1 _ _ _ _ h1 h3
      subst this
      exact hv _ h4
    by_cases hzx : z = x
    · subst hzx
      refine ⟨_, _, _, hypII I hx hn ha (fun a b h => h.1) e1 e2 ?_ ?_ ?_⟩
      · intro a h
        have := I.s4 _ _ _ h h2
        subst this
        exact ⟨y, ⟨rfl, rfl⟩, h1⟩
      · rintro _ _ a c ⟨rfl, rfl⟩ h3 h4
        have := I.r2 _ _ _ _ h1 h3
        subst this
        exact ⟨I.g1 _ _ _ _ h4 h2, rfl⟩
      · rintro _ _ ⟨rfl, rfl⟩ h3
        have := I.r2 _ _ _ _ h1 h3
        subst this
        exact I.s5 _ _ h2
    · refine ⟨_, _, fun _ _ => False, hypI I (I.gb _ _ _ h2).2.2 hx hzx hn (fun a b h => h.1) e1 (fun _ _ h => h.elim) e2
        (fun _ _ _ _ h => h.elim) (fun _ _ _ _ _ h => h) ?_ ?_ ?_ (fun _ _ _ _ h => h.elim) (fun _ h => h.elim)⟩
      · intro a h
        have := I.s4 _ _ _ h h2
        subst this
        exact ⟨y, ⟨rfl, rfl⟩, h1⟩
      · rintro _ _ a c ⟨rfl, rfl⟩ h3 h4
        have := I.r2 _ _ _ _ h1 h3
        subst this
        exact ⟨I.g1 _ _ _ _ h4 h2, rfl⟩
      · intro a h
        obtain ⟨b, ⟨m, h3, h4⟩, -⟩ := I.s3 _ _ _ _ h2 h
        have := I.r1 _ _ _ _ h1 h3
        subst this
        exact (hv _ h4).elim
  · exact ⟨_, _, fun _ _ => False, hypIII e1 (fun _ _ h => h.elim) e2 (fun _ _ _ _ h => h.elim)
      (fun _ _ _ _ _ h => h) (by rintro _ _ a c ⟨rfl, rfl⟩ h3 h4; exact hs ⟨_, _, h3, h4⟩)
      (fun _ _ _ _ h => h.elim)⟩

/-- The equation `x · u = v` can be solved. -/
theorem defL (S : St) (x v : Nat) (hx : x < S.N) (hy : v < S.N) : ∃ S', Le S S' ∧ ∃ u, S'.R x u v := by
  obtain ⟨S₁, l₁, ha⟩ := activate S x hx
  have hx := Nat.lt_of_lt_of_le hx l₁.n
  have hy := Nat.lt_of_lt_of_le hy l₁.n
  have I := S₁.inv
  by_cases hv : ∃ u, S₁.R x u v
  · exact ⟨S₁, l₁, hv⟩
  have hv : ∀ u, ¬ S₁.R x u v := fun v h => hv ⟨v, h⟩
  suffices ∃ K D Ep, Hyp S₁.N S₁.R S₁.G K D Ep (fun a b => a = x ∧ b = v) by
    obtain ⟨K, D, Em, H⟩ := this
    obtain ⟨S₂, l₂, -, -, h⟩ := step S₁ H
    exact ⟨S₂, l₁.trans l₂, h _ _ ⟨rfl, rfl⟩⟩
  have e1 : ∀ a b, (a = x ∧ b = v) → a < S₁.N ∧ b < S₁.N ∧ (∀ u, ¬ S₁.R a u b) ∧ (∃ p q, S₁.R a p q) := by
    rintro _ _ ⟨rfl, rfl⟩; exact ⟨hx, hy, hv, ha⟩
  have e2 : ∀ a b a' b', (a = x ∧ b = v) → (a' = x ∧ b' = v) → a = a' ∧ b = b' := by
    rintro _ _ _ _ ⟨rfl, rfl⟩ ⟨rfl, rfl⟩; exact ⟨rfl, rfl⟩
  by_cases hs : ∃ w z, S₁.R x v w ∧ S₁.G x w z
  · obtain ⟨w, z, h1, h2⟩ := hs
    have hn : ∀ w, ¬ S₁.G z x w := by
      intro a h
      obtain ⟨m, h3, h4⟩ := (I.s2 _ _ _ _ h2).1 h
      have := I.r2 _ _ _ _ h1 h4
      subst this
      exact hv _ h3
    have hzx : z ≠ x := by
      rintro rfl
      exact I.s5 _ _ h2
    refine ⟨_, _, fun _ _ => False, hypI I (I.gb _ _ _ h2).2.2 hx hzx hn (fun _ _ h => h.elim) (fun _ _ h => h.elim) e1
      (fun _ _ _ _ h => h.elim) e2 (fun _ _ _ _ h => h.elim) ?_ (fun _ _ _ _ h => h.elim) ?_ ?_ ?_⟩
    · intro a h
      obtain ⟨b, -, ⟨m, h3, h4⟩⟩ := I.s3 _ _ _ _ h h2
      have := I.r2 _ _ _ _ h1 h4
      subst this
      exact (hv _ h3).elim
    · intro a h
      have := I.g2 _ _ _ _ h h2
      subst this
      exact ⟨v, ⟨rfl, rfl⟩, h1⟩
    · rintro _ _ a c ⟨rfl, rfl⟩ h3 h4
      have := I.r1 _ _ _ _ h1 h3
      subst this
      exact ⟨I.g1 _ _ _ _ h4 h2, rfl⟩
    · rintro p ⟨e, -⟩
      exact (hzx e).elim
  · exact ⟨_, _, fun _ _ => False, hypIII (fun _ _ h => h.elim) e1 (fun _ _ _ _ h => h.elim) e2
      (fun _ _ _ _ h => h.elim) (fun _ _ _ _ h => h.elim)
      (by rintro _ _ a c ⟨rfl, rfl⟩ h3 h4; exact hs ⟨_, _, h3, h4⟩)⟩

/-- `z ∘ x` can be defined. -/
theorem defG' (S : St) (z x : Nat) (hz : z < S.N) (hx : x < S.N) (ha : ∃ p q, S.R z p q) : ∃ S', Le S S' ∧ ∃ w, S'.G z x w := by
  by_cases hs : ∃ y, S.G y y z
  · obtain ⟨y, h⟩ := hs
    obtain ⟨S₁, l₁, m, h1⟩ := defR S x y hx (S.inv.gb _ _ _ h).1
    obtain ⟨S₂, l₂, w, h2⟩ := defR S₁ x m (S₁.inv.rb _ _ _ h1).1 (S₁.inv.rb _ _ _ h1).2.2
    have l := l₁.trans l₂
    exact ⟨S₂, l, w, (S₂.inv.s1 _ _ _ _ (l.g _ _ _ h)).2 ⟨m, l₂.r _ _ _ h1, h2⟩⟩
  by_cases hs' : ∃ y, S.G x y z
  · obtain ⟨y, h⟩ := hs'
    obtain ⟨S₁, l₁, m, h1⟩ := defL S x y hx (S.inv.gb _ _ _ h).2.1
    obtain ⟨S₂, l₂, w, h2⟩ := defL S₁ x m (S₁.inv.rb _ _ _ h1).1 (S₁.inv.rb _ _ _ h1).2.1
    have l := l₁.trans l₂
    exact ⟨S₂, l, w, (S₂.inv.s2 _ _ _ _ (l.g _ _ _ h)).2 ⟨m, h2, l₂.r _ _ _ h1⟩⟩
  by_cases hv : ∃ w, S.G z x w
  · exact ⟨S, Le.refl S, hv⟩
  have hv : ∀ w, ¬ S.G z x w := fun v h => hv ⟨v, h⟩
  by_cases hzx : z = x
  · subst hzx
    have H := hypII (Ep := fun _ _ => False) S.inv hx hv ha (fun _ _ h => h.elim) (fun _ _ h => h.elim)
        (fun _ _ _ _ h => h.elim) (fun y h => (hs ⟨y, h⟩).elim) (fun _ _ _ _ h => h.elim) (fun _ _ h => h.elim)
    obtain ⟨S₂, l₂, h, -, -⟩ := step S H
    exact ⟨S₂, l₂, h _ _ ⟨rfl, rfl⟩⟩
  · have H := hypI (Ep := fun _ _ => False) (Em := fun _ _ => False) S.inv hz hx hzx hv (fun _ _ h => h.elim)
      (fun _ _ h => h.elim) (fun _ _ h => h.elim) (fun _ _ _ _ h => h.elim) (fun _ _ _ _ h => h.elim)
      (fun _ _ _ _ h => h.elim) (fun y h => (hs ⟨y, h⟩).elim) (fun _ _ _ _ h => h.elim)
      (fun y h => (hs' ⟨y, h⟩).elim) (fun _ _ _ _ h => h.elim) (fun _ h => h.elim)
    obtain ⟨S₂, l₂, h, -, -⟩ := step S H
    exact ⟨S₂, l₂, h _ _ ⟨rfl, rfl⟩⟩

theorem defG (S : St) (z x : Nat) (hz : z < S.N) (hx : x < S.N) : ∃ S', Le S S' ∧ ∃ w, S'.G z x w := by
  obtain ⟨S₁, l₁, ha⟩ := activate S z hz
  obtain ⟨S₂, l₂, h⟩ := defG' S₁ z x (Nat.lt_of_lt_of_le hz l₁.n) (Nat.lt_of_lt_of_le hx l₁.n) ha
  exact ⟨S₂, l₁.trans l₂, h⟩

end P1681129511

namespace P1681129511

/-- Everything asked about the pair `(x, y)` is defined. -/
def Done (S : St) (x y : Nat) : Prop := (∃ v, S.R x y v) ∧ (∃ w, S.G x y w)

theorem Done.mono {S S' : St} (l : Le S S') {x y} (h : Done S x y) : Done S' x y := by
  obtain ⟨⟨v, h1⟩, ⟨w, h2⟩⟩ := h
  exact ⟨⟨v, l.r _ _ _ h1⟩, ⟨w, l.g _ _ _ h2⟩⟩

theorem task (S : St) (x y : Nat) : ∃ S', Le S S' ∧ Done S' x y := by
  obtain ⟨S₀, l₀, hN⟩ := raise S (x + y + 1)
  obtain ⟨S₁, l₁, v, h1⟩ := defR S₀ x y (by omega) (by omega)
  have := l₁.n
  obtain ⟨S₂, l₂, w, h2⟩ := defG S₁ x y (by omega) (by omega)
  exact ⟨S₂, (l₀.trans l₁).trans l₂, ⟨v, l₂.r _ _ _ h1⟩, ⟨w, h2⟩⟩

theorem tasks (L : List (Nat × Nat)) (S : St) : ∃ S', Le S S' ∧ ∀ p ∈ L, Done S' p.1 p.2 := by
  induction L generalizing S with
  | nil => exact ⟨S, Le.refl S, fun p h => by cases h⟩
  | cons p L ih =>
    obtain ⟨S₁, l₁, h1⟩ := task S p.1 p.2
    obtain ⟨S₂, l₂, h2⟩ := ih S₁
    refine ⟨S₂, l₁.trans l₂, fun q hq => ?_⟩
    rcases List.mem_cons.1 hq with rfl | hq
    · exact h1.mono l₂
    · exact h2 q hq

theorem stage (S : St) (n : Nat) : ∃ S', Le S S' ∧ ∀ x y, x < n → y < n → Done S' x y := by
  obtain ⟨S', l, h⟩ := tasks ((List.range n).flatMap fun x => (List.range n).map fun y => (x, y)) S
  refine ⟨S', l, fun x y hx hy => h (x, y) ?_⟩
  simp only [List.mem_flatMap, List.mem_range, List.mem_map]
  exact ⟨x, hx, y, hy, rfl⟩

/-! ### The first state: `((0 · 0) · 0) · 0 = 11`, `0 · 0 = 1` -/

def L₀ : List (Nat × Nat × Nat) :=
  [(0,0,1), (0,1,3), (0,3,4), (0,4,0), (1,1,5), (1,5,6), (1,6,7), (1,7,1), (1,0,2), (2,2,8), (2,8,9), (2,9,10),
   (2,10,2), (2,0,11)]

def TL₀ : List (Nat × Nat × Nat) :=
  [(0,0,3), (0,1,4), (0,3,0), (0,4,1), (1,1,6), (1,5,7), (1,6,1), (1,7,5), (2,2,9), (2,8,10), (2,9,2), (2,10,8)]

def R₀ (x y v : Nat) : Prop := (x, y, v) ∈ L₀

theorem T₀ {x y w : Nat} (h : T R₀ x y w) : (x, y, w) ∈ TL₀ := by
  have key : ∀ p ∈ L₀, ∀ q ∈ L₀, p.1 = q.1 → p.2.2 = q.2.1 → (p.1, p.2.1, q.2.2) ∈ TL₀ := by decide
  obtain ⟨m, h1, h2⟩ := h
  exact key _ h1 _ h2 rfl rfl

def S₀ : St where
  N := 12
  R := R₀
  G := fun _ _ _ => False
  inv :=
  { rb := by
      have key : ∀ p ∈ L₀, p.1 < 12 ∧ p.2.1 < 12 ∧ p.2.2 < 12 := by decide
      exact fun x y v h => key _ h
    gb := fun _ _ _ h => h.elim
    r1 := by
      have key : ∀ p ∈ L₀, ∀ q ∈ L₀, p.1 = q.1 → p.2.1 = q.2.1 → p.2.2 = q.2.2 := by decide
      exact fun x y v v' h h' => key _ h _ h' rfl rfl
    r2 := by
      have key : ∀ p ∈ L₀, ∀ q ∈ L₀, p.1 = q.1 → p.2.2 = q.2.2 → p.2.1 = q.2.1 := by decide
      exact fun x y v v' h h' => key _ h _ h' rfl rfl
    act := by
      have key : ∀ p ∈ L₀, p.1 = 0 ∨ p.1 = 1 ∨ p.1 = 2 := by decide
      intro x y v h
      rcases key _ h with h | h | h
      · simp only at h; subst h; exact ⟨1, 3, 4, by unfold R₀; decide⟩
      · simp only at h; subst h; exact ⟨5, 6, 7, by unfold R₀; decide⟩
      · simp only at h; subst h; exact ⟨8, 9, 10, by unfold R₀; decide⟩
    g1 := fun _ _ _ _ h => h.elim
    g2 := fun _ _ _ _ h => h.elim
    tc := by
      have key : ∀ p ∈ TL₀, ∀ q ∈ TL₀, p.2.1 = q.2.1 → p.2.2 = q.2.2 → p.1 = q.1 := by decide
      exact fun x x' y w h h' => key _ (T₀ h) _ (T₀ h') rfl rfl
    s1 := fun _ _ _ _ h => h.elim
    s2 := fun _ _ _ _ h => h.elim
    s3 := fun _ _ _ _ h => h.elim
    s4 := fun _ _ _ h => h.elim
    s5 := fun _ _ h => h
    s6 := by
      have key : ∀ p ∈ TL₀, p.2.1 ≠ p.2.2 := by decide
      exact fun x y h => key _ (T₀ h) rfl }

/-! ### The limit -/

noncomputable def seq : Nat → St
  | 0 => S₀
  | n + 1 => (stage (seq n) n).choose

theorem seq_le_succ (n : Nat) : Le (seq n) (seq (n + 1)) := (stage (seq n) n).choose_spec.1

theorem seq_done (n x y : Nat) (hx : x < n) (hy : y < n) : Done (seq (n + 1)) x y :=
  (stage (seq n) n).choose_spec.2 x y hx hy

theorem seq_le {m n : Nat} (h : m ≤ n) : Le (seq m) (seq n) := by
  induction h with
  | refl => exact Le.refl _
  | step _ ih => exact ih.trans (seq_le_succ _)

theorem total (x y : Nat) : Done (seq (x + y + 2)) x y := seq_done (x + y + 1) x y (by omega) (by omega)

/-- The operation `·`. -/
noncomputable def f (x y : Nat) : Nat := (total x y).1.choose
/-- The operation `∘`. -/
noncomputable def g (x y : Nat) : Nat := (total x y).2.choose

theorem f_spec (x y n : Nat) (h : x + y + 2 ≤ n) : (seq n).R x y (f x y) :=
  (seq_le h).r _ _ _ (total x y).1.choose_spec
theorem g_spec (x y n : Nat) (h : x + y + 2 ≤ n) : (seq n).G x y (g x y) :=
  (seq_le h).g _ _ _ (total x y).2.choose_spec

theorem f_eq {x y v n : Nat} (h : (seq n).R x y v) : f x y = v :=
  (seq (n + (x + y + 2))).inv.r1 _ _ _ _ (f_spec x y _ (by omega)) ((seq_le (by omega)).r _ _ _ h)

theorem A_holds : ∀ x y : Nat, f x (f x (g (g x y) x)) = y := by
  intro x y
  have h1 := g_spec x y (x + y + g x y + 2) (by omega)
  have h2 := g_spec (g x y) x (x + y + g x y + 2) (by omega)
  obtain ⟨m, h3, h4⟩ := ((seq _).inv.s2 _ _ _ _ h1).1 h2
  rw [f_eq h3, f_eq h4]

theorem B_holds : ∀ x y : Nat, g (g x (g (g y y) x)) x = y := by
  intro x y
  have b1 : y + y + 2 ≤ x + y + y + g y y + g (g y y) x + g x (g (g y y) x) + 2 := by omega
  have b2 : g y y + x + 2 ≤ x + y + y + g y y + g (g y y) x + g x (g (g y y) x) + 2 := by omega
  have b3 : x + g (g y y) x + 2 ≤ x + y + y + g y y + g (g y y) x + g x (g (g y y) x) + 2 := by omega
  have b4 : g x (g (g y y) x) + x + 2 ≤ x + y + y + g y y + g (g y y) x + g x (g (g y y) x) + 2 := by omega
  have h1 := g_spec _ _ _ b1
  have h2 := g_spec _ _ _ b2
  have h3 := g_spec _ _ _ b3
  have h4 := g_spec _ _ _ b4
  have I := (seq (x + y + y + g y y + g (g y y) x + g x (g (g y y) x) + 2)).inv
  exact T2 I ((I.s2 _ _ _ _ h3).1 h4) ((I.s1 _ _ _ _ h1).1 h2)

theorem not_L22655 : ¬ ∀ x y : Nat, f (f (f x x) x) y = f x y := by
  intro h
  have h0 : ∀ x y v, R₀ x y v → f x y = v := fun x y v h => f_eq (n := 0) h
  have e1 : f 0 0 = 1 := h0 _ _ _ (by unfold R₀; decide)
  have e2 : f 1 0 = 2 := h0 _ _ _ (by unfold R₀; decide)
  have e3 : f 2 0 = 11 := h0 _ _ _ (by unfold R₀; decide)
  have := h 0 0
  rw [e1, e2, e3] at this
  omega

end P1681129511

#print axioms P1681129511.A_holds
#print axioms P1681129511.B_holds
#print axioms P1681129511.not_L22655



namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f x (f x (g (g x y) x))) = y
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g (g x (g (g y y) x)) x) = y
def L22655 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f (f (f x x) x) y) = (f x y)
theorem settled_22655 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L22655 f g :=
  ⟨_, _, _, @P1681129511.A_holds, @P1681129511.B_holds, @P1681129511.not_L22655⟩
#print axioms settled_22655
end CensusCheck
