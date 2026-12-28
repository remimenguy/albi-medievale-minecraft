"""Repère de la carte : passage des coordonnées Lambert 93 aux blocs (x vers l'est, z vers le sud), 1 bloc = 1 m."""
import numpy as np
from lambert93 import l93
LON0, LON1, LAT0, LAT1 = (2.138, 2.149329, 43.924388, 43.934402)
A = np.array([l93(la, lo)[:2] for la, lo in ((LAT1, LON0), (LAT1, LON1), (LAT0, LON0))])
# affine E,N -> x,z
M = np.array([[*(A[1] - A[0]) / 907], [*(A[2] - A[0]) / 1113]]).T
Mi = np.linalg.inv(M)


def xz(E, N):
    p = np.stack([np.asarray(E) - A[0, 0], np.asarray(N) - A[0, 1]])
    r = np.tensordot(Mi, p, 1)
    return (r[0], r[1])


def en(x, z):
    p = np.tensordot(M, np.stack([np.asarray(x, float), np.asarray(z, float)]), 1)
    return (p[0] + A[0, 0], p[1] + A[0, 1])
