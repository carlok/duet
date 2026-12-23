/-! # Austin laws with two operations

An Austin law is one identity with an infinite model whose finite models all have at most one element. For one operation
the shortest has order 5 (Kisielewicz; the Equational Theories Project found none of order 4 or less). For two
operations, `f` (·) and `g` (∘), order 3 is enough:

  L1: x·(y·(z∘z)) = y      L2: x·(y·(z∘w)) = y      L3: x·(x∘(y∘z)) = y
  L4: x·(y∘(z∘x)) = z      L5: x·(y∘(z∘w)) = z

`finite_k`: on `Fin n` the law forces all elements to be equal. `infinite_k`: it has a model with two different elements.
`hard_infinite`: an infinite model of x·((x∘y)·(z·x)) = y, the one class of order 4 that soup.trees did not settle.
`law1_iff`, `law2_iff`: L1 and L2 are laws of J. Dudek (1988, 1985) in another form. `law5_iff`: L5 with a unary operation, a law that
github.com/Math-Problem-Solving-Using-AI/eq-laws-without-small-models had in November 2026. Sources: REPORT.md, "Austin laws with two operations".
No Mathlib, no `sorry`. The census behind this is notes/austin.py. -/

namespace Duet.Austin

/-! ## Finite models -/

/-- No injective map from {0, …, n} to {0, …, n-1}. -/
theorem no_injection : ∀ (n : Nat) (g : Nat → Nat), (∀ i, i < n + 1 → g i < n) →
    (∀ i j, i < n + 1 → j < n + 1 → g i = g j → i = j) → False := by
  intro n
  induction n with
  | zero => intro g h _; exact absurd (h 0 (by omega)) (by omega)
  | succ n ih =>
    intro g h inj
    have hv := h (n + 1) (by omega)
    refine ih (fun i => if g i = n then g (n + 1) else g i) (fun i hi => ?_) (fun i j hi hj e => ?_)
    · have h1 := h i (by omega)
      have h2 : g (n + 1) = g i → n + 1 = i := inj _ _ (by omega) (by omega)
      split <;> omega
    · have h1 : g (n + 1) = g i → n + 1 = i := inj _ _ (by omega) (by omega)
      have h2 : g (n + 1) = g j → n + 1 = j := inj _ _ (by omega) (by omega)
      apply inj i j (by omega) (by omega)
      split at e <;> split at e <;> omega

/-- The pigeonhole principle: an injective map on `Fin n` is onto. -/
theorem fin_onto {n : Nat} (g : Fin n → Fin n) (inj : ∀ a b, g a = g b → a = b) (b : Fin n) : ∃ a, g a = b := by
  apply Classical.byContradiction
  intro hb
  have hb : ∀ a, g a ≠ b := fun a e => hb ⟨a, e⟩
  obtain ⟨m, rfl⟩ : ∃ m, n = m + 1 := ⟨n - 1, by have := b.2; omega⟩
  let G : Nat → Nat := fun i => if h : i < m + 1 then (g ⟨i, h⟩).1 else 0
  have hG : ∀ i (h : i < m + 1), G i = (g ⟨i, h⟩).1 := fun i h => by simp [G, h]
  refine no_injection m (fun i => if G i = m then b.1 else G i) (fun i hi => ?_) (fun i j hi hj e => ?_)
  · have h1 := (g ⟨i, hi⟩).2
    have h2 : (g ⟨i, hi⟩).1 ≠ b.1 := fun e => hb _ (Fin.ext e)
    have h3 := b.2
    rw [hG i hi]; split <;> omega
  · have h1 : (g ⟨i, hi⟩).1 ≠ b.1 := fun e => hb _ (Fin.ext e)
    have h2 : (g ⟨j, hj⟩).1 ≠ b.1 := fun e => hb _ (Fin.ext e)
    have h3 : (g ⟨i, hi⟩).1 = (g ⟨j, hj⟩).1 → i = j := fun e => congrArg Fin.val (inj _ _ (Fin.ext e))
    rw [hG i hi, hG j hj] at e
    split at e <;> split at e <;> omega

theorem onto_inj {n : Nat} (g : Fin n → Fin n) (onto : ∀ b, ∃ a, g a = b) (a b : Fin n) (e : g a = g b) : a = b := by
  let h : Fin n → Fin n := fun b => Classical.choose (onto b)
  have hh : ∀ b, g (h b) = b := fun b => Classical.choose_spec (onto b)
  have hi : ∀ a b, h a = h b → a = b := fun a b e => by rw [← hh a, ← hh b, e]
  obtain ⟨a', rfl⟩ := fin_onto h hi a
  obtain ⟨b', rfl⟩ := fin_onto h hi b
  rw [hh, hh] at e; rw [e]

variable {n : Nat} {f g : Fin n → Fin n → Fin n}

theorem finite_1 (L : ∀ x y z, f x (f y (g z z)) = y) (a b : Fin n) : a = b := by
  have inj : ∀ x s t, f x s = f x t → s = t := fun x => onto_inj (f x) (fun b => ⟨_, L x b x⟩)
  have on : ∀ t, ∃ y, f y (g a a) = t :=
    fin_onto (fun y => f y (g a a)) (fun s t e => by rw [← L a s a, ← L a t a]; exact congrArg (f a) e)
  -- f x t does not depend on x: t = f y c, and then f x t = y
  have const : ∀ x x' t, f x t = f x' t := fun x x' t => by obtain ⟨y, rfl⟩ := on t; rw [L, L]
  rw [← L a a a, ← L a b a, const a b (g a a)]

theorem finite_2 (L : ∀ x y z w, f x (f y (g z w)) = y) : ∀ a b : Fin n, a = b :=
  finite_1 (g := g) (fun x y z => L x y z z)

theorem finite_3 (L : ∀ x y z, f x (g x (g y z)) = y) (a b : Fin n) : a = b := by
  have fi : ∀ x s t, f x s = f x t → s = t := fun x => onto_inj (f x) (fun b => ⟨_, L x b x⟩)
  have on : ∀ x t, ∃ y, g x (g y x) = t := fun x =>
    fin_onto (fun y => g x (g y x)) (fun s t e => by rw [← L x s x, ← L x t x]; exact congrArg (f x) e)
  have gi : ∀ x s t, g x s = g x t → s = t := fun x => onto_inj (g x) (fun b => (on x b).elim fun y h => ⟨_, h⟩)
  have const : ∀ y z z', g y z = g y z' := fun y z z' => gi y _ _ (fi y _ _ (by rw [L, L]))
  rw [← L a a a, ← L a b a, const a (g a a) (g b a)]

theorem finite_4 (L : ∀ x y z, f x (g y (g z x)) = z) (a b : Fin n) : a = b := by
  have fi : ∀ x s t, f x s = f x t → s = t := fun x => onto_inj (f x) (fun b => ⟨_, L x x b⟩)
  have on : ∀ t, ∃ z, g z a = t :=
    fin_onto (fun z => g z a) (fun s t e => by rw [← L a a s, ← L a a t]; exact congrArg (fun u => f a (g a u)) e)
  have const : ∀ y y' t, g y t = g y' t := fun y y' t => by
    obtain ⟨z, rfl⟩ := on t; exact fi a _ _ (by rw [L, L])
  rw [← L a a a, ← L a a b, const a b a]

theorem finite_5 (L : ∀ x y z w, f x (g y (g z w)) = z) : ∀ a b : Fin n, a = b :=
  finite_4 (fun x y z => L x y z x)

/-! ## Infinite models -/

theorem infinite_2 : ∃ f g : Nat → Nat → Nat, ∀ x y z w, f x (f y (g z w)) = y :=
  ⟨fun x m => if m = 0 then 2 * x + 1 else (m - 1) / 2, fun _ _ => 0, fun x y z w => by simp⟩

theorem infinite_1 : ∃ f g : Nat → Nat → Nat, ∀ x y z, f x (f y (g z z)) = y :=
  infinite_2.elim fun f h => h.elim fun g h => ⟨f, g, fun x y z => h x y z z⟩

/-- Finite trees with one leaf and two kinds of nodes. -/
inductive T | a | h (x y : T) | p (x y : T)
deriving DecidableEq

theorem two : T.a ≠ T.h .a .a := by simp

/-- The left part of the right part. -/
def lr : T → T
  | .h _ (.h z _) => z
  | _ => .a

theorem infinite_5 : ∃ f g : T → T → T, ∀ x y z w, f x (g y (g z w)) = z := ⟨fun _ => lr, .h, fun _ _ _ _ => rfl⟩
theorem infinite_4 : ∃ f g : T → T → T, ∀ x y z, f x (g y (g z x)) = z := ⟨fun _ => lr, .h, fun _ _ _ => rfl⟩
theorem infinite_3 : ∃ f g : T → T → T, ∀ x y z, f x (g x (g y z)) = y := ⟨fun _ => lr, .h, fun _ _ _ => rfl⟩

/-! ## x·((x∘y)·(z·x)) = y -/

/-- `w` is some product `z·x`. -/
def Good (x w : T) : Prop := (∃ z, w = .p z x) ∨ (∃ z v, x = .p (.h z w) v)

open Classical in
/-- x·W is a new node, except that x·⟨x∘y, w⟩ = y when `w` is some product z·x. -/
noncomputable def mul (x W : T) : T :=
  if e : ∃ y w, W = .p (.h x y) w ∧ Good x w then Classical.choose e else .p x W

theorem mul_hit {x y w : T} (h : Good x w) : mul x (.p (.h x y) w) = y := by
  have e : ∃ y' w', T.p (.h x y) w = .p (.h x y') w' ∧ Good x w' := ⟨y, w, rfl, h⟩
  obtain ⟨w', h1, _⟩ := Classical.choose_spec e
  unfold mul; rw [dite_eq_left e]
  injection h1 with h1 _; injection h1 with _ h1; exact h1.symm

theorem mul_miss {x W : T} (h : ¬ ∃ y w, W = .p (.h x y) w ∧ Good x w) : mul x W = .p x W := by
  unfold mul; rw [dite_eq_right h]

theorem good_mul (z x : T) : Good x (mul z x) := by
  by_cases h : ∃ y w, x = .p (.h z y) w ∧ Good z w
  · obtain ⟨y, w, rfl, hw⟩ := h
    rw [mul_hit hw]; exact .inr ⟨z, w, rfl⟩
  · rw [mul_miss h]; exact .inl ⟨z, rfl⟩

theorem miss {x y p : T} (hp : Good x p) : ¬ ∃ s w, p = .p (.h (.h x y) s) w ∧ Good (.h x y) w := by
  rintro ⟨s, w, rfl, ⟨z, rfl⟩ | ⟨z, v, h⟩⟩
  · rcases hp with ⟨z', h⟩ | ⟨z', v, h⟩
    · injection h with _ h
      have := congrArg sizeOf h; simp at this; omega
    · have := congrArg sizeOf h; simp at this; omega
  · exact T.noConfusion h

theorem hard_infinite : ∃ f g : T → T → T, ∀ x y z, f x (f (g x y) (f z x)) = y :=
  ⟨mul, .h, fun x y z => by rw [mul_miss (miss (good_mul z x)), mul_hit (good_mul z x)]⟩

/-! ## Why two operations need only order 3

A law s = y with y once in s, every other argument being its own variable, is given by its path `W`: the list of letters
(operation, side of y) from the root to y. The operations are indexed by any type `I`.

`path_finite_iff`: all finite models have at most one element exactly when some operation occurs in `W` on both sides.
`first_letter`: if the first operation of `W` also occurs on the other side, ALL models have at most one element.
`one_operation`: so with a single operation such a law is never an Austin law. With two, acc' is one (L5 above). -/

section Paths
variable {I M : Type}

/-- Translation by `p`: `y·p` for the side `true`, `p·y` for `false`. -/
def act (f : I → M → M → M) (a : I × Bool) (p y : M) : M := if a.2 then f a.1 y p else f a.1 p y

def run (f : I → M → M → M) : List ((I × Bool) × M) → M → M
  | [], y => y
  | (a, p) :: w, y => act f a p (run f w y)

/-- The law with path `W`: whatever the parameters, the product of the translations is the identity. -/
def Law (f : I → M → M → M) (W : List (I × Bool)) : Prop := ∀ w, w.map Prod.fst = W → ∀ y, run f w y = y

theorem run_append (f : I → M → M → M) (u v : List ((I × Bool) × M)) (y : M) : run f (u ++ v) y = run f u (run f v y) := by
  induction u with
  | nil => rfl
  | cons a u ih => obtain ⟨a, p⟩ := a; simp [run, ih]

theorem lift (W : List (I × Bool)) (p : M) : (W.map fun a => (a, p)).map Prod.fst = W := by
  simp [Function.comp_def]

theorem cut {f : I → M → M → M} {u v : List (I × Bool)} {a : I × Bool} (L : Law f (u ++ a :: v)) (c p y : M) :
    run f (u.map fun a => (a, c)) (act f a p (run f (v.map fun a => (a, c)) y)) = y := by
  have := L ((u.map fun a => (a, c)) ++ (a, p) :: (v.map fun a => (a, c))) (by simp [Function.comp_def]) y
  rwa [run_append] at this

/-- In a finite model no translation of the path depends on its parameter, and each one is injective. -/
theorem finite_letter {n : Nat} {f : I → Fin n → Fin n → Fin n} {W : List (I × Bool)} (L : Law f W) {a : I × Bool}
    (ha : a ∈ W) : (∀ p q t, act f a p t = act f a q t) ∧ (∀ p s t, act f a p s = act f a p t → s = t) := by
  obtain ⟨u, v, rfl⟩ := List.append_of_mem ha
  have on : ∀ c t, ∃ y, run f (v.map fun a => (a, c)) y = t := fun c =>
    fin_onto _ (fun s t e => by rw [← cut L c c s, ← cut L c c t, e])
  have inj : ∀ c s t, run f (u.map fun a => (a, c)) s = run f (u.map fun a => (a, c)) t → s = t := fun c =>
    onto_inj _ (fun b => ⟨_, cut L c c b⟩)
  refine ⟨fun p q t => ?_, fun p s t e => ?_⟩
  · obtain ⟨y, rfl⟩ := on p t
    exact inj p _ _ (by rw [cut L, cut L])
  · obtain ⟨y, rfl⟩ := on p s
    obtain ⟨z, rfl⟩ := on p t
    rw [← cut L p p y, ← cut L p p z, e]

theorem path_finite {n : Nat} {f : I → Fin n → Fin n → Fin n} {W : List (I × Bool)} (L : Law f W) {i : I}
    (h1 : (i, true) ∈ W) (h2 : (i, false) ∈ W) (a b : Fin n) : a = b := by
  have c1 : ∀ p q t, f i t p = f i t q := fun p q t => by simpa [act] using (finite_letter L h1).1 p q t
  have c2 : ∀ p q t, f i p t = f i q t := fun p q t => by simpa [act] using (finite_letter L h2).1 p q t
  exact (finite_letter L h1).2 a a b (by simpa [act] using c2 a b a)

open Classical in
theorem path_finite_iff (W : List (I × Bool)) :
    (∀ (n : Nat) (f : I → Fin n → Fin n → Fin n), Law f W → ∀ a b : Fin n, a = b) ↔
      ∃ i, (i, true) ∈ W ∧ (i, false) ∈ W := by
  constructor
  · intro H
    apply Classical.byContradiction
    intro no
    have no : ∀ i, (i, true) ∈ W → (i, false) ∉ W := fun i h1 h2 => no ⟨i, h1, h2⟩
    let f : I → Fin 2 → Fin 2 → Fin 2 := fun i x y => if (i, true) ∈ W then x else y
    have key : ∀ w : List ((I × Bool) × Fin 2), (∀ a ∈ w, a.1 ∈ W) → ∀ y, run f w y = y := by
      intro w
      induction w with
      | nil => intro _ y; rfl
      | cons a w ih =>
        intro hw y
        obtain ⟨⟨i, s⟩, p⟩ := a
        have hi : (i, s) ∈ W := hw ((i, s), p) (by simp)
        have hr := ih (fun a h => hw a (by simp [h])) y
        cases s
        · have : (i, true) ∉ W := fun h => no i h hi
          simp [run, act, f, this, hr]
        · simp [run, act, f, hi, hr]
    have := H 2 f (fun w hw y => key w (fun a h => by rw [← hw]; exact List.mem_map_of_mem h) y) 0 1
    exact absurd this (by decide)
  · rintro ⟨i, h1, h2⟩ n f L a b
    exact path_finite L h1 h2 a b

theorem first_letter {f : I → M → M → M} {i : I} {s : Bool} {W : List (I × Bool)} (L : Law f ((i, s) :: W))
    (h : (i, !s) ∈ W) (a b : M) : a = b := by
  obtain ⟨u, v, rfl⟩ := List.append_of_mem h
  -- the image r of the rest of the path is undone by the first letter, whatever the parameter
  let r : M := run f ((u ++ (i, !s) :: v).map fun x => (x, a)) a
  have hr : ∀ p, act f (i, s) p r = a := fun p => by
    have := cut (u := []) L a p a
    simpa [run, r] using this
  -- so the opposite letter with parameter r forgets its argument
  have flip : ∀ t, act f (i, !s) r t = a := fun t => by
    have := hr t
    cases s <;> simpa [act] using this
  have all : ∀ y, act f (i, s) a (run f (u.map fun x => (x, a)) a) = y := fun y => by
    have := cut (u := (i, s) :: u) (v := v) (a := (i, !s)) (by simpa using L) a r y
    simpa [run, flip] using this
  rw [← all a, ← all b]

/-- One operation: if all finite models of a path law have at most one element, so do all its models. -/
theorem one_operation (W : List (Unit × Bool))
    (H : ∀ (n : Nat) (f : Unit → Fin n → Fin n → Fin n), Law f W → ∀ a b : Fin n, a = b)
    (f : Unit → M → M → M) (L : Law f W) (a b : M) : a = b := by
  obtain ⟨⟨⟩, h1, h2⟩ := (path_finite_iff W).1 H
  match W, L, h1, h2 with
  | ((), true) :: W, L, _, h2 => exact first_letter L (by simpa using h2) a b
  | ((), false) :: W, L, h1, _ => exact first_letter L (by simpa using h1) a b

end Paths

/-! ## Prior work: L1, L2 and L5 in other signatures

L1 and L2 are two laws of J. Dudek, read from right to left (m a b = b·a): (x'y)z = y with a unary operation [1988] and
(Cx)y = x with a constant C [1985]. L5 is u(x∘(y∘z)) = y with a unary operation u. Each equivalence keeps the set
and the operation shown, so it carries over the finite half and the infinite half. -/

section Prior
variable {M : Type}

/-- (Cx)y = x, C a constant. -/
def Dudek85 (m : M → M → M) : Prop := ∃ c, ∀ x y, m (m c x) y = x

/-- (x'y)z = y. -/
def Dudek88 (m : M → M → M) : Prop := ∃ u : M → M, ∀ x y z, m (m (u x) y) z = y

theorem dudek88_iff_85 [ne : Nonempty M] (m : M → M → M) : Dudek88 m ↔ Dudek85 m :=
  ⟨fun ⟨u, h⟩ => ne.elim fun a => ⟨u a, h a⟩, fun ⟨c, h⟩ => ⟨fun _ => c, fun _ => h⟩⟩

/-- L1 is Dudek's law of 1988: x' = x∘x. -/
theorem law1_iff (f : M → M → M) :
    (∃ g : M → M → M, ∀ x y z, f x (f y (g z z)) = y) ↔ Dudek88 fun a b => f b a :=
  ⟨fun ⟨g, h⟩ => ⟨fun z => g z z, fun z y x => h x y z⟩, fun ⟨u, h⟩ => ⟨fun z _ => u z, fun x y z => h z y x⟩⟩

/-- L2 is Dudek's law of 1985: C = a∘a for any a. -/
theorem law2_iff [ne : Nonempty M] (f : M → M → M) :
    (∃ g : M → M → M, ∀ x y z w, f x (f y (g z w)) = y) ↔ Dudek85 fun a b => f b a :=
  ⟨fun ⟨g, h⟩ => ne.elim fun a => ⟨g a a, fun y x => h x y a a⟩,
    fun ⟨c, h⟩ => ⟨fun _ _ => c, fun x y _ _ => h y x⟩⟩

/-- L5 is u(x∘(y∘z)) = y: u t = t·t. -/
theorem law5_iff (g : M → M → M) :
    (∃ f : M → M → M, ∀ x y z w, f x (g y (g z w)) = z) ↔ ∃ u : M → M, ∀ x y z, u (g x (g y z)) = y :=
  ⟨fun ⟨f, h⟩ => ⟨fun t => f t t, fun x y z => h _ x y z⟩, fun ⟨u, h⟩ => ⟨fun _ => u, fun _ => h⟩⟩

/-- L3 and L4 are instances of L5. -/
theorem law3_4_of_5 {f g : M → M → M} (h : ∀ x y z w, f x (g y (g z w)) = z) :
    (∀ x y z, f x (g x (g y z)) = y) ∧ (∀ x y z, f x (g y (g z x)) = z) :=
  ⟨fun x y z => h x x y z, fun x y z => h x y z x⟩

/-- Every algebra with a pairing, l(x∘y) = x and r(x∘y) = y, is a model of L5 (so of L3 and L4), with x·t = l(r(t)). -/
theorem law5_of_pairing {g : M → M → M} {l r : M → M} (hl : ∀ x y, l (g x y) = x) (hr : ∀ x y, r (g x y) = y) :
    ∀ x y z w, (fun _ t => l (r t) : M → M → M) x (g y (g z w)) = z := fun _ y z w => by simp [hl, hr]

theorem dudek88_finite {n : Nat} {m : Fin n → Fin n → Fin n} (h : Dudek88 m) (a b : Fin n) : a = b :=
  ((law1_iff fun a b => m b a).2 h).elim fun _ h => finite_1 (f := fun a b => m b a) h a b

theorem dudek85_finite {n : Nat} {m : Fin n → Fin n → Fin n} (h : Dudek85 m) (a b : Fin n) : a = b :=
  haveI : Nonempty (Fin n) := ⟨a⟩
  dudek88_finite ((dudek88_iff_85 m).2 h) a b

theorem dudek85_infinite : ∃ m : Nat → Nat → Nat, Dudek85 m :=
  infinite_2.elim fun f h => ⟨_, (law2_iff f).1 h⟩

end Prior

end Duet.Austin
