/-! Pair 1734534542: an infinite model on terms. `·` = `f` = free pairing `p`, `∘` = `g` with two rules:
`x ∘ p y (p t y) = x` when `y ∘ x = t`; `p a (h (p w k) k) ∘ w = a`; every other product is the new term `h x w`. -/
namespace P4

inductive T where
  | z : T
  | p : T → T → T
  | h : T → T → T
deriving DecidableEq

open T

def size : T → Nat
  | z => 1
  | p a b => size a + size b + 1
  | h a b => size a + size b + 1

def f (x y : T) : T := p x y

/-- the second rule and the default -/
def rest (x w : T) : T :=
  match x with
  | p a (h (p w' k) k') => if w' = w ∧ k' = k then a else h x w
  | _ => h x w

def g (x w : T) : T :=
  match w with
  | p y (p t y') => if y' = y ∧ g y x = t then x else rest x (p y (p t y'))
  | w => rest x w
termination_by size x + size w
decreasing_by simp only [size]; omega

theorem g_rule (x y : T) : g x (p y (p (g y x) y)) = x := by
  rw [g]; simp

/-- a value is an argument, the default, or the left part of the left argument (second rule) -/
theorem g_cases (x w : T) :
    (∃ y t, w = p y (p t y) ∧ g y x = t ∧ g x w = x) ∨
    ((∀ y t, w = p y (p t y) → g y x ≠ t) ∧ g x w = rest x w) := by
  rw [g.eq_def]
  split
  · rename_i y t y'
    split
    · rename_i e
      obtain ⟨rfl, e⟩ := e
      exact Or.inl ⟨y', t, rfl, e, rfl⟩
    · rename_i e
      refine Or.inr ⟨?_, rfl⟩
      rintro a b e1 e2
      injection e1 with e1 e3
      injection e3 with e3 e4
      subst e1 e3 e4
      exact e ⟨rfl, e2⟩
  · rename_i n
    exact Or.inr ⟨fun y t e => (n y t y e).elim, rfl⟩

theorem rest_cases (x w : T) :
    (∃ a k, x = p a (h (p w k) k) ∧ rest x w = a) ∨ rest x w = h x w := by
  unfold rest
  split
  · split
    · rename_i e; obtain ⟨rfl, rfl⟩ := e; exact Or.inl ⟨_, _, rfl, rfl⟩
    · exact Or.inr rfl
  · exact Or.inr rfl

/-- `(y·k)∘k` is always the default -/
theorem g_default (y k : T) : g (p y k) k = h (p y k) k := by
  rcases g_cases (p y k) k with ⟨a, t, e1, e2, _⟩ | ⟨_, e⟩
  · exfalso
    rcases g_cases a (p y k) with ⟨b, t', e3, e4, e5⟩ | ⟨_, e3⟩
    · injection e3 with e3 e6
      rw [e1] at e6
      injection e6 with e6 e7
      -- `y = b`, `a = t'`, `p t a = b`, `t = a`
      have ht : t = a := e2.symm.trans e5
      subst ht e6
      subst e7
      rcases g_cases (p t t) t with ⟨c, t', e8, _, e9⟩ | ⟨_, e8⟩
      · rw [e9] at e4; have := congrArg size e4; simp only [size] at this; omega
      · rw [e8] at e4
        rcases rest_cases (p t t) t with ⟨c, k', e9, e10⟩ | e9
        · injection e9 with _ e9
          have := congrArg size e9; simp only [size] at this; omega
        · rw [e9] at e4; have := congrArg size e4; simp only [size] at this; omega
    · rcases rest_cases a (p y k) with ⟨c, k', e4, _⟩ | e4
      · have h1 := congrArg size e4; have h2 := congrArg size e1; simp only [size] at h1 h2; omega
      · have h2 := congrArg size e1; have h1 := congrArg size (e2.symm.trans (e3.trans e4))
        simp only [size] at h1 h2; omega
  · rw [e]
    rcases rest_cases (p y k) k with ⟨c, k', e4, _⟩ | e4
    · injection e4 with _ e4
      have h1 := congrArg size e4; simp only [size] at h1; omega
    · exact e4

theorem A_holds (x y : T) : g x (f y (f (g y x) y)) = x := g_rule x y

theorem B_holds (x y k : T) : g (f x (g (f y k) k)) y = x := by
  unfold f
  rw [g_default]
  rcases g_cases (p x (h (p y k) k)) y with ⟨a, t, e1, e2, _⟩ | ⟨_, e⟩
  · exfalso
    rcases g_cases a (p x (h (p y k) k)) with ⟨b, t', e3, _, _⟩ | ⟨_, e3⟩
    · injection e3 with _ e3; cases e3
    · have h2 := congrArg size e1
      rcases rest_cases a (p x (h (p y k) k)) with ⟨c, k', e4, _⟩ | e4
      · have h1 := congrArg size e4; simp only [size] at h1 h2; omega
      · have h1 := congrArg size (e2.symm.trans (e3.trans e4)); simp only [size] at h1 h2; omega
  · rw [e]; simp [rest]

theorem not_L1725 : ¬ ∀ x : T, g x (g (f x x) x) = x := by
  intro e
  have e := e z
  unfold f at e
  rw [g_default] at e
  simp [g, rest] at e

end P4

#print axioms P4.A_holds
#print axioms P4.B_holds
#print axioms P4.not_L1725


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g x (f y (f (g y x) y))) = x
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (g (f x (g (f y z) z)) y) = x
def L1725 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (g x (g (f x x) x)) = x
theorem settled_1725 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L1725 f g :=
  ⟨_, _, _, @P4.A_holds, @P4.B_holds, @P4.not_L1725⟩
#print axioms settled_1725
end CensusCheck
