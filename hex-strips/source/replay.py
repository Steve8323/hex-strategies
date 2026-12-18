"""Serial checks for strip bounds. Regenerate with --rebuild."""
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
        if f.suffix in (".c", ".cpp", ".py", ".z"):
            shutil.copy(f, folder / f.name)
    py('lower.py')
    run('c++','-std=c++17','-O3','seven.cpp','-o','seven')
    result = subprocess.check_output(['./seven'], cwd=folder)
    assert result == (here/'seven.txt').read_bytes()
    print('Matched',len(result.splitlines()),'second replies',flush=True)
    compile_c('lower')
    py('strip.py')
    compile_c('nine')
    run('./nine', '7','9','10','10')
    py('verify.py')
    if '--rebuild' in sys.argv:
        compile_c('upper')
        compile_c('ten')
        for h,w,k,cap in [(5,6,7,6),(5,7,6,6),(6,7,9,8),(6,8,8,8),(7,10,10,10)]:
            program = './ten' if h == 7 else './upper'
            result = subprocess.check_output([program,*map(str,(h,w,k,cap))],cwd=folder)
            assert result == zlib.decompress((here/f'{h}x{w}.proof.z').read_bytes())
        print('All regenerated trees match')

if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Enable assertions")
    with TemporaryDirectory() as temp:
        check(Path(temp))
