import json,os,subprocess,sys,tempfile,urllib.request,zipfile,socket
from pathlib import Path
def run():
 with tempfile.TemporaryDirectory() as folder, socket.socket() as blocker:
    base=Path(folder)
    os.environ['LOCALAPPDATA']=folder
    os.environ.pop('REIVIEW_SERVER_CONFIG',None)
    try: blocker.bind(('127.0.0.1',8742))
    except OSError: pass
    with zipfile.ZipFile(sys.argv[1]) as z:
        assert z.testzip() is None
        z.extractall(base)
    roots=[]
    for n in ('A','B'):
        dest=base/n
        dest.mkdir()
        root=base/'Reiview'
        subprocess.run([root/'runtime/python.exe','-B',root/'start.py','install',dest],check=True)
        copy=dest/'_Reiview'
        roots.append(copy)
        clip=copy/'Projects'/n/'shot'/'v001'
        clip.mkdir(parents=True)
        (clip/'clip.json').write_text(json.dumps({'id':n}))
    def start(root):
        return subprocess.Popen([root/'runtime/python.exe','-B',root/'start.py','server','--quiet'],stdout=subprocess.PIPE,text=True)
    for order in (roots,roots[::-1]):
        a=start(order[0])
        try:
            url=a.stdout.readline().strip()
            assert url.startswith('http://127.0.0.1:') and ':8742/' not in url,url
            b=start(order[1])
            try:
                assert b.wait(10)==0 and b.stdout.readline().strip()==url
                client=urllib.request.build_opener(urllib.request.ProxyHandler({}))
                clips=json.load(client.open(url+'clips',timeout=5))
                assert {c['id'] for c in clips}=={'A','B'},clips
                print(url, len(clips),'OK')
            finally:
                b.kill()
                b.wait()
        finally:
            a.kill()
            a.wait()
if __name__=='__main__':run()
