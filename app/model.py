from pathlib import Path
import json,sys,os,uuid,re,hashlib
app=Path(__file__).resolve().parent
library=app.parent/'Projects'
def read(path):
    return json.loads(path.read_text('utf8')) if path.exists() else []
def slug(s):
    s=re.sub(r'[^\w .-]+','_',s).strip(' .')[:70].rstrip(' .')
    if not s or re.fullmatch(r'(?i:con|prn|aux|nul|com\d|lpt\d)(?:\..*)?',s):
        raise ValueError('Invalid project or shot name')
    return s
def project_id(path):
    p=Path(path).resolve()
    return slug(p.name)+'-'+hashlib.sha256(os.path.normcase(str(p)).encode()).hexdigest()[:10]
def meta(d, root=None):
    project,shot,version=d.relative_to(root or library).parts
    path=d/'clip.json'
    return dict(read(path),project=project,shot=shot,version=version,passes=read(d/'passes.json'),
                notes=str(d/'notes.json'),rev=path.stat().st_mtime_ns//1000000)
def versions(root=None):
    root = root or library
    resolved = root.resolve()
    return [p.parent for p in root.glob('*/*/v*/clip.json')
            if not p.is_symlink() and p.resolve().is_relative_to(resolved)]
