"""Contact solver: keeps both characters on the ice and Twitch out of Tusko.
Pass 1 of the bake measures, per frame, how far each character must move; the corrections are then
smoothed so a push eases in and out instead of popping, and pass 2 bakes with them."""
import math
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

TU_PARTS = ['TU_body', 'TU_tusk.L', 'TU_tusk.R', 'TU_flipper.L', 'TU_flipper.R', 'TU_rearflip.L', 'TU_rearflip.R']
TW_PARTS = ['TW_body', 'TW_foot.L', 'TW_foot.R', 'TW_leg.L', 'TW_leg.R']
TU_GAP = -0.012        # Tusko's blubber settles 1.2 cm into its contact patch
TW_GAP = -0.003
MARGIN = 0.006         # clearance Twitch keeps from Tusko's skin


def _mesh_np(name, dg):
    oe = bpy.data.objects[name].evaluated_get(dg)
    me = oe.to_mesh()
    n = len(me.vertices)
    co = np.empty(n * 3, np.float64)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    M = np.array(oe.matrix_world)
    oe.to_mesh_clear()
    return co @ M[:3, :3].T + M[:3, 3]


class Contact:
    def __init__(self):
        dg = bpy.context.evaluated_depsgraph_get()
        self.polys = {}
        for nm in TU_PARTS + TW_PARTS:
            me = bpy.data.objects[nm].evaluated_get(dg).to_mesh()
            self.polys[nm] = [tuple(p.vertices) for p in me.polygons]
            bpy.data.objects[nm].evaluated_get(dg).to_mesh_clear()
        self.sample = {}
        for nm in TW_PARTS:
            n = len(_mesh_np(nm, dg))
            k = max(1, n // (420 if nm == 'TW_body' else 60))
            self.sample[nm] = np.arange(0, n, k)
        co = _mesh_np('floe', dg)
        fe = bpy.data.objects['floe'].evaluated_get(dg)
        me = fe.to_mesh()
        fp = [tuple(p.vertices) for p in me.polygons]
        fe.to_mesh_clear()
        self.floe = BVHTree.FromPolygons([Vector(c) for c in co], fp)

    def gap_to_cut(self, name, dg):
        """Smallest distance from a mesh's low vertices to the cut floe (the floe with the raft notch)."""
        if not hasattr(self, 'cut'):
            co = _mesh_np('floe_cut', dg)
            fe = bpy.data.objects['floe_cut'].evaluated_get(dg)
            me = fe.to_mesh(); fp = [tuple(p.vertices) for p in me.polygons]; fe.to_mesh_clear()
            self.cut = BVHTree.FromPolygons([Vector(c) for c in co], fp)
        pts = _mesh_np(name, dg)
        pts = pts[pts[:, 2] < 0.25]
        if len(pts) == 0:
            return 1.0
        return min(self.cut.find_nearest(Vector(c))[3] for c in pts[::3])

    def floor_under(self, x, y):
        hit = self.floe.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1)))
        return None if hit[0] is None else hit[0].z

    def ground_dz(self, names, grounded, target):
        dg = bpy.context.evaluated_depsgraph_get()
        pts = np.vstack([_mesh_np(n, dg) for n in names])
        i = int(np.argmin(pts[:, 2]))
        low = pts[i]
        fz = self.floor_under(low[0], low[1])
        if fz is None:
            return 0.0
        gap = low[2] - fz
        dz = target - gap
        if not grounded:
            dz = max(0.0, dz)
        return float(min(max(dz, -0.12), 0.35))

    def _group(self, names, dg):
        verts, polys, off = [], [], 0
        for nm in names:
            co = _mesh_np(nm, dg)
            verts.append(co)
            polys.extend(tuple(v + off for v in p) for p in self.polys[nm])
            off += len(co)
        return np.vstack(verts), polys

    def tw_push(self, mode='free', iters=12, fine=30):
        """Vector that moves Twitch out of Tusko. mode: 'free' (along the skin normal), 'flat' (horizontal
        only, for when Twitch stands on the ice) or 'up' (riding on top of Tusko).
        Coarse: Twitch sample points inside Tusko pushed out along Tusko's normals.
        Fine: triangle overlap test of the whole meshes, stepping 1 cm along Tusko's mean normal at the
        overlapping triangles until nothing touches (catches thin parts like the rear flippers)."""
        dg = bpy.context.evaluated_depsgraph_get()
        tu_v, tu_p = self._group(TU_PARTS, dg)
        tw_v, tw_p = self._group(TW_PARTS, dg)
        lo, hi = tu_v.min(0) - 0.02, tu_v.max(0) + 0.02
        if not np.any(np.all((tw_v > lo) & (tw_v < hi), axis=1)):
            return Vector((0, 0, 0))
        tree = BVHTree.FromPolygons([Vector(c) for c in tu_v], tu_p)

        def dirn(v):
            if mode == 'up':
                return Vector((0, 0, 1))
            d = v.normalized() if v.length > 1e-9 else Vector((0, 0, 1))
            if mode == 'free' and d.z < 0:          # never shove him down into the ice; escape sideways
                d.z = 0
                d = d.normalized() if d.length > 1e-6 else Vector((1, 0, 0))
            if mode == 'flat':
                d.z = 0
                d = d.normalized() if d.length > 1e-6 else Vector((1, 0, 0))
            return d

        total = Vector((0, 0, 0))
        # coarse pass on the sample points
        samp = self._samples(dg)
        inb = samp[np.all((samp > lo) & (samp < hi), axis=1)]
        for _ in range(iters):
            depth, nsum = 0.0, Vector((0, 0, 0))
            for c in inb:
                p = Vector(c) + total
                loc, nrm, idx, dist = tree.find_nearest(p)
                if loc is not None and (p - loc).dot(nrm) < 0:
                    nsum += nrm * dist
                    depth = max(depth, dist)
            if depth == 0.0:
                break
            total += dirn(nsum) * (max(depth, 0.012) + MARGIN)
        # fine pass on the whole meshes
        for _ in range(fine):
            twt = BVHTree.FromPolygons([Vector(c) + total for c in tw_v], tw_p)
            pairs = tree.overlap(twt)
            if not pairs:
                break
            nsum = Vector((0, 0, 0))
            for i in {p[0] for p in pairs}:
                pv = tu_p[i]
                a, b2, c2 = (Vector(tu_v[pv[0]]), Vector(tu_v[pv[1]]), Vector(tu_v[pv[2]]))
                nsum += (b2 - a).cross(c2 - a).normalized()
            total += dirn(nsum) * 0.012
        return total

    def ball_push(self, c, r, mode='flat', iters=8):
        """Move Twitch out of the snowball (a lumpy sphere: centre c, radius r)."""
        dg = bpy.context.evaluated_depsgraph_get()
        pts = self._samples(dg)
        R_ = r * 1.035 + MARGIN
        cc = np.array(c)
        total = np.zeros(3)
        for _ in range(iters):
            d = pts + total - cc
            dist = np.linalg.norm(d, axis=1)
            inside = dist < R_
            if not inside.any():
                break
            depth = float((R_ - dist[inside]).max())
            v = (d[inside] / dist[inside, None]).sum(0)
            if mode == 'flat':
                v[2] = 0
            n = np.linalg.norm(v)
            v = v / n if n > 1e-9 else np.array([1.0, 0, 0])
            total += v * (depth + 0.003)
        return Vector(total)

    def _samples(self, dg):
        return np.vstack([_mesh_np(n, dg)[self.sample[n]] for n in TW_PARTS])


def spread_smooth(arr, reach=5, sigma=2.5):
    """arr: (N,3). Hold each correction over +-reach frames (largest wins), then Gaussian smooth."""
    n = len(arr)
    mag = np.linalg.norm(arr, axis=1)
    held = arr.copy()
    for f in np.nonzero(mag > 1e-5)[0]:
        a, b = max(0, f - reach), min(n, f + reach + 1)
        for g in range(a, b):
            k = 1.0 - 0.35 * abs(g - f) / (reach + 1)
            if mag[f] * k > np.linalg.norm(held[g]):
                held[g] = arr[f] * k
    r = int(3 * sigma)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    out = np.empty_like(held)
    pad = np.pad(held, ((r, r), (0, 0)), mode='edge')
    for c in range(3):
        out[:, c] = np.convolve(pad[:, c], k, mode='valid')
    # never less than what the frame itself needs
    for f in np.nonzero(mag > 1e-5)[0]:
        d = arr[f] / mag[f]
        short = mag[f] - float(out[f] @ d)
        if short > 0:
            out[f] += d * short
    return out


def smooth_signed(v, sigma=2.0):
    r = int(3 * sigma)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    pad = np.pad(v, (r, r), mode='edge')
    return np.convolve(pad, k, mode='valid')
