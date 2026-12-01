"""Executed only by Blender. Blender 4.x+ node API; version compatibility must be tested."""
import bpy, json, runpy, sys, math
from pathlib import Path
source, config, output = map(Path,sys.argv[sys.argv.index('--')+1:][:3]); output.mkdir(exist_ok=True)
settings=json.loads(config.read_text(encoding='utf-8'))
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
sys.path.insert(0,str(source.parent))
ns=runpy.run_path(str(source)); ns['build'](settings['parameters'])
for track in settings.get('tracks',[]):
    obj=bpy.data.objects.get(track['name'])
    if obj is None: raise ValueError('Missing animation target: '+track['name'])
    for t,p in zip(track['times'],track['positions']):
        # UI canonical Y-up -> Blender Z-up (glTF export inverse).
        obj.location=(p[0],-p[2],p[1]); obj.keyframe_insert(data_path='location',frame=round(t*24)+1)
    bpy.context.scene.frame_end=max(bpy.context.scene.frame_end,round(max(track['times'])*24)+1)
bpy.context.scene.render.fps=24; bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(output/'model.blend'))
bpy.ops.export_scene.gltf(filepath=str(output/'preview.glb'),export_format='GLB',export_animations=True)
if hasattr(bpy.ops.wm,'obj_export'):
    bpy.ops.wm.obj_export(filepath=str(output/'model.obj'))
if hasattr(bpy.ops.export_scene,'fbx'):
    bpy.ops.export_scene.fbx(filepath=str(output/'model.fbx'),bake_anim=True)
stats=[]
for ob in bpy.context.scene.objects:
    if ob.type=='MESH':
        ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); mesh=ev.to_mesh()
        mesh.calc_loop_triangles(); stats.append(dict(name=ob.name,vertices=len(mesh.vertices),triangles=len(mesh.loop_triangles),translation=[ob.location.x,ob.location.z,-ob.location.y])); ev.to_mesh_clear()
(output/'scene.json').write_text(json.dumps(dict(objects=stats,animations=settings.get('tracks',[]))),encoding='utf-8')
