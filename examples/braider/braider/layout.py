"""Pure kinematics, no CAD. World frame seen from above: A's centre at (-gap/2, 0), B's at (+gap/2, 0), P at the
origin. Time tau counts gear turns: A turns clockwise, B counter-clockwise, both at one turn per tau.

A carrier's place on the figure-8 is u in [0, 2): u in [0, 1) is one turn round A starting at P, u in [1, 2) one
turn round B. It turns with its gear the whole time (a notch holds it), so u advances one per turn of tau. Away
from P it rides at lobe_r; near P it moves out to cross_r along the notch, so it reaches P leaning cross_deg off
the gears' common tangent and the two paths through P make an X its foot goes straight through.
"""
from math import cos, pi, sin

import numpy as np

from braider.params import Params

A, B = "A", "B"


def validate(p: Params) -> None:
    if not 20 <= p.cross_deg <= 60:
        raise ValueError(f"cross_deg {p.cross_deg}: a foot only goes straight through an X between 20 and 60 degrees")
    if not 0 < p.lobe_r < p.cross_r:
        raise ValueError(f"lobe_r {p.lobe_r} must be between 0 and cross_r {p.cross_r}")
    if p.bulge >= pi / 2:
        raise ValueError(f"bulge_deg {p.bulge_deg}: the move out to P takes more than a quarter turn")
    x = np.linspace(0, 1, 201)
    h = np.polyval(p.bulge_poly[::-1], x)
    if h.min() < -1e-9 or h.max() > 1 + 1e-9 or (np.diff(h) > 1e-9).any():
        raise ValueError(f"cross_deg {p.cross_deg} with bulge_deg {p.bulge_deg} overshoots: widen the bulge")


def radius(p: Params, a: float) -> float:
    """Carrier radius a radians (0..2pi) round its lobe from P."""
    d = min(a, 2 * pi - a)
    g = float(np.polyval(p.bulge_poly[::-1], d / p.bulge)) if d < p.bulge else 0.0
    return p.lobe_r + (p.cross_r - p.lobe_r) * g


def carrier_xy(p: Params, u: float) -> tuple[float, float]:
    u = u % 2
    if u < 1:
        a = 2 * pi * u
        r = radius(p, a)
        return (-p.gap / 2 + r * cos(-a), r * sin(-a))
    a = 2 * pi * (u - 1)
    r = radius(p, a)
    return (p.gap / 2 + r * cos(pi + a), r * sin(pi + a))


def phase(p: Params, tau: float, k: int) -> float:
    """Carrier k's place on the figure-8 at time tau: carriers 2/n apart, so one reaches P every 1/n turn."""
    return (tau + 2 * k / p.carriers) % 2


def gear_frame_angle(p: Params, tau: float, u: float) -> tuple[str, float]:
    """Which gear holds the carrier, and its angle in that gear's own frame (0 = the notch at P when tau = 0)."""
    u = u % 2
    if u < 1:
        return A, (2 * pi * (tau - u)) % (2 * pi)
    return B, (2 * pi * (u - 1 - tau)) % (2 * pi)


def positions(p: Params, tau: float) -> np.ndarray:
    return np.array([carrier_xy(p, phase(p, tau, k)) for k in range(p.carriers)])


def min_spacing(p: Params, taus) -> float:
    best = float("inf")
    for tau in taus:
        xy = positions(p, tau)
        for i in range(len(xy)):
            for j in range(i + 1, len(xy)):
                best = min(best, float(np.hypot(*(xy[i] - xy[j]))))
    return best


def braid_word(p: Params, turns: float = 6, steps_per_turn: int = 4000) -> list[tuple[int, int]]:
    """Strand crossings seen from the front (looking along +y), strands rising to a braid point above P.

    Each crossing is (i, s): positions i and i+1 (counted from the left) swap, s = +1 if the strand moving right
    passes in front, -1 if behind. A plait alternates i and s; a rope twist keeps s.
    """
    word = []
    prev = None
    for tau in np.linspace(0, turns, int(turns * steps_per_turn) + 1):
        xy = positions(p, tau)
        order = list(np.argsort(xy[:, 0]))
        if prev is not None and order != prev:
            moved = [i for i in range(len(order)) if order[i] != prev[i]]
            if len(moved) != 2 or moved[1] != moved[0] + 1:
                raise RuntimeError(f"two crossings in one step at tau={tau:.4f}: refine steps_per_turn")
            i = moved[0]
            right = prev[i]  # was on the left of the pair, now on the right
            left = prev[i + 1]
            word.append((i, 1 if xy[right, 1] < xy[left, 1] else -1))
        prev = order
    return word


def centre(p: Params, gear: str) -> np.ndarray:
    return np.array([-p.gap / 2 if gear == A else p.gap / 2, 0.0])


def rotation(gear: str, tau: float) -> float:
    """Gear angle at time tau, counter-clockwise positive."""
    return -2 * pi * tau if gear == A else 2 * pi * tau


def to_frame(p: Params, gear: str, tau: float, xy) -> np.ndarray:
    q = np.asarray(xy, float) - centre(p, gear)
    a = -rotation(gear, tau)
    return np.array([q[0] * cos(a) - q[1] * sin(a), q[0] * sin(a) + q[1] * cos(a)])


def sweep(p: Params, gear: str, samples: int = 1440) -> np.ndarray:
    """Carrier centres in the gear's own frame over a whole cycle, where they come within reach of the rim.

    The notches are this sweep grown by the spindle radius plus notch_clear: snug where a carrier turns with the
    gear, opening out where it comes in from or leaves for the other gear.
    """
    pts = []
    for k in range(p.carriers):
        for tau in np.linspace(0, 2, samples, endpoint=False):
            q = to_frame(p, gear, tau, carrier_xy(p, phase(p, tau, k)))
            if np.hypot(*q) < p.rim + p.spindle_d:
                pts.append(q)
    return np.array(pts)


def is_material(p: Params, gear: str, q, swept: np.ndarray) -> bool:
    """Is gear-frame point q solid gear (inside the rim, outside every notch)?"""
    if np.hypot(*q) > p.rim:
        return False
    return float(np.min(np.hypot(*(swept - q).T))) > p.spindle_d / 2 + p.notch_clear


def pushers(p: Params, tau: float, k: int, swept: dict, reach: float = 0.5) -> list[str]:
    """Gears with a notch wall right behind carrier k (within reach mm of the notch gap), pushing it along."""
    e = 1e-4
    here = np.array(carrier_xy(p, phase(p, tau, k)))
    ahead = np.array(carrier_xy(p, phase(p, tau + e, k)))
    back = (here - ahead) / np.hypot(*(here - ahead))
    probe = here + back * (p.spindle_d / 2 + p.notch_clear + reach)
    return [g for g in (A, B) if is_material(p, g, to_frame(p, g, tau, probe), swept[g])]


def heading(p: Params, u: float) -> np.ndarray:
    """Unit direction of travel at u (the carrier's foot points this way)."""
    e = 1e-5
    d = np.array(carrier_xy(p, u + e)) - np.array(carrier_xy(p, u - e))
    return d / np.hypot(*d)


def nubs(p: Params, u: float) -> tuple[np.ndarray, np.ndarray]:
    """Front and back foot nubs, boat_l apart along the direction of travel."""
    c, t = np.array(carrier_xy(p, u)), heading(p, u)
    return c + t * p.boat_l / 2, c - t * p.boat_l / 2


def _runs(points, keep, step: float = 0.4) -> list[np.ndarray]:
    """Split a sampled path into runs where keep holds, cut where it turns back on itself (a carrier going out a
    notch the way it came in), each thinned to about step mm apart with its ends kept: clean open curves."""
    raw, cur = [], []
    for q, k in zip(points, keep):
        if k:
            cur.append(np.asarray(q, float))
        elif cur:
            raw.append(cur)
            cur = []
    if cur:
        raw.append(cur)
    pieces = []
    for r in raw:
        pts = [r[0]]
        for q in r[1:]:
            if np.hypot(*(q - pts[-1])) > 1e-3:
                pts.append(q)
        piece = [pts[0]]
        for q in pts[1:]:
            if len(piece) >= 2 and np.dot(q - piece[-1], piece[-1] - piece[-2]) < 0:
                pieces.append(piece)
                piece = [piece[-1]]
            piece.append(q)
        pieces.append(piece)
    out = []
    for piece in pieces:
        thin = [piece[0]]
        for q in piece[1:-1]:
            if np.hypot(*(q - thin[-1])) >= step:
                thin.append(q)
        if len(piece) > 1:
            if np.hypot(*(piece[-1] - thin[-1])) < step / 2 and len(thin) > 1:
                thin[-1] = piece[-1]
            else:
                thin.append(piece[-1])
        if len(thin) >= 2:
            out.append(np.array(thin))
    return out


def notch_paths(p: Params, gear: str, samples: int = 6000) -> list[np.ndarray]:
    """One carrier's centre in the gear's frame over a whole cycle, as open curves where it comes within reach of
    the rim. Grown by the spindle radius plus notch_clear and turned by 360/n, they are all the gear's notches."""
    start = 1.5 if gear == A else 0.5  # half way round the other lobe: far from this gear
    us = np.linspace(start, start + 2, samples)
    pts = [to_frame(p, gear, u, carrier_xy(p, u)) for u in us]  # carrier 0: u == tau
    reach = p.rim + p.spindle_d / 2 + 1
    return _runs(pts, [np.hypot(*q) < reach for q in pts])


def groove_paths(p: Params, pieces: int = 4, samples: int = 600) -> list[np.ndarray]:
    """Where the two foot nubs run, world frame: the figure-8 groove's centre lines, in open overlapping pieces."""
    out = []
    for i in range(pieces):
        us = np.linspace(2 * i / pieces, 2 * (i + 1) / pieces + 0.02, samples)
        for which in (0, 1):
            pts = [nubs(p, u)[which] for u in us]
            out += _runs(pts, [True] * len(pts))
    return out


def centre_paths(p: Params, pieces: int = 4, samples: int = 600) -> list[np.ndarray]:
    """Where the carriers' centres run, world frame, in open overlapping pieces (the figure-8 crosses itself)."""
    out = []
    for i in range(pieces):
        us = np.linspace(2 * i / pieces, 2 * (i + 1) / pieces + 0.02, samples)
        pts = [np.array(carrier_xy(p, u)) for u in us]
        out += _runs(pts, [True] * len(pts))
    return out
