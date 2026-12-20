/-
Pair 2267573610. Full binary trees with leaves labelled by a Bool.
`lf t` is the label of the leftmost leaf; `pre s t` says that s is t, or the left child of t, or the left child of that, ...
x * y = x if lf x = lf y, and the tree with children x and y otherwise.
(node a b) o t = a if lf a is not lf b and t is a left prefix of b; in every other case x o t = x.
-/
inductive T where
  | leaf : Bool → T
  | node : T → T → T
deriving DecidableEq

namespace T

def lf : T → Bool
  | leaf b => b
  | node a _ => lf a

def pre (s : T) : T → Bool
  | leaf b => decide (s = leaf b)
  | node a b => decide (s = node a b) || pre s a

def f (x y : T) : T := if lf x = lf y then x else node x y

def g : T → T → T
  | leaf b, _ => leaf b
  | node a b, t => if lf a ≠ lf b ∧ pre t b = true then a else node a b

theorem pre_refl (t : T) : pre t t = true := by
  cases t <;> simp [pre]

theorem lf_of_pre {s : T} : ∀ {t : T}, pre s t = true → lf s = lf t
  | leaf b, h => by
      simp [pre] at h; rw [h]
  | node a b, h => by
      simp only [pre, Bool.or_eq_true, decide_eq_true_eq] at h
      cases h with
      | inl h => rw [h]
      | inr h => simpa [lf] using lf_of_pre h

/-- x o t is a left prefix of x -/
theorem g_pre (x t : T) : pre (g x t) x = true := by
  cases x with
  | leaf b => exact pre_refl _
  | node a b =>
      simp only [g]
      split
      · simp [pre, pre_refl]
      · exact pre_refl _

theorem pre_trans {r s : T} : ∀ {t : T}, pre r s = true → pre s t = true → pre r t = true
  | leaf b, h1, h2 => by
      simp [pre] at h2; rw [h2] at h1; exact h1
  | node a b, h1, h2 => by
      simp only [pre, Bool.or_eq_true, decide_eq_true_eq] at h2
      cases h2 with
      | inl h => rw [h] at h1; exact h1
      | inr h =>
          simp only [pre, Bool.or_eq_true, decide_eq_true_eq]
          exact Or.inr (pre_trans h1 h)

/-- an element keeps itself when the right argument has the same leftmost leaf -/
theorem g_same {x s : T} (h : lf s = lf x) : g x s = x := by
  cases x with
  | leaf b => rfl
  | node a b =>
      simp only [g]
      split
      · rename_i hc
        exact absurd (h.symm.trans (lf_of_pre hc.2)) hc.1
      · rfl

/-- the key fact: (x * y) o s = x for every left prefix s of y -/
theorem key {x y s : T} (h : pre s y = true) : g (f x y) s = x := by
  unfold f
  split
  · rename_i he
    exact g_same ((lf_of_pre h).trans he.symm)
  · rename_i hn
    simp [g, hn, h]

theorem f_self (x : T) : f x x = x := by simp [f]

theorem lf_f (x y : T) : lf (f x y) = lf x := by
  unfold f; split <;> rfl

theorem f_back (x y : T) : f (f x y) x = f x y := by
  have h : lf (f x y) = lf x := lf_f x y
  show (if lf (f x y) = lf x then f x y else node (f x y) x) = f x y
  rw [ite_eq_left h]

end T

open T

theorem A_holds : ∀ x y z w : T, g (f x y) (g (g y z) w) = x :=
  fun _ y z w => key (pre_trans (g_pre (g y z) w) (g_pre y z))

theorem B_holds : ∀ x y : T, g (f (f x (f y y)) x) y = x := by
  intro x y
  rw [f_self, f_back]
  exact key (pre_refl y)

theorem not_L2062 : ¬ ∀ x y : T, g (f x y) (f y x) = x := by
  intro h
  exact absurd (h (leaf false) (leaf true)) (by decide)

#print axioms A_holds
#print axioms B_holds
#print axioms not_L2062



namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y z w : M, (g (f x y) (g (g y z) w)) = x
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g (f (f x (f y y)) x) y) = x
def L2062 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g (f x y) (f y x)) = x
theorem settled_2062 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L2062 f g :=
  ⟨_, _, _, @A_holds, @B_holds, @not_L2062⟩
#print axioms settled_2062
end CensusCheck
