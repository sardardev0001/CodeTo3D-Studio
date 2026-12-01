"""Regression checks for the public-preview hardening pass."""
import struct
import pytest
from fastapi.testclient import TestClient
from codeto3d import __version__, ai
from codeto3d.api import create_app
from codeto3d.core import validate_glb


def test_version_and_body_limits(tmp_path):
    with TestClient(create_app(tmp_path), base_url='http://127.0.0.1') as c:
        token=c.get('/session').json()['token']
        assert c.get('/health').json()['version']==__version__
        headers={'X-Studio-Token':token,'Content-Type':'application/json'}
        response=c.post('/api/projects',headers=headers,content=b'x'*(1024*1024+1))
        assert response.status_code==413
        response=c.post('/api/projects',headers={**headers,'Content-Length':'10'},content=b'x'*(1024*1024+1))
        assert response.status_code==413
        assert c.post('/api/projects',headers=headers,json={'name':'Valid'}).status_code==201
        assert c.get('/session').headers['cache-control']=='no-store'


@pytest.mark.parametrize('payload',[b'',b'glTF'+struct.pack('<II',2,12),b'glTF'+struct.pack('<II',2,20)+struct.pack('<I4s',1024,b'JSON')])
def test_truncated_glb(tmp_path,payload):
    p=tmp_path/'bad.glb'; p.write_bytes(payload)
    with pytest.raises(ValueError): validate_glb(p)


@pytest.mark.parametrize('content',['```','```python\n```','not valid Python !','   '])
def test_bad_ai_response(monkeypatch,content):
    class Response:
        def raise_for_status(self): pass
        def json(self): return {'choices':[{'message':{'content':content}}]}
    class Client:
        def __init__(self,**kwargs): pass
        def __enter__(self): return self
        def __exit__(self,*args): pass
        def post(self,*args,**kwargs): return Response()
    monkeypatch.setattr(ai.httpx,'Client',Client)
    with pytest.raises(ValueError): ai.propose('http://127.0.0.1:11434/v1','test','',False,'','fix','','native')
