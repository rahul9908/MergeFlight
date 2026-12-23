"""Keep feature claims, test results and limitations distinct."""
import re
from .execution import CUSTOM

def claims(meta):
    lines=[x.strip(' -#*[]x\t') for x in re.split(r'\n+|(?<=[.!?])\s+(?=[A-Z])',meta['body'])]
    candidates=[x[:165] for x in lines if len(x)>14 and not x.startswith(('http','Branch:', 'CI run ', 'tests/', 'Root cause:', '\x60\x60\x60'))]
    return candidates[:3] or [meta['title']]


def summary(meta,opts,result):
    profile=opts['profile']
    b,h=result['base'],result['head']
    items=[]
    def row(key,title,status,detail):
        items.append(dict(key=key,title=title,status=status,detail=detail))
    def assertion(key,title,valid,detail):
        row(key,title,'unverified' if valid is None else ('passed' if valid else 'failed'),detail)
    if profile in ('browser','custom-browser'):
        new=h['observations'].get('browser')
        old=b['observations'].get('browser')
        assertion('browser',opts['text'],True if new else h['observations'].get('matched'),
                  f"Expected text at {opts['path']}. Base {'matched' if old else 'did not confirm it'}. PR {'matched' if new else 'did not confirm it'}.")
    elif profile=='inventory':
        row('summary','Repository snapshot','observed','Base and PR inventories are shown side by side. No application tests were run.')
    else:
        label={'pytest':'Pytest','source':'Python and JSON syntax','node':'Node tests','unittest':'Python unittest','custom':'Custom command',**CUSTOM}[profile]
        if b['verified'] and h['verified']:
            title={(1,0):'Failing base, passing PR',(0,1):'New failure on the PR',(1,1):'Both revisions failed',(0,0):'Both revisions passed'}[(b['code'],h['code'])]
            row('summary',title,'observed',f"Base — {b['summary']}. PR — {h['summary']}.")
        for k,name,side in [('base','Base',b),('head','PR',h)]:
            assertion(k,label+' · '+name,side['code']==0 if side['verified'] else None,side['summary']+'. Exit code '+str(side['code'])+'.')
        if profile!='source':
            testpath=r'(^|/)(__tests__|tests?|specs?)/|(^|/)test_[^/]+\.py$|(_test\.py|\.(spec|test)\.[cm]?[jt]sx?)$'
            changed=[f['path'] for f in meta.get('files',[]) if re.search(testpath,f['path'],re.I)]
            if changed:
                row('changedtests','Test files changed too','observed',
                    'The two commits may run different tests. Check the diff in '+', '.join(changed[:3])+'.')
    for n,text in enumerate(claims(meta)):
        row('claim'+str(n),text,'unverified','This statement comes from the PR. Link it to a concrete check before relying on it.')
    return items
