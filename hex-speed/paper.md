# In 5×5 Hex, guaranteeing a six-stone path takes an extra turn

**On the 5×5 board with no swap, Blue moving first can force a win within seven turns, yet needs eight turns to guarantee a winning path of at most six stones.**

[Check the 5×5 result in Python](source/five.py) · [Reproduce both boards](source/README.md) · [Read the run log](source/replay.txt)

## Rules and the two costs

Blue plays first and connects top to bottom. Red connects left to right. There is no swap, and each player takes one vacant cell per turn. Columns start at a and rows at 1. A cell's downward neighbors lie directly below and one column to the left below, and consecutive cells in a row are adjacent.

Following [Campbell, §2](https://math.colgate.edu/~integers/eg2/eg2.pdf#page=3), let λ be the smallest path length Blue can guarantee against every defense. Count stones including both endpoints. One qualifying crossing suffices. For this objective only, Blue may keep playing after an ordinary connection that is too long. Let δ be the fewest Blue turns within which Blue can force an ordinary win. A turn spent on a stone outside the eventual path still counts.

## A game that looks impossible

[Casco, Pacifico and Sanhueza, v1, Lemma 5 and Theorem A](https://arxiv.org/pdf/2607.28138v1#page=6) give a lower bound of seven on the path length, first for the center opening and then for the full board. Under Campbell's rule, the short-path strategy below is a counterexample. One branch of the certificate runs as follows.

| Blue turn | Blue | Red |
|---|---|---|
| 1 | c3 | d1 |
| 2 | c4 | c1 |
| 3 | e1 | d2 |
| 4 | e2 | c2 |
| 5 | e3 | c5 |
| 6 | e4 | b5 |
| 7 | e5 | Game over |

Column e alone connects. If Red instead takes e1 on turn two, this policy plays b2 on turn three. The closing argument in Lemma 5 treats a required pair of stones as Blue's next two plays, then has Red preempt the second. But the opening stone can be left off the final path, and Blue can choose its third move after seeing Red's second. To compare with left-to-right diagrams transpose each cell, so d1 here is row 4, column 1 there. The full certificate covers every defense.

## Seven turns to win, eight for a six-stone path

**Theorem.** On 5×5 the optimal guarantees are as follows. Each positive entry is a worst-case bound attained by a fixed strategy for that row. The lower bounds hold against every Blue strategy and every starting cell.

| Blue turn budget | Smallest guaranteed path cap |
|---|---|
| At most 6 | No forced win |
| 7 | 7 |
| At least 8 | 6 |

So δ(5) = 7 and λ(5) = 6. Blue cannot guarantee a path of at most six stones by turn seven.

## Turning Blue's goal into targets for Red

Each upper bound is an explicit strategy tree that a short program can check. Each lower bound turns Blue's goal into a finite list of targets, namely the short paths Blue might complete. A path is **inclusion-minimal** if no proper subset of its cells still connects. Blue wins the restricted game only by completing a target in time, so Red needs only to hit every target that Blue could still finish. With five-stone targets a fixed pairing does this. With six-stone targets and seven turns, an exhaustive search finds Red's defense.

## Proof of the upper bounds

Represent a Blue strategy by a rooted tree. A node gives a cell for Blue to occupy. Its children are alternative continuations, and a subtree's **support** is the union of every cell used in it. At each internal node require the children's supports to have empty intersection.

After Red takes a cell, at least one child avoids that cell in its entire support. Blue enters that child. Every later choice stays within it, so the Red stone remains avoided. By induction Blue has a legal continuation against any sequence of Red moves, provided Blue never repeats a cell on a branch. Red cannot already have connected, because every left-to-right crossing intersects every top-to-bottom crossing.

[The verifier](source/verify.py) checks the support condition, legality on each branch and the depth of the first Blue crossing. It computes path lengths by breadth-first search. [A second traversal](source/chords.py) enumerates every inclusion-minimal path at each terminal node, and the maximum over these also satisfies each cap. Arbitrary detours through redundant stones are outside this measure.

| Certificate | Opening | Terminal branches | Latest Blue turn | Longest minimal path |
|---|---|---:|---:|---:|
| [5×5 fast](source/5x5.proof.z) | c3 | 1,126 | 7 | 7 |
| [5×5 short](source/5x5-short.proof.z) | c3 | 1,222 | 8 | 6 |

Each strategy achieves its target at the first ordinary connection. The rule allowing continued play matters only for the lower bounds, which must exclude stronger strategies.

## Proof of the lower bounds

### No path of five can be forced

Such a path uses one stone per row and steps down or down-left every time. There are 48 of them, and each contains both cells of at least one equal-letter pair below. Dots are unused.

```text
    a b c d e
1   . . C D E
2    . . C E I
3     . B D G I
4      A B H F .
5       A H G F .
```

Red answers Blue's first touch of a pair with its mate and uses spare moves freely. The pairs are disjoint, so Red blocks all 48 paths even with unlimited time.

### Seven turns cannot force a path of six

There are 106 inclusion-minimal top-to-bottom paths with at most six cells. For each, keep the set of cells Blue still needs. Discard a target once Red hits it, or once it needs more stones than Blue has turns left. A discarded target stays infeasible, since each Blue move lowers its deficit by at most one and the budget by exactly one.

At a Blue node, try each cell in the union of surviving targets, erase it from every target and reduce the budget. A move outside that union is no better than a live cell whose extra benefit Blue ignores, so the recursion tests all relevant moves. At a Red node, try deleting all targets containing one cell. Blue can finish an empty target, or take a singleton on its turn. On Red's turn, one distinct singleton forces Red's reply and two defeat Red.

The standalone [five.py](source/five.py) finds a defense from the empty board. Any win by Blue's sixth turn would use a path of at most six stones, so the same defense rules out a forced win in six turns. With the two trees, this proves the theorem.

## The 6×6 board

Here one strategy attains both optima. The [6×6 joint certificate](source/6x6.proof.z) opens d3, has 178,790 terminal branches, wins by Blue's tenth turn and has longest minimal path 8. With at most nine turns there is no forced win, and no cap below 8 can be guaranteed. Hence δ(6) = 10 and λ(6) = 8.

**Time.** There are 848 inclusion-minimal paths through at most nine cells. [The enumerator](source/lower.py) generates simple paths and removes strict supersets. [The defense search](source/lower.c) runs the recursion above with nine Blue turns, and every move fails to force completion. A cached result is reused only on an exact match of both occupancy sets and the remaining budget.

The search also uses a potential. Give each live target missing k cells weight 2⁻ᵏ. A sum strictly below one half on Blue's turn certifies a defense. Blue can at most double the sum. Red then takes a cell of maximum incident weight. Blue's next increase cannot exceed the weight just removed, since Red only deleted targets. The potential stays strictly below one, so no target is completed. Integer scaling makes the comparison exact.

**Path length.** Allow Blue all 18 turns and ignore any ordinary win while testing for paths of seven or fewer stones. There are 306 inclusion-minimal targets. Number the cells 0 to 35 in row-major order, rotating by 180 degrees when necessary to put Blue's opening between 0 and 17. Red plays 15 against 10, plays 25 against 5, 9, 11 or 14, and plays 10 against the rest. [The blocking search](source/block.c) checks each resulting position and excludes all 306 targets, using 3,481,011 uncached Blue states in total. It relies on two reductions.

- **Containment of target lists.** At a Blue turn, suppose every target using v also uses u. A winning first move at v gives one at u by exchanging the two cells throughout the continuation. A completed target using v contained both and survives the exchange. A target avoiding v is still present because u was taken at the start. So one may restrict to maximal incident lists.
- **Identical maximal lists.** In a tied maximal class choose two cells as a pair. Red blocks every target involving the class by answering a first touch of that pair. Do this for all tied classes at once. If Red could defend the remaining targets, the defenses would combine, since no paired cell is used by a remaining target. A Blue win therefore implies a win on the remaining family. Its first cell is dominated by an originally maximal list, which must be unique since it contains a surviving target. That move also wins on the full family. So only cells with unique maximal lists need be retained.

A spare reply in a simulated defense can be played on an unused cell, and extra Red occupancy only helps the defense. The search may stop trying replies to a Blue candidate once it fails to refute it, which can only favor Blue. A negative result requires a successful defense against every retained move, or a proved direct rejection. Ceiling violations abort the search.

## Opening penalties on 5×5

[Campbell's Conjecture 18](https://math.colgate.edu/~integers/eg2/eg2.pdf#page=11) specifies an opening. For this section only, use that paper's left-to-right Blue orientation and one-based row and column numbers. Its displayed opening for side five is (3,2), with (2,3) suggested as equivalent.

| Opening | Optimal path cap | First Red reply ruling out a smaller cap |
|---|---|---|
| (3,3) | 6 | The pairing above after transposition |
| (3,2) | 8 | (3,3) |
| (2,3) | 9 | (2,4) |

[The separate opening checker](source/openings/check.py) verifies three trees with 3,232, 15,067 and 15,740 leaves respectively. For the two off-center openings it runs the target recursion with no deadline, removing any two cells with identical target lists by the pairing argument. It checks 164 targets through seven cells and 216 through eight. Transposing the connection direction swaps the two off-center answers. Neither specified cell minimizes the path cap. This addresses the printed coordinates. A conjecture about the exact center of every odd board would be a different claim.

## Earlier predictions

[Campbell's Conjecture 19](https://math.colgate.edu/~integers/eg2/eg2.pdf#page=11) proposed path lengths 7 and 9 for the two boards, and Conjecture 20 proposed turn counts 7 and 9. The computation agrees with the five-board turn count. Both turn counts found here match [HZY's 2024 KataHex estimates](https://dev.to/hzyhhzy/analysis-of-the-length-of-optimal-games-of-hex-game-using-alphazero-like-ai-16n7), which count both players' moves and therefore give 13 and 19.

## Reproduction and limits

With Python 3.10 or later and a C11 compiler supporting GCC or Clang bit-count builtins, run these commands in the source directory.

```sh
python3 -BS five.py
python3 -BS replay.py --rebuild
```

The first uses only standard Python and two small certificates. The second regenerates all six strategy trees, compares the decompressed trees and reruns the lower bounds. [The guide](source/README.md) explains how to replay the example.

These are computer-assisted results for the rules stated above. One qualifying path suffices. The three main certificates also meet their caps for every inclusion-minimal crossing at first connection. Both costs remain undetermined for general square boards.
