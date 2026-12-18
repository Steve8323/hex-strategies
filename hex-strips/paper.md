# How wide must seven-row Hex be to force a win in ten turns?

**On seven rows Blue can force a win within ten turns exactly when the width is at least ten, and at no width, finite or infinite, can Blue force a win in nine.**

[Reproduce the calculations](source/README.md) · [Inspect the seven-row replies](source/seven.txt) · [Read the recorded checks](source/replay.txt)

## The puzzle

Blue starts and connects the top row to the bottom. Red tries to prevent that crossing. There is no swap. Columns can be finite or indexed by all integers. In the usual sloping grid a step down stays in the same column or decreases the column by one, and horizontal steps are also allowed. Count all Blue turns, including stones outside the final connection. Write δ(h,w) for the fewest turns in which Blue can guarantee a win on h rows of width w, with infinity if Blue cannot force a win.

On a 7×9 board Blue cannot force a win by turn ten. Add one column, open at row 3, column 7 (counting from 1), and ten turns suffice. Add infinitely many more columns and the answer is still ten.

**Theorem.** δ(7,w) = 10 for every w ≥ 10, including unlimited width, and δ(7,w) ≥ 11 for w ≤ 9.

## A fast win has almost no slack

Extra width stops helping because a fast forced win has almost no slack. To win by turn nine on seven rows, Blue's crossing may use at most two cells beyond the seven it must have. Once three Blue stones are down, six turns remain, so every crossing still in reach passes through at least one of those stones and is nearly straight. Every threat then lives close to a Blue stone. Widely separated groups of stones create threats that cannot interact, and such a group can be translated to the separation bounds stated below while preserving the residual target game. The infinite strip therefore reduces to a finite list of positions, which a computer search settles.

The first stone splits the proof. An opening off the middle row sits near an edge of a six-row band, where a six-row defense already costs Blue nine turns and the seventh row costs one more. Only the middle opening needs a seven-row search.

## Tools for the lower bound

### The target game

A target is the set of still vacant cells needed to complete a particular crossing. Delete any target hit by Red or requiring more cells than Blue has turns left. It can never become viable again. A Blue move removes its cell from every target and reduces the budget. Red removes all targets containing its chosen cell. Moves beyond the union of live targets are no better than using any live cell and ignoring its extra benefit.

Blue succeeds on an empty target and fails on an empty family. A singleton wins immediately with Blue to play. Red must take a unique singleton cell and cannot stop two distinct ones. Otherwise the search recurses over Blue choices, requiring a successful Red defense for every choice.

The search also uses a potential test. Give a target missing k cells weight 2⁻ᵏ. At a Red turn a total below one ensures a defense. Red takes a cell of greatest incident weight. Since only deletions occur on this turn, the increase from Blue's next move cannot exceed the removed weight, so a sum below one persists and excludes completion. At a Blue turn a sum below one half suffices, since the next move can at most double it. The comparisons use scaled integers.

### Geometry of short paths

Index rows from zero. Put u = 2 × column + row, translated so that Blue's opening A has u = 0. Legal cells have constant parity of row + u. Downward steps change u by ±1, lateral steps by ±2. Cells are written (row,u).

Only inclusion-minimal crossings matter. Such a path has no chord and visits each terminal row only once. In the infinite-strip denials there are at most two cells beyond the height. An upward step would consume the entire excess and leave no lateral steps, and at the first reversal the cells before and after are equal or adjacent, contradicting minimality. Thus downward and lateral steps suffice. The template counts up to translation are small.

| Rows | Path size h | Size h + 1 | Size h + 2 |
|---|---:|---:|---:|
| 4 | 8 | Unneeded | Unneeded |
| 5 | 16 | 24 | Unneeded |
| 6 | 32 | 64 | 112 |
| 7 | 64 | 160 | 320 |

### Bands add

Split the rows into contiguous bands. A crossing must cross each band separately. To see this, follow it until it first reaches the bottom row of the band and take the suffix beginning at the last preceding visit to the band's top row. For a single row it suffices to visit it. Red always replies in the band just played, running separate defenses there, so the turn budgets add. A defensive move outside a finite width can be replaced by a spare move inside, since the omitted cell is unavailable to Blue anyway. An already occupied defensive cell can likewise be replaced by any free cell. A filled band requires no further replies.

## Openings off the middle row

[The local checker](source/lower.py) verifies three defenses at any width.

- On four rows Red can deny four turns regardless of the opening.
- On five rows Red can deny six turns if Blue opens in the outer two rows at either end.
- On six rows Red can deny eight turns under the same opening condition.

On seven rows, any opening outside the middle row is within two rows of an edge of either the first six or the last six rows. The six-row defense there forces nine turns, and the remaining row needs another. So nine turns fail for these openings.

By rotation it suffices to test A in row 0 or 1. On four rows every relevant path contains A. On five and six rows Red first plays B = (2,0) if A is in row 0 and B = (0,1) otherwise.

**Five rows.** After the second Blue move C, four turns remain. Every feasible crossing contains A or C. If |u(C)| exceeds 8, only five-cell paths through one of these two anchors remain. Their supports have radii at most four, so they are disjoint, and B cannot hit the distant group. Testing through distance ten covers both legal parities of the distant case.

**Six rows.** Red's next reply E is specified by the function `second` in [lower.py](source/lower.py). Apart from its finite exception table, E lies two rows from C toward the opposite half with u unchanged. For A in row 0, reflection of u permits nonnegative u(C). After the third Blue move D, five turns remain. A path containing one, two or three Blue anchors has horizontal span at most 5, 7 or 9 respectively.

**Distant moves on six rows.** If D is more than 12 units from both A and C in u, paths using it are five steps across, disjoint from the other supports, and miss B and E. One distant D per row suffices. If the distance between A and C exceeds 24, D can be near at most one. That group's paths stay within 17 of its anchor, the other group's within five, and E uses the default rule. Translating the distant group to separation 25 or 26 of the same parity preserves the game. Hence the finite ranges in the checker cover the unrestricted strip.

The check covers 2, 101 and 27,619 starting cases for the three heights.

## The middle opening

Set A = (3,0). Red plays B = (2,1). For the next Blue cell C, the [response table](source/seven.txt) gives Red's reply E. Each row lists the row and u coordinate of C followed by those of E. [The seven-row program](source/seven.cpp) constructs this table and checks the residual defense for every possible third Blue stone D, up to the reductions below.

To win by turn nine, Blue now has six turns left. Every feasible crossing uses at least one of A, C and D. If it uses one, two or three of them, its size is at most 7, 8 or 9, so its u-span is at most 6, 8 or 10. The program lists paths through A or C, adds the seven-cell paths through D alone, deletes Red hits and removes the three Blue cells before running the target game.

**Bounding D.** If D lies farther than 14 from both 0 and u(C), a path through D can use no other anchor. Its radius is at most six and it misses both Red stones, since E is within eight of either 0 or u(C). It cannot intersect the remaining groups of paths, of radius at most eight. One far representative of each row suffices. Otherwise the program checks every legal D within 14 of either anchor.

**Bounding C.** If |u(C)| exceeds 28, A and C cannot occur together and D is close to at most one of them. A group with a nearby D stays within 20 of its anchor, accounting for the 14-unit distance and a six-unit radius around D. The other group stays within six. Each defensive stone is within eight of its own anchor, so no interaction crosses the separation. Translate the C group and any nearby E and D to separation 29 or 30 with the same sign and parity. This also handles a far D by the previous reduction. There are 211 legal representatives for C.

The search checked 33,379 residual cases, including trials preceding the accepted choices of E, and visited 2,629,007 Blue nodes. No artificial bound on the width is needed. Combined with the previous section, this excludes nine turns on the entire strip, and by the replacement rule for bands on every finite width as well.

## Ten turns at width ten and no narrower

The winning strategy is stored as a rooted tree of Blue moves. The support of a subtree is the union of all cells used in it. [The verifier](source/verify.py) requires the children's supports at every internal node to have empty intersection. For any Red move some child therefore avoids it on every future line, and earlier avoided cells stay excluded by containment. The checker rejects repeated Blue moves and tests the first top-to-bottom connection on every branch by breadth-first search. Red cannot connect first because every left-to-right crossing meets the future Blue crossing. The [7×10 tree](source/7x10.proof.z) meets a deadline of ten Blue turns on 1,363,730 terminal branches.

Any wider board contains this window, and a Red move outside it misses all supports. Conversely a successful strategy on a narrower board could be used inside a wider window, so it suffices to exclude ten turns at width nine.

[The 7×9 checker](source/nine.c) does so against 5,084 induced paths, enumerating all six step directions and using half-turn symmetry for the opening. In addition to the target rules above, it skips Red replies outside the support of an already successful continuation, since such a reply cannot refute that continuation. Cache hits compare both full stone sets and the remaining turns. Node limits abort with an error. The completed denial visited 39,592,801 uncached Blue states. This proves the theorem.

## Secondary results

### Five and six rows

The same methods give the smallest width at which the unlimited-width time is attained. All larger widths have that same time.

| Rows | δ at unlimited width | Least width | Optimal opening in this window, row and column from 1 |
|---|---:|---:|---|
| 5 | 6 | 7 | (3,4) |
| 6 | 8 | 8 | (3,5) |
| 7 | 10 | 10 | (3,7) |

At one column less, δ(5,6) = 7 and δ(6,7) = 9.

The lower bounds come from bands. For five rows, take four rows and a single row. For six, after seeing the opening choose the top or bottom five rows so that the opening lies within two rows of an edge of the chosen band. That band needs seven turns and the remaining row needs one. [The finite checker](source/strip.py) and [its target recursion](source/lower.c) exclude six turns on 5×6 and eight turns on 6×7, with 146 and 758 targets respectively. The verified strategy trees supply the upper bounds.

| Board | Blue deadline | Terminal branches |
|---|---:|---:|
| [5×6](source/5x6.proof.z) | 7 | 947 |
| [5×7](source/5x7.proof.z) | 6 | 606 |
| [6×7](source/6x7.proof.z) | 9 | 43,112 |
| [6×8](source/6x8.proof.z) | 8 | 21,011 |
| [7×10](source/7x10.proof.z) | 10 | 1,363,730 |

On an infinite strip of five or six rows, an outer opening costs exactly one extra Blue turn. The lower bound is the defense above. For the upper bound, Blue spends that turn on the specified cell, waits for Red's reply and starts the central strategy in a disjoint window, wherever Red replied.

### Every board

Write h = 7q + r with 0 ≤ r ≤ 6. Applying the seven-row bound to q bands and the smaller bounds to the remainder gives δ(h,w) ≥ 10q + g(r) at every width.

| r | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| g(r) | 0 | 1 | 2 | 3 | 5 | 6 | 8 |

Blue therefore needs at least 20 turns on 14×14 and at least 30 on 21×21. The lower limit of δ(n,n)/n is at least 10/7, which does not determine its growth rate.

## Prior work

[Casco, Pacifico and Sanhueza, §6](https://arxiv.org/pdf/2607.28138v1#page=13) ask for the five-row unlimited-width time. [Campbell, Theorem 17](https://math.colgate.edu/~integers/eg2/eg2.pdf#page=10) gives a square-board time lower bound by partitioning into four-row bands. We apply the same partition principle with a stronger local defense. [Stromquist's result on path lengths](https://math.colgate.edu/~integers/hg5/hg5.pdf#page=2) concerns the number of stones in a connection, whereas the time bounds here count additional moves too.

## Reproduction and limits

Run the following in the source directory with Python 3.10+, a C11 compiler and a C++17 compiler supporting unsigned 128-bit integers and GCC or Clang bit-count builtins.

```sh
python3 -BS replay.py --rebuild
```

[The source guide](source/README.md) explains the independent checks and [the replay log](source/replay.txt) records the figures above.

This is a computer-assisted argument. Its infinite-width conclusions depend on the distance reductions in addition to the finite calculations. The argument gives δ(7,9) ≥ 11 and leaves the exact value undetermined.
