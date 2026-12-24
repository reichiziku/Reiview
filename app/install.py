from pathlib import Path
import sys,json,shutil,uuid,zipfile
from model import app,project_id,slug
import history

def register_project(project):
    registry = app.parent / 'History' / 'ConnectedLibraries'
    if not registry.is_dir():
        return
    project = Path(project).resolve(strict=True)
    library = project / '_Reiview' / 'Projects'
    if not library.is_dir():
        raise ValueError(f'Project library not found: {library}')
    history.save(registry / (project_id(project) + '.json'),
                 {'path': str(library), 'label': project.name})


def install(folder):
    project=Path(folder).resolve(strict=True)
    if not project.is_dir():raise ValueError("Choose a project folder")
    root=app.parent
    dest=project/'_Reiview'
    if dest.exists():
        raise FileExistsError(f'Installation already exists. Existing data was left intact: {dest}')
    if project.is_relative_to(root/'runtime') or project.is_relative_to(app):
        raise ValueError('Choose a project outside the application code')
    version=json.loads(history.baseline.read_text('utf8'))['version']
    archive=root/'Releases'/f'Reiview-{version}-Windows-x64.zip'
    temp=project/('.reiview-install-'+uuid.uuid4().hex)
    temp.mkdir()
    try:
        # Only the bundled runtime is shared between builds. Copy the active source.
        if archive.exists():
            with zipfile.ZipFile(archive) as z:
                for name in z.namelist():
                    if not name.startswith('Reiview/runtime/') or name.endswith('/'):continue
                    path=temp/name[len('Reiview/'):]
                    if not path.resolve().is_relative_to(temp/'runtime'):raise ValueError(name)
                    path.parent.mkdir(exist_ok=True,parents=True)
                    with z.open(name) as source,path.open('xb') as target:
                        shutil.copyfileobj(source,target)
        else:
            shutil.copytree(root/'runtime',temp/'runtime',ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        if not (temp/'runtime/python.exe').is_file():raise ValueError('Incomplete runtime')
        for name in [*history.snapshot(),'README.md','CHANGELOG.md']:
            target=temp/name
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(root/name,target)
        key=slug(project.name)
        (temp/'Projects').mkdir()
        history.save(temp/'project.json',dict(project=key,version=version,storage='portable'))
        history.base=temp
        history.history=temp/'History'
        history.baseline=history.history/'base.json'
        history.init(key)
        temp.rename(dest)
    except Exception:
        if temp.exists() and temp.resolve().parent==project and temp.name.startswith('.reiview-install-'):
            shutil.rmtree(temp)
        raise
    register_project(project)
    print(dest,flush=True)

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--register-existing':
        register_project(sys.argv[2])
        raise SystemExit(0)
    if len(sys.argv)!=2:raise SystemExit('Pass one project root folder.')
    install(sys.argv[1])
