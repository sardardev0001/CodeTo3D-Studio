# Real Blender Geometry Nodes via Python.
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
