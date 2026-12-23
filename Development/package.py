from pathlib import Path
import sys,zipfile,json,re
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'app'))
import history
version='1.0'
files=history.snapshot()
for name,content in files.items():
    if re.search(r'[\u0400-\u04ff]',content):raise ValueError(name)
if not history.baseline.exists():history.init()
original=json.loads(history.baseline.read_text('utf8'))
if original['version']!=version:
    history.record(True,'Freeze Reiview 1.0 with coral and ivory branding')
    archive=history.history/'Snapshots'/('release-'+original['version']+'.json')
    if archive.exists():raise FileExistsError(archive)
    history.baseline.rename(archive)
    history.init()
assert history.digest(files)==json.loads(history.baseline.read_text('utf8'))['hash']
dest=base/'Releases'/f'Reiview-{version}-Windows-x64.zip'
dest.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as out:
    if not (base/"runtime/python.exe").exists():raise FileNotFoundError("Run Development/setup_runtime.py first")
    for file in sorted((base/'runtime').rglob('*')):
        if not file.is_file() or '__pycache__' in file.parts or file.suffix=='.pyc':continue
        if file.suffix.lower()=='.exe' and file.name!='python.exe':continue
        if file.is_symlink() or not file.resolve().is_relative_to((base/'runtime').resolve()):raise ValueError(file)
        out.write(file,'Reiview/'+file.relative_to(base).as_posix())
    for name in [*files,'README.md','CHANGELOG.md','History/base.json','History/state.json']:
        out.write(base/name,'Reiview/'+name)
    out.mkdir('Reiview/Projects/')
print(dest)
