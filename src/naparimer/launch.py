"""`naparimer` command: start napari with the Mosaic menu.

    naparimer                    open napari
    naparimer path\\to\\X_c1.zarr  open napari with files
    naparimer --setup            only set napari's reader preferences
"""
import sys


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    from .settings import configure_napari

    if argv[:1] in (["--setup"], ["-s"]):
        configure_napari(verbose=True)
        return
    if argv[:1] in (["--help"], ["-h"]):
        print(__doc__)
        return

    import napari

    from ._mosaic_gui import add_mosaic_menu

    configure_napari()
    viewer = napari.Viewer()
    add_mosaic_menu(viewer)
    if argv:
        viewer.open(argv, plugin=None)
    napari.run()


if __name__ == "__main__":
    main()
