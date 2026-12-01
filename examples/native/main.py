# Native Python generator: Y-up, metres. Edit and press Build.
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
