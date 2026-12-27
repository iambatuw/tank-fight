"""Export arena scenes and verify the resulting FBX geometry in clean scenes."""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import export_fbx


def bounds(obj):
    corners = [obj.matrix_world @ Vector(v) for v in obj.bound_box]
    return tuple(op(v[i] for v in corners) for op in (min, max) for i in range(3))


if not bpy.app.background:
    raise RuntimeError('Use background mode. Validation resets the scene between imports.')

out = HERE / 'FBX'
expected = {}
for key in [scene.name for scene in bpy.data.scenes]:
    if not key.isidentifier():
        raise ValueError('Use simple scene names for FBX exports')
    scene = bpy.data.scenes[key]
    bpy.context.window.scene = scene
    # Blender's object namespace spans scenes. Restore the exact names Unity
    # expects before each export, in memory only. Keep repeated cover IDs.
    for obj in list(scene.objects):
        base = obj.name.split('.')[0]
        if base.startswith('MARK_') or base in ('COL_Ground', 'COL_WallX1', 'COL_WallX-1',
                                                 'COL_WallY1', 'COL_WallY-1'):
            obj.rename(base, mode='ALWAYS')
    bpy.context.view_layer.update()
    expected[key] = {o.name: bounds(o) for o in scene.objects if o.name.startswith(('COL_', 'MARK_'))}
    assert {'COL_Ground','MARK_Origin','MARK_East20','MARK_North20','MARK_Up5'} <= expected[key].keys()
    print(key, export_fbx.export(key, out))

for key, shapes in expected.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(out / (key+'.fbx')))
    bpy.context.view_layer.update()
    objects = bpy.context.scene.objects
    for name, original in shapes.items():
        actual = bounds(objects[name])
        assert max(abs(a-b) for a,b in zip(original,actual)) < .001, (key,name,original,actual)
    art = [o for o in objects if o.name.startswith('ART_')]
    assert art and all(len(o.data.polygons) and len(o.data.materials) for o in art)
    print(key, 'verified', len(shapes), 'colliders and markers,', len(art), 'art batches')
