import json
import os
import zipfile

import pytest

from bt_utils.package_importer import PackageImporter


def _make_package(path, name="demo", marker="new"):
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("project.json", json.dumps({
            "project_info": {"name": name}, "main_tree": "tree.json"
        }))
        zf.writestr("tree.json", json.dumps({
            "root_node": None, "nodes": {}, "connections": [], "marker": marker
        }))
        zf.writestr("docs/manual.md", "用户文档")


def test_import_does_not_destroy_existing_project_when_overwrite_false(tmp_path):
    package = tmp_path / "demo.zip"
    _make_package(package)

    target = tmp_path / "target"
    existing = target / "demo"
    existing.mkdir(parents=True)
    (existing / "keep.txt").write_text("keep", encoding="utf-8")

    ok, message, path = PackageImporter().import_from_zip(
        str(package), str(target), overwrite=False
    )

    assert ok is False
    assert message == "PROJECT_EXISTS"
    assert (existing / "keep.txt").read_text(encoding="utf-8") == "keep"


def test_import_failure_keeps_existing_project(tmp_path, monkeypatch):
    package = tmp_path / "demo.zip"
    _make_package(package)

    target = tmp_path / "target"
    existing = target / "demo"
    existing.mkdir(parents=True)
    (existing / "keep.txt").write_text("keep", encoding="utf-8")

    import bt_utils.package_importer as mod

    def boom(self, zip_path):
        raise RuntimeError("bad package")

    monkeypatch.setattr(mod.PackageImporter, "get_project_root_in_zip", boom)

    ok, message, path = PackageImporter().import_from_zip(
        str(package), str(target), overwrite=True
    )

    assert ok is False
    assert (existing / "keep.txt").read_text(encoding="utf-8") == "keep"
    assert not [p for p in os.listdir(target) if p.startswith(".import-")]


def test_import_rejects_project_name_escaping_target(tmp_path):
    package = tmp_path / "evil.zip"
    _make_package(package, name="../escape")

    target = tmp_path / "target"
    target.mkdir()

    ok, message, path = PackageImporter().import_from_zip(
        str(package), str(target), overwrite=True
    )

    assert ok is False
    assert message == "无效的项目名称"
    assert not (tmp_path / "escape").exists()
