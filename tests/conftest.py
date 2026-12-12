import os
import tempfile

import numpy as np
import pytest

# Keep napari's settings (reader preferences) away from the user's real ones.
_CFG = tempfile.mkdtemp(prefix="naparimer-test-")
os.environ["NAPARI_CONFIG"] = os.path.join(_CFG, "settings.yaml")

NEW_XML = '<settings><acquisition><stage_position type="custom">{x:.2f},{y:.2f}</stage_position></acquisition></settings>'
OLD_XML = """<settings>
<camera1><flip_horizontal type="boolean">False</flip_horizontal><flip_vertical type="boolean">False</flip_vertical><transpose type="boolean">True</transpose></camera1>
<acquisition><stage_position type="custom">{x:.2f},{y:.2f}</stage_position></acquisition>
<film><filename type="string">{name}{ext}</filename></film>
<z_offsets type="string">0:-16:-0.4:{nch}</z_offsets>
</settings>"""


def make_new_set(folder, name, shape=(3, 40, 30), x=0.0, y=0.0, seed=0, nch=4):
    import zarr

    rng = np.random.default_rng(seed)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name + ".xml"), "w") as f:
        f.write(NEW_XML.format(x=x, y=y))
    for c in range(1, nch + 1):
        z = zarr.create_array(os.path.join(folder, f"{name}_c{c}.zarr"), shape=shape,
                              chunks=(1,) + shape[1:], dtype="uint8", overwrite=True)
        z[:] = rng.integers(0, 256, shape, dtype="uint8")
        z.attrs.update({"axes": ["t", "y", "x"]})


def make_old_fast(folder, name, nz=2, nch=5, hw=(40, 30), x=0.0, y=0.0, seed=0):
    import zarr

    rng = np.random.default_rng(seed)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name + ".xml"), "w") as f:
        f.write(OLD_XML.format(x=x, y=y, name=name, ext=".fast.zarr", nch=nch))
    z = zarr.create_array(os.path.join(folder, name + ".zarr"), shape=(nz * nch,) + hw,
                          chunks=(1,) + hw, dtype="uint8", zarr_format=2, overwrite=True)
    z[:] = rng.integers(0, 256, (nz * nch,) + hw, dtype="uint8")


def make_old_slow(folder, name, nz=2, nch=3, hw=(40, 30), seed=0):
    import zarr

    rng = np.random.default_rng(seed)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name + ".xml"), "w") as f:
        f.write(OLD_XML.format(x=0, y=0, name=name, ext=".dax", nch=nch))
    fov = name.split("_")[-1]
    z = zarr.create_array(os.path.join(folder, fov, "data"), shape=(1 + nz * nch,) + hw,
                          chunks=(1,) + hw, dtype="uint16", zarr_format=2, overwrite=True)
    z[:] = rng.integers(0, 4000, (1 + nz * nch,) + hw, dtype="uint16")


def reference_read_im_old(path, return_pos=False):
    """The lab's old-format read_im, verbatim (reference for the tests)."""
    import zarr, os, numpy as np  # noqa: E401,F401
    from dask import array as da

    xml_file = os.path.dirname(path) + os.sep + os.path.basename(path).split('.')[0] + '.xml'
    txt = open(xml_file, 'r').read()
    tag = '<z_offsets type="string">'
    zstack = txt.split(tag)[-1].split('</')[0]
    tag = '<stage_position type="custom">'
    x, y = eval(txt.split(tag)[-1].split('</')[0])
    nchannels = int(zstack.split(':')[-1])
    is_fast = '.fast.zarr' in txt
    if is_fast:
        image = da.from_zarr(path)
    else:
        dirname = os.path.dirname(path)
        fov = os.path.basename(path).split('_')[-1].split('.')[0]
        file_ = dirname + os.sep + fov + os.sep + 'data'
        image = da.from_zarr(file_)[1:]
    if image.dtype == 'uint8':
        image = image.astype(np.float32)
        image = image * image
    shape = image.shape
    nzs = (shape[0] // nchannels) * nchannels
    image = image[:nzs].reshape([shape[0] // nchannels, nchannels, shape[-2], shape[-1]])
    image = image.swapaxes(0, 1)
    if is_fast:
        image = da.array([image[1] + image[2], image[3], image[4], image[0]])
    if return_pos:
        return image, x, y
    return image


@pytest.fixture(scope="session", autouse=True)
def _plugins():
    from napari.plugins import _initialize_plugins

    _initialize_plugins()


@pytest.fixture
def viewer(monkeypatch):
    """Headless napari viewer, registered as the current viewer."""
    import napari
    from napari.components import ViewerModel

    v = ViewerModel()
    monkeypatch.setattr(napari, "current_viewer", lambda: v)
    return v


def drop(viewer, *paths):
    """What napari does on drag-and-drop."""
    viewer.open([os.path.abspath(os.fspath(p)) for p in paths], plugin=None)
    return [layer.name for layer in viewer.layers]
