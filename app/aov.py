"""Flat, single-part EXR layers. Stored previews never replace the source EXR."""
import re,json
from pathlib import Path
import OpenImageIO as oi, numpy as np

def layers(names):
    groups={}
    for i,name in enumerate(names):
        prefix,_,channel=name.rpartition('.')
        groups.setdefault(prefix,{})[channel.upper()]=i
    result=[]
    for name,channels in groups.items():
        token=name.lower().split('.')[-1]
        def add(label,mode,idx):
            result.append(dict(name=label,mode=mode,idx=idx))
        if 'crypto' in token and re.search(r'\d\d$',token) and all(c in channels for c in 'RGBA'):
            if token.endswith('00'):
                key=name[:-2]
                ids=[]
                for n in range(100):
                    part=groups.get(key+f'{n:02}')
                    if not part or not all(c in part for c in 'RGBA'):break
                    ids.extend(part[c] for c in 'RGBA')
                add(key,'ID',ids)
            continue
        if 'crypto' in token and name+'00' in groups:continue
        triple=next((cs for cs in ['RGB','XYZ','UVW'] if all(c in channels for c in cs)),None)
        if triple:
            mode='Normal' if token in ('n','ng','normal','normals','normal_camera','normal_world') else 'Vector' if triple!='RGB' or token in ('p','position','motionvector','motion_vector','vector') else 'Raw' if token.startswith(('mask','crypto','uv','id','opacity')) else 'Color'
            add(name or 'Beauty',mode,[channels[c] for c in triple])
        for c,i in channels.items():
            if triple and c in triple:continue
            label=(name+'.' if name else '')+c
            if c=='A':
                if not name or token in ('combined','beauty','rgba'):add((name+'.' if name else '')+'Alpha','Raw',[i])
            else:add(label,'Depth' if c=='Z' or token in ('depth','z','mist') else 'Raw',[i])
    return result

def discover(path):
    f=oi.ImageInput.open(str(path))
    if not f:raise ValueError(path)
    try:
        names=list(f.spec().channelnames)
        passes=layers(names)
        rgb=[p for p in passes if p['mode']=='Color']
        if not rgb:raise ValueError('No RGB layer')
        beauty=min(rgb,key=lambda p:(p['name'].lower().split('.')[-1] not in ('beauty','combined','rgba'),p['idx'][0]))
        passes.remove(beauty)
        for i,p in enumerate(passes):
            p['key']=f'p{i:03}'
            if p['mode']=='Depth':
                j=p['idx'][0]
                z=f.read_image(0,0,j,j+1,oi.FLOAT)[:,:,0]
                valid=z[np.isfinite(z)&(z>0)&(z<1e20)]
                if valid.size:
                    lo,hi=np.percentile(valid,[.1,99.9])
                    if hi>lo*8 and np.median(valid)<hi/5:
                        near=valid[valid<hi*.99]
                        if near.size:hi=np.percentile(near,99.5)
                    p['range']=[float(lo),float(max(hi,lo+1e-4))]
                else:p['range']=[0,1]
        return dict(names=names,beauty=beauty,passes=passes)
    finally:f.close()

def preview(a,p,cpu):
    idx=p['idx']
    mode=p['mode']
    if mode=='ID':
        out=np.zeros((*a.shape[:2],3),np.float32)
        for j,w in zip(idx[::2],idx[1::2]):
            weight=a[:,:,w]
            if not weight.any():continue
            code=a[:,:,j].view(np.uint32)
            code=(code^(code>>16))*np.uint32(0x7feb352d)
            code=(code^(code>>15))*np.uint32(0x846ca68b)
            for k in range(3):
                out[:,:,k]+=weight*((code>>(8*k))&255).astype(np.float32)/255
        return out
    if mode=='Depth':
        lo,hi=p['range']
        z=a[:,:,idx[0]]
        return np.where((z>0)&np.isfinite(z),(hi-z)/(hi-lo),0)
    if len(idx)==1:return a[:,:,idx[0]]
    out=np.ascontiguousarray(a[:,:,idx])
    if mode=='Color':cpu.applyRGB(out)
    if mode=='Normal':out=out*.5+.5
    if mode=='Vector':out=.5+.5*out/(1+np.abs(out))
    return out

def write(dest,a):
    h,w=a.shape[:2]
    # Explicit HWC prevents ambiguous strides on single-channel buffers.
    if a.ndim==2:a=a[:,:,None]
    a=np.ascontiguousarray(a)
    spec=oi.ImageSpec(w,h,a.shape[2],oi.UINT8)
    spec.attribute('CompressionQuality',94)
    out=oi.ImageOutput.create(str(dest))
    if not out.open(str(dest),spec):raise IOError(dest)
    if not out.write_image(np.nan_to_num(np.clip(a*255+.5,0,255)).astype(np.uint8)) or not out.close():raise IOError(dest)

def convert(path,folder,index,plan,cpu,beauty=True):
    f=oi.ImageInput.open(str(path))
    if not f:raise ValueError(path)
    try:
        if list(f.spec().channelnames)!=plan['names']:raise ValueError(f'Channels changed: {path}')
        a=f.read_image(0,0,0,len(plan['names']),oi.FLOAT)
    finally:f.close()
    if a is None:raise ValueError(path)
    if beauty:write(folder/'frames'/f'{index}.jpg',preview(a,plan['beauty'],cpu))
    for p in plan['passes']:
        dest=folder/'passes'/p['key']
        dest.mkdir(exist_ok=True,parents=True)
        write(dest/f'{index}.jpg',preview(a,p,cpu))
    return a.shape[1],a.shape[0]
