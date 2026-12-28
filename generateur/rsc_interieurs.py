"""Rue Sainte-Cécile : intérieurs médiévaux."""
# Medieval interiors
from rsc_facades import *


def items(l, first=0):
    return [{'Slot': By(i + first), 'id': 'minecraft:' + (q if isinstance(q, str) else q[0]),
        'count': 1 if isinstance(q, str) else q[1]} for i, q in enumerate(l) if q]


def shelf(W, x, y, z, f, its, w='spruce'):
    W.set(x, y, z, f'{w}_shelf[facing={f}]', {'id': 'minecraft:shelf', 'Items': items(its),
        'align_items_to_bottom': By(1)})


def barrel(W, x, y, z, f='up', its=()):
    W.set(x, y, z, f'barrel[facing={f}]', {'id': 'minecraft:barrel', 'Items': items(its)})


def chest(W, x, y, z, f, its=()):
    W.set(x, y, z, f'chest[facing={f}]', {'id': 'minecraft:chest', 'Items': items(its)})


def banner(W, x, y, z, f, c, pat=()):
    W.set(x, y, z, f'{c}_wall_banner[facing={f}]', {'id': 'minecraft:banner',
        'patterns': [{'color': a, 'pattern': 'minecraft:' + b} for a, b in pat]})


OCC = [('yellow', 'cross'), ('red', 'rhombus'), ('yellow', 'straight_cross'), ('red', 'border')]


def lant(W, x, y, z):
    W.set(x, y, z, 'lantern[hanging=true]')


def bed(W, x, z, y, f, c='red'):
    dx, dz = DIRS[f]
    W.set(x, y, z, f'{c}_bed[facing={f},part=foot]')
    W.set(x + dx, y, z + dz, f'{c}_bed[facing={f},part=head]')


def flight(W, x0, y0, n, z, mat, step=-1, under=None):
    """straight wooden stair climbing along x"""
    for i in range(n):
        W.set(x0 + step * i, y0 + i, z, f"{mat}_stairs[facing={('west' if step < 0 else 'east')}]")
        if i and i < n - 0:
            for k in (1, 2):
                if y0 + i + k <= y0 + n - 1 + 0:
                    W.set(x0 + step * i, y0 + i + k, z, 'air')
    # stairwell opening in the floor above
    for i in range(0, n - 1):
        W.set(x0 + step * i, y0 + n - 1, z, 'air')


def table(W, x0, x1, y, z, top='dark_oak'):
    for x in range(x0, x1 + 1):
        W.set(x, y, z, f'{top}_slab[type=top]')


def joists(W, x0, x1, y, z0, z1, step=2.0, st=TB):
    x = x0 + step / 2
    while x < x1:
        box(W, x - 0.1, y - 0.2, z0, x + 0.1, y, z1, st, pos=(x, y - 0.4, (z0 + z1) / 2), view=1)
        x += step


def hearth(W, xs, y, z, zi, top, pot=True):
    """fireplace on a z wall; zi = +1 if the room is towards +z"""
    a, b = xs
    f = 'south' if zi > 0 else 'north'
    for x in (a - 1, b + 1):
        W.set(x, y, z, 'bricks')
        W.set(x, y + 1, z, 'bricks')
    for x in (a, b):
        W.set(x, y, z, f'campfire[facing={f},lit=true]')
        W.set(x, y + 1, z, 'air')
        W.set(x, y - 1, z + zi, 'bricks')
        W.set(x, y - 1, z, 'bricks')
    for yy in range(y + 2, top):
        W.fill(a - 1, yy, z, b + 1, yy, z, 'bricks')
    for x in range(a - 1, b + 2):
        W.disp('dark_oak_log', (x + 0.5, y + 2.06, z + 0.5 + zi * 0.62), (0.22, 1.0, 0.26),
            qaxis('z', math.pi / 2), pos=(x + 0.5, y + 1.7, z + 0.5 + zi * 1.0))
    if pot:
        x = a + 1.0
        zc = z + 0.5
        box(W, x - 0.015, y + 1.05, zc - 0.015, x + 0.015, y + 2, zc + 0.015, 'black_concrete',
            pos=(x, y + 1.5, zc + zi))
        box(W, x - 0.24, y + 0.62, zc - 0.24, x + 0.24, y + 1.05, zc + 0.24,
            'cauldron' if False else 'black_concrete', pos=(x, y + 1.3, zc + zi))


def mannequin(W, x, y, z, yaw, col, legs):
    it = lambda i, c: {'id': 'minecraft:leather_' + i, 'count': 1,
        'components': {'minecraft:dyed_color': c}}
    W.ent({'id': 'minecraft:armor_stand', 'Pos': [Do(x), Do(y), Do(z)], 'Rotation': [float(yaw), 0.0],
        'NoBasePlate': By(1), 'ShowArms': By(1), 'Invulnerable': By(1),
        'equipment': {'chest': it('chestplate', col), 'legs': it('leggings', legs),
        'feet': it('boots', 3877402)}, 'Tags': ['albi']})


def frame(W, x, y, z, f, item):
    d = {'south': 3, 'north': 2, 'west': 4, 'east': 5}[f]
    W.ent({'id': 'minecraft:item_frame', 'Pos': [Do(x + 0.5), Do(y + 0.5), Do(z + 0.5)],
        'Rotation': [{'south': 0.0, 'west': 90.0, 'north': 180.0, 'east': 270.0}[f], 0.0],
        'block_pos': IA([x, y, z]), 'Facing': By(d), 'Item': {'id': 'minecraft:' + item, 'count': 1},
        'Fixed': By(1), 'Tags': ['albi']})


def heap(W, x, y, z, c):
    W.disp(c, (x + 0.5, y + 1.05, z + 0.5), (0.62, 0.16, 0.62), pos=(x + 0.5, y + 1.4, z + 0.5), view=1)
    W.disp(c, (x + 0.5, y + 1.15, z + 0.5), (0.34, 0.12, 0.34), pos=(x + 0.5, y + 1.4, z + 0.5), view=1)


# N 10 : drapier et marchand de pastel
def drapier(W):
    y = 64
    # vitrine
    W.set(-6, y, -3, 'blue_wool')
    W.set(-6, y, -4, 'white_wool')
    W.set(-6, y + 1, -3, 'white_carpet')
    mannequin(W, -5.95, 65.0, -3.5, -90, 3100559, 5916210)
    # comptoir, balance, etoffes
    for z in (-8, -7, -6, -5):
        W.set(-10, y, z, 'stripped_spruce_log[axis=z]' if z != -5
            else 'spruce_trapdoor[facing=west,half=top,open=false]')
    W.set(-10, y + 1, -8, 'light_blue_carpet')
    W.set(-10, y + 1, -7, 'red_carpet')
    W.set(-10, y + 1, -6, 'candle[candles=2,lit=true]')
    for x, c in ((-7, 'blue'), (-8, 'light_blue'), (-9, 'cyan')):
        W.set(x, y, -8, c + '_wool') if x != -7 else None
    for i, x in enumerate((-7, -8, -9, -11, -12, -13)):
        if x != -7 or True:
            shelf(W, x, y + 1, -8, 'south', [['blue_wool', 'light_blue_wool', 'white_wool'], ['red_wool',
                'orange_wool', 'yellow_wool'], ['green_wool', 'brown_wool', 'gray_wool']][i % 3])
            shelf(W, x, y + 2, -8, 'south', [['string', 'shears', 'white_carpet'], ['blue_dye',
                'lapis_lazuli', 'blue_carpet'], ['leather', 'brown_carpet', 'red_carpet']][i % 3])
    W.set(-7, y, -8, 'white_wool')
    for x, c in ((-11, 'red_wool'), (-13, 'yellow_wool')):
        W.set(x, y, -8, c)
    W.set(-12, y, -8, 'loom[facing=south]')
    W.set(-13, y, -7, 'loom[facing=east]')
    banner(W, -6, y + 2, -5, 'west', 'blue', [('white', 'border')]) if False else None
    # escalier (contre le mur mitoyen) avec rangements dessous
    flight(W, -9, y, 4, -3, 'spruce')
    for x, h in ((-10, 1), (-11, 2), (-12, 3)):
        for k in range(h - 0):
            W.set(x, y + k, -3, 'spruce_planks')
    barrel(W, -13, y, -3, 'north', ['blue_dye', ('string', 12)])
    barrel(W, -12, y, -3, 'north', [('white_wool', 16)])
    # porte de communication avec la taverne
    # cloison et teinturerie
    for yy in range(y, y + 3):
        for z in range(-8, -2):
            W.set(-14, yy, z, 'packed_mud' if z not in (-8, -5, -3) else 'stripped_dark_oak_log')
    W.set(-14, y, -6, 'spruce_door[facing=west,half=lower,hinge=left]')
    W.set(-14, y + 1, -6, 'spruce_door[facing=west,half=upper,hinge=left]')
    for z in (-3, -4):
        W.set(-15, y, z, 'water_cauldron[level=3]')
        heap_lid(W, -15, y, z)
    W.set(-17, y, -3, 'composter[level=6]')
    W.set(-17, y, -4, 'hay_block')
    W.set(-17, y + 1, -4, 'hay_block')
    W.set(-17, y, -8, 'barrel[facing=up]')
    barrel(W, -16, y, -8, 'up', [('blue_dye', 32)])
    barrel(W, -17, y + 1, -8, 'south', [('lapis_lazuli', 16)])
    for x in (-17, -16, -15):
        W.set(x, y + 2, -7, 'spruce_fence')
        c = {-17: 'blue_wool', -16: 'light_blue_wool', -15: 'white_wool'}[x]
        box(W, x + 0.08, y + 0.9, -6.53, x + 0.92, y + 2.55, -6.48, c, pos=(x + 0.5, y + 2, -6.1), view=1)
    lant(W, -8, y + 2, -6)
    lant(W, -12, y + 2, -6)
    lant(W, -16, y + 2, -5)
    joists(W, -13, -6, 67, -8, -3, 1.75)
    # etage 1 : grande salle
    y = 68
    flight(W, -9, y, 4, -3, 'spruce')
    for x in (-12, -11, -10):
        W.set(x, y, -4, 'spruce_fence')
    hearth(W, (-13, -12), y, -8, 1, 71)
    table(W, -9, -7, y, -6)
    W.set(-8, y + 1, -6, 'candle[candles=3,lit=true]')
    W.set(-9, y + 1, -6, 'cake')
    W.set(-7, y + 1, -6, 'flower_pot')
    for x in (-9, -8, -7):
        W.set(x, y, -7, 'spruce_stairs[facing=north]')
        W.set(x, y, -5, 'spruce_stairs[facing=south]')
    for z in (-3, -6):
        W.set(-5, y, z, 'dark_oak_slab[type=bottom]')
    for z in (-8, -7, -5, -4):
        W.set(-5, y, z, 'dark_oak_stairs[facing=east]')
    chest(W, -16, y, -8, 'south', ['written_book' if False else 'book', 'feather', 'ink_sac',
        ('gold_nugget', 9)])
    W.set(-17, y, -8, 'bookshelf')
    W.set(-17, y + 1, -8, 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_3_occupied=true]')
    W.set(-17, y, -6, 'lectern[facing=east]')
    W.set(-17, y, -5, 'dark_oak_planks')
    W.set(-17, y + 1, -5, 'candle[candles=1,lit=true]')
    W.set(-16, y, -5, 'spruce_stairs[facing=east]')
    for x in (-16, -15):
        for z in (-6, -7):
            W.set(x, y, z, 'red_carpet') if W.air(x, y, z) else None
    banner(W, -10, y + 2, -8, 'south', 'red', OCC)
    banner(W, -15, y + 2, -8, 'south', 'red', OCC)
    banner(W, -7, y + 2, -8, 'south', 'blue', [('yellow', 'flower'), ('yellow', 'border')])
    lant(W, -8, y + 2, -6) if False else chandelier(W, -7.5, y + 3, -5.5)
    lant(W, -16, y + 2, -5)
    joists(W, -17, -4, 71, -8, -3, 2)
    # etage 2 : chambre des maitres (rue) et chambre commune
    y = 72
    for yy in range(y, y + 3):
        for z in range(-8, -3):
            W.set(-9, yy, z, 'packed_mud' if z not in (-8, -4) else 'stripped_dark_oak_log')
        W.set(-8, yy, -3, 'air')
    for yy in range(y, y + 3):
        W.set(-9, yy, -3, 'stripped_dark_oak_log')
    W.set(-9, y, -5, 'spruce_door[facing=east,half=lower,hinge=right]')
    W.set(-9, y + 1, -5, 'spruce_door[facing=east,half=upper,hinge=right]')
    bed(W, -7, -7, y, 'north')
    bed(W, -6, -7, y, 'north')
    for x in (-7.0, -5.0):
        for z in (-7.95, -6.05):
            box(W, x - 0.06, y, z - 0.06, x + 0.06, y + 2.5, z + 0.06, TB, pos=(x, y + 1.5, z + 0.3),
                view=1)
    box(W, -7.1, y + 2.42, -8.0, -4.9, y + 2.5, -5.95, 'red_wool', pos=(-6, y + 2.2, -5.6), view=1)
    box(W, -7.1, y + 2.1, -6.0, -4.9, y + 2.45, -5.94, 'red_wool', pos=(-6, y + 2.2, -5.6), view=1)
    box(W, -7.1, y + 2.1, -8, -7.04, y + 2.45, -5.95, 'red_wool', pos=(-7.4, y + 2.2, -7), view=1)
    box(W, -4.96, y + 2.1, -8, -4.9, y + 2.45, -5.95, 'red_wool', pos=(-4.6, y + 2.2, -7), view=1)
    chest(W, -7, y, -5, 'south', [('emerald', 3), 'leather_boots']) if False else None
    chest(W, -8, y, -8, 'south', ['leather_boots', 'red_wool', 'golden_apple'])
    W.set(-5, y, -4, 'cauldron')
    W.set(-8, y, -3, 'dark_oak_stairs[facing=south]')
    W.set(-7, y, -3, 'dark_oak_slab[type=top]')
    W.set(-7, y + 1, -3, 'candle[candles=2,lit=true]')
    for x in (-7, -6):
        for z in (-5, -4):
            W.set(x, y, z, 'red_carpet')
    lant(W, -7, y + 2, -4)
    bed(W, -16, -7, y, 'north', 'brown')
    bed(W, -14, -7, y, 'north', 'brown')
    chest(W, -15, y, -8, 'south', ['bread', 'wooden_hoe'])
    W.set(-17, y, -3, 'loom[facing=north]')
    W.set(-16, y, -3, 'white_wool')
    barrel(W, -17, y, -4, 'up')
    for x in (-12, -11, -10):
        W.set(x, y, -4, 'spruce_fence')
    for yy in range(y, 76):
        W.set(-10, yy, -8, 'ladder[facing=south]')
    lant(W, -13, y + 2, -6)
    joists(W, -17, -4, 75, -8, -3, 2)
    # combles : sechoir a coques de pastel
    y = 76
    for x, z in ((-5, -8), (-5, -7), (-6, -8), (-5, -3), (-13, -8), (-14, -8), (-14, -7)):
        W.set(x, y, z, 'hay_block')
    barrel(W, -6, y, -3, 'up', [('wheat', 20)])
    barrel(W, -7, y, -3, 'up', [('blue_dye', 20)])
    W.set(-11, y, -3, 'composter[level=3]')
    for x in (-9, -8):
        for z in (-5, -4):
            W.set(x, y, z, 'spruce_slab')
            for i in range(3):
                for k in range(3):
                    W.disp('green_terracotta', (x + 0.2 + i * 0.3, y + 0.6, z + 0.2 + k * 0.3), (0.2, 0.2,
                        0.2), pos=(x + 0.5, y + 0.9, z + 0.5), view=0.8)
    W.set(-9, y + 2, -7, 'lantern[hanging=true]')


def heap_lid(W, x, y, z):
    W.disp('blue_stained_glass' if False else 'blue_concrete_powder', (x + 0.5, y + 0.93, z + 0.5),
        (0.76, 0.03, 0.76), pos=(x + 0.5, y + 1.3, z + 0.5), view=1)


def chandelier(W, x, y, z):
    """couronne de lumiere en bois suspendue sous le plafond (y)"""
    p = (x, y - 0.9, z)
    box(W, x - 0.02, y - 0.75, z - 0.02, x + 0.02, y, z + 0.02, 'black_concrete', pos=p, view=1)
    for a in (0, math.pi / 2):
        W.disp(TB, (x, y - 0.78, z), (0.12, 1.5, 0.12), mul(qaxis('y', a), qaxis('z', math.pi / 2)), pos=p,
            view=1)
    for dx, dz in ((0.68, 0), (-0.68, 0), (0, 0.68), (0, -0.68)):
        W.disp('candle[lit=true]', (x + dx, y - 0.32, z + dz), (1, 1, 1), pos=p, bright=(15, 15), view=1)
    cx, cz = (math.floor(x), math.floor(z))
    W.set(cx, y - 1, cz, 'light[level=14]') if W.air(cx, y - 1, cz) else None


def mul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
        aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def tavtable(W, x, y, z, item='candle[candles=1,lit=true]'):
    box(W, x + 0.04, y + 0.82, z + 0.04, x + 0.96, y + 0.92, z + 0.96, 'spruce_planks',
        pos=(x + 0.5, y + 1.3, z + 0.5), view=1)
    W.set(x, y, z, 'spruce_fence')
    if item:
        W.disp(item, (x + 0.5, y + 1.42, z + 0.5), (1, 1, 1), pos=(x + 0.5, y + 1.3, z + 0.5), view=1,
            bright=(15, 14) if 'lit' in item else None)


# N 12 : taverne
def taverne(W):
    y = 64
    hearth(W, (-13, -12), y, -1, 1, 67)
    for x, z in ((-8, 1), (-11, 2)):
        tavtable(W, x, y, z)
        W.set(x - 1, y, z, 'spruce_stairs[facing=west]')
        W.set(x + 1, y, z, 'spruce_stairs[facing=east]')
    for z in (-1, 0):
        W.set(-6, y, z, 'spruce_stairs[facing=east]')
    W.set(-7, y, -1, 'spruce_stairs[facing=north]')
    W.set(-8, y, -1, 'spruce_stairs[facing=north]')
    # comptoir et tonneaux
    for z in (-1, 0, 1):
        W.set(-15, y, z, 'stripped_spruce_log[axis=z]')
    W.set(-15, y + 1, -1, 'candle[candles=2,lit=true]')
    W.set(-15, y + 1, 1, 'decorated_pot[facing=east]', {'id': 'minecraft:decorated_pot'})
    for z in (-1, 0):
        barrel(W, -17, y, z, 'east', ['honey_bottle', ('apple', 5)])
        barrel(W, -17, y + 1, z, 'east', [('potion' if False else 'glass_bottle', 6)])
    shelf(W, -17, y + 2, -1, 'east', ['glass_bottle', 'bowl', 'honey_bottle'])
    shelf(W, -17, y + 2, 0, 'east', ['bread', 'bowl', 'glass_bottle'])
    flight(W, -9, y, 4, 4, 'spruce')
    for x, h in ((-11, 2), (-12, 3)):
        for k in range(h):
            W.set(x, y + k, 4, 'spruce_planks')
    barrel(W, -12, y, 4, 'north', [('potato', 12)])
    barrel(W, -11, y, 4, 'north', [('carrot', 9)])
    barrel(W, -13, y, 4, 'up')
    W.set(-14, y, 4, 'hay_block')
    banner(W, -9, y + 2, -1, 'south', 'red', OCC)
    lant(W, -8, y + 2, 0)
    lant(W, -15, y + 2, 2)
    joists(W, -17, -5, 67, -1, 5, 2)
    # trappe et cave voutee
    W.fill(-16, 59, -1, -10, 62, 3, 'air')
    W.fill(-17, 58, -2, -9, 58, 4, [('cobblestone', 2), ('stone_bricks', 1)])
    for x in range(-17, -8):
        for yy in range(59, 63):
            for z in (-2, 4):
                W.set(x, yy, z, 'stone_bricks')
        W.set(x, 62, -1, 'brick_stairs[facing=north,half=top]')
        W.set(x, 62, 3, 'brick_stairs[facing=south,half=top]')
        for z in (0, 1, 2):
            W.set(x, 62, z, 'brick_slab[type=top]')
    for yy in range(59, 63):
        for z in range(-2, 5):
            W.set(-17, yy, z, 'stone_bricks')
            W.set(-9, yy, z, 'stone_bricks')
    for x in (-14, -13, -12, -11):
        for yy in (59, 60):
            barrel(W, x, yy, -1, 'south', [('honey_bottle', 4)]) if yy == 59 or x != -12 else None
    for x in (-13, -11):
        barrel(W, x, 59, 3, 'north', [('beetroot', 12)])
    W.set(-10, 59, 3, 'cobweb')
    W.set(-10, 59, 0, 'decorated_pot', {'id': 'minecraft:decorated_pot'})
    for yy in range(59, 63):
        W.set(-16, yy, 3, 'ladder[facing=east]')
    W.set(-16, 63, 3, 'spruce_trapdoor[facing=east,half=top,open=false]')
    W.set(-13, 62, 1, 'bricks')
    W.set(-13, 61, 1, 'lantern[hanging=true]')
    # etage 1 : cuisine et salle commune
    y = 68
    flight(W, -9, y, 4, 4, 'spruce')
    for x in (-12, -11, -10):
        W.set(x, y, 3, 'spruce_fence')
    hearth(W, (-13, -12), y, -1, 1, 71)
    W.set(-15, y, -1, 'smoker[facing=south,lit=false]')
    W.set(-16, y, -1, 'crafting_table')
    W.set(-17, y, -1, 'water_cauldron[level=3]')
    shelf(W, -15, y + 2, -1, 'south', ['bread', 'cooked_mutton', 'apple'])
    shelf(W, -16, y + 2, -1, 'south', ['bowl', 'egg', 'carrot'])
    for z in (0, 2):
        barrel(W, -17, y, z, 'east', [('wheat', 12)])
    W.set(-17, y, 1, 'composter') if False else None
    table(W, -9, -7, y, 1, 'spruce')
    W.set(-8, y + 1, 1, 'candle[candles=3,lit=true]')
    W.set(-9, y + 1, 1, 'decorated_pot', {'id': 'minecraft:decorated_pot'})
    W.set(-7, y + 1, 1, 'cake[bites=2]')
    for x in (-9, -8, -7):
        W.set(x, y, 0, 'spruce_stairs[facing=north]')
        W.set(x, y, 2, 'spruce_stairs[facing=south]')
    chest(W, -7, y, -1, 'south', ['bowl', 'bucket'])
    lant(W, -8, y + 2, -0)
    lant(W, -15, y + 2, 1)
    banner(W, -10, y + 2, -1, 'south', 'yellow', [('red', 'stripe_center'), ('red', 'border')])
    joists(W, -17, -5, 71, -1, 5, 2)
    # etage 2 : dortoir des voyageurs
    y = 72
    flight(W, -9, y, 4, 4, 'spruce')
    for x in (-12, -11, -10):
        W.set(x, y, 3, 'spruce_fence')
    W.fill(-13, y, -2, -12, 77, -2, 'bricks')
    for x, c in ((-7, 'green'), (-10, 'green'), (-13, 'gray'), (-16, 'gray')):
        bed(W, x, 0, y, 'north', c)
        chest(W, x + 1, y, -1, 'south', ['bread']) if x != -13 else barrel(W, x + 1, y, -1, 'up')
        W.fill(x - 1, y, -1, x - 1, y + 1, 0, 'spruce_trapdoor[facing=west,open=true]') if False else None
        for yy in (y, y + 1):
            if x != -7:
                W.set(x + 2, yy, -1, 'spruce_planks')
                W.set(x + 2, yy, 0, 'spruce_fence' if yy > y else 'spruce_planks')
    W.set(-17, y, 2, 'dark_oak_slab[type=top]')
    W.set(-17, y + 1, 2, 'candle[candles=1,lit=true]') if False else None
    lant(W, -9, y + 2, 2)
    lant(W, -15, y + 2, 2)
    joists(W, -17, -5, 75, -1, 5, 2)
    y = 76
    for x, z in ((-6, -1), (-6, 0), (-7, -1), (-6, 4), (-15, -1), (-16, -1), (-16, 0)):
        W.set(x, y, z, 'hay_block')
    for x in (-9, -10):
        barrel(W, x, y, -1, 'up', [('wheat_seeds', 32)])
    W.set(-10, y, 0, 'cobweb')
    W.set(-8, y + 2, 1, 'lantern[hanging=true]')
    for x in (-9, -10, -11, -12):
        W.set(x, y, 3, 'spruce_fence')


# Lamarque : apothicaire-epicier
def epicier(W):
    y = 64
    for z in (-7, -6, -5):
        W.set(6, y, z, 'stripped_dark_oak_log[axis=z]')
    W.set(6, y + 1, -7, 'candle[candles=2,lit=true]')
    W.set(6, y + 1, -6, 'cake')
    W.set(6, y + 1, -5, 'brewing_stand[has_bottle_0=true,has_bottle_1=true]',
        {'id': 'minecraft:brewing_stand'})
    for z, a, b in ((-7, ['honey_bottle', 'sugar', 'cocoa_beans'], ['glass_bottle', 'honeycomb', 'sugar']),
        (-6, ['cookie', 'pumpkin_pie', 'sweet_berries'], ['glass_bottle',
        'nether_wart' if False else 'dandelion', 'glass_bottle']), (-5,
        ['glow_berries', 'cookie', 'honey_bottle'], ['brown_mushroom', 'poppy', 'glass_bottle'])):
        shelf(W, 8, y + 1, z, 'west', a, 'dark_oak')
        shelf(W, 8, y + 2, z, 'west', b, 'dark_oak')
        barrel(W, 8, y, z, 'west', [('sugar', 16)])
    # devanture : sacs d'epices et patisseries
    for z, c in ((-7, 'orange_concrete_powder'), (-6, 'yellow_concrete_powder'),
        (-5, 'red_concrete_powder')):
        barrel(W, 4, y, z, 'up', [('sugar', 8)])
        heap(W, 4, y, z, c)
    barrel(W, 4, y, -3, 'up', [('cocoa_beans', 16)])
    heap(W, 4, y, -3, 'brown_concrete_powder')
    W.set(4, y, -2, 'decorated_pot', {'id': 'minecraft:decorated_pot'})
    for z in (-3, -2):
        W.set(7, y, z, 'dark_oak_slab[type=top]')
    W.set(7, y + 1, -2, 'candle[candles=1,lit=true]') if False else W.set(7, y, -2,
        'dark_oak_slab[type=top]')
    W.set(7, y + 1, -2, 'potted_poppy')
    W.set(7, y, -3, 'air')
    lant(W, 6, y + 2, -4)
    # arriere-boutique : officine
    for x in (11, 12):
        shelf(W, x, y + 2, -4, 'south', ['glass_bottle', 'fermented_spider_eye' if False else 'sugar',
            'glass_bottle'], 'dark_oak')
    W.set(11, y, -4, 'crafting_table')
    W.set(12, y, -4, 'water_cauldron[level=2]')
    W.set(16, y, -4, 'furnace[facing=west,lit=true]')
    W.set(16, y + 1, -4, 'bricks')
    W.set(16, y + 2, -4, 'bricks')
    W.set(16, y, -3, 'cauldron')
    W.set(14, y, -4, 'brewing_stand[has_bottle_2=true]',
        {'id': 'minecraft:brewing_stand'}) if False else barrel(W, 14, y, -4, 'up')
    flight(W, 10, y, 4, -2, 'spruce', step=1)
    W.set(12, y, -2, 'spruce_planks')
    W.set(12, y + 1, -2, 'spruce_planks')
    W.set(13, y, -2, 'spruce_planks')
    W.set(13, y + 1, -2, 'spruce_planks')
    W.set(13, y + 2, -2, 'spruce_planks')
    W.set(11, y, -2, 'spruce_planks')
    barrel(W, 14, y, -2, 'up', [('honeycomb', 6)])
    barrel(W, 15, y, -2, 'up', [('sugar_cane', 9)])
    lant(W, 14, y + 2, -3)
    joists(W, 9, 17, 67, -4, -1, 2)
    joists(W, 4, 9, 67, -7, -1, 1.7)
    # cour : puits
    W.fill(12, 63, -8, 14, 63, -6, 'cobblestone')
    W.set(13, 63, -7, 'water')
    for x in (12, 13, 14):
        for z in (-8, -7, -6):
            if (x, z) != (13, -7):
                W.set(x, 64, z, 'cobblestone_wall')
    for x in (12, 14):
        W.set(x, 65, -7, 'spruce_fence')
        W.set(x, 66, -7, 'spruce_fence')
    for x in (12, 13, 14):
        W.set(x, 67, -7, 'spruce_slab')
    W.set(13, 66, -7, 'iron_chain[axis=y]')
    W.set(16, 64, -8, 'hay_block')
    W.set(10, 64, -8, 'composter[level=4]')
    # etage 1 : salle derriere la loggia
    y = 68
    W.set(3, y, -3, 'air')
    W.set(4, y, -5, 'spruce_stairs[facing=north]') if False else None
    W.set(4, y, -5, 'spruce_fence')
    W.set(4, y + 1, -5, 'light_gray_carpet') if False else None
    tavtable(W, 4, y, -5, 'potted_oxeye_daisy')
    W.set(4, y, -4, 'spruce_stairs[facing=south]')
    # cheminee contre le mur nord
    for x in (6, 8):
        W.set(x, y, -7, 'bricks')
        W.set(x, y + 1, -7, 'bricks')
    W.set(7, y, -7, 'campfire[facing=south,lit=true]')
    W.fill(6, y + 2, -7, 8, y + 2, -7, 'bricks')
    W.set(7, y - 1, -7, 'bricks')
    W.set(7, y - 1, -6, 'bricks')
    beam(W, (6, y + 2.05, -6.0), (9, y + 2.05, -6.0), 0.22, 0.2, '+z', TB)
    W.set(7, y, -4, 'dark_oak_slab[type=top]')
    W.set(7, y, -3, 'dark_oak_slab[type=top]')
    W.set(7, y + 1, -4, 'candle[candles=3,lit=true]')
    W.set(7, y + 1, -3, 'flower_pot')
    W.set(8, y, -4, 'dark_oak_stairs[facing=east]')
    W.set(8, y, -3, 'dark_oak_stairs[facing=east]')
    lant(W, 7, y + 2, -4)
    W.set(16, y, -4, 'bookshelf')
    W.set(16, y + 1, -4, 'bookshelf')
    W.set(16, y, -2, 'lectern[facing=west]')
    W.set(14, y, -4, 'dark_oak_planks') if False else chest(W, 14, y, -4, 'south',
        ['book', 'paper', 'feather'])
    W.set(13, y, -4, 'cartography_table')
    W.set(11, y, -4, 'dark_oak_stairs[facing=north]')
    lant(W, 14, y + 2, -3)
    flight(W, 10, y, 4, -2, 'spruce', step=1)
    banner(W, 6, y + 2, -2, 'north', 'red', OCC)
    banner(W, 8, y + 2, -2, 'north', 'red', OCC)
    joists(W, 9, 17, 71, -4, -1, 2)
    # etage 2 : chambre et petit scriptorium
    y = 72
    bed(W, 7, -6, y, 'north', 'blue')
    bed(W, 6, -6, y, 'north', 'blue')
    chest(W, 8, y, -7, 'south', ['book', ('gold_nugget', 5)])
    W.set(5, y, -7, 'dark_oak_slab[type=top]')
    W.set(5, y + 1, -7, 'candle[candles=2,lit=true]')
    W.set(4, y, -5, 'dark_oak_stairs[facing=west]')
    W.set(4, y, -4, 'dark_oak_stairs[facing=west]')
    for x in (6, 7):
        for z in (-4, -3):
            W.set(x, y, z, 'blue_carpet')
    lant(W, 6, y + 2, -3)
    W.set(8, y, -2, 'cauldron')
    W.set(16, y, -4, 'lectern[facing=west]')
    W.set(14, y, -4, 'bookshelf')
    W.set(14, y + 1, -4, 'bookshelf')
    W.set(13, y, -4, 'dark_oak_slab[type=top]')
    W.set(13, y + 1, -4, 'candle[candles=2,lit=true]')
    lant(W, 15, y + 2, -3)
    flight(W, 10, y, 4, -2, 'spruce', step=1)
    # bibliotheque des chanoines, au-dessus du passage
    W.set(15, y, -2, 'spruce_stairs[facing=south]')
    W.fill(15, y + 1, -1, 15, y + 2, -1, 'air')
    W.set(15, y, -1, 'spruce_planks')
    for x in range(9, 17):
        if x != 15:
            W.set(x, 73, 0, 'bookshelf')
            W.set(x, 74, 0, 'bookshelf')
    W.set(9, 73, 2, 'dark_oak_stairs[facing=west]')
    W.set(10, 73, 2, 'lectern[facing=west]')
    chest(W, 16, 73, 3, 'north', ['book', 'paper'])
    W.set(12, 73, 3, 'dark_oak_slab[type=top]')
    W.set(13, 73, 3, 'dark_oak_slab[type=top]')
    W.set(12, 74, 3, 'candle[candles=3,lit=true]')
    lant(W, 12, 76, 1)
    # combles : sechoir a simples
    y = 76
    for x in range(7, 16, 2):
        W.set(x, y + 1, -4 if x > 9 else -6, 'spruce_fence') if False else None
    for x, z, c in ((7, -7, 'hay_block'), (8, -7, 'hay_block'), (16, -4, 'barrel[facing=up]'),
        (15, -4, 'composter[level=5]'), (8, -2, 'potted_fern'), (5, -7, 'potted_allium'),
        (6, -7, 'potted_azure_bluet')):
        W.set(x, y, z, c)
    W.set(16, 77, -4, 'lantern')
    W.set(8, 77, -7, 'lantern')
    for x in (10, 11, 12, 13):
        W.set(x, y, -3, 'spruce_fence')


# liaison drapier <-> taverne (la boutique actuelle occupe les deux maisons)
def liaison(W):
    W.set(-16, 64, -2, 'air')
    W.set(-8, 64, -2, 'spruce_door[facing=south,half=lower,hinge=left]')
    W.set(-8, 65, -2, 'spruce_door[facing=south,half=upper,hinge=left]')
    W.set(-16, 64, -2, 'packed_mud')
    W.set(-8, 64, -1, 'air')
    # pans de bois des murs interieurs mitoyens
    for y0, y1 in ((64, 67), (68, 71), (72, 75)):
        for i in range(6):
            x = -17 + i * 2.15
            if y0 == 64 and -8.6 < x < -6.6:
                x = -6.3
            beam(W, (x, y0, -2.0), (x, y1, -2.0), 0.18, 0.05, '-z', TU, maxl=4, view=1)


def all(W):
    drapier(W)
    taverne(W)
    epicier(W)
    liaison(W)
