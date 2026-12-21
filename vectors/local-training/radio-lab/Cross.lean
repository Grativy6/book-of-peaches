import Init
/- Input boundary. Independent Python integer counts of pairs with different top
choices at each of 126 positions, pooled over positions. Source readings.json
SHA-256 d9900281fd8652234a2b956b35388b19a0059d0eb18b0a8a5e6b90d78dcbe663.
The training, the conversion from weights to votes, and the pair counts are
outside this proof. The balanced one-hot identity is explained in README.md. -/
set_option autoImplicit false
namespace RadioCross

-- The common scale is 200 times the centered sum of squares.
-- Holding the order fixed leaves the start and joint terms.
-- Holding the start fixed leaves the order and joint terms.
def Accounts (total varyStart varyOrder start order joint : Int) : Prop :=
  start + order + joint = total ∧
  start + joint = 20 * varyStart ∧
  order + joint = 20 * varyOrder

theorem recover (t x y a b i : Int) :
    Accounts t x y a b i ↔
    a = t - 20*y ∧ b = t - 20*x ∧ i = 20*(x+y) - t := by
  unfold Accounts
  omega

theorem ordering (t x y a b i : Int) (h : Accounts t x y a b i) :
    (a < b ↔ x < y) ∧ (b - a = 20 * (y - x)) := by
  unfold Accounts at h
  omega

theorem measured (a b i : Int) :
    Accounts 948917 25556 38109 a b i ↔
    a = 186737 ∧ b = 437797 ∧ i = 324383 := by
  rw [recover]
  omega

theorem both_directions : Accounts 948917 25556 38109 186737 437797 324383 := by
  exact (measured _ _ _).mpr ⟨rfl,rfl,rfl⟩

-- Two roles with the same visible history cannot earn two different outputs.
theorem window_limit {W A : Type} (read : W → A) (u v : W) (same : u = v)
    (a b : A) (different : a ≠ b) : ¬ (read u = a ∧ read v = b) := by
  intro h
  exact different (h.1.symm.trans ((congrArg read same).trans h.2))

#print axioms recover
#print axioms ordering
#print axioms measured
#print axioms both_directions
#print axioms window_limit
end RadioCross
