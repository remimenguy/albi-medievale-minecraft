"""Étape 3 : écrit le monde Minecraft complet (ville + couronne)."""
# ecrit le monde complet a partir de la ville construite
import sys, time, os, shutil, json, pickle
from base_ville import *
import nbt as mc
from nbt import *
from ville_sauvee import charge
NAME = 'Albi médiévale'
root = SP + '/monde/' + NAME
# dossier de travail
if os.path.isdir(SP + '/monde'):
    shutil.rmtree(SP + '/monde')
os.makedirs(root)
from core import ecrire
W, D, sites = charge()
log('charge')
parts = [pickle.load(open(f'{SP}/couronne/{k}.pkl', 'rb')) for k in 'NSOE'] + [W.save()]
ecrire(root, parts)
log('regions', sum((len(p[0]) for p in parts)), 'chunks')
sp = (492, 96, 744)
now = Lo(int(time.time() * 1000))
b = lambda v: By(1 if v else 0)
gz(root + '/level.dat', {'Data': {'difficulty_settings': {'difficulty': 'peaceful', 'hardcore': b(0),
    'locked': b(0)}, 'Time': Lo(0), 'version_history': [5141], 'GameType': 1, 'ServerBrands': ['vanilla'],
    'version': 19133, 'LastPlayed': now, 'spawn': {'pos': IA(list(sp)), 'pitch': -8.0, 'yaw': 180.0,
    'dimension': 'minecraft:overworld'}, 'Version': {'Snapshot': b(0), 'Series': 'main', 'Id': 5141,
    'Name': '26.4.1'}, 'LevelName': 'Albi médiévale', 'initialized': b(1), 'WasModded': b(0),
    'DataVersion': 5141, 'allowCommands': b(1), 'DataPacks': {'Enabled': ['vanilla'],
    'Disabled': ['minecart_improvements', 'redstone_experiments', 'trade_rebalance']}}})
os.makedirs(root + '/data/minecraft', exist_ok=True)
D_ = lambda n, d: gz(f'{root}/data/minecraft/{n}.dat', {'data': d, 'DataVersion': 5141})
D_('world_gen_settings', {'bonus_chest': b(0), 'seed': Lo(81000), 'generate_structures': b(0),
    'dimensions': {'minecraft:overworld': {'type': 'minecraft:overworld',
    'generator': {'type': 'minecraft:flat', 'settings': {'features': b(0), 'lakes': b(0),
    'biome': 'minecraft:plains', 'structure_overrides': [],
    'layers': [{'block': 'minecraft:bedrock', 'height': 1}, {'block': 'minecraft:stone', 'height': 124},
    {'block': 'minecraft:dirt', 'height': 3}, {'block': 'minecraft:grass_block', 'height': 1}]}}},
    'minecraft:the_nether': {'type': 'minecraft:the_nether', 'generator': {'type': 'minecraft:noise',
    'settings': 'minecraft:nether', 'biome_source': {'type': 'minecraft:multi_noise',
    'preset': 'minecraft:nether'}}}, 'minecraft:the_end': {'type': 'minecraft:the_end',
    'generator': {'type': 'minecraft:noise', 'settings': 'minecraft:end',
    'biome_source': {'type': 'minecraft:the_end'}}}}})
D_('game_rules', {'minecraft:spawn_mobs': b(0), 'minecraft:spawn_monsters': b(0),
    'minecraft:spawn_phantoms': b(0), 'minecraft:spawn_patrols': b(0),
    'minecraft:spawn_wandering_traders': b(0), 'minecraft:raids': b(0), 'minecraft:advance_weather': b(0),
    'minecraft:mob_griefing': b(0), 'minecraft:fire_spread_radius_around_player': 0,
    'minecraft:respawn_radius': 0, 'minecraft:random_tick_speed': 0, 'minecraft:advance_time': b(1)})
D_('weather', {'rain_time': 0, 'raining': b(0), 'thundering': b(0), 'thunder_time': 0,
    'clear_weather_time': 0})
D_('world_clocks', {'minecraft:overworld': {'total_ticks': Lo(3000)},
    'minecraft:the_end': {'total_ticks': Lo(3000)}})
# attendu pour le controle
W.a.astype('<u2').tofile(SP + '/monde/a.bin')
open(SP + '/monde/pal.txt', 'w').write('\n'.join(
    (f"{n}[{','.join((k + '=' + v for k, v in sorted(p.items())))}]" for n, p in W.pal)))
lab = D['lab'].astype('<i4')
lab.tofile(SP + '/monde/lab.bin')
D['T'].astype('<i4').tofile(SP + '/monde/T.bin')
json.dump({'spawn': sp, 'sites': sites, 'ent': len(W.E), 'be': len(W.BE)}, open(SP + '/monde/info.json',
    'w'), ensure_ascii=False)
open(SP + '/monde/sites.txt', 'w').write('\n'.join((f'{x} {y} {z} {n}' for n, x, y, z in sites)))
log('monde', len(W.pal), 'etats', len(W.E), 'entites', len(W.BE), 'blocs-entites')
