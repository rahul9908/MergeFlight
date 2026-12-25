"""Local installation and first-run checks. No project code runs here."""
from pathlib import Path
import argparse
from review import docker_cmd
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
RUNTIMES=[
    ('mergeproof-python:3','runtime/Python.Alpine.Dockerfile'),
    ('mergeproof-py:3','runtime/Pytest.Alpine.Dockerfile'),
    ('mergeproof-node:4','runtime/Node.Alpine.Dockerfile'),
    ('mergeflight-browser:3','runtime/Browser.Alpine.Dockerfile'),
]


def run(args,quiet=False,timeout=None):
    try:return subprocess.run(args,cwd=ROOT,timeout=timeout,stdout=subprocess.DEVNULL if quiet else None,stderr=subprocess.DEVNULL if quiet else None).returncode==0
    except (OSError,subprocess.TimeoutExpired):return False


def doctor():
    tools={name:bool(shutil.which(name)) for name in ('git','gh','docker')}
    docker=tools['docker'] and run(['docker','info'],True,10)
    connected=tools['gh'] and run(['gh','auth','status','--hostname','github.com'],True,10)
    images={tag:docker and run(docker_cmd(None,'image','inspect',tag),True,8) for tag,_ in RUNTIMES}
    return {'tools':tools,'docker':docker,'connected':connected,'images':images}


def ask(message):
    try:return input(message+' [y/N] ').strip().lower() in ('y','yes')
    except (EOFError,KeyboardInterrupt):return False


def main():
    parser=argparse.ArgumentParser(description='MergeFlight workstation setup')
    parser.add_argument('--doctor',action='store_true')
    parser.add_argument('--prepare',action='store_true')
    parser.add_argument('--connect',action='store_true')
    parser.add_argument('--open',action='store_true')
    args=parser.parse_args()
    state=doctor()
    print('MergeFlight workstation')
    for name,ready in state['tools'].items():print(f'  {name:12} {"ready" if ready else "missing"}')
    print('  Docker      '+('ready' if state['docker'] else 'start Docker Desktop or Engine'))
    print('  GitHub      '+('signed in' if state['connected'] else 'public access'))
    print('  Runtimes    '+str(sum(state['images'].values()))+'/'+str(len(RUNTIMES)))
    if args.doctor:return 0 if all(state['tools'].values()) and state['docker'] and all(state['images'].values()) else 1
    if args.prepare and not state['docker']:
        print('Start Docker before preparing runtimes.')
        return 1
    if args.connect and not state['tools']['gh']:
        print('Install GitHub CLI before connecting your account.')
        return 1
    if state['tools']['gh'] and (args.connect or (not state['connected'] and args.open and ask('Connect GitHub?'))):
        run(['gh','auth','login','--hostname','github.com','--web','--git-protocol','https'])
    if state['docker'] and (args.prepare or (args.open and not all(state['images'].values()) and ask('Build missing offline runtime images?'))):
        for tag,file in RUNTIMES:
            if not state['images'][tag]:
                if not run(['docker','build','--tag',tag,'--file',file,'runtime']):
                    print('Runtime preparation stopped. Start the workspace and retry setup when ready.')
                    if not args.open:return 1
                    break
    if args.open:
        return subprocess.call([sys.executable,str(ROOT/'studio.py'),'--open'],cwd=ROOT)
    return 0


if __name__=='__main__':sys.exit(main() or 0)
