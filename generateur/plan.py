"""Plan directeur : relief, enceinte, portes, faubourgs, rivière."""
import sys
import numpy as np, json, math, random
from PIL import Image, ImageDraw, ImageFilter
from repere import xz, en
from core import SP, X0, Z0, NX, NZ
G = SP + '/geo/'
rnd = random.Random(1343)


# repere local : tableaux [z-Z0, x-X0]
def ras_all(f):
    a = np.fromfile(f, '<f4').reshape(1200, 1000)
    X, Z = np.meshgrid(np.arange(NX) + X0, np.arange(NZ) + Z0)
    E, N = en(X.ravel(), Z.ravel())
    c = np.clip(E - 630740 - 0.5, 0, 998.99)
    r = np.clip(6315460 - N - 0.5, 0, 1198.99)
    i = r.astype(int)
    j = c.astype(int)
    u = r - i
    v = c - j
    return (a[i, j] * (1 - u) * (1 - v) + a[i + 1, j] * u * (1 - v) + a[i, j + 1] * (1 - u) * v + a[i + 1,
        j + 1] * u * v).reshape(NZ, NX)


def blur(a, r):
    k = np.exp(-np.arange(-3 * r, 3 * r + 1) ** 2 / (2 * r * r))
    k /= k.sum()
    p = np.pad(a, 3 * r, mode='edge')
    p = np.apply_along_axis(lambda q: np.convolve(q, k, 'valid'), 0, p)
    return np.apply_along_axis(lambda q: np.convolve(q, k, 'valid'), 1, p)


def poly(pts, val=1, arr=None, out=None):
    im = Image.new('I', (NX, NZ), 0) if arr is None else Image.fromarray(arr.astype('i4'), 'I')
    ImageDraw.Draw(im).polygon([(x - X0, z - Z0) for x, z in pts], fill=val,
        outline=val if out is None else out)
    return np.array(im)


def line(pts, w):
    """distance et abscisse le long d'une polyligne -> (s,t signe : + a droite)"""
    X, Z = np.meshgrid(np.arange(NX) + X0 + 0.0, np.arange(NZ) + Z0 + 0.0)
    best = np.full((NZ, NX), 1000000000.0)
    S = np.zeros((NZ, NX))
    T = np.zeros((NZ, NX))
    s0 = 0
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, bz - az)
        ux, uz = ((bx - ax) / L, (bz - az) / L)
        x0, x1, z0, z1 = [int(v) for v in (min(ax, bx) - w - 2 - X0, max(ax, bx) + w + 3 - X0,
            min(az, bz) - w - 2 - Z0, max(az, bz) + w + 3 - Z0)]
        q = (slice(max(z0, 0), max(z1, 0)), slice(max(x0, 0), max(x1, 0)))
        p = (X[q] - ax) * ux + (Z[q] - az) * uz
        c = np.clip(p, 0, L)
        dx = X[q] - ax - c * ux
        dz = Z[q] - az - c * uz
        d = np.hypot(dx, dz)
        sg = np.sign(ux * (Z[q] - az) - uz * (X[q] - ax))
        sg[sg == 0] = 1
        m = d < best[q]
        best[q] = np.where(m, d, best[q])
        S[q] = np.where(m, s0 + c, S[q])
        T[q] = np.where(m, sg * d, T[q])
        s0 += L
    T[best > w] = 1000000000.0
    return (S, T, s0)


def feats(f):
    for q in json.load(open(G + f))['features']:
        g = q['geometry']
        if not g:
            continue
        t = g['type']
        c = g['coordinates']
        for p in c if t == 'MultiPolygon' else [c] if t == 'Polygon' else []:
            r = p[0]
            x, z = xz([a[0] for a in r], [a[1] for a in r])
            yield (q['properties'], list(zip(x, z)))


mnt = ras_all(G + 'MNT.bil')
ix = lambda x: x - X0
iz = lambda z: z - Z0
# enceinte (sens horaire depuis la porte du Tarn : est, sud, ouest)
WALL_E = [(556, 428), (590, 416), (622, 398), (652, 378), (690, 360), (722, 346), (729, 395), (738, 470),
    (748, 540), (757, 597), (766, 655), (772, 718), (773, 765), (770, 812), (772, 870), (768, 925),
    (757, 955), (735, 969), (690, 972), (625, 971), (590, 956), (560, 940), (532, 936), (490, 920),
    (440, 903), (400, 888), (366, 862), (343, 832), (333, 790), (321, 742), (311, 706), (303, 690),
    (302, 664), (302, 622), (304, 590), (318, 581), (336, 566)]
WALL_N = [(452, 512), (470, 489), (500, 466), (530, 441), (556, 428)]
GATES = {'Porte du Tarn': (556, 428), 'Porte de Ronel': (757, 597), 'Porte du Vigan': (770, 812),
    'Porte Neuve': (757, 955), 'Porte de Verdusse': (532, 936), 'Porte de la Trébalhe': (311, 707)}
TOWN = WALL_E + [(336, 512), (400, 506), (452, 512)] + WALL_N[1:]
CV = [(296, 618), (262, 612), (225, 632), (180, 640), (140, 656), (100, 668), (70, 690), (62, 715),
    (82, 738), (130, 742), (175, 738), (215, 748), (250, 740), (290, 716), (296, 700)]
BDP = [(330, 196), (420, 206), (470, 150), (560, 160), (600, 120), (640, 150), (700, 170), (690, 196),
    (600, 214), (540, 246), (500, 276), (470, 300), (400, 316), (330, 350), (300, 350), (300, 240)]
town = poly(TOWN) > 0
castel = poly(CV) > 0
bout = poly(BDP) > 0
river = np.zeros((NZ, NX), 'i4')
for _, p in feats('eau_0.json'):
    river = poly(p, 1, river)
river = (river > 0) | (mnt < 138.6)
river[iz(560):, ix(350):] = False
S = mnt - 74.0
Sb = blur(S, 2)
# ravin du Bondidou
RAV = [(372, 935), (330, 872), (285, 815), (235, 775), (170, 762), (100, 752), (40, 735), (-20, 722),
    (-48, 716)]
rs, rt, rL = line(RAV, 34)
drop = np.clip(1 - np.abs(rt) / 26, 0, 1) ** 1.3
depth = 2 + 8 * np.clip(rs / 120, 0, 1)
Sb = np.where(np.abs(rt) < 100000000.0, Sb - drop * depth * ~town * ~castel, Sb)
# fosse
ws, wt, wL = line(WALL_E, 22)
# exterieur : a gauche du sens horaire
MOAT = (wt < -3.5) & (wt > -15.5) & ~town
sg = np.median(wt[(np.abs(wt) < 8) & town])
E_ = json.dumps({'signe_interieur': float(sg)})
if __name__ == '__main__':
    print(E_, wL, river.sum())
