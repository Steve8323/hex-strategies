# When can Blue commit to a pairing in 6×6 Hex?

**Three Blue turns suffice, and Red can force the third.** Open at d3. Against 34 of the 35 legal replies, Blue can choose a second stone and a fixed list of pairs that guarantees a win. The exception is d4. Blue then takes c4 and chooses the pairs on the next turn. The entire policy fits in 18 rows.

[Play as Red](source/play.html) · [Read the 18 rules](source/card.md) · [Reproduce the calculation](source/README.md)

## 1. The question

A winning center opening on this board is classical. [Hayward’s 6×6 analysis, §1.1](https://webdocs.cs.ualberta.ca/~hayward/396/6x6open.pdf#page=1) gives an explicit d3 strategy. [Arneson, Hayward and Henderson, §2](https://webdocs.cs.ualberta.ca/~hayward/papers/solve.beyond.pdf#page=2) recount earlier solutions of all openings. We ask how early Blue can finish planning and use only a fixed pairing guarantee.

Blue starts and connects the top and bottom edges. Red connects left and right. There is no swap. Columns a–f increase rightwards and rows 1–6 increase downwards. Downward neighbors are in the same column and one column to the left. Cells sharing a horizontal edge of the same row are also neighbors.

Immediately after a Blue turn, a **matching certificate** is a collection of disjoint pairs of vacant cells satisfying this condition.

> Every left-to-right path either meets a Blue stone or contains both cells of at least one listed pair.

A pair may join nonadjacent cells. Some vacant cells can remain unpaired. Define the **commitment time** of a policy as the latest Blue turn, including the opening, by which Blue can announce such a certificate against every Red line. A completed Blue crossing allows an empty list.

**Theorem.** The minimum commitment time on a 6×6 board is three. Both directions are computer-assisted. The upper bound provides a strategy, and the lower bound concerns this specific kind of certificate.

## 2. Why pairs suffice

When Red touches a fresh pair, take its other member. If Blue already owns a member of the pair, retire it. On a spare turn take any free cell, retiring its pair if necessary. Red can never occupy both members. Consequently Red cannot complete a path. The [Hex theorem](https://sites.ualberta.ca/~hayward/papers/Elsevier.pdf) says a full board has a crossing, so Blue must win.

Consider the line **d3, d4, c4, e4**. The first row of the second table now tells Blue to take **a5** and guard just seven pairs.

| Pair | First endpoint | Second endpoint |
|---|---|---|
| A | c1 | d1 |
| B | e1 | c2 |
| C | f1 | c3 |
| D | d2 | e2 |
| E | b4 | c6 |
| F | b5 | c5 |
| G | a6 | b6 |

If Red next plays c6, Blue plays b4. Red can never own the whole of E. Even if Red never touches another pair, Blue can take a member of each remaining pair as needed. Every one of the 128 choices of one endpoint per pair, together with d3, c4 and a5, connects Blue’s two edges.

## 3. A finite proof of the upper bound

The [reply card](source/card.md) has eight rules for the 34 immediate cases and ten for the 33 legal replies following d3, d4, c4. A rule gives the same Blue stone and pairs for every Red cell in its first column. The verification first checks that the listed Red cells partition those two sets, that the proposed Blue move is vacant, and that every listed endpoint is vacant and appears just once.

Two tests then establish the guarantee independently.

1. **Enumerate Red crossings.** Every crossing contains an inclusion-minimal crossing. Such a path starts on the left, never revisits that edge, stops at the first visit to the right and has no chord between nonconsecutive vertices. Otherwise a shorter subpath or shortcut would suffice. Depth-first extension with those conditions produces 3,848 distinct cell sets. [The path checker](source/pairing.py) checks the matching condition against all of them.
2. **Enumerate Blue endpoint choices.** For each of the 18 rules, add exactly one member of each pair to Blue’s fixed stones in every possible way. [A separate checker](source/hex_positive.py) reads the printed card and tests connectivity directly in all 267,392 selections. Extra Blue stones can only help. The checker also compares the card with the machine-readable table and the embedded viewer data. Removing the first pair from the first rule gives a failing selection, a control for this test.

The endpoint count is summed once per rule. Many different Red replies share the same rule. Neither check requires trust in the search that discovered the table.

## 4. A defense against every second-turn commitment

Number the cells from 0 through 35 in row-major order, so a1 is 0, d3 is 15 and d4 is 21. Rotate the board by a half turn if the opening number is at least 18. In the rotated coordinates use the following first reply.

| Blue opening | Red reply |
|---|---|
| 11 or 14 | 20 |
| 13 | 7 |
| 15 | 21 |
| Any other opening from 0 to 17 | 15 |

Rotate back if appropriate. After any second Blue move, remove paths already meeting Blue and erase the Red cell from every surviving path’s available cells. An erased cell is still part of the path but is unavailable for pairing. The remaining problem is to choose disjoint pairs so that each residual set contains a whole pair.

**Exhaustive test.** Pick a residual set of minimum size. If no sets remain, the chosen pairs work. If the minimum is below two, completion is impossible. Otherwise branch over every pair inside that set. Remove sets containing the chosen pair, then delete both endpoints from all remaining sets. Recurse. Every successful matching must use some pair inside the selected set, so the branching is exhaustive. Every step consumes two cells.

[The implementation](source/pair.cpp) first tries shorter paths because impossibility for any subset already suffices. A positive result requires all paths. Its node limit aborts an inconclusive search. All 18 opening representatives and their 34 possible second moves fail, using 3,695,703 search nodes in total. The half-turn preserves the goals. An immediate matching after the opening would remain a matching after one response to Red, since every removed pair would contain a Blue stone. This also excludes commitment on turn one.

**Independent SAT encoding.** [A separate program](source/hex_sat.py) uses a Boolean variable for each of the 630 possible pairs and two occupancy variables per cell. At each cell, at most one of its occupancy variables and incident pairs may be true. Each crossing contributes a clause requiring a Blue stone or a selected pair within that crossing. Force the opening and Red reply, then permit at most one additional Blue cell. The constraint even allows Blue to omit that stone. Allowing extra Red occupancy cannot create solutions because it only removes pairing options.

CaDiCaL 1.9.5 and Glucose 4.2 each report unsatisfiability for all 36 openings under the displayed reply rule. This covers 1,224 possible second moves. As positive controls, both accept all 67 table branches with exactly the specified pairs. The engines share one encoding. The exhaustive pair search provides a separate check without a SAT solver.

## 5. Interpretation and reproduction

The exact value is the worst-case turn for committing to a matching. A different strategy could make simple decisions without ever exhibiting such a matching. The calculation leaves open whether fewer than 18 table rows suffice. It makes no claim about the fastest win, the shortest winning path or an efficient strategy for every square board.

From the source directory, run the commands below with Python 3.10 or later, a C++17 compiler and Node.js 18 or later.

```sh
python3 -BS hex_positive.py
python3 -BS replay.py
```

The [source guide](source/README.md) gives the optional SAT replay. [The recorded output](source/replay.txt) includes the damaged-card control and tests of the browser logic with display stubs. No external solver service is used. These are reproducible computational checks, without proof-assistant certification or external peer review.
