"""Read-only GitHub access. No credentials passed to browsers or containers."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
from urllib.parse import urlsplit,quote
from urllib.request import urlopen,Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
from review import git

ENV={**os.environ,'GIT_TERMINAL_PROMPT':'0','GH_PROMPT_DISABLED':'1','GIT_LFS_SKIP_SMUDGE':'1','GH_NO_UPDATE_NOTIFIER':'1'}
HOSTS={'github.com'} | {s.strip().lower() for s in os.getenv("PR_SANDBOX_HOSTS","").split(",")
                       if re.fullmatch(r"[a-zA-Z0-9.-]+",s.strip())}
GH=shutil.which('gh')


def parse(raw):
    url=raw.strip().strip('/')
    if not url or len(url)>512: raise ValueError("Paste a GitHub PR link or owner/repository.")
    if url.startswith("git@github.com:"): url=url[15:]
    if '://' not in url:
        url="https://"+(url if url.split('/')[0].lower() in HOSTS else "github.com/"+url)
    u=urlsplit(url)
    if u.scheme!="https" or u.netloc.lower() not in HOSTS:
        raise ValueError("Use github.com or a GitHub Enterprise host allowed by this launcher.")
    m=re.fullmatch(r"/([A-Za-z0-9][A-Za-z0-9-]{0,99})/([A-Za-z0-9._-]{1,110})(?:(?:/pull/([1-9][0-9]{0,9})(?:/(?:files|commits|checks))?)|/pulls)?/?",u.path)
    if not m or m[2].removesuffix('.git') in ('','.','..'):
        raise ValueError("Use owner/repo or https://github.com/owner/repo/pull/123.")
    return u.netloc.lower(),m[1]+'/'+m[2].removesuffix('.git'),int(m[3] or 0)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None


def api(host,path,credential=None):
    if host not in HOSTS: raise ValueError('Host is not enabled.')
    if credential is not None:
        if host!='github.com':raise ValueError('Hosted GitHub App authorization is limited to github.com.')
        try:
            req=Request('https://api.github.com/'+path,headers={'Authorization':'Bearer '+credential,
                        'Accept':'application/vnd.github+json','User-Agent':'MergeFlight'})
            with build_opener(NoRedirect()).open(req,timeout=23) as response:
                raw=response.read(12*1024*1024+1)
                if len(raw)>12*1024*1024:raise ValueError('GitHub response exceeds the review limit.')
                return json.loads(raw)
        except HTTPError as e:
            raise ValueError(f'GitHub returned {e.code}. Check app installation and repository permissions.') from None
    if GH:
        p=sp.run([GH,'api','--hostname',host,'--method','GET',path],env=ENV,
                 capture_output=True,timeout=32)
        if p.returncode==0: return json.loads(p.stdout)
        error=p.stderr.decode(errors='replace')
        if 'HTTP 404' in error: raise ValueError('PR or repository unavailable. Check the link and your GitHub CLI permissions.')
        if 'HTTP 403' in error: raise ValueError('GitHub denied access. Check SSO, token permissions and rate limits.')
        if 'HTTP 401' in error: raise ValueError('GitHub credentials expired. Run gh auth login locally.')
    if host!='github.com' or path.startswith('user'):
        raise ValueError('Sign in locally with gh auth login to browse your repositories.')
    try:
        with urlopen(Request('https://api.github.com/'+path,headers={'User-Agent':'PR-Sandbox'}),timeout=20) as r:
            return json.load(r)
    except HTTPError as e:
        raise ValueError(f'GitHub returned {e.code}. Check access or sign in with gh auth login.') from None


def repos(page=1,host='github.com',credential=None):
    if credential is None:
        data=api(host,'user/repos?per_page=30&sort=pushed&page='+str(page))
    else:
        installations=api(host,'user/installations?per_page=100',credential).get('installations',[])
        data=[]
        for installation in installations[:30]:
            iid=int(installation['id'])
            for p in range(1,4):
                batch=api(host,f'user/installations/{iid}/repositories?per_page=100&page={p}',credential).get('repositories',[])
                data.extend(batch)
                if len(batch)<100:break
        unique={x['id']:x for x in data}
        data=sorted(unique.values(),key=lambda x:x.get('pushed_at') or '',reverse=True)[(page-1)*30:page*30]
    return [dict(title=x['full_name'],private=x['private'],url=x['html_url'],
                 detail=x.get('language') or '—',updated=x.get('pushed_at') or x.get('updated_at') or '') for x in data]


def lookup(raw,page=1,credential=None):
    host,repo,num=parse(raw)
    path='repos/'+repo+'/pulls'
    if not num:
        data=api(host,path+'?state=all&sort=updated&direction=desc&per_page=30&page='+str(page),credential)
        return {'repo':repo,'items':[dict(title=f"#{i['number']}  "+i['title'],url=i['html_url'],detail='merged' if i.get('merged_at') else i['state']) for i in data]}
    with ThreadPoolExecutor(max_workers=2) as pool:
        req=pool.submit(api,host,path+'/'+str(num),credential)
        fl=pool.submit(api,host,path+'/'+str(num)+'/files?per_page=100',credential)
        p,files=req.result(),fl.result()
    base,head=p['base']['sha'],p['head']['sha']
    if not all(re.fullmatch('[a-f0-9]{40}',sha) for sha in (base,head)):raise ValueError('GitHub did not return two commit IDs.')
    if not p['base']['repo'] or p['base']['repo']['full_name'].lower()!=repo.lower():
        raise ValueError('This repository moved. Paste its current URL.')
    body=re.sub(r'<!--.*?-->','',p.get('body') or '',flags=re.S)[:12000]
    rows=[dict(path=e['filename'],added=e['additions'],removed=e['deletions'],diff=(e.get('patch') or '')[:6000]) for e in files]
    from .discovery import discover
    recommendation=discover(host,repo,head,p['base']['repo'].get('language') or '',rows,credential)
    return dict(repo=repo,number=num,url=f'https://{host}/{repo}/pull/{num}',host=host,
                title=p['title'],body=body,base=base,head=head,baseRef=p['base']['ref'],headRef=p['head']['ref'],
                state='Merged' if p.get('merged') else 'Draft' if p.get('draft') else p['state'].title(),
                total=p['changed_files'],author=(p['user'] or {}).get('login',''),files=rows,language=p['base']['repo'].get('language') or '',
                private=p['base']['repo']['private'],add=p['additions'],remove=p['deletions'],recommendation=recommendation)


def fetch(meta,folder,credential=None):
    host,repo,number=parse(meta['url'])
    # Fail closed on stale plans before executing any code.
    now=api(host,'repos/'+repo+'/pulls/'+str(number),credential)
    if (now['base']['sha'],now['head']['sha'])!=(meta['base'],meta['head']):
        raise ValueError('The PR changed. Reload it and approve the new commits.')
    folder=Path(folder)
    git(folder,'init','--quiet','--bare')
    url=f'https://{host}/{repo}.git'
    args=['git','-C',str(folder),'-c','credential.helper=','-c','http.followRedirects=false',
          '-c','fetch.recurseSubmodules=false','-c','protocol.file.allow=never']
    if GH:args+=['-c','credential.helper=!gh auth git-credential']
    cmd=args+['fetch','--quiet','--no-tags','--depth=1',url,
              meta['base']+':refs/heads/base',meta['head']+':refs/heads/head']
    env=dict(ENV)
    if credential is not None:
        if not GH:raise ValueError('GitHub CLI is required by the hosted worker.')
        for k in ('GITHUB_TOKEN','GH_ENTERPRISE_TOKEN','GITHUB_ENTERPRISE_TOKEN'):env.pop(k,None)
        env['GH_TOKEN']=credential
    proc=sp.run(cmd,capture_output=True,timeout=100,env=env)
    if proc.returncode:
        raise ValueError('Git could not fetch both revisions. Check repository read access, available commit IDs and your network.')
    for key in ['base','head']:
        if git(folder,'rev-parse','refs/heads/'+key)!=meta[key]:raise ValueError('Fetched commit did not match the reviewed commit.')
    return folder
