# SPDX-License-Identifier: MIT
"""Measure a generated contour independently of the compiler and vendor application."""
from math import dist, isclose, pi
from fractions import Fraction


def cross(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])


def overlap(a, b, c, d):
    if any(max(a[i], b[i]) < min(c[i], d[i]) or max(c[i], d[i]) < min(a[i], b[i]) for i in (0, 1)):
        return False
    return cross(a,b,c)*cross(a,b,d) <= 0 and cross(c,d,a)*cross(c,d,b) <= 0


def measure_polygon(segments):
    points = [tuple(args[:2]) for args in segments]
    if len(points) < 3 or len(set(points)) != len(points):
        raise ValueError("degenerate polygon")
    edges = list(zip(points, points[1:] + points[:1]))
    for i, (a, b) in enumerate(edges):
        if tuple(segments[i][3:5]) != b or not cross(points[i-1], a, b):
            raise ValueError("open, overlapping or redundant edge")
        for j, (c, d) in enumerate(edges[:i]):
            if i-j not in (1, len(points)-1) and overlap(a,b,c,d):
                raise ValueError("self-intersecting probe")
    weights = [a[0]*b[1]-b[0]*a[1] for a,b in edges]
    twice = sum(weights)
    if not twice:
        raise ValueError("zero section area")
    center = [float(sum((a[k]+b[k])*w for (a,b),w in zip(edges,weights,strict=True))/(3*twice)) for k in (0,1)]
    return dict(area_mm2=float(abs(twice)/2), lengths_mm=sorted(dist(a,b) for a,b in edges),
                center_mm=center+[0], regions=1)


def inspect_program(program, cases, expected):
    results = []
    for controls, target in zip(cases, expected, strict=True):
        values = [Fraction(str(v)) for v in controls]
        calls = [(op["method"], [sum((values[i]*Fraction(scale) for i,scale in terms), Fraction())
                                 for terms in op["args"]]) for op in program["operations"]]
        if all(name == "CreateLine" for name, _ in calls):
            actual = measure_polygon([args for _, args in calls])
        elif len(calls) == 1 and calls[0][0] in ("CreateCircleByRadius", "CreateCircle"):
            name, args = calls[0]
            r = float(args[3]) if name == "CreateCircleByRadius" else dist(args[:2],args[3:5])
            if r <= 0:
                raise ValueError("degenerate circle")
            actual = dict(area_mm2=pi*r*r, lengths_mm=[2*pi*r], center_mm=list(map(float,args[:3])), regions=1)
        else:
            if "signed_extent" in program:
                raise ValueError("solid requires an independently measurable profile")
            return {"status": "native_readback_required"}
        observed = [actual["area_mm2"], *actual["center_mm"], *actual["lengths_mm"]]
        wanted = [target["area_mm2"], *target["center_mm"], *target["lengths_mm"]]
        if (target["regions"] != actual["regions"] or len(observed) != len(wanted)
                or not all(isclose(a,b,abs_tol=1e-4 if k == 0 else 1e-6,rel_tol=1e-9)
                           for k,(a,b) in enumerate(zip(observed,wanted,strict=True)))):
            raise ValueError("generated probe disagrees with independent measurements")
        if "signed_extent" in program:
            depth = sum(float(values[i]) * scale for i, scale in program["signed_extent"])
            volume = actual["area_mm2"] * abs(depth)
            center = actual["center_mm"][:2] + [depth / 2]
            if (not isclose(volume, target["volume_mm3"], abs_tol=1e-6)
                    or not all(isclose(a,b,abs_tol=1e-6) for a,b in zip(center,target["body_center_mm"],strict=True))):
                raise ValueError("solid disagrees with independent measurements")
            actual.update(volume_mm3=volume, body_center_mm=center)
        results.append(actual)
    return {"status": "predicted", "measurements": results}
