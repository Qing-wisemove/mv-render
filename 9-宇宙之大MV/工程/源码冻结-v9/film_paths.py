"""Motions that the lettering shares with the picture."""
import math
from scipy.interpolate import PchipInterpolator as Pc
def ss(a, b, x): x = min(max((x - a) / (b - a), 0.), 1.); return x * x * (3 - 2 * x)
_z = Pc([91.75, 92.6, 93.8, 94.8, 96.0], [1., .64, .34, .14, .02])
def print_(t): return (float(_z(min(max(t, 91.75), 96.0))), .62 * ss(91.8, 95, t))
LG = Pc([69, 72.4, 74.3, 75.5, 77.1, 79.0, 80.8, 82.6, 84.8, 86.2, 88.4], [3.06, 3.12, 3.22, 3.62, 4.75, 5.95, 6.58, 6.83, 6.84, 6.66, 6.37])
def ring(t):
    r = 1010. * min(max((t - 68.05) / 6.3, 0.), 1.25) ** 1.05; return r / 10 ** float(LG(min(max(t, 69), 88.4))) if t < 74.6 else 9.
flake = lambda t: (0., 0.)                                                 # replaced by the film with the real place of the crystal
horizon = lambda t: None                                                   # (roll, height of the horizon, strength), set by the film
