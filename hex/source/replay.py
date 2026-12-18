"""Rebuild both tables and audit the strategy, one job at a time."""
from pathlib import Path
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent
def run(*args):
    subprocess.run(args, check=True, cwd=here)

if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Please enable Python assertions.")
    run(sys.executable, "-BS", "hex_positive.py")
    with tempfile.TemporaryDirectory() as folder:
        program = Path(folder).resolve() / 'pair'
        run('c++', '-O2', '-std=c++17', 'pair.cpp', '-o', program)
        run(sys.executable, "-BS", "pairing.py", program)
    run("node", "viewer_test.js")
    if "--sat" in sys.argv:
        for backend in ["cadical195", "glucose42"]:
            run(sys.executable, "-B", "hex_sat.py", backend)
