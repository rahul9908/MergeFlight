"""Suggest a test configuration using pinned repository metadata."""
import base64
import json


def recommend(language, names, package=None):
    names=set(names)
    package=package if isinstance(package,dict) else {}
    if 'package.json' in names:
        scripts=package.get('scripts')
        script=scripts.get('test','') if isinstance(scripts,dict) else ''
        script=script if isinstance(script,str) else ''
        deps=bool(package.get('dependencies') or package.get('devDependencies'))
        if script.strip()=='node --test' and not deps:
            return {'profile':'node','reason':'package.json declares the native Node runner.'}
        return {'profile':'custom','reason':'Node project needs its prepared dependencies.',
                'args':['npm','test'] if script else ['node','--test']}
    if 'pytest.ini' in names or 'pyproject.toml' in names or 'setup.py' in names or language=='Python':
        if 'pytest.ini' in names or 'pyproject.toml' in names or 'requirements.txt' in names:
            return {'profile':'pytest','reason':'Python project metadata detected. Dependencies may require a prepared image.'}
        return {'profile':'unittest','reason':'Python source detected.'}
    workflows=[
        ('go.mod',['go','test','./...'],'Go'),
        ('Cargo.toml',['cargo','test','--offline'],'Rust'),
        ('pom.xml',['mvn','-o','test'],'Maven'),
        ('build.gradle',['gradle','--offline','test'],'Gradle'),
        ('Gemfile',['bundle','exec','rake','test'],'Ruby'),
    ]
    for manifest,args,name in workflows:
        if manifest in names:return {'profile':'custom','reason':name+' manifest detected. Select a prepared offline toolchain.','args':args}
    if language in ('JavaScript','TypeScript'):
        return {'profile':'custom','reason':'A prepared JavaScript runtime is required.','args':['node','--test']}
    if language=='HTML' or 'index.html' in names:
        return {'profile':'browser','reason':'Static HTML detected. Configure a page and expected text.'}
    return {'profile':'inventory','reason':'No supported test manifest detected. Configure an appropriate custom runtime for application checks.'}


def discover(host,repo,head,language,files,credential=None):
    from .github import api
    names={x['path'] for x in files if '/' not in x['path']}
    package={}
    try:
        tree=api(host,'repos/'+repo+'/git/trees/'+head,credential)
        names.update(x['path'] for x in tree.get('tree',[]) if '/' not in x['path'])
        if 'package.json' in names:
            blob=api(host,'repos/'+repo+'/contents/package.json?ref='+head,credential)
            if 0<blob.get('size',0)<=250000 and blob.get('encoding')=='base64':
                package=json.loads(base64.b64decode(blob['content']))
    except (ValueError,KeyError,TypeError,OSError):
        pass
    return recommend(language,names,package)
