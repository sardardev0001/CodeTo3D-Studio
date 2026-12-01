NATIVE = '''# Native Python generator: Y-up, metres. Edit and press Build.
from codeto3d.geometry import Scene
import math

def build(scene: Scene, params: dict):
    h = params.get("height", 5)
    r = params.get("radius", 1.3)
    n = int(params.get("battlements", 10))
    stone = (.42, .48, .57)
    scene.box("Foundation", (8,.35,7), (0,-.175,0), (.22,.27,.32))
    for side in (-1,1):
        x = side*2.6
        scene.cylinder(f"Tower_{side}",r,h,64,(x,h/2,0),stone)
        scene.cylinder(f"Rim_{side}",r*1.15,.38,64,(x,h,0),(.6,.66,.72))
        for i in range(n):
            a = 2*math.pi*i/n
            scene.box(f"Crenel_{side}_{i}",(.48,.65,.48),(x+r*math.cos(a),h+.5,r*math.sin(a)),stone)
    scene.box("Wall",(5.2,h*.65,.7),(0,h*.325,0),stone)
    scene.box("Gate",(1.5,2,.22),(0,1,.47),(.38,.21,.10))
    scene.box("Banner",(.65,1.2,.1),(2.6,h*.67,1.37),(.72,.23,.18))
    scene.keyframes("Gate",[0,1.5,3],[(0,1,.47),(0,3.1,.47),(0,1,.47)])
'''
BLENDER = '''# Blender Python: Z-up, metres. Runs in Blender, not system Python.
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
'''
NODES = '''# Real Blender Geometry Nodes via Python.
import bpy

def build(params):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=8,y_subdivisions=8,size=5)
    obj=bpy.context.object; obj.name="ProceduralField"
    g=bpy.data.node_groups.new("ProceduralField","GeometryNodeTree")
    g.interface.new_socket(name="Geometry",in_out="INPUT",socket_type="NodeSocketGeometry")
    g.interface.new_socket(name="Geometry",in_out="OUTPUT",socket_type="NodeSocketGeometry")
    a=g.nodes.new("NodeGroupInput"); a.location=(-400,80)
    b=g.nodes.new("GeometryNodeMeshToPoints"); b.location=(-180,80)
    cube=g.nodes.new("GeometryNodeMeshCube"); cube.location=(-180,-140)
    cube.inputs["Size"].default_value=(.3,.3,float(params.get("height",5))*.2)
    inst=g.nodes.new("GeometryNodeInstanceOnPoints"); inst.location=(40,80)
    real=g.nodes.new("GeometryNodeRealizeInstances"); real.location=(240,80)
    out=g.nodes.new("NodeGroupOutput"); out.location=(440,80)
    g.links.new(a.outputs["Geometry"],b.inputs["Mesh"])
    g.links.new(b.outputs["Points"],inst.inputs["Points"])
    g.links.new(cube.outputs["Mesh"],inst.inputs["Instance"])
    g.links.new(inst.outputs["Instances"],real.inputs["Geometry"])
    g.links.new(real.outputs["Geometry"],out.inputs["Geometry"])
    mod=obj.modifiers.new("ProceduralField","NODES"); mod.node_group=g
'''
HOUDINI = '''# Houdini HOM / VEX. Requires licensed hython and glTF ROP.
import hou

def build(params):
    obj=hou.node("/obj").createNode("geo","ProceduralTower")
    tube=obj.createNode("tube")
    tube.parm("rad1").set(float(params.get("radius",1.3)))
    tube.parm("rad2").set(float(params.get("radius",1.3)))
    tube.parm("height").set(float(params.get("height",5)))
    tube.setDisplayFlag(True); tube.setRenderFlag(True)
    return tube
'''
TEMPLATES={'native':NATIVE,'blender':BLENDER,'geometry_nodes':NODES,'houdini':HOUDINI}
