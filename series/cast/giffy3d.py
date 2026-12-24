"""Giffy (the baby giraffe) for the series tools: a thin adapter over films/giffy-hic/build/giffy.py, the
model that made Giffy in HIC!, so the bible, the lineup and every later episode use the same Giffy.
Origin: the ground under his body centre is x = -0.42 (his rest pose from the film); he faces +X,
his head faces the camera (-Y) unless head_yaw says otherwise. Height to the knobs 2.02 m."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import stage  # noqa: F401
import giffy
from giffy import bez_eval, straight_neck, NECK_BASE
from mathutils import Vector


def build():
    g = giffy.build(); giffy.rest(g)
    return g


def set_pose(g, head_yaw=0.0, head_roll=0.0, x0=-0.42):
    pts = straight_neck(Vector((x0, 0, 0)) + NECK_BASE, (0.2, 0, 1))
    giffy.set_neck(g, pts)
    tip, T = bez_eval(pts, 1.0)
    giffy.place_head(g, tip, roll=head_roll, yaw=head_yaw)


def set_face(g, **kw):
    giffy.set_face(g, **kw)
