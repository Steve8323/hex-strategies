# Short paths and fast wins in 5×5 and 6×6 Hex

**On 5×5, Blue can force a win in seven turns. To guarantee a path of at most six stones, Blue needs eight turns.** The extra turn buys a shorter connection. On 6×6 a single strategy attains both optima, with at most ten turns and a path of at most eight stones.

[Check the 5×5 result in Python](source/five.py) · [Reproduce both boards](source/README.md) · [Read the run log](source/replay.txt)

## 1. Two costs of a strategy

Blue plays first and tries to connect top to bottom, Red left to right. There is no swap. Downward neighbors lie directly below and one column to the left below, with horizontal edges between consecutive cells in a row. Each player takes one vacant cell per turn.

Following [Campbell, §2](https://math.colgate.edu/~integers/eg2/eg2.pdf#page=3), let λ be the smallest path length Blue can guarantee against every defense. Count stones including both endpoints. One qualifying crossing suffices. For this objective only, Blue may keep playing after an ordinary connection that is too long. Let δ be the fewest Blue turns within which Blue can force an ordinary win. A turn spent on a stone outside the eventual path still counts.

**Theorem 1.** The following are the optimal guarantees. Each positive entry is a worst-case upper bound attained by a fixed strategy for that row. The lower bounds quantify over every strategy, including every possible starting cell.

| Board | Blue turn budget | Smallest guaranteed path cap |
|---|---|---|
| 5×5 | At most 6 | No forced win |
| 5×5 | 7 | 7 |
| 5×5 | At least 8 | 6 |
| 6×6 | At most 9 | No forced win |
| 6×6 | At least 10 | 8 |

In particular, λ(5) = 6 and δ(5) = 7, while λ(6) = 8 and δ(6) = 10. The first two costs cannot be attained jointly. The second two can.

[Campbell’s Conjecture 19](https://math.colgate.edu/~integers/eg2/eg2.pdf#page=11) proposed 7 and 9 for the path lengths. Conjecture 20 proposed 7 and 9 for the turn counts. The computation agrees with the five-board turn count. Both turn counts match [HZY’s 2024 KataHex estimates](https://dev.to/hzyhhzy/analysis-of-the-length-of-optimal-games-of-hex-game-using-alphazero-like-ai-16n7), which count both players’ moves and therefore give 13 and 19. The evidence here consists of winning strategies and exhaustive defenses.

## 2. Proof of the upper bounds

Represent a Blue strategy by a rooted tree. A node gives a cell for Blue to occupy. Its children are alternative continuations, and a subtree’s **support** is the union of every cell used in that subtree. At each internal node require the intersection of its children’s supports to be empty.

After Red takes a cell, at least one child avoids that cell in its entire support. Enter that child. Every subsequent choice stays within it, so the earlier Red stone remains avoided. Induction gives a legal continuation against any sequence of Red moves, provided Blue never repeats a cell on a branch. Red cannot already have connected because every left-to-right crossing intersects every top-to-bottom crossing.

[The verifier](source/verify.py) checks the support condition, legality on each branch and the depth of the first Blue crossing. It computes path lengths by breadth-first search. [A second traversal](source/chords.py) enumerates every **inclusion-minimal** path at each terminal node, meaning a crossing for which no proper subset of its cells still connects. The maximum over these paths also satisfies each cap. Arbitrary detours through redundant stones are outside this measure.

| Certificate | Opening | Terminal branches | Latest Blue turn | Longest minimal path |
|---|---|---:|---:|---:|
| [5×5 fast](source/5x5.proof.z) | c3 | 1,126 | 7 | 7 |
| [5×5 short](source/5x5-short.proof.z) | c3 | 1,222 | 8 | 6 |
| [6×6 joint](source/6x6.proof.z) | d3 | 178,790 | 10 | 8 |

Columns start at a and rows at 1. Each strategy already achieves its target at the first ordinary connection. The rule allowing continued play is needed only when considering what stronger strategies the lower bounds must exclude.

## 3. An example and the five-board discrepancy

[Casco, Pacifico and Sanhueza, v1, Lemma 5 and Theorem A](https://arxiv.org/pdf/2607.28138v1#page=6) give a lower bound of seven for the center opening and then for the full board. Under Campbell’s rule, the second tree above is a counterexample. It also bounds every inclusion-minimal path in its final positions. The definition of an essential path matters if one counts walks with optional detours.

The closing argument in Lemma 5 treats a required pair of stones as Blue’s next two plays, then has Red preempt the second of those plays. The opening stone can be left off the final path, and Blue can choose its third move after seeing Red’s second move. Here is one branch of the certificate in our top-to-bottom coordinates.

| Blue turn | Blue | Red |
|---|---|---|
| 1 | c3 | d1 |
| 2 | c4 | c1 |
| 3 | e1 | d2 |
| 4 | e2 | c2 |
| 5 | e3 | c5 |
| 6 | e4 | b5 |
| 7 | e5 | Game over |

Column e alone connects. If Red instead takes e1 on turn two, this policy plays b2 on turn three. To compare with left-to-right diagrams transpose each cell, so d1 here is row 4, column 1 there. The example illustrates the issue. The full certificate covers every defense.

## 4. Lower bounds on 5×5

**No path of five can be forced.** Such a path uses one stone per row and advances down or down-left every time. The 48 possibilities all contain both cells of at least one equal-letter pair in the following array. Dots are unused.

```text
    a b c d e
1   . . C D E
2    . . C E I
3     . B D G I
4      A B H F .
5       A H G F .
```

Red answers the first Blue touch of a pair with its mate and uses spare moves freely. The disjoint pairs block all 48 paths even with unlimited time.

**Seven Blue turns cannot force a six-stone path.** Generate all inclusion-minimal top-to-bottom paths containing at most six cells. There are 106. For each path retain the cells that Blue still needs. Discard any target hit by Red or requiring more stones than the remaining Blue turns. Such a target stays infeasible because each Blue move reduces both its deficit and the remaining budget by at most one and exactly one respectively.

At each Blue node try each cell of the surviving union. After a choice erase it from every target and reduce the budget. At a Red node try deleting all sets incident to one cell. Blue can finish an empty target, or take a singleton on its turn. A single distinct singleton forces Red’s reply. Two distinct singletons defeat Red. A move outside the live union is no better than choosing a live cell and ignoring its extra benefit. Thus this recursion tests all relevant moves. The standalone [five.py](source/five.py) finds a defense from the empty board. Any win by Blue’s sixth turn would have used a path of at most six, so the same defense excludes that as well.

## 5. Lower bounds on 6×6

**Time.** There are 848 inclusion-minimal paths through at most nine cells. [The enumerator](source/lower.py) generates simple paths and removes strict supersets. [The defense search](source/lower.c) applies the preceding recursion with nine Blue turns. All moves fail to force completion. Only exact matches on both occupancy sets and the remaining budget can reuse a cached result.

The search uses a potential argument. Give each live target missing k cells weight 2⁻ᵏ. A sum strictly below one half on Blue’s turn certifies a defense. Blue can at most double the sum on that turn. Red then takes a cell of maximum incident weight. The increase on Blue’s next move cannot exceed the weight just removed, since Red only deleted targets. The potential stays strictly below one, ruling out a completed target. Integer scaling makes the comparison exact.

**Path length.** Allow Blue all 18 turns and ignore any ordinary win while testing for paths of seven or fewer stones. There are 306 inclusion-minimal targets. Number the cells 0 to 35 in row-major order, rotating by 180 degrees when necessary to put Blue’s opening between 0 and 17. Red plays 15 against 10, plays 25 against 5, 9, 11 or 14, and plays 10 against the rest. [The blocking search](source/block.c) checks each resulting position and excludes all 306 targets as a winning objective, using 3,481,011 uncached Blue states in total.

Two reductions in this search deserve explanation.

- **Containment of target lists.** At a Blue turn, suppose every target using v also uses u. A winning first move at v gives one at u by exchanging the two cells throughout the continuation. A completed target using v contained both and survives the exchange. A target avoiding v is still present because u has been taken at the start. Thus one may restrict to maximal incident lists.
- **Identical maximal lists.** In a tied maximal class choose two cells as a pair. Red can block every target involving the class by answering a first touch of that pair. Do this for all tied classes simultaneously. If Red could defend the remaining targets, those defenses would combine, since none of the paired cells is used by a remaining target. A Blue win therefore implies a win on the remaining family. Its first cell is dominated by an originally maximal list, which must be unique since it contains a surviving target. That move also wins on the full family. This justifies retaining only cells with unique maximal lists.

A spare reply in any simulated defense can be implemented by taking an unused cell. Extra Red occupancy only helps the defense. The search may stop trying replies to a Blue candidate when it has failed to refute it. This can only favor Blue. A negative result requires a successful defense against every retained move, or a proved direct rejection. Ceiling violations abort the search. Together with the three positive trees, these calculations prove Theorem 1.

## 6. Opening penalties on 5×5

[Campbell’s Conjecture 18](https://math.colgate.edu/~integers/eg2/eg2.pdf#page=11) also specifies an opening. For this paragraph switch to the paper’s left-to-right Blue orientation and one-based row and column numbers. The displayed opening for side five is (3,2), with (2,3) suggested as equivalent.

| Opening | Optimal path cap | First Red reply ruling out a smaller cap |
|---|---|---|
| (3,3) | 6 | The pairing above after transposition |
| (3,2) | 8 | (3,3) |
| (2,3) | 9 | (2,4) |

[The separate opening checker](source/openings/check.py) verifies three trees with 3,232, 15,067 and 15,740 leaves respectively. For the two off-center openings it performs the same target recursion with no deadline, removing any two cells with identical target lists by the pairing argument. It checks 164 targets through seven cells and 216 through eight. Transposing the connection direction swaps the two off-center answers. Neither specified cell minimizes the path cap. This addresses the printed coordinates. A conjecture about the exact center of every odd board would be a different claim.

## 7. Reproduction and scope

With Python 3.10 or later and a C11 compiler supporting GCC or Clang bit-count builtins, run these commands in the source directory.

```sh
python3 -BS five.py
python3 -BS replay.py --rebuild
```

The first command uses only standard Python and two small certificates. The second regenerates all six strategy trees, compares the decompressed trees and reruns the lower bounds. [The guide](source/README.md) includes instructions for replaying the example. These are computer-assisted results for the specified rules, without external peer review. They leave both costs for general squares undetermined.
