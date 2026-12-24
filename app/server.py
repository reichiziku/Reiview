from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import os,re,json,threading,webbrowser,sys,uuid,datetime,urllib.request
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
state = Path(os.environ.get('LOCALAPPDATA') or Path.home()) / 'Reiview'

def library_config():
    settings = os.environ.get('REIVIEW_SERVER_CONFIG')
    return (read(Path(settings)) or {}) if settings else {}


def registered_roots():
    roots = [(library, None)]
    settings = library_config()
    entries = list(settings.get('libraries', []))
    folders = [state / 'Libraries']
    if os.environ.get('REIVIEW_SERVER_CONFIG'):
        folders.append(app.parent / 'History' / 'ConnectedLibraries')
    for folder in folders:
        for path in folder.glob('*.json'):
            try:
                entries.append(read(path))
            except (OSError, ValueError):
                continue
    seen = {library}
    for item in entries:
        if not isinstance(item, dict) or not isinstance(item.get('path'), str):
            continue
        root = Path(item['path'])
        if root.is_absolute() and root not in seen:
            seen.add(root)
            roots.append((root, item.get('label')))
    return roots


def refresh():
    global catalog
    clips = {}
    for root, label in registered_roots():
        try:
            for folder in versions(root):
                try:
                    item = meta(folder, root)
                except (OSError, ValueError, TypeError):
                    continue
                if label:
                    item['project'] = f"{label} / {item['project']}"
                clips.setdefault(item['id'], item)
        except OSError:
            continue
    catalog = {key: Path(item['notes']).parent for key, item in clips.items()}
    return sorted(clips.values(), key=lambda item: item['rev'])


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
        if self.path=='/session':return self.send(session)
        if self.path=='/identity':return self.send(str(library))
        if self.path=='/libraries':return self.send([str(root) for root, _ in registered_roots()])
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

class LegacyLinkHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get('Host') != f'127.0.0.1:{self.server.server_port}':
            return self.send_error(403)
        if self.path != '/':
            return self.send_error(404)
        self.send_response(302)
        self.send_header('Location', url + '/')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', '0')
        self.end_headers()


def start_legacy_links():
    for port in library_config().get('legacy_ports', []):
        try:
            redirect = LocalServer(('127.0.0.1', port), LegacyLinkHandler)
        except OSError as error:
            print(f'Could not start legacy link port {port}: {error}', file=sys.stderr)
            continue
        threading.Thread(target=redirect.serve_forever, daemon=True).start()


def launch(uid='', quiet=False):
    global host, url, session
    from history import save
    from model import project_id
    state.mkdir(parents=True, exist_ok=True)
    owner = app.parent
    label = owner.parent.name if owner.name == '_Reiview' else owner.name
    save(state / 'Libraries' / (project_id(owner) + '.json'),
         {'path': str(library), 'label': label})
    server = None
    # Serialize simultaneous launches across independent portable copies.
    with note_lock(state):
        marker = state / 'server.json'
        try:
            previous = read(marker)
            port = previous['port']
            if type(port) is not int or not 8742 <= port < 8792:
                raise ValueError()
            url = f'http://127.0.0.1:{port}'
            client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            with client.open(url + '/session', timeout=2) as response:
                if json.loads(response.read(128)) != previous['session']:
                    raise ValueError()
        except (OSError, ValueError, KeyError, TypeError, IndexError):
            for port in range(8742, 8792):
                host = f'127.0.0.1:{port}'
                url = 'http://' + host
                try:
                    server = LocalServer(('127.0.0.1', port), Handler)
                    break
                except OSError:
                    continue
            if server is None:
                raise OSError('No available review port')
            session = uuid.uuid4().hex
            save(marker, {'port': port, 'session': session})
            start_legacy_links()
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
    target = url + '/' + ('#' + uid if uid else '')
    print(target, flush=True)
    if not quiet:
        webbrowser.open(target)
    if server:
        try:
            while worker.is_alive():
                worker.join(1)
        finally:
            server.shutdown()
            server.server_close()

if __name__=='__main__':
    uid=''
    if '--project' in sys.argv:
        key=sys.argv[sys.argv.index('--project')+1]
        uid=next((m['id'] for m in reversed(refresh()) if m['project']==key),'empty')
    elif len(sys.argv)>1 and not sys.argv[1].startswith('--'):uid=sys.argv[1]
    launch(uid,'--quiet' in sys.argv)
