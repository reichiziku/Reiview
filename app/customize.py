from pathlib import Path
import sys,json,shutil,subprocess
from model import app,library,slug
local=Path(sys.argv[1]).resolve()
config=json.loads((local/'reiview.json').read_text('utf8'))
dst=library/slug(config['project'])/'_Variant'
if not dst.resolve().is_relative_to(library.resolve()):raise ValueError('Invalid project')
if dst.exists():raise FileExistsError('Variant already exists')
dst.mkdir(parents=True)
shutil.copytree(app,dst/'app',ignore=shutil.ignore_patterns('__pycache__'))
shutil.copy2(app.parent/'start.py',dst/'start.py')
shutil.copy2(app.parent/'ExportChanges.cmd',dst/'ExportChanges.cmd')
(dst/'runtime-path.txt').write_text(str(app.parent/'runtime'/'python.exe'),'utf8')
(dst/'project.txt').write_text(config['project'],'utf8')
sys.path.insert(0,str(dst/'app'))
import history
history.base=dst
history.history=dst/'History'
history.baseline=history.history/'base.json'
history.init(config['project'])
print('Edit files in',dst/'app')
