"""Small geometry helpers shared by several scripts (metric CRS assumed)."""

import numpy as np
import shapely
from shapely import STRtree


def sample_points(lines, step):
    """Points every `step` metres along each line (at least the midpoint).

    Returns (points, line_index) as numpy arrays.
    """
    pts, idx = [], []
    for i, geom in enumerate(lines):
        n = max(int(geom.length // step), 1)
        d = (np.arange(n) + 0.5) * geom.length / n
        pts.append(shapely.line_interpolate_point(geom, d))
        idx.append(np.full(n, i))
    return np.concatenate(pts), np.concatenate(idx)


def bearing_at(lines, points, half=1.0):
    """Direction-free bearing (0-180 deg) of each line at the given point."""
    d = shapely.line_locate_point(lines, points)
    a = shapely.line_interpolate_point(lines, np.maximum(d - half, 0))
    b = shapely.line_interpolate_point(lines, np.minimum(d + half, shapely.length(lines)))
    dx = shapely.get_x(b) - shapely.get_x(a)
    dy = shapely.get_y(b) - shapely.get_y(a)
    return np.degrees(np.arctan2(dy, dx)) % 180.0


def angle_diff(a, b):
    """Difference of two direction-free bearings, 0-90 deg."""
    d = np.abs(a - b) % 180.0
    return np.minimum(d, 180.0 - d)


def nearest_parallel(sample_lines, sample_pts, targets, search, max_angle):
    """For each sample point: distance to the nearest target line within `search`
    whose bearing differs by at most `max_angle`; inf if there is none.
    Also returns the angle to the nearest target of any direction (nan if none)."""
    tree = STRtree(targets)
    src, tgt = tree.query(sample_pts, predicate="dwithin", distance=search)
    dist_par = np.full(len(sample_pts), np.inf)
    ang_near = np.full(len(sample_pts), np.nan)
    if len(src) == 0:
        return dist_par, ang_near
    p = sample_pts[src]
    dist = shapely.distance(p, targets[tgt])
    b_self = bearing_at(sample_lines[src], p)
    b_tgt = bearing_at(targets[tgt], p)
    ang = angle_diff(b_self, b_tgt)
    par = ang <= max_angle
    np.minimum.at(dist_par, src[par], dist[par])
    # angle to the nearest target regardless of direction
    order = np.lexsort((dist, src))
    first = np.r_[True, src[order][1:] != src[order][:-1]]
    ang_near[src[order][first]] = ang[order][first]
    return dist_par, ang_near
