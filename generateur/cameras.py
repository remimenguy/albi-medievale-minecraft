"""Points de vue choisis automatiquement dans les rues dégagées."""
from ville_sauvee import *


def rues_(D, box, n, seed, larg=(3, 7), pr='s_'):
    """points de vue au milieu de rues longues et degagees"""
    import random as R
    r = R.Random(seed)
    T, p = (D['T'], D['pav'])
    out = []
    for _ in range(60000):
        if len(out) >= n:
            break
        x, z = (r.randint(box[0], box[2]), r.randint(box[1], box[3]))
        if not p[z - Z0, x - X0] or any((math.hypot(x - a, z - b) < 45 for a, b, _, _ in out)):
            continue
        best = (0, 0)
        for az in range(0, 360, 15):
            u, v = (math.sin(math.radians(az)), -math.cos(math.radians(az)))
            k = 0
            while k < 70 and 0 <= int(z + v * k) - Z0 < NZ and (0 <= int(x
                + u * k) - X0 < NX) and p[int(round(z + v * k)) - Z0, int(round(x + u * k)) - X0]:
                k += 1
            best = max(best, (k, az))
        w = min((sum((1 for k in range(12) if p[int(round(z
            + math.cos(math.radians(best[1] + 90 * sg)) * -k)) - Z0,
            int(round(x + math.sin(math.radians(best[1] + 90 * sg)) * k)) - X0])) for sg in (-1, 1)))
        if best[0] >= 26 and w >= 2:
            out.append((x, z, best[1], best[0]))
    return {f'{pr}{i}': (x + 0.5, int(T[z - Z0, x - X0]) + 3.3, z + 0.5, az, 3, 78, 1300, 1000) for i, (x,
        z, az, k) in enumerate(out)}
