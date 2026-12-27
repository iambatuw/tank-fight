"""Floating airship terminal with a clear crosswind runway."""
import sys
from pathlib import Path
from math import cos, sin, pi

import bpy
import bmesh
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import night_arenas as arena
from arena_lib import box, cyl, mat, _obj


def cloud(x, y, z, size):
    for dx,dy,dz,r in [(-.6,0,0,.65),(.58,.1,0,.66),(0,0,.17,.82),(.08,-.48,0,.59)]:
        mesh = bmesh.new()
        bmesh.ops.create_icosphere(mesh, subdivisions=2, radius=r*size)
        puff = _obj('Cloud',mesh,mist)
        puff.location = (x+size*dx,y+size*dy,z+size*dz)
        puff.scale.z = .64


def airship(x,y,sign):
    # Successive tapered gores form an envelope with contrasting fabric bands.
    for i in range(16):
        a,b = pi*i/16,pi*(i+1)/16
        length = 12*(cos(a)-cos(b))
        fabric = red if i in (1,2,5,10,13,14) else ivory
        cyl('Envelope',x,y-sign*12*cos(a),4.35*sin(a),length,fabric,
            3,16,4.35*sin(b),rx=-90*sign)
    box('Gondola',x,y,3.8,8,1.9,navy,-2.7)
    for side in (-1,1):
        box('Tailplane',x+side*2.55,y-sign*9,5.4,3.7,.36,red,2.9,side*sign*23)
        box('Engine pod',x+side*4,y,1.45,4.4,1.4,navy,.8)
        box('Engine stripe',x+side*4,y,1.5,1.1,1.43,gold,.8)
        cyl('Propeller hub',x+side*4,y-sign*2,.44,.93,ivory,1.5,8,rx=90*sign)
        box('Blade',x+side*4,y-sign*2.5,4.6,.18,.35,navy,1.35)
    box('Keel',x,y-sign*9,.38,4.3,5.4,red,3)
    for d in (-1,1):
        box('Dock',x-sign*6,y+6*d,5,1.2,.8,navy,-1.5)


def support_frame():
    for side in (-1, 1):
        for x in (-23, 0, 23):
            box('Truss chord', x, side*26.5, 20.5, .65, .55, navy, -4.8)
            for offset in (-8, -4, 0, 4, 8):
                brace = box('Truss brace', x+offset, side*26.5,
                            .45, .55, 4.9, steel)
                brace.rotation_euler.y = .69 if offset % 8 else -.69
                brace.location.z = -4.65
                box('Rivet plate', x+offset, side*26.87, .66, .16, .7, gold, -4.69)
        for side_y in (-1, 1):
            x, y = side*34.7, side_y*21
            box('Turbine mount', x, y, 9, 3.9, 1.25, navy, -2.45)
            for offset in (-1.3, 1.3):
                box('Mount stripe', x, y+offset, 6, .3, .12, gold, -1.2)
    box('Service hull', 0, 0, 52, 39, 3.25, navy, -5.2)


def terminal(x,y):
    arena.obstacle('Terminal',x,y,6,5,4.4)
    box('Foot',x,y,6,5,.6,navy)
    box('Cabin',x,y,5.8,4.8,2.35,ivory,.6)
    box('Glass',x,y,5.9,4.86,1.05,glass,2)
    for d in (-1,1):
        for k in (-2.6,0,2.6):
            box('Frame',x+k,y+d*2.45,.15,.22,1.2,navy,1.95)
    box('Eave',x,y,6.34,5.35,.32,red,3.05)
    box('Roof',x,y,5.8,4.8,.22,ivory,3.37)
    for k in range(-2,3):
        box('Vent',x+k*.48,y,.32,2,.16,navy,3.59)
    cyl('Beacon',x+2,y+1.5,.29,.86,lamp,3.59,8)


def freight(x,y):
    arena.obstacle('Freight',x,y,6,4,2.45)
    for k in (-1,0,1):
        a = x+k*2
        box('Cargo',a,y,1.93,4,2.35,gold if k else red)
        for j in (-1,1):
            box('Tie down',a,y+j*1.22,1.96,.22,2.42,navy)
        box('Label',a,y,.8,.66,.05,ivory,2.35)


def turbine(x,y):
    cyl('Housing',x,y,5.1,1.6,navy,-1.7,24)
    cyl('Safety ring',x,y,4.77,.24,gold,-.1,24)
    cyl('Intake',x,y,4.43,.28,navy,-.1,24)
    for i in range(12):
        a = pi*i/6
        box('Rotor',x+2.55*cos(a),y+2.55*sin(a),3.36,.75,.2,steel,.19,i*30+12)
    cyl('Axle',x,y,1.2,.75,red,.22,12,.88)
    cyl('Bearing',x,y,.53,.22,ivory,.97,12)


def build():
    global red, navy, ivory, gold, glass, lamp, mist, steel
    red,navy = mat('Airmail','E84229'),mat('Midnight','1D354E')
    ivory,gold = mat('Canvas','FFF3D4'),mat('Ochre','FFAF26')
    steel,glass = mat('Steel','809EB0'),mat('Window','167C9D')
    lamp,mist = mat('RunwayLight','8DFBFF',emit=2),mat('Cloud','F3F9FF')
    arena.foundation(steel,navy,mat('Sky','449BDA',emit=.38),basin_z=-20)
    bpy.data.objects["Basin"].scale = (8, 8, 1)
    support_frame()
    for s in (-1,1):
        for i in range(9):
            cloud(s*arena.rng.uniform(37,52),i*10-30,arena.rng.uniform(-15,-9),arena.rng.uniform(3,7))
            cloud(i*11-44,40*s+9,-13,arena.rng.uniform(4,8))
        airship(41*s,4*s,s)
        for d in (-1,1):
            turbine(38.6*s,21*d)
            for i in range(5):
                box('Threshold',s*29.5,(i+.5)*d*.55,3.5,.3,.018,ivory)
            for i in range(12):
                cyl('Guide light',s*(1.35+2.7*i),d*3.13,.16,.07,lamp,0,8)
        # Taxi lines lead from both spawn bays to the short sides of the runway.
        for d in (-1,1):
            box('Taxi line',29*s,10*d,.15,12,.014,gold)
            box('Taxi turn',25*s,18*d,5,.15,.014,gold)
            box('Bend',28.25*s,17*d,.15,2.5,.014,gold,rz=36.87*s*d)
            for offset in range(3):
                box('Service bay',s*(13+offset*1.1),18*d,.28,4,.014,ivory,rz=-28*s*d)
        for i in range(24):
            t = pi*i/12
            box('Landing circle',4.7*cos(t),19*s+4.7*sin(t),.18,1.17,.015,ivory,rz=15*i)
        terminal(10*s,6*s)
        freight(10*s,-6*s)
        arena.obstacle('Barrier',0,11*s,8,2,1.7)
        box('Barrier',0,11*s,8,2,1.55,navy)
        for i in range(-4,5):
            box('Hazard',i*.83,11*s,.43,1.77,.05,gold,1.55,22)
        arena.obstacle('Fuel',24*s,-6*s,6,3,2.65)
        for i in range(-1,2):
            x = 24*s+i*2
            cyl('Fuel',x,-6*s,.99,2.5,ivory,0,12)
            cyl('Band',x,-6*s,1,.72,red,1.35,12)
            cyl('Hatch',x,-6*s,.56,.15,navy,2.5,12)
        for i in range(-5,6):
            box('Edge paint',i*5.8,s*24,3,.23,.018,ivory)
        box('Runway edge',0,s*2.72,65,.13,.016,gold)
        for i in range(6):
            box('Centre dash',s*(1.6+i*3),0,1.5,.25,.018,ivory)
    box('Runway',0,0,65.8,6.6,.009,mat('Tarmac','415468'))
    # Painted markings must stay on the deck even when their angle changes.
    paint = {'Taxi line','Taxi turn','Bend','Service bay','Landing circle',
             'Threshold','Edge paint','Runway edge','Centre dash'}
    for obj in arena.sc.objects:
        if obj.name.split('.')[0] in paint:
            assert obj.location.z == 0 and 0 < obj.dimensions.z < .03, obj.name


def render_oblique(scene):
    camera_data = bpy.data.cameras.new('Approach lens')
    camera_data.lens = 47
    camera_data.clip_end = 500
    camera = bpy.data.objects.new('Approach camera', camera_data)
    scene.collection.objects.link(camera)
    camera.location = (82, -112, 72)
    camera.rotation_euler = (Vector((0, 0, -1.6)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
    overview = scene.camera
    path = scene.render.filepath
    samples = scene.cycles.samples
    try:
        scene.camera = camera
        scene.cycles.samples = 16
        scene.render.filepath = str(HERE.parent / 'UI-Preview' / 'arena-skyport-approach.png')
        bpy.ops.render.render(write_still=True)
    finally:
        scene.camera = overview
        scene.cycles.samples = samples
        scene.render.filepath = path


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    arena.render_arena('Skyport',build,'FFAB2B')
    render_oblique(arena.sc)
    bpy.data.scenes.remove(bpy.data.scenes['Scene'])
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'Skyport.blend'),compress=True)
