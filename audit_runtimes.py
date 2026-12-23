"""Operator audit of exact built-in image IDs, including remote worker images."""
import argparse
import datetime
import json
from pathlib import Path
import re
import subprocess
import tempfile
from review import docker_cmd
from engine.execution import IMAGES,AUDIT_PATH


def scan(tag,context=None):
    image_id=subprocess.check_output(docker_cmd(context,'image','inspect',tag,'--format','{{.Id}}'),text=True,timeout=30).strip()
    if not re.fullmatch(r'sha256:[a-f0-9]{64}',image_id):
        raise RuntimeError('Runtime image ID unavailable.')
    with tempfile.TemporaryDirectory(prefix='mergeflight-audit-') as temp:
        directory=Path(temp)
        report=directory/'cves.json'
        if context:
            archive=directory/'image.tar'
            subprocess.run(docker_cmd(context,'image','save','--output',str(archive),image_id),check=True,timeout=900)
            source='archive://'+str(archive)
        else:
            source='local://'+tag
        subprocess.run(['docker','scout','cves',source,'--only-severity','critical,high','--format','sarif','--output',str(report)],
                       check=True,timeout=1200)
        raw=json.loads(report.read_text(encoding='utf-8-sig'))
        rows=[r for run in raw['runs'] for r in run.get('results',[])]
        critical=high=0
        for row in rows:
            message=row['message']['text']
            if re.search(r'Severity\s*:\s*CRITICAL',message):critical+=1
            elif re.search(r'Severity\s*:\s*HIGH',message):high+=1
            else:raise RuntimeError('The scanner returned an unexpected finding format.')
    actual=subprocess.check_output(docker_cmd(context,'image','inspect',tag,'--format','{{.Id}}'),text=True,timeout=30).strip()
    if actual!=image_id:raise RuntimeError('Image tag changed during the scan. Retry.')
    return image_id,{'image':tag,'critical':critical,'high':high,'at':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='minutes'),'scanner':'Docker Scout'}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--context',help='Docker context of a dedicated worker')
    p.add_argument('--profile',choices=list(IMAGES),help='Scan one approved profile')
    args=p.parse_args()
    builtins=([IMAGES[args.profile]] if args.profile else sorted(set(IMAGES.values())))
    # Operator explicitly runs this tool only for the trusted, prepared images.
    existing=json.loads(AUDIT_PATH.read_text(encoding='utf8')) if AUDIT_PATH.is_file() else {}
    for tag in builtins:
        image,record=scan(tag,args.context)
        existing[image]=record
        print(f"{tag}: {record['critical']} critical, {record['high']} high.")
    candidate=AUDIT_PATH.with_suffix('.tmp')
    candidate.write_text(json.dumps(existing,indent=2),encoding='utf8')
    candidate.replace(AUDIT_PATH)


if __name__=='__main__':main()
