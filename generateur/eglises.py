"""Églises secondaires et halle ; pose des bâtiments de la rue Sainte-Cécile."""
from kit import *
import campagne as C, pickle
from plan import line, CV, BDP


def enceinte(W, s, pts, h, mur=True):
    """mur d'un bourg : ouvertures la ou passent rues et chemins"""
    P = pts + [pts[0]]
    ws, wt, L = line(P, 8)
    inn = s.castel if pts is CV else s.bout
    q = np.abs(wt) < 3
    sg = 1 if np.median(wt[q & inn]) > 0 else -1
    wt = np.where(np.abs(wt) < 100000000.0, wt * sg, 1000000000.0)
    voie = s.pav | s.road
    T = s.T
    pr = voie.copy()
    for _ in range(3):
        pr = pr | dec(pr, 1, 0) | dec(pr, -1, 0) | dec(pr, 0, 1) | dec(pr, 0, -1)
    n = int(L) + 3
    m = (wt > 0) & (wt < 4)
    lev = np.zeros(n)
    c = np.zeros(n)
    np.add.at(lev, ws[m].astype(int), T[m])
    np.add.at(c, ws[m].astype(int), 1)
    i = np.arange(n)
    lev = np.interp(i, i[c > 0], lev[c > 0] / c[c > 0])
    lev = np.convolve(np.pad(lev, 6, mode='edge'), np.ones(13) / 13, 'valid')
    for z, x in zip(*np.nonzero((np.abs(wt) <= 1.55) & (s.lab == 0) & ~s.lak & ~s.mon
        & ~(np.abs(s.wt) < 9))):
        wx, wz = (int(x) + X0, int(z) + Z0)
        t = wt[z, x]
        g = int(T[z, x])
        k = int(ws[z, x])
        v = voie[z, x]
        p = pr[z, x]
        if (wx, wz) in getattr(s, 'pont', {}):
            g, v = s.pont[wx, wz]
            p = True
        if not mur and (not p):
            continue
        H = int(round(lev[k])) + h + (3 if p else 0)
        for y in range(g + 1 if v else g - 2, max(H, g + 4) + 1):
            if v and y <= g + 5:
                W.set(wx, y, wz, 'air') if y > g + 1 or not W.nm(wx, y, wz).endswith('slab') else None
            else:
                W.set(wx, y, wz, BRQ if y > g + 1 else C.PIEB_)
        H = max(H, g + 4)
        if t < 0.1 or p:
            W.set(wx, H + 1, wz, BRQ)
            if k % 4 < 2:
                W.set(wx, H + 2, wz, BRQ)


def castel(W, s):
    """vieux chateau du Castelviel : donjon, chemise, porte"""
    x0, x1, z0, z1 = (68, 89, 688, 711)
    q = s.T[z0 - Z0:z1 - Z0 + 1, x0 - X0:x1 - X0 + 1]
    F = int(np.median(q))
    C.sol_plat(W, s, x0, z0, x1, z1, F, [('coarse_dirt', 3), ('gravel', 2), ('grass_block', 4)], 2)
    for x, z in perim(x0, z0, x1, z1):
        W.fill(x, min(g_(s, x, z), F) - 3, z, x, F + 6, z, BRQ)
    creneaux(W, perim(x0, z0, x1, z1), F + 7)
    W.fill(x1, F + 1, 699, x1, F + 4, 700, 'air')
    a, b, c, d = (71, 81, 691, 701)
    bloc(W, s, a, c, b, d, F + 20)
    for y, h, sol_, v in ((F + 1, 5, 'stone_bricks', None), (F + 7, 5, 'spruce_planks', None),
        (F + 13, 6, carreaux, 'ogive')):
        salle(W, a + 2, c + 2, b - 2, d - 2, y, h, sol_, v)
    porte(W, b, 696, (-1, 0), 2, F + 1)
    for y in range(F + 1, F + 22):
        W.set(a + 2, y, c + 3, 'ladder[facing=south]')
        W.set(a + 2, y, c + 2, BRQ)
    W.set(a + 2, F + 21, c + 3, 'air')
    for y in (F + 8, F + 15):
        for x, z, n in ((76, c, (0, 1)), (76, d, (0, -1)), (b, 696, (-1, 0))):
            baie(W, x, z, n, 2, y, 3, 1)
    creneaux(W, perim(a, c, b, d), F + 21)
    longue_table(W, 75, 78, 697, F + 7)
    cheminee(W, a + 1, 697, (1, 0), F + 7, 5) if False else None
    W.set(78, F + 13, 693, 'chest[facing=south]')
    W.set(77, F + 13, 693, 'red_bed[part=head,facing=north]')
    W.set(77, F + 13, 694, 'red_bed[part=foot,facing=north]')
    W.set(77, F + 1, 693, 'barrel[facing=up]')
    W.set(78, F + 1, 693, 'hay_block')
    for y in (F + 3, F + 9, F + 15):
        lum(W, 76, y, 696)
    C.puits(W, 85, 706, F)
    s.sites.append(('Vieux château du Castelviel', 80, F + 1, 699))


def coller(W, s):
    """les deux batiments de la rue Sainte-Cecile (premiere carte)"""
    B, BE, E = pickle.load(open(SP + '/ville/rue_sainte_cecile.pkl', 'rb'))
    dx, dy, dz = (493, 32, 737)
    ok = lambda x, z: -19 <= x <= 18 and -21 <= z <= 14
    W.fill(474, 96, 716, 511, 150, 751, 'air')
    for x in range(474, 512):
        for z in range(716, 752):
            W.fill(x, min(g_(s, x, z), 95) - 1, z, x, 95, z, 'stone')
    c = {}
    for (x, y, z), (n, p) in B.items():
        if ok(x, z):
            k = (n, tuple(sorted(p.items())))
            if k not in c:
                c[k] = (n, dict(p))
            W.set(x + dx, y + dy, z + dz, c[k])
    for (x, y, z), d in BE.items():
        if ok(x, z):
            W.BE[x + dx, y + dy, z + dz] = dict(d)
    k = 0
    for e in E:
        x, y, z = [float(v) for v in e['Pos']]
        if not ok(x, z):
            continue
        e = dict(e)
        e['Pos'] = type(e['Pos'])((type(e['Pos'][0])(v + o) for v, o in zip((x, y, z), (dx, dy, dz))))
        if '_g' in e:
            n, p, c_, sz, q = e['_g']
            e['_g'] = (n, p, (c_[0] + dx, c_[1] + dy, c_[2] + dz), sz, q)
        W.E.append(e)
        k += 1
    s.T[716 - Z0:752 - Z0, 474 - X0:512 - X0] = 95
    print('coller entites', k)


def build(W, s):
    s.sites = getattr(s, 'sites', [])
    md = lambda x0, z0, x1, z1: int(np.median(s.T[z0 - Z0:z1 - Z0 + 1, x0 - X0:x1 - X0 + 1]))
    F = md(504, 601, 527, 622)
    C.eglise(W, s, 506, 605, 526, 618, F, 'SAINT-JULIEN', 10)
    s.sites.append(('Église Saint-Julien', 514, F + 1, 611))
    F = md(598, 488, 622, 512)
    C.eglise(W, s, 600, 493, 621, 508, F, 'SAINT-AFFRIC', 10)
    s.sites.append(('Église Saint-Affric', 610, F + 1, 500))
    F = md(585, 861, 640, 943)
    C.couvent(W, s, 587, 863, 638, 918, F, 'COUVENT DES CARMES')
    s.sites.append(('Couvent des Carmes', 605, F + 1, 874))
    F = md(531, 582, 575, 617)
    C.halle(W, s, 531, 582, 575, 617, F)
    s.sites.append(('Halle et marché', 553, F + 1, 600))
    castel(W, s)
    enceinte(W, s, CV, 5)
    enceinte(W, s, BDP, 5, False)
