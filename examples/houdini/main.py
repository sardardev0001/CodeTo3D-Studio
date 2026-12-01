# Houdini HOM / VEX. Requires licensed hython and glTF ROP.
import hou

def build(params):
    obj=hou.node("/obj").createNode("geo","ProceduralTower")
    tube=obj.createNode("tube")
    tube.parm("rad1").set(float(params.get("radius",1.3)))
    tube.parm("rad2").set(float(params.get("radius",1.3)))
    tube.parm("height").set(float(params.get("height",5)))
    tube.setDisplayFlag(True); tube.setRenderFlag(True)
    return tube
