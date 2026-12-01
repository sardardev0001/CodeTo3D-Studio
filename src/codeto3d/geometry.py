"""Small deterministic mesh engine for editable procedural scripts and offline smoke tests.
Not a substitute for Blender. Coordinates are Y-up, metres, right-handed.
"""
import json
import math
import struct
from pathlib import Path


class Scene:
    def __init__(self):
        self.objects = []
        self.tracks = []

    def mesh(self, name, vertices, faces, color=(0.65, 0.7, 0.8), position=(0, 0, 0)):
        if not name or any(o['name'] == name for o in self.objects):
            raise ValueError('Object names must be unique')
        vertices = [tuple(map(float, v)) for v in vertices]
        faces = [tuple(f) for f in faces]
        if not vertices or not faces or any(len(v) != 3 or not all(math.isfinite(x) for x in v) for v in vertices):
            raise ValueError('Invalid vertices')
        if any(len(f) != 3 or len(set(f)) != 3 or any(type(i) is not int or not 0 <= i < len(vertices) for i in f) for f in faces):
            raise ValueError('Invalid triangle')
        color, position = tuple(map(float, color)), tuple(map(float, position))
        if len(color) != 3 or not all(0 <= x <= 1 for x in color) or len(position) != 3 or not all(math.isfinite(x) for x in position):
            raise ValueError('Invalid material or transform')
        self.objects.append(dict(name=name, vertices=vertices, faces=faces, color=color, position=position))
        return name

    def box(self, name, size=(1, 1, 1), position=(0, 0, 0), color=(0.6, 0.7, 0.8)):
        x, y, z = (float(a)/2 for a in size)
        if min(x, y, z) <= 0:
            raise ValueError('Size must be positive')
        v = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
        f = [(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(3,7,6),(3,6,2),(0,4,7),(0,7,3),(1,2,6),(1,6,5)]
        return self.mesh(name,v,f,color,position)

    def cylinder(self, name, radius=1, height=2, segments=48, position=(0,0,0), color=(0.6,0.7,0.8)):
        if not 3 <= segments <= 256 or radius <= 0 or height <= 0:
            raise ValueError('Invalid cylinder dimensions')
        v = [(radius*math.cos(i*2*math.pi/segments), y, radius*math.sin(i*2*math.pi/segments)) for y in (-height/2,height/2) for i in range(segments)]
        v.extend([(0,-height/2,0),(0,height/2,0)])
        f = []
        for i in range(segments):
            j=(i+1)%segments
            f.extend([(i,i+segments,j),(j,i+segments,j+segments),(2*segments,i,j),(2*segments+1,j+segments,i+segments)])
        return self.mesh(name,v,f,color,position)

    def keyframes(self, name, times, positions):
        if name not in [o['name'] for o in self.objects] or len(times) != len(positions) or len(times)<2:
            raise ValueError('Invalid animation target or keyframes')
        times = list(map(float,times)); positions = [list(map(float,p)) for p in positions]
        if times[0]<0 or any(not math.isfinite(t) for t in times) or any(a>=b for a,b in zip(times,times[1:])) or any(len(p)!=3 or not all(math.isfinite(x) for x in p) for p in positions):
            raise ValueError('Invalid animation samples')
        self.tracks = [t for t in self.tracks if t['name']!=name]
        self.tracks.append(dict(name=name,times=times,positions=positions))

    def save(self, folder):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        if not self.objects:
            raise ValueError('Scene is empty')
        data=bytearray(); views=[]; accessors=[]
        def accessor(values, component, kind, target=None, bounds=False):
            while len(data)%4: data.append(0)
            flat=[x for v in values for x in (v if isinstance(v,(tuple,list)) else [v])]
            raw=struct.pack('<'+('f' if component==5126 else 'I')*len(flat),*flat)
            view=dict(buffer=0,byteOffset=len(data),byteLength=len(raw))
            if target: view['target']=target
            views.append(view); data.extend(raw)
            acc=dict(bufferView=len(views)-1,componentType=component,count=len(values),type=kind)
            if bounds:
                rows=[v if isinstance(v,(tuple,list)) else [v] for v in values]
                acc.update(min=[min(c) for c in zip(*rows)],max=[max(c) for c in zip(*rows)])
            accessors.append(acc); return len(accessors)-1
        gltf={'asset':{'version':'2.0','generator':'CodeTo3D Native'},'scene':0,'scenes':[{'nodes':list(range(len(self.objects)))}],'nodes':[],'meshes':[],'materials':[],'bufferViews':views,'accessors':accessors}
        obj=[]; offset=1; stats=[]
        for i,o in enumerate(self.objects):
            v=o['vertices']; f=o['faces']; p=o['position']; color=o['color']
            # Accumulate face normals for smooth lighting.
            normals=[[0.,0.,0.] for _ in v]
            for a,b,c in f:
                u=[v[b][k]-v[a][k] for k in range(3)]; w=[v[c][k]-v[a][k] for k in range(3)]
                n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]]
                for j in (a,b,c):
                    for k in range(3): normals[j][k]+=n[k]
            normals=[[x/(math.sqrt(sum(q*q for q in n)) or 1) for x in n] if any(n) else [0,1,0] for n in normals]
            pa=accessor(v,5126,'VEC3',34962,True); na=accessor(normals,5126,'VEC3',34962); ia=accessor([j for tri in f for j in tri],5125,'SCALAR',34963)
            gltf['nodes'].append(dict(name=o['name'],mesh=i,translation=list(p)))
            gltf['meshes'].append(dict(primitives=[dict(attributes={'POSITION':pa,'NORMAL':na},indices=ia,material=i)]))
            gltf['materials'].append(dict(name=o['name'],pbrMetallicRoughness=dict(baseColorFactor=[*color,1],metallicFactor=0,roughnessFactor=.8)))
            obj.append('o '+o['name'].replace('\n',' ')); obj.extend('v '+' '.join(str(a+b) for a,b in zip(q,p)) for q in v); obj.extend('f '+' '.join(str(j+offset) for j in tri) for tri in f); offset+=len(v)
            stats.append(dict(name=o['name'],vertices=len(v),triangles=len(f),translation=p,color=color))
        if self.tracks:
            samplers=[]; channels=[]
            for track in self.tracks:
                index=next(i for i,o in enumerate(self.objects) if o['name']==track['name'])
                samplers.append(dict(input=accessor(track['times'],5126,'SCALAR',bounds=True),output=accessor(track['positions'],5126,'VEC3'),interpolation='LINEAR'))
                channels.append(dict(sampler=len(samplers)-1,target=dict(node=index,path='translation')))
            gltf['animations']=[dict(name='Motion',samplers=samplers,channels=channels)]
        gltf['buffers']=[dict(byteLength=len(data))]
        js=json.dumps(gltf,separators=(',',':')).encode(); js+=b' '*(-len(js)%4); data+=b'\0'*(-len(data)%4)
        (folder/'preview.glb').write_bytes(struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(data))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\0')+data)
        (folder/'model.obj').write_text('\n'.join(obj)+'\n',encoding='utf-8')
        (folder/'scene.json').write_text(json.dumps(dict(objects=stats,animations=self.tracks),indent=2),encoding='utf-8')
