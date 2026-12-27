"""Yıldız Saati. A mountaintop clock court with brass instruments and offset cover."""

import sys
import random
from math import cos, sin, pi, tau, radians, degrees, atan2
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import night_arenas as arena
from arena_lib import _obj, box, cyl, mat, bevel_object, game_view, reset_scene


def ring(name, x, y, z, radius, width, height, material, steps=36, tilt=(0, 0, 0)):
    """A closed annulus, including the inside wall when seen edge on."""
    mesh = bmesh.new()
    rows = []
    for i in range(steps):
        a = i * tau / steps
        rows.append(
            [
                mesh.verts.new((r * cos(a), r * sin(a), level))
                for r, level in (
                    (radius - width / 2, 0),
                    (radius + width / 2, 0),
                    (radius + width / 2, height),
                    (radius - width / 2, height),
                )
            ]
        )
    for i in range(steps):
        for j in range(4):
            a, b = rows[i - 1], rows[i]
            mesh.faces.new((a[j - 1], b[j - 1], b[j], a[j]))
    bmesh.ops.recalc_face_normals(mesh, faces=list(mesh.faces))
    obj = _obj(name, mesh, material)
    obj.location = (x, y, z)
    obj.rotation_euler = tuple(radians(a) for a in tilt)
    return obj


def tube(name, start, end, radius, material, sides=10, tip=None):
    a, b = Vector(start), Vector(end)
    bar = cyl(name, a.x, a.y, radius, (b - a).length, material, a.z, sides, tip)
    bar.rotation_euler = (b - a).to_track_quat('Z', 'Y').to_euler()
    return bar


def globe(name, x, y, z, radius, material, detail=2):
    mesh = bmesh.new()
    bmesh.ops.create_icosphere(mesh, subdivisions=detail, radius=radius)
    obj = _obj(name, mesh, material)
    obj.location = (x, y, z)
    return obj


def lamp(x, y, z, energy, size, color):
    data = bpy.data.lights.new('Lantern', 'POINT')
    data.energy, data.shadow_soft_size, data.color = energy, size, color
    obj = bpy.data.objects.new('Lantern', data)
    arena.sc.collection.objects.link(obj)
    obj.location = (x, y, z)


def gear(x, y, z, radius, teeth, metal, phase):
    ring('Wheel', x, y, z, radius * 0.82, radius * 0.23, 0.23, metal, teeth * 2)
    for k in range(teeth):
        a = tau * k / teeth + phase
        box(
            'Tooth',
            x + 0.94 * radius * cos(a),
            y + 0.94 * radius * sin(a),
            0.24 * radius,
            2.55 * radius / teeth,
            0.21,
            metal,
            z + 0.012,
            degrees(a),
        )
    for k in range(3):
        box('Spoke', x, y, 1.65 * radius, 0.12 * radius, 0.16, metal, z + 0.03, k * 60)
    cyl('Hub', x, y, 0.26 * radius, 0.3, brass, z, 12)
    cyl('Axle', x, y, 0.12 * radius, 0.15, ink, z + 0.3, 10)


def dial():
    # All details are thin inlays. The entire dial remains driveable.
    cyl('Dial face', 0, 0, 6.08, 0.012, ink, 0, 64)
    ring('Chapter ring', 0, 0, 0.013, 5.96, 0.21, 0.016, brass, 64)
    ring('Minute ring', 0, 0, 0.013, 4.84, 0.055, 0.011, copper, 64)
    ring('Orbit', 0, 0, 0.014, 3.08, 0.048, 0.009, steel, 64)
    for i in range(60):
        a = tau * i / 60
        hour = i % 5 == 0
        radius = 5.30 if hour else 5.57
        box(
            'Index',
            radius * cos(a),
            radius * sin(a),
            0.78 if hour else 0.31,
            0.24 if hour else 0.095,
            0.018,
            ivory if hour else brass,
            0.014,
            i * 6,
        )
        if hour:
            cyl('Pearl', 4.41 * cos(a), 4.41 * sin(a), 0.115, 0.02, opal, 0.013, 8)
    for i in range(12):
        a = tau * i / 12
        r = 2.68 if i % 3 == 0 else 2.04
        box(
            'Rose',
            r * cos(a),
            r * sin(a),
            2.13 if i % 3 == 0 else 1.12,
            0.085,
            0.012,
            steel,
            0.017,
            30 * i,
        )
        box(
            'Starpoint',
            1.49 * r * cos(a),
            1.49 * r * sin(a),
            0.29,
            0.29,
            0.014,
            brass,
            0.017,
            30 * i + 45,
        )
    for deg, length, width, material, z in [
        (140, 3.1, 0.38, brass, 0.035),
        (39, 4.08, 0.24, ivory, 0.052),
        (-94, 4.47, 0.10, copper, 0.07),
    ]:
        a = radians(deg)
        box(
            'Hand',
            0.4 * length * cos(a),
            0.4 * length * sin(a),
            1.2 * length,
            width,
            0.017,
            material,
            z,
            deg,
        )
        box(
            'Point',
            length * cos(a),
            length * sin(a),
            width * 1.58,
            width * 1.58,
            0.02,
            material,
            z,
            deg + 45,
        )
    cyl('Crown', 0, 0, 0.51, 0.10, brass, 0, 16)
    cyl('Crown inlay', 0, 0, 0.28, 0.02, opal, 0.1, 12)


def dome(x, y, sign):
    arena.obstacle('Observatory', x, y, 6.2, 5.8, 5.6)
    bevel_object(box('Foundation', x, y, 6.2, 5.8, 0.5, stone), 0.10)
    cyl('Chart room', x, y, 2.8, 2.6, ink, 0.5, 16)
    for k in range(16):
        a = (k + 0.5) * tau / 16
        px, py = x + 2.754 * cos(a), y + 2.754 * sin(a)
        box('Lit window', px, py, 0.08, 0.78, 1.28, amber, 1.21, k * 22.5 + 11.25)
        box('Mullion', px, py, 0.145, 0.085, 1.33, copper, 1.2, k * 22.5 + 11.25)
    for z, r, h, m in [
        (0.48, 2.9, 0.21, copper),
        (0.92, 2.86, 0.21, teal),
        (2.64, 2.84, 0.12, brass),
        (2.82, 2.97, 0.32, stone),
        (3.14, 2.84, 0.14, brass),
    ]:
        cyl('Cornice', x, y, r, h, m, z, 16)
    for i in range(6):
        a, b = i * pi / 12, (i + 1) * pi / 12
        cyl(
            'Verdigris dome',
            x,
            y,
            2.74 * cos(a),
            2.34 * (sin(b) - sin(a)),
            teal,
            3.28 + 2.34 * sin(a),
            20,
            max(0.04, 2.74 * cos(b)),
        )
    for side in (-1, 1):
        for i in range(10):
            a, b = pi * i / 10, pi * (i + 1) / 10
            tube(
                'Shutter rim',
                (x + side * 0.56, y + 2.78 * cos(a), 3.28 + 2.35 * sin(a)),
                (x + side * 0.56, y + 2.78 * cos(b), 3.28 + 2.35 * sin(b)),
                0.095,
                brass,
                6,
            )
    tube('Spyglass', (x, y, 4.6), (x, y + sign * 2.32, 5.79), 0.47, ink, 12)
    tube('Spyglass trim', (x, y + sign * 2.18, 5.72), (x, y + sign * 2.46, 5.86), 0.56, brass, 12)
    tube('Spyglass lens', (x, y + sign * 2.45, 5.86), (x, y + sign * 2.51, 5.89), 0.42, opal, 12)


def armillary(x, y, sign):
    arena.obstacle('Armillary', x, y, 5.4, 5.4, 5.4)
    bevel_object(box('Astrarium base', x, y, 5.4, 5.4, 0.57, stone), 0.11)
    for z, r, h, m in [
        (0.57, 2.62, 0.27, brass),
        (0.84, 2.41, 0.8, ink),
        (1.64, 2.5, 0.17, copper),
        (1.81, 2.22, 0.17, teal),
    ]:
        cyl('Astrarium', x, y, r, h, m, z, 12)
    for i in range(12):
        a = tau * i / 12
        box('Post', x + 2.34 * cos(a), y + 2.34 * sin(a), 0.23, 0.21, 1, brass, 0.76, 30 * i)
    tube('Axis', (x, y, 1.9), (x, y, 5.98), 0.115, brass)
    ring('Equator', x, y, 3.88, 2.13, 0.22, 0.23, brass, 36, (21, 0, sign * 32))
    ring('Solstice', x, y, 3.88, 2.07, 0.12, 0.19, ivory, 36, (69, 0, -sign * 31))
    ring('Meridian', x, y, 3.88, 2.16, 0.18, 0.24, copper, 36, (90, 0, sign * 46))
    globe('Sun', x, y, 3.88, 0.92, amber)
    globe('Pole star', x, y, 6, 0.22, opal)
    lamp(x, y, 4.2, 280, 1.2, (1, 0.37, 0.10))


def gallery(x, y, w, d, kind):
    h = 2.45 if kind == 'Archive' else 1.9
    arena.obstacle(kind, x, y, w, d, h)
    bevel_object(box('Plinth', x, y, w, d, 0.41, stone), 0.07)
    box('Parapet', x, y, w - 0.18, d - 0.18, h - 0.55, teal, 0.4)
    box('Gilt ledge', x, y, w, d, 0.12, brass, h - 0.27)
    bevel_object(box('Capstone', x, y, w - 0.06, d - 0.06, 0.17, slate, h - 0.15), 0.045)
    horizontal = w > d
    count = int(max(w, d) / 1.15)
    for k in range(count):
        t = (max(w, d) - 0.3) * ((k + 0.5) / count - 0.5)
        px, py = (x + t, y) if horizontal else (x, y + t)
        if kind == 'Archive':
            box(
                'Skylight',
                px,
                py,
                0.82 if horizontal else w - 0.7,
                d - 0.7 if horizontal else 0.82,
                0.075,
                amber,
                h + 0.025,
            )
        else:
            box(
                'Cap engraving',
                px,
                py,
                0.21 if horizontal else w - 0.66,
                d - 0.66 if horizontal else 0.21,
                0.025,
                brass,
                h + 0.025,
            )
    for a in (-1, 1):
        for b in (-1, 1):
            px, py = x + a * (w * 0.5 - 0.28), y + b * (d * 0.5 - 0.28)
            box('Corner pier', px, py, 0.55, 0.55, h + 0.08, ink)
            cyl('Stud', px, py, 0.23, 0.11, brass, h + 0.08, 8)


def telescope(x, y, sign):
    # The observation platforms sit beyond the playable parapets.
    cyl('Instrument tower', x, y, 5.75, 25, stone, -25, 16)
    for z, r, h, m in [
        (-2, 5.93, 0.48, ink),
        (-0.57, 6.12, 0.44, copper),
        (-0.13, 6.08, 0.2, ink),
        (0.07, 5.5, 0.14, teal),
        (0.21, 3.9, 0.35, brass),
        (0.56, 3.46, 0.53, ink),
    ]:
        cyl('Deck', x, y, r, h, m, z, 24)
    for k in range(16):
        a = tau * (k + 0.5) / 16
        box('Tower buttress', x + 5.5 * cos(a), y + 5.5 * sin(a), 0.74, 1.03, 17, ink, -19, degrees(a))
    for z in (-12, -5):
        cyl('Tower band', x, y, 6.0, 0.38, copper, z, 16)
    ring('Azimuth', x, y, 0.23, 4.62, 0.15, 0.08, brass, 32)
    for k in range(24):
        a = tau * k / 24
        box('Azimuth tick', x + 5.12 * cos(a), y + 5.12 * sin(a), 0.49, 0.15, 0.07, ivory, 0.22, k * 15)
    for s in (-1, 1):
        box('Bridge', x - 4.9 * sign, y + s * 2, 8, 1.68, 0.65, copper, -1.3)
    pivot = Vector((x, y, 5.4))
    axis = Vector((-0.56, -0.68, 0.53) if sign > 0 else (-0.35, 0.80, 0.57)).normalized()
    cross = axis.cross(Vector((0, 0, 1))).normalized()
    for side in (-1, 1):
        foot = Vector((x, y, 0.88)) + cross * (side * 2)
        joint = pivot + cross * (2 * side)
        tube('Yoke', foot, joint, 0.78, teal, 8, 0.57)
        tube('Trunnion', pivot, joint + cross * side * 0.84, 0.9, brass, 16)
        tube('Pinion', joint + cross * side * 0.84, joint + cross * side * 0.99, 0.62, ink, 12)
    for a, b, r, r2, m in [
        (-6, -5.2, 0.62, 0.62, brass),
        (-5.2, -2.4, 0.81, 1.15, ink),
        (-3.1, -2.6, 1.22, 1.22, copper),
        (-2.6, 4, 1.46, 1.88, teal),
        (-2.7, -2.26, 1.6, 1.6, brass),
        (1.85, 2.28, 1.87, 1.9, brass),
        (3.98, 7.8, 1.9, 2.22, ink),
        (4.05, 4.55, 2.04, 2.07, copper),
        (6.94, 8, 2.36, 2.36, brass),
        (8, 8.08, 2, 2, ink),
        (8.08, 8.13, 1.77, 1.77, mat('Optics', '1B658E', 0.24, 0.35)),
    ]:
        tube('Telescope', pivot + axis * a, pivot + axis * b, r, m, 20, r2)
    lens = pivot + axis * 8.135
    outer = ring('Lens rim', *lens, 1.62, 0.072, 0.028, opal)
    outer.rotation_euler = axis.to_track_quat('Z', 'Y').to_euler()
    shine = lens + 0.65 * cross + 0.64 * cross.cross(axis)
    tube('Glint', shine, shine + 0.03 * axis, 0.32, ivory, 12)
    shine -= 0.57 * cross
    tube('Glint', shine, shine + 0.03 * axis, 0.13, opal, 10)
    for a in (-4.5, 1.4, 5.5):
        top = pivot + axis * a
        tube('Band', top, top + 0.13 * axis, 0.98 if a < 0 else 1.81 if a < 2 else 2.13, brass, 20)
    lamp(x, y - 3, 6, 370, 2.4, (0.15, 0.6, 1))


def peak(x, y, base, radius, height, far=False):
    mesh = bmesh.new()
    rng = arena.rng
    rings = []
    profile = [rng.uniform(0.75, 1.15) for _ in range(8)]
    dx, dy = rng.uniform(-0.4, 0.4) * radius, rng.uniform(-0.4, 0.4) * radius
    for layer, (t, r) in enumerate([(0, 1), (0.54, 0.52), (0.77, 0.26)]):
        row = []
        for k, scale in enumerate(profile):
            a = tau * k / 8 + 0.11 * layer
            u = t + (0.08 * rng.uniform(-1, 1) if layer else 0)
            row.append(
                mesh.verts.new(
                    (
                        r * scale * radius * cos(a) + u * dx,
                        r * scale * radius * sin(a) + u * dy,
                        u * height,
                    )
                )
            )
        rings.append(row)
    mesh.faces.new(tuple(reversed(rings[0])))
    for level, (a, b) in enumerate(zip(rings, rings[1:])):
        for k in range(8):
            mesh.faces.new((a[k - 1], a[k], b[k])).material_index = level
            mesh.faces.new((a[k - 1], b[k], b[k - 1])).material_index = level
    tip = mesh.verts.new((dx, dy, height))
    for i in range(8):
        mesh.faces.new((rings[-1][i - 1], rings[-1][i], tip)).material_index = 2
    obj = _obj('Mountain', mesh, mountain if far else cliff)
    obj.data.materials.append(mat('Haze', '425787', emit=0.1) if far else mountain)
    obj.data.materials.append(mat('Snowcap', '849BCC', emit=0.13) if far else ice)
    obj.location = (x, y, base)


def arcade(x, y, sign):
    # Recessed, illuminated arches on the outer face of the mountain retaining wall.
    for depth, r, m in [(0.09, 2.27, stone), (0.16, 1.97, ink), (0.23, 1.44, amber)]:
        box('Arch pier', x, y + sign * depth, 2 * r, 0.14, 4.65, m, -12.1)
        tube(
            'Arch',
            (x, y + sign * (depth - 0.07), -7.45),
            (x, y + sign * (depth + 0.07), -7.45),
            r,
            m,
            20,
        )
    for dx in (-0.58, 0, 0.58):
        box('Transom', x + dx, y + sign * 0.33, 0.23, 0.16, 6.59, ink, -12.1)
    for z, h, material in [(-12.3, 0.5, copper), (-9.64, 0.36, ink), (-7.48, 0.29, ink)]:
        box('Sill', x, y + sign * 0.34, 3.9, 0.26, h, material, z)


def constellation(points, sign):
    for (x, y), (u, v) in zip(points, points[1:]):
        dx, dy = u - x, v - y
        box(
            'Star chart',
            sign * (x + u) / 2,
            sign * (y + v) / 2,
            (dx * dx + dy * dy) ** 0.5,
            0.067,
            0.013,
            steel,
            0.009,
            degrees(atan2(dy, dx)),
        )
    for i, (x, y) in enumerate(points):
        size = 0.29 if i % 3 == 0 else 0.19
        box('Star', sign * x, sign * y, size, size, 0.014, ivory, 0.024, 45)


def post_effect(sc):
    graph = bpy.data.node_groups.new('Starlight', 'CompositorNodeTree')
    for direction in ('INPUT', 'OUTPUT'):
        graph.interface.new_socket(name='Image', in_out=direction, socket_type='NodeSocketColor')
    src = graph.nodes.new('NodeGroupInput')
    src.location = (-360, 0)
    dest = graph.nodes.new('NodeGroupOutput')
    dest.location = (340, 0)
    glow = graph.nodes.new('CompositorNodeGlare')
    for name, value in [
        ('Type', 'Fog Glow'),
        ('Quality', 'High'),
        ('Threshold', 1.22),
        ('Size', 0.29),
        ('Strength', 0.42),
    ]:
        glow.inputs[name].default_value = value
    graph.links.new(src.outputs['Image'], glow.inputs['Image'])
    graph.links.new(glow.outputs['Image'], dest.inputs['Image'])
    sc.compositor_effects.new('Starlight').node_group = graph


def border():
    rng = arena.rng
    box('Masonry', 0, 0, 66, 54, 23, cliff, -26)
    for z, m in [(-14.46, stone), (-13.78, copper), (-4.96, stone)]:
        box('Water table', 0, 0, 67.6, 55.6, 0.62, m, z)
    for sign in (-1, 1):
        for i in range(-4, 5):
            x, y = 7.8 * i, 27.62 * sign
            box('Buttress', x, y, 1.58, 1.72, 15.4, stone, -14.22)
            box('Coping', x, y, 1.65, 1.79, 0.19, copper, 1.18)
            cyl('Beacon', x, y, 0.37, 0.64, amber, 1.37, 8)
            cyl('Beacon hood', x, y, 0.54, 0.31, ink, 2.01, 8, 0.16)
            if i % 2 == 0:
                lamp(x, y, 2.75, 95, 1.1, (1, 0.37, 0.10))
            if i < 4:
                arcade(x + 3.9, 27 * sign, sign)
                box('Banding', x + 3.9, y, 6.4, 0.78, 0.18, brass, 0.82)
                box('Cornice', x + 3.9, y, 6.39, 0.82, 0.37, copper, -2.41)
                for side in (-1, 1):
                    tube('Bracket', (x + 3.9, y, -1.9), (x + 3.9 + side * 3.78, y, -6.8), 0.37, teal, 6)
        for j in range(-3, 4):
            x, y = 33.64 * sign, j * 7.85
            box('Pilaster', x, y, 1.48, 1.36, 14.4, stone, -13.12)
            box('Coping', x, y, 1.56, 1.43, 0.17, copper, 1.28)
            cyl('Signal', x, y, 0.32, 0.51, opal, 1.45, 8)
            cyl('Signal hood', x, y, 0.42, 0.26, ink, 1.96, 8, 0.08)
            if j < 3:
                for t in (-1, 0, 1):
                    box(
                        'East gallery', sign * 33.02, y + 3.92 + t * 1.4, 0.23, 0.59, 3.28, amber, -10.89
                    )
                box('Handrail', x, y + 3.925, 0.73, 6.55, 0.15, brass, 0.838)
        for i in range(7):
            peak(sign * rng.uniform(42, 56), i * 12 - 36, -26, rng.uniform(6, 13), rng.uniform(13, 22))
        for i in range(9):
            peak(i * 12 - 48, sign * rng.uniform(37, 47), -27, rng.uniform(8, 14), rng.uniform(15, 23))
        for i in range(10):
            peak(i * 14 - 63, sign * rng.uniform(57, 70), -32, rng.uniform(11, 24), rng.uniform(22, 33))

    for i in range(24):
        a = i * tau / 24
        peak(94 * cos(a), 94 * sin(a), -30, rng.uniform(14, 28), rng.uniform(15, 35), far=True)

    # Stars beyond the far ridge belong to the oblique render, not to the gameplay FBX.
    stars = bmesh.new()
    forward = Vector((-59, 117, 0)).normalized()
    right = Vector((forward.y, -forward.x, 0))
    for i in range(320):
        p = forward * 122 + right * rng.uniform(-92, 92) + Vector((0, 0, rng.uniform(-23, 6)))
        r = rng.uniform(0.055, 0.17)
        arms = 8 if i % 13 == 0 else 4
        points = []
        for j in range(arms):
            a = tau * j / arms
            d = r if arms == 4 else r * (3.1 if j % 2 == 0 else 0.84)
            points.append(stars.verts.new(p + right * (d * cos(a)) + Vector((0, 0, d * sin(a)))))
        stars.faces.new(points)
    _obj('Distant stars', stars, ivory, 'Preview')


def layout():
    for s in (-1, 1):
        dome(9 * s, 5 * s, s)
        armillary(17.5 * s, -11.5 * s, s)
        gallery(6 * s, -13.5 * s, 4.5, 2.7, 'Archive')
        gallery(6 * s, 17 * s, 2.6, 7, 'Terrace')
        gallery(21.8 * s, 7.5 * s, 7.4, 2.6, 'Archive')
        gallery(13.3 * s, 1.5 * s, 2.4, 5.2, 'Terrace')
        telescope(40.5 * s, -3 * s, s)
        constellation([(10, 18), (13, 20), (16, 19), (17, 21), (20, 21.6), (21, 19), (16, 19)], s)
        constellation(
            [(10, -20), (13, -19), (16, -21), (17.7, -18.3), (21, -19), (23, -21), (26, -20)], s
        )
        # Machinery beyond the rim is backdrop, without gameplay collision.
        for d in (-1, 1):
            x, y = 37.8 * s, 20 * d
            cyl('Gear drum', x, y, 4.7, 24, ink, -25, 20)
            cyl('Foot trim', x, y, 4.85, 0.39, copper, -1, 20)
            u, v = 42.7 * s, 16 * d
            tube('Bearing brace', (x, y, -7), (u, v, -1.34), 0.82, teal)
            tube('Bearing rail', (x, y, -1.47), (u, v, -1.47), 0.55, brass)
            cyl('Pinion seat', u, v, 1.81, 0.49, ink, -1.16, 16)
            cyl('Pinion axle', u, v, 0.59, 1.06, copper, -1.51, 12)
            phase = atan2(v - y, u - x)
            gear(x, y, -0.59, 4.35, 22, brass, phase)
            gear(u, v, -0.59, 2.01, 10, copper, phase + pi / 10)
            for a in (-1, 1):
                box('Anchor', x - s * 4, y + 2 * a, 4, 1, 0.6, teal, -1.49)
        for x, y in [(25 * s, 14 * s), (-25 * s, 14 * s)]:
            ring('Start dial', x, y, 0.009, 3.93, 0.076, 0.009, copper)
        for x, y in [(20 * s, 0), (0, 19 * s)]:
            ring('Waypoint', x, y, 0.029, 2.48, 0.088, 0.017, opal)
            lamp(x, y, 1.4, 45, 1.5, (0.09, 0.89, 1))
        # Fine brass filaments lead to the central clock and keep the axes easy to follow.
        for d in (-1, 1):
            box('Guide', 1.41 * d, s * 11.39, 0.09, 10.72, 0.008, brass, 0.01)
            box('Guide', s * 11.93, 1.41 * d, 11.9, 0.09, 0.008, brass, 0.01)
            for i in range(6):
                box('Minute', 1.41 * d, s * (6.6 + 1.5 * i), 0.2, 0.2, 0.013, ivory, 0.018, 45)
                box('Minute', s * (6.6 + 1.5 * i), 1.41 * d, 0.2, 0.2, 0.013, ivory, 0.018, 45)
    dial()
    for r in (15.72, 16.08, 25.7):
        ring('Ecliptic', 0, 0, 0.002, r, 0.066, 0.008, copper, 96)
    # Small variations in the flagstones avoid a noisy surface in the game view.
    for x in range(-30, 31, 4):
        for y in range(-24, 25, 4):
            if x * x + y * y < 58:
                continue
            if min((x - a) ** 2 + (y - b) ** 2 for a, b in arena.STARTS + arena.SUPPLIES) < 19:
                continue
            box('Paving', x, y, 3.96, 3.96, 0.002, arena.rng.choice((slate, floor, floor)), 0.001)
    border()


def build():
    global ink, stone, teal, copper, brass, ivory, opal, amber, steel, slate, floor, cliff, mountain, ice
    arena.sc = sc = reset_scene('Observatory')
    arena.rng, arena.blocks = random.Random(412), []
    ink, stone = mat('Enamel', '102539', 0.5), mat('Stone', '485878')
    brass, copper = mat('Gold', 'E9AD54', 0.42), mat('Bronze', 'AD613B', 0.58)
    teal, steel = mat('Malachite', '247D89', 0.38), mat('Steel', '91B2C7')
    ivory, opal, amber = (
        mat('Ivory', 'FFF0B6', emit=0.52),
        mat('Opal', '64F8F4', emit=2),
        mat('Lantern', 'FF962B', emit=3.45),
    )
    floor, slate = mat('Flag', '536783'), mat('Slate', '50607A')
    cliff, mountain, ice = mat('Granite', '182340'), mat('Basalt', '303D65'), mat('Frost', '8FA9DF')
    arena.white, arena.accent = ivory, brass
    arena.foundation(floor, stone, mat('Mist', '323767', emit=0.26), basin_z=-24)
    bpy.data.objects['Basin'].scale = (5, 5, 1)
    layout()
    arena.check_paths()
    game_view(sc, 49)
    sun = bpy.data.objects['Sun_Observatory']
    sun.rotation_euler = (radians(52), radians(-26), radians(-28))
    sun.data.color = (1, 0.73, 0.55)
    sun.data.energy = 2.1
    sun.data.angle = radians(7)
    bg = sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (0.34, 0.52, 0.95, 1)
    bg.inputs[1].default_value = 0.72
    sc.render.engine = 'CYCLES'
    sc.render.compositor_device = 'CPU'
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.render.resolution_y = 1024
    post_effect(sc)
    return sc


def render(sc):
    overview = sc.camera
    lens = bpy.data.cameras.new('Terrace lens')
    lens.lens = 52
    lens.clip_end = 500
    detail = bpy.data.objects.new('Terrace camera', lens)
    sc.collection.objects.link(detail)
    detail.location = (59, -117, 64)
    detail.rotation_euler = (Vector((0, 0, -1.5)) - detail.location).to_track_quat('-Z', 'Y').to_euler()
    for cam, suffix in [(overview, ''), (detail, '-approach')]:
        sc.camera = cam
        sc.cycles.samples = 16
        sc.render.filepath = str(HERE.parent / 'UI-Preview' / ('arena-observatory' + suffix + '.png'))
        bpy.ops.render.render(write_still=True)
    sc.camera = overview
    sc.render.filepath = '//../UI-Preview/arena-observatory.png'


if __name__ == '__main__':
    if not bpy.app.background:
        raise RuntimeError('Run in background mode to preserve the active document.')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = build()
    render(scene)
    bpy.data.scenes.remove(bpy.data.scenes['Scene'])
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'Observatory.blend'), compress=True)
