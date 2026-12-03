"""Voxel sculpting + tiny software renderer for the fighters (the sprite-stack idea of RayFernando1337/sprite-stack-kit, MIT,
re-implemented here in Python; no code or art copied).

A model is a grid of colour kinds. Shapes (ellipsoids, capsules, cones, boxes) are "sculpted" into it; each surface voxel gets
a normal from its neighbours and one of four tones from a fixed light, so lighting is consistent everywhere. render() turns the
model by yaw / pitch, drops every voxel on the screen as a small tile (nearest one wins) and adds a 1 px ink outline around the
silhouette and wherever a nearer part overlaps a farther one.
"""
import numpy as np
from PIL import Image


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Model:
    def __init__(self, w, d, h):
        self.w, self.d, self.h = w, d, h
        self.kind = np.zeros((w, d, h), np.uint8)             # 0 = empty
        self.flat = set()                                     # kinds drawn in one flat tone (eyes, teeth)
        self.X, self.Y, self.Z = np.mgrid[0:w, 0:d, 0:h].astype(np.float32)

    # ---- sculpting -------------------------------------------------------------------------------------------------
    def put(self, mask, kind):
        self.kind[mask] = kind

    def ellipsoid(self, c, r, kind):
        m = ((self.X - c[0]) / r[0]) ** 2 + ((self.Y - c[1]) / r[1]) ** 2 + ((self.Z - c[2]) / r[2]) ** 2 <= 1.0
        self.put(m, kind)
        return m

    def capsule(self, a, b, r, kind):
        a, b = np.array(a, np.float32), np.array(b, np.float32)
        ab = b - a
        t = ((self.X - a[0]) * ab[0] + (self.Y - a[1]) * ab[1] + (self.Z - a[2]) * ab[2]) / float(ab @ ab)
        t = np.clip(t, 0, 1)
        px, py, pz = a[0] + t * ab[0], a[1] + t * ab[1], a[2] + t * ab[2]
        m = (self.X - px) ** 2 + (self.Y - py) ** 2 + (self.Z - pz) ** 2 <= r * r
        self.put(m, kind)
        return m

    def cone(self, base, tip, r, kind):
        """A cone from a round base (radius r) to a point."""
        a, b = np.array(base, np.float32), np.array(tip, np.float32)
        ab = b - a
        L2 = float(ab @ ab)
        t = ((self.X - a[0]) * ab[0] + (self.Y - a[1]) * ab[1] + (self.Z - a[2]) * ab[2]) / L2
        px, py, pz = a[0] + t * ab[0], a[1] + t * ab[1], a[2] + t * ab[2]
        dist2 = (self.X - px) ** 2 + (self.Y - py) ** 2 + (self.Z - pz) ** 2
        m = (t >= 0) & (t <= 1) & (dist2 <= (r * (1 - t)) ** 2)
        self.put(m, kind)
        return m

    def box(self, lo, hi, kind):
        m = (self.X >= lo[0]) & (self.X <= hi[0]) & (self.Y >= lo[1]) & (self.Y <= hi[1]) & (self.Z >= lo[2]) & (self.Z <= hi[2])
        self.put(m, kind)
        return m

    def mark_surface(self, line_pts, on_kind, kind, axis=1, front=True):
        """Paints a line (list of (x, z) points) onto the front surface of voxels of `on_kind` (scars, stripes)."""
        for x, z in line_pts:
            xi, zi = int(round(x)), int(round(z))
            col = np.nonzero(self.kind[xi, :, zi] == on_kind)[0]
            if len(col):
                self.kind[xi, col.max() if front else col.min(), zi] = kind

    # ---- shading ---------------------------------------------------------------------------------------------------
    def normals(self, radius=2):
        """Surface normals from the occupancy around each voxel (a wider window = rounder, calmer shading)."""
        occ = (self.kind > 0).astype(np.float32)
        n = np.zeros(occ.shape + (3,), np.float32)
        r = range(-radius, radius + 1)
        for dx in r:
            for dy in r:
                for dz in r:
                    if dx == dy == dz == 0 or dx * dx + dy * dy + dz * dz > radius * radius + 1:
                        continue
                    s = np.roll(occ, (dx, dy, dz), (0, 1, 2))      # occupancy of the neighbour at -offset
                    n[..., 0] += s * dx
                    n[..., 1] += s * dy
                    n[..., 2] += s * dz
        n = -n
        ln = np.linalg.norm(n, axis=3, keepdims=True)
        return n / np.maximum(ln, 1e-6)


def render(model, ramps, size=64, yaw=0.0, pitch=0.0, scale=1.3, center=None, light=(-0.55, 0.35, 0.75), ink="#1a0d12",
           thresholds=(0.8, 0.45, 0.05), inner_outline=2.5, ss=3):
    """Draws the model: yaw turns it about the vertical axis (0 = front towards the viewer), pitch tips it forward.
    ramps: kind -> [highlight, light, mid, dark] colours. Returns an RGBA PIL image of size x size."""
    idx = np.argwhere(model.kind > 0)
    kinds = model.kind[tuple(idx.T)]
    nrm = model.normals()[tuple(idx.T)]
    if center is None:
        center = np.array([model.w, model.d, model.h], np.float32) / 2.0
    p = idx.astype(np.float32) - np.array(center, np.float32)
    cy_, sy_ = np.cos(yaw), np.sin(yaw)
    cp, sp = np.cos(pitch), np.sin(pitch)

    def rot(v):
        x = v[:, 0] * cy_ + v[:, 1] * sy_
        y = -v[:, 0] * sy_ + v[:, 1] * cy_
        z = v[:, 2]
        y2 = y * cp - z * sp
        z2 = y * sp + z * cp
        return np.stack([x, y2, z2], 1)

    pr, nr = rot(p), rot(nrm)
    L = np.array(light, np.float32)
    L /= np.linalg.norm(L)
    facing = nr @ L
    tone = np.where(facing > thresholds[0], 0, np.where(facing > thresholds[1], 1, np.where(facing > thresholds[2], 2, 3)))
    for k in model.flat:
        tone = np.where(kinds == k, 2, tone)
    S = size * ss                                               # drawn ss times larger, then each block votes for its colour
    sx = S / 2.0 + pr[:, 0] * scale * ss
    sy = S * 0.55 - pr[:, 2] * scale * ss
    depth = pr[:, 1]
    half = 0.53 * scale * ss
    rcol = {k: [rgb(c) for c in v] for k, v in ramps.items()}
    col = np.zeros((S, S, 3), np.uint8)
    dep = np.full((S, S), -1e9, np.float32)
    order = np.argsort(depth)                                   # far to near: near voxels overwrite
    for i in order:
        x0, x1 = int(np.floor(sx[i] - half + 0.5)), int(np.ceil(sx[i] + half - 0.5))
        y0, y1 = int(np.floor(sy[i] - half + 0.5)), int(np.ceil(sy[i] + half - 0.5))
        x0, y0 = max(x0, 0), max(y0, 0)
        x1, y1 = min(x1, S - 1), min(y1, S - 1)
        if x1 < x0 or y1 < y0:
            continue
        col[y0:y1 + 1, x0:x1 + 1] = rcol[int(kinds[i])][int(tone[i])]
        dep[y0:y1 + 1, x0:x1 + 1] = depth[i]
    if ss > 1:
        code = (col[..., 0].astype(np.int64) << 16) | (col[..., 1].astype(np.int64) << 8) | col[..., 2]
        code = np.where(dep > -1e8, code, -1)
        blocks = code.reshape(size, ss, size, ss).transpose(0, 2, 1, 3).reshape(size, size, ss * ss)
        dblocks = dep.reshape(size, ss, size, ss).transpose(0, 2, 1, 3).reshape(size, size, ss * ss)
        ncol = np.zeros((size, size, 3), np.uint8)
        ndep = np.full((size, size), -1e9, np.float32)
        for y in range(size):
            for x in range(size):
                b = blocks[y, x]
                solid = b[b >= 0]
                if len(solid) * 2 < len(b):
                    continue
                vals, cnt = np.unique(solid, return_counts=True)
                v = vals[cnt.argmax()]
                ncol[y, x] = ((v >> 16) & 255, (v >> 8) & 255, v & 255)
                ndep[y, x] = dblocks[y, x][b == v].max()
        col, dep = ncol, ndep
    filled = dep > -1e8
    out = np.zeros((size, size, 4), np.uint8)
    out[filled, :3] = col[filled]
    out[filled, 3] = 255
    inkc = rgb(ink)
    # outlines: outside the silhouette, and where a nearer part overlaps a farther one
    pad = np.pad(filled, 1)
    dpad = np.pad(dep, 1, constant_values=-1e9)
    edge = ~filled & (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:])
    inner = np.zeros_like(filled)
    for dy_, dx_ in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nb = dpad[1 + dy_:size + 1 + dy_, 1 + dx_:size + 1 + dx_]
        inner |= filled & (nb > dep + inner_outline)
    mark = edge | inner
    out[mark, :3] = inkc
    out[mark, 3] = 255
    return Image.fromarray(out, "RGBA")
