/-! Pair 1598677433: an infinite model on terms. `·` = `f`, `∘` = `g`. -/
namespace P3

inductive T where
  | z : T
  | c : T → T
  | p : T → T → T
  | h : T → T → T
deriving DecidableEq

open T

@[grind =] def size : T → Nat
  | z => 1
  | c a => size a + 1
  | p a b => size a + size b + 2
  | h a b => size a + size b + 2

theorem size_pos (a : T) : 0 < size a := by cases a <;> simp [size]
grind_pattern size_pos => size a

/-- the involution -/
@[grind] def s : T → T
  | h a b => h b a
  | x => x

@[grind =] theorem s_s (x : T) : s (s x) = x := by cases x <;> rfl
@[grind =] theorem size_s (x : T) : size (s x) = size x := by cases x <;> simp [s, size]; omega

def f (x y : T) : T :=
  if s x = x then (if y = x then x else p x y)
  else if y = x then c x else if y = c x then s x else p x y

/-- `M y u = y·(y·u)` for `u ≠ y` -/
@[grind] def M (y u : T) : T := if s y ≠ y ∧ u = c y then p y (s y) else p y (p y u)

def dec : T → Option (T × T)
  | p y r => if s y ≠ y ∧ r = s y then some (y, c y) else
    match r with
    | p y' u => if y' = y ∧ ¬ (s y ≠ y ∧ u = c y) then some (y, u) else none
    | _ => none
  | _ => none

theorem size_M (y u : T) : size y + size u + 1 ≤ size (M y u) := by grind

theorem dec_M (y u : T) : dec (M y u) = some (y, u) := by
  unfold M
  split
  · rename_i e; simp [dec, e.1, e.2]
  · rename_i e
    have h1 : p y u ≠ s y := by intro e1; have := congrArg size e1; simp [size, size_s] at this; omega
    simp only [dec, h1, and_false, ite_false]
    simp [e]

theorem dec_eq {w y u : T} (e : dec w = some (y, u)) : w = M y u := by
  cases w with
  | p a r =>
    simp only [dec] at e
    split at e
    · rename_i e1; simp at e; obtain ⟨rfl, rfl⟩ := e; simp [M, e1]
    · split at e
      · split at e
        · rename_i e1; simp at e; obtain ⟨rfl, rfl⟩ := e; simp only [M, e1]; simp
        · simp at e
      · simp at e
  | _ => simp [dec] at e

theorem M_inj {y u y' u' : T} (e : M y u = M y' u') : y = y' ∧ u = u' := by
  have h := dec_M y u
  rw [e, dec_M] at h
  simpa [eq_comm] using h

theorem f_f (y u : T) : f y (f y u) = if u = y then s y else M y u := by
  have h1 : p y u ≠ y := by intro e1; have := congrArg size e1; simp [size] at this; omega
  have h2 : s y ≠ c y := by intro e1; have := congrArg size e1; simp [size, size_s] at this
  have h3 : c y ≠ y := by intro e1; have := congrArg size e1; simp [size] at this
  by_cases hy : s y = y <;> by_cases hu : u = y <;> by_cases hc : u = c y <;> simp_all [f, M]

/-- does `w = M y u` with `u ≠ y`? -/
def dec' (w : T) : Option (T × T) := (dec w).filter fun q => q.2 ≠ q.1

theorem dec'_iff {w y u : T} : dec' w = some (y, u) ↔ w = M y u ∧ u ≠ y := by
  unfold dec'
  constructor
  · intro e
    rw [Option.filter_eq_some_iff] at e
    exact ⟨dec_eq e.1, by simpa using e.2⟩
  · rintro ⟨rfl, e⟩
    rw [Option.filter_eq_some_iff]
    exact ⟨dec_M y u, by simpa using e⟩

def g (x w : T) : T :=
  if w = z then x else if x = z then s w else if w = s x then z else
  let rest : T :=
    if s w ≠ w ∧ x = M (s w) (h (s w) (s w)) then s w else
    if s x ≠ x ∧ w = M (s x) (h (s x) (s x)) then x else h x w
  let second : T :=
    match e : dec' x with
    | some (y, u) => if g y w = u then s y else rest
    | none => rest
  match e : dec' w with
  | some (y, u) => if g y x = u then y else second
  | none => second
termination_by size x + size w
decreasing_by
  · have := size_M y u; rw [(dec'_iff.1 e).1]; omega
  · have := size_M y u; rw [(dec'_iff.1 e).1]; omega

theorem g_z (x : T) : g x z = x := by rw [g]; simp
theorem z_g (x : T) : g z x = s x := by rw [g]; by_cases e : x = z <;> simp [e, s]
theorem g_s (x : T) : g x (s x) = z := by
  by_cases e : x = z
  · rw [e, z_g]; rfl
  · have : s x ≠ z := by cases x <;> simp_all [s]
    rw [g]; simp [e, this]

/-- the first rule: `w = M y (g y x)` -/
def R (x w y : T) : Prop := g y x ≠ y ∧ w = M y (g y x)

/-- the five outcomes of `g x w` -/
inductive Out (x w : T) : T → Prop
  | r1 (y) : R x w y → Out x w y
  | r2 (y) : (∀ y, ¬ R x w y) → R w x y → Out x w (s y)
  | r3 (a) : (∀ y, ¬ R x w y) → (∀ y, ¬ R w x y) → s a ≠ a → w = s a → x = M a (h a a) → Out x w a
  | r4 (a) : (∀ y, ¬ R x w y) → (∀ y, ¬ R w x y) → s a ≠ a → x = s a → w = M a (h a a) → Out x w (s a)
  | r5 : (∀ y, ¬ R x w y) → (∀ y, ¬ R w x y) → (∀ a, s a ≠ a → w = s a → x ≠ M a (h a a)) →
      (∀ a, s a ≠ a → x = s a → w ≠ M a (h a a)) → Out x w (h x w)

theorem R_dec {x w y u : T} (e : dec' w = some (y, u)) (y' : T) : R x w y' ↔ y' = y ∧ g y x = u := by
  obtain ⟨rfl, hu⟩ := dec'_iff.1 e
  constructor
  · rintro ⟨_, e2⟩
    obtain ⟨rfl, rfl⟩ := M_inj e2
    exact ⟨rfl, rfl⟩
  · rintro ⟨rfl, rfl⟩; exact ⟨hu, rfl⟩

theorem R_none {x w : T} (e : dec' w = none) (y : T) : ¬ R x w y := by
  rintro ⟨h1, h2⟩
  have := (dec'_iff (w := w)).2 ⟨h2, h1⟩
  rw [e] at this; cases this

theorem out {x w : T} (hx : x ≠ z) (hw : w ≠ z) (hs : w ≠ s x) : Out x w (g x w) := by
  have rest (n1 : ∀ y, ¬ R x w y) (n2 : ∀ y, ¬ R w x y) :
      Out x w (if s w ≠ w ∧ x = M (s w) (h (s w) (s w)) then s w else
        if s x ≠ x ∧ w = M (s x) (h (s x) (s x)) then x else h x w) := by
    split
    · rename_i e
      exact Out.r3 (s w) n1 n2 (by rw [s_s]; exact fun e' => e.1 e'.symm) (s_s w).symm e.2
    · rename_i e0
      split
      · rename_i e
        have := Out.r4 (x := x) (w := w) (s x) n1 n2 (by rw [s_s]; exact fun e' => e.1 e'.symm) (s_s x).symm e.2
        rwa [s_s] at this
      · rename_i e1
        refine Out.r5 n1 n2 ?_ ?_
        · rintro a ha rfl rfl; exact e0 (by rw [s_s]; exact ⟨fun e => ha e.symm, rfl⟩)
        · rintro a ha rfl rfl; exact e1 (by rw [s_s]; exact ⟨fun e => ha e.symm, rfl⟩)
  have second (n1 : ∀ y, ¬ R x w y) :
      Out x w (match e : dec' x with
    | some (y, u) => if g y w = u then s y else (if s w ≠ w ∧ x = M (s w) (h (s w) (s w)) then s w else
        if s x ≠ x ∧ w = M (s x) (h (s x) (s x)) then x else h x w)
    | none => (if s w ≠ w ∧ x = M (s w) (h (s w) (s w)) then s w else
        if s x ≠ x ∧ w = M (s x) (h (s x) (s x)) then x else h x w)) := by
    split
    · rename_i y u e
      split
      · rename_i e1; exact Out.r2 y n1 ((R_dec e y).2 ⟨rfl, e1⟩)
      · rename_i e1; exact rest n1 (fun y' r => e1 ((R_dec e y').1 r).2)
    · rename_i e; exact rest n1 (R_none e)
  rw [g]
  simp only [hw, hx, hs, ite_false]
  split
  · rename_i y u e
    split
    · rename_i e1; exact Out.r1 y ((R_dec e y).2 ⟨rfl, e1⟩)
    · rename_i e1; exact second (fun y' r => e1 ((R_dec e y').1 r).2)
  · rename_i e; exact second (R_none e)


theorem s_M (y u : T) : s (M y u) = M y u := by unfold M; split <;> rfl
theorem M_ne_z (y u : T) : M y u ≠ z := by unfold M; split <;> simp
theorem M_ne_h (y u a b : T) : M y u ≠ h a b := by unfold M; split <;> simp
theorem s_z : s z = z := rfl
theorem s_h (a b : T) : s (h a b) = h b a := rfl
theorem ne_z_of_nf {y : T} (e : s y ≠ y) : y ≠ z := by rintro rfl; exact e rfl

theorem g_self {y : T} (e : s y ≠ y) : g y y = h y y := by
  have o := out (ne_z_of_nf e) (ne_z_of_nf e) (fun e' => e e'.symm)
  generalize hv : g y y = v at o
  cases o with
  | r1 b r => exact absurd (by rw [r.2, s_M]) e
  | r2 b _ r => exact absurd (by rw [r.2, s_M]) e
  | r3 a _ _ _ _ e2 => exact absurd (by rw [e2, s_M]) e
  | r4 a _ _ _ _ e2 => exact absurd (by rw [e2, s_M]) e
  | r5 => rfl

/-- going down the second rule: a small value against `M Y v` comes from a small argument of `Y` -/
theorem down {x Y v : T} (hx : x = M Y v) (hv : v ≠ Y) : ∀ n c, size c ≤ n → size c < size x →
    size (g c x) < size x →
    (∃ c', size c' ≤ size c ∧ g Y c' = v) ∧ (size Y ≤ size c ∨ g c x = Y) := by
  intro n
  induction n with
  | zero => intro c hc; have := size_pos c; omega
  | succ n ih =>
    intro c hc hcx hg
    have sM := size_M Y v
    have hz : c ≠ z := by rintro rfl; rw [z_g, size_s] at hg; omega
    have o := out hz (hx ▸ M_ne_z Y v) (by intro e; rw [e, size_s] at hcx; omega)
    generalize hw : g c x = w at o hg
    cases o with
    | r1 b r =>
      obtain ⟨rfl, e⟩ := M_inj (hx.symm.trans r.2)
      exact ⟨⟨c, Nat.le_refl _, e.symm⟩, Or.inr rfl⟩
    | r2 b _ r =>
      have sb := size_M b (g b x); rw [← r.2] at sb
      obtain ⟨⟨c', h1, h2⟩, h3⟩ := ih b (by omega) (by omega) (by omega)
      refine ⟨⟨c', by omega, h2⟩, Or.inl ?_⟩
      rcases h3 with h3 | h3
      · omega
      · rw [h3] at sb; omega
    | r3 a _ _ _ e1 e2 =>
      have := size_M w (h w w); rw [← e2] at this; rw [e1, size_s] at hcx; omega
    | r4 a _ _ ha e1 e2 =>
      obtain ⟨rfl, rfl⟩ := M_inj (hx.symm.trans e2)
      exact ⟨⟨Y, by rw [e1, size_s]; exact Nat.le_refl _, g_self ha⟩, Or.inl (by rw [e1, size_s]; exact Nat.le_refl _)⟩
    | r5 => simp only [size] at hg; omega

/-- shape of a value that is at least as large as both arguments -/
theorem big {x w v : T} (e : g x w = v) (hx : x ≠ z) (h1 : size w ≤ size v) (h2 : size x ≤ size v) (h3 : v ≠ x) :
    v = h x w ∨ v = z := by
  by_cases hw : w = z
  · rw [hw, g_z] at e; exact absurd e.symm h3
  by_cases hs : w = s x
  · rw [hs, g_s] at e; exact Or.inr e.symm
  have o := out hx hw hs
  rw [e] at o
  cases o with
  | r1 b r => have := size_M v (g v x); rw [← r.2] at this; omega
  | r2 b _ r => have := size_M b (g b w); rw [← r.2] at this; rw [size_s] at *; omega
  | r3 a _ _ _ _ e2 => have := size_M v (h v v); rw [← e2] at this; omega
  | r4 a _ _ _ e1 => exact absurd e1.symm h3
  | r5 => exact Or.inl rfl

theorem bound (x w : T) : size (g x w) ≤ size x + size w + 2 := by
  by_cases hx : x = z
  · rw [hx, z_g, size_s]; omega
  by_cases hw : w = z
  · rw [hw, g_z]; omega
  by_cases hs : w = s x
  · rw [hs, g_s]; simp only [size]; omega
  have o := out hx hw hs
  generalize g x w = v at o
  cases o with
  | r1 b r => have := size_M v (g v x); rw [← r.2] at this; omega
  | r2 b _ r => have := size_M b (g b w); rw [← r.2] at this; rw [size_s] at *; omega
  | r3 a _ _ _ _ e2 => have := size_M v (h v v); rw [← e2] at this; omega
  | r4 a _ _ _ e1 => rw [← e1]; omega
  | r5 => simp only [size]; omega

theorem no_swap {y Y : T} (h1 : g y Y = Y) (h2 : g Y y = y) (hy : y ≠ z) (hY : Y ≠ z) (ne : Y ≠ y) : False := by
  rcases Nat.le_total (size y) (size Y) with l | l
  · rcases big h1 hy (Nat.le_refl _) l ne with e | e
    · have := congrArg size e; simp only [size] at this; omega
    · exact hY e
  · rcases big h2 hY (Nat.le_refl _) l (Ne.symm ne) with e | e
    · have := congrArg size e; simp only [size] at this; omega
    · exact hy e

/-- rules 1 and 2 never meet -/
theorem once {x w y Y : T} (r : R x w y) (r' : R w x Y) (le : size x ≤ size w) : False := by
  obtain ⟨hu, ew⟩ := r
  obtain ⟨hv, ex⟩ := r'
  have b1 := size_M y (g y x)
  have b2 := size_M Y (g Y w)
  rw [← ew] at b1
  rw [← ex] at b2
  obtain ⟨⟨c', hc1, hc2⟩, hd⟩ := down ew hu _ Y (Nat.le_refl _) (by omega) (by omega)
  have hyx : size y < size x := by
    rcases hd with hd | hd
    · omega
    · rw [← hd]; omega
  have hyz : y ≠ z := by rintro rfl; rw [z_g, z_g] at hc2; have := congrArg size hc2; rw [size_s, size_s] at this; omega
  have hYz : Y ≠ z := by rintro rfl; rw [z_g, size_s] at b2; omega
  have hxz : x ≠ z := ex ▸ M_ne_z _ _
  have hwz : w ≠ z := ew ▸ M_ne_z _ _
  have o := out hyz hxz (by intro e; rw [e, size_s] at hyx; omega)
  generalize hgu : g y x = u at *
  cases o with
  | r1 b r =>
    obtain ⟨rfl, e⟩ := M_inj (ex.symm.trans r.2)
    have oY := out hYz hwz (by intro e; rw [e, size_s] at le; omega)
    have key : g Y w = y → False := by
      intro hy
      rw [hy] at oY
      cases oY with
      | r1 b r =>
        obtain ⟨_, e1⟩ := M_inj (ew.symm.trans r.2)
        exact no_swap e1.symm (e ▸ hy) hyz hYz hu
      | r2 b _ r9 =>
        have sb := size_M b (g b w); rw [← r9.2] at sb
        obtain ⟨⟨c2, h1, h2⟩, _⟩ := down ew hu _ b (Nat.le_refl _) (by omega) (by omega)
        rcases big h2 hyz (by have := size_s b; omega) (by have := size_s b; omega) hu with e1 | e1
        · exact M_ne_h _ _ _ _ (r9.2.symm.trans e1)
        · exact hYz e1
      | r3 a _ _ _ e1 e2 => have := size_M y (h y y); rw [← e2] at this; rw [e1, size_s] at le; omega
      | r4 a _ _ _ e1 e2 => exact hu e1
      | r5 => simp only [size] at hyx; omega
    rcases hd with hd | hd
    · rcases big hc2 hyz (by omega) hd hu with e1 | e1
      · generalize hvv : g Y w = vv at oY
        cases oY with
        | r1 b r =>
          obtain ⟨rfl, _⟩ := M_inj (ew.symm.trans r.2)
          exact key hvv
        | r2 b _ r => exact M_ne_h _ _ _ _ (r.2.symm.trans e1)
        | r3 a _ _ _ _ e2 => exact M_ne_h _ _ _ _ (e2.symm.trans e1)
        | r4 a _ _ _ e2 => exact hv (hvv.trans e2.symm)
        | r5 => rw [hvv] at b2; simp only [size] at b2; omega
      · exact hYz e1
    · exact key hd
  | r2 b _ r =>
    have sb := size_M b (g b x); rw [← r.2] at sb
    obtain ⟨⟨c3, h1, h2⟩, h3⟩ := down ex hv _ b (Nat.le_refl _) (by omega) (by omega)
    have hlt : size Y < size y := by
      rcases h3 with h3 | h3
      · omega
      · rw [h3] at sb; omega
    rcases hd with hd | hd
    · omega
    · rw [hd] at h2
      rcases big h2 hYz (by omega) (by omega) (by intro e; rw [e] at hlt; omega) with e1 | e1
      · exact M_ne_h _ _ _ _ (r.2.symm.trans e1)
      · exact hyz e1
  | r3 a _ _ _ e1 e2 => have := size_M u (h u u); rw [← e2] at this; rw [e1, size_s] at hyx; omega
  | r4 a _ _ _ e1 e2 => exact hu e1.symm
  | r5 => have := bound y c'; rw [hc2] at this; simp only [size] at this; omega


theorem once' {x w y Y : T} (r : R x w y) (r' : R w x Y) : False := by
  rcases Nat.le_total (size x) (size w) with l | l
  · exact once r r' l
  · exact once r' r l

theorem g_symm (x w : T) : g w x = s (g x w) := by
  by_cases hx : x = z
  · rw [hx, z_g, g_z, s_s]
  by_cases hw : w = z
  · rw [hw, z_g, g_z]
  by_cases hs : w = s x
  · have : x = s w := by rw [hs, s_s]
    have h1 := g_s w; rw [← this] at h1; rw [h1, hs, g_s]; rfl
  have o := out hx hw hs
  have o' := out hw hx (by intro e; exact hs (by rw [e, s_s]))
  generalize g x w = v at o
  generalize g w x = v' at o'
  cases o with
  | r1 b r =>
    cases o' with
    | r1 b' r' => exact (once' r r').elim
    | r2 b' _ r' => rw [(M_inj (r.2.symm.trans r'.2)).1]
    | r3 _ _ n => exact absurd r (n _)
    | r4 _ _ n => exact absurd r (n _)
    | r5 _ n => exact absurd r (n _)
  | r2 b n1 r =>
    cases o' with
    | r1 b' r' => rw [(M_inj (r.2.symm.trans r'.2)).1, s_s]
    | r2 b' n => exact absurd r (n _)
    | r3 _ n => exact absurd r (n _)
    | r4 _ n => exact absurd r (n _)
    | r5 n => exact absurd r (n _)
  | r3 a n1 n2 ha e1 e2 =>
    cases o' with
    | r1 b' r' => exact absurd r' (n2 _)
    | r2 b' _ r' => exact absurd r' (n1 _)
    | r3 b _ _ hb e3 e4 =>
      have := size_M v (h v v); rw [← e2, e3, size_s] at this
      have := size_M v' (h v' v'); rw [← e4, e1, size_s] at this; omega
    | r4 b _ _ hb e3 e4 =>
      have : v = b := by rw [← s_s v, ← e1, e3, s_s]
      rw [this]
    | r5 _ _ _ n4 => exact absurd e2 (n4 _ ha e1)
  | r4 a n1 n2 ha e1 e2 =>
    cases o' with
    | r1 b' r' => exact absurd r' (n2 _)
    | r2 b' _ r' => exact absurd r' (n1 _)
    | r3 b _ _ hb e3 e4 =>
      have : a = v' := by rw [← s_s a, ← e1, e3, s_s]
      rw [this, s_s]
    | r4 b _ _ hb e3 e4 =>
      have := size_M a (h a a); rw [← e2, e3, size_s] at this
      have := size_M b (h b b); rw [← e4, e1, size_s] at this; omega
    | r5 _ _ n3 => exact absurd e2 (n3 _ ha e1)
  | r5 n1 n2 n3 n4 =>
    cases o' with
    | r1 b' r' => exact absurd r' (n2 _)
    | r2 b' _ r' => exact absurd r' (n1 _)
    | r3 b _ _ hb e3 e4 => exact absurd e4 (n4 _ hb e3)
    | r4 b _ _ hb e3 e4 => exact absurd e4 (n3 _ hb e3)
    | r5 => rfl

/-- the key property: `x∘(y·(y·(y∘x))) = y` when `y∘x = y` -/
theorem key_eq {x y : T} (e : g y x = y) : g x (s y) = y := by
  by_cases hy : s y = y
  · rw [hy, g_symm, e, hy]
  have hyz := ne_z_of_nf hy
  by_cases hx : x = z
  · rw [hx, z_g, s_s]
  by_cases hs : x = s y
  · rw [hs, g_s] at e; exact absurd e.symm hyz
  have o := out hyz hx hs
  generalize hv : g y x = v at o
  cases o with
  | r1 b r =>
    obtain rfl : v = y := hv.symm.trans e
    have ex : x = M v (h v v) := by rw [← g_self hy]; exact r.2
    have hsy : s v ≠ z := by intro e; exact hyz (by rw [← s_s v, e]; rfl)
    have o := out hx hsy (by intro e; apply hy; have : v = x := by rw [← s_s v, e, s_s]
                             rw [this, ex, s_M])
    generalize g x (s v) = v' at o
    cases o with
    | r1 b r => exact absurd (by rw [← s_s v, r.2, s_M, s_M]) hy
    | r2 b _ r =>
      obtain ⟨rfl, e1⟩ := M_inj (ex.symm.trans r.2)
      rw [g_s] at e1; cases e1
    | r3 a _ _ _ e1 => rw [← s_s v', ← e1, s_s]
    | r4 a _ _ ha e1 e2 => exact absurd (by rw [← s_s a, ← e1, ex, s_M, s_M]) ha
    | r5 _ _ n => exact absurd ex (n _ hy rfl)
  | r2 b _ r => exact absurd (by rw [r.2, s_M]) hy
  | r3 a _ _ _ e1 e2 => exact absurd (by rw [e2, s_M]) hy
  | r4 a _ _ ha e1 e2 =>
    subst e1
    rw [s_s]
    have haz : a ≠ z := ne_z_of_nf ha
    have o := out hx haz (by intro e; apply ha; rw [e, e2, s_M, s_M])
    generalize g x a = v' at o
    cases o with
    | r1 b r => exact absurd (by rw [r.2, s_M]) ha
    | r2 b _ r => rw [(M_inj (e2.symm.trans r.2)).1]
    | r3 b _ _ _ e3 e4 =>
      obtain ⟨rfl, _⟩ := M_inj (e2.symm.trans e4)
      exact e3
    | r4 b _ _ hb e3 => exact absurd (by rw [← s_s b, ← e3, e2, s_M, s_M]) hb
    | r5 _ n =>
      refine absurd ?_ (n a)
      unfold R
      rw [g_self ha]
      exact ⟨by intro e; have := congrArg size e; simp only [size] at this; omega, e2⟩
  | r5 => have := congrArg size (hv.symm.trans e); simp only [size] at this; omega

theorem A_holds (x y : T) : g x (f y (f y (g y x))) = y := by
  rw [f_f]
  split
  · rename_i e; exact key_eq e
  · rename_i hu
    have hxz : x ≠ z := by rintro rfl; exact hu (g_z y)
    have ne : M y (g y x) ≠ s x := by
      intro e
      have ex : x = M y (g y x) := (s_s x).symm.trans ((congrArg s e.symm).trans (s_M _ _))
      have b1 := size_M y (g y x)
      rw [← ex] at b1
      have hyz : y ≠ z := by rintro rfl; rw [z_g, size_s] at b1; omega
      have o := out hyz hxz (by intro e; rw [e, size_s] at b1; omega)
      generalize hgu : g y x = u at *
      cases o with
      | r1 b r => exact hu (M_inj (ex.symm.trans r.2)).1.symm
      | r2 b _ r =>
        have sb := size_M b (g b x); rw [← r.2] at sb
        obtain ⟨_, h3⟩ := down ex hu _ b (Nat.le_refl _) (by omega) (by omega)
        rcases h3 with h3 | h3
        · omega
        · rw [h3] at sb; omega
      | r3 a _ _ _ e1 e2 => have := size_M u (h u u); rw [← e2] at this; rw [e1, size_s] at b1; omega
      | r4 a _ _ _ e1 => exact hu e1.symm
      | r5 => simp only [size] at b1; omega
    have r : R x (M y (g y x)) y := ⟨hu, rfl⟩
    have o := out hxz (M_ne_z _ _) ne
    generalize hv : g x (M y (g y x)) = v at o
    cases o with
    | r1 b r' => exact (M_inj r'.2).1.symm
    | r2 _ n => exact absurd r (n _)
    | r3 _ n => exact absurd r (n _)
    | r4 _ n => exact absurd r (n _)
    | r5 n => exact absurd r (n _)

theorem B_holds (x y t : T) : g x (g (g y t) (g t y)) = x := by
  rw [g_symm y t, g_s, g_z]

theorem not_L25897 : ¬ ∀ x : T, f x (f x (f x (f x x))) = x := by
  intro e
  exact absurd (e (h (h z z) z)) (by decide)

end P3

#print axioms P3.A_holds
#print axioms P3.B_holds
#print axioms P3.not_L25897


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g x (f y (f y (g y x)))) = y
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (g x (g (g y z) (g z y))) = x
def L25897 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (f x (f x (f x (f x x)))) = x
theorem settled_25897 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L25897 f g :=
  ⟨_, _, _, @P3.A_holds, @P3.B_holds, @P3.not_L25897⟩
#print axioms settled_25897
end CensusCheck
