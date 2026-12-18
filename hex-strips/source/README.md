# Reproducing the strip calculations

Run serially from this directory using Python 3.10 or later. The commands require C11 and C++17 compilers named `cc` and `c++`, with GCC or Clang builtins and unsigned 128-bit integers. Leave assertions enabled.

```sh
python3 -BS verify.py
python3 -BS replay.py
python3 -BS replay.py --rebuild
```

The first command only verifies positive certificates, using Python’s standard library. The second also checks all lower bounds and reconstructs the second-reply table. The last adds regeneration of all five Blue trees and requires byte equality after decompression. The driver uses a temporary folder. See [the recorded run](replay.txt).

- [lower.py](lower.py) checks the local defenses for heights four through six. Its separate finite cuts check belongs to the intermediate bound used during discovery. The seven-row argument needs only the local defenses.
- [seven.cpp](seven.cpp), run without arguments, searches for the replies in [seven.txt](seven.txt). Each row gives the second Blue cell and then the second Red cell, each in zero-based row and translated horizontal coordinate. The program checks the residual game for each representative.
- [strip.py](strip.py) selects finite targets for [lower.c](lower.c). [nine.c](nine.c) tests the larger 7×9 denial.
- [upper.c](upper.c) generates the smaller Blue trees and [ten.c](ten.c) the 7×10 tree. The latter searches selected opening candidates. The generator does not have to find every winning opening for a positive certificate.
- [verify.py](verify.py) reads all five zlib-compressed trees. A node starts with byte 33 plus the zero-based row-major Blue cell number. A space closes the node after all child nodes. The independent traversal checks legal Blue moves, full coverage of Red moves, first connection, move limit and shortest crossing on each terminal branch.
