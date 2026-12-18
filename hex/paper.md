# Blue sometimes needs its third turn to commit to fixed pairs in 6×6 Hex

In 6×6 Hex without swap, Blue can always commit to a fixed winning list of cell pairs by its third turn, and against every opening Red has a reply that rules out committing on the second. Both halves are computer-assisted.

[Play as Red](source/play.html) · [Read the 18 rules](source/card.md) · [Reproduce the calculation](source/README.md)

## An example

Blue starts and connects top to bottom. Red connects left to right. Columns a–f increase rightwards and rows 1–6 increase downwards. A cell's downward neighbors are in the same column and one column to the left. Cells sharing a horizontal edge in a row are also neighbors.

Take the line **d3, d4, c4, e4**. The reply card tells Blue to play **a5** and then guard seven pairs.

| Pair | First endpoint | Second endpoint |
|---|---|---|
| A | c1 | d1 |
| B | e1 | c2 |
| C | f1 | c3 |
| D | d2 | e2 |
| E | b4 | c6 |
| F | b5 | c5 |
| G | a6 | b6 |

If Red plays c6, Blue plays b4, so Red never owns all of E. Each of the 128 ways to pick one endpoint per pair, together with d3, c4 and a5, connects Blue's two edges.

## Why a list of pairs wins

Immediately after a Blue turn, a **matching certificate** is a collection of disjoint pairs of vacant cells such that every left-to-right path either meets a Blue stone or contains both cells of at least one listed pair. Paired cells need not be adjacent, and some vacant cells may stay unpaired.

Blue then plays by rote. When Red touches a fresh pair, Blue takes its other member. A pair in which Blue already owns a member is retired. On a spare turn Blue takes any free cell and retires its pair if it has one. Red never occupies both members of a pair, so Red never completes a path. The [Hex theorem](https://sites.ualberta.ca/~hayward/papers/Elsevier.pdf) says a full board has a crossing, so Blue wins.

The **commitment time** of a policy is the latest Blue turn, counting the opening, by which Blue can announce a certificate against every Red line. A completed Blue crossing allows an empty list.

**Theorem.** The minimum commitment time on the 6×6 board is three. The lower bound concerns this specific kind of certificate.

That d3 wins is classical. [Hayward's 6×6 analysis, §1.1](https://webdocs.cs.ualberta.ca/~hayward/396/6x6open.pdf#page=1) gives an explicit d3 strategy, and [Arneson, Hayward and Henderson, §2](https://webdocs.cs.ualberta.ca/~hayward/papers/solve.beyond.pdf#page=2) recount earlier solutions of all openings. The new question is how early Blue can commit to a fixed pairing.

## Three turns suffice

Blue opens d3. Against 34 of the 35 replies, Blue's second stone comes with a certificate. Against d4, Blue plays c4, waits for Red's next move, places its third stone and only then commits.

The [reply card](source/card.md) has eight rules for the 34 immediate cases and ten for the 33 replies after d3, d4, c4. A rule gives one Blue stone and one pair list for every Red cell in its first column. The verification checks that the listed Red cells partition both sets, that each Blue move is vacant, and that every endpoint is vacant and appears once. Two independent tests then establish the guarantee, and neither relies on the search that found the table.

### Test by Red crossings

Every crossing contains an inclusion-minimal one. Such a path starts on the left, never revisits that edge, stops at its first visit to the right, and has no chord between nonconsecutive vertices, since otherwise a shorter subpath or shortcut would suffice. Depth-first extension under these conditions yields 3,848 distinct cell sets. [The path checker](source/pairing.py) tests the matching condition on all of them.

### Test by Blue endpoint choices

For each of the 18 rules, [a separate checker](source/hex_positive.py) adds one member of each pair to Blue's fixed stones in every possible way and tests connectivity directly. That is 267,392 selections, summed once per rule. Extra Blue stones can only help. The checker reads the printed card and compares it with the machine-readable table and the viewer data. As a control, removing the first pair from the first rule produces a failing selection.

## Two turns are too few

Number the cells 0 through 35 in row-major order, so a1 is 0, d3 is 15 and d4 is 21. If the opening number is at least 18, rotate the board a half turn, which preserves both goals. Red then replies as follows and rotates back.

| Blue opening | Red reply |
|---|---|
| 11 or 14 | 20 |
| 13 | 7 |
| 15 | 21 |
| Any other opening from 0 to 17 | 15 |

After any second Blue move, discard the paths that meet Blue and erase Red's cell from each surviving path's available cells. The erased cell stays on the path but cannot be paired. A certificate exists exactly when disjoint pairs can be chosen so that each residual set contains a whole pair.

### Exhaustive pair search

Pick a residual set of minimum size. If no sets remain, the chosen pairs work. If the minimum is below two, completion is impossible. Otherwise branch over every pair inside that set, remove the sets containing it, delete both endpoints from the rest, and recurse. Any successful matching must use some pair inside the selected set, so the branching is exhaustive, and each step consumes two cells.

[The implementation](source/pair.cpp) tries shorter paths first, because impossibility for a subset of paths already suffices. A positive result would need all paths. A node limit aborts any inconclusive search. All 18 opening representatives fail against each of their 34 possible second moves, using 3,695,703 search nodes in total.

Turn one is excluded too. A certificate announced after the opening would remain one after Blue's response to Red, since every removed pair would contain a Blue stone.

### Independent SAT check

[A separate program](source/hex_sat.py) uses one Boolean variable for each of the 630 possible pairs and two occupancy variables per cell. At each cell, at most one of its occupancy variables and incident pairs may be true. Each inclusion-minimal left-to-right crossing gives a clause requiring a Blue stone or a selected pair inside it. The opening and Red's reply are forced, and at most one more Blue cell is allowed, so Blue may even omit it. Extra Red occupancy cannot create solutions because it only removes pairing options.

CaDiCaL 1.9.5 and Glucose 4.2 each report unsatisfiability for all 36 openings under the reply rule, covering 1,224 second moves. As positive controls, both accept all 67 table branches with exactly the specified pairs. The two engines share one encoding, and the pair search is a check that uses no SAT solver.

## Limits

The value three is the worst-case turn for committing to a matching certificate, that is, to a fixed list of pairs. This paper leaves open whether fewer than 18 rules suffice. The calculation gives no efficient strategy for every square board.

## Reproduction

From the source directory, with Python 3.10 or later, a C++17 compiler that provides the GCC/Clang bit-count builtins and Node.js 18 or later, run

```sh
python3 -BS hex_positive.py
python3 -BS replay.py
```

The [source guide](source/README.md) gives the optional SAT replay. [The recorded output](source/replay.txt) includes the damaged-card control and tests of the browser logic with display stubs. No external solver service is used. These are reproducible computational checks without proof-assistant certification.
