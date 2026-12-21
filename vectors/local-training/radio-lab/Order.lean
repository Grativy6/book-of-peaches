import Init
/- The input rows below summarize the final next-character votes, in order of first
   appearance, for the two readings.json files. Source fingerprints:
   76cc628ab5ab9bbecdfc0de68d98b03ef5d0a6fde78f9013286289c26ac7617e and 1d228fa43901402ea2e72e3eb372d3a1e6d1c6bfb0164f82d01bbc61bf750787.
   The data adapter and the measurements are separate from this proof. -/
set_option autoImplicit false
set_option maxRecDepth 4096
set_option maxHeartbeats 2000000
namespace RadioOrder

-- Occurrences of a context, then the nonempty vote bins of each cohort.
def windows : List (Nat × List Nat × List Nat) := [
  (4, [20], [3, 17]),
  (1, [20], [20]),
  (1, [3, 4, 5, 8], [20]),
  (1, [2, 3, 15], [2, 4, 4, 10]),
  (1, [7, 13], [1, 19]),
  (1, [20], [20]),
  (1, [20], [20]),
  (3, [20], [20]),
  (3, [20], [1, 19]),
  (2, [20], [20]),
  (2, [20], [20]),
  (2, [20], [20]),
  (2, [20], [20]),
  (4, [20], [5, 15]),
  (2, [20], [20]),
  (2, [20], [20]),
  (2, [20], [20]),
  (2, [20], [20]),
  (2, [20], [20]),
  (2, [20], [20]),
  (2, [20], [3, 4, 6, 7]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (4, [20], [20]),
  (4, [20], [20]),
  (4, [20], [20]),
  (2, [20], [20]),
  (2, [20], [20]),
  (2, [20], [20]),
  (2, [20], [20]),
  (2, [20], [20]),
  (2, [20], [20]),
  (1, [20], [20]),
  (1, [1, 9, 10], [20]),
  (1, [20], [3, 17]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (2, [20], [20]),
  (2, [20], [20]),
  (2, [20], [20]),
  (2, [20], [2, 2, 5, 11]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [1, 1, 2, 5, 11], [1, 3, 7, 9]),
  (1, [8, 12], [1, 6, 13]),
  (1, [1, 1, 7, 11], [1, 19]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [2, 18], [4, 16]),
  (1, [1, 3, 4, 5, 7], [1, 19]),
  (1, [1, 2, 2, 15], [1, 1, 18]),
  (1, [20], [20]),
  (1, [6, 14], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]),
  (1, [20], [20]) ]

-- Every disagreeing pair is counted from both endpoints.
def disagreements (v : List Nat) : Nat := ((v.map fun k => k * (20-k)).sum) / 2

def once (order : Bool) : Nat :=
  (windows.map fun w => disagreements (if order then w.2.2 else w.2.1)).sum

def extra (order : Bool) : Nat :=
  (windows.map fun w => (w.1-1) * disagreements (if order then w.2.2 else w.2.1)).sum

theorem counts :
    windows.length = 86 ∧ (windows.map Prod.fst).sum = 126 ∧
    List.all windows (fun w => w.1 > 0 && w.2.1.sum == 20 && w.2.2.sum == 20) = true ∧
    once false = 1111 ∧ extra false = 0 ∧ once true = 981 ∧ extra true = 684 := by decide

-- Weight each distinct input by d, then give its additional occurrences weight n each.
-- Compare the loss numerators. The two cohorts have the same positive denominator.
def loss (order : Bool) (n d : Nat) := once order * d + extra order * n

theorem crossing (n d : Nat) (_positive : 0 < d) :
    (loss true n d < loss false n d ↔ 342*n < 65*d) ∧
    (loss true n d = loss false n d ↔ 342*n = 65*d) ∧
    (loss false n d < loss true n d ↔ 65*d < 342*n) := by
  obtain ⟨_, _, _, a, b, c, e⟩ := counts
  unfold loss
  rw [a, b, c, e]
  omega

theorem tie : loss true 65 342 = loss false 65 342 :=
  (crossing 65 342 (by decide)).2.1.mpr (by decide)

#print axioms counts
#print axioms crossing
#print axioms tie
end RadioOrder
