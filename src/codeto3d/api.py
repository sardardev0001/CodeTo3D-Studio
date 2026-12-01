import os
from contextlib import asynccontextmanager
from starlette.concurrency import run_in_threadpool
from . import __version__
from pathlib import Path
from uuid import uuid4
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, HTMLResponse, FileResponse
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, field_validator
from .core import Studio
from .ai import propose

WEB=Path(__file__).parent/'web'

class Create(BaseModel):
    name: str=Field(min_length=1,max_length=100)
    engine: str='native'
class Track(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    name: str=Field(min_length=1,max_length=200)
    times: list[float]=Field(min_length=2,max_length=500)
    positions: list[tuple[float,float,float]]=Field(min_length=2,max_length=500)
    @field_validator('times')
    @classmethod
    def order(cls,v):
        import math
        if not all(math.isfinite(t) for t in v) or v[0]<0 or v[-1]>3600 or any(a>=b for a,b in zip(v,v[1:])): raise ValueError('Times must increase, 0..3600 seconds')
        return v
class Edit(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    code: str=Field(max_length=200000)
    parameters: dict[str,float|int|str|bool]=Field(max_length=100)
    tracks: list[Track]=Field(default_factory=list,max_length=50)
    revision: int=Field(ge=0)
class Build(BaseModel): trust: bool=False
class Engine(BaseModel): path: str=Field(max_length=1000)
class AI(BaseModel):
    endpoint: str=Field(max_length=1000)
    model: str=Field(min_length=1,max_length=200)
    key: str=Field(default='',max_length=4096)
    remote: bool=False
    instruction: str=Field(min_length=1,max_length=10000)
    log: str=Field(default='',max_length=32000)


def create_app(root=None):
    studio=Studio(root or os.environ.get('CODETO3D_HOME') or Path.home()/'CodeTo3D'/'Projects')
    @asynccontextmanager
    async def lifespan(app):
        try: yield
        finally: await run_in_threadpool(studio.close)
    app=FastAPI(title='CodeTo3D Local API',docs_url=None,redoc_url=None,openapi_url=None,lifespan=lifespan); app.state.studio=studio
    def envelope(request,data=None,error=None,status=200):
        return JSONResponse({'success':error is None,'message':'OK' if error is None else error[1],'data':data if error is None else None,'error':None if error is None else {'code':error[0],'details':None},'meta':{'request_id':request.state.rid}},status_code=status)
    @app.middleware('http')
    async def guard(request,call_next):
        request.state.rid=uuid4().hex
        host=request.headers.get('host','').split(':')[0]; origin=request.headers.get('origin')
        if host not in ('localhost','127.0.0.1') or (origin and origin not in ('http://'+request.headers.get('host',''),)):
            return envelope(request,error=('FORBIDDEN','Local host only'),status=403)
        if request.url.path.startswith('/api/') and request.headers.get('x-studio-token')!=studio.token:
            return envelope(request,error=('FORBIDDEN','Missing local session token'),status=403)
        if request.method in ('POST','PUT'):
            try: length=int(request.headers.get('content-length','0'))
            except ValueError: length=-1
            if length<0 or length>1024*1024: return envelope(request,error=('LIMIT','Request too large'),status=413)
            # Bound actual bytes, not just a client-controlled Content-Length.
            body=bytearray()
            async for chunk in request.stream():
                if len(body)+len(chunk)>1024*1024: return envelope(request,error=('LIMIT','Request too large'),status=413)
                body.extend(chunk)
            request._body=bytes(body)  # Starlette replays the cached body to the route.
        response=await call_next(request); response.headers['X-Request-ID']=request.state.rid; response.headers['Cache-Control']='no-store'; response.headers['X-Content-Type-Options']='nosniff'; response.headers['X-Frame-Options']='DENY'; response.headers['Referrer-Policy']='no-referrer'; response.headers['Content-Security-Policy']="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' blob: data:; connect-src 'self'; object-src 'none'; frame-ancestors 'none'";
        if request.url.path.startswith(('/studio','/monaco')):
            response.headers['Content-Security-Policy']="default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' blob: data:; connect-src 'self'; font-src 'self' data:; worker-src 'self' blob:; object-src 'none'; frame-ancestors 'none'"
        return response
    @app.exception_handler(RequestValidationError)
    async def invalid(request,exc): return envelope(request,error=('VALIDATION','Invalid request data'),status=422)
    @app.exception_handler(HTTPException)
    async def http_error(request,exc): return envelope(request,error=('HTTP_ERROR',str(exc.detail)),status=exc.status_code)
    for typ,status,code in [(ValueError,400,'INVALID'),(FileNotFoundError,404,'NOT_FOUND'),(PermissionError,403,'FORBIDDEN'),(KeyError,404,'NOT_FOUND'),(RuntimeError,502,'ENGINE_ERROR')]:
        async def handler(request,exc,status=status,code=code): return envelope(request,error=(code,str(exc)),status=status)
        app.add_exception_handler(typ,handler)
    @app.get('/')
    def index(): return HTMLResponse((WEB/'index.html').read_text(encoding='utf-8').replace('__SESSION_TOKEN__',studio.token))
    @app.get('/static/{name}')
    def static(name:str):
        if name not in ('app.js','viewer.js','style.css'): raise HTTPException(404,'Not found')
        return FileResponse(WEB/name)
    @app.get('/session')
    def session(): return {"token":studio.token}
    @app.get('/health')
    def health(): return {'status':'ok','version':__version__}
    @app.get('/api/engines')
    def engines(r:Request): return envelope(r,studio.engine_paths())
    @app.put('/api/engines/{name}')
    def set_engine(r:Request,name:str,body:Engine): return envelope(r,studio.set_engine(name,body.path))
    @app.get('/api/projects')
    def projects(r:Request): return envelope(r,studio.list())
    @app.post('/api/projects')
    def create(r:Request,body:Create): return envelope(r,studio.create(body.name,body.engine),status=201)
    @app.get('/api/projects/{p}')
    def get(r:Request,p:str): return envelope(r,studio.get(p))
    @app.put('/api/projects/{p}')
    def edit(r:Request,p:str,body:Edit):
        if any(len(t.times)!=len(t.positions) for t in body.tracks): raise ValueError('Keyframe lengths differ')
        return envelope(r,studio.update(p,body.code,body.parameters,[t.model_dump() for t in body.tracks],body.revision))
    @app.post('/api/projects/{p}/build')
    def build(r:Request,p:str,body:Build): return envelope(r,studio.start(p,body.trust),status=202)
    @app.get('/api/jobs/{j}')
    def job(r:Request,j:str): return envelope(r,studio.job(j))
    @app.post('/api/jobs/{j}/cancel')
    def cancel(r:Request,j:str): return envelope(r,studio.cancel(j))
    @app.get('/api/projects/{p}/history')
    def history(r:Request,p:str): return envelope(r,studio.history(p))
    @app.post('/api/projects/{p}/checkpoint')
    def checkpoint(r:Request,p:str): return envelope(r,studio.checkpoint(p,'Manual checkpoint'))
    @app.post('/api/projects/{p}/restore/{c}')
    def restore(r:Request,p:str,c:str): return envelope(r,studio.restore(p,c))
    @app.get('/api/projects/{p}/builds/{b}/inspect')
    def inspect(r:Request,p:str,b:str): return envelope(r,studio.inspect(p,b))
    @app.get('/api/projects/{p}/builds/{b}/{fmt}')
    def artifact(p:str,b:str,fmt:str):
        path=studio.artifact(p,b,fmt); return FileResponse(path,filename=path.name)
    @app.post('/api/projects/{p}/ai')
    def ai(r:Request,p:str,body:AI):
        d=studio.get(p); return envelope(r,{'code':propose(body.endpoint,body.model,body.key,body.remote,d['code'],body.instruction,body.log,d['engine']),'revision':d['revision']})
    dist=Path(os.environ.get('CODETO3D_WEB_DIST', str(Path(__file__).resolve().parents[2]/'apps'/'studio'/'out')))
    monaco=Path(os.environ.get('CODETO3D_MONACO_DIST', str(Path(__file__).resolve().parents[2]/'apps'/'studio'/'node_modules'/'monaco-editor'/'min')))
    if dist.is_dir(): app.mount('/studio',StaticFiles(directory=dist,html=True),name='studio')
    if monaco.is_dir(): app.mount('/monaco',StaticFiles(directory=monaco),name='monaco')
    return app
