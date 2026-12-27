"""Read the shipped FBX collision boxes, verify opening balance and draw route plans."""
import base64
import heapq
import json
import math
import sys
import tempfile
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from night_arenas import STARTS, SUPPLIES

# Match the paired spawn order in BlenderArenaBuilder.
SPAWNS = sorted(STARTS, key=lambda p: (p[0]*p[1] < 0, p[0]))
STEP = .5
CLEARANCE = 2


def read_boxes(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(HERE / 'FBX' / (name + '.fbx')))
    bpy.context.view_layer.update()
    boxes = []
    for obj in bpy.context.scene.objects:
        if not obj.name.startswith('COL_') or obj.name == 'COL_Ground':
            continue
        verts = [obj.matrix_world @ Vector(v) for v in obj.bound_box]
        # These arenas only use axis-aligned blockers. Reject rotated boxes.
        axes = [sorted({round(v[i], 3) for v in verts}) for i in (0,1)]
        assert all(len(axis) == 2 for axis in axes), obj.name
        boxes.append(tuple(axes[0] + axes[1]))
    assert boxes and all((-r,-l,-t,-b) in boxes for l,r,b,t in boxes), name
    return boxes


def intersects(start, end, box):
    lo, hi = 0., 1.
    for a, b, left, right in zip(start, end, box[::2], box[1::2]):
        if a == b:
            if not left <= a <= right:
                return False
        else:
            near, far = sorted(((left-a)/(b-a), (right-a)/(b-a)))
            lo, hi = max(lo, near), min(hi, far)
    return lo <= hi


def routes(start, free):
    dist, parent = {start: 0.}, {}
    queue = [(0., start)]
    targets = set(SUPPLIES)
    while queue and targets:
        cost, point = heapq.heappop(queue)
        if cost > dist[point]:
            continue
        targets.discard(point)
        x,y = point
        for dx in (-STEP,0,STEP):
            for dy in (-STEP,0,STEP):
                nxt = x+dx, y+dy
                if nxt not in free or (x+dx,y) not in free or (x,y+dy) not in free:
                    continue
                score = cost + math.hypot(dx,dy)
                if score < dist.get(nxt, math.inf):
                    dist[nxt], parent[nxt] = score, point
                    heapq.heappush(queue,(score,nxt))
    assert not targets, (start, targets)
    result = []
    for target in SUPPLIES:
        line = [target]
        while line[-1] != start:
            line.append(parent[line[-1]])
        line.reverse()
        turns = [p for a,p,b in zip(line,line[1:],line[2:])
                 if any(x+z != 2*y for x,y,z in zip(a,p,b))]
        result.append(dict(length=round(dist[target], 2), path=[start,*turns,target]))
    return result


def embedded_preview(name):
    # Store a reduced copy of the orthographic render so the HTML also works by itself.
    source = HERE.parent / 'UI-Preview' / ('arena-' + name.lower() + '.png')
    image = bpy.data.images.load(str(source), check_existing=False)
    try:
        assert tuple(image.size) == (1600, 1024), source
        image.scale(1000, 640)
        with tempfile.TemporaryDirectory() as folder:
            preview = Path(folder) / 'preview.webp'
            image.filepath_raw = str(preview)
            image.file_format = 'WEBP'
            image.save()
            return 'data:image/webp;base64,' + base64.b64encode(preview.read_bytes()).decode('ascii')
    finally:
        bpy.data.images.remove(image)


def analyze(name, title):
    boxes = read_boxes(name)
    for a,b in zip(SPAWNS[::2], SPAWNS[1::2]):
        assert any(intersects(a,b,box) for box in boxes), (name, 'open sightline', a,b)
    obstacles = [(l-CLEARANCE,r+CLEARANCE,b-CLEARANCE,t+CLEARANCE) for l,r,b,t in boxes]
    free = {(x*STEP,y*STEP) for x in range(-66,67) for y in range(-54,55)
            if not any(l<=x*STEP<=r and b<=y*STEP<=t for l,r,b,t in obstacles)}
    assert set(SPAWNS+SUPPLIES) <= free
    paths = [routes(p,free) for p in SPAWNS]
    for i, row in enumerate(paths):
        for j, route in enumerate(row):
            assert route['length'] == paths[i^1][j^1]['length'], (name,i,j)
            for a,b in zip(route['path'],route['path'][1:]):
                assert not any(intersects(a,b,box) for box in obstacles), (a,b)
    print(name, [[route['length'] for route in row] for row in paths])
    return dict(title=title, boxes=boxes, paths=paths, preview=embedded_preview(name))


if __name__ == '__main__':
    if not bpy.app.background:
        raise RuntimeError('Run in background mode to preserve the active document.')
    maps = [analyze('Aegean','Ege'), analyze('Caldera','Kaldera'), analyze('Sakura','Sakura'),
            analyze('Skyport','Gök İskele'), analyze('Observatory','Yıldız Saati')]
    # All orthographic previews use game_view(scene, 49) at 55 degrees above the ground.
    data = dict(maps=maps, starts=SPAWNS, supplies=SUPPLIES,
                view=dict(width=98, height=98*1024/1600, yScale=math.sin(math.radians(55))))
    template = (HERE/'route_atlas.template.html').read_text(encoding='utf8')
    (HERE.parent/'UI-Preview'/'arena-routes.html').write_text(
        template.replace('/*DATA*/', json.dumps(data, separators=(',',':'))), encoding='utf8')
