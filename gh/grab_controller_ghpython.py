"""
GhPython component script: pinch -> cloth grab control.

Inputs:
    cloth_points: list[Point3d]  (mesh vertices or control points)
    pinch: bool
    x: float
    y: float
    plane: Plane                 (mapping plane in Rhino space)
    width: float                 (mapping width in model units)
    height: float                (mapping height in model units)

Outputs:
    hand_pt: Point3d
    grabbed_index: int
    anchor_pt: Point3d
    anchor_on: bool
"""

import Rhino
import scriptcontext as sc

KEY_ID = "pinch_grabbed_index"

# map normalized [0..1] hand coords to world point on a plane
ux = max(0.0, min(1.0, float(x)))
uy = max(0.0, min(1.0, float(y)))

origin = plane.Origin
xvec = plane.XAxis
yvec = plane.YAxis

# flip y for screen-like input
hand_pt = origin + xvec * ((ux - 0.5) * float(width)) + yvec * ((0.5 - uy) * float(height))

if KEY_ID not in sc.sticky:
    sc.sticky[KEY_ID] = -1

grabbed_index = int(sc.sticky[KEY_ID])

if pinch:
    if grabbed_index < 0 and cloth_points and len(cloth_points) > 0:
        best_i = 0
        best_d = 1e99
        i = 0
        for pt in cloth_points:
            d = hand_pt.DistanceTo(pt)
            if d < best_d:
                best_d = d
                best_i = i
            i += 1
        grabbed_index = best_i
        sc.sticky[KEY_ID] = grabbed_index

    anchor_on = grabbed_index >= 0
    anchor_pt = hand_pt

else:
    grabbed_index = -1
    sc.sticky[KEY_ID] = -1
    anchor_on = False
    anchor_pt = hand_pt
