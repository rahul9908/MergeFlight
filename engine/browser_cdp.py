"""Chromium evidence collector for the minimal, offline browser runtime."""
import base64
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from urllib.parse import urlsplit
import websocket

cfg=json.loads(sys.argv[1])
origin='http://127.0.0.1:3000'
steps,requests,errors=[],[],[]
observations={}
methods={}


class DevTools:
    def __init__(self,url):
        self.ws=websocket.create_connection(url,timeout=9,suppress_origin=True)
        self.seq=0
    def call(self,method,params=None):
        self.seq+=1
        ident=self.seq
        self.ws.send(json.dumps({'id':ident,'method':method,'params':params or {}}))
        while True:
            msg=json.loads(self.ws.recv())
            event,data=msg.get('method'),msg.get('params',{})
            if event=='Network.requestWillBeSent' and len(methods)<100:
                methods[data['requestId']]=data['request']['method']
            if event=='Network.responseReceived' and len(requests)<45:
                resp=data['response']
                if resp['url'].startswith(origin+'/') and data.get('type') in ('Document','Fetch','XHR'):
                    requests.append({'method':methods.get(data['requestId'],'GET'),'status':int(resp['status']),
                                     'path':urlsplit(resp['url']).path[:130]})
            if event=='Runtime.exceptionThrown' and len(errors)<6:
                errors.append('Page script exception')
            if msg.get('id')==ident:
                if 'error' in msg:
                    raise RuntimeError('Chromium command failed: '+method)
                return msg.get('result',{})
    def evaluate(self,expression):
        result=self.call('Runtime.evaluate',{'expression':expression,'returnByValue':True})
        if result.get('exceptionDetails'):
            raise RuntimeError('Page evaluation failed')
        return result.get('result',{}).get('value')
    def close(self):
        self.ws.close()


def wait_for(fn,seconds=7):
    until=time.monotonic()+seconds
    while time.monotonic()<until:
        value=fn()
        if value:return value
        time.sleep(.15)
    return None


def capture(cdp,label):
    time.sleep(.18)
    index=len(steps)
    image=cdp.call('Page.captureScreenshot',{'format':'jpeg','quality':85,'captureBeyondViewport':False})
    with open('/tmp/proof-%d.jpg'%index,'wb') as out:
        out.write(base64.b64decode(image['data']))
    loc=cdp.evaluate('location.pathname') or '/'
    steps.append({'label':label,'key':'browser','n':index,'path':str(loc)[:180]})


def review(cdp):
    for domain in ('Page','Network','Runtime'):
        cdp.call(domain+'.enable')
    cdp.call('Emulation.setDeviceMetricsOverride',{'width':1140,'height':670,'deviceScaleFactor':1,'mobile':False})
    nav=cdp.call('Page.navigate',{'url':origin+cfg['path']})
    if nav.get('errorText'):
        raise RuntimeError('Browser navigation failed')
    if not wait_for(lambda:cdp.evaluate("location.origin === "+json.dumps(origin)+" && document.readyState !== 'loading'"),15):
        raise RuntimeError('Page did not become ready')
    capture(cdp,'Open the page')
    if requests and requests[0]['status']>=400:
        observations['matched']=False
        return
    if cfg['selector']:
        selector=json.dumps(cfg['selector'])
        point=wait_for(lambda:cdp.evaluate("(function(){const e=document.querySelector("+selector+");if(!e)return null;e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect();return r.width&&r.height?{x:r.x+r.width/2,y:r.y+r.height/2}:null})()"),5)
        if not point:
            raise RuntimeError('Requested element is missing')
        for kind in ('mousePressed','mouseReleased'):
            cdp.call('Input.dispatchMouseEvent',{'type':kind,'x':point['x'],'y':point['y'],'button':'left','clickCount':1})
        capture(cdp,'Click '+cfg['selector'])
    match=wait_for(lambda:cdp.evaluate("!!document.body && document.body.innerText.includes("+json.dumps(cfg['text'])+")"),5)
    observations['matched']=bool(match)
    if match:observations['browser']=cfg['text']
    if cfg.get('agent_model') or cfg.get('capture_metrics'):
        observations['visible_text'] = str(cdp.evaluate("document.body.innerText.slice(0,5000)") or "")[:5000]
    capture(cdp,'Check visible text' if match else 'Expected text was missing')


chrome=shutil.which('chromium') or shutil.which('chromium-browser')
if not chrome:
    raise RuntimeError('Chromium is unavailable in the selected runtime')
proc=subprocess.Popen([chrome,'--headless=new','--no-sandbox','--disable-dev-shm-usage',
                       '--disable-gpu','--disable-background-networking','--disable-extensions',
                       '--remote-debugging-port=9222','--remote-debugging-address=127.0.0.1',
                       '--user-data-dir=/tmp/mergeflight-chrome','about:blank'],
                      stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
cdp=None
try:
    def tab():
        try:
            with urllib.request.urlopen('http://127.0.0.1:9222/json/list',timeout=.8) as resp:
                return next((p['webSocketDebuggerUrl'] for p in json.load(resp) if p.get('type')=='page'),None)
        except OSError:
            return None
    endpoint=wait_for(tab,15)
    if not endpoint or not endpoint.startswith('ws://127.0.0.1:9222/'):
        raise RuntimeError('Chromium did not start')
    cdp=DevTools(endpoint)
    review(cdp)
except Exception as err:
    errors.append(str(err)[:350])
    if cdp:
        try:capture(cdp,'Stopped at this step')
        except Exception:pass
finally:
    if cdp:cdp.close()
    proc.terminate()
    try:proc.wait(timeout=4)
    except subprocess.TimeoutExpired:proc.kill();proc.wait()

print(json.dumps({'steps':steps,'requests':requests,'errors':errors[:6],'observations':observations}))
