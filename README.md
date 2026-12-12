# naparimer

napari tools for the lab's zarr microscope data:

- **Drag-and-drop reader**
  - **New format** (`XXX_c1.zarr … XXX_c4.zarr`, one camera per channel): drop
    any one channel and all of `XXX_cN.zarr` open as layers `XXX_c1`, `XXX_c2`, …
    Each channel is squared (undoing the sqrt encoding), reordered and
    flipped/transposed per camera, like `read_im_`.
  - **Old format** (one camera; `XXX.zarr` + `XXX.xml`, colours interleaved
    frame by frame): drop `XXX.zarr` (or `XXX.xml`) and the colours open as
    layers `XXX_c1`, `XXX_c2`, …, exactly as the old `read_im` returns them.
  - The same set from another folder opens again as `XXX_c1 [1]`, …;
    re-dropping something already open adds nothing.
  - Data is read lazily, so only the plane on screen is loaded. Each layer's
    stage position from the `.xml` is in `layer.metadata["stage_xy"]`.
  - Any other `.zarr` is opened by napari's own reader, as usual.
- **Mosaic > Make mosaic…** (also under *File > IO Utilities*): pick one or
  more folders, set parameters, and the mosaic is built in the background
  (port of `get_mosaic_image_T`). It writes `mosaics/<folder>_col<icol>.png`,
  `…_annot.png` (and `.tiff` if asked) next to the first folder, and shows the
  mosaic plus field-of-view labels in napari. Works for both formats.
  `pad = -1` (default) crops each tile automatically from the overlap with
  its neighbours.

## Install

Into an existing environment that has napari:

```
pip install "git+https://github.com/BogdanBintu/naparimer.git"
```

Into a fresh environment (also installs napari and Qt):

```
conda create -n naparimer python=3.12
conda activate naparimer
pip install "naparimer[all] @ git+https://github.com/BogdanBintu/naparimer.git"
naparimer --shortcut
```

`naparimer --shortcut` puts a `naparimer.bat` launcher on the Desktop that
opens napari from that environment (whatever it is called), so from then on
a double-click is enough.

To update to the latest version later:

```
conda activate naparimer
pip install --upgrade "naparimer[all] @ git+https://github.com/BogdanBintu/naparimer.git"
```

For a copy you can edit (changes apply on the next napari start):

```
git clone https://github.com/BogdanBintu/naparimer.git
pip install -e naparimer
```

In a clone on Windows, `windows\install_naparimer.bat [env]` does the editable
install into an existing conda environment (default `naparimer`) and makes
the Desktop launcher; `windows\open_naparimer.bat [env]` starts napari.

## Use

```
naparimer              # napari with the Mosaic menu
naparimer X_c1.zarr    # ... and open files
naparimer --setup      # only set napari's reader preferences
naparimer --shortcut   # Desktop launcher for the current environment
```

`naparimer` sets napari's reader preferences each time it starts, so
`.zarr` folders go to the right reader without a "which reader?" dialog. If
you only ever start plain `napari`, run `naparimer --setup` once.

## Settings

Edit these at the top of the files (an editable install picks them up on
the next start):

| File | Setting | Default |
|---|---|---|
| `src/naparimer/_reader.py` | `REORDER_COLORS`, `FH_FV_TS` (new format, per camera) | no reorder; per-camera flips |
| | `UNDO_SQRT` | `True` |
| | `COLORMAPS`, `BLENDING` | gray, translucent |
| | `DUPLICATE_SUFFIX` | `" [{index}]"` |
| `src/naparimer/_mosaic.py` | `DEFAULTS` (dialog defaults) | `resc=4, icol=0, frame=20, force=True, pad=-1, save_tiff=False, um_per_pix=0.1083333` |

## Tests

```
pip install -e ".[test]"
pytest
```
