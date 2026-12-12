from pathlib import Path

from naparimer import shortcut


def test_launcher_for_conda_env(tmp_path, monkeypatch):
    root = tmp_path / "anaconda3"
    prefix = root / "envs" / "naparimer"
    (root / "Scripts").mkdir(parents=True)
    (root / "Scripts" / "activate.bat").write_text("")
    (prefix / "conda-meta").mkdir(parents=True)
    monkeypatch.delenv("CONDA_EXE", raising=False)
    text = shortcut.launcher_text(prefix)
    assert f'call "{root}\\Scripts\\activate.bat" "{prefix}"' in text
    assert f'"{prefix}\\Scripts\\naparimer.exe" %*' in text
    assert text.endswith("\r\n")


def test_launcher_for_plain_venv(tmp_path):
    text = shortcut.launcher_text(tmp_path / "venv")
    assert "activate.bat" not in text and "naparimer.exe" in text


def test_make_shortcut_writes_file(tmp_path):
    path = shortcut.make_shortcut(tmp_path)
    assert path == Path(tmp_path) / "naparimer.bat" and path.read_bytes().count(b"\r\n") >= 3
