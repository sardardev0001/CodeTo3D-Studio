from codeto3d.geometry import Scene

def build(scene: Scene, params: dict):
    blue=(.24,.46,.68); gray=(.64,.69,.74); dark=(.13,.2,.27)
    scene.box('Body',(1.5,1.7,.8),(0,2.3,0),blue)
    scene.box('Head',(1.1,.7,.8),(0,3.65,0),gray)
    scene.box('Visor',(.8,.22,.06),(0,3.7,.43),dark)
    for side in (-1,1):
        scene.box(f'Arm_{side}',(.4,1.2,.4),(side*1.02,2.35,0),gray)
        scene.box(f'Leg_{side}',(.5,1.2,.55),(side*.42,.85,0),blue)
        scene.box(f'Foot_{side}',(.6,.25,.8),(side*.42,.125,.13),dark)
    scene.keyframes('Arm_1',[0,.5,1],[(1.02,2.35,0),(1.02,2.7,.25),(1.02,2.35,0)])
