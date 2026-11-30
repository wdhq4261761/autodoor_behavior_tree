import os

from bt_gui.bt_editor.property import PropertyPanel


class _FakeEditor:
    def __init__(self, root):
        self.project_root = root


class _FakeApp:
    def __init__(self, root):
        self.behavior_tree = _FakeEditor(root)


def test_cleanup_leaves_user_preview_files(tmp_path):
    images = tmp_path / "images"
    images.mkdir()
    user_file = images / "preview_user_asset.png"
    user_file.write_bytes(b"user")

    panel = PropertyPanel.__new__(PropertyPanel)
    panel.app = _FakeApp(str(tmp_path))

    panel.cleanup_preview_images()

    assert user_file.exists()


def test_cleanup_removes_only_cache_preview(tmp_path):
    cache = tmp_path / "cache" / "preview"
    cache.mkdir(parents=True)
    generated = cache / "preview_1.png"
    generated.write_bytes(b"tmp")

    panel = PropertyPanel.__new__(PropertyPanel)
    panel.app = _FakeApp(str(tmp_path))

    panel.cleanup_preview_images()

    assert not generated.exists()
