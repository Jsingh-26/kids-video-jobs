"""Build the scene, bake the episode's animation, save a .blend.
Usage: python3 bake.py OUT.blend [F0 F1]"""
import math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Vector, Quaternion, Euler, Matrix
import scene, animate, controls as CT, props, contact
from camera import Cam, CUTS
from tracks import N_FRAMES


class Rec:
    """Collects per-frame values and writes them as linear f-curves in one go."""
    def __init__(self):
        self.data = {}            # (id, path, index) -> list[(f, v)]
        self.prev_eul = {}
        self.prev_q = {}
        self.ids = {}

    def put(self, idb, path, f, vals):
        self.ids[(idb.name, type(idb).__name__)] = idb
        for i, v in enumerate(vals):
            self.data.setdefault((idb.name, type(idb).__name__, path, i), []).append((f, float(v)))

    def obj_xform(self, o, f):
        m = o.matrix_basis
        loc, q, sc = m.decompose()
        prev = self.prev_eul.get(o.name)
        e = q.to_euler('XYZ', prev) if prev else q.to_euler('XYZ')
        self.prev_eul[o.name] = e
        self.put(o, 'location', f, loc)
        self.put(o, 'rotation_euler', f, e)
        self.put(o, 'scale', f, sc)

    def bones(self, rig, f):
        for pb in rig.pose.bones:
            key = (rig.name, pb.name)
            q = pb.rotation_quaternion.copy()
            pq = self.prev_q.get(key)
            if pq is not None and q.dot(pq) < 0:
                q.negate()
            self.prev_q[key] = q
            self.put(rig, f'pose.bones["{pb.name}"].rotation_quaternion', f, q)
            self.put(rig, f'pose.bones["{pb.name}"].location', f, pb.location)
            self.put(rig, f'pose.bones["{pb.name}"].scale', f, pb.scale)

    def write(self, constant_before=()):
        lookup = {}
        for (name, tname, path, i), kv in self.data.items():
            idb = self.ids[(name, tname)]
            if idb.animation_data is None:
                idb.animation_data_create()
            if idb.animation_data.action is None:
                idb.animation_data.action = bpy.data.actions.new(name + '_act')
            act = idb.animation_data.action
            fc = act.fcurve_ensure_for_datablock(idb, path, index=i)
            kv = sorted(dict(kv).items())
            fc.keyframe_points.add(len(kv))
            co = np.array(kv, float).ravel()
            fc.keyframe_points.foreach_set('co', co)
            interp = np.full(len(kv), 1, int)     # 1 = LINEAR in the enum order (CONSTANT=0, LINEAR=1)
            frames = np.array([k[0] for k in kv])
            for cf in constant_before:
                interp[frames == cf - 1] = 0
            fc.keyframe_points.foreach_set('interpolation', interp)
            fc.update()


def head_world(who, rig):
    return (bpy.data.objects[f'{who}_eye.L'].matrix_world.translation + bpy.data.objects[f'{who}_eye.R'].matrix_world.translation) / 2


TU_NO_SNAP = [(1200, 1800)]          # Tusk Anchor: tusks in the ice, body held off it on purpose
TW_RIDE = [(926, 1233)]               # Twitch riding on Tusko's head


def _in(f, ranges):
    return any(a <= f < b for a, b in ranges)


def solve(ep, f0, f1, tu, tw, objs):
    """Pass 1: Tusko on the ice first (smoothed), then Twitch against that final Tusko, the ball and the ice."""
    t0 = time.time()
    C = contact.Contact()
    n = N_FRAMES
    fe = min(f1, 6360)                              # the end card (6360+) has no characters
    dz_tu = np.zeros(n); push = np.zeros((n, 3)); dz_tw = np.zeros(n); dx_tu = np.zeros(n)
    for f in range(f0, fe):
        st = ep.tu_state(f)
        CT.tu_apply(tu, st)
        bpy.context.view_layer.update()
        if 5480 <= f < 5700:
            # B09b: the second Tusk Anchor bites the floe, never the raft: keep both tusks east of the crack (x 0.85)
            dg = bpy.context.evaluated_depsgraph_get()
            xmin = min(float(contact._mesh_np(n, dg)[:, 0].min()) for n in ('TU_tusk.L', 'TU_tusk.R', 'TU_jaw', 'TU_nose'))
            dx_tu[f] = max(0.0, 0.93 - xmin)
            if dx_tu[f] > 0:
                st['pos'] = st['pos'] + Vector((dx_tu[f], 0, 0))
                CT.tu_apply(tu, st)
                bpy.context.view_layer.update()
        if 5492 <= f < 5700:
            # the anchor must bite: lower him until the tusk tips are in the ice, without his chest touching the floe edge
            dg = bpy.context.evaluated_depsgraph_get()
            tz = min(float(contact._mesh_np(n, dg)[:, 2].min()) for n in ('TU_tusk.L', 'TU_tusk.R'))
            bg = C.gap_to_cut('TU_body', dg)
            dz_tu[f] = -max(0.0, min(tz + 0.03, bg - 0.006))
            continue
        grounded = ep.ev['TU']['p'][f][2] < 0.02 and not _in(f, TU_NO_SNAP)
        dz_tu[f] = C.ground_dz(['TU_body'], grounded, contact.TU_GAP)
    sm_tu = np.maximum(contact.smooth_signed(dz_tu), np.where(dz_tu > 0, dz_tu, -1e9))   # never under a needed lift
    sm_tu[5492:5700] = np.maximum(sm_tu[5492:5700], dz_tu[5492:5700])                    # never deeper than the anchor allows
    sm_dx = np.maximum(contact.smooth_signed(dx_tu, 3.0), dx_tu)
    print('tusko solved', round(time.time() - t0, 1), 's', flush=True)
    for f in range(f0, fe):
        st = ep.tu_state(f)
        st['pos'] = st['pos'] + Vector((sm_dx[f], 0, sm_tu[f]))
        CT.tu_apply(tu, st)
        bpy.context.view_layer.update()
        st2 = ep.tw_state(f)
        ep.tw_attach(f, st2, tu)
        CT.tw_apply(tw, st2)
        bpy.context.view_layer.update()
        g_tw = ep.ev['TW']['p'][f][2] < 0.09 and not _in(f, TW_RIDE)
        v = Vector((0, 0, 0))
        if (tw.matrix_world.translation - tu.matrix_world.translation).length < 1.8:
            mode = 'up' if _in(f, TW_RIDE) else ('flat' if g_tw else 'free')
            v = C.tw_push(mode)
            if v.length > 0:
                st2['pos'] = st2['pos'] + v
                CT.tw_apply(tw, st2)
                bpy.context.view_layer.update()
        bc = animate.ball_centre(f)
        if bc is not None and f <= 3164:
            r = animate.ball_radius(f)
            w = C.ball_push((bc[0].x, bc[0].y, r), r, 'flat' if g_tw else 'free')
            if w.length > 0:
                st2['pos'] = st2['pos'] + w
                CT.tw_apply(tw, st2)
                bpy.context.view_layer.update()
                v = v + w
        push[f] = v
        g2 = g_tw and push[f][2] <= 1e-6
        dz_tw[f] = C.ground_dz(['TW_body', 'TW_foot.L', 'TW_foot.R', 'TW_cheek.L', 'TW_cheek.R', 'TW_ear.L', 'TW_ear.R'], g2, contact.TW_GAP)
        if f % 500 == 0:
            print('solved', f, round(time.time() - t0, 1), 's', flush=True)
    sm_push = contact.spread_smooth(push)
    sm_tw = np.maximum(contact.smooth_signed(dz_tw), np.where(dz_tw > 0, dz_tw, -1e9))
    corr = {'TU': np.zeros((n, 3)), 'TW': sm_push.copy(), 'raw_push': push, 'raw_tu': dz_tu, 'raw_tw': dz_tw}
    corr['TU'][:, 2] = sm_tu
    corr['TU'][:, 0] = sm_dx
    corr['TW'][:, 2] += sm_tw
    # refine: re-check every frame with the smoothed corrections in place; fix what smoothing let back in
    push2 = np.zeros((n, 3))
    for f in range(f0, fe):
        st = ep.tu_state(f)
        st['pos'] = st['pos'] + Vector((sm_dx[f], 0, sm_tu[f]))
        CT.tu_apply(tu, st)
        bpy.context.view_layer.update()
        st2 = ep.tw_state(f)
        ep.tw_attach(f, st2, tu)
        st2['pos'] = st2['pos'] + Vector(corr['TW'][f])
        CT.tw_apply(tw, st2)
        bpy.context.view_layer.update()
        if (tw.matrix_world.translation - tu.matrix_world.translation).length < 1.8:
            g_tw = ep.ev['TW']['p'][f][2] < 0.09 and not _in(f, TW_RIDE)
            mode = 'up' if _in(f, TW_RIDE) else ('flat' if g_tw else 'free')
            push2[f] = C.tw_push(mode)
    fixed = int((np.abs(push2).sum(1) > 0).sum())
    corr['TW'] += contact.spread_smooth(push2, reach=2, sigma=1.0)
    corr['raw_push2'] = push2
    print('refined', fixed, 'frames', flush=True)
    print('solve done', round(time.time() - t0, 1), 's; max push', round(float(np.abs(push).max()), 3),
          'max tu dz', round(float(np.abs(dz_tu).max()), 3), flush=True)
    return corr


def bake(f0=0, f1=N_FRAMES, out=None, corr_file=None):
    t0 = time.time()
    sc, s, tu, tw = scene.assemble()
    sc.frame_start, sc.frame_end = f0, f1 - 1
    objs = bpy.data.objects
    ep = animate.Episode()
    pr = props.Props(sc, s)                  # before the solve: it measures against the cut floe
    if corr_file and os.path.exists(corr_file):
        z = np.load(corr_file); corr = {'TU': z['TU'], 'TW': z['TW']}
    else:
        corr = solve(ep, f0, f1, tu, tw, objs)
        if corr_file:
            np.savez(corr_file, **corr)
    cam = bpy.data.objects.new('CAM_SHOT', bpy.data.cameras.new('CAM_SHOT'))
    sc.collection.objects.link(cam)
    cam.data.sensor_width = 36
    cam.data.clip_end = 500
    sc.camera = cam
    heads = {}
    camctl = Cam(ep, lambda who, f: heads.get((who, f), heads.get((who, f + 1), Vector((0, 0, 0.4)))))
    rec = Rec()
    lids_tu = [o for o in objs if o.name.startswith('TU_lid')]
    lids_tw = [o for o in objs if o.name.startswith('TW_lid')]
    ml = objs['TW_mouthline']
    tw_head_prev = Vector((2.4, 0, 0.2))
    for f in range(f0, f1):
        # Tusko
        st = ep.tu_state(f)
        st['pos'] = st['pos'] + Vector(corr['TU'][f])
        CT.tu_apply(tu, st)
        CT.tu_lids(objs, st)
        bpy.context.view_layer.update()
        lbl = ep.T['TU'].disc['eye'].at(f)[1]
        dizzy = f if lbl and 'dizzy' in lbl else None
        tgt = animate.eye_target_point(ep, 'TU', lbl, f, objs, tu, tw, cam) if not dizzy else None
        if lbl and ('TW' in lbl):
            tgt = tw_head_prev
        eq = animate.aim_eyes(tu, 'TU', tgt, dizzy)
        for sd in ('L', 'R'):
            CT.set_bone_q(tu.pose.bones['eye.' + sd], eq[sd])
        # Twitch
        st2 = ep.tw_state(f)
        ep.tw_attach(f, st2, tu)
        st2['pos'] = st2['pos'] + Vector(corr['TW'][f])
        CT.tw_apply(tw, st2)
        CT.tw_lids(objs, st2)
        bpy.context.view_layer.update()
        lbl2 = ep.T['TW'].disc['eye'].at(f)[1]
        dizzy2 = f if lbl2 and 'dizzy' in lbl2 else None
        tgt2 = animate.eye_target_point(ep, 'TW', lbl2, f, objs, tu, tw, cam) if not dizzy2 else None
        eq2 = animate.aim_eyes(tw, 'TW', tgt2, dizzy2)
        for sd in ('L', 'R'):
            CT.set_bone_q(tw.pose.bones['eye.' + sd], eq2[sd])
        bpy.context.view_layer.update()
        heads[('TU', f)] = head_world('TU', tu)
        heads[('TW', f)] = head_world('TW', tw)
        heads[('TUnose', f)] = objs['TU_nose'].matrix_world.translation.copy()
        tw_head_prev = heads[('TW', f)]
        # props and camera
        pr.update(f, ep, tu, tw)
        p, t, lens = camctl.at(f)
        cam.location = p
        cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = lens
        # record
        for o in (tu, tw, cam):
            rec.obj_xform(o, f)
        rec.bones(tu, f); rec.bones(tw, f)
        for o in lids_tu + lids_tw:
            rec.put(o, 'rotation_euler', f, o.rotation_euler)
        rec.put(ml, 'modifiers["bend"].angle', f, [ml.modifiers['bend'].angle])
        rec.put(cam.data, 'lens', f, [lens])
        pr.record(rec, f)
        if f % 500 == 0:
            print('baked', f, round(time.time() - t0, 1), 's', flush=True)
    for o in (tu, tw):
        o.animation_data_clear() if o.animation_data else None
    rec.write(constant_before=CUTS)
    for o in (tu, tw):
        for pb in o.pose.bones:
            pb.rotation_mode = 'QUATERNION'
    # B00: the floe is empty until B01a (240)
    for o in objs:
        if o.type == 'MESH' and (o.name.startswith('TU_') or o.name.startswith('TW_')):
            for fk, h in ((0, True), (239, True), (240, False)):
                o.hide_render = h
                o.keyframe_insert('hide_render', frame=fk)
    sc.frame_set(f0)
    if out:
        bpy.ops.wm.save_as_mainfile(filepath=out)
    print('bake done', round(time.time() - t0, 1), 's')
    return sc


if __name__ == '__main__':
    out = sys.argv[1]
    a = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    b = int(sys.argv[3]) if len(sys.argv) > 3 else N_FRAMES
    cf = sys.argv[4] if len(sys.argv) > 4 else None
    bake(a, b, out, cf)
