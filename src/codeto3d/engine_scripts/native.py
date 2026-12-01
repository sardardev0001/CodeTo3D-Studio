import json, runpy, sys
from pathlib import Path
from codeto3d.geometry import Scene
source, config, output = map(Path, sys.argv[1:4])
data=json.loads(config.read_text(encoding='utf-8')); scene=Scene()
sys.path.insert(0,str(source.parent))
runpy.run_path(str(source))['build'](scene,data['parameters'])
for track in data.get('tracks',[]):
    scene.keyframes(track['name'],track['times'],track['positions'])
scene.save(output)
