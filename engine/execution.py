"""Fixed execution profiles. No command is accepted from a web request."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
import base64,json,subprocess as sp,time,re
import datetime
from review import Sandbox,IMAGE,docker_cmd
from .safety import safe_output

NODE='mergeproof-node:4'
IMAGES={'browser':'mergeflight-browser:3','pytest':'mergeproof-py:3','inventory':IMAGE,
        'unittest':IMAGE, 'source':IMAGE, 'node':NODE}
READY="""import urllib.request,time,sys
for _ in range(75):
 try:
  urllib.request.urlopen("http://127.0.0.1:3000"+sys.argv[1],timeout=3)
  break
 except urllib.error.HTTPError:break
 except OSError: time.sleep(.4)
else:sys.exit("App failed to start")
"""
CHECK="""import os,ast,json,sys
count=0
for root,dirs,files in os.walk('.'):
 for name in files:
  p=os.path.join(root,name)
  if os.path.islink(p) or not name.endswith(('.py','.json')) or os.path.getsize(p)>2000000:continue
  data=open(p,encoding='utf-8-sig').read()
  if p.endswith('.py'):ast.parse(data,filename=p)
  else:json.loads(data)
  count+=1
print(count,'Python or JSON files parsed')
sys.exit(0 if count else 5)
"""
INVENTORY="""import os,collections
summary=collections.Counter()
for root,dirs,files in os.walk('.'):
 for f in files:
  summary[os.path.splitext(f)[1][:28] or '(no extension)']+=1
print(sum(summary.values()),'tracked files in snapshot')
for ext,n in summary.most_common(40):print(str(n).rjust(6),ext)
"""
PYTHON_PATH='PYTHONPATH=/tmp/project/src:/tmp/project'
COMMANDS={'source':['python','-I','-c',CHECK],'inventory':['python','-I','-c',INVENTORY],
          'pytest':['env',PYTHON_PATH,'python','-m','pytest','-q','--tb=short','-p','no:cacheprovider'],
          'unittest':['env',PYTHON_PATH,'python','-c',
                      "import os,unittest; unittest.main(module=None, argv=['unittest','discover','-s','tests' if os.path.isdir('tests') else '.','-v'])"],
          'node':['node','--test']}
CUSTOM={}
AUDIT_PATH=Path(__file__).resolve().parents[1]/'runtime'/'audit.json'
def runtime_audit(image_id):
    if not AUDIT_PATH.is_file():return None
    try:return json.loads(AUDIT_PATH.read_text(encoding='utf8')).get(image_id)
    except (OSError,ValueError):return None


def audit_current(audit):
    if not audit or audit.get('critical',1) or audit.get('high',1):return False
    try:
        scanned=datetime.datetime.fromisoformat(audit['at'])
        age=datetime.datetime.now(datetime.timezone.utc)-scanned
        return datetime.timedelta(0)<=age<=datetime.timedelta(days=7)
    except (KeyError,ValueError,TypeError):return False

path=Path(__file__).resolve().parents[1]/'profiles.local.json'
if path.is_file():
    for key,item in json.loads(path.read_text(encoding='utf-8-sig')).items():
        if not re.fullmatch(r"[a-z0-9_-]{1,24}",key) or key in IMAGES or key=='custom':
            raise ValueError('Choose a unique profile ID')
        if not isinstance(item['args'],list) or not item['args'] or not all(isinstance(a,str) for a in item['args']):
            raise ValueError('Test command must be a list of arguments')
        CUSTOM[key]=item['label']
        IMAGES[key]=item['image']
        COMMANDS[key]=item['args']


def two(fn,boxes):
    with ThreadPoolExecutor(max_workers=2) as pool:
        return list(pool.map(fn,boxes))


def page_test(box,base,opts,progress):
    progress('Serving application')
    if opts['profile']=='custom-browser':
        box.run(*opts['args'],detached=True)
    else:
        start='exec python -I -m http.server 3000 --bind 127.0.0.1 >/tmp/server.log 2>&1'
        box.run('/bin/sh','-ec',start,detached=True)
    try:
        box.run('python','-I','-c',READY,'/',seconds=50)
    except Exception:
        raise RuntimeError('App did not start. '+box.run('tail','-c','1100','/tmp/server.log',check=False)[1])
    progress('Capturing Chromium evidence')
    probe=box.run('python','-I','-c',"import shutil,websocket,sys;sys.exit(0 if shutil.which('chromium') or shutil.which('chromium-browser') else 1)",check=False)
    script=Path(__file__).with_name('browser_cdp.py' if probe[0]==0 else 'browser_case.py').read_text(encoding='utf8')
    report=box.run('python','-I','-c',script,json.dumps(dict(opts,base=base)),seconds=145)[1]
    result=json.loads(report)
    result['errors']=[safe_output(v) for v in result.get('errors',[])]
    if 'visible_text' in result.get('observations',{}):
        result['observations']['visible_text']=safe_output(result['observations']['visible_text'])[:5000]
    for step in result['steps'][:12]:
        index=int(step['n'])
        data=sp.run(box.command(['head','-c','450000','/tmp/proof-%d.jpg'%index]),capture_output=True,timeout=7,check=True).stdout
        if data.startswith(b'\xff\xd8') and data.endswith(b'\xff\xd9'):
            step['image']='data:image/jpeg;base64,'+base64.b64encode(data).decode()
    return result


def suite(box,opts,on_output=None):
    profile=opts['profile']
    args=opts['args'] if profile=='custom' else COMMANDS[profile]
    code,logs=box.run(*args,seconds=180 if profile=='custom' else 120,check=False,on_output=on_output)
    summary=safe_output(logs)[-6000:]
    if profile=='custom' or profile in CUSTOM:match=['Process exit '+str(code)]
    elif profile=='inventory': match=re.findall(r'\d+ tracked files in snapshot',summary)
    elif profile=='pytest': match=re.findall(r'\d+ (?:passed|failed|skipped|errors?)\b',summary.splitlines()[-1] if summary else '')
    elif profile=='node': match=re.findall(r'(?:pass|fail|tests) \d+',summary)
    else: match=re.findall(r'Ran \d+ tests?|\d+ Python or JSON files parsed',summary)
    valid=(code in (0,1) and bool(match) and not re.search(r'Ran 0 tests|tests 0\b|\b0 Python or JSON files parsed',summary))
    if profile=='node' and code==0 and not re.search(r'\bpass [1-9]\d*',summary):valid=False
    if profile=='unittest' and code==0 and match:
        total=re.search(r'Ran (\d+) tests?',summary)
        skipped=re.search(r'skipped=(\d+)',summary)
        if total and skipped and total[1]==skipped[1]:valid=False
    if profile=='source' and code==1 and re.search(r'(SyntaxError|JSONDecodeError|IndentationError|TabError):',summary):
        match=['Parse error']
        valid=True
    if profile=='pytest' and code==0 and not re.search(r'\d+ passed',summary):valid=False
    if profile in ('pytest','unittest') and code and re.search(r'ModuleNotFoundError:|ImportError:|Failed to import test module|ERROR collecting',summary):
        return dict(code=code,logs=summary,summary='Test environment needs dependencies',verified=False)
    return dict(code=code,logs=summary,summary=', '.join(match) or 'No test result',verified=valid)


def run_pair(folder,meta,opts,notify,register,update,context=None,require_clean_audit=False):
    profile=opts['profile']
    image=opts['image'] if profile in ('custom','custom-browser') else IMAGES[profile]
    probe=sp.run(docker_cmd(context,'image','inspect',image,'--format','{{.Id}}'),capture_output=True,text=True,timeout=12)
    if probe.returncode or not re.fullmatch(r'sha256:[a-f0-9]{64}',probe.stdout.strip()):
        raise ValueError('The selected runtime image is unavailable. Install it locally and retry.')
    image_id=probe.stdout.strip()
    audit=runtime_audit(image_id)
    if require_clean_audit and not audit_current(audit):
        raise ValueError('Hosted workers require a matching runtime scan within seven days with no high or critical findings.')
    volume_probe=sp.run(docker_cmd(context,'image','inspect',image_id,'--format','{{json .Config.Volumes}}'),capture_output=True,text=True,timeout=12)
    if volume_probe.returncode or volume_probe.stdout.strip() not in ('null','{}','<nil>'):
        raise ValueError('Use a runtime image without declared persistent volumes.')
    with ExitStack() as stack:
        boxes=[]
        for side in ['base','head']:
            notify('Starting '+('base' if side=='base' else 'PR')+' container')
            update(side,phase='preparing',message='Creating container')
            box=stack.enter_context(Sandbox(folder,meta[side],300,image_id,large=profile in ('browser','custom','custom-browser') or profile in CUSTOM,context=context))
            boxes.append(box)
            register(box)
            update(side,phase='ready',message='Container ready',security=box.security,image=image_id)
        def execute(box):
            side='base' if box is boxes[0] else 'head'
            update(side,phase='running',message='Running selected checks')
            if profile in ('browser','custom-browser'):
                result=page_test(box,side=='base',opts,lambda message:update(side,message=message))
                label='Browser evidence captured'
            else:
                result=suite(box,opts,lambda output:update(side,logs=output))
                label=result['summary']
            update(side,phase='checked',message=label)
            return result
        notify('Running checks on both commits')
        results=two(execute,boxes)
        notify('Collecting evidence and removing both containers')
        for side in ('base','head'):update(side,phase='cleaning',message='Removing container')
        security={side:box.security for side,box in zip(('base','head'),boxes)}
    for side in ('base','head'):update(side,phase='complete',message='Container removed')
    return dict(base=results[0],head=results[1],security=security,image_id=image_id,audit=runtime_audit(image_id))
