# Hex strategies

Path length versus speed, sharp strip thresholds and a playable 6×6 strategy with a matching lower bound.

Steven Hou · December 18, 2026 · [Game Theory Suite](https://stevehou.com/work/game-theory/2026-12-18) · [All repositories](https://github.com/Steve8323/game-theory-suite) · [Research process](https://github.com/Steve8323/game-theory-suite/blob/main/method.md)

### [Short paths and fast wins in 5×5 and 6×6 Hex](hex-speed/paper.md)

On 5×5, Blue can win in seven turns. Guaranteeing a path of six stones takes eight turns. On 6×6, one policy meets both optimal bounds.

[Web paper](https://stevehou.com/work/game-theory/2026-12-18/hex-speed) · [PDF](hex-speed/paper.pdf) · [Source](hex-speed/source/)

From the repository root, run the following in a POSIX shell.

```sh
(cd hex-speed && cd source && python3 -BS replay.py)
```

### [Ten turns to cross seven rows of Hex](hex-strips/paper.md)

Ten Blue moves suffice exactly when the board is at least ten columns wide. Packing these defenses gives a lower bound for every square size.

[Web paper](https://stevehou.com/work/game-theory/2026-12-18/hex-strips) · [PDF](hex-strips/paper.pdf) · [Source](hex-strips/source/)

From the repository root, run the following in a POSIX shell.

```sh
(cd hex-strips && cd source && python3 -BS replay.py)
```

### [When can Blue commit to a pairing in 6×6 Hex?](hex/paper.md)

Open at d3. After 34 of the 35 possible replies, Blue can commit to fixed pairs on turn two. Red can force Blue to wait until turn three under this rule.

[Web paper](https://stevehou.com/work/game-theory/2026-12-18/hex) · [PDF](hex/paper.pdf) · [Source](hex/source/)

From the repository root, run the following in a POSIX shell.

```sh
(cd hex && cd source && python3 -BS replay.py)
```

These are AI-assisted research preprints with internal checks. The papers identify earlier work and state the scope of the contributions. Neither publication priority nor external peer review is claimed.

## Reproduction

Use Python 3.12 with assertions enabled. Some checks use a C11 or C++17 compiler with Clang or GCC extensions and Node.js 22 or later. Individual papers give the exact requirements. Commands above test the main certificates. Larger table rebuilds, optional solvers and independent comparisons are documented separately where applicable. Checks on sample inputs do not certify the infinite induction steps. Those require the proofs.

To check the files on macOS, run `shasum -a 256 -c SHA256SUMS` from this repository. On Linux use `sha256sum -c SHA256SUMS`.

## Reuse

See [LICENSE](LICENSE) for the MIT software license and CC BY 4.0 terms for the text and original data. Please cite the specific paper and revision you used.
