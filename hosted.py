"""HTTPS-proxied, per-user GitHub App beta gateway.

Each authorized GitHub account maps to its own remote SSH Docker worker.
No shared host credential or local Docker fallback is permitted here.
"""
from __future__ import annotations
import argparse
import base64
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import threading
import time
from http.cookies import SimpleCookie
from http.server import ThreadingHTTPServer
from urllib.parse import urlencode,parse_qs,urlsplit
from urllib.request import Request,build_opener
from engine.github import api,NoRedirect,GH
from studio import Desk,Handler,WEB


SESSION_NAME='__Host-mergeflight'
STATE_NAME='__Host-mergeflight-state'


def cookie(name,value,age):
    return f'{name}={value}; Path=/; Max-Age={int(age)}; Secure; HttpOnly; SameSite=Lax'


def cookie_value(headers,name):
    try:
        jar=SimpleCookie()
        jar.load(headers.get('Cookie',''))
        return jar[name].value if name in jar else ''
    except Exception:
        return ''


def validate_workers(mapping,inspect=None):
    if not isinstance(mapping,dict) or not mapping or len(mapping)>100:
        raise ValueError('Configure 1–100 GitHub user IDs with dedicated workers.')
    def default_inspect(context):
        p=subprocess.run(['docker','context','inspect',context,'--format','{{json .Endpoints.docker.Host}}'],
                         capture_output=True,text=True,timeout=10,check=True)
        return json.loads(p.stdout)
    inspect=inspect or default_inspect
    endpoints=set()
    for user_id,context in mapping.items():
        if not re.fullmatch(r'[1-9][0-9]{0,19}',str(user_id)) or not isinstance(context,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,63}',context):
            raise ValueError('Invalid account ID or Docker context name.')
        endpoint=inspect(context)
        parsed=urlsplit(endpoint)
        if parsed.scheme!='ssh' or not parsed.hostname or parsed.password or parsed.hostname in ('localhost','127.0.0.1','::1'):
            raise ValueError('Every hosted worker must be a remote SSH Docker context.')
        # Distinct hostnames required; aliases/users on the same VM are not isolated.
        if parsed.hostname.lower() in endpoints:
            raise ValueError('Each GitHub account must have its own worker host.')
        endpoints.add(parsed.hostname.lower())
    return mapping


class Sessions:
    def __init__(self,workers,data_dir,ttl=8*3600):
        self.workers=workers
        self.data_dir=Path(data_dir)
        self.ttl=ttl
        self.lock=threading.RLock()
        self.states={}
        self.sessions={}
        self.slots={k:threading.BoundedSemaphore(1) for k in workers}

    def begin(self):
        with self.lock:
            now=time.monotonic()
            self.states={k:v for k,v in self.states.items() if v[1]>now}
            if len(self.states)>=120:raise ValueError('Too many sign-in attempts. Try again later.')
            state,verifier=secrets.token_urlsafe(32),secrets.token_urlsafe(64)
            self.states[state]=(verifier,now+600)
        challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
        return state,challenge

    def consume(self,state,cookie_state):
        if not state or not cookie_state or not hmac.compare_digest(state.encode('utf8'),cookie_state.encode('utf8')):raise ValueError('Invalid sign-in state.')
        with self.lock:
            value=self.states.pop(state,None)
        if not value or value[1]<time.monotonic():raise ValueError('Sign-in expired. Try again.')
        return value[0]

    def create(self,user_id,token,expires):
        user_id=str(user_id)
        if user_id not in self.workers:raise ValueError('This account has not been assigned an isolated worker.')
        if not token.startswith('ghu_'):raise ValueError('Use a GitHub App user token.')
        age=min(self.ttl,max(0,int(expires)-30))
        if age<60:raise ValueError('GitHub token expires too soon.')
        with self.lock:
            if len(self.sessions)>=100:raise ValueError('Hosted session capacity reached.')
            sid=secrets.token_urlsafe(40)
            desk=Desk(self.data_dir/('account-'+user_id),credential=token,slot=self.slots[user_id],
                      worker_context=self.workers[user_id])
            self.sessions[sid]=(desk,time.monotonic()+age)
        return sid,age

    def get(self,sid):
        with self.lock:
            entry=self.sessions.get(sid)
            if entry and entry[1]>time.monotonic():return entry[0]
        if entry:self.remove(sid)
        return None

    def remove(self,sid):
        with self.lock:
            entry=self.sessions.pop(sid,None)
        if entry:
            desk=entry[0]
            try:desk.cancel()
            except Exception:pass

    def reap(self):
        with self.lock:
            expired=[sid for sid,(_,expiry) in self.sessions.items() if expiry<time.monotonic()]
        for sid in expired:self.remove(sid)


class HostedHandler(Handler):
    def desk(self):
        if getattr(self,'_session_desk',None) is None:
            self._session_desk=self.server.sessions.get(cookie_value(self.headers,SESSION_NAME))
        return self._session_desk

    def redirect(self,target,set_cookie=None):
        self.send_response(303)
        self.send_header('Location',target)
        self.send_header('Cache-Control','no-store')
        self.send_header('Referrer-Policy','no-referrer')
        if set_cookie:self.send_header('Set-Cookie',set_cookie)
        self.send_header('Content-Length','0')
        self.end_headers()

    def login_page(self,error=False):
        message='Sign-in could not be completed. Check your GitHub App authorization or contact the workspace administrator.' if error else 'Sign in with GitHub to open your isolated review workspace.'
        page=('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="/style.css"><title>MergeFlight · Sign in</title></head>'
              '<body class="authPage"><main class="loginPanel"><h1>MergeFlight</h1><p>'+message+'</p><a class="signinButton" href="/auth/start">Continue with GitHub</a></main></body></html>')
        self.reply(page.encode(),403 if error else 200,'text/html')

    def do_GET(self):
        self._session_desk=None
        if self.headers.get('Host')!=urlsplit(self.server.origin).netloc:return self.reply({},403)
        parsed=urlsplit(self.path)
        if parsed.path in ('/style.css','/favicon.svg'):
            file=WEB/parsed.path[1:]
            return self.reply(file.read_bytes(),200,'text/css' if file.suffix=='.css' else 'image/svg+xml')
        if parsed.path=='/login':return self.login_page()
        if parsed.path=='/auth/start':
            try:
                state,challenge=self.server.sessions.begin()
                query=urlencode({'client_id':self.server.client_id,'redirect_uri':self.server.origin+'/auth/callback',
                                 'state':state,'code_challenge':challenge,'code_challenge_method':'S256'})
                return self.redirect('https://github.com/login/oauth/authorize?'+query,cookie(STATE_NAME,state,600))
            except Exception:return self.login_page(True)
        if parsed.path=='/auth/callback':
            try:
                q=parse_qs(parsed.query)
                verifier=self.server.sessions.consume(q.get('state',[''])[0],cookie_value(self.headers,STATE_NAME))
                code=q.get('code',[''])[0]
                if not code or len(code)>1000:raise ValueError('Missing authorization code.')
                data=urlencode({'client_id':self.server.client_id,'client_secret':self.server.secret,
                                'code':code,'code_verifier':verifier,'redirect_uri':self.server.origin+'/auth/callback'}).encode()
                request=Request('https://github.com/login/oauth/access_token',data=data,
                                headers={'Accept':'application/json','Content-Type':'application/x-www-form-urlencoded'})
                with build_opener(NoRedirect()).open(request,timeout=20) as resp:
                    value=json.loads(resp.read(64000))
                token=value['access_token']
                user=api('github.com','user',token)
                self.server.sessions.reap()
                sid,age=self.server.sessions.create(user['id'],token,value.get('expires_in',3600))
                return self.redirect('/',cookie(SESSION_NAME,sid,age))
            except Exception:return self.login_page(True)
        if not self.desk():return self.redirect('/login')
        return super().do_GET()

    def handle_post(self, body):
        self._session_desk=None
        desk=self.desk()
        if not desk:return self.reply({'error':'Sign in again.'},401)
        if self.path=='/api/logout':
            if (self.headers.get('Host')!=urlsplit(self.server.origin).netloc or self.headers.get('Origin')!=self.server.origin
                or not hmac.compare_digest(self.headers.get('X-Studio','').encode('utf8'),desk.token.encode('utf8'))):
                return self.reply({},403)
            self.server.sessions.remove(cookie_value(self.headers,SESSION_NAME))
            self.response_cookie=cookie(SESSION_NAME,'',0)
            return self.reply({'ok':True})
        return super().handle_post(body)


class HostedServer(ThreadingHTTPServer):
    daemon_threads=True
    def service_actions(self):
        now=time.monotonic()
        if now-getattr(self,'last_reap',0)>60:
            self.last_reap=now
            threading.Thread(target=self.sessions.reap,daemon=True).start()


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--port',type=int,default=8080)
    p.add_argument('--data-dir',type=Path,default=Path.home()/'.local/share/mergeflight-hosted')
    args=p.parse_args()
    origin=os.environ.get('MERGEFLIGHT_PUBLIC_ORIGIN','').rstrip('/')
    u=urlsplit(origin)
    if u.scheme!='https' or not u.netloc or u.path or u.query or u.fragment or u.username:raise SystemExit('Set MERGEFLIGHT_PUBLIC_ORIGIN to the exact HTTPS origin.')
    client_id=os.environ.get('MERGEFLIGHT_GITHUB_CLIENT_ID','')
    secret=os.environ.get('MERGEFLIGHT_GITHUB_CLIENT_SECRET','')
    if not client_id or not secret or not GH:raise SystemExit('GitHub App credentials and GitHub CLI are required.')
    try:workers=validate_workers(json.loads(os.environ.get('MERGEFLIGHT_WORKERS_JSON','{}')))
    except (ValueError,subprocess.SubprocessError) as err:raise SystemExit(str(err))
    with HostedServer(('127.0.0.1',args.port),HostedHandler) as http:
        http.origin=origin
        http.client_id=client_id
        http.secret=secret
        http.sessions=Sessions(workers,args.data_dir)
        print(f'MergeFlight gateway listens on loopback:{http.server_port}; configure an HTTPS reverse proxy.',flush=True)
        try:http.serve_forever()
        except KeyboardInterrupt:pass
        finally:
            for sid in list(http.sessions.sessions):http.sessions.remove(sid)


if __name__=='__main__':main()
