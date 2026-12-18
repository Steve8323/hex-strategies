# Hex strategies

Without swap, Blue can force a 5×5 win within seven turns. A path of at most six stones takes eight to guarantee. On 6×6, Blue can commit to fixed pairs by turn three.

Steven Hou · December 18, 2026 · [Game Theory Suite](https://stevehou.com/work/game-theory/2026-12-18) · [All repositories](https://github.com/Steve8323/game-theory-suite) · [Research process](https://github.com/Steve8323/game-theory-suite/blob/main/method.md)

### [In 5×5 Hex, guaranteeing a six-stone path takes an extra turn](hex-speed/paper.md)

In 5×5 Hex without swap, first player Blue can force a win in 7 turns, but guaranteeing a connecting path of at most 6 stones takes 8 turns.

[Web paper](https://stevehou.com/work/game-theory/2026-12-18/hex-speed) · [PDF](hex-speed/paper.pdf) · [Source](hex-speed/source/)

From the repository root, run the following in a POSIX shell.

```sh
(cd hex-speed && cd source && python3 -BS replay.py)
```

### [How wide must seven-row Hex be to force a win in ten turns?](hex-strips/paper.md)

On seven-row Hex with no swap, first player Blue can force a top-to-bottom win within ten Blue turns exactly when the width is at least ten, and never within nine.

[Web paper](https://stevehou.com/work/game-theory/2026-12-18/hex-strips) · [PDF](hex-strips/paper.pdf) · [Source](hex-strips/source/)

From the repository root, run the following in a POSIX shell.

```sh
(cd hex-strips && cd source && python3 -BS replay.py)
```

### [Blue sometimes needs its third turn to commit to fixed pairs in 6×6 Hex](hex/paper.md)

In 6×6 Hex without swap, Blue opening d3 can always announce a fixed winning list of cell pairs by its third turn, and Red can prevent any such list on turn two.

[Web paper](https://stevehou.com/work/game-theory/2026-12-18/hex) · [PDF](hex/paper.pdf) · [Source](hex/source/)

From the repository root, run the following in a POSIX shell.

```sh
(cd hex && cd source && python3 -BS replay.py)
```

## Status

These are AI-assisted research preprints with internal checks. Each paper identifies earlier work and states the scope of its contribution. Neither publication priority nor external peer review is claimed.

## Reproduction

Use Python 3.12 with assertions enabled. Some checks use a C11 or C++17 compiler with Clang or GCC extensions and Node.js 22 or later. Each paper gives its exact requirements. The commands given for each paper test the main certificates. Larger table rebuilds, optional solvers and independent comparisons are documented separately where applicable. Checks on sample inputs do not certify the infinite induction steps. Those require the proofs.

To check the files on macOS, run `shasum -a 256 -c SHA256SUMS` from this repository. On Linux use `sha256sum -c SHA256SUMS`.

## Reuse

See [LICENSE](LICENSE) for the MIT software license and CC BY 4.0 terms for the text and original data. Please cite the specific paper and revision you used.
