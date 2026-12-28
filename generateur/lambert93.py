"""Projection Lambert 93 (EPSG:2154), écrite à la main pour ne dépendre d'aucune bibliothèque de cartographie."""
import math, numpy as np


def l93(lat, lon):
    a = 6378137.0
    f = 1 / 298.257222101
    e = math.sqrt(2 * f - f * f)
    p0 = math.radians(46.5)
    l0 = math.radians(3)
    p1 = math.radians(44)
    p2 = math.radians(49)
    m = lambda p: math.cos(p) / math.sqrt(1 - (e * math.sin(p)) ** 2)
    t = lambda p: math.tan(math.pi / 4 - p / 2) / ((1 - e * math.sin(p)) / (1 + e * math.sin(p))) ** (e / 2)
    n = (math.log(m(p1)) - math.log(m(p2))) / (math.log(t(p1)) - math.log(t(p2)))
    F = m(p1) / (n * t(p1) ** n)
    r = lambda p: a * F * t(p) ** n
    th = n * (math.radians(lon) - l0)
    R = r(math.radians(lat))
    R0 = r(p0)
    # grid convergence (grid north vs true north)
    conv = math.degrees(th)
    return (700000 + R * math.sin(th), 6600000 + R0 - R * math.cos(th), conv)
