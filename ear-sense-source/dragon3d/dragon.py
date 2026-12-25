"""Neon ryu: scene, materials, rig, choreography and rendering (Blender 4.5, headless).

Everything at once: bash build.sh. By hand:

  blender -b --factory-startup -P dragon.py -- still front,q,side,low,mouth,closed,maw,maw2 [w h samples]
  blender -b --factory-startup -P dragon.py -- shot bite p 0 34 [samples] [trail 0/1] [scale]
then: python export.py frames bite p   and, when all four sets exist,   python export.py sheets
Shots are the classes Bite and Play below (key tracks by frame); geometry is in dragon_model.py, grading in post.py.
"""
import bpy, sys, os, time, json
import numpy as np
from math import pi, sin, cos, radians, degrees
from mathutils import Matrix, Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dragon_model as dm
from dragon_model import A, unit, crom, Geo, grid_faces

RAW = os.path.join(HERE, 'work')


# ------------------------------------------------------------------ materials
def nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = False
    t = m.node_tree
    t.nodes.clear()
    out = t.nodes.new('ShaderNodeOutputMaterial')
    return m, t, out


def attr(t, name):
    n = t.nodes.new('ShaderNodeAttribute'); n.attribute_name = name
    return n.outputs['Fac']


def math(t, op, a, b=0.0, c=0.0, clamp=False):
    n = t.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, v in enumerate((a, b, c)):
        if hasattr(v, 'node'):
            t.links.new(v, n.inputs[i])
        else:
            n.inputs[i].default_value = v
    return n.outputs[0]


def ramp(t, fac, stops):
    n = t.nodes.new('ShaderNodeValToRGB')
    el = n.color_ramp.elements
    while len(el) < len(stops):
        el.new(.5)
    for e, (p, c) in zip(el, stops):
        e.position = p; e.color = (*c, 1)
    t.links.new(fac, n.inputs[0])
    return n.outputs[0]


def emission(t, col, strength):
    n = t.nodes.new('ShaderNodeEmission')
    if hasattr(col, 'node'):
        t.links.new(col, n.inputs[0])
    else:
        n.inputs[0].default_value = (*col, 1)
    if hasattr(strength, 'node'):
        t.links.new(strength, n.inputs[1])
    else:
        n.inputs[1].default_value = strength
    return n.outputs[0]


def add(t, a, b):
    n = t.nodes.new('ShaderNodeAddShader')
    t.links.new(a, n.inputs[0]); t.links.new(b, n.inputs[1])
    return n.outputs[0]


def principled(t, base, rough, metal=0.0, spec=.5, coat=0.0, sss=0.0):
    n = t.nodes.new('ShaderNodeBsdfPrincipled')
    if hasattr(base, 'node'):
        t.links.new(base, n.inputs['Base Color'])
    else:
        n.inputs['Base Color'].default_value = (*base, 1)
    n.inputs['Roughness'].default_value = rough
    n.inputs['Metallic'].default_value = metal
    n.inputs['Specular IOR Level'].default_value = spec
    n.inputs['Coat Weight'].default_value = coat
    n.inputs['Coat Roughness'].default_value = .08
    return n.outputs[0]


CTRL = {}   # animated Value nodes: neon, throat, eye, pulse, rim


def ctrl(t, name, v=1.0):
    n = t.nodes.new('ShaderNodeValue'); n.outputs[0].default_value = v
    CTRL.setdefault(name, []).append(n)
    return n.outputs[0]


def set_ctrl(name, v):
    for n in CTRL.get(name, []):
        n.outputs[0].default_value = v


def relief(t, shader, scale, strength, stretch=(1, 1, 1)):
    """Procedural bump on the principled node behind `shader`."""
    co = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch
    nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 3
    bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = .05
    t.links.new(co.outputs['Object'], mp.inputs[0]); t.links.new(mp.outputs[0], nz.inputs['Vector'])
    t.links.new(nz.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], shader.node.inputs['Normal'])
    return shader


def make_materials():
    mats = []
    # lacquer, black with a deep red fresnel rim
    for name, base, rough, rim in (('black', (.010, .005, .006), .22, .16), ('skin', (.005, .002, .003), .38, .08)):
        m, t, out = nodes(name)
        b = principled(t, base, rough, .55, .7, .22 if name == 'black' else .0)
        b.node.inputs['Specular Tint'].default_value = (1, .22, .22, 1)
        lw = t.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5
        f = math(t, 'POWER', lw.outputs['Facing'], 3.2)
        e = emission(t, (1, .012, .03), math(t, 'MULTIPLY', math(t, 'MULTIPLY', f, rim), ctrl(t, 'rim')))
        t.links.new(add(t, b, e), out.inputs[0])
        mats.append(m)
    black, skin = mats
    # neon trim
    m, t, out = nodes('neon')
    g = attr(t, 'glow')
    s = attr(t, 'along')
    k = math(t, 'MULTIPLY', g, ctrl(t, 'neon'))
    col = ramp(t, math(t, 'MULTIPLY', k, .5), [(0, (.8, .0, .006)), (.35, (1, .006, .014)), (.65, (1, .015, .025)), (1, (1, .10, .10))])
    t.links.new(emission(t, col, math(t, 'MULTIPLY', math(t, 'POWER', k, 1.9), 2.3)), out.inputs[0])
    neon = m
    # fangs: polished bone, burning at the gum
    def bone(name, k):
        m, t, out = nodes(name)
        s = attr(t, 'along')
        base = ramp(t, s, [(0, (.10, .004, .004)), (.18, (.35 * k, .12 * k, .10 * k)), (.45, (.80 * k, .60 * k, .52 * k)), (1, (1 * k, .92 * k, .84 * k))])
        b = relief(t, principled(t, base, .20, .0, .8, .8), 9, .28, (3, 3, .5))
        lw = t.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5
        f = math(t, 'POWER', lw.outputs['Facing'], 2.4)
        e1 = emission(t, (1, .012, .02), math(t, 'MULTIPLY', math(t, 'MULTIPLY', f, .9), ctrl(t, name + 'rim')))
        e2 = emission(t, ramp(t, s, [(0, (.18, .0, .003)), (.30, (.24, .03, .025)), (.65, (.52, .34, .29)), (1, (1, .88, .80))]), math(t, 'MULTIPLY', ctrl(t, name), .55))
        t.links.new(add(t, b, add(t, e1, e2)), out.inputs[0])
        return m
    fang = bone('fang', 1.0)
    m, t, out = nodes('mawfang')
    s = attr(t, 'along')
    b = principled(t, ramp(t, s, [(0, (.012, .001, .001)), (.5, (.08, .03, .025)), (1, (.40, .30, .26))]), .24, .0, .8, 1.0)
    lw = t.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5
    f = math(t, 'POWER', lw.outputs['Facing'], 2.0)
    e1 = emission(t, (1, .008, .016), math(t, 'MULTIPLY', math(t, 'MULTIPLY', f, 1.0), ctrl(t, 'mawfangrim')))
    # cel light: the flank facing left catches it, the other falls into black
    ge = t.nodes.new('ShaderNodeNewGeometry'); sx = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(ge.outputs['Normal'], sx.inputs[0])
    cel = math(t, 'ADD', math(t, 'MULTIPLY', math(t, 'POWER', math(t, 'ADD', math(t, 'MULTIPLY', sx.outputs[0], -.5), .5, clamp=True), 2.2), 2.6), .04)
    e2 = emission(t, ramp(t, s, [(0, (.03, 0, .001)), (.35, (.10, .004, .005)), (.7, (.50, .15, .12)), (1, (1, .74, .62))]), math(t, 'MULTIPLY', math(t, 'MULTIPLY', ctrl(t, 'mawfang'), 1.1), cel))
    t.links.new(add(t, b, add(t, e1, e2)), out.inputs[0])
    mawfang = m
    m, t, out = nodes('seam')
    k = math(t, 'MULTIPLY', attr(t, 'glow'), ctrl(t, 'seam'))
    col = ramp(t, math(t, 'MULTIPLY', k, .2), [(0, (.9, .0, .008)), (.3, (1, .02, .03)), (1, (1, .55, .45))])
    t.links.new(emission(t, col, math(t, 'MULTIPLY', k, 2.5)), out.inputs[0])
    seam = m
    m, t, out = nodes('mawedge')
    k = math(t, 'MULTIPLY', attr(t, 'glow'), ctrl(t, 'mawedge'))
    t.links.new(emission(t, (1, .010, .02), math(t, 'MULTIPLY', k, 1.6)), out.inputs[0])
    mawedge = m
    # eye
    m, t, out = nodes('eye')
    g = attr(t, 'glow')
    col = ramp(t, math(t, 'MULTIPLY', g, .75), [(0, (1, .01, .01)), (.45, (1, .05, .03)), (.75, (1, .35, .12)), (1, (1, .80, .50))])
    t.links.new(emission(t, col, math(t, 'MULTIPLY', math(t, 'MULTIPLY', g, 7.0), ctrl(t, 'eye'))), out.inputs[0])
    eye = m
    m, t, out = nodes('pupil')
    t.links.new(emission(t, (.02, 0, 0), 1.0), out.inputs[0])
    pupil = m
    # wet mouth parts
    def flesh(name, c0, c1, k, rough):
        m, t, out = nodes(name)
        g = attr(t, 'glow')
        b = relief(t, principled(t, c0, rough, 0, .8, .5), 11, .55)
        col = ramp(t, math(t, 'MULTIPLY', math(t, 'MULTIPLY', g, ctrl(t, 'throat')), .5), [(0, (.10, 0, .004)), (.3, c1), (.65, (1, .03, .02)), (1, (1, .30, .14))])
        kk = math(t, 'MULTIPLY', math(t, 'POWER', math(t, 'MULTIPLY', g, ctrl(t, 'throat')), 1.6), k)
        t.links.new(add(t, b, emission(t, col, kk)), out.inputs[0])
        return m
    tongue = flesh('tongue', (.20, .008, .014), (.9, .01, .02), .75, .22)
    fl = flesh('flesh', (.07, .003, .006), (.8, .008, .018), 1.1, .25)
    throat = flesh('throat', (.10, .003, .008), (1, .015, .02), 4.0, .3)
    return [black, neon, fang, eye, pupil, tongue, fl, throat, skin, mawfang, seam, mawedge]


def make_world():
    w = bpy.data.worlds.new('studio'); bpy.context.scene.world = w
    w.use_nodes = True
    t = w.node_tree; t.nodes.clear()
    out = t.nodes.new('ShaderNodeOutputWorld')
    tc = t.nodes.new('ShaderNodeTexCoord')
    sp = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Generated'], sp.inputs[0])
    x, y, z = sp.outputs

    def box(v, c, w, soft):
        n = t.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'
        t.links.new(math(t, 'ABSOLUTE', math(t, 'SUBTRACT', v, c)), n.inputs[0])
        n.inputs[1].default_value = w; n.inputs[2].default_value = w + soft
        n.inputs[3].default_value = 1; n.inputs[4].default_value = 0
        return n.outputs[0]

    def lamp(fs, col, k):
        m = fs[0]
        for f in fs[1:]:
            m = math(t, 'MULTIPLY', m, f)
        n = t.nodes.new('ShaderNodeBackground'); n.inputs[0].default_value = (*col, 1)
        t.links.new(math(t, 'MULTIPLY', m, k), n.inputs[1])
        return n.outputs[0]
    lamps = [
        lamp([box(z, .62, .07, .05), box(y, -.6, .45, .2)], (1, .55, .55), .8),        # thin overhead strip, front
        lamp([box(x, .80, .06, .05), box(z, .1, .5, .3)], (1, .02, .03), 2.4),          # right red column
        lamp([box(x, -.80, .06, .05), box(z, .1, .5, .3)], (1, .02, .04), 2.4),         # left red column
        lamp([box(z, -.75, .12, .15)], (1, .02, .02), 1.6),                             # floor glow
        lamp([box(y, .75, .15, .15), box(z, .35, .3, .3)], (.8, .02, .06), 1.0),       # back rim
        lamp([box(x, .0, 9, 1)], (.05, .012, .02), .35),
    ]
    s = lamps[0]
    for l in lamps[1:]:
        s = add(t, s, l)
    n = t.nodes.new('ShaderNodeMixShader')
    t.links.new(ctrl(t, 'world'), n.inputs[0])
    t.links.new(s, n.inputs[2])
    t.links.new(n.outputs[0], out.inputs[0])


# ------------------------------------------------------------------ mesh helpers
class Part:
    def __init__(self, name, geo, mats):
        V, F, M, S, G, X, L = geo.arrays()
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(v) for v in V], [], F)
        for m in mats:
            me.materials.append(m)
        me.polygons.foreach_set('material_index', M.astype(np.int32))
        me.polygons.foreach_set('use_smooth', S)
        for nm, a in (('glow', G), ('along', L)):
            at = me.attributes.new(nm, 'FLOAT', 'POINT'); at.data.foreach_set('value', a.astype(np.float32))
        me.update()
        self.V, self.G, self.X, self.L = V, G, X, L
        self.me = me
        self.ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(self.ob)

    def verts(self, V):
        self.me.vertices.foreach_set('co', np.asarray(V, np.float32).ravel())
        self.me.update()

    def glow(self, g):
        self.me.attributes['glow'].data.foreach_set('value', np.asarray(g, np.float32))


def np_mat(M):
    return np.array(M)


def xf(M, V):
    M = np.array(M)
    return V @ M[:3, :3].T + M[:3, 3]


def rot(rx=0, ry=0, rz=0):
    return Euler((radians(rx), radians(ry), radians(rz)), 'XYZ').to_matrix().to_4x4()


def about(M, p):
    return Matrix.Translation(Vector(p)) @ M @ Matrix.Translation(-Vector(p))


# ------------------------------------------------------------------ rig
class Rig:
    MEM_U = np.linspace(5.0, 8.7, 41)
    MEM_K = 9

    def __init__(self, body=True):
        self.mats = make_materials()
        self.head = Part('head', dm.build_head(), self.mats)
        self.jaw = Part('jaw', dm.build_jaw(), self.mats)
        self.tongue = Part('tongue', dm.build_tongue(), self.mats)
        self.throat = Part('throat', dm.build_throat(), self.mats)
        self.whisk = Part('whiskers', dm.build_whiskers(), self.mats)
        self.body = Part('body', dm.build_body(), self.mats)
        self.maw_u = Part('maw_u', dm.build_maw(1), self.mats)
        self.maw_l = Part('maw_l', dm.build_maw(-1), self.mats)
        g, self.b_p, self.b_v, self.b_k = dm.build_burst()
        self.bu = Part('burst', g, self.mats)
        l = bpy.data.lights.new('throat', 'POINT'); l.color = (1, .035, .02); l.shadow_soft_size = .15
        self.lamp = bpy.data.objects.new('throat_lamp', l); bpy.context.scene.collection.objects.link(self.lamp)
        self.sp = Part('sparks', dm.build_sparks(), self.mats)
        r = np.random.default_rng(3)
        self.sp0 = np.stack([r.uniform(-1, 1, 170), r.uniform(0, 1, 170), r.uniform(-1, 1, 170), r.uniform(.4, 1.4, 170)], 1)
        g = Geo()
        n = len(self.MEM_U) * self.MEM_K
        gl = np.array([.72, .30, .06, .04, .05, .10])[np.arange(len(self.MEM_U)) % 6][:, None] * np.ones((1, self.MEM_K))
        fs = grid_faces(len(self.MEM_U), self.MEM_K)
        for q in range(2):
            g.add(np.random.rand(n, 3), fs if q else [f[::-1] for f in fs], dm.FLESH, gl.ravel(), 0, 0, True)
        self.mem = Part('membrane', g, self.mats)

    def pose(self, head, jaw=0.0, upper=0.0, t=0.0, tongue=0.0, wave=1.0, wind=(0, 0, 0), spine=None, tongue_x=0.0):
        """head: 4x4 world matrix of the skull; jaw/upper: opening angles in degrees;
        wind: push on loose parts in head space; spine: world control points continuing the neck."""
        H = head @ about(rot(rx=-upper), dm.HINGE)     # skull tips back
        J = head @ about(rot(rx=jaw), dm.HINGE)
        wind = np.asarray(wind, float)
        for part, M, amp in ((self.head, H, .16), (self.jaw, J, .10)):
            X = part.X[:, None]
            V = part.V
            ph = t * 13 + V[:, 1] * 1.6 + np.sign(V[:, 0]) * .8 + V[:, 2] * 1.3
            d = np.stack([np.sin(ph) * amp, np.cos(ph * .8) * amp * .5, np.cos(ph) * amp], -1) * wave
            part.verts(V + X * (d + wind))
            part.ob.matrix_world = M
        # whiskers lash like whips
        V = self.whisk.V; L = self.whisk.L[:, None]
        sg = np.sign(V[:, 0:1])
        ph = t * 11 - L * 6.5 + (sg > 0) * .9
        d = np.concatenate([sg * np.sin(ph * .9 + 1) * .30, np.cos(ph) * .15, np.sin(ph) * .75], 1) * L**1.1 * wave
        self.whisk.verts(V + d + wind * 1.8 * L**1.3)
        self.whisk.ob.matrix_world = H
        # tongue
        V = self.tongue.V.copy(); a = self.tongue.X
        V[:, 2] += a * (.30 * np.sin(t * 9) * .5 + tongue) + .12 * np.sin(t * 9 - self.tongue.L * 4) * self.tongue.L
        V[:, 0] += a * tongue_x
        self.tongue.verts(V); self.tongue.ob.matrix_world = J
        self.throat.ob.matrix_world = head
        self.lamp.location = xf(head, A([0, .45, .10]))[0]
        # cheek membrane between the lips
        up = dm.UP.pt(self.MEM_U, 4.9) * A(.92, 1, 1) + A(0, 0, .03)
        uy = up[:, 1]
        lo = dm.LOW.pt(np.interp(uy, [s[0] for s in dm.LOW_SEC], range(len(dm.LOW_SEC))), 1.9) * A(.92, 1, 1)
        up = xf(H, up); lo = xf(J, lo)
        k = np.linspace(0, 1, self.MEM_K)[None, :, None]
        P = up[:, None] * (1 - k) + lo[:, None] * k
        gap = np.linalg.norm(up - lo, axis=1)[:, None, None]
        R = np.array(head)[:3, :3]
        pinch = 4 * k * (1 - k)
        fr = np.linspace(1, 0, len(self.MEM_U))[:, None, None]
        P = P + pinch * gap * (fr * .50 * R[:, 1] - .10 * R[:, 0] * 1.0)
        Pm = xf(head @ Matrix.Diagonal((-1, 1, 1, 1)) @ head.inverted(), P.reshape(-1, 3))
        self.mem.verts(np.vstack([P.reshape(-1, 3), Pm]))
        # body along the spine
        if spine is not None:
            self.bend(head, spine)
        self.H, self.J = H, J

    def show(self, on):
        for p in (self.head, self.jaw, self.tongue, self.throat, self.whisk, self.body, self.mem):
            p.ob.hide_render = not on

    def sparks(self, t, size, v, spread=1.0):
        """Embers streaming past the viewer; v = speed, which also stretches them."""
        self.sp.ob.hide_render = size <= 0.01
        if size <= 0.01:
            return
        x, y, z, k = self.sp0.T
        self.sp_y = getattr(self, 'sp_y', 0.0) + v * max(0.0, t - getattr(self, 'sp_t', t)); self.sp_t = t
        Y = (y * 26 - self.sp_y * k) % 26 + .6
        X = np.sign(x) * (.25 + np.abs(x) * .75) * (1.2 + Y * .75) * spread + .25 * np.sin(t * 6 * k + x * 9)
        Z = z * (1.4 + Y * .75) * (1 if spread == 1 else .85) + .25 * np.cos(t * 5 * k + z * 9)
        P = np.stack([X, Y, Z], 1)[:, None]
        w = (.030 * size * k * np.clip(Y / 7, .12, 1.3))[:, None, None]          # slim near the lens
        U = self.sp.V.reshape(170, 6, 3) * np.concatenate([w, w * 0 + .10 + .035 * v * .6 * k[:, None, None], w], -1)
        self.sp.verts((P + U).reshape(-1, 3))

    def burst(self, cam, dt, roll=0.0):
        """Impact sparks, dt seconds after the snap."""
        life = 1 - dt / .42
        self.bu.ob.hide_render = not (0 <= dt < .42)
        if self.bu.ob.hide_render:
            return
        n = len(self.b_k)
        drag = (1 - np.exp(-4.5 * dt)) / 4.5
        P = self.b_p + self.b_v * drag + A(0, 0, -2.2) * dt**2
        d = unit(self.b_v * np.exp(-4.5 * dt) + A(0, 0, -4.4) * dt)
        q = unit(np.cross(d, A(0, 1, 0))); b = np.cross(d, q)
        U = self.bu.V.reshape(n, 6, 3)
        w = (.0062 * self.b_k * life ** .7)[:, None, None]
        l = ((.03 + .035 * np.linalg.norm(self.b_v, axis=1) * np.exp(-4.5 * dt)) * self.b_k)[:, None, None]
        V = P[:, None] + U[..., :1] * w * q[:, None] + U[..., 1:2] * l * d[:, None] + U[..., 2:] * w * b[:, None]
        self.bu.verts(V.reshape(-1, 3))
        self.bu.ob.matrix_world = cam @ rot(rz=roll) @ rot(rx=-90)

    def maw(self, cam, angle, roll=0.0, scale=1.0):
        """Giant fangs in camera space; angle = half gape in degrees (0 = shut); cam None hides them."""
        for p, sg in ((self.maw_u, 1), (self.maw_l, -1)):
            p.ob.hide_render = cam is None
            if cam is not None:
                local = about(rot(rx=sg * angle), dm.MAW_HINGE)
                p.ob.matrix_world = cam @ rot(rz=roll) @ rot(rx=-90) @ Matrix.Scale(scale, 4) @ local

    def bend(self, head, ctrl_pts):
        """Neck starts inside the skull and follows the control points (world space)."""
        R = np.array(head)
        p0 = xf(R, A([0, 1.15, .30])[None])[0]; p1 = xf(R, A([0, 2.1, .32])[None])[0]
        P = np.vstack([p0, p1, ctrl_pts])
        c = crom(P, 700)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        S = np.linspace(0, min(s[-1], dm.BODY_LEN), 420)
        if s[-1] < dm.BODY_LEN:
            S = np.linspace(0, dm.BODY_LEN, 420)
        c = np.stack([np.interp(S, s, c[:, i]) for i in range(3)], 1)
        over = np.clip(S - s[-1], 0, None)
        T = unit(np.gradient(c, axis=0) + 1e-9)
        T[S > s[-1]] = T[np.searchsorted(S, s[-1]) - 2]
        c = c + over[:, None] * T
        # parallel transport of the skull's up vector
        N = np.zeros_like(T); up = R[:3, 2]
        for i in range(len(T)):
            up = unit(up - up.dot(T[i]) * T[i]); N[i] = up
        B = np.cross(T, N)          # right
        V = self.body.V
        y = V[:, 1]
        f = np.clip(y / S[-1] * (len(S) - 1), 0, len(S) - 1.001)
        i = f.astype(int); w = (f - i)[:, None]
        L = lambda a: a[i] * (1 - w) + a[i + 1] * w
        self.body.verts(L(c) + L(B) * V[:, 0:1] * -1 * -1 + L(N) * V[:, 2:3])


# ------------------------------------------------------------------ render
def setup(w, h, samples):
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.film_transparent = True
    sc.eevee.taa_render_samples = samples
    sc.eevee.use_raytracing = False
    sc.eevee.use_shadows = True
    sc.view_settings.view_transform = 'Raw'
    sc.render.image_settings.file_format = 'OPEN_EXR'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.color_depth = '16'
    make_world()
    cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam)
    sc.collection.objects.link(co); sc.camera = co
    cam.clip_start = .02; cam.clip_end = 200
    return sc, co


def light(name, kind, loc, energy, col, size=1.0, target=(0, 0, 0)):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = col
    if kind == 'AREA':
        l.size = size
    else:
        l.shadow_soft_size = size
    o = bpy.data.objects.new(name, l); o.location = loc
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def lights():
    """Directional rig, so the look does not depend on where the dragon is."""
    def sun(d, k, col, soft=6, spec=.6):
        l = bpy.data.lights.new('sun', 'SUN'); l.energy = k; l.color = col; l.angle = radians(soft); l.specular_factor = spec
        o = bpy.data.objects.new('sun', l)
        o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.scene.collection.objects.link(o)
    sun((.5, .75, -.75), 1.5, (1, .80, .74), 20, .3)
    sun((-1, .25, -.1), 2.2, (1, .02, .03), 10)
    sun((1, -.1, .5), 1.8, (1, .01, .03), 10)
    sun((0, -.8, -.6), 2.4, (1, .02, .04), 10)


def aim(cam, loc, target, fov, roll=0.0, portrait=True):
    cam.location = loc
    q = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    cam.matrix_world = Matrix.Translation(Vector(loc)) @ q @ rot(rz=roll)
    cam.data.sensor_fit = 'VERTICAL'
    cam.data.angle = radians(fov)


def grab(path):
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1]


def still(name, w, h, samples):
    sc, cam = setup(w, h, samples); lights()
    rig = Rig()
    M = Matrix.Identity(4)
    neck = A([0, 3, .0], [.8, 5, -.6], [1.2, 8, .2], [-1, 11, 1], [-2, 16, 0])
    views = {
        'front': ((0, -10, 1.9), (0, 0, 1.0), 44), 'q': ((-5.6, -7.2, 1.0), (0, -.2, .55), 42),
        'side': ((-10, -1.0, .6), (0, -.6, .6), 42), 'low': ((1.5, -7, -2.6), (0, 0, .5), 45),
        'mouth': ((0, -4.6, -.1), (0, 0, -.1), 60), 'closed': ((-4, -8, .8), (0, 0, .5), 42),
        'maw': None, 'maw2': None,
    }
    for v in name.split(','):
        set_ctrl('mawfang', .1); set_ctrl('mawfangrim', .5); set_ctrl('seam', 2.0)
        jaw, upper = (0, 0) if v == 'closed' else (40, 8)
        rig.pose(M, jaw, upper, .3, spine=neck)
        if v.startswith('maw'):
            aim(cam, (0, 0, 0), (0, 1, 0), 60)
            rig.maw(cam.matrix_world, 0 if v == 'maw' else 14)
            rig.show(False)
        else:
            rig.maw(None, 0); rig.show(True)
            loc, tgt, fov = views[v]
            aim(cam, loc, tgt, fov if h > w else fov * .75)
        t0 = time.time()
        a = grab(os.path.join(RAW, f'tmp_still{os.getpid()}.exr'))
        np.save(os.path.join(RAW, f'still_{v}.npy'), a)
        print('RENDERED', v, round(time.time() - t0, 2), 's')


# ------------------------------------------------------------------ choreography
class Keys:
    """Smooth key track: finite-difference tangents, flat outside. Values may be scalars or tuples."""

    def __init__(self, *kv):
        self.t = np.array([k[0] for k in kv], float)
        self.v = np.array([np.atleast_1d(k[1]) for k in kv], float)
        d = np.diff(self.v, axis=0) / np.diff(self.t)[:, None]
        m = np.zeros_like(self.v)
        if len(d) > 1:
            a = np.diff(self.t)[:, None]
            m[1:-1] = (d[:-1] * a[1:] + d[1:] * a[:-1]) / (a[1:] + a[:-1])
        self.m = m

    def __call__(self, t):
        t = float(np.clip(t, self.t[0], self.t[-1]))
        i = min(int(np.searchsorted(self.t, t, 'right')) - 1, len(self.t) - 2)
        h = self.t[i + 1] - self.t[i]; x = (t - self.t[i]) / h
        r = ((2 * x**3 - 3 * x**2 + 1) * self.v[i] + (x**3 - 2 * x**2 + x) * h * self.m[i]
             + (-2 * x**3 + 3 * x**2) * self.v[i + 1] + (x**3 - x**2) * h * self.m[i + 1])
        return float(r[0]) if len(r) == 1 else r


class Lin(Keys):
    def __call__(self, t):
        return float(np.interp(t, self.t, self.v[:, 0]))


ANCHOR = A(0, -1.2, -.25)      # centre of the open mouth, the point that is thrown at the camera


def head_at(P, pitch, yaw, roll):
    R = rot(rz=yaw) @ rot(rx=pitch) @ rot(ry=roll)
    p = A(*P) - np.array(R)[:3, :3] @ ANCHOR
    return Matrix.Translation(Vector(p)) @ R


def shake(f, amp):
    return A(sin(f * 7.1) + .6 * sin(f * 12.7 + 1), 0, cos(f * 8.3) + .6 * sin(f * 14.9)) * amp


class Bite:
    """Out of the dark, sway, lunge, inside the mouth, snap, jaws part again."""
    n, cover, close = 34, (23, 25), 11.6
    y = Keys((0, 17), (3, 13.5), (6, 8.6), (8, 7.4), (9.6, 8.6), (11, 6.2), (12.5, 3.3), (14, 2.1), (16, 1.5), (18, 1.05), (19.4, .95), (21, 1.8), (22.5, 3.0))
    x = Keys((0, -2.6), (3, -1.9), (6, .75), (8.2, .3), (10, -.1), (12, 0))
    z = Keys((0, -3.2), (3, -2.6), (6, -.9), (8, -.5), (9.6, -.1), (11.5, 0), (13, 0))
    pitch = Keys((0, 18), (4, 14), (8, 6), (9.6, 15), (11.2, -14), (13, -24), (15, -20), (18, -23), (22, -21))
    yaw = Keys((0, -46), (3, -36), (6, 24), (8.2, 8), (10, -4), (12, 0))
    roll = Keys((0, -18), (3, -14), (6, 15), (8.2, -8), (11, 6), (13, -5), (15, 3), (18, -3), (21, 0))
    jaw = Keys((0, 2), (5, 6), (8, 20), (9.6, 10), (11, 44), (13, 72), (15, 65), (17, 70), (19, 63), (22, 58))
    upper = Keys((0, 0), (8, 4), (9.6, 0), (11, 14), (13, 28), (15, 24), (17, 27), (19, 24), (22, 24))
    maw = Keys((18.6, 46), (19.8, 34), (21, 14), (22, .8), (22.4, 0), (25.4, 0), (27, 3), (29, 9.5), (31, 17), (33, 31))
    mawroll = 0.0
    gape = Keys((9.6, 1), (13, 1.55), (15.5, 2.15), (22, 2.2))       # landscape only: the mouth widens to swallow the wide frame
    maw_on = (18.6, 33)
    vis = Lin((0, 0), (1, .08), (2, .22), (4, .7), (6, 1), (32, 1), (33, 0))
    veil = Lin((0, 0), (2, .12), (8, .55), (11.5, .8), (13.5, 1), (25.3, 1), (25.4, 0))
    neon = Lin((0, .0), (2, .25), (5, 1), (9.6, 1.0), (11, 1.35), (14, 1.0))
    eyes = Lin((0, 4), (1, 14), (3, 4), (6, 1.3), (10, 1), (11, 1.7))
    throat = Keys((0, .2), (8, .5), (11, .9), (14, 1.0), (15.5, 1.35), (17, 1.05), (20, 1.8), (21.5, 1.5), (22.2, .5), (25, .4), (28, .8), (33, .8))
    seam = Lin((19, .5), (21, 1.5), (22, 9), (22.6, 9), (24, 2.2), (25, 1.6), (26.2, 5), (28, 1.6), (33, 1.0))
    fang = Lin((19, 1.0), (21, .5), (22, .05), (25, .02), (27, .45), (33, .8))
    sun = Lin((11.5, 1), (13.5, .30), (20, .30), (22, .10), (25, .05), (27.5, .55))
    kick = Lin((0, 0), (10.5, 0), (12, .05), (14, .015), (21.5, .0), (22, .11), (23, .05), (24.5, .0))
    sparks = Lin((2, 0), (6, .6), (11, 1.4), (14, .5), (18, .3), (21.5, 0))
    spark_v = Lin((0, 6), (9, 6), (11, 30), (14, 26), (15, 8))

    def head(self, f, wide):
        if not wide:
            return head_at((self.x(f), self.y(f), self.z(f)), self.pitch(f), self.yaw(f), self.roll(f))
        far = float(np.interp(f, [9.6, 13], [1.0, 0]))          # smaller and lower, so the horns stay in the wide frame
        H = head_at((self.x(f) * 2.2, self.y(f) + .8 * far, self.z(f) - .62 * far), self.pitch(f), self.yaw(f), self.roll(f))
        return H @ Matrix.Diagonal((self.gape(f), 1, 1, 1))

    def spine(self, f, H, wide):
        w = 1.7 if wide else 1.0
        p = np.array(H)[:3, 3]
        t = f / 24
        return np.array([[p[0] * .75 + 1.1 * w * sin(t * 7 + 1), p[1] + 4.6, p[2] * .6 - 1.6],
                         [2.4 * w * sin(t * 5 + 2.0), p[1] + 9, -2.2 + .6 * sin(t * 6)],
                         [-2.8 * w * sin(t * 5 + 1.4), p[1] + 14, 1.5],
                         [3.5 * w, p[1] + 21, 3.5], [-2 * w, p[1] + 30, 8]])

    def wind(self, f):
        v = (self.y(f + .8) - self.y(f - .8)) / 1.6      # loose parts trail behind the lunge
        return A(-(self.x(f + 1) - self.x(f - 1)) * .25, np.clip(-v * .55, -1.0, 1.3), -(self.z(f + 1) - self.z(f - 1)) * .2)


class Play:
    """S-shaped entrance, whip round, roar, swallow, slash open on a diagonal."""
    n, cover, close = 42, (32, 34), 27.6
    path = A([-15, 37, 10], [-8.6, 28, 9.5], [-1.0, 22, 8.6], [3.9, 17.5, 6.4], [1.8, 15, 3.4], [-2.9, 13.4, 1.4], [-2.5, 12, -2.7], [.4, 11.2, -4.7], [2.5, 11.4, -2.4], [0, 9.6, .3])
    u = Keys((0, .24), (3, .47), (6, .68), (9, .87), (11.5, .98), (13, 1.0))
    face = Keys((8.5, 0), (11.8, 1.08), (13.2, 1.0), (14, 1.0))
    # after the arrival: offsets of the mouth centre and angles facing the viewer
    x = Keys((11, 0), (13.5, -.3), (15.2, .15), (18, .35), (20.5, -.35), (23, .1), (25, -.6), (27, 0))
    y = Keys((11, 9.6), (13.5, 10.6), (15.2, 6.9), (17, 7.6), (20, 7.0), (22.5, 7.5), (25, 9.8), (26.5, 6.4), (28, 2.9), (29.2, 1.8), (30.4, 1.6), (32, 3.0))
    z = Keys((11, .3), (13.5, .5), (15.2, -.9), (19, -.6), (23, -.6), (25, 1.0), (27, .1), (28, 0))
    pitch = Keys((11, 4), (13.3, -16), (15.2, 17), (17, 8), (18.5, 13), (20.5, 6), (23, 10), (25, 20), (26.8, -16), (28.4, -26), (30, -21))
    yaw = Keys((11, 10), (13.5, -16), (15.2, 8), (18, 24), (20.8, -24), (23, 4), (25, 16), (27, 0))
    roll = Keys((11, -16), (13.5, 10), (15.2, -8), (18, 9), (20.8, -11), (23, 4), (25, 14), (27, 18), (30, 26))
    jaw = Keys((0, 12), (10, 16), (13.5, 2), (15.2, 62), (17, 52), (20, 58), (23, 44), (25, 10), (26.8, 50), (28.2, 72), (30, 64), (32, 60))
    upper = Keys((0, 2), (13.5, 0), (15.2, 16), (18, 9), (23, 8), (25, 0), (28, 28), (30, 24), (32, 24))
    maw = Keys((28.2, 48), (29.4, 34), (30.5, 13), (31.4, .8), (31.8, 0), (34.3, 0), (35.7, 3), (37.4, 9.5), (39.2, 18.5), (41, 34))
    mawroll = 24.0
    gape = Keys((25, 1), (27.6, 1.55), (29.2, 2.2), (32, 2.2))
    maw_on = (28.2, 41)
    vis = Lin((0, 0), (1, .25), (4, 1), (40, 1), (41, 0))
    veil = Lin((0, 0), (4, .3), (12, .5), (15, .62), (25, .7), (27, .85), (29, 1), (34.2, 1), (34.3, 0))
    neon = Lin((0, .7), (10, 1), (14, .8), (15.2, 1.55), (18, 1.2), (24, .9), (27, 1.4), (30, 1.0))
    eyes = Lin((0, 1.5), (14, .8), (15.2, 2.2), (24, 1), (26, 2))
    throat = Keys((0, .4), (13.5, .5), (15.2, 1.5), (17, 1.2), (19, 1.5), (21, 1.2), (23, 1.1), (25, .5), (27, 1.0), (29, 1.7), (30.6, 1.4), (31.4, .5), (34, .4), (37, .8), (41, .8))
    seam = Lin((28, .5), (30.5, 1.5), (31.4, 9), (32, 9), (33.3, 2.2), (34, 1.6), (35.2, 5), (37, 1.6), (41, 1.0))
    fang = Lin((28, 1.0), (30.5, .5), (31.4, .05), (34, .02), (36, .45), (41, .8))
    sun = Lin((27, 1), (28.5, .32), (30, .30), (31.4, .10), (34, .05), (36.5, .55))
    kick = Lin((0, 0), (14.4, 0), (15.2, .055), (18, .03), (22, .016), (24, 0), (27, .03), (29, .015), (31, 0), (31.4, .11), (32.4, .05), (34, 0))
    sparks = Lin((0, .3), (5, .8), (14, .6), (15.2, 1.6), (22, .9), (27, 1.4), (30, .3), (31, 0))
    spark_v = Lin((0, 8), (14, 6), (15.2, 34), (21, 16), (25, 6), (27, 34), (30, 10))

    def route(self, wide, f):
        P = self.path * (A(2.8, 1, .62) if wide else A(1, 1, 1))
        P = P.copy()
        k = np.arange(len(P)); w = np.clip((len(P) - 1 - k) / 2, 0, 1)
        P[:, 0] += .5 * np.sin(f / 24 * 6 + k * 1.3) * w * (1.6 if wide else 1)
        P[:, 2] += .4 * np.cos(f / 24 * 5 + k * 1.1) * w
        return crom(P, 500)

    def head(self, f, wide):
        c = self.route(wide, f)
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        at = lambda u: np.array([np.interp(u * L[-1], L, c[:, i]) for i in range(3)])
        u = self.u(f)
        p = at(u); d = unit(at(min(u + .02, 1.0)) - at(u - .02))
        self._c = c[L < u * L[-1] - 2.2]
        q1 = Vector(-d).to_track_quat('Y', 'Z')
        bank = Euler((0, radians(28 * sin(f * .75)), 0)).to_quaternion()
        R2 = (rot(rz=self.yaw(f)) @ rot(rx=self.pitch(f)) @ rot(ry=self.roll(f))).to_quaternion()
        k = min(max(self.face(f), 0), 1)
        R = (q1 @ bank).slerp(R2, k).to_matrix().to_4x4()
        far = float(np.interp(f, [25, 27.5], [1.0, 0])) if wide else 0
        q = A(self.x(f) * (1 + 1.2 * far), self.y(f) + .9 * far, self.z(f) - .45 * far)
        s = float(np.clip((f - 9) / 3.5, 0, 1)); s = s * s * (3 - 2 * s)
        P = p * (1 - s) + q * s
        o = P - np.array(R)[:3, :3] @ ANCHOR
        M = Matrix.Translation(Vector(o)) @ R
        return M @ Matrix.Diagonal((self.gape(f), 1, 1, 1)) if wide else M

    def spine(self, f, H, wide):
        c = self._c
        h = np.array(H)[:3, 3]; b = np.array(H)[:3, 1]
        # follow the trail, leaving room for the neck to swing behind the skull
        nk = h + b * 3.2
        d = np.linalg.norm(c - h, axis=1)
        c = c[:max(4, len(c) - int(np.argmax(d[::-1] > 3.6)))]
        pts = c[::-1][::26]
        return np.vstack([nk * .65 + pts[0] * .35, pts[1:]]) if len(pts) > 2 else np.vstack([nk, nk + A(0, 9, 0)])

    def wind(self, f):
        e = .6
        a = np.array(self.head(f + e, False))[:3, 3]; H = self.head(f - e, False); b = np.array(H)[:3, 3]
        v = np.array(H)[:3, :3].T @ (a - b) / (2 * e)
        w = np.clip(-v * .45, -1.1, 1.3)
        if 15 < f < 23:
            w = w + A(0, .7, 0)          # blown back by its own roar
        return w


SHOTS = {'bite': Bite, 'play': Play}


TRAIL = (-.84, -.72, -.60, -.48, -.36, -.24, -.12)


def render_shot(name, fmt, f0, f1, samples=16, trail=1, scale=1.0):
    """Every frame is one crisp image plus the light its neon swept over since the last one (kept apart,
    export.py lays it behind the dragon as a stretched glow)."""
    wide = fmt == 'l'
    w, h = (960, 540) if wide else (576, 1024)
    sc, cam = setup(int(w * scale), int(h * scale), samples); lights()
    suns = [(o.data, o.data.energy) for o in bpy.data.objects if o.type == 'LIGHT']       # before the rig adds its lamp
    rig = Rig()
    glow0 = rig.body.G.copy(); body_y = rig.body.V[:, 1]
    S = SHOTS[name]()
    fov = 50 if wide else 60
    out = os.path.join(RAW, f'{name}_{fmt}'); os.makedirs(out, exist_ok=True)
    tmp = os.path.join(RAW, f'tmp_{name}_{fmt}_{os.getpid()}.exr')
    with open(os.path.join(RAW, 'tracks.json'), 'w') as fh:      # read by export.py
        json.dump({k: {t: [getattr(c, t)(i) for i in range(c.n)] for t in ('vis', 'veil')} for k, c in SHOTS.items()}, fh)
    t0 = time.time()
    for fr in range(f0, f1):
        swept = 0
        hold = S.cover[0] <= fr <= S.cover[1]
        offs = [0.0] if hold or not trail or fr == 0 else [*TRAIL, 0.0]
        k = shake(fr, S.kick(fr))
        for q in offs:
            f = min(max(fr + q, 0), S.n - 1)
            sc.eevee.taa_render_samples = samples if q == 0 else 4
            aim(cam, (0, 0, 0), (0, 1, 0), fov)
            H = S.head(f, wide)
            shut = S.maw_on[0] <= f and S.maw(f) < .3
            inside = f < S.cover[0]
            rig.show(inside and not shut)
            if f > S.close:                      # the neck is out of sight once the mouth surrounds the lens
                rig.body.ob.hide_render = True
            if inside and not shut:
                roar = 1.0 if (name == 'play' and 15 < f < 23.5) else 0
                jaw = S.jaw(f) + roar * 5 * sin(f * 5.2)
                spine = S.spine(f, H, wide)          # before wind(), which probes neighbouring frames
                rig.pose(H, jaw, S.upper(f) + roar * 2 * sin(f * 4.1), f / 24, tongue=.25 * sin(f * 1.1) + roar * .3,
                         wave=1.0 + roar * .9, wind=S.wind(f), spine=spine, tongue_x=.25 * sin(f * .9))
                y = rig.throat.V[:, 1]
                rig.throat.glow(rig.throat.G * (.55 + .95 * (.5 + .5 * np.sin(y * 5.2 + f * 1.5)) ** 2))
                pulse = np.exp(-(((body_y + f * 1.5) % 14 - 7) / 1.3) ** 2)
                rig.body.glow(glow0 * (.85 + .9 * pulse))
            rig.sparks(f / 24, S.sparks(f), S.spark_v(f), 1.0 if wide else .5)
            C = cam.matrix_world.copy()
            rig.burst(C, (f - S.cover[0] + 1) / 24, S.mawroll)
            on = S.maw_on[0] <= f <= S.maw_on[1]
            rig.maw(C if on else None, max(S.maw(f), 0) * (.84 if wide else 1), S.mawroll)
            set_ctrl('neon', S.neon(f)); set_ctrl('eye', S.eyes(f)); set_ctrl('throat', S.throat(f)); set_ctrl('seam', S.seam(f))
            set_ctrl('world', .12 + .88 * S.sun(f)); set_ctrl('mawfang', S.fang(f)); set_ctrl('mawfangrim', .25 + S.fang(f)); set_ctrl('mawedge', .35 + .9 * S.fang(f))
            rig.lamp.data.energy = (48 if wide else 85) * S.throat(f) if inside and not shut else 0
            for l, e in suns:
                l.energy = e * S.sun(f)
            cam.matrix_world = C @ rot(rx=degrees(k[2]) * .5, ry=degrees(k[0]) * .5, rz=degrees(k[0]) * .4)
            im = grab(tmp)
            if q:
                swept = swept + im[..., :3] * (1 + q) * 2 / len(TRAIL)
        if len(offs) == 1:
            swept = np.zeros_like(im[..., :3])
        np.save(os.path.join(out, f'{fr:03d}.npy'), np.concatenate([im, swept], -1).astype(np.float16))
        print('RENDERED', name, fmt, fr, round(time.time() - t0, 1), flush=True)
    os.remove(tmp)


if __name__ == '__main__':
    av = sys.argv[sys.argv.index('--') + 1:]
    if av[0] == 'still':
        w, h, s = (int(x) for x in (av[2:5] or (576, 1024, 16)))
        still(av[1], w, h, s)
    elif av[0] == 'shot':
        render_shot(av[1], av[2], int(av[3]), int(av[4]), *(int(x) for x in av[5:7]), *(float(x) for x in av[7:8]))
