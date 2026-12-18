"""Check square Hex results. Regenerate with --rebuild."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil, subprocess, sys, zlib

here = Path(__file__).resolve().parent
def check(folder):
    def run(*args):
        subprocess.run(args, check=True, cwd=folder)
    def py(*args):
        run(sys.executable, '-BS', *args)
    def compile_c(stem):
        run("cc", "-std=c11", "-O3", stem+".c", "-o", stem)
    for f in here.iterdir():
        if f.suffix in (".c", ".py", ".z"):
            shutil.copy(f, folder / f.name)
    shutil.copytree(here / 'openings', folder / 'openings')
    py("five.py")
    py("verify.py")
    py("chords.py")
    py("openings/check.py")
    compile_c('lower')
    py('lower.py')
    compile_c('block')
    run('./block')
    if '--rebuild' in sys.argv:
        compile_c('upper')
        py('verify.py','--check-build')
        py('openings/find.py')
        for f in (here / 'openings').glob('*.z'):
            assert zlib.decompress(f.read_bytes()) == zlib.decompress((folder/'openings'/f.name).read_bytes())
        print('All regenerated trees match')

if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Enable assertions")
    with TemporaryDirectory() as temp:
        check(Path(temp))
