"""MergeFlight local review controller. Run with python studio.py --open."""
from __future__ import annotations
import argparse, concurrent.futures, datetime, json, mimetypes, os, secrets, subprocess, tempfile, threading,time,webbrowser,copy,hmac
import re
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
from engine.github import lookup,fetch,repos,HOSTS,GH,api
from engine.execution import run_pair,IMAGES,CUSTOM,runtime_audit,audit_current
from engine.verdicts import summary,claims
from engine.store import RunStore,default_directory
from engine.safety import safe_output
from engine.agents import AgentReview, local_models
from review import docker_cmd

ROOT=Path(__file__).resolve().parent
WEB=ROOT/'studio'
CLOCK=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')


def validate(profile,data,meta):
    if profile not in IMAGES and profile not in ('custom','custom-browser'):
        raise ValueError('Choose a profile for this repository.')
    out=dict(profile=profile)
    if profile in ('browser','custom-browser'):
        for k in ('path','text','selector'):
            v=str(data.get(k,'')).strip()
            if len(v)>220 or any(ord(c)<32 for c in v):
                raise ValueError('Shorten the browser step.')
            out[k]=v
        if not out['text'] or not out['path'].startswith('/') or out['path'].startswith('//') or '\\' in out['path']:
            raise ValueError('Use a local path starting with / and enter the text to look for.')
    if profile in ('custom','custom-browser'):
        image=str(data.get('image','')).strip()
        if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._/@:-]{0,254}',image):
            raise ValueError('Enter a valid locally installed Docker image reference.')
        try:args=json.loads(data.get('command',''))
        except (TypeError,ValueError):raise ValueError('Use a JSON array for the test command.')
        if not isinstance(args,list) or not 1<=len(args)<=40 or not all(isinstance(x,str) and 0<len(x)<=2000 and '\x00' not in x for x in args):
            raise ValueError('Enter a nonempty JSON array of command arguments.')
        out.update(image=image,args=args)
    return out


def available(credential=None,worker_context=None):
    def tool(args):
        try:
            p=subprocess.run(args,timeout=8,capture_output=True)
            if p.returncode==0:return p.stdout.decode(errors='replace').strip()
        except (OSError,subprocess.TimeoutExpired):pass
        return ''
    def check(name):
        image_id=tool(docker_cmd(worker_context,'image','inspect',name,'--format','{{.Id}}'))
        return (bool(image_id),runtime_audit(image_id) if image_id else None)
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        login=(pool.submit(lambda:api('github.com','user',credential).get('login','')) if credential is not None
               else pool.submit(tool,[GH,'api','--hostname','github.com','user','--jq','.login']) if GH else None)
        engine=pool.submit(tool,docker_cmd(worker_context,'version','--format','{{.Server.Version}}'))
        imgs={k:pool.submit(check,v) for k,v in IMAGES.items()}
    checked={k:v.result() for k,v in imgs.items()}
    ready=lambda v:v[0] and (credential is None or audit_current(v[1]))
    return dict(login=login.result() if login else '',docker=engine.result(),
                images={k:ready(v) for k,v in checked.items()},audits={k:v[1] for k,v in checked.items()},hosts=['github.com'] if credential is not None else sorted(HOSTS))


def describe(run):
    m=run['meta']
    return dict(id=run['id'],title=m['title'],repo=m['repo'],number=m['number'],at=run['at'],
                profile=run['options']['profile'],head=m['head'][:8])


class Desk:
    def __init__(self,data_dir,credential=None,slot=None,worker_context=None):
        self.lock=threading.RLock()
        self.token=secrets.token_urlsafe(32)
        self.store=RunStore(data_dir)
        self.plans={}
        self.job=None
        self.boxes=[]
        self.stop=threading.Event()
        self.worker=None
        self.status=None
        self.credential=credential
        self.slot=slot
        self.worker_context=worker_context

    def init(self):
        with self.lock:
            return {'custom':CUSTOM,'hosted':self.credential is not None,'history':self.store.history(),
                'job':self.job_snapshot()}

    def job_snapshot(self):
        with self.lock:
            if not self.job:return None
            snapshot=copy.deepcopy(self.job)
            snapshot['elapsed']=round(time.monotonic()-self.started_at,1) if snapshot['active'] else snapshot.get('elapsed',0)
            return snapshot

    def prepare(self,data):
        meta=lookup(data['link'],max(1,min(1000,int(data.get('page',1)))),self.credential)
        if 'items' in meta:return meta
        key=secrets.token_urlsafe(14)
        with self.lock:
            if len(self.plans)>=12:self.plans.pop(next(iter(self.plans)))
            self.plans[key]=meta
        return {'plan':key,'meta':meta,'claims':claims(meta),
                'agentModels':local_models() if self.credential is None else []}

    def start(self,data):
        with self.lock:
            if self.job and self.job['active']:raise ValueError('Only one paired run can be active.')
            meta=self.plans.get(data.get('plan'))
            if not meta:raise ValueError('Load the latest PR before starting.')
            opts=validate(data.get('profile'),data,meta)
            agent_model=data.get('agentModel','')
            if agent_model:
                if self.credential is not None or not isinstance(agent_model,str) or agent_model not in local_models():
                    raise ValueError('Choose an installed local Ollama model or turn review agents off.')
                opts['agent_model']=agent_model
            if self.credential is not None and opts['profile'] in ('custom','custom-browser'):
                raise ValueError('This hosted worker permits only its approved non-browser runtime profiles.')
            if data.get('approve') is not True:raise ValueError('Review the two commit IDs and approve the plan.')
            if self.slot and not self.slot.acquire(blocking=False):
                raise ValueError('Worker is busy. Try again when a review finishes.')
            self.boxes=[]
            self.stop.clear()
            key=secrets.token_hex(16)
            self.started_at=time.monotonic()
            self.job={'active':True,'id':key,'title':meta['title'],'repo':meta['repo'],'url':meta['url'],
                      'number':meta['number'],'profile':opts['profile'],'events':[],'step':'Validating pinned commits','error':'',
                      'lanes':{side:{'sha':meta[side],'phase':'waiting','message':'Waiting for commits','logs':'','security':{},'trace':[[0,'Waiting for pinned commit']]} for side in ('base','head')}}
            if opts.get('agent_model'):
                self.job['agents']={'model':opts['agent_model'],'stages':[
                    {'name':name,'status':'pending','detail':''}
                    for name in ('Code reviewer','Check planner','Evidence reviewer')],'checks':[]}
            self.worker=threading.Thread(target=self._execute,args=(key,meta,opts),daemon=True)
            try:self.worker.start()
            except BaseException:
                if self.slot:self.slot.release()
                self.job['active']=False
                raise
            return {'id':key}

    def _execute(self,key,meta,opts):
        start=time.monotonic()
        def notify(msg):
            if self.stop.is_set():raise RuntimeError('Review cancelled')
            with self.lock:
                self.job['step']=msg
                self.job['events'].append([round(time.monotonic()-start,1),msg])
        def register(box):
            with self.lock:self.boxes.append(box)
            if self.stop.is_set():raise RuntimeError('Review cancelled')
        def update(side,**fields):
            with self.lock:
                lane=self.job['lanes'][side]
                if fields.get('message') and fields['message']!=lane['message']:
                    lane['trace'].append([round(time.monotonic()-start,1),fields['message']])
                if fields.get('security'):
                    verified=sum(bool(v) for v in fields['security'].values())
                    lane['trace'].append([round(time.monotonic()-start,1),f'{verified} isolation controls verified'])
                lane.update(fields)
        def update_agents(report):
            if self.stop.is_set():raise RuntimeError('Review cancelled')
            with self.lock:self.job['agents']=copy.deepcopy(report)
        agents=AgentReview(opts['agent_model'],update_agents) if opts.get('agent_model') else None
        try:
            with tempfile.TemporaryDirectory(prefix='prstudio-') as directory:
                notify('Fetching both GitHub commits')
                repo=fetch(meta,directory,self.credential)
                if agents:
                    notify('AI code reviewer analyzing the PR')
                    agents.inspect(meta,repo)
                report=run_pair(repo,meta,opts,notify,register,update,self.worker_context,self.credential is not None)
            notify('Containers removed')
            approved_checks=summary(meta,opts,report)
            if agents:
                notify('AI agents evaluating observed evidence')
                agents.evaluate(report,approved_checks)
                notify("AI evidence review finished")
            stored_opts={k:v for k,v in opts.items() if k!='args'}
            run={'id':key,'meta':meta,'options':stored_opts,'result':report,
                 'checks':approved_checks,'at':CLOCK(),'events':copy.deepcopy(self.job['events']),
                 'execution':copy.deepcopy(self.job['lanes'])}
            if agents:
                run['agents']=copy.deepcopy(agents.report)
            with self.lock:
                if self.stop.is_set():raise RuntimeError('Cancelled')
                self.store.insert(run)
        except Exception as err:
            with self.lock:
                self.job['error']='Review cancelled.' if self.stop.is_set() else safe_output(err)[:1250]
                for lane in self.job['lanes'].values():
                    if lane['phase']!='complete':
                        lane['lastPhase']=lane['phase']
                        lane.update(phase='stopped',message='Run stopped')
        finally:
            with self.lock:
                self.job['elapsed']=round(time.monotonic()-start,1)
                self.job['active']=False
                self.boxes=[]
            if self.slot:self.slot.release()

    def cancel(self):
        with self.lock:
            if not self.job or not self.job['active']:return {}
            self.stop.set()
            self.job['step']='Stopping containers'
            boxes=list(self.boxes)
        for box in boxes:
            if box.started:box.close()
        return {}

    def call(self,op,data):
        if op=='state':return self.init()
        if op=='job':return {'job':self.job_snapshot()}
        if op=='runtime':
            self.status=available(self.credential,self.worker_context)
            return self.status
        if op=='repos':
            return {'items':repos(max(1,min(1000,int(data.get('page',1)))),data.get('host','github.com'),self.credential)}
        if op=='prepare':return self.prepare(data)
        if op=='start':return self.start(data)
        if op=='cancel':return self.cancel()
        if op=='run':
            record=self.store.get(data['id'])
            if self.credential is not None and record['meta'].get('private'):
                meta=record['meta']
                api(meta['host'],'repos/'+meta['repo'],self.credential)
            return record
        if op=='history':
            return {'items':self.store.history(max(1,min(1000,int(data.get('page',1)))))}
        if op=='clear':
            with self.lock:
                if self.job and self.job['active']:raise ValueError('Wait for the current review before clearing history.')
                self.store.clear()
                self.plans.clear()
            return self.init()
        raise ValueError('Unknown request')


class Handler(BaseHTTPRequestHandler):
    def desk(self):
        return self.server.desk
    def log_message(self,*args):pass
    def setup(self):
        super().setup()
        self.connection.settimeout(15)
    def reply(self,obj,code=200,mime='application/json'):
        body=obj if isinstance(obj,bytes) else json.dumps(obj).encode('utf-8')
        self.send_response(code)
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'self'; object-src 'none'; img-src 'self' data:; style-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
        self.send_header('Cross-Origin-Resource-Policy','same-origin')
        self.send_header('Cross-Origin-Opener-Policy','same-origin')
        self.send_header('Permissions-Policy','camera=(), microphone=(), geolocation=()')
        if getattr(self,'response_cookie',None):
            self.send_header('Set-Cookie',self.response_cookie)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.headers.get('Host')!=urlsplit(self.server.origin).netloc:return self.reply({},403)
        route=urlsplit(self.path).path
        if route not in ('/','/style.css','/app.js','/flow.svg','/favicon.svg'):return self.reply({},404)
        file=WEB/('index.html' if route=='/' else route[1:])
        data=file.read_bytes().replace(b'__TOKEN__',self.desk().token.encode())
        self.reply(data,200,{'.html':'text/html','.css':'text/css','.svg':'image/svg+xml','.js':'text/javascript'}[file.suffix])
    def do_POST(self):
        # Drain bounded bodies before early replies. Closing with unread bytes
        # can reset the connection on Windows and discard the HTTP status.
        lengths = self.headers.get_all('Content-Length', [])
        if (self.headers.get('Transfer-Encoding') or len(lengths) != 1
                or not re.fullmatch(r'[0-9]{1,5}', lengths[0])):
            return self.reply({'error': 'Invalid request length'}, 400)
        size = int(lengths[0])
        if not 0 < size <= 10000:
            return self.reply({'error': 'Invalid request length'}, 400)
        body = self.rfile.read(size)
        if len(body) != size:
            return self.reply({'error': 'Incomplete request'}, 400)
        return self.handle_post(body)

    def handle_post(self, body):
        d=self.desk()
        if (self.headers.get('Host')!=urlsplit(self.server.origin).netloc or self.headers.get('Origin')!=self.server.origin
            or not hmac.compare_digest(self.headers.get('X-Studio','').encode('utf8'),d.token.encode('utf8'))
            or self.headers.get('Sec-Fetch-Site') not in (None,'same-origin')):return self.reply({},403)
        try:
            if not self.path.startswith('/api/'):raise ValueError('Invalid request')
            if self.headers.get('Content-Type','').split(';')[0].strip().lower()!='application/json':
                return self.reply({'error':'JSON content type required'},415)
            data=json.loads(body)
            if not isinstance(data,dict):raise ValueError('Expected a request object')
            out=d.call(self.path[5:],data)
        except (ValueError,RuntimeError) as e:return self.reply({'error':str(e)[:500]},400)
        except KeyError:return self.reply({'error':'This run expired. Reload the PR.'},404)
        except (OSError,subprocess.SubprocessError):return self.reply({'error':'GitHub or Docker did not respond. Check the connection and retry.'},502)
        except Exception:return self.reply({'error':'The request could not be completed. Reload the workspace.'},400)
        self.reply(out)


def main():
    a=argparse.ArgumentParser()
    a.add_argument('--port',type=int,default=0)
    a.add_argument('--open',action='store_true')
    a.add_argument('--data-dir',type=Path,default=default_directory())
    args=a.parse_args()
    with ThreadingHTTPServer(('127.0.0.1',args.port),Handler) as http:
        http.desk=Desk(args.data_dir)
        http.origin='http://127.0.0.1:'+str(http.server_port)
        print(http.origin,flush=True)
        if args.open:webbrowser.open(http.origin)
        try:http.serve_forever()
        except KeyboardInterrupt:pass
        finally:
            http.desk.cancel()
            if http.desk.worker:http.desk.worker.join(20)


if __name__=='__main__':
    main()
