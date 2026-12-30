"""Shared geodesy. Local frame: metres east/north of ORIGIN in EPSG:2952 (NAD83(CSRS) MTM 10), z = metres above lake datum (75 m MSL)."""
import numpy as np
from pyproj import Transformer
ORIGIN_LL = (-79.3806, 43.6453)
LAKE_MSL = 75.0
BBOX = (-79.425, 43.62, -79.33, 43.70)  # detailed area: W, S, E, N
_T = Transformer.from_crs(4326, 2952, always_xy=True)
_I = Transformer.from_crs(2952, 4326, always_xy=True)
_M = Transformer.from_crs(3857, 2952, always_xy=True)
E0, N0 = _T.transform(*ORIGIN_LL)
def ll(lon, lat):
    x, y = _T.transform(lon, lat); return np.asarray(x) - E0, np.asarray(y) - N0
def inv(x, y): return _I.transform(np.asarray(x) + E0, np.asarray(y) + N0)
def merc(x, y):
    a, b = _M.transform(x, y); return np.asarray(a) - E0, np.asarray(b) - N0
class Terrain:
    def __init__(s, path):
        d = np.load(path); s.x0, s.y0, s.step, s.z = float(d['x0']), float(d['y0']), float(d['step']), d['z']
    def __call__(s, x, y):
        from scipy.ndimage import map_coordinates
        c = [(np.asarray(y, float) - s.y0) / s.step, (np.asarray(x, float) - s.x0) / s.step]
        return map_coordinates(s.z, [np.atleast_1d(q) for q in c], order=1, mode='nearest')
