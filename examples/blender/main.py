# Blender Python: Z-up, metres. Runs in Blender, not system Python.
import bpy
import math

def build(params):
    h=float(params.get("height",5)); r=float(params.get("radius",1.3))
    n=int(params.get("battlements",10))
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=h,location=(0,0,h/2))
    bpy.context.object.name="Tower"
    for i in range(n):
        a=2*math.pi*i/n
        bpy.ops.mesh.primitive_cube_add(size=1,location=(r*math.cos(a),r*math.sin(a),h+.3))
        bpy.context.object.name=f"Crenel_{i}"
        bpy.context.object.scale=(.45,.45,.6)
