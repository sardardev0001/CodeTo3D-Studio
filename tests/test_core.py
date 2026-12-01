import json, struct, time
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from codeto3d.api import create_app
from codeto3d.geometry import Scene
from codeto3d.core import validate_glb

@pytest.fixture
def api(tmp_path):
    app=create_app(tmp_path/'projects'); c=TestClient(app,base_url="http://127.0.0.1"); c.headers['X-Studio-Token']=app.state.studio.token
    yield c,app.state.studio
    app.state.studio.pool.shutdown(wait=True)

def data(r):
    assert r.status_code in (200,201,202),r.text
    assert set(r.json())=={'success','message','data','error','meta'}
    return r.json()['data']
def project(c,engine='native'): return data(c.post('/api/projects',json={'name':'Castle','engine':engine}))
def update(c,p,**kw):
    payload={k:p[k] for k in ('code','parameters','tracks','revision')}; payload.update(kw)
    return data(c.put('/api/projects/'+p['id'],json=payload))
def build(c,p):
    j=data(c.post('/api/projects/'+p['id']+'/build',json={'trust':True}));
    for _ in range(200):
        v=data(c.get('/api/jobs/'+j['id']))
        if v['state'] in ('success','failed','cancelled'):return v
        time.sleep(.025)
    pytest.fail('Job did not finish')

def test_full_build_export_animation_restore(api):
    c,s=api; p=project(c); j=build(c,p); assert j['state']=='success',j
    ident=p['id']; prefix=f'/api/projects/{ident}/builds/{j["id"]}'
    info=data(c.get(prefix+'/inspect')); assert set(info['formats'])=={'obj','glb'}; assert info['validation']['animations']==1; assert len(info['objects'])==28
    blob=c.get(prefix+'/glb').content; assert blob[:4]==b'glTF'; assert struct.unpack('<I',blob[8:12])[0]==len(blob); assert c.get(prefix+'/obj').content.startswith(b'o Foundation')
    p=data(c.get('/api/projects/'+ident)); history=data(c.get('/api/projects/'+ident+'/history')); old=history[-1]['id']
    p=update(c,p,parameters={'height':7,'radius':1.5,'battlements':6},tracks=[{'name':'Gate','times':[0,2,4],'positions':[[0,1,.47],[0,4,.47],[0,1,.47]]}]); j2=build(c,p); assert j2['state']=='success',j2; assert len(j2['scene']['objects'])==20; assert j2['scene']['animations'][0]['times']==[0,2,4]
    p=data(c.get('/api/projects/'+ident)); restored=data(c.post('/api/projects/'+ident+'/restore/'+old)); assert restored['parameters']['height']==5; assert restored['revision']>p['revision']
    assert data(c.get('/api/projects'))[0]['id']==ident
    assert validate_glb(s.path(ident)/'builds'/j['id']/'preview.glb')['meshes']==28

def test_failed_build_preserves_last_good(api):
    c,s=api; p=project(c); j=build(c,p); assert j['state']=='success'
    p=data(c.get('/api/projects/'+p['id'])); p=update(c,p,code='raise RuntimeError("intentional")'); bad=build(c,p); assert bad['state']=='failed'; assert 'intentional' in bad['log']; assert data(c.get('/api/projects/'+p['id']))['last_build']==j['id']

def test_auth_trust_revision_and_input(api):
    c,s=api; p=project(c); ident=p['id']; path='/api/projects/'+ident
    assert c.get('/api/projects',headers={'X-Studio-Token':'wrong'}).status_code==403
    assert c.get('/api/projects',headers={'origin':'https://untrusted.example'}).status_code==403
    assert c.get('/api/projects',headers={'host':'example.com'}).status_code==403
    assert c.post(path+'/build',json={'trust':False}).status_code==403
    assert c.get('/api/projects/..%2Fsecret').status_code in (400,404)
    p2=update(c,p); assert p2['revision']==1
    assert c.put(path,json={k:p[k] for k in ('code','parameters','tracks','revision')}).status_code==400
    assert c.put(path,json={'code':p2['code'],'parameters':{},'tracks':[{'name':'Gate','times':[2,1],'positions':[[0,0,0],[1,1,1]]}],'revision':1}).status_code==422
    assert c.post('/api/projects',json={'name':'bad','engine':'fake'}).status_code==400
    assert c.post(path+'/ai',json={'endpoint':'http://example.org/v1','model':'test','instruction':'fix'}).status_code==403

def test_missing_engine(api,monkeypatch):
    c,s=api; p=project(c,'blender'); monkeypatch.setattr(s,'engine_paths',lambda:{'blender':None}); assert c.post('/api/projects/'+p['id']+'/build',json={'trust':True}).status_code==400

def test_persistence(api):
    c,s=api; p=project(c); j=build(c,p); assert j['state']=='success'
    app=create_app(s.root); d=TestClient(app,base_url="http://127.0.0.1"); d.headers['X-Studio-Token']=app.state.studio.token; assert data(d.get('/api/projects/'+p['id']))['last_build']==j['id']; assert d.get(f'/api/projects/{p["id"]}/builds/{j["id"]}/glb').status_code==200; app.state.studio.pool.shutdown()

def test_scene_invalid(tmp_path):
    s=Scene();
    with pytest.raises(ValueError):s.save(tmp_path)
    with pytest.raises(ValueError):s.box('invalid',(-1,1,1))
    s.box('cube');
    with pytest.raises(ValueError):s.box('cube')
    with pytest.raises(ValueError):s.keyframes('cube',[1,0],[(0,0,0),(1,1,1)])
    s.save(tmp_path); assert validate_glb(tmp_path/'preview.glb')['meshes']==1

def test_cancel(api):
    c,s=api; p=project(c); p=update(c,p,code='import time\ndef build(scene,params):\n    time.sleep(60)\n'); j=data(c.post('/api/projects/'+p['id']+'/build',json={'trust':True})); data(c.post('/api/jobs/'+j['id']+'/cancel'))
    for _ in range(200):
        q=data(c.get('/api/jobs/'+j['id']));
        if q['state']=='cancelled':return
        time.sleep(.02)
    pytest.fail(q)

def test_ai_proposal_mock_transport(monkeypatch):
    from codeto3d import ai
    class Resp:
        def raise_for_status(self): pass
        def json(self): return {'choices':[{'message':{'content':'def build(scene, params):\n    scene.box("New")'}}]}
    class Client:
        def __init__(self,**kw): assert kw['follow_redirects'] is False
        def __enter__(self):return self
        def __exit__(self,*a):pass
        def post(self,url,**kw): assert url=='http://127.0.0.1:11434/v1/chat/completions';return Resp()
    monkeypatch.setattr(ai.httpx,'Client',Client)
    assert 'scene.box' in ai.propose('http://127.0.0.1:11434/v1','model','',False,'','make box','','native')
