import sys,runpy,json
from pathlib import Path
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'app'))
task=sys.argv.pop(1)
if task not in ('publish','server','history','connect','customize','install'):raise ValueError(task)
if task!='history':
    try:
        from history import record
        record()
    except Exception as e:print('History warning:',e,flush=True)
runpy.run_path(str(base/'app'/(task+'.py')),run_name='__main__')
