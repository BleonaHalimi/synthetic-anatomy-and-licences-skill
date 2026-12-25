"""A small synthetic limb, drawn from signed distances, with the checks every such model needs. Needs only numpy.

    python draw_phantom.py            # run the checks
    python draw_phantom.py limb.npz   # and save one axial slice's tissue maps

World axes: z up, y to the front, x to the subject's right, in mm. Arrays are [z, y, x].
"""

import sys

import numpy as np

VOXEL = 0.5  # mm
FAR = 1e3  # distance given to points outside a shape's box
TISSUES = ("fat", "muscle", "marrow_water", "blood")
# Red marrow as a mixture, so that fat suppression darkens only its fat. The shares are an assumption.
RED_MARROW = (("fat", 1 / 3), ("marrow_water", 2 / 3))


def boxed(points, low, high, draw):
    """`draw` evaluated only between `low` and `high`, which must hold the shape and its soft edge."""
    inside = np.ones(points[0].shape, bool)
    for values, lo, hi in zip(points, low, high, strict=True):
        inside &= (values >= lo) & (values <= hi)
    out = np.full(points[0].shape, FAR)
    if inside.any():
        out[inside] = draw(*(values[inside] for values in points))
    return out


def rod(points, start, end, radius, grow=0.0):
    """Signed distance to a rod with rounded ends. Pass `grow` if you enlarge the shape afterwards, so that its box
    holds the larger shape as well."""
    a, b = np.asarray(start, float), np.asarray(end, float)
    margin = radius + grow + 2 * VOXEL

    def draw(z, y, x):
        p = np.stack([z, y, x], axis=-1) - a
        t = np.clip(p @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        return np.linalg.norm(p - t[..., None] * (b - a), axis=-1) - radius

    return boxed(points, np.minimum(a, b) - margin, np.maximum(a, b) + margin, draw)


def fill(structures, shape):
    """Share of each voxel per tissue. Structures come in priority order, each taking from what is left."""
    left = np.ones(shape)
    maps = {name: np.zeros(shape) for name in TISSUES}
    for what, distance in structures:
        taken = np.clip(0.5 - distance / VOXEL, 0, 1) * left
        left = left - taken
        for name, part in what:
            maps[name] += part * taken
    return maps


def limb(points):
    """Inside out: marrow, cortical bone (empty), a vessel, muscle, then fat under the skin."""
    top, bottom = (200.0, 0.0, 0.0), (-200.0, 0.0, 0.0)
    return fill(
        [
            (RED_MARROW, rod(points, bottom, top, 9)),
            ((), rod(points, bottom, top, 13)),  # cortical bone gives no signal, but takes up room
            ((("blood", 1.0),), rod(points, (-200, -18, 14), (200, -18, 14), 3)),  # behind and to the right
            ((("muscle", 1.0),), rod(points, bottom, top, 38)),
            ((("fat", 1.0),), rod(points, bottom, top, 38, grow=7) - 7),
        ],
        points[0].shape,
    )


def slab(plane, position, thickness, half=50.0):
    """World coordinates of the voxels in a slice, as [z, y, x] arrays, and the axis across the slice."""
    axis = {"axial": 0, "coronal": 1, "sagittal": 2}[plane]
    ranges = [np.arange(-half + VOXEL / 2, half, VOXEL)] * 3
    count = round(thickness / VOXEL)
    ranges[axis] = position + (np.arange(count) - (count - 1) / 2) * VOXEL
    return np.meshgrid(*ranges, indexing="ij"), axis


def load_slice(plane="axial", position=0.0, thickness=3.0):
    """Mean tissue shares across a slice, as a radiologist sees it: the subject's right on the left of an axial image,
    the front at the top. Both in-plane axes run the other way in the volume, so both are flipped."""
    points, axis = slab(plane, position, thickness)
    return {name: volume.mean(axis=axis)[::-1, ::-1] for name, volume in limb(points).items()}


def check():
    maps = load_slice()
    total = sum(maps.values())
    assert total.max() <= 1 + 1e-9 and min(m.min() for m in maps.values()) >= 0, "shares must stay between 0 and 1"

    n = total.shape[0]
    assert total[n // 2, n // 2 + round(11 / VOXEL)] < 0.01, "cortical bone should be empty"
    marrow = {name: maps[name][n // 2, n // 2] for name in ("fat", "marrow_water")}
    assert abs(marrow["fat"] - 1 / 3) < 1e-9 and abs(sum(marrow.values()) - 1) < 1e-9

    # The vessel is the asymmetric marker: behind (low in the image) and on the subject's right (left in the image).
    rows, columns = np.nonzero(maps["blood"] > 0.5)
    assert rows.mean() > n / 2 and columns.mean() < n / 2, "the image is flipped"

    # Area checks against geometry: a box that is too small, or a wrong soft edge, shows here.
    fat_ring = (maps["fat"].sum() - (maps["marrow_water"].sum() / 2)) * VOXEL**2
    assert abs(fat_ring / (np.pi * (45**2 - 38**2)) - 1) < 0.01, "the fat layer is cut off"
    assert abs(maps["blood"].sum() * VOXEL**2 / (np.pi * 3**2) - 1) < 0.03

    # The planes must agree where they cross.
    coronal, sagittal = load_slice("coronal", 0.25, 0.5), load_slice("sagittal", 0.25, 0.5)
    middle = n // 2 - 1  # the row or column at +0.25 mm after the flip
    thin = load_slice("axial", 0.25, 0.5)
    for name in TISSUES:
        assert np.allclose(coronal[name][middle], thin[name][middle]), "coronal and axial disagree"
        assert np.allclose(sagittal[name][middle], thin[name][:, middle]), "sagittal and axial disagree"
    print("All checks passed: shares, empty bone, marrow mix, orientation, areas, and three planes that agree")
    return maps


if __name__ == "__main__":
    result = check()
    if len(sys.argv) > 1:
        np.savez_compressed(sys.argv[1], **result)
        print(f"Saved {sys.argv[1]}")
