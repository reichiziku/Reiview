import argparse,sys,re,struct,uuid,json,shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from model import library,project_id,slug
def publish(source,project,shot=None,fps=None,space=None):
    import OpenImageIO as oi, PyOpenColorIO as ocio, numpy as np
    source=Path(source).resolve(strict=True)
    extensions={'.exr','.jpg','.png','.jpeg','.tif','.tiff'}
    files=[source] if source.is_file() else [p for p in source.iterdir() if p.is_file() and p.suffix.lower() in extensions]
    if not files or files[0].suffix.lower() not in extensions:raise ValueError('No supported images')
    def parts(p):return re.fullmatch(r'(.*?)(\d*)',p.stem).groups()
    if len(files)>1 and (len({(parts(p)[0],p.suffix.lower()) for p in files})!=1 or not all(parts(p)[1] for p in files)):
        raise ValueError('Use one numbered sequence per folder or drop one image')
    files.sort(key=lambda p:int(parts(p)[1] or 1))
    frames=[int(parts(p)[1] or 1) for p in files]
    if len(set(frames))!=len(files):raise ValueError('Duplicate frame number')
    name=source.stem if source.is_file() else source.name
    shot=slug(shot or re.sub(r'(?i)[._ -]v\d+$','',name))
    parent=library/slug(project)/shot
    parent.mkdir(parents=True,exist_ok=True)
    if not parent.resolve().is_relative_to(library.resolve()):raise ValueError('Invalid location')
    uid=uuid.uuid4().hex
    tmp=parent/('.import-'+uid)
    cache=tmp/'frames'
    with files[0].open('rb') as f:header=f.read(65536)
    match=re.search(rb'arnold/fps\0float\0....(.{4})',header,re.S)
    fps=fps if fps is not None else (round(struct.unpack('<f',match[1])[0],3) if match else 24)
    if not 0<fps<=1000:raise ValueError('Invalid fps')
    exr=files[0].suffix.lower()=='.exr'
    color='sRGB'
    if exr:
        import aov
        plan=aov.discover(files[0])
        config=ocio.Config.CreateFromBuiltinConfig('cg-config-v2.2.0_aces-v1.3_ocio-v2.4')
        display=config.getDefaultDisplay()
        view=config.getDefaultView(display)
        src=space or ('ACEScg' if b'ACEScg' in header else 'Linear Rec.709 (sRGB)')
        cpu=config.getProcessor(src,display,view,ocio.TRANSFORM_DIR_FORWARD).getDefaultCPUProcessor()
        color=f'{src} → {display} · {view}'
    def build(item):
        k,p=item
        if exr:return aov.convert(p,tmp,k,plan,cpu)
        i=oi.ImageInput.open(str(p))
        if not i:raise ValueError(p)
        try:
            s=i.spec()
            if tuple(s.channelnames[:3])!=('R','G','B'):raise ValueError(s.channelnames)
            w,h=s.width,s.height
            a=i.read_image(0,0,0,3,oi.FLOAT)
        finally:i.close()
        if a is None:raise ValueError(p)
        spec=oi.ImageSpec(w,h,3,oi.UINT8)
        spec.attribute('CompressionQuality',94)
        dest=str(cache/f'{k}.jpg')
        out=oi.ImageOutput.create(dest)
        if not out.open(dest,spec) or not out.write_image(np.clip(a*255+.5,0,255).astype(np.uint8)) or not out.close():raise IOError(dest)
        if k%10==0:print(k+1,'/',len(files),flush=True)
        return w,h
    cache.mkdir(parents=True)
    try:
        with ThreadPoolExecutor(2 if exr else 4) as pool:sizes=set(pool.map(build,enumerate(files)))
        if len(sizes)!=1:raise ValueError('Multiple resolutions')
        w,h=sizes.pop()
        if exr:(tmp/'passes.json').write_text(json.dumps(plan['passes'],indent=2),'utf8')
        data=dict(id=uid,name=name,frames=frames,fps=fps,w=w,h=h,color=color,source=str(source),files=[p.name for p in files])
        (tmp/'clip.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
        (tmp/'notes.json').write_text('[]','utf8')
        n=max([int(d.name[1:]) for d in parent.glob('v*') if d.name[1:].isdigit()]+[0])+1
        dest=parent/f'v{n:03}'
        tmp.rename(dest)
        print(dest,flush=True)
        return uid
    except Exception:
        if tmp.exists() and tmp.resolve().parent==parent.resolve() and tmp.name=='.import-'+uid:shutil.rmtree(tmp)
        raise
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source',nargs='+')
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--project')
    group.add_argument('--root')
    parser.add_argument('--shot')
    parser.add_argument('--fps',type=float)
    parser.add_argument('--space')
    parser.add_argument('--open',action='store_true')
    args=parser.parse_args()
    config=library.parent/'project.json'
    local_key=json.loads(config.read_text('utf8'))['project'] if config.is_file() else None
    for src in args.source:
        project=local_key or args.project or project_id(args.root or Path(src).resolve().parent)
        uid=publish(src,project,args.shot,args.fps,args.space)
    if args.open:
        from server import launch
        launch(uid)
