# Square Hex reproduction

Use Python 3.10+ and a C11 compiler named `cc` supporting GCC or Clang builtins. Keep assertions enabled. No third-party package is needed.

```sh
python3 -BS five.py
python3 -BS replay.py
python3 -BS replay.py --rebuild
```

The first command checks the 5×5 tradeoff with only the two 5×5 proof streams. The second checks all positive and negative results. The last adds regeneration and compares the raw trees inside each zlib stream. The driver uses a temporary build folder. See [replay.txt](replay.txt) for a recorded regeneration including compiler-program diagnostics.

## Following a strategy

The [tree verifier](verify.py) accepts a board label and a sequence of Red cells numbered from zero in row-major order. It prints every Blue move including the next one. For the two example lines and an example on 6×6 use

```sh
python3 -BS verify.py --play 5x5-short 3 2 8 7 22 21
python3 -BS verify.py --play 5x5-short 3 4
python3 -BS verify.py --play 6x6 0
```

## Source map

- [upper.c](upper.c) searches for Blue strategies and emits preorder trees. Each node starts with byte 33 plus the cell index and ends with a space after its children. [verify.py](verify.py) checks coverage and distance without using the search code. [chords.py](chords.py) also checks every inclusion-minimal crossing.
- [five.py](five.py) independently proves the 5×5 result, with a different graph representation and no potential pruning.
- [lower.py](lower.py) enumerates finite targets. [lower.c](lower.c) checks deadline denials. [block.c](block.c) checks path denials with a separate recursion. A node budget causes an explicit failure if exceeded.
- [openings/find.py](openings/find.py) and [openings/check.py](openings/check.py) generate and verify the additional 5×5 opening data. Their byte format uses one plus the cell index and zero to end a node. The generator writes the streams beside itself. The replay driver runs it only in a temporary copy.
