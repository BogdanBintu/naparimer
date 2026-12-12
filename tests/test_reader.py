import os

import numpy as np
import pytest
from conftest import drop, make_new_set, make_old_fast, make_old_slow, reference_read_im_old

from naparimer import _reader
from naparimer.settings import configure_napari


@pytest.fixture(autouse=True)
def _prefs():
    configure_napari()


def test_new_format_opens_whole_set(tmp_path, viewer):
    make_new_set(tmp_path, "scan__000", x=-1365.3, y=14603.2)
    names = drop(viewer, tmp_path / "scan__000_c2.zarr")
    assert names == [f"scan__000_c{c}" for c in (1, 2, 3, 4)]
    import zarr

    for pos, layer in enumerate(viewer.layers):  # squared + per-camera flips
        raw = np.asarray(zarr.open_array(str(tmp_path / f"scan__000_c{pos + 1}.zarr"), mode="r"))
        fh, fv, t = _reader.FH_FV_TS[pos]
        exp = (raw.astype(np.float32) ** 2)[:, :: (-1 if fv else 1), :: (-1 if fh else 1)]
        exp = exp.swapaxes(-2, -1) if t else exp
        np.testing.assert_array_equal(np.asarray(layer.data), exp)
    assert viewer.layers[0].metadata["stage_xy"] == (-1365.3, 14603.2)


def test_duplicates_and_same_name_from_other_folder(tmp_path, viewer):
    make_new_set(tmp_path / "a", "scan__000", seed=1)
    make_new_set(tmp_path / "b", "scan__000", seed=2)
    drop(viewer, tmp_path / "a" / "scan__000_c1.zarr")
    drop(viewer, *[tmp_path / "a" / f"scan__000_c{c}.zarr" for c in (1, 2, 3, 4)])
    assert len(viewer.layers) == 4  # nothing re-added
    names = drop(viewer, tmp_path / "b" / "scan__000_c3.zarr")
    assert names[4:] == [f"scan__000_c{c} [1]" for c in (1, 2, 3, 4)]


def test_old_format_fast_matches_read_im(tmp_path, viewer):
    make_old_fast(tmp_path, "Conv_zscan2__0000", x=116.8, y=-127.4)
    names = drop(viewer, tmp_path / "Conv_zscan2__0000.zarr")
    assert names == [f"Conv_zscan2__0000_c{c}" for c in (1, 2, 3, 4)]
    ref = np.asarray(reference_read_im_old(str(tmp_path / "Conv_zscan2__0000.zarr")))
    got = np.stack([np.asarray(layer.data) for layer in viewer.layers])
    np.testing.assert_array_equal(got, ref)
    assert viewer.layers[0].metadata["stage_xy"] == (116.8, -127.4)
    drop(viewer, tmp_path / "Conv_zscan2__0000.zarr")
    assert len(viewer.layers) == 4


def test_old_format_slow_via_xml_matches_read_im(tmp_path, viewer):
    make_old_slow(tmp_path, "Conv_zscan2__0007", nch=3)
    names = drop(viewer, tmp_path / "Conv_zscan2__0007.xml")
    assert names == [f"Conv_zscan2__0007_c{c}" for c in (1, 2, 3)]
    ref = np.asarray(reference_read_im_old(str(tmp_path / "Conv_zscan2__0007.zarr")))
    np.testing.assert_array_equal(np.stack([np.asarray(la.data) for la in viewer.layers]), ref)


def test_other_zarr_goes_to_napari_reader(tmp_path, viewer):
    import zarr

    zarr.create_array(str(tmp_path / "plain.zarr"), shape=(5, 6), dtype="uint8")
    drop(viewer, tmp_path / "plain.zarr")
    assert viewer.layers[-1].data.shape == (5, 6)


def test_preferences(tmp_path):
    from napari.plugins.utils import get_preferred_reader
    from napari.settings import get_settings

    settings = get_settings()
    settings.plugins.extension2reader = {**settings.plugins.extension2reader, "*?/*.zarr/": "napari-zarr-channels"}
    prefs = configure_napari()
    assert "napari-zarr-channels" not in prefs.values()
    os.makedirs(tmp_path / "x_c1.zarr")
    os.makedirs(tmp_path / "plainfolder")
    assert get_preferred_reader(str(tmp_path / "x_c1.zarr")) == "naparimer"
    assert get_preferred_reader(str(tmp_path / "plainfolder")) == "napari"
