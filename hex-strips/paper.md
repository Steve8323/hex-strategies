# Ten turns to cross seven rows of Hex

**On seven rows Blue can force a win in ten turns exactly when the width is at least ten.** No wider board lets Blue improve to nine, even with infinitely many columns. A defense on each seven-row band then forces at least 20 Blue turns on 14×14 and at least 30 on 21×21.

[Reproduce the calculations](source/README.md) · [Inspect the seven-row replies](source/seven.txt) · [Read the recorded checks](source/replay.txt)

## 1. How width changes the winning time

Blue starts and connects the top row to the bottom. Red tries to prevent that crossing. Columns can be finite or indexed by all integers. There is no swap. In the usual sloping grid a step down stays in the same column or decreases the column by one. Horizontal steps are also allowed. Count all Blue turns, including stones outside the final connection. Write δ(h,w) for the fewest turns in which Blue can guarantee a win on h rows of width w. If Blue cannot force a win, use infinity.

**Theorem 1.** For each height in the table, the third column is the smallest width at which the unlimited-width time is attained. All larger widths have that same time.

| Rows | δ at unlimited width | Least width | Optimal opening in this window, row and column from 1 |
|---|---:|---:|---|
| 5 | 6 | 7 | (3,4) |
| 6 | 8 | 8 | (3,5) |
| 7 | 10 | 10 | (3,7) |

At one column less, δ(5,6) = 7 and δ(6,7) = 9. The argument gives δ(7,9) ≥ 11. We leave its exact value undetermined.

[Casco, Pacifico and Sanhueza, §6](https://arxiv.org/pdf/2607.28138v1#page=13) ask for the five-row unlimited-width time. [Campbell, Theorem 17](https://math.colgate.edu/~integers/eg2/eg2.pdf#page=10) gives a square-board time lower bound by partitioning into four-row bands. We apply the same partition principle with a stronger local defense. [Stromquist’s result on path lengths](https://math.colgate.edu/~integers/hg5/hg5.pdf#page=2) concerns the number of stones in a connection. The time bounds proved here count additional moves too.

## 2. A consequence on every board

Write h = 7q + r, with 0 ≤ r ≤ 6.

**Theorem 2.** At every width, δ(h,w) ≥ 10q + g(r), where g is given below.

| r | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| g(r) | 0 | 1 | 2 | 3 | 5 | 6 | 8 |

A crossing must cross each contiguous band separately. To see this, follow it until it first reaches the bottom row of that band and take the suffix beginning at the last preceding visit to its top row. For a single row it suffices to visit it. Red always replies in the band just played, running separate defenses there. A move outside the finite width in a simulated defense can be replaced by a spare move inside, since the omitted cell is unavailable to Blue anyway. Already occupied defensive cells can likewise be replaced by any free cell. A filled band requires no further replies.

Apply the seven-row lower bound to q bands, then the smaller bounds proved below to the remainder. The turn budgets add. In particular the lower limit of δ(n,n)/n is at least 10/7. This does not determine its growth rate.

## 3. The finite search inside an infinite strip

The lower bounds use a target game. A target is the set of still vacant cells needed to complete a particular crossing. Delete any target hit by Red or requiring more cells than Blue has turns left. It can never become viable again. A Blue move removes its cell from every target and reduces the budget. Red removes all targets containing its chosen cell. Moves beyond the union of live targets are no better than using any live cell and ignoring its extra benefit.

Blue succeeds on an empty target and fails on an empty family. A singleton wins immediately with Blue to play. Red must take a unique singleton cell and cannot stop two distinct ones. Otherwise recurse over Blue choices, requiring a successful Red defense for every choice. The search also uses a potential test. Give a target missing k cells weight 2⁻ᵏ. At a Red turn a total below one ensures a defense. Red takes a cell of greatest incident weight. Since only deletions occur on this turn, the increase from Blue’s next move cannot exceed the removed weight. A sum below one therefore persists, excluding completion. At a Blue turn a sum below one half suffices since the next move can at most double it. The comparisons use scaled integers.

**Geometry.** For the rest of the proof index rows from zero. Put u = 2 × column + row, translated to give Blue’s opening A coordinate u = 0. Legal cells have constant parity of row + u. Downward steps change u by ±1, lateral steps by ±2.

Only inclusion-minimal crossings matter. Such a path has no chord and visits each terminal row only once. In our infinite-strip denials there are at most two cells beyond the height. An upward step would consume the entire excess and leave no lateral steps. At the first reversal the cells before and after are equal or adjacent, contradicting minimality. Thus downward and lateral steps suffice. The template counts up to translation are small.

| Rows | Path size h | Size h + 1 | Size h + 2 |
|---|---:|---:|---:|
| 4 | 8 | Unneeded | Unneeded |
| 5 | 16 | 24 | Unneeded |
| 6 | 32 | 64 | 112 |
| 7 | 64 | 160 | 320 |

## 4. The role of the first stone

[The local checker](source/lower.py) gives three defenses, at any width. On four rows Red can deny four turns regardless of the opening. On five rows Red can deny six turns if Blue opens in an outer two rows at either end. On six rows Red can deny eight turns under the same opening condition.

These imply unconditional lower bounds of six turns for five rows and eight turns for six rows. For five, take four rows and a singleton. For six, after seeing the opening choose the top or bottom five rows so that the opening lies within two rows of an edge of the chosen band. That band needs seven turns and the remaining row needs one.

Similarly, on seven rows any opening outside the middle row is within two rows of an edge of either the first six or the last six rows. The six-row defense there forces nine turns, and the remaining row needs another. Only the middle opening still needs a seven-row defense.

Here are the finite reductions behind the local checker. By rotation it suffices to test row 0 or 1 for the stated local claims. On four rows, every relevant path contains A. On five and six rows Red first plays B = (2,0) if A is in row 0 and B = (0,1) otherwise. Parenthesized cells here are (row,u).

- **Five rows.** After the second Blue move C, four turns remain. Every feasible target contains A or C. If the absolute value of u(C) exceeds 8, only five-cell paths through one of these two anchors remain. Their supports have radii at most four, so they are disjoint. B cannot hit the distant group. Testing through distance ten covers both legal parities of the distant case.
- **Six rows.** Red’s next reply E is specified by the function `second` in [lower.py](source/lower.py). Apart from its finite exception table, move two rows from C toward the opposite half with u unchanged. For A in row 0, reflection of u permits nonnegative u(C). After the third Blue move D, five turns remain. A path containing one, two or three Blue anchors has horizontal span at most 5, 7 or 9 respectively.
- **Distant moves.** If D is more than 12 units from both A and C in u, paths using it are five steps across, disjoint from the other supports, and miss B and E. One distant D per row suffices. If the distance between A and C exceeds 24, D can be near at most one. That group’s paths stay within 17 of its anchor, the other group’s within five. E uses the default rule. Translating the distant group to separation 25 or 26 of the same parity preserves the game. This proves that the finite ranges in the checker cover the unrestricted strip.

The check covers 2, 101 and 27,619 starting cases for the three respective heights.

## 5. The middle opening on seven rows

Set A = (3,0). Red plays B = (2,1). For the next Blue cell C, the [response table](source/seven.txt) gives E. Each row lists the row and u coordinate of C followed by those of E. [The seven-row program](source/seven.cpp) constructs this table and checks the residual defense for every possible third Blue stone D up to the reductions below.

To win by turn nine, Blue now has six turns left. Every feasible target uses at least one of A, C and D. If it uses one, two or three, its size is at most 7, 8 or 9, so its u-span is at most 6, 8 or 10. We list paths through A or C, adding the seven-cell paths through D alone. The program deletes Red hits and removes the three Blue cells before running the target game.

**Bounding D.** If D lies farther than 14 from both 0 and u(C), a target through D can use no other anchor. Its radius is at most six and it misses both Red stones, since E is within eight of either 0 or u(C). It cannot intersect the remaining target groups of radius at most eight. One far representative of each row suffices. Otherwise the program checks every legal D within 14 of either anchor.

**Bounding C.** If the absolute value of u(C) exceeds 28, A and C cannot occur together and D is close to at most one of them. A group with a nearby D stays within 20 of its anchor, accounting for the 14-unit distance and a six-unit radius around D. The other group stays within six. Each defensive stone is within eight of its own anchor, so no interaction crosses the separation. Translate the C group and any nearby E and D to separation 29 or 30 with the same sign and parity. This also handles a far D by the previous reduction. There are 211 legal representatives for C.

The search checked 33,379 residual cases, including trials preceding the accepted choices of E, and visited 2,629,007 Blue nodes. No artificial bound on the width is needed. Combined with the outer opening argument, this excludes nine turns on the entire strip.

## 6. Finite widths and the upper bounds

The positive strategies are stored as rooted trees of Blue moves. The support of a subtree is the union of all cells used in it. [The verifier](source/verify.py) requires the children’s supports at every internal node to have empty intersection. For any Red move some child therefore avoids it on every future line. Earlier avoided cells stay excluded by containment. The checker rejects repeated Blue moves and tests the first top-to-bottom connection on every branch by breadth-first search. Red cannot connect first because every left-to-right crossing meets the future Blue crossing.

| Board | Blue deadline | Terminal branches |
|---|---:|---:|
| [5×6](source/5x6.proof.z) | 7 | 947 |
| [5×7](source/5x7.proof.z) | 6 | 606 |
| [6×7](source/6x7.proof.z) | 9 | 43,112 |
| [6×8](source/6x8.proof.z) | 8 | 21,011 |
| [7×10](source/7x10.proof.z) | 10 | 1,363,730 |

Any wider board contains the corresponding window. A Red move outside it misses all supports. Conversely a successful strategy on a narrower board could be used inside the window. Thus it suffices to exclude the desired time on a board one column narrower than each displayed threshold.

[The finite checker](source/strip.py) and [its target recursion](source/lower.c) exclude six turns on 5×6 and eight turns on 6×7, with 146 and 758 targets respectively. [The 7×9 checker](source/nine.c) excludes ten turns against 5,084 induced paths, enumerating all six step directions and using half-turn symmetry for the opening. In addition to the target rules above, it skips Red replies outside the support of an already successful continuation. Such a reply cannot refute that continuation. Cache hits compare both full stone sets and the remaining turns. Node limits abort with an error. The completed denial visited 39,592,801 uncached Blue states.

These tests finish Theorem 1. On an infinite strip of five or six rows the cost of an outer opening is exactly one extra Blue turn. The lower bound is in Section 4. For the upper bound, spend that turn on the specified cell, wait for Red’s reply and start the central strategy in a disjoint window. This works regardless of where Red replies.

## 7. Reproduction

Run the following in the source directory with Python 3.10+, a C11 compiler and a C++17 compiler supporting unsigned 128-bit integers and GCC or Clang bit-count builtins.

```sh
python3 -BS replay.py --rebuild
```

[The source guide](source/README.md) explains the independent checks and [the replay log](source/replay.txt) records the figures above. This is a computer-assisted argument. Its infinite-width conclusions depend on the distance reductions, in addition to the finite calculations.
