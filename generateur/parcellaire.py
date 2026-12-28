"""Du cadastre actuel à la ville médiévale : rues, lots, venelles, chemins de ronde, cours."""
from plan import *
from collections import deque, defaultdict
import collections
M = 3
CW, CH = (NX // M, NZ // M)


def cs(a):
    return a[1::M, 1::M][:CH, :CW]


cx = lambda x: (x - X0) // M
cz = lambda z: (z - Z0) // M


def up(c):
    return np.kron(c, np.ones((M, M), c.dtype))


def pad(a):
    r = np.zeros((NZ, NX), a.dtype)
    r[:a.shape[0], :a.shape[1]] = a
    return r


def rect(x0, z0, x1, z1):
    m = np.zeros((NZ, NX), bool)
    m[iz(z0):iz(z1) + 1, ix(x0):ix(x1) + 1] = True
    return m


# emprises des monuments (reservees)
MON = {'cathedrale': rect(303, 617, 426, 692),
    'berbie': poly([(334, 509), (337, 512), (400, 506), (430, 505), (452, 512), (460, 528), (445, 560),
    (440, 598), (424, 598), (384, 586), (368, 585), (334, 580), (334, 562)]) > 0, 'salvi': rect(498, 684,
    562, 714) | rect(512, 714, 562, 753), 'paste': rect(474, 715, 511, 751),
    'carmes': rect(585, 861, 640, 943), 'julien': rect(504, 601, 527, 622), 'affric': rect(598, 488, 622,
    512), 'halle': rect(531, 582, 575, 617), 'jacobins': None}
MON = {k: v for k, v in MON.items() if v is not None}
mon = np.zeros((NZ, NX), bool)
for v in MON.values():
    mon |= v
inT = town & (wt > 5.0) | town & (np.abs(wt) > 100000000.0)
# bande libre derriere le rempart : chemin de ronde bas
wn, wnt, _ = line(WALL_N, 14)
inT &= ~(np.abs(wnt) < 4.5)
rondeT = town & ~inT
# parcelles
par = np.zeros((NZ, NX), 'i4')
area = {}
P = [(p, r) for p, r in feats('par_0.json')]


def ar(r):
    return abs(sum((a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1])))) / 2


for i, (p, r) in enumerate(sorted(P, key=lambda q: -ar(q[1])), 1):
    par = poly(r, i, par)
    area[i] = ar(r)
bat = np.zeros((NZ, NX), 'i4')
haut = {}
for i, (p, r) in enumerate(feats('bat_0.json'), 1):
    bat = poly(r, i, bat)
    haut[i] = p.get('hauteur') or 7
cp = cs(par).copy()
cb = cs(bat)
zoneH = cs(inT | castel | bout) & ~cs(mon) & ~cs(river)
street = zoneH & (cp == 0)
# grandes parcelles modernes -> a relotir
sizes = collections.Counter(cp[zoneH].ravel().tolist())
big = {k for k, n in sizes.items() if k and n > 26}
relot = zoneH & np.isin(cp, list(big))
small = {k for k, n in sizes.items() if k and n < 4}
relot |= zoneH & np.isin(cp, list(small))
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def comps(m):
    lab = np.zeros(m.shape, int)
    n = 0
    out = []
    for a, b in zip(*np.nonzero(m)):
        if lab[a, b]:
            continue
        n += 1
        q = [(a, b)]
        lab[a, b] = n
        for u, v in q:
            for da, db in N4:
                c = (u + da, v + db)
                if 0 <= c[0] < m.shape[0] and 0 <= c[1] < m.shape[1] and m[c] and (not lab[c]):
                    lab[c] = n
                    q.append(c)
        out.append(q)
    return (lab, out)


def dist(src, ok, mx=99):
    d = np.full(src.shape, mx)
    q = deque()
    for c in zip(*np.nonzero(src)):
        d[c] = 0
        q.append(c)
    while q:
        u, v = q.popleft()
        for da, db in N4:
            c = (u + da, v + db)
            if 0 <= c[0] < d.shape[0] and 0 <= c[1] < d.shape[1] and ok[c] and (d[c] > d[u, v] + 1):
                d[c] = d[u, v] + 1
                q.append(c)
    return d


# le chemin de ronde bas sert de rue
ronde = cs(rondeT) & ~cs(mon) & ~zoneH


def alleys(reg):
    """perce des ruelles jusqu'a ce que tout soit a moins de 6 modules (18 m) d'une rue"""
    _, co = comps(reg)
    for c in co:
        if len(c) < 40:
            continue
        for _k in range(6):
            m = np.zeros(reg.shape, bool)
            for u in c:
                m[u] = reg[u]
            d = dist(street | ronde, m)
            far = [(d[u], u) for u in c if m[u]]
            if not far:
                break
            dm = max((f[0] for f in far))
            if dm <= 8:
                break
            zs = [u[0] for _, u in far if _ > 8]
            xs = [u[1] for _, u in far if _ > 8]
            u = (int(np.median(zs)), int(np.median(xs)))
            H = max(zs) - min(zs)
            Wd = max(xs) - min(xs)
            # ruelle perpendiculaire au plus grand cote et une dans l'autre sens
            hor = Wd < H
            for sgn in (1, -1):
                a, b = u
                k = 0
                while 0 <= a < reg.shape[0] and 0 <= b < reg.shape[1] and m[a, b]:
                    street[a, b] = True
                    reg[a, b] = False
                    k += 1
                    if k % 7 == 0 and k > 3:
                        j = rnd.choice((-1, 1))
                        p = (a + j, b) if hor else (a, b + j)
                        if m[p]:
                            street[p] = True
                            reg[p] = False
                            a, b = p
                    if hor:
                        b += sgn
                    else:
                        a += sgn


alleys(relot)


def relier():
    for _ in range(900):
        lb, co = comps(street | ronde)
        co.sort(key=len)
        done = True
        for c in co[:-1]:
            if len(c) > 400:
                continue
            done = False
            if len(c) < 7:
                for u in c:
                    street[u] = False
                    relot[u] = True
                break
            i = lb[c[0]]
            q = deque(c)
            pr = {u: None for u in c}
            hit = None
            while q and hit is None:
                u = q.popleft()
                for a, b in N4:
                    v = (u[0] + a, u[1] + b)
                    if v in pr or not (0 <= v[0] < CH and 0 <= v[1] < CW) or (not (zoneH[v] or ronde[v])):
                        continue
                    pr[v] = u
                    if lb[v] and lb[v] != i:
                        hit = v
                        break
                    q.append(v)
            if hit is None:
                for u in c:
                    street[u] = False
                    yard0.append(u)
                break
            u = pr[hit]
            while u is not None and lb[u] != i:
                street[u] = True
                relot[u] = False
                u = pr[u]
            break
        if done:
            break


yard0 = []
relier()
lots = {}
lab = np.zeros((CH, CW), int)
nl = 0
yard = np.zeros((CH, CW), bool)
open_ = street | ronde
for u in yard0:
    yard[u] = True
    relot[u] = False


def front(c):
    return [u for u in c if any((open_[u[0] + a, u[1] + b] for a, b in N4))]


def add(cells):
    global nl
    nl += 1
    for u in cells:
        lab[u] = nl
    lots[nl] = list(cells)


def lotir(reg, wmax=3, dep=4):
    _, co = comps(reg)
    for c in co:
        S0 = set(c)
        F = set(front(c))
        if not F:
            for u in c:
                yard[u] = True
            continue
        # decoupe du front en tronçons de 2-3 modules
        seen = set()
        own = {}
        k = 0
        for f in sorted(F):
            if f in seen:
                continue
            k += 1
            w = rnd.choice((2, 2, 3, 3, 3))
            g = [f]
            seen.add(f)
            for u in g:
                if len(g) >= w:
                    break
                for a in (-1, 0, 1):
                    for b in (-1, 0, 1):
                        v = (u[0] + a, u[1] + b)
                        if v in F and v not in seen and (len(g) < w):
                            seen.add(v)
                            g.append(v)
            for u in g:
                own[u] = k
        q = deque(own)
        dp = {u: 1 for u in own}
        while q:
            u = q.popleft()
            if dp[u] >= dep:
                continue
            for a, b in N4:
                v = (u[0] + a, u[1] + b)
                if v in S0 and v not in own:
                    own[v] = own[u]
                    dp[v] = dp[u] + 1
                    q.append(v)
        g = defaultdict(list)
        for u, k in own.items():
            g[k].append(u)
        for u in c:
            if u not in own:
                yard[u] = True
        ks = sorted(g, key=lambda k: len(g[k]))
        for k in ks:
            # trop petit : rattache a un voisin
            if len(g[k]) < 4:
                cnt = collections.Counter((own[u[0] + a, u[1] + b] for u in g[k] for a,
                    b in N4 if (u[0] + a, u[1] + b) in own and own[u[0] + a, u[1] + b] != k))
                if cnt:
                    t = cnt.most_common(1)[0][0]
                    for u in g[k]:
                        own[u] = t
                    g[t] += g[k]
                    g[k] = []
        for k in g:
            pj = 0.38 if g[k] and cs(bout)[g[k][0]] else 0.1
            if len(g[k]) >= 4 and rnd.random() < pj and (len(ks) > 3):
                for u in g[k]:
                    yard[u] = True
            elif len(g[k]) >= 4:
                add(g[k])
            else:
                for u in g[k]:
                    yard[u] = True


lotir(relot)
# vraies parcelles
for k in sorted(set(cp[zoneH & ~relot & ~street].tolist()) - {0}):
    m = zoneH & ~relot & ~street & (cp == k)
    _, co = comps(m)
    for c in co:
        F = front(c)
        if not F or len(c) < 4:
            if len(c) < 3:
                for u in c:
                    street[u] = False
                    yard[u] = True
            else:
                for u in c:
                    yard[u] = True
            continue
        d = dist(open_, m)
        keep = [u for u in c if d[u] <= 5]
        rest = [u for u in c if d[u] > 5]
        for u in rest:
            yard[u] = True
        if len(keep) > 18:
            mm = np.zeros((CH, CW), bool)
            for u in keep:
                mm[u] = True
            lotir(mm)
        elif len(keep) >= 4:
            add(keep)
        else:
            for u in keep:
                yard[u] = True
# connexion des rues : relie les morceaux isoles par la trame fine
_, co = comps(open_)
co.sort(key=len, reverse=True)
main = set(co[0])
print('lots', nl, 'rues', street.sum(), 'composantes', [len(c) for c in co[:12]], 'cours', yard.sum())
np.savez(SP + '/geo/plan.npz', street=street, ronde=ronde, lab=lab, yard=yard, Sb=Sb, river=river,
    town=town, castel=castel, bout=bout, mon=mon, ws=ws, wt=wt, wns=wn, wnt=wnt, rt=rt)


def prev(out):
    rgb = np.zeros((CH, CW, 3), 'u1') + np.array([120, 150, 90], 'u1')
    rgb[cs(river)] = (60, 110, 200)
    rgb[cs(MOAT)] = (90, 120, 60)
    rgb[yard] = (110, 170, 90)
    rgb[street] = (200, 190, 170)
    rgb[ronde] = (180, 170, 140)
    rgb[cs(mon)] = (230, 200, 60)
    r = np.random.RandomState(3).randint(90, 235, (nl + 1, 3))
    r[:, 0] = np.clip(r[:, 0] + 40, 0, 255)
    r[:, 1] //= 2
    r[:, 2] //= 2
    m = lab > 0
    rgb[m] = r[lab[m]]
    im = Image.fromarray(rgb).resize((CW * 5, CH * 5), 0)
    d = ImageDraw.Draw(im)
    f = 5 / 3
    for W in (WALL_E, WALL_N):
        d.line([((x - X0) * f, (z - Z0) * f) for x, z in W], fill=(255, 30, 30), width=4)
    for n, (x, z) in GATES.items():
        d.ellipse([(x - X0) * f - 6, (z - Z0) * f - 6, (x - X0) * f + 6, (z - Z0) * f + 6], fill=(255, 255,
            255))
    for x in range(0, 900, 100):
        d.text(((x - X0) * f, 2), str(x), fill=(0, 0, 0))
    for z in range(0, 1100, 100):
        d.text((2, (z - Z0) * f), str(z), fill=(0, 0, 0))
    im.save(out)
    return im


im = prev(SP + '/geo/lots.png')
f = 5 / 3
im.crop((int((280 - X0) * f), int((100 - Z0) * f), int((800 - X0) * f),
    int((1000 - Z0) * f))).save(SP + '/geo/lots_c.png')
