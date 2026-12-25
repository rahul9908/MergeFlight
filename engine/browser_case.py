"""Executed ONLY in disposable containers. One capture per observed interaction."""
import json,sys,time,urllib.request,os,subprocess
from playwright.sync_api import sync_playwright,expect
cfg=json.loads(sys.argv[1])
base=cfg['base']
url='http://127.0.0.1:3000'
steps=[]
requests=[]
errors=[]
results={}


def capture(label,key=''):
    page.wait_for_timeout(360)
    idx=len(steps)
    page.screenshot(path='/tmp/proof-%d.jpg'%idx,type='jpeg',quality=88,timeout=9000)
    steps.append(dict(label=label,key=key,n=idx,path=page.url.replace(url,'')))


def visit(path):
    response=page.goto(url+path,timeout=45000,wait_until='domcontentloaded')
    page.wait_for_timeout(550)
    if response is None or response.status>=400:
        results['matched']=False
        raise RuntimeError('Page did not return a successful HTTP response')


def static():
    visit(cfg['path'])
    capture('Open the page','browser')
    if cfg['selector']:
        page.locator(cfg['selector']).first.click(timeout=5000)
        capture('Click '+cfg['selector'],'browser')
    try:
        expect(page.locator('body')).to_contain_text(cfg['text'],timeout=5000,use_inner_text=True)
    except AssertionError:
        results['matched']=False
        if cfg.get('agent_model') or cfg.get('capture_metrics'):
            results['visible_text']=page.locator('body').inner_text()[:5000]
        capture('Expected text was missing','browser')
        return
    results['matched']=True
    results['browser']=cfg['text']
    if cfg.get('agent_model') or cfg.get('capture_metrics'):
        results['visible_text']=page.locator('body').inner_text()[:5000]
    capture('Check visible text','browser')


with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':1140,'height':670},reduced_motion='reduce')
    page.set_default_timeout(10000)
    page.on('response',lambda r:requests.append(dict(method=r.request.method,status=r.status,path=r.url.split('?')[0].replace(url,'')[:130])) if r.request.resource_type in ['document','fetch','xhr'] and r.url.startswith(url) and '_rsc=' not in r.url else None)
    page.on('pageerror',lambda e:errors.append(str(e)[:150]))
    try:
        static()
    except Exception as e:
        errors.append(str(e)[:430])
        try:capture('Stopped at this step')
        except Exception:pass
    browser.close()
print(json.dumps(dict(steps=steps,requests=requests[:45],errors=errors[:6],observations=results)))
