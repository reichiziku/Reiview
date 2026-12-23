from pathlib import Path
import sys,json
from model import app,project_id,slug
folder=Path(sys.argv[1]).resolve(strict=True)
if not folder.is_dir():raise ValueError('Drop the project folder')
dest=folder/'_Review'
dest.mkdir(exist_ok=True)
meta=dest/'reiview.json'
if any(dest.iterdir()) and not meta.exists():raise FileExistsError(dest)
key=json.loads(meta.read_text('utf8'))['project'] if meta.exists() else project_id(folder)
if slug(key)!=key:raise ValueError('Invalid project')
variant=app.parent/'Projects'/key/'_Variant'
meta.write_text(json.dumps({'tool':str(app.parent),'project':key,'variant':str(variant)},indent=2),'utf8')
tool=str(app.parent).replace('%','%%')
for name,task,args in [('Review','server','--project "'+key+'"'),('Import','publish','--project "'+key+'" --open %*'),('Customize','customize','.'),('ExportChanges','history','%*')]:
    cmd='@echo off\nsetlocal DisableDelayedExpansion\npushd "%~dp0"\nchcp 65001 >nul\n'
    cmd+=f'set "entry={tool}\\start.py"\n'
    if task!='customize':cmd+=f'if exist "{variant}\\start.py" set "entry={variant}\\start.py"\n'
    cmd+=f'"{tool}\\runtime\\python.exe" -B -X utf8 "%entry%" {task} {args}\n'
    cmd+='pause\n' if task in ('history','customize') else 'if errorlevel 1 pause\n'
    (dest/(name+'.cmd')).write_text(cmd+'popd\n','utf8')
print(dest)
