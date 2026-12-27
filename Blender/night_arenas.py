"""Build standalone arena sources and previews with Blender in background mode."""
import bpy
import math
import random
import sys
from pathlib import Path
from collections import deque

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from arena_lib import box, cyl, rock, mat, col, marker, game_view, reset_scene

SUPPLIES = [(-20, 0), (20, 0), (0, -19), (0, 19)]
STARTS = [(x, y) for x in (-25, 25) for y in (-14, 14)]


def obstacle(label, x, y, w, d, h):
    blocks.append((x, y, w, d))
    col(label, x, y, w, d, h)


def check_paths():
    # Sample a one-metre grid with two metres of clearance around every obstacle.
    free = {(x, y) for x in range(-31, 32) for y in range(-25, 26)
            if all(abs(x-a) > w/2+2 or abs(y-b) > d/2+2 for a, b, w, d in blocks)}
    assert set(STARTS + SUPPLIES) <= free
    todo = deque([STARTS[0]])
    seen = set(todo)
    while todo:
        x, y = todo.popleft()
        for point in ((x-1,y), (x+1,y), (x,y-1), (x,y+1)):
            if point in free and point not in seen:
                seen.add(point)
                todo.append(point)
    assert set(STARTS + SUPPLIES) <= seen
    print('Connected spawn and supply pads:', len(seen), 'grid cells')


def foundation(floor, edge, sea, basin_z=-2.5):
    col('Ground', 0, 0, 72, 60, .5, z0=-.5)
    box('Basin', 0, 0, 190, 150, .4, sea, basin_z)
    box('Quay', 0, 0, 68, 56, 2.9, edge, -3.1)
    box('Plaza', 0, 0, 67, 55, .2, floor, -.2)
    for sign in (-1, 1):
        col('WallX'+str(sign), sign*34.2, 0, 2, 60, 4)
        col('WallY'+str(sign), 0, sign*28.2, 70, 2, 4)
        for i in range(-26, 27, 4):
            box('Rim', 33.65*sign, i, 1, 3.93, 1.08, edge, -.25)
        for i in range(-32, 33, 4):
            box('Rim', i, 27.65*sign, 3.93, 1, 1, edge, -.25)
    for x, y in SUPPLIES:
        cyl('Inlay', x, y, 2.2, .03, accent, seg=8)
        cyl('Tile', x, y, 1.94, .02, edge, .03, seg=8)
        box('Supply', x, y, .5, 2, .02, white, .05)
        box('Supply', x, y, 2, .5, .025, white, .05)
    for x, y in STARTS:
        for i in (-1, 1):
            for j in (-1, 1):
                box('Corner', x+2*i, y+2.4*j, 1, .18, .02, white)
                box('Corner', x+2.4*i, y+2*j, .18, 1, .025, white)
    for name, x, y, z in [('Origin',0,0,0), ('North20',0,20,0), ('East20',20,0,0), ('Up5',0,0,5)]:
        marker(name,x,y,z)


def aegean():
    sand = mat('Travertine','E6BE84')
    stone = mat('Sandstone','BF8251')
    azure = mat('Cobalt','175CB1')
    foam = mat('Seafoam','82E2DC')
    terra = mat('Clay','DD593C')
    leaf = mat('Cypress','18725C')
    foundation(sand, stone, mat('Aegean','13ACBF'))
    for x in range(-16,17,2):
        for y in (-1,1):
            box('Promenade',x,y,1.94,1.93,.004,mat('Path','F4D7A6'))
    paving = []
    for i in range(350):
        x, y = rng.uniform(-53,53), rng.uniform(-43,43)
        if abs(x)>36 or abs(y)>29:
            box('Glint', x, y, rng.uniform(.5,3), .13, .02, foam, -2.08)
        elif abs(x)<32 and abs(y)<26 and all(abs(a-x)>3.5 or abs(b-y)>3.5 for a,b in STARTS+SUPPLIES):
            if any(abs(x-a) < 1.55 and abs(y-b) < .46 for a,b in paving):
                continue
            paving.append((x,y))
            box('Paver', x, y, rng.uniform(.5,1.5), .42, .005+.002*(i%8), rng.choice([mat('Honey','DCB37F'),mat('Linen','EFCF99')]))
    for s in (-1,1):
        x, y = 9*s, 7*s
        obstacle('Villa',x,y,8,7,5)
        box('Limewash',x,y,8,7,4.5,white)
        box('Cornice',x,y,8.3,7.3,.32,azure,4.5)
        box('Roof',x,y,7.8,6.8,.24,white,4.82)
        cyl('Drum',x,y,2.45,1.2,white,5,16)
        for i in range(6):
            cyl('Dome',x,y,2.5*math.cos(i*math.pi/12),.39,azure,6.2+i*.39,16,2.5*math.cos((i+1)*math.pi/12))
        for dx in (-2.6,0,2.6):
            box('Shutter',x+dx,y-3.53,1.35,.12,2.7,azure,.25)
            box('Lintel',x+dx,y-3.68,1.65,.5,.18,white,3)
        for side in (-1,1):
            for k in range(5):
                px = x+side*(3.25+.16*(k%2))
                py = y+1.7*side+.50*k-.95
                rock('Bougainvillea',px,py,1.35,1.3,1.1,mat('Petal','E52E70') if k%2 else leaf,k,4.86)
        for a,b in [(17*s,-9*s),(-8*s,18*s)]:
            obstacle('Bazaar',a,b,7,3,2.6)
            box('Stall',a,b,7,3,1.3,stone)
            for k in (-3,3):
                box('Post',a+k,b,.22,.22,2.6,stone)
            for k in range(10):
                box('Canvas',a-3.15+k*.7,b,.7,3.2,.27,terra if k%2 else white,2.45)
        for a,b in [(27*s,5*s),(16*s,18*s)]:
            obstacle('Garden',a,b,3,6,2)
            box('Planter',a,b,3,6,.9,white)
            for dy in (-1.5,1.5):
                cyl('Cypress',a,b+dy,1.22,4.8,leaf,.9,9,.12)
        for i in range(4):
            a,b = s*(23+i*3), s*30
            rock('Shore',a,b,7,6,3.2,stone,i,-2.3)
            cyl('Cypress',a,b,1.35,5+i%2,leaf,.8,9,.12)
        # Windmill on a small headland outside the playable deck.
        a,b = s*39,s*10
        rock('Islet',a,b,13,13,3,stone,44,-2.2)
        cyl('Mill',a,b,3.4,7,white,.6,16,2.5)
        cyl('Cap',a,b,3.1,2.8,terra,7.6,16,.1)
        for i in range(6):
            angle = i*math.pi/3+.3
            blade = box('Sail',a,b-3.5,.75,.2,4.7,white)
            blade.rotation_euler.y = angle
            blade.location.z = 6
        cyl('Hub',a,b-3,.65,.95,azure,6,10,rx=90)


def caldera():
    steel = mat('Gunmetal','394359')
    basalt = mat('Basalt','27263B')
    heat = mat('Lava','FF4215',emit=1.2)
    gold = mat('Molten','FFAC29',emit=1.5)
    foundation(mat('Ash','626477'),steel,heat)
    for x in range(-30,31,5):
        for y in range(-25,26,5):
            box('Deck plate',x,y,4.93,4.93,.006,
                mat('Slate','585F72') if (x-y)%15 else mat('Iron','5E687D'))
    for i in range(230):
        x,y = rng.uniform(-56,56),rng.uniform(-42,42)
        if abs(x)>36 or abs(y)>30:
            rock('Crust',x,y,rng.uniform(2,9),rng.uniform(2,7),rng.uniform(.6,3),basalt,i,-2.4)
            box('Heat',x+2,y+3,2,.25,.03,gold,-2.08)
    for s in (-1,1):
        for i in range(-30,31,4):
            box('Stripe',i,24*s,2,.24,.012,accent)
        for i in range(-24,25,3):
            box('Stripe',31*s,i,.22,1.6,.015,accent)
        for i in (-1,1):
            box('Rail',s*6+i*.8,0,.32,54,.02,steel)
        for y in range(-26,27,2):
            box('Sleeper',6*s,y,2.5,.27,.01,basalt)
        for a in (-1,1):
            for j in range(5):
                box('Warning',15*s+j*1.35-2.7,9*s+4.25*a,.65,1.1,.022,accent,0,-28)
        x,y = s*15,s*9
        obstacle('Smelter',x,y,8,7,6)
        box('Plinth',x,y,8,7,1.1,basalt)
        for z,r,h,m in [(1,3.5,1,accent),(2,3.1,3,steel),(5,3.4,.6,basalt),(5.6,3,.3,accent),(5.9,2.5,.1,heat),(6,1.6,.1,gold)]:
            cyl('Crucible',x,y,r,h,m,z,12)
        for i in range(12):
            t = i*math.pi/6
            box('Vent',x+3.1*math.cos(t),y+3.1*math.sin(t),.18,.5,2,heat,2.5,i*30)
        for a,b in [(11*s,-15*s),(25*s,-6*s)]:
            obstacle('PipeRack',a,b,3,8,2.4)
            box('Footing',a,b,3,8,.6,basalt)
            for dx in (-.72,.72):
                cyl('Pipe',a+dx,b+4,.72,8,steel,1.3,12,rx=90)
                for dy in (-3,0,3):
                    cyl('Clamp',a+dx,b+dy,.84,.45,accent,1.3,12,rx=90)
        for i in range(8):
            x,y = s*(9+i*3.7),s*31
            cyl('BasaltColumn',x,y,2.5,rng.uniform(3,7),basalt,-2.3,6)
    obstacle('Reactor',0,0,7,7,4.5)
    for z,r,h,m in [(0,4,1,basalt),(1,3.6,2.5,steel),(3.5,4,.5,accent),(4,3.5,.5,basalt),(4.5,2.8,.1,heat)]:
        cyl('Core',0,0,r,h,m,z,8)
    for i in range(-2,3):
        box('Grate',i,0,.4,5,.25,basalt,4.6)
    for i in range(16):
        angle = i*math.pi/8
        box('Reactor ring',4.7*math.cos(angle),4.7*math.sin(angle),.34,1.35,.026,accent,0,i*22.5)


def render_arena(name, build, color):
    global rng, blocks, sc, white, accent
    rng = random.Random(909)
    blocks = []
    sc = reset_scene(name)
    white = mat('Pearl','FFF4DC')
    accent = mat('Signal',color)
    build()
    check_paths()
    game_view(sc,49)
    sc.render.resolution_y = 1024
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 5
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value = (.65,.76,1,1)
    sc.render.filepath = str(HERE.parent/'UI-Preview'/('arena-'+name.lower()+'.png'))
    bpy.ops.render.render(write_still=True)
    sc.render.filepath = '//../UI-Preview/arena-'+name.lower()+'.png'


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    render_arena('Aegean', aegean, '199EAC')
    render_arena('Caldera', caldera, 'FFB423')
    bpy.data.scenes.remove(bpy.data.scenes['Scene'])
    bpy.context.window.scene = bpy.data.scenes['Aegean']
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'NightArenas.blend'), compress=True)
