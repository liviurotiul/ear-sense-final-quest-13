"""Geometry of the neon ryu: everything is generated here from numbers, no external assets.

Head space: snout along -Y, up +Z, right +X. Body space: straight along +Y (y = arc length),
bent onto a spine curve at render time (see dragon.py).
"""
import numpy as np
from math import pi, sin, cos, radians

# material slots
BLACK, NEON, FANG, EYE, PUPIL, TONGUE, FLESH, THROAT, SKIN, MAWFANG, SEAMM, MAWEDGE = range(12)

A = lambda *x: np.array(x, dtype=float)


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def crom(P, n):
    """Catmull-Rom through the control points P, n samples."""
    P = np.asarray(P, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    t = np.linspace(0, len(P) - 1 - 1e-9, n)
    i = t.astype(int)
    f = (t - i)[:, None]
    a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f**2 + (3 * b - a - 3 * c + d) * f**3)


def prof(xs, ys, x):
    return np.interp(x, xs, ys)


class Geo:
    """Growing polygon soup with per-vertex glow, flex (secondary motion) and along (0 root, 1 tip)."""

    def __init__(self):
        self.V, self.F, self.M, self.S = [], [], [], []
        self.G, self.X, self.L = [], [], []
        self.n = 0

    def add(self, v, faces, mats, g=0.0, flex=0.0, along=0.0, smooth=False):
        v = np.asarray(v, float)
        k = len(v)
        self.V.append(v)
        self.G.append(np.broadcast_to(np.asarray(g, float), (k,)).copy())
        self.X.append(np.broadcast_to(np.asarray(flex, float), (k,)).copy())
        self.L.append(np.broadcast_to(np.asarray(along, float), (k,)).copy())
        if np.isscalar(mats):
            mats = [mats] * len(faces)
        self.F += [tuple(int(i) + self.n for i in f) for f in faces]
        self.M += list(mats)
        self.S += [smooth] * len(faces)
        self.n += k

    def arrays(self):
        return (np.concatenate(self.V), self.F, np.array(self.M), np.array(self.S),
                np.concatenate(self.G), np.concatenate(self.X), np.concatenate(self.L))

    def mirrored(self, fn, *a, **k):
        """Run a builder twice, the second time mirrored in X."""
        fn(self, *a, **k)
        sub = Geo()
        fn(sub, *a, **k)
        V, F, M, S, G, X, L = sub.arrays()
        V = V * A(-1, 1, 1)
        self.V.append(V); self.G.append(G); self.X.append(X); self.L.append(L)
        self.F += [tuple(i + self.n for i in reversed(f)) for f in F]
        self.M += list(M); self.S += list(S)
        self.n += len(V)


# ------------------------------------------------------------------ primitives
def grid_faces(nu, nv, closed=False):
    f = []
    for i in range(nu - 1):
        for j in range(nv if closed else nv - 1):
            k = (j + 1) % nv
            f.append((i * nv + j, i * nv + k, (i + 1) * nv + k, (i + 1) * nv + j))
    return f


def frames(path, up):
    T = np.gradient(path, axis=0)
    T = unit(T)
    up = np.broadcast_to(np.asarray(up, float), path.shape)
    N = unit(up - (up * T).sum(1, keepdims=True) * T)
    B = np.cross(T, N)
    return T, N, B


def blade(geo, path, width, thick, up, g=1.0, strip=0.16, flex=0.0, n=14, tipglow=0.6, ridge=0.0, ridge_g=0.35,
          asym=0.0, strip_min=0.012):
    """Curved double-edged blade: black faces, lit cutting edges, optional lit centre ridge."""
    p = crom(path, n)
    t = np.linspace(0, 1, n)
    w = np.interp(t, np.linspace(0, 1, len(width)), width) if np.ndim(width) else width * (1 - t**1.6) + 0.004
    h = np.interp(t, np.linspace(0, 1, len(thick)), thick) if np.ndim(thick) else thick * (1 - t**1.4) + 0.003
    T, N, B = frames(p, up)
    s = np.clip(np.maximum(w * strip, strip_min), 0, w * 0.75)
    c = asym * w
    r = ridge
    rows = []
    # cross-section, 10 points: edge, inner, ridge, ridge, inner, edge, then the underside
    cs = [(-w, 0 * w), (-w + s, h * .30), (c - r, h), (c + r, h), (w - s, h * .30),
          (w, 0 * w), (w - s, -h * .30), (c + r, -h), (c - r, -h), (-w + s, -h * .30)]
    for a, b in cs:
        rows.append(p + B * np.asarray(a)[..., None] + N * (np.asarray(b) * np.ones(n))[..., None])
    V = np.stack(rows, 1).reshape(-1, 3)
    F = grid_faces(n, 10, True)
    lit = {0, 4, 5, 9}
    if r > 0:
        lit |= {2, 7}
    M = [NEON if (k % 10) in lit else BLACK for k in range(len(F))]
    gg = g * (1 - tipglow + tipglow * t * 1.6)
    G = np.repeat(gg[:, None], 10, 1)
    if r > 0:
        G[:, [2, 3, 7, 8]] = (g * ridge_g)
    F.append(tuple(range(9, -1, -1)))
    M.append(BLACK)
    F.append(tuple(range((n - 1) * 10, n * 10)))
    M.append(NEON)
    geo.add(V, F, M, G.reshape(-1), np.repeat(flex * t**1.7, 10), np.repeat(t, 10))


def cone(geo, path, radius, up=(0, 0, 1), sides=8, n=12, mat=FANG, flat=0.8, g=1.0, flex=0.0, smooth=True, power=1.0):
    """Curved tapering cone (fangs, claws, whiskers)."""
    p = crom(path, n)
    t = np.linspace(0, 1, n)
    r = np.interp(t, np.linspace(0, 1, len(radius)), radius) if np.ndim(radius) else radius * (1 - t**power) + 0.002
    T, N, B = frames(p, up)
    a = np.arange(sides) / sides * 2 * pi
    V = p[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * B[:, None] + flat * np.sin(a)[None, :, None] * N[:, None])
    F = grid_faces(n, sides, True)
    F.append(tuple(range((n - 1) * sides, n * sides)))
    geo.add(V.reshape(-1, 3), F, mat, g, np.repeat(flex * t**1.5, sides), np.repeat(t, sides), smooth)


def horn(geo, path, radius, up=(0, 0, 1), n=40, g=1.0, rings=7, ring_to=0.55, flat=0.8, sides=6):
    """Faceted horn with lit longitudinal edges and stepped, lit growth rings at the base."""
    p = crom(path, n)
    t = np.linspace(0, 1, n)
    r = np.interp(t, np.linspace(0, 1, len(radius)), radius)
    saw = np.where(t < ring_to, 1 + 0.16 * (1 - ((t / ring_to * rings) % 1)), 1.0)
    r = r * saw
    T, N, B = frames(p, up)
    e = 0.13
    ang = []
    for k in range(sides):
        a = (k + .5) / sides * 2 * pi
        ang += [a - e, a + e]
    ang = np.array(ang)
    m = len(ang)
    V = p[:, None] + r[:, None, None] * (np.cos(ang)[None, :, None] * B[:, None] + flat * np.sin(ang)[None, :, None] * N[:, None])
    F = grid_faces(n, m, True)
    phase = (t[:-1] / ring_to * rings) % 1
    step = 1.0 / (n - 1) / ring_to * rings
    M = []
    for i in range(n - 1):
        ring = t[i] < ring_to and phase[i] + step >= 1
        for j in range(m):
            M.append(NEON if (j % 2 == 0 or ring) else BLACK)
    F.append(tuple(range((n - 1) * m, n * m)))
    M.append(NEON)
    G = g * (0.45 + 0.75 * t)
    geo.add(V.reshape(-1, 3), F, M, np.repeat(G, m), 0, np.repeat(t, m))


def tube(geo, path, r, g=1.0, mat=NEON, sides=5, n=24, flex=0.0, up=(0, 0, 1), taper=(1, 1)):
    p = crom(path, n)
    t = np.linspace(0, 1, n)
    rr = r * np.interp(t, np.linspace(0, 1, len(taper)), taper)
    T, N, B = frames(p, up)
    a = np.arange(sides) / sides * 2 * pi
    V = p[:, None] + rr[:, None, None] * (np.cos(a)[None, :, None] * B[:, None] + np.sin(a)[None, :, None] * N[:, None])
    geo.add(V.reshape(-1, 3), grid_faces(n, sides, True), mat, g, np.repeat(flex * t, sides), np.repeat(t, sides), True)


class Surf:
    """Surface through a grid of section points: smooth along u, creased across v; v < 0 mirrors in X."""

    def __init__(self, P):
        self.P = np.asarray(P, float)  # (nu, nv, 3)

    def pt(self, u, v):
        u = np.asarray(u, float); v = np.asarray(v, float)
        u, v = np.broadcast_arrays(u, v)
        sg = np.where(v < 0, -1.0, 1.0)
        v = np.clip(np.abs(v), 0, self.P.shape[1] - 1 - 1e-6)
        u = np.clip(u, 0, self.P.shape[0] - 1 - 1e-6)
        P = np.concatenate([2 * self.P[:1] - self.P[1:2], self.P, 2 * self.P[-1:] - self.P[-2:-1]])
        i = u.astype(int); f = (u - i)[..., None]
        j = v.astype(int); h = (v - j)[..., None]

        def col(j):
            a, b, c, d = P[i, j], P[i + 1, j], P[i + 2, j], P[i + 3, j]
            return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f**2 + (3 * b - a - 3 * c + d) * f**3)
        q = col(j) * (1 - h) + col(j + 1) * h
        q = q.copy()
        q[..., 0] *= sg
        return q

    def nrm(self, u, v, out=1.0):
        e = 0.06
        du = self.pt(np.asarray(u) + e, v) - self.pt(np.asarray(u) - e, v)
        dv = self.pt(u, np.asarray(v) + e) - self.pt(u, np.asarray(v) - e)
        return unit(np.cross(dv, du)) * out


def skin(geo, S, u0, u1, v0, v1, nu, nv, mat=SKIN, g=0.0, smooth=False, off=0.0, out=1.0):
    u = np.linspace(u0, u1, nu); v = np.linspace(v0, v1, nv)
    U, W = np.meshgrid(u, v, indexing='ij')
    P = S.pt(U, W)
    if off:
        P = P + S.nrm(U, W, out) * off
    geo.add(P.reshape(-1, 3), grid_faces(nu, nv), mat, g, 0, 0, smooth)


def panel(geo, S, c, h=(0.03, 0.09), w=0.025, g=0.6, k=4, out=1.0, bulge=0.0, mat=BLACK, sides=(1, 1, 1, 1), peak=0.0):
    """Armour plate over the surface. c = 4 (u, v) corners in order; edge 0-1 is the front (height h[0]),
    edge 3-2 the rear (height h[1]). A lit bevel of width w runs around it; sides scales glow per edge."""
    c = np.asarray(c, float)
    a = np.linspace(0, 1, k + 1); b = np.linspace(0, 1, k + 1)
    AA, BB = np.meshgrid(a, b, indexing='ij')           # AA front->rear, BB side->side
    uv = ((1 - AA) * (1 - BB))[..., None] * c[0] + ((1 - AA) * BB)[..., None] * c[1] + (AA * BB)[..., None] * c[2] + (AA * (1 - BB))[..., None] * c[3]
    base = S.pt(uv[..., 0], uv[..., 1])
    N = S.nrm(uv[..., 0], uv[..., 1], out)
    H = (h[0] + (h[1] - h[0]) * AA)[..., None]
    top = base + N * (H + peak * (np.sin(pi * AA) * np.sin(pi * BB))[..., None])
    # ring order of the border
    idx = [(0, j) for j in range(k)] + [(i, k) for i in range(k)] + [(k, k - j) for j in range(k)] + [(k - i, 0) for i in range(k)]
    side = [0] * k + [1] * k + [2] * k + [3] * k
    O = np.array([top[i] for i in idx]); Nn = np.array([N[i] for i in idx]); Bz = np.array([base[i] for i in idx])
    cen = top.mean((0, 1))
    m = len(idx)
    d = np.roll(O, -1, 0) - np.roll(O, 1, 0)
    inw = unit(np.cross(Nn, d))
    if (inw * (cen - O)).sum() < 0:
        inw = -inw
    size = np.linalg.norm(O - cen, axis=1).min()
    ww = min(w, size * .45)
    # corners need a longer inset
    I = O + inw * ww
    for q in (0, k, 2 * k, 3 * k):
        I[q] = O[q] + unit(cen - O[q]) * ww * 1.35
    I = I + Nn * ww * .35
    skirt = Bz - Nn * 0.02
    # inner surface: blend grid towards the inset border
    inner = top.copy()
    L = (cen - inner)
    inner = inner + L * min(0.4, ww / (size + 1e-6)) + N * ww * .35
    for q, ij in enumerate(idx):
        inner[ij] = I[q]
    V = np.vstack([O, skirt, inner.reshape(-1, 3)])
    F, M, G = [], [], np.zeros(len(V))
    gs = np.array([sides[s] for s in side], float)
    G[:m] = g * np.maximum(gs, np.roll(gs, 1)); 
    off = 2 * m
    G[off:] = g * .8
    lin = lambda ij: off + ij[0] * (k + 1) + ij[1]
    for q in range(m):
        r = (q + 1) % m
        F.append((q, r, lin(idx[r]), lin(idx[q]))); M.append(NEON if gs[q] > 0 else BLACK)
        F.append((m + q, m + r, r, q)); M.append(BLACK)
    for i in range(k):
        for j in range(k):
            F.append(tuple(off + x for x in (i * (k + 1) + j, i * (k + 1) + j + 1, (i + 1) * (k + 1) + j + 1, (i + 1) * (k + 1) + j)))
            M.append(mat)
    geo.add(V, F, M, G)


# ------------------------------------------------------------------ head
HINGE = A(0, 0.42, -0.22)

UP_SEC = [  # y, top z, then (x, z) of ridge, upper side, side, lip bulge, lip edge
    (-2.98, .10, (.12, .10), (.24, .02), (.30, -.06), (.28, -.14), (.18, -.20)),
    (-2.84, .30, (.18, .33), (.42, .26), (.54, .08), (.52, -.08), (.38, -.18)),
    (-2.50, .40, (.22, .45), (.50, .36), (.66, .12), (.66, -.08), (.56, -.20)),
    (-2.10, .36, (.19, .42), (.42, .32), (.58, .12), (.62, -.02), (.55, -.12)),
    (-1.60, .44, (.18, .52), (.38, .38), (.56, .14), (.64, .02), (.57, -.08)),
    (-1.10, .70, (.20, .80), (.42, .54), (.66, .20), (.78, .02), (.70, -.10)),
    (-.60, 1.08, (.24, 1.18), (.58, .84), (.88, .30), (.98, .00), (.88, -.14)),
    (-.10, 1.32, (.28, 1.42), (.78, 1.06), (1.06, .42), (1.12, .00), (1.00, -.20)),
    (.45, 1.38, (.32, 1.48), (.86, 1.12), (1.14, .46), (1.16, -.05), (1.02, -.30)),
    (1.10, 1.20, (.30, 1.28), (.80, .98), (1.06, .40), (1.06, -.10), (.92, -.38)),
]
LOW_SEC = [  # y, floor z, inner gum, lip, side, lower ridge, bottom mid z
    (-2.72, -.42, (.06, -.36), (.16, -.28), (.24, -.36), (.18, -.52), -.54),
    (-2.55, -.44, (.20, -.34), (.38, -.24), (.46, -.36), (.34, -.62), -.70),
    (-2.20, -.46, (.30, -.34), (.50, -.24), (.58, -.38), (.42, -.66), -.76),
    (-1.70, -.48, (.32, -.36), (.52, -.26), (.62, -.40), (.42, -.66), -.72),
    (-1.15, -.50, (.38, -.38), (.62, -.26), (.74, -.42), (.50, -.72), -.74),
    (-.60, -.52, (.50, -.40), (.80, -.26), (.92, -.46), (.62, -.82), -.80),
    (-.05, -.54, (.60, -.42), (.92, -.28), (1.04, -.50), (.74, -.94), -.86),
    (.50, -.56, (.60, -.44), (.92, -.32), (1.02, -.56), (.74, -1.00), -.90),
]
UP = Surf([[(0, y, z0)] + [(x, y, z) for x, z in r] for y, z0, *r in UP_SEC])
LOW = Surf([[(0, r[0], r[1])] + [(x, r[0], z) for x, z in r[2:6]] + [(0, r[0], r[6])] for r in LOW_SEC])


def u_of_y(sec, y):
    ys = [s[0] for s in sec]
    return float(np.interp(y, ys, range(len(ys))))


def build_head():
    g = Geo()
    # --- base skull
    skin(g, UP, 0, 9, -5, 5, 40, 21)
    # nose cap
    cap = UP.pt(np.zeros(11), np.linspace(-5, 5, 11))
    g.add(np.vstack([cap, [[0, -3.0, -.08]]]), [(i + 1, i, 11) for i in range(10)], BLACK)
    # --- centre-line chevrons from the nose to the crown
    us = [1.75, 2.45, 3.15, 3.85, 4.55, 5.25, 5.95, 6.7, 7.5]
    for i, u in enumerate(us):
        L = .95 + .08 * i
        panel(g, UP, [(u - .15, 0), (u + .30, 1.35), (u + L, 0), (u + .30, -1.35)], (.03, .10), .026, .95, 4)

    def side(g):
        # muzzle: slanted overlapping plates (snarl folds)
        for i, u in enumerate(np.linspace(2.0, 4.9, 6)):
            s = 1 + .05 * i
            panel(g, UP, [(u, 1.35), (u - .55, 3.6), (u + .10, 3.9), (u + .72, 1.5)], (.03, .11), .022, .62, 5, sides=(.5, .8, 1.2, .3))
        # lip band
        for i, u in enumerate(np.linspace(1.1, 7.6, 11)):
            panel(g, UP, [(u, 3.75), (u - .1, 4.95), (u + .52, 4.95), (u + .66, 3.65)], (.05, .10), .02, .55, 3, sides=(.4, 1.5, .8, .4))
        # cheek armour
        panel(g, UP, [(5.3, 2.75), (5.1, 3.7), (6.7, 3.75), (6.6, 2.7)], (.05, .16), .028, .9, 5)
        panel(g, UP, [(6.5, 2.5), (6.6, 3.8), (7.9, 4.0), (7.8, 2.2)], (.06, .20), .03, .9, 5)
        panel(g, UP, [(7.6, 2.0), (7.8, 4.1), (8.9, 4.2), (8.9, 1.9)], (.08, .24), .03, .9, 5)
        # temple scales between brow and crown
        for r, (v0, v1) in enumerate([(1.0, 1.7), (1.6, 2.3)]):
            for i in range(5):
                u = 6.4 + i * .52 + r * .26
                vm = (v0 + v1) / 2
                panel(g, UP, [(u - .1, vm), (u + .3, v1), (u + .75, vm), (u + .3, v0)], (.04, .12), .02, .6, 3)
        # --- nostril: flared wing curling round a burning hole, and the snarl folds under it
        blade(g, [(.05, -3.03, .02), (.10, -3.10, .26), (.27, -3.07, .47), (.50, -2.88, .47), (.62, -2.70, .28), (.52, -2.80, .08), (.36, -2.95, .08)],
              [.03, .07, .10, .11, .09, .05, .01], [.02, .05, .07, .07, .05, .03, .01], (.25, -1, .25), 1.35, .20, n=26, tipglow=0)
        e = np.linspace(0, 2 * pi, 14, endpoint=False)
        V, G = [], []
        for rr, dp, gl in ((1.25, -.02, .04), (.95, .01, .10), (.70, .04, .28), (.42, .06, .70), (.12, .07, 1.0)):
            V.append(np.stack([.32 + rr * (.15 * np.cos(e) + .03 * np.sin(e)), -2.97 + dp + rr * .13 * np.cos(e), .26 + rr * (.12 * np.sin(e) + .05 * np.cos(e))], 1))
            G += [gl] * 14
        g.add(np.vstack(V), [f[::-1] for f in grid_faces(5, 14, True)] + [tuple(range(56, 70))], THROAT, G)
        blade(g, [(.0, -3.06, -.05), (.22, -3.03, -.04), (.46, -2.84, .02), (.66, -2.52, .16), (.74, -2.1, .34)],
              [.05, .07, .07, .055, .005], [.04, .05, .05, .04, .004], (.2, -1, .1), 1.0, .2, n=20, tipglow=.1)
        blade(g, [(.60, -2.20, .12), (.56, -1.85, .32), (.40, -1.50, .56)], [.01, .05, .01], [.01, .05, .01], (.8, -.5, .4), .9, .22, n=10, tipglow=0)
        blade(g, [(.62, -1.90, .10), (.62, -1.55, .30), (.48, -1.22, .60)], [.01, .055, .01], [.01, .05, .01], (.8, -.5, .4), .9, .22, n=10, tipglow=0)
        # --- brow: huge angry blade, plus a second one behind it
        blade(g, [(.10, -1.66, .58), (.36, -1.20, .82), (.78, -.72, 1.22), (1.24, -.10, 1.72), (1.56, .60, 2.30)],
              [.05, .16, .23, .20, .02], [.05, .11, .13, .09, .01], (.25, -.75, .9), 1.7, .15, n=22, tipglow=.25, ridge=.008, asym=.15)
        blade(g, [(.62, -.55, 1.36), (.94, -.15, 1.66), (1.16, .45, 2.12), (1.22, 1.05, 2.70)],
              [.06, .17, .14, .01], [.03, .08, .07, .01], (.1, -.7, .9), 1.1, .15, n=16, tipglow=.3, asym=.15)
        # under-eye blade
        blade(g, [(.44, -1.50, .42), (.70, -1.12, .50), (1.02, -.68, .66), (1.36, -.02, 1.00), (1.70, .60, 1.40)],
              [.02, .08, .12, .10, .01], [.02, .06, .08, .05, .01], (.6, -.6, .5), 1.25, .17, n=20, tipglow=.2)
        # --- eye
        eye(g)
        # --- horns: main beam, two tines
        horn(g, [(.44, .25, 1.30), (.84, .62, 1.95), (1.42, 1.15, 2.75), (1.86, 1.65, 3.70), (1.84, 1.80, 4.65), (1.50, 1.55, 5.50)],
             [.33, .29, .25, .19, .11, .004], n=64, g=1.15, rings=9, ring_to=.5)
        horn(g, [(1.40, 1.13, 2.72), (2.02, 1.18, 3.00), (2.62, 1.20, 3.55), (2.92, 1.05, 4.35)], [.17, .15, .10, .004], n=26, g=1.2, rings=2, ring_to=.3)
        horn(g, [(1.84, 1.62, 3.60), (1.36, 1.45, 4.05), (1.10, 1.15, 4.70)], [.14, .10, .004], n=18, g=1.2, rings=1, ring_to=.2)
        # --- mane: three fans of blades behind the cheeks
        rng = np.random.default_rng(5)
        for ring, (y0, r0, cnt, a0, a1, L0, sweep, wd) in enumerate([
                (.55, 1.02, 7, 28, -62, 1.45, .75, .19), (.85, .98, 8, 50, -74, 2.1, .95, .22), (1.15, .9, 8, 72, -84, 2.6, 1.35, .24)]):
            for i in range(cnt):
                a = radians(a0 + (a1 - a0) * (i + .5 * (ring % 2)) / (cnt - 1 + .5 * (ring % 2)))
                L = L0 * (1.0 + .28 * sin(i * 2.4 + ring) + .1 * rng.uniform(-1, 1))
                d = A(cos(a), 0, sin(a))
                root = A(d[0] * r0, y0 + .65 * float(np.clip(-d[2] - .35, 0, .3)) / .3, .30 + d[2] * r0 * .95)   # low roots sit behind the jaw
                perp = A(-d[2], 0, d[0]) * (.18 if i % 2 else -.05)
                p = [root, root + L * (.36 * d + A(0, .16 * sweep, 0)) - perp * .4,
                     root + L * (.72 * d + A(0, .48 * sweep, 0)) + perp * .3, root + L * (.98 * d + A(0, 1.0 * sweep, 0)) + perp * L * .9 + A(0, 0, .16 * L)]
                blade(g, p, [wd * .75, wd, wd * .62, .006], [.05, .07, .045, .004], (0, -1, .15), (.80 - .13 * ring), .13, flex=.5 + .15 * ring, n=14, tipglow=.55,
                      ridge=.005, ridge_g=.35)
        # ear fin
        for k, (ex, ez) in enumerate([(.0, .0), (.10, -.16), (.16, -.33)]):
            blade(g, [(1.08, .10 + .1 * k, .74 + ez), (1.62, .42, .98 + ez * 1.3), (2.25 - .2 * k, 1.10, 1.30 + ez * 1.8)], [.12, .15, .005], [.05, .05, .004], (.2, -1, .3), 1.25, .15, flex=.35, n=12)
        # --- upper fangs
        teeth_up(g)
        # gum
        gu = np.linspace(.35, 8.2, 26)
        P = UP.pt(gu, 4.95) * A(.93, 1, 1) + A(0, .02, .03)
        tube(g, P, .075, .35, FLESH, 7, 40)
        # hot lip line
        P = UP.pt(np.linspace(.3, 8.4, 18), 4.97)
        P = P + unit(P * A(1, 0, 0)) * .035
        tube(g, P, .016, 1.5, NEON, 5, 50)
    g.mirrored(side)
    # small central horn and forehead crest
    for i, (y, z, L) in enumerate([(-.98, .86, .45), (-.55, 1.18, .7), (-.05, 1.40, .9), (.5, 1.46, 1.05), (1.0, 1.32, 1.2)]):
        blade(g, [(0, y, z), (0, y + L * .32, z + L * .55), (0, y + L * 1.0, z + L * .95)], [.12 + .02 * i, .10, .004], [.05, .035, .003], (1, 0, 0), 1.1, .17, n=10)
    # --- palate: arched vault with ridges, lit from the throat
    ny, nx = 46, 17
    y = np.linspace(-2.75, -.05, ny)
    uu = np.array([u_of_y(UP_SEC, q) for q in y])
    lip = UP.pt(uu, np.full(ny, 5.0))
    a = np.linspace(-1, 1, nx)
    ridge = .055 * (np.abs(((y + 3) * 3.1 + 0) % 1 - .5) * 2) ** 3
    X = lip[:, 0:1] * .90 * a[None]
    arch = (.20 + .52 * np.clip((y + 2.7) / 2.65, 0, 1) ** 1.6)[:, None] * (1 - np.abs(a[None]) ** 2.4)
    Yb = y[:, None] + .18 * (np.abs(a[None]) ** 2)
    Z = lip[:, 2:3] + .02 + arch - ridge[:, None] * (1 - np.abs(a[None]) ** 4) * 1.6 - .05 * np.exp(-(a[None] / .1) ** 2)
    gl = np.clip((y + 3.0) / 3.0, 0.12, 1)[:, None] * (.10 + 1.0 * (ridge / .055)[:, None] ** 2) * (1 - .55 * np.abs(a[None]) ** 3)
    g.add(np.stack([X, Yb, Z], -1).reshape(-1, 3), [f[::-1] for f in grid_faces(ny, nx)], FLESH, gl.reshape(-1), 0, 0, True)
    # soft palate: heavy lit rim with a uvula, framing the throat
    rim = np.stack([X[-1], Yb[-1], Z[-1]], -1)
    tube(g, rim, .085, .75, FLESH, 8, 40)
    cone(g, [rim[8] + A(0, .02, .02), rim[8] + A(0, .08, -.22), rim[8] + A(0, .02, -.42)], [.10, .085, .05], (0, 1, 0), 10, 12, FLESH, 1.0, .8)
    return g


def eye(g):
    """Almond, slanted, white-hot with a slit pupil, set in a black socket with a lit rim."""
    c = A(.70, -1.00, .82)
    n = unit(A(.48, -.86, .12))
    x = unit(np.cross(A(0, 0, 1), n)); x = -x if x[0] < 0 else x     # outwards
    y = unit(np.cross(n, x)); y = -y if y[2] < 0 else y
    sl = radians(26)
    ex = x * cos(sl) + y * sin(sl); ey = -x * sin(sl) + y * cos(sl)
    th = np.linspace(0, 2 * pi, 28, endpoint=False)

    def almond(w, h, k=1.0):
        cx = np.cos(th); sy = np.sin(th)
        yy = np.where(sy > 0, .55, 1.0) * sy * np.abs(np.sin(th)) ** .45 * h
        return cx * w, yy
    ax, ay = almond(.27, .155)
    N = 28
    rings = []
    for s, z in ((1.28, .0), (1.0, .045), (.6, .085), (.2, .10)):
        rings.append(c + s * (ax[:, None] * ex + ay[:, None] * ey) + n * z)
    V = np.vstack(rings)
    F, M = [], []
    for r in range(3):
        for i in range(N):
            j = (i + 1) % N
            F.append((r * N + i, r * N + j, (r + 1) * N + j, (r + 1) * N + i)); M.append(BLACK if r == 0 else EYE)
    F.append(tuple(range(3 * N, 4 * N))); M.append(EYE)
    G = np.concatenate([np.full(N, .3), np.full(N, .55), np.full(N, 1.0), np.full(N, 1.3)])
    g.add(V, F, M, G)
    # slit
    t = np.linspace(0, 2 * pi, 12, endpoint=False)
    P = c + n * .115 + (np.cos(t) * .026)[:, None] * ex + (np.sin(t) * .105)[:, None] * ey - ex * .02
    g.add(P, [tuple(range(12))], PUPIL)


def tooth(g, root, d, L, r, back, curve=.16, twist=0.0, gl=1.0):
    """One faceted fang; back is the direction the tip hooks towards."""
    d = unit(d); back = np.asarray(back, float)
    p = [root - d * .06, root + d * L * .4 - back * L * curve * .5, root + d * L * .8 - back * L * curve * .1, root + d * L + back * L * curve]
    cone(g, p, [r * 1.05, r * .82, r * .40, .004], back, 8, 10, FANG, .85, gl)


UP_TEETH = [  # y, length, radius, inward factor
    (-2.90, .26, .055), (-2.80, .42, .075), (-2.55, .92, .125), (-2.22, .34, .07), (-2.00, .44, .08), (-1.72, .66, .10),
    (-1.42, .40, .08), (-1.14, .50, .09), (-.86, .36, .08), (-.60, .40, .08), (-.34, .28, .07), (-.10, .24, .06)]
LOW_TEETH = [(-2.66, .30, .06), (-2.52, .46, .08), (-2.34, .84, .12), (-2.04, .34, .07), (-1.80, .46, .085), (-1.52, .60, .095),
             (-1.22, .38, .08), (-.94, .46, .085), (-.66, .32, .075), (-.40, .32, .07), (-.14, .22, .06)]


def teeth_up(g):
    for y, L, r in UP_TEETH:
        p = UP.pt(u_of_y(UP_SEC, y), 4.95) * A(.93, 1, 1)
        tooth(g, p, A(.10 * np.sign(p[0]), -.12, -1), L, r, A(0, 1, 0), .16)


def teeth_low(g):
    for y, L, r in LOW_TEETH:
        p = LOW.pt(u_of_y(LOW_SEC, y), 1.95) * A(.93, 1, 1)
        tooth(g, p, A(.12, -.15, 1), L, r, A(0, 1, 0), .16)


def build_jaw():
    g = Geo()
    skin(g, LOW, 0, 7, -5, 5, 30, 21)
    cap = LOW.pt(np.zeros(11), np.linspace(-5, 5, 11))
    g.add(np.vstack([cap, [[0, -2.75, -.40]]]), [(i, (i + 1), 11) for i in range(10)], BLACK)

    def side(g):
        for i, u in enumerate(np.linspace(.6, 5.8, 9)):
            panel(g, LOW, [(u, 2.1), (u - .15, 3.05), (u + .60, 3.1), (u + .72, 2.05)], (.03, .08), .02, .6, 3, sides=(.4, .4, .9, 1.3))
            panel(g, LOW, [(u + .1, 3.0), (u + .2, 4.0), (u + .95, 4.05), (u + .85, 3.05)], (.03, .11), .022, .6, 3)
            panel(g, LOW, [(u + .1, 3.95), (u + .1, 4.98), (u + .85, 4.98), (u + .85, 4.0)], (.03, .08), .02, .4, 3)
        # jaw-edge spikes
        for i, y in enumerate([-1.5, -1.0, -.5, 0.0, .45]):
            p = LOW.pt(u_of_y(LOW_SEC, y), 3.6)
            L = .45 + .2 * i
            blade(g, [p, p + A(.35, .28, -.22) * L * 1.2, p + A(.62, 1.05, -.42) * L * 1.2], [.09 + .012 * i, .09, .004], [.04, .035, .003], (.3, -.5, -.8), 1.1, .17, flex=.12, n=10)
        # beard blades
        for i, (x, y, L) in enumerate([(.10, -2.55, .75), (.24, -2.3, 1.0), (.33, -1.95, .8), (.36, -1.6, .65)]):
            blade(g, [(x, y, -.60), (x * 1.25, y + .12, -.60 - .5 * L), (x * 1.5, y + .55 * L, -.60 - 1.05 * L)], [.075, .085, .004], [.03, .03, .003], (.3, -1, 0), 1.1, .18, flex=.3, n=11)
        teeth_low(g)
        gu = np.linspace(.2, 6.8, 24)
        tube(g, LOW.pt(gu, 1.85) * A(.95, 1, 1) + A(0, 0, -.01), .075, .35, FLESH, 7, 36)
        P = LOW.pt(np.linspace(.15, 6.9, 18), 2.12)
        P = P + unit(P * A(1, 0, 0)) * .03
        tube(g, P, .016, 1.5, NEON, 5, 46)
    g.mirrored(side)
    # chin spike
    blade(g, [(0, -2.66, -.52), (0, -2.76, -.95), (0, -2.40, -1.55)], [.09, .10, .004], [.04, .03, .003], (0, -1, 0), 1.2, .17, flex=.3, n=12)
    # mouth floor, lit from the back
    ny, nx = 26, 9
    y = np.linspace(-2.5, .7, ny); a = np.linspace(-1, 1, nx)
    lip = LOW.pt(np.array([u_of_y(LOW_SEC, q) for q in y]), np.full(ny, 1.7))
    X = lip[:, :1] * a[None]; Z = lip[:, 2:3] - .16 * (1 - a[None] ** 2) + 0.0
    gl = np.clip((y + 2.7) / 3.2, .05, 1)[:, None] * np.ones((1, nx)) * .55
    g.add(np.stack([X, np.repeat(y[:, None], nx, 1), Z], -1).reshape(-1, 3), grid_faces(ny, nx), FLESH, gl.reshape(-1), 0, 0, True)
    return g


def build_tongue():
    """Tongue in jaw space, root at the back; flex drives its curl."""
    g = Geo()
    n, m = 40, 14
    t = np.linspace(0, 1, n)
    y = .35 - 2.60 * t
    z = -.66 + .30 * np.sin(t * pi * .85) + .12 * t + .42 * np.clip(t - .70, 0, 1) ** 1.1
    w = .46 * np.interp(t, [0, .3, .6, .85, .95, 1], [.95, 1.0, .84, .56, .32, .03])
    h = .16 * np.interp(t, [0, .5, .85, 1], [1.1, 1, .6, .08])
    a = np.arange(m) / m * 2 * pi
    X = w[:, None] * np.cos(a)
    Z = z[:, None] + h[:, None] * np.sin(a) - (.09 * np.exp(-(np.cos(a) / .22) ** 2) * (np.sin(a) > 0))[None] * np.interp(t, [0, .1, .85, 1], [0, 1, 1, 0])[:, None]
    V = np.stack([X, np.repeat(y[:, None], m, 1), Z], -1)
    gl = (.12 + .50 * (1 - t) ** 1.5)[:, None] * (.6 + .9 * np.abs(np.cos(a)) ** 3)
    g.add(V.reshape(-1, 3), grid_faces(n, m, True), TONGUE, gl.reshape(-1), np.repeat(t**2, m), np.repeat(t, m), True)
    return g


def build_throat():
    """Tunnel behind the mouth: pulsing rings towards a white-hot core (head space)."""
    g = Geo()
    n, m = 84, 28
    t = np.linspace(0, 1, n)
    cy = .72 + 2.0 * t
    cz = .12 + .40 * t
    wave_ = np.abs(np.sin(t**.8 * pi * 8))
    R = np.interp(t, [0, .02, .06, .3, .8, 1], [.98, .80, .66, .54, .22, .12]) * (1 + .13 * wave_ ** .6)
    a = np.arange(m) / m * 2 * pi
    V = np.stack([R[:, None] * np.cos(a), np.repeat(cy[:, None], m, 1), cz[:, None] + R[:, None] * .95 * np.sin(a)], -1)
    # tight lips of the rings burn, the hollows stay black
    gl = (np.interp(t, [0, .05, .08, 1], [.06, .25, .35, 1.15]))[:, None] * (.10 + 1.35 * (1 - wave_ ** .55) ** 1.5)[:, None] * np.ones((1, m))
    g.add(V.reshape(-1, 3), [f[::-1] for f in grid_faces(n, m, True)], THROAT, gl.reshape(-1), 0, 0, True)
    g.add(V[-1], [tuple(range(m))], THROAT, 1.05)
    return g


# ------------------------------------------------------------------ body (straight, y = arc length)
BODY_LEN = 32.0


def body_radius(s):
    return np.interp(s, [0, 1.2, 4, 10, 19, 27, 32], [.80, .86, 1.0, 1.05, .85, .5, .10])


class Tube:
    """Body surface: u = arc length, v = angle in degrees from the back (top), + = right."""

    def pt(self, u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        a = np.radians(v); r = body_radius(u)
        belly = 1 - .16 * np.clip(-np.cos(a), 0, 1) ** 2
        return np.stack([r * np.sin(a), u, r * np.cos(a) * belly], -1)

    def nrm(self, u, v, out=1.0):
        a = np.radians(np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))[1])
        return np.stack([np.sin(a), 0 * a, np.cos(a)], -1)


def build_body():
    g = Geo()
    T = Tube()
    U, W = np.meshgrid(np.linspace(0, BODY_LEN, 160), np.linspace(-180, 180, 25), indexing='ij')
    g.add(T.pt(U, W).reshape(-1, 3), [f[::-1] for f in grid_faces(160, 25)], SKIN, 0, 0, 0, True)
    s, row = .15, 0
    while s < BODY_LEN - 1.0:
        r = float(body_radius(s))
        L = .62 * r + .08
        cnt = 6
        for sgn in (1, -1):
            for i in range(cnt):
                v = 10 + (i + (.5 if row % 2 else 0)) * 22.5
                if v > 128:
                    continue
                dv = 13.5
                big = 1.15 if i > 2 else 1.0
                panel(g, T, [(s, v * sgn), (s + L * .42, (v + dv) * sgn), (s + L * 1.25 * big, v * sgn), (s + L * .42, (v - dv) * sgn)],
                      (.01, .10 * r), .030 * r + .004, .75 if (i + row) % 3 else 1.0, 2, sides=(.0, 1, 1, .0))
        s += L * .62
        row += 1
    # belly shields
    s = .1
    while s < BODY_LEN - 1.2:
        r = float(body_radius(s)); L = .55 * r + .06
        panel(g, T, [(s, 126), (s, 234), (s + L * 1.2, 230), (s + L * 1.2, 130)], (.02, .10 * r), .035 * r, .9, 5, sides=(0, .5, 1.2, .5))
        s += L
    # dorsal blades
    s, i = .5, 0
    while s < BODY_LEN - .6:
        r = float(body_radius(s))
        L = (1.05 if i % 2 == 0 else .7) * (r + .12)
        z = r * .97
        blade(g, [(0, s, z - .05), (0, s + L * .38, z + L * .55), (0, s + L * 1.25, z + L * 1.05)], [.24 * L, .17 * L, .004], [.07 * L, .05 * L, .003], (1, 0, 0), 1.25, .16, n=9)
        s += .42 * (r + .15)
        i += 1
    return g


def build_whiskers():
    """Two long nose whiskers and two shorter ones, head space; along + flex drive the lash."""
    g = Geo()
    def side(g):
        cone(g, [(.52, -2.55, .22), (1.05, -2.75, .55), (1.75, -2.2, .95), (2.5, -1.2, .80), (3.3, -.1, .95), (4.2, 1.1, 1.5)],
             [.045, .04, .032, .024, .015, .004], (0, 0, 1), 6, 46, NEON, 1.0, np.repeat(np.linspace(.95, .8, 46), 6), 1.0)
        cone(g, [(.60, -2.2, .05), (1.1, -2.2, -.05), (1.65, -1.6, -.2), (2.2, -.8, -.1), (2.8, .1, .2)],
             [.04, .035, .028, .018, .004], (0, 0, 1), 6, 34, NEON, 1.0, .8, .8)
    g.mirrored(side)
    return g


# ------------------------------------------------------------------ the maw: giant fangs closing round the viewer
# camera space: x right, y forward, z up; the seam lies at depth MAW_D and bends towards the viewer at the sides
MAW_D, MAW_HINGE = 1.6, A(0, -1.25, 0)
_sx = [0, .17, .36, .50, .70, .86, 1.06, 1.22, 1.42, 1.58, 1.80, 1.98, 2.2]     # seam corners: even = tip of an upper fang
_sz = [-.16, .33, -.52, .30, -.30, .42, -.44, .26, -.30, .40, -.46, .30, -.3]
SEAM = np.array([(-x + .05, z * .94 + .02) for x, z in zip(_sx[:0:-1], _sz[:0:-1])] + [(x + .05, z) for x, z in zip(_sx, _sz)])


def seam_curve(n=16):
    """Seam sampled densely; every flank bows a little so the fangs look like sabres. Shared by both halves."""
    out = []
    for i in range(len(SEAM) - 1):
        a, b = SEAM[i], SEAM[i + 1]
        t = np.linspace(0, 1, n)[:-1, None]
        bow = np.sin(t * pi) * .020 * (1 if i % 2 else -.55)
        out.append(a + (b - a) * t + np.hstack([bow, bow * 0]))
    return np.vstack(out + [SEAM[-1:]])


def maw_depth(x, z):
    return MAW_D - .34 * np.abs(x / 1.4) ** 2.2 - .16 * np.clip(np.abs(z) - .45, 0, 3) ** 1.6


def build_maw(up):
    """One half (up = +1 or -1). The backing plates follow the seam exactly, so the closed maw is watertight."""
    g = Geo()
    GUM = .62
    C = SEAM
    D = seam_curve()
    pos = lambda x, z, lift=0.0: np.stack([x, maw_depth(x, z) - lift, z], -1)
    # watertight backing with a slight overlap past the seam
    k = np.linspace(0, 1, 8)
    Z = (D[:, 1] - up * .025)[:, None] * (1 - k) + up * 1.0 * k
    X = np.repeat(D[:, :1], 8, 1)
    g.add(pos(X, Z, -.05).reshape(-1, 3), grid_faces(len(D), 8), SKIN)
    # palate / floor with ridges bending over the viewer
    nz = 60
    zz = np.linspace(GUM - .05, 4.2, nz)
    xx = np.linspace(C[0, 0] - .2, C[-1, 0] + .2, 41)
    Xg, Zg = np.meshgrid(xx, zz, indexing='ij')
    q = (Zg * 3.1 - .55 * np.abs(Xg) ** 1.5) % 1
    r = (np.abs(q - .5) * 2) ** 5
    g.add(pos(Xg, up * Zg, .10 + .13 * r).reshape(-1, 3), grid_faces(len(xx), nz), FLESH, (.02 + .62 * r).reshape(-1), 0, 0, True)
    tips = [i for i in range(len(C)) if (C[i, 1] < 0) == (up > 0)]
    for i in tips:
        x1, z1 = C[i]
        xl, zl = C[i - 1] if i > 0 else (C[i, 0] - .2, .3 * up)
        xr, zr = C[i + 1] if i < len(C) - 1 else (C[i, 0] + .2, .3 * up)
        n = 26
        t = np.linspace(0, 1, n)
        z = up * GUM + (z1 - up * GUM) * t

        def flank(xo, zo, i0):
            seg = D[max(0, i0) * 15:max(0, i0) * 15 + 16] if 0 <= i0 < len(C) - 1 else np.array([[xo, zo], [x1, z1]])
            seg = seg[np.argsort(seg[:, 1])]
            x = np.interp(z, seg[:, 1], seg[:, 0])
            return np.where((z - zo) * up > 0, xo, x)
        L, Rr = flank(xl, zl, i - 1), flank(xr, zr, i)
        mid = (L + Rr) / 2; hw = (Rr - L) / 2
        inset = np.minimum(.016 + .05 * np.exp(-(t / .12) ** 2), hw * .5)        # shoulders draw in at the gum
        hw = np.maximum(hw - .004 - .035 * np.exp(-((t - .02) / .10) ** 2), .0005)
        s = np.minimum(.010, hw * .5)                    # lit cutting edge
        h = np.minimum(hw, .17)
        # facets: edge, lit bevel, cheek, ridge, cheek, lit bevel, edge
        prof_ = [(-hw, 0 * h), (-hw + s, .22 * h), (-.46 * hw, .92 * h), (-.025 * hw - .0008, 1.22 * h), (.025 * hw + .0008, 1.22 * h), (.46 * hw, .92 * h), (hw - s, .22 * h), (hw, 0 * h)]
        V = np.stack([pos(mid + a, z, b + .01) for a, b in prof_], 1)
        fs = [f if up > 0 else f[::-1] for f in grid_faces(n, 8)]
        ms = [(MAWEDGE if (q % 7) in (0, 3, 6) else MAWFANG) for q in range(len(fs))]
        gl = np.repeat((.45 + .55 * t)[:, None], 8, 1)
        gl[:, 3:5] = (.10 + .45 * t**2)[:, None]            # faint blade ridge
        g.add(V.reshape(-1, 3), fs, ms, gl.reshape(-1), 0, np.repeat(t, 8))
        # gum collar biting into the root
        a = np.linspace(-1, 1, 11)
        for j, (dz, rr) in enumerate([(.0, .042), (.075, .052)]):
            cuff = pos(mid[0] + (Rr - L)[0] / 2 * a, up * (GUM + dz - .05 * (1 - a**2)), .05 + .12 * np.sqrt(np.clip(1 - a**2, 0, 1)))
            tube(g, cuff, rr, .16, FLESH, 7, 20)
    # the seam itself
    P = pos(D[:, 0], D[:, 1], .012)
    d = unit(np.gradient(P, axis=0)); q = np.cross(d, A(0, 1, 0))
    w = .0050
    V = np.stack([P + q * w, P - A(0, w, 0), P - q * w, P + A(0, w, 0)], 1)
    g.add(V.reshape(-1, 3), grid_faces(len(P), 4, True), SEAMM, 1.0 if up > 0 else .40)
    return g


def build_burst(n=140):
    """Sparks struck from the seam when the jaws slam shut: (geometry, start, velocity, size), camera space."""
    r = np.random.default_rng(11)
    g = build_sparks(n)
    D = seam_curve()
    i = r.integers(0, len(D), n)
    p = np.stack([D[i, 0], maw_depth(D[i, 0], D[i, 1]) - .22, D[i, 1]], 1)
    a = r.uniform(0, 2 * pi, n); k = r.uniform(.8, 4.6, n)
    v = np.stack([np.cos(a) * k, -r.uniform(.2, 1.6, n), np.sin(a) * k + .6], 1)
    return g, p, v, r.uniform(.4, 1.3, n)


def build_sparks(n=170):
    """Stretched embers, unit streaks along -Y; placed every frame by the rig."""
    g = Geo()
    for i in range(n):
        V = A([0, -.5, 0], [.5, .25, 0], [0, .25, .5], [-.5, .25, 0], [0, .25, -.5], [0, .5, 0])
        g.add(V, [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4), (5, 1, 2), (5, 2, 3), (5, 3, 4), (5, 4, 1)], NEON, 1.2)
    return g
