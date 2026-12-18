# Reproducing the 6×6 matching result

[Play offline](play.html) or read [the card](card.md). The entry point for full regeneration is [replay.py](replay.py). Python 3.10+, Node.js 18+ and a C++17 compiler named `c++` with GCC or Clang bit-count intrinsics suffice for the default. Keep assertions enabled.

```sh
python3 -BS replay.py
```

This runs the independent endpoint check, compiles the search in a temporary directory, regenerates the rules, compares them with the JSON and Markdown and runs the actual viewer logic with display stubs. The exact opening and obstructing Red replies are inputs to the negative tests. No generated executable needs to be trusted.

For optional solver checks, use a fresh environment. The [recorded run](replay.txt) used Python 3.12 and python-sat 1.9.dev27.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install 'python-sat==1.9.dev27'
.venv/bin/python -B replay.py --sat
```

The external library and its solvers are separate dependencies. The two SAT runs use a common encoding and produce solver answers, without standalone unsatisfiability traces.

## How the table was built

- [pair.cpp](pair.cpp) enumerates chordless crossings and searches for disjoint pairs. It aborts if its per-query budget runs out.
- [pairing.py](pairing.py) tries Blue responses in a fixed order for each Red cell. It deletes redundant pairs and reuses a row for any Red reply outside its required cells. It removes rows whose omission preserves coverage, then assigns overlapping cases to the first remaining row. This is a reduction heuristic. There is no optimality claim for the number of rows.
- [pairing.json](pairing.json) stores two arrays of rules. A rule is an array containing the allowed Red cells, Blue’s reply and the pairs. Numbers start at 0 in row-major order.
- [hex_positive.py](hex_positive.py) checks the printed card by independent Blue reachability. [hex_sat.py](hex_sat.py) independently checks that turn two is insufficient.
- [viewer_test.js](viewer_test.js) tests every immediate pair reply on all 67 branches. To test the visual interface open [play.html](play.html) in a browser.
