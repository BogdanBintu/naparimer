"""napari reader preferences for naparimer.

napari asks "which reader?" when several plugins can open a folder. These
preferences make drag-and-drop go straight to the right reader:

* any XXX.zarr folder -> naparimer: opens XXX_cN.zarr channel sets and old-format
                         XXX.zarr; hands every other .zarr to napari's own reader
* every other folder   -> napari's built-in reader (napari's normal behaviour)

napari adds a trailing slash to folder paths before matching. The leading
"*?/" makes napari treat these patterns as more specific than "*/".
"""
from __future__ import annotations

PLUGIN = "naparimer"
PATTERNS = ["*?/*_c[0-9].zarr/", "*?/*_c[0-9][0-9].zarr/", "*?/*.zarr/"]
OLD_PLUGIN_NAMES = {"napari-zarr-channels"}  # earlier name of this plugin


def configure_napari(verbose: bool = False) -> dict:
    """Set the reader preferences (safe to call every time). Returns them."""
    from napari.settings import get_settings

    settings = get_settings()
    prefs = {k: v for k, v in settings.plugins.extension2reader.items() if v not in OLD_PLUGIN_NAMES}
    for pattern in PATTERNS:
        prefs[pattern] = PLUGIN
    prefs.setdefault("*/", "napari")
    if prefs != dict(settings.plugins.extension2reader):
        settings.plugins.extension2reader = prefs
        settings.save()
    if verbose:
        print("napari reader preferences:")
        for pattern, reader in prefs.items():
            print(f"  {pattern:28s} -> {reader}")
        print("Saved to", settings.config_path)
    return prefs


if __name__ == "__main__":
    configure_napari(verbose=True)
