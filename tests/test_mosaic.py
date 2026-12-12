import os

import numpy as np
from conftest import make_new_set, make_old_fast, reference_read_im_old

from naparimer._mosaic import DEFAULTS, auto_pad, compose_mosaic, get_mosaic_image_T, list_tiles


def test_auto_pad_from_overlap():
    rng = np.random.default_rng(0)
    gx, gy = np.meshgrid(np.arange(6) * 90.0, np.arange(4) * 95.0, indexing="ij")
    xs = gx.ravel() + rng.normal(0, 0.05, gx.size)
    ys = gy.ravel() + rng.normal(0, 0.05, gy.size)
    # 1000 px tiles at 0.1 um/px = 100 um: overlap 100 px along x, 50 px along y
    px, py = auto_pad(xs, ys, (1000, 1000), 0.1)
    assert px in (49, 50) and py in (24, 25)
    assert auto_pad([0.0], [0.0], (1000, 1000), 0.1) == (0, 0)            # single tile
    assert auto_pad([0, 120, 240], [0, 0, 0], (1000, 1000), 0.1) == (0, 0)  # gaps


def _grid_new(folder, n=3, step_um=80.0):
    k = 0
    for r in range(n):
        for c in range(n):
            make_new_set(folder, f"scan__{k:03d}", shape=(25, 200, 200), x=c * step_um, y=r * step_um, seed=k)
            k += 1


def test_mosaic_new_format(tmp_path):
    _grid_new(tmp_path / "set1")
    r = get_mosaic_image_T([str(tmp_path / "set1")], **{**DEFAULTS, "resc": 1, "pad": 10})
    assert len(r["files"]) == 9 and r["pad_used"] == (10, 10)
    assert r["labels"][:2] == ["000", "001"]
    assert all(os.path.exists(p) for p in r["saved"])
    # auto: 200 px tiles, step 80 um / 0.1083333 = 738 px > tile -> no overlap, no crop
    r = get_mosaic_image_T([str(tmp_path / "set1")], **{**DEFAULTS, "resc": 1})
    assert r["pad_used"] == (0, 0)


def test_mosaic_old_format_matches_read_im(tmp_path):
    for k, x in enumerate((0.0, 20.0)):
        make_old_fast(tmp_path / "old", f"Conv_zscan2__{k:04d}", nz=3, hw=(200, 200), x=x, y=0.0, seed=k)
    tiles = list_tiles([str(tmp_path / "old")], 0)
    assert [os.path.basename(t) for t in tiles] == ["Conv_zscan2__0000.xml", "Conv_zscan2__0001.xml"]
    params = {**DEFAULTS, "icol": 1, "frame": 2, "resc": 2, "pad": None}
    r = get_mosaic_image_T([str(tmp_path / "old")], **params)
    ims, xs, ys = [], [], []
    for t in tiles:
        im, x, y = reference_read_im_old(t.replace(".xml", ".zarr"), return_pos=True)
        ims.append(np.array(im[1][2, ::2, ::2], dtype=np.float32))
        xs.append(x)
        ys.append(y)
    np.testing.assert_array_equal(r["mosaic"], compose_mosaic(ims, xs, ys, um_per_pix=params["um_per_pix"] * 2))
    # auto crop: tiles 100 px at 0.2167 um/px, 20 um apart = 92.3 px -> overlap 7.7 -> 3 px per side
    r = get_mosaic_image_T([str(tmp_path / "old")], **{**params, "pad": -1})
    assert r["pad_used"] == (3, 3)
