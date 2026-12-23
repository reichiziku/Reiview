from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import re,json,threading,webbrowser,sys,uuid,datetime,urllib.request
from model import app,library,read,versions,meta
from contextlib import contextmanager
lock=threading.Lock()

@contextmanager
def note_lock(folder):
    # Serialise writes from different workstations sharing a Windows project.
    with lock:
        if sys.platform!='win32':
            yield
            return
        import msvcrt
        with (folder/'.notes.lock').open('a+b') as handle:
            handle.seek(0)
            msvcrt.locking(handle.fileno(),msvcrt.LK_LOCK,1)
            try:
                yield
            finally:
                handle.seek(0)
                msvcrt.locking(handle.fileno(),msvcrt.LK_UNLCK,1)

host='127.0.0.1:8742'
url='http://'+host
catalog={}
def refresh():
    data=sorted([meta(d) for d in versions()],key=lambda m:m['rev'])
    catalog.update({m['id']:Path(m['notes']).parent for m in data})
    return data
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def send(self,b,t='application/json'):
        if t=='application/json':b=json.dumps(b).encode()
        self.send_response(200)
        self.send_header('Content-Type',t)
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(b)))
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(b)
    def do_GET(self):
        if self.headers.get('Host')!=host:return self.send_error(403)
        if self.path=='/':return self.send((app/'index.html').read_bytes(),'text/html; charset=utf-8')
        if self.path=='/identity':return self.send(str(library))
        if self.path=='/clips':
            return self.send(refresh())
        try:
            _,key,n=self.path.split('?')[0].split('/')
            d=catalog[key]
            if '_' in n:
                layer,number=n.split('_',1)
                if layer.startswith('p') and layer[1:].isascii() and layer[1:].isdigit():
                    return self.send((d/'passes'/layer/(str(int(number))+'.jpg')).read_bytes(),'image/jpeg')
                raise ValueError()
            if n=='notes':return self.send(read(d/'notes.json'))
            return self.send((d/'frames'/(str(int(n))+'.jpg')).read_bytes(),'image/jpeg')
        except Exception:self.send_error(404)
    def do_POST(self):
        if self.headers.get('Origin')!=url or self.headers.get('Host')!=host:return self.send_error(403)
        match=re.fullmatch(r'/export/([0-9a-f]{32})/([0-9a-f]{32})',self.path)
        if match and self.headers.get('Content-Type')=='image/png':
            try:
                size=int(self.headers['Content-Length'])
                if not 8<size<=64*1024*1024:raise ValueError()
                d=catalog[match[1]]
                note=next(r for r in read(d/'notes.json') if r['id']==match[2])
                data=self.rfile.read(size)
                if len(data)!=size or not data.startswith(bytes.fromhex('89504e470d0a1a0a')):raise ValueError()
                dest=d/'exports'
                dest.mkdir(exist_ok=True)
                if dest.resolve().parent!=d.resolve():raise ValueError()
                name=f"frame-{int(note['frame']):04}-{match[2]}.png"
                file=dest/name
                tmp=dest/(uuid.uuid4().hex+'.tmp')
                tmp.write_bytes(data)
                tmp.replace(file)
                return self.send(str(file))
            except (KeyError,ValueError,StopIteration,TypeError,OSError):
                return self.send_error(400)
        if self.path!='/note' or self.headers.get('Content-Type')!='application/json':return self.send_error(403)
        try:
            size=int(self.headers['Content-Length'])
            if not 0<size<4000000:raise ValueError()
            data=json.loads(self.rfile.read(size))
            d=catalog[data['clip']]
            p=d/'notes.json'
            with note_lock(d):
                rows=read(p)
                if data.get('action')=='sent':
                    ids=set(data['ids'])
                    stamp=datetime.datetime.now().astimezone().isoformat(timespec='seconds')
                    for row in rows:
                        if row['id'] in ids and not row.get('deleted') and not row.get('done'):
                            row['sentAt']=stamp
                elif 'id' in data:
                    row=next(r for r in rows if r['id']==data['id'])
                    if row.get('layer','')!=data.get('layer',''):raise ValueError()
                    action=data.get('action')
                    if action=='trash':
                        row['deleted']=True
                    elif action=='restore':
                        row.pop('deleted',None)
                    elif action=='purge' and row.get('deleted'):
                        rows.remove(row)
                    elif action is None and 'done' in data and not row.get('deleted'):
                        row['done']=bool(data['done'])
                    else:raise ValueError()
                else:
                    info=read(d/'clip.json')
                    k=data['index']
                    layer=data.get('layer','')
                    allowed={p['key']:p['name'] for p in read(d/'passes.json')}
                    if layer and layer not in allowed:raise ValueError()
                    pin=data.get('pin')
                    if pin is not None:
                        if not all(isinstance(pin[axis],(int,float)) and 0<=pin[axis]<=1 for axis in ('x','y')):raise ValueError()
                        number=1+max((r['pin']['number'] for r in rows if r.get('pin') and r.get('layer','')==layer and r['index']==k),default=0)
                        pin=dict(x=pin['x'],y=pin['y'],number=number)
                    rows.append(dict(pin=pin,layer=layer,aov=allowed.get(layer,'Beauty'),id=uuid.uuid4().hex,index=k,frame=info['frames'][k],file=info['files'][k],text=str(data['text']),lines=data['lines'],done=False,date=datetime.datetime.now().isoformat(timespec='minutes')))
                tmp=p.with_suffix('.'+uuid.uuid4().hex+'.tmp')
                tmp.write_text(json.dumps(rows,ensure_ascii=False,indent=2),'utf8')
                tmp.replace(p)
            self.send(rows)
        except Exception:self.send_error(400)
class LocalServer(ThreadingHTTPServer):
    allow_reuse_address=False
    def server_bind(self):
        import socket
        if hasattr(socket,'SO_EXCLUSIVEADDRUSE'):
            self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        super().server_bind()

def launch(uid='',quiet=False):
    global host,url
    for port in range(8742,8792):
        host=f'127.0.0.1:{port}'
        url='http://'+host
        target=url+'/'+('#'+uid if uid else '')
        try:server=LocalServer(('127.0.0.1',port),Handler)
        except OSError:
            try:
                with urllib.request.urlopen(url+'/identity',timeout=1) as r:
                    if json.load(r)!=str(library):continue
            except Exception:continue
            if not quiet:webbrowser.open(target)
            print(target,flush=True)
            return
        print(target,flush=True)
        if not quiet:webbrowser.open(target)
        server.serve_forever()
        return
    raise OSError('No available review port')
if __name__=='__main__':
    uid=''
    if '--project' in sys.argv:
        key=sys.argv[sys.argv.index('--project')+1]
        uid=next((m['id'] for m in reversed(refresh()) if m['project']==key),'empty')
    elif len(sys.argv)>1 and not sys.argv[1].startswith('--'):uid=sys.argv[1]
    launch(uid,'--quiet' in sys.argv)
