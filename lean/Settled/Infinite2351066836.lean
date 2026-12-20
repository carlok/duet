/-
Pair 2351066836. Carrier Bool × Nat (the Bool is a colour, the Nat a label).
(false,i) o z = z ; (true,i) o (false,k) = (true,k) ; (true,i) o (true,k) = (false, k-1)   (truncated at 0)
z * (false,i) = z ; (true,k) * (true,i) = (false,k) ; (false,k) * (true,i) = (true, k+1)
-/
abbrev M := Bool × Nat

def g : M → M → M
  | (false, _), z => z
  | (true, _), (false, k) => (true, k)
  | (true, _), (true, k) => (false, k - 1)

def f : M → M → M
  | z, (false, _) => z
  | (true, k), (true, _) => (false, k)
  | (false, k), (true, _) => (true, k + 1)

theorem A_holds : ∀ x y z : M, g (g x (g y y)) (f z x) = z := by
  intro ⟨a, i⟩ ⟨b, j⟩ ⟨c, k⟩
  cases a <;> cases b <;> cases c <;> simp [f, g]

theorem B_holds : ∀ x y z : M, g (f x (g (g y x) y)) z = z := by
  intro ⟨a, i⟩ ⟨b, j⟩ ⟨c, k⟩
  cases a <;> cases b <;> cases c <;> simp [f, g]

theorem not_L53434 : ¬ ∀ x y z : M, f (g (g x y) z) (g x y) = z := by
  intro h
  exact absurd (h (false, 0) (true, 0) (true, 0)) (by decide)

#print axioms A_holds
#print axioms B_holds
#print axioms not_L53434


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (g (g x (g y y)) (f z x)) = z
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (g (f x (g (g y x) y)) z) = z
def L53434 {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (g (g x y) z) (g x y)) = z
theorem settled_53434 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L53434 f g :=
  ⟨_, _, _, @A_holds, @B_holds, @not_L53434⟩
#print axioms settled_53434
end CensusCheck
