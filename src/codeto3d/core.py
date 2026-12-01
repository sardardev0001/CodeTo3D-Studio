import json
import os
import re
import secrets
import shutil
import signal
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import uuid4

from .templates import TEMPLATES

ENGINE_SCRIPTS=Path(__file__).parent/'engine_scripts'
FORMATS={'glb':'preview.glb','obj':'model.obj','blend':'model.blend','fbx':'model.fbx','hip':'model.hip'}


def atomic(path: Path, text: str):
    temp=path.with_name(path.name+'.'+secrets.token_hex(6)+'.tmp')
    temp.write_text(text,encoding='utf-8'); os.replace(temp,path)


def write_json(path, data): atomic(path,json.dumps(data,ensure_ascii=False,indent=2))


def load(path): return json.loads(path.read_text(encoding='utf-8'))


def validate_glb(path):
    import struct
    with path.open('rb') as f:
        h=f.read(12)
        if len(h)!=12 or h[:4]!=b'glTF' or struct.unpack('<II',h[4:])!=(2,path.stat().st_size): raise ValueError('Invalid GLB header')
        chunk=f.read(8)
        if len(chunk)!=8: raise ValueError('Truncated GLB chunk header')
        length,kind=struct.unpack('<I4s',chunk)
        if kind!=b'JSON' or length%4 or length>32*1024*1024 or length>path.stat().st_size-20: raise ValueError('Invalid GLB JSON chunk')
        doc=json.loads(f.read(length))
        if not isinstance(doc,dict) or doc.get('asset',{}).get('version')!='2.0': raise ValueError('Invalid glTF document')
        if not doc.get('meshes'): raise ValueError('GLB has no meshes')
        # Self-contained binary only: no network or file references in previews.
        if any('uri' in x for x in doc.get('buffers',[])+doc.get('images',[])): raise ValueError('External GLB resources are not allowed')
    return {'meshes':len(doc['meshes']),'nodes':len(doc.get('nodes',[])),'animations':len(doc.get('animations',[])),'bytes':path.stat().st_size}


class Studio:
    def __init__(self, root):
        self.root=Path(root).resolve(); self.root.mkdir(parents=True,exist_ok=True)
        self.lock=threading.RLock(); self.jobs={}; self.processes={}; self.pool=ThreadPoolExecutor(max_workers=2,thread_name_prefix='build'); self.token=secrets.token_urlsafe(32)
        self.engines_path=self.root/'engines.json'

    def path(self, project):
        if not re.fullmatch('[a-f0-9]{32}',project): raise ValueError('Invalid project ID')
        p=self.root/project
        if p.is_symlink() or not p.is_dir() or p.resolve().parent!=self.root: raise FileNotFoundError('Project not found')
        return p

    def safe(self, p):
        p=Path(p)
        if not p.resolve().is_relative_to(self.root) or any(x.is_symlink() for x in [p,*p.parents] if x!=self.root and x.is_relative_to(self.root)):
            raise ValueError('Unsafe workspace path')
        return p

    def list(self):
        result=[]
        for d in sorted(self.root.iterdir()):
            if re.fullmatch('[a-f0-9]{32}',d.name) and d.is_dir() and not d.is_symlink():
                try: result.append(load(self.safe(d/'project.json')))
                except (OSError,ValueError): continue
        return result

    def create(self,name,engine):
        if engine not in TEMPLATES: raise ValueError('Unknown engine')
        with self.lock:
            project=uuid4().hex; p=self.root/project; p.mkdir()
            for sub in ('source','builds','checkpoints'): (p/sub).mkdir()
            data=dict(id=project,name=name,engine=engine,parameters={'height':5,'radius':1.3,'battlements':10},tracks=[],revision=0,last_build=None,created=time.time())
            write_json(p/'project.json',data); atomic(p/'source'/'main.py',TEMPLATES[engine]); self.checkpoint(project,'Initial project')
        return self.get(project)

    def get(self,project):
        p=self.path(project); data=load(self.safe(p/'project.json')); data['code']=self.safe(p/'source'/'main.py').read_text(encoding='utf-8'); return data

    def update(self,project,code,parameters,tracks,revision):
        with self.lock:
            p=self.path(project); d=self.get(project)
            if revision!=d['revision']: raise ValueError('Stale revision; reload before editing')
            self.checkpoint(project,'Before edit')
            atomic(self.safe(p/'source'/'main.py'),code)
            d.pop('code'); d.update(parameters=parameters,tracks=tracks,revision=revision+1); write_json(self.safe(p/'project.json'),d)
            return self.get(project)

    def checkpoint(self,project,label):
        with self.lock:
            p=self.path(project); d=self.get(project); key=uuid4().hex
            write_json(self.safe(p/'checkpoints'/f'{key}.json'),dict(id=key,label=label,created=time.time(),snapshot=d)); return key

    def history(self,project):
        p=self.path(project); result=[]
        for f in self.safe(p/'checkpoints').glob('*.json'):
            d=load(self.safe(f)); result.append({k:v for k,v in d.items() if k!='snapshot'})
        return sorted(result,key=lambda x:x['created'],reverse=True)

    def restore(self,project,key):
        if not re.fullmatch('[a-f0-9]{32}',key): raise ValueError('Invalid checkpoint')
        with self.lock:
            p=self.path(project); current=self.get(project); snap=load(self.safe(p/'checkpoints'/f'{key}.json'))['snapshot']; self.checkpoint(project,'Before restore')
            code=snap.pop('code'); snap['revision']=current['revision']+1
            atomic(self.safe(p/'source'/'main.py'),code); write_json(self.safe(p/'project.json'),snap); return self.get(project)

    def engine_paths(self):
        configured=load(self.safe(self.engines_path)) if self.engines_path.exists() else {}
        def locate(key,command):
            v=configured.get(key) or os.environ.get('CODETO3D_'+key.upper()) or shutil.which(command)
            if v and Path(v).is_file(): return str(Path(v).resolve())
            if os.name=='nt':
                patterns={'blender':'Blender Foundation/Blender */blender.exe','houdini':'Side Effects Software/Houdini */bin/hython.exe'}
                base=Path(os.environ.get('ProgramFiles','C:/Program Files')); candidates=sorted(base.glob(patterns[key]),reverse=True)
                if candidates:return str(candidates[0])
            return None
        b=locate('blender','blender'); h=locate('houdini','hython')
        native=os.environ.get('CODETO3D_NATIVE_PYTHON') or (shutil.which('python') if getattr(sys,'frozen',False) else sys.executable)
        return {'native':native,'blender':b,'geometry_nodes':b,'houdini':h}

    def set_engine(self,engine,path):
        if engine not in ('blender','houdini'): raise ValueError('Invalid external engine')
        p=Path(path).expanduser().resolve()
        if not p.is_file() or p.stem.lower()!=('blender' if engine=='blender' else 'hython'): raise ValueError('Select blender or hython executable')
        with self.lock:
            d=load(self.safe(self.engines_path)) if self.engines_path.exists() else {}; d[engine]=str(p); write_json(self.safe(self.engines_path),d)
        return self.engine_paths()

    def start(self,project,trust):
        if not trust: raise PermissionError('Explicit trust required: Python runs with your OS permissions')
        with self.lock:
            d=self.get(project); p=self.path(project); engine=d['engine']; exe=self.engine_paths().get(engine)
            if not exe: raise ValueError('Engine not installed or configured')
            if any(j['project']==project and j['state'] in ('queued','running') for j in self.jobs.values()): raise ValueError('Build already running')
            key=uuid4().hex; folder=self.safe(p/'builds'/key); folder.mkdir(); atomic(folder/'main.py',d['code']); write_json(folder/'config.json',{k:d[k] for k in ('parameters','tracks')})
            self.jobs[key]=dict(id=key,project=project,state='queued',revision=d['revision'],engine=engine,log='',error=None,created=time.time(),cancel=False)
            self.pool.submit(self.run,key,exe,folder); return dict(self.jobs[key])

    def run(self,key,exe,folder):
        j=self.jobs[key]; script=ENGINE_SCRIPTS/('blender.py' if j['engine']=='geometry_nodes' else j['engine']+'.py'); args=[str(folder/'main.py'),str(folder/'config.json'),str(folder)]
        if j['engine'] in ('blender','geometry_nodes'): cmd=[exe,'--background','--factory-startup','--disable-autoexec','--python-exit-code','1','--python',str(script),'--',*args]
        else: cmd=[exe,str(script),*args]
        env={k:v for k,v in os.environ.items() if k.upper() in {'PATH','SYSTEMROOT','WINDIR','TEMP','TMP','HOME','USERPROFILE','APPDATA','LOCALAPPDATA','PROGRAMFILES','PROGRAMFILES(X86)','LD_LIBRARY_PATH','LANG','LC_ALL','HFS','HOUDINI_PATH','SESI_LMHOST'}}
        env['PYTHONPATH']=str(Path(__file__).parent.parent); env['PYTHONUTF8']='1'
        proc=None; result={}
        try:
            with (folder/'build.log').open('wb') as log:
                with self.lock:
                    if j['cancel']: result['state']='cancelled'; return
                    proc=subprocess.Popen(cmd,cwd=folder,env=env,stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=os.name!='nt',creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name=='nt' else 0)
                    self.processes[key]=proc; j['state']='running'
                try: status=proc.wait(timeout=180)
                except subprocess.TimeoutExpired:
                    self.kill(proc); proc.wait(); raise RuntimeError('Build timeout (180 seconds)')
            with self.lock:
                if j['cancel']: result['state']='cancelled'; return
                if status!=0: raise RuntimeError(f'Engine exited with code {status}')
                info=validate_glb(self.safe(folder/'preview.glb')); scene=load(self.safe(folder/'scene.json'))
                p=self.path(j['project']); d=load(self.safe(p/'project.json'))
                result.update(state='success',info=info,scene=scene,stale=d['revision']!=j['revision'])
        except Exception as exc:
            with self.lock: result.update(state='cancelled' if j['cancel'] else 'failed',error=str(exc))
        finally:
            with self.lock:
                self.processes.pop(key,None)
                try:
                    with (folder/'build.log').open('rb') as f: f.seek(max(0,(folder/'build.log').stat().st_size-32000)); j['log']=f.read().decode('utf-8',errors='replace')
                except OSError: pass
                # Publish terminal state only after the complete log and artifact metadata are available.
                j.update(result)
                try:
                    if j['cancel']: j['state']='cancelled'
                    if j['state']=='success':
                        p=self.path(j['project']); d=load(self.safe(p/'project.json')); j['stale']=d['revision']!=j['revision']
                    write_json(self.safe(folder/'result.json'),j)
                    if j['state']=='success' and not j['stale']:
                        d['last_build']=key; write_json(self.safe(p/'project.json'),d)
                except (OSError,ValueError) as exc: j.update(state='failed',error='Cannot persist build result: '+str(exc))

    def close(self):
        with self.lock:
            for key in list(self.jobs):
                if self.jobs[key]['state'] in ('queued','running'): self.cancel(key)
        self.pool.shutdown(wait=True)

    def kill(self,proc):
        try:
            if os.name=='nt': subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True,timeout=10)
            else: os.killpg(proc.pid,signal.SIGKILL)
        except (OSError,subprocess.TimeoutExpired):
            if proc.poll() is None: proc.kill()

    def cancel(self,key):
        with self.lock:
            j=self.jobs[key]
            if j['state'] not in ('queued','running'): return dict(j)
            j['cancel']=True; proc=self.processes.get(key)
            if proc: self.kill(proc)
            return dict(j)

    def job(self,key):
        with self.lock:
            if key not in self.jobs: raise FileNotFoundError('Job not found')
            j=dict(self.jobs[key])
            if j['state']=='running':
                try:
                    p=self.path(j['project'])/'builds'/key/'build.log'
                    with p.open('rb') as f: f.seek(max(0,p.stat().st_size-32000)); j['log']=f.read().decode(errors='replace')
                except OSError: pass
            return j

    def artifact(self,project,build,fmt):
        if not re.fullmatch('[a-f0-9]{32}',build) or fmt not in FORMATS: raise ValueError('Invalid artifact')
        p=self.safe(self.path(project)/'builds'/build/FORMATS[fmt])
        if not p.is_file() or not self.safe(p.parent/'result.json').exists() or load(p.parent/'result.json')['state']!='success': raise FileNotFoundError('Successful artifact not available')
        return p

    def inspect(self,project,build):
        p=self.artifact(project,build,'glb'); d=load(self.safe(p.parent/'scene.json')); d['formats']=[k for k,v in FORMATS.items() if self.safe(p.parent/v).is_file()]; d['validation']=validate_glb(p); return d
