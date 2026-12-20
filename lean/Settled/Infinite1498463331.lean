/-! Pair 1498463331, `·` = `f`, `∘` = `g`. Reduced words of the free algebra on one generator `one` modulo
`x∘x = 0`, `(x∘y)∘y = x` (hence `0∘y = y`). There `x∘y` determines `y`, and `f x (g x y) = g y 0`. -/
namespace Pair1498463331

inductive Tree where
  | zero : Tree
  | one : Tree
  | node : Tree → Tree → Tree
deriving DecidableEq

open Tree

def size : Tree → Nat
  | zero => 1
  | one => 1
  | node a b => size a + size b + 1

/-- Reduced words. -/
def nf : Tree → Prop
  | zero => True
  | one => True
  | node a b => nf a ∧ nf b ∧ a ≠ b ∧ a ≠ zero ∧ ∀ c, a ≠ node c b

def gr (x y : Tree) : Tree :=
  if x = y then zero else if x = zero then y else
    match x with
    | node z w => if w = y then z else node (node z w) y
    | _ => node x y

theorem ne_node_left (a b : Tree) : a ≠ node a b := fun e => by
  have := congrArg size e; simp only [size] at this; omega

theorem ne_node_right (a b : Tree) : b ≠ node a b := fun e => by
  have := congrArg size e; simp only [size] at this; omega

/-- The four possible values of `x∘y`. -/
theorem gr_cases (x y : Tree) :
    (x = y ∧ gr x y = zero) ∨ (x ≠ y ∧ x = zero ∧ gr x y = y) ∨
    (x ≠ y ∧ x ≠ zero ∧ ∃ z, x = node z y ∧ gr x y = z) ∨
    (x ≠ y ∧ x ≠ zero ∧ (∀ c, x ≠ node c y) ∧ gr x y = node x y) := by
  by_cases h : x = y
  · exact Or.inl ⟨h, by simp [gr, h]⟩
  by_cases h0 : x = zero
  · exact Or.inr (Or.inl ⟨h, h0, by simp [gr, h0]⟩)
  cases x with
  | zero => exact absurd rfl h0
  | one => exact Or.inr (Or.inr (Or.inr ⟨h, h0, by simp, by simp [gr, h]⟩))
  | node z w =>
    by_cases hw : w = y
    · subst hw
      exact Or.inr (Or.inr (Or.inl ⟨h, h0, z, rfl, by simp [gr, h]⟩))
    · exact Or.inr (Or.inr (Or.inr ⟨h, h0, fun c e => hw (by injection e), by simp [gr, h, hw]⟩))

theorem gr_self (x : Tree) : gr x x = zero := by simp [gr]
theorem gr_zero (y : Tree) : gr zero y = y := by
  by_cases h : zero = y
  · simp [gr, h]
  · simp [gr, h]

theorem gr_nf {x y : Tree} (hx : nf x) (hy : nf y) : nf (gr x y) := by
  rcases gr_cases x y with ⟨_, e⟩ | ⟨_, _, e⟩ | ⟨_, _, z, rfl, e⟩ | ⟨h, h0, hc, e⟩ <;> rw [e]
  · trivial
  · exact hy
  · exact hx.1
  · exact ⟨hx, hy, h, h0, hc⟩

theorem gr_pop (z y : Tree) : gr (node z y) y = z := by
  have h : node z y ≠ y := fun e => ne_node_right z y e.symm
  simp [gr, h]

theorem gr_gr {x y : Tree} (hx : nf x) : gr (gr x y) y = x := by
  rcases gr_cases x y with ⟨h, e⟩ | ⟨_, h0, e⟩ | ⟨_, _, z, rfl, e⟩ | ⟨h, h0, hc, e⟩ <;> rw [e]
  · rw [gr_zero, h]
  · rw [gr_self, h0]
  · obtain ⟨_, _, h1, h2, h3⟩ := hx
    rcases gr_cases z y with ⟨h, _⟩ | ⟨_, h, _⟩ | ⟨_, _, w, h, _⟩ | ⟨_, _, _, e'⟩
    · exact absurd h h1
    · exact absurd h h2
    · exact absurd h (h3 w)
    · exact e'
  · exact gr_pop x y

theorem gr_inj {x y y' : Tree} (hx : nf x) (h : gr x y = gr x y') : y = y' := by
  by_cases h0 : x = zero
  · subst h0; rwa [gr_zero, gr_zero] at h
  rcases gr_cases x y with ⟨a, e⟩ | ⟨_, a, e⟩ | ⟨_, _, z, a, e⟩ | ⟨_, _, _, e⟩ <;>
  rcases gr_cases x y' with ⟨a', e'⟩ | ⟨_, a', e'⟩ | ⟨_, _, z', a', e'⟩ | ⟨_, _, _, e'⟩ <;>
  first
  | exact absurd a h0
  | exact absurd a' h0
  | skip
  all_goals rw [e, e'] at h
  · exact a.symm.trans a'
  · subst a'; exact absurd h.symm hx.2.2.2.1
  · cases h
  · subst a; exact absurd h hx.2.2.2.1
  · rw [a] at a'; injection a'
  · subst a; exact absurd (congrArg size h) (by simp only [size]; omega)
  · cases h
  · subst a'; exact absurd (congrArg size h) (by simp only [size]; omega)
  · injection h

theorem gr_fix {x y : Tree} (h : gr x y = x) : y = zero := by
  rcases gr_cases x y with ⟨a, e⟩ | ⟨_, a, e⟩ | ⟨_, _, z, a, e⟩ | ⟨_, _, _, e⟩ <;> rw [e] at h
  · exact a.symm.trans h.symm
  · exact h.trans a
  · exact absurd (h.trans a) (ne_node_left z y)
  · exact absurd h.symm (ne_node_left x y)

/-- The carrier. -/
def M : Type := {t : Tree // nf t}

def o : M := ⟨zero, trivial⟩
def i : M := ⟨one, trivial⟩

def g (x y : M) : M := ⟨gr x.1 y.1, gr_nf x.2 y.2⟩

open Classical in
noncomputable def f (x w : M) : M := if h : ∃ y, g x y = w then g (choose h) o else o

theorem g_self (x : M) : g x x = o := Subtype.ext (gr_self x.1)
theorem g_o (y : M) : g o y = y := Subtype.ext (gr_zero y.1)
theorem g_g (x y : M) : g (g x y) y = x := Subtype.ext (gr_gr x.2)
theorem g_inj {x y y' : M} (h : g x y = g x y') : y = y' := Subtype.ext (gr_inj x.2 (congrArg Subtype.val h))
theorem g_fix {x y : M} (h : g x y = x) : y = o := Subtype.ext (gr_fix (congrArg Subtype.val h))

theorem f_g (x y : M) : f x (g x y) = g y o := by
  have h : ∃ y', g x y' = g x y := ⟨y, rfl⟩
  unfold f
  rw [dite_eq_left h, g_inj (Classical.choose_spec h)]

theorem f_self (x : M) : f x x = o := by
  unfold f
  split
  · rename_i h
    rw [g_fix (Classical.choose_spec h), g_self]
  · rfl

theorem i_ne : g i o ≠ i := fun h => by
  have := congrArg Subtype.val h
  revert this; decide

theorem A_holds : ∀ x y : M, f x x = g (g (g x y) y) x := fun x y => by
  rw [g_g, g_self, f_self]

theorem B_holds : ∀ x y : M, g (f x (g x y)) (g x x) = y := fun x y => by
  rw [f_g, g_self, g_g]

theorem not_L28130 : ¬ ∀ x : M, g x (f x (g x (g x x))) = x := fun h => by
  have := h i
  rw [f_g, g_self, g_self] at this
  exact i_ne this

theorem not_L59798 : ¬ ∀ x : M, f (g x (g (g x x) x)) x = x := fun h => by
  have := h i
  rw [g_self, g_o, g_self] at this
  have e : f o (g o i) = g i o := f_g o i
  rw [g_o] at e
  exact i_ne (e.symm.trans this)

#print axioms A_holds
#print axioms B_holds
#print axioms not_L28130
#print axioms not_L59798

end Pair1498463331


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f x x) = (g (g (g x y) y) x)
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g (f x (g x y)) (g x x)) = y
def L28130 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (g x (f x (g x (g x x)))) = x
theorem settled_28130 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L28130 f g :=
  ⟨_, _, _, @Pair1498463331.A_holds, @Pair1498463331.B_holds, @Pair1498463331.not_L28130⟩
#print axioms settled_28130
def L59798 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (f (g x (g (g x x) x)) x) = x
theorem settled_59798 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L59798 f g :=
  ⟨_, _, _, @Pair1498463331.A_holds, @Pair1498463331.B_holds, @Pair1498463331.not_L59798⟩
#print axioms settled_59798
end CensusCheck
