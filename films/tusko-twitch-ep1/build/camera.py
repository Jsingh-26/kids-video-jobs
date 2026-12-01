"""Per-frame camera from the plan's camera specs: (position, target, lens). Cuts are where the spec jumps."""
import math
from mathutils import Vector
from iceset import CAMERAS, SUN_AZ, SUN_EL
from tracks import smooth

R = math.radians


def named(n):
    lens, pos, tgt = CAMERAS[n]
    return Vector(pos), Vector(tgt), lens


def lerpv(a, b, t):
    return a + (b - a) * t


def push(pos, tgt, frac):
    return pos + (tgt - pos) * frac


class Cam:
    def __init__(self, ep, head_of):
        self.ep = ep
        self.head_of = head_of          # callable(who, f) -> world head position
        self._track = {}

    def tracked(self, who, f, lag=6):
        """Smoothed head position (light lag so pans feel operated, not locked)."""
        acc, wsum = Vector((0, 0, 0)), 0.0
        for k in range(lag):
            w = 1.0 / (1 + k)
            acc += self.head_of(who, max(f - k, 0)) * w
            wsum += w
        return acc / wsum

    def at(self, f):
        sun = Vector((math.cos(R(SUN_AZ)) * math.cos(R(SUN_EL)), math.sin(R(SUN_AZ)) * math.cos(R(SUN_EL)), math.sin(R(SUN_EL))))
        if f < 240:                                         # B00 open: on the sun, tilt down to WIDE
            pos, tgt, lens = named('WIDE')
            sun_t = pos + sun * 50
            if f < 110:
                return push(pos, sun_t, 0.0) + (sun_t - pos).normalized() * 0.3 * f / 110, sun_t, lens
            t = smooth((f - 110) / 115.0)
            return pos + (sun_t - pos).normalized() * 0.3 * (1 - t), lerpv(sun_t, tgt, t), lens
        if f < 520 or 650 <= f < 720:
            return named('WIDE')
        if f < 590:                                          # B01c: on Tusko's face (plan offset kept)
            h = self.tracked('TU', f, 8)
            return h + Vector((-0.3, -3.4, 0.08)), h, 85
        if f < 650:                                          # B01d: on Twitch's face
            h = self.tracked('TW', f, 8)
            return h + Vector((0.1, -2.6, 0.06)), h, 85
        if f < 1060:
            return named('DASH')
        if f < 1200:
            return Vector((6.6, -2.6, 1.3)), self.tracked('TU', f), 40
        if f < 1234:
            return Vector((1.05, 1.0, 0.35)), self.tracked('TU', f, 3), 50
        if f < 1300:
            return named('WIDE')
        if f < 1560:                                         # B03c: side-on, so the tail-up silhouette and the nap both read
            return Vector((4.1, -1.65, 0.75)), Vector((1.05, 1.1, 0.32)), 35
        if f < 1800:
            return Vector((5.0, 0.33, 0.6)), Vector((2.2, 2.45, 0.45)), 50
        if f < 2344:
            return Vector((0, -10, 2.4)), Vector((0.8, 0.8, 0.3)), 35
        if f < 2400:
            pos, tgt = Vector((0, -10, 2.4)), Vector((0.8, 0.8, 0.3))
            t = smooth((f - 2344) / 48.0)
            d = tgt - pos
            ang = R(4) * t
            d2 = Vector((d.x * math.cos(ang) - d.y * math.sin(ang), d.x * math.sin(ang) + d.y * math.cos(ang), d.z))
            return pos, pos + d2, 35
        if f < 2500:
            return Vector((-4.6, -4.0, 0.8)), Vector((-4.6, 1.0, 0.3)), 40
        if 2590 <= f < 2650:
            return Vector((0.8, -4.6, 0.6)), Vector((0.8, -0.5, 0.35)), 50
        if f < 2700:
            from animate import ball_centre, ball_radius
            bc = ball_centre(f)
            tgt = Vector((bc[0].x, bc[0].y, 0.3)) if bc else Vector((-4.6, 1.0, 0.3))
            pos = Vector((-4.6, -4.0, 0.8))
            return pos, lerpv(Vector((-4.6, 1.0, 0.3)), tgt, 0.8), 40
        if f < 2940:
            pos, tgt, lens = named('WIDE')
            if f < 2800:
                t = smooth((f - 2700) / 100.0)
                return pos, lerpv(Vector((-1.5, 0.5, 0.5)), tgt, t), lens
            return pos, tgt, lens
        if f < 3120:
            t = smooth((f - 2940) / 60.0)
            return Vector((0, -10, 1.3)), lerpv(Vector((0, 0.5, 0.45)), Vector((1.2, -0.5, 0.5)), t), 35
        if f < 3165:
            return Vector((-1.2, -2.2, 0.35)), Vector((1.4, -1.7, 0.7)), 35
        if f < 3300:
            t = smooth((f - 3165) / 75.0)
            return Vector((0, -10, 1.6)), lerpv(Vector((0.6, -0.4, 0.9)), Vector((0, 0.5, 0.45)), t), 35
        if f < 3450:                                         # B06c: over Twitch's shoulder onto Tusko's face, so neither hides the other
            return Vector((-0.71, 1.66, 0.5)), Vector((0.45, -0.6, 0.33)), 40
        if f < 3720:
            pw, tw_, lw = named('WIDE'); pd, td, ld = named('DUELW')
            t = smooth((f - 3600) / 100.0) if f >= 3600 else 0.0
            return lerpv(pw, pd, t), lerpv(tw_, td, t), lw + (ld - lw) * t
        if f < 3900:
            return named('DUEL')
        if f < 3990:
            t = (f - 3900) / 90.0                           # B07b: Twitch's eyes, plan angle, 1.1 m off
            tgt = self.tracked('TW', 3900, 1)
            pos = tgt + Vector((0.85, -1.6, 0.02)) * 0.6
            return push(pos, tgt, 0.04 * t), tgt, 85
        if f < 4080:
            t = (f - 3990) / 90.0                           # B07c: Tusko's eyes, from in front, 1.25 m off
            tgt = self.tracked('TU', 3990, 1)
            fwd = self.head_of('TUnose', 3990) - tgt
            fwd.z = 0
            fwd = fwd.normalized() if fwd.length > 1e-6 else Vector((-1, 0, 0))
            side = Vector((0, 0, 1)).cross(fwd)              # toward the camera side (-Y) when he faces -X
            pos = tgt + fwd * 1.1 + side * 0.55 + Vector((0, 0, 0.04))
            return push(pos, tgt, 0.04 * t), tgt, 85
        if f < 4200:
            pos, tgt, lens = named('DUEL')
            if f >= 4192:
                lens = 50 + 10 * smooth((f - 4192) / 3.0)
            return pos, tgt, lens
        if f < 5280:
            pos, tgt, lens = named('DUELW')
            if 5248 <= f < 5267:
                pos = push(pos, tgt, 0.05 * smooth((f - 5248) / 10.0))
            return pos, tgt, lens
        if f < 5600:
            return Vector((0.25, -6.5, 2.0)), Vector((0.25, 0, 0.2)), 40
        if f < 5760:
            return Vector((0, -3.4, 0.7)), Vector((0.9, 6.0, 0.3)), 40
        if f < 5880:
            return named('WIDE')
        pos, tgt, lens = named('BUTTON')
        if 5960 <= f < 6120:
            pos = push(pos, tgt, 0.03 * (f - 5960) / 160.0)
        elif f >= 6120:
            pos = push(pos, tgt, 0.03)
        return pos, tgt, lens


CUTS = [240, 520, 590, 650, 720, 1060, 1200, 1234, 1300, 1560, 1800, 2400, 2500, 2590, 2650, 2700, 3120, 3165, 3300,
        3450, 3720, 3900, 3990, 4080, 4200, 5280, 5600, 5760, 5880]
