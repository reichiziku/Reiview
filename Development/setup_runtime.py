"""Create an isolated portable runtime from a standard Windows CPython installation."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

if sys.platform != 'win32' or sys.version_info[:2] != (3, 12) or sys.maxsize < 2**32:
    raise SystemExit('Use Windows x64 CPython 3.12')
root = Path(__file__).resolve().parents[1]
base = Path(sys.base_prefix)
dest = root / 'runtime'
if dest.exists():
    raise SystemExit('A runtime already exists. Use a fresh checkout to rebuild.')
ignore = shutil.ignore_patterns('__pycache__', 'test', 'tests', 'site-packages',
    'idlelib', 'tkinter', 'ensurepip', 'turtledemo', 'venv', '_tkinter*',
    'tk86*', 'tcl86*', '*.pyc')
with tempfile.TemporaryDirectory(dir=root) as work:
    target = Path(work) / 'runtime'
    target.mkdir()
    for name in ['python.exe','python312.dll','python3.dll','vcruntime140.dll','vcruntime140_1.dll','LICENSE.txt']:
        shutil.copy2(base/name, target/name)
    for name in ['DLLs', 'Lib']:
        shutil.copytree(base/name, target/name, ignore=ignore)
    subprocess.run([sys.executable,'-m','pip','install','--only-binary=:all:',
        '--no-compile','--target',str(target/'packages'),'-r',str(root/'requirements.txt')],check=True)
    (target/'python312._pth').write_text('.\nDLLs\nLib\npackages\n../app\n',encoding='ascii')
    subprocess.run([str(target/'python.exe'),'-B','-c','import numpy, OpenImageIO, PyOpenColorIO'],check=True)
    target.rename(dest)
