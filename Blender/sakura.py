"""Blender 5.3.1 • Sakura lantern garden. One Blender unit is one metre."""
import sys
from pathlib import Path
from math import sin, cos, pi

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import night_arenas as arena
from arena_lib import box, cyl, mat, rock


def branch(x, y, dx, dy, height):
    axis = Vector((dx, dy, height))
    limb = cyl('Bough', x, y, .23, axis.length, bark, 1.2, 7, .11)
    limb.rotation_euler = axis.to_track_quat('Z', 'Y').to_euler()


def cherry(x, y, seed):
    cyl('Cherry trunk', x, y, .43, 3, bark, 0, 8, .28)
    for i in range(5):
        t = 2*pi*i/5 + seed
        dx, dy = 1.48*cos(t), 1.48*sin(t)
        branch(x, y, dx, dy, 1.65+i*.13)
        rock('Petals', x+dx, y+dy, 3.4, 3, 2.15, bloom[i%3],
             seed+i, 2.65+i*.13, seg=8, taper=.59)
    rock('Crown', x, y, 3.9, 3.9, 1.9, bloom[2], seed, 4.15, taper=.46)


def lantern(x, y):
    cyl('Stone foot', x,y,.56,.5, slate, seg=6)
    cyl('Lantern post', x,y,.25,1.25, vermilion,.5,6)
    cyl('Paper', x,y,.61,1, light,1.75,8)
    cyl('Hat', x,y,.84,.62, slate,2.75,6,.12)
    lamp = bpy.data.lights.new('Amber', 'POINT')
    lamp.energy, lamp.color, lamp.shadow_soft_size = 65, (1,.38,.08), .7
    obj = bpy.data.objects.new('Lantern glow',lamp)
    arena.sc.collection.objects.link(obj)
    obj.location = (x,y-.65,2.15)


def pavilion(x,y):
    arena.obstacle('Pavilion',x,y,7,6,5.4)
    box('Foundation',x,y,7,6,.55,slate)
    box('Screens',x,y,6.1,5.2,3.5,paper,.55)
    for i in (-1,1):
        for j in (-1,1):
            box('Pillar',x+i*3.12,y+j*2.63,.46,.46,3.6,vermilion,.55)
        for k in range(-4,5):
            box('Lattice',x+k*.61,y+i*2.62,.11,.13,3.4,bark,.55)
        for z in (1.2,2.9):
            box('Lintel',x,y+i*2.68,6.3,.13,.12,bark,z)
    for n in range(6):
        box('Tile course',x,y,7.8-.62*n,6.9-1.03*n,.31,slate if n%2 else jade,4+.29*n)
    box('Ridge',x,y,5.3,.48,.5,vermilion,5.73)
    for i in (-1,1):
        cyl('Finial',x+i*2.43,y,.25,.66,gold,6,8,.05)


def gate(x,y):
    for s in (-1,1):
        cyl('Torii',x+s*3.5,y,.52,7.7,vermilion,0,10)
        cyl('Shoe',x+s*3.5,y,.69,1.4,slate)
    box('Span',x,y,10,.7,.5,vermilion,5.6)
    box('Plaque',x,y,1,.83,1.55,gold,6)
    box('Eave',x,y,12,1,.68,vermilion,7.4)
    box('Cap',x,y,12.7,1.56,.52,slate,8)
    for s in (-1,1):
        box('Tip',x+s*6.58,y,.96,1.55,.5,slate,8.17).rotation_euler.y = -s*.33


def build():
    global bark, bloom, slate, vermilion, light, paper, jade, gold
    bark, slate = mat('Cedar','562C40'), mat('Slate','25314B')
    vermilion, jade = mat('Lacquer','D83A28'), mat('Tile','25616B')
    light, paper = mat('Amber','FFAB42',emit=3), mat('Paper','FFD795',emit=.32)
    gold = mat('Gold','FFB539')
    bloom = [mat('Cherry',c) for c in ('DF4878','FF80A0','FFC0CE')]
    moss, water = mat('Moss','5D995F'), mat('Pond','187987')
    paving = [mat('Granite',c) for c in ('DFC398','D5B38D','E1C99E')]
    arena.foundation(moss,slate,water)
    # Disjoint paving panels keep the diagonal bypasses readable from above.
    for i in range(-16,17):
        for j in range(-13,14):
            if abs(i)<=1 or (abs(j)<=1 and abs(i)>=2) or (abs(i) in (10,11) and abs(j)<=9):
                box('Paving',2*i,2*j,1.96,1.96,.012,arena.rng.choice(paving))
    for sign in (-1,1):
        pavilion(11*sign,-9*sign)
        box("Gate island",0,31*sign,15,5,2.4,slate,-2.4)
        gate(0,31*sign)
        for j in range(6):
            x = sign*(10+4*j)
            rock('Bank',x,30*sign,7,6,3,slate,j,-2.4)
            if j%2 == 0:
                cherry(x,30*sign,j+3)
        for y in range(-25,26,5):
            rock('Shore',sign*36,y,5,7,3.1,slate,y,-2.4)
            if y%10 == 0:
                cherry(sign*36,y,abs(y)+4)
        for x,y in [(11*sign,10*sign),(-25*sign,6*sign)]:
            arena.obstacle('Grove',x,y,5,5,3)
            box('Raised bed',x,y,5,5,.64,slate)
            box('Garden',x,y,4.66,4.66,.14,moss,.64)
            cherry(x,y,int(x))
            for k in (-1,1):
                lantern(x+1.85*k,y-1.85*k)
        for x,y,w,d in [(6*sign,19*sign,2,8),(6*sign,1*sign,2,6),(18*sign,-19*sign,8,2)]:
            arena.obstacle('Screen',x,y,w,d,1.9)
            box('Garden wall',x,y,w,d,1.8,paper)
            box('Wall tiles',x,y,w+.12,d+.12,.23,jade,1.8)
            for k in (-1,1):
                lantern(x+k*(w/2-.7),y+k*(d/2-.7))
        for x in (-27,-19,-11,11,19,27):
            lantern(x,sign*27.61)
        for x in (-29,-21,-13,13,21,29):
            for j in range(4):
                cyl('Lily pad',x+arena.rng.uniform(-2,2),sign*(33+j*1.6),
                    .83,.05,moss,-2.08,9)
    for i in range(180):
        x,y = arena.rng.uniform(-47,47),arena.rng.uniform(-34,34)
        if abs(x)>39 or abs(y)>32:
            box('Ripple',x,y,arena.rng.uniform(.6,3),.11,.02,mat('Ripple','79B9AA'),-2.095)
        elif 4<abs(x)<31 and 4<abs(y)<25 and not 18<abs(x)<24:
            cyl('Fallen blossom',x,y,.16,.018,bloom[i%3],0,5)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    arena.render_arena('Sakura',build,'BE4138')
    bpy.data.scenes.remove(bpy.data.scenes['Scene'])
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'Sakura.blend'),compress=True)
