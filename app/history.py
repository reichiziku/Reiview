from pathlib import Path
import json,hashlib,datetime,uuid,sys,shutil
base=Path(__file__).resolve().parent.parent
history=base/'History'
baseline=history/'base.json'
def now():return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
def snapshot():
    files={}
    for p in (base/'app').rglob('*'):
        if p.suffix.lower() not in {'.py','.css','.js','.html','.svg','.ts','.mjs','.md'}:continue
        if p.is_symlink() or not p.resolve().is_relative_to((base/'app').resolve()):continue
        files[p.relative_to(base).as_posix()]=p.read_text('utf-8-sig')
    files["start.py"]=(base/"start.py").read_text("utf-8-sig")
    for p in base.glob('*.cmd'):
        if not p.is_symlink():files[p.name]=p.read_text('utf-8-sig')
    return files
def digest(files):
    return hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.'+uuid.uuid4().hex+'.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
    tmp.replace(path)
def init(label='main'):
    if baseline.exists():raise FileExistsError(baseline)
    files=snapshot()
    save(baseline,dict(version='1.0',label=label,created=now(),hash=digest(files),files=files))
    save(history/'state.json',{'hash':digest(files)})
def record(export=False,description=''):
    original=json.loads(baseline.read_text('utf8'))
    files=snapshot()
    before=original['files']
    if digest(before)!=original['hash']:raise ValueError('Baseline changed')
    current=digest(files)
    state=history/'state.json'
    if not export and state.exists() and json.loads(state.read_text('utf8'))['hash']==current:return
    diff={key:{'before':before.get(key),'after':files.get(key)} for key in sorted(set(before)|set(files)) if before.get(key)!=files.get(key)}
    event=dict(format='Reiview/changes/1',version=original['version'],project=original['label'],time=now(),base=original['hash'],result=current,description=description)
    name='Reiview-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+uuid.uuid4().hex[:6]+'.json'
    dest=history/('Exports' if export else 'Snapshots')/name
    save(dest,dict(event,changes=diff))
    with (history/'log.jsonl').open('a',encoding='utf8') as f:
        f.write(json.dumps(dict(event,files=list(diff),path=dest.relative_to(history).as_posix()),ensure_ascii=False)+'\n')
    save(state,{'hash':current})
    return dest
def inspect(path):
    data=json.loads(Path(path).read_text('utf-8-sig'))
    if data['format']!='Reiview/changes/1':raise ValueError('Wrong format')
    current=snapshot()
    for key,pair in data['changes'].items():
        status='already applied' if current.get(key)==pair['after'] else 'clean' if current.get(key)==pair['before'] else 'manual merge'
        print(status,repr(key))
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--inspect':inspect(sys.argv[2])
    else:
        path=record(True,' '.join(sys.argv[1:]))
        print(path)
        if not json.loads(path.read_text('utf8'))['changes']:print('No source changes since baseline.')
