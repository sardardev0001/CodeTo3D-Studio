"""Experimental HOM adapter. Actual ROP names and license capabilities depend on installation."""
import hou, json, runpy, sys
from pathlib import Path
source,config,output=map(Path,sys.argv[1:4]); output.mkdir(exist_ok=True)
settings=json.loads(config.read_text(encoding='utf-8'))
if settings.get('tracks'): raise RuntimeError('Houdini dashboard keyframes not implemented; use source code')
hou.hipFile.clear(suppress_save_prompt=True); sys.path.insert(0,str(source.parent))
sop=runpy.run_path(str(source))['build'](settings['parameters'])
if not isinstance(sop,hou.SopNode): raise TypeError('build(params) must return hou.SopNode')
hou.hipFile.save(str(output/'model.hip'))
rop=hou.node('/out').createNode('gltf')
for names,value in [(('soppath','sop_path'),sop.path()),(('file','filename','output'),str(output/'preview.glb'))]:
    parm=next((rop.parm(n) for n in names if rop.parm(n) is not None),None)
    if parm is None: raise RuntimeError('Unsupported Houdini glTF ROP parameter layout: '+str(names))
    parm.set(value)
rop.render()
geo=sop.geometry(); (output/'scene.json').write_text(json.dumps({'objects':[{'name':sop.name(),'vertices':len(geo.points()),'triangles':None}], 'animations':[]}),encoding='utf-8')
