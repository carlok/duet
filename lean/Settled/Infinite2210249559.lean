/-! Pair 2210249559, `·` = `f`, `∘` = `g`, on the integers: `x·y = x − y` and `x∘y = x + y + b (y = 0) x`, where
`b` is any solution of `b(b(x)) = x − b(x)`. Two solutions are used: `b false x = −⌊φx⌋`, with `b(0) = 0`, and
`b true x = −⌊φx⌋ − 1`, with `b(0) = −1` (`φ` the golden ratio). `A n = ⌊φn⌋` is built here by its recursion
(lower Wythoff sequence): the step after `n` is 2 if `n` is a value `A k`, `k ≥ 1`, and 1 otherwise. -/
namespace Pair2210249559

/-- `(A n, [A n, ..., A 1])`. -/
def st : Nat → Nat × List Nat
  | 0 => (0, [])
  | n + 1 =>
    let a := (st n).1 + if n ∈ (st n).2 then 2 else 1
    (a, a :: (st n).2)

def A (n : Nat) : Nat := (st n).1

theorem mem_st (n x : Nat) : x ∈ (st n).2 ↔ ∃ k, 1 ≤ k ∧ k ≤ n ∧ A k = x := by
  induction n with
  | zero => simp [st]; omega
  | succ n ih =>
    have h : (st (n + 1)).2 = A (n + 1) :: (st n).2 := rfl
    rw [h, List.mem_cons, ih]
    constructor
    · rintro (h | ⟨k, h1, h2, h3⟩)
      · exact ⟨n + 1, by omega, by omega, h.symm⟩
      · exact ⟨k, h1, by omega, h3⟩
    · rintro ⟨k, h1, h2, h3⟩
      by_cases hk : k = n + 1
      · subst hk; exact Or.inl h3.symm
      · exact Or.inr ⟨k, h1, by omega, h3⟩

theorem A_in {n : Nat} (h : ∃ k, 1 ≤ k ∧ k ≤ n ∧ A k = n) : A (n + 1) = A n + 2 := by
  have h' : n ∈ (st n).2 := (mem_st n n).2 h
  show (st n).1 + (if n ∈ (st n).2 then 2 else 1) = (st n).1 + 2
  simp [h']

theorem A_out {n : Nat} (h : ¬ ∃ k, 1 ≤ k ∧ k ≤ n ∧ A k = n) : A (n + 1) = A n + 1 := by
  have h' : ¬ n ∈ (st n).2 := fun e => h ((mem_st n n).1 e)
  show (st n).1 + (if n ∈ (st n).2 then 2 else 1) = (st n).1 + 1
  simp [h']

theorem A_step (n : Nat) : A (n + 1) = A n + 1 ∨ A (n + 1) = A n + 2 := by
  by_cases h : ∃ k, 1 ≤ k ∧ k ≤ n ∧ A k = n
  · exact Or.inr (A_in h)
  · exact Or.inl (A_out h)

theorem A_zero : A 0 = 0 := rfl

theorem A_ge (n : Nat) : n ≤ A n := by
  induction n with
  | zero => omega
  | succ n ih => rcases A_step n with h | h <;> omega

theorem A_add (n d : Nat) : A n + d ≤ A (n + d) := by
  induction d with
  | zero => simp
  | succ d ih => rw [show n + (d + 1) = n + d + 1 from rfl]; rcases A_step (n + d) with h | h <;> omega

theorem A_lt {m n : Nat} (h : m < n) : A m < A n := by
  have := A_add m (n - m)
  rw [show m + (n - m) = n by omega] at this
  omega

/-- `A (A k) = A k + k − 1` for `k ≥ 1`. -/
theorem A_A (k : Nat) : A (A (k + 1)) + 1 = A (k + 1) + (k + 1) := by
  induction k with
  | zero => decide
  | succ k ih =>
    have h1 : A (A (k + 1) + 1) = A (A (k + 1)) + 2 := A_in ⟨k + 1, by omega, A_ge _, rfl⟩
    rcases A_step (k + 1) with h | h
    · rw [h, h1]; omega
    · have h2 : A (A (k + 1) + 1 + 1) = A (A (k + 1) + 1) + 1 := by
        apply A_out
        rintro ⟨j, _, _, hj⟩
        by_cases hj' : j ≤ k + 1
        · by_cases hj'' : j = k + 1
          · subst hj''; omega
          · have := A_lt (show j < k + 1 by omega); omega
        · by_cases hj'' : j = k + 1 + 1
          · subst hj''; omega
          · have := A_lt (show k + 1 + 1 < j by omega); omega
      have h3 : A (A (k + 1 + 1)) = A (A (k + 1) + 1 + 1) := by rw [h]
      rw [h3, h2, h1]; omega

/-- `A (A n + 1) = A n + n + 1`. -/
theorem A_A_succ (n : Nat) : A (A n + 1) = A n + n + 1 := by
  cases n with
  | zero => decide
  | succ k =>
    have h1 : A (A (k + 1) + 1) = A (A (k + 1)) + 2 := A_in ⟨k + 1, by omega, A_ge _, rfl⟩
    have := A_A k
    omega

def b (z : Bool) : Int → Int
  | Int.ofNat n => -(A n : Int) - (if z then 1 else 0)
  | Int.negSucc k => (A (k + 1) : Int) + (if z then 0 else 1)

theorem b_nat (z : Bool) {x : Int} {n : Nat} (h : x = n) : b z x = -(A n : Int) - (if z then 1 else 0) := by
  subst h; rfl

theorem b_neg (z : Bool) {x : Int} {n : Nat} (h : x = -(n : Int)) (hn : 1 ≤ n) :
    b z x = (A n : Int) + (if z then 0 else 1) := by
  obtain ⟨k, rfl⟩ : ∃ k, n = k + 1 := ⟨n - 1, by omega⟩
  have : x = Int.negSucc k := by rw [h, Int.negSucc_eq]; omega
  subst this; rfl

theorem b_b (z : Bool) (x : Int) : b z (b z x) = x - b z x := by
  by_cases hx : 0 ≤ x
  · obtain ⟨n, hn⟩ : ∃ n : Nat, x = n := ⟨x.toNat, by omega⟩
    have h1 := b_nat z hn
    cases z with
    | false =>
      simp only [Bool.false_eq_true, ite_false] at h1
      cases n with
      | zero => rw [h1, b_nat false (n := 0) (by rw [A_zero]; omega), A_zero]; simp; omega
      | succ k =>
        have h2 := A_A k
        have h3 := A_ge (k + 1)
        rw [b_neg false (n := A (k + 1)) (by omega) (by omega), h1]
        simp only [Bool.false_eq_true, ite_false]; omega
    | true =>
      simp only [ite_true] at h1
      have h2 := A_A_succ n
      rw [b_neg true (n := A n + 1) (by omega) (by omega), h1]
      simp only [ite_true]; omega
  · obtain ⟨k, hn⟩ : ∃ k : Nat, x = -((k + 1 : Nat) : Int) := ⟨(-x).toNat - 1, by omega⟩
    have h1 := b_neg z hn (by omega)
    cases z with
    | false =>
      simp only [Bool.false_eq_true, ite_false] at h1
      have h2 := A_A_succ (k + 1)
      rw [b_nat false (n := A (k + 1) + 1) (by omega), h1]
      simp only [Bool.false_eq_true, ite_false]; omega
    | true =>
      simp only [ite_true] at h1
      have h2 := A_A k
      rw [b_nat true (n := A (k + 1)) (by omega), h1]
      simp only [ite_true]; omega

def f (x y : Int) : Int := x - y
def g (x y : Int) : Int := x + y + b (decide (y = 0)) x

theorem A_holds : ∀ x y z : Int, f (f x x) (f (f y z) y) = z := fun x y z => by
  unfold f; omega

theorem B_holds : ∀ x y : Int, g (f (g (f x y) y) x) y = x := fun x y => by
  unfold f g
  have h := b_b (decide (y = 0)) (x - y)
  rw [show x - y + y + b (decide (y = 0)) (x - y) - x = b (decide (y = 0)) (x - y) by omega, h]
  omega

theorem not_L13810 : ¬ ∀ x y : Int, f x (g (f y y) x) = f y y := fun h =>
  absurd (h 0 0) (by decide)

theorem not_L64061 : ¬ ∀ x : Int, g (g (f x x) (f x x)) x = x := fun h =>
  absurd (h 1) (by decide)

#print axioms A_holds
#print axioms B_holds
#print axioms not_L13810
#print axioms not_L64061

end Pair2210249559


namespace CensusCheck
def A {M : Type} (f g : M → M → M) : Prop := ∀ x y z : M, (f (f x x) (f (f y z) y)) = z
def B {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (g (f (g (f x y) y) x) y) = x
def L13810 {M : Type} (f g : M → M → M) : Prop := ∀ x y : M, (f x (g (f y y) x)) = (f y y)
theorem settled_13810 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L13810 f g :=
  ⟨_, _, _, @Pair2210249559.A_holds, @Pair2210249559.B_holds, @Pair2210249559.not_L13810⟩
#print axioms settled_13810
def L64061 {M : Type} (f g : M → M → M) : Prop := ∀ x : M, (g (g (f x x) (f x x)) x) = x
theorem settled_64061 : ∃ (M : Type) (f g : M → M → M), A f g ∧ B f g ∧ ¬ L64061 f g :=
  ⟨_, _, _, @Pair2210249559.A_holds, @Pair2210249559.B_holds, @Pair2210249559.not_L64061⟩
#print axioms settled_64061
end CensusCheck
