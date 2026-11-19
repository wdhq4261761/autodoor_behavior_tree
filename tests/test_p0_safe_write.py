import json
import os

import pytest

from bt_utils.safe_write import atomic_write_text, atomic_write_json, swap_directory


def test_atomic_write_text_replaces_existing(tmp_path):
    target = tmp_path / "a.txt"
    target.write_text("old", encoding="utf-8")
    atomic_write_text(str(target), "new")
    assert target.read_text(encoding="utf-8") == "new"


def test_atomic_write_keeps_original_when_replace_fails(tmp_path, monkeypatch):
    target = tmp_path / "a.txt"
    target.write_text("old", encoding="utf-8")

    def boom(src, dst):
        raise OSError("replace failed")

    monkeypatch.setattr(os, "replace", boom)
    with pytest.raises(OSError):
        atomic_write_text(str(target), "new")
    assert target.read_text(encoding="utf-8") == "old"
    assert not [p for p in os.listdir(tmp_path) if p.startswith(".tmp-")]


def test_atomic_write_closes_fd_when_fdopen_fails(tmp_path, monkeypatch):
    target = tmp_path / "a.txt"
    target.write_text("old", encoding="utf-8")

    def boom(*args, **kwargs):
        raise OSError("fdopen failed")

    monkeypatch.setattr(os, "fdopen", boom)
    with pytest.raises(OSError):
        atomic_write_text(str(target), "new")
    assert target.read_text(encoding="utf-8") == "old"
    assert not [p for p in os.listdir(tmp_path) if p.startswith(".tmp-")]


def test_atomic_write_json_roundtrip(tmp_path):
    target = tmp_path / "a.json"
    atomic_write_json(str(target), {"名称": "项目", "值": 1})
    assert json.loads(target.read_text(encoding="utf-8"))["名称"] == "项目"


def test_swap_directory_replaces_and_cleans_backup(tmp_path):
    target = tmp_path / "project"
    target.mkdir()
    (target / "old.txt").write_text("old", encoding="utf-8")
    staged = tmp_path / "staged"
    staged.mkdir()
    (staged / "new.txt").write_text("new", encoding="utf-8")

    swap_directory(str(staged), str(target))

    assert (target / "new.txt").exists()
    assert not (target / "old.txt").exists()
    assert not staged.exists()
    assert not [p for p in os.listdir(tmp_path) if ".bak" in p]


def test_swap_directory_rolls_back_when_second_rename_fails(tmp_path, monkeypatch):
    target = tmp_path / "project"
    target.mkdir()
    (target / "old.txt").write_text("old", encoding="utf-8")
    staged = tmp_path / "staged"
    staged.mkdir()
    (staged / "new.txt").write_text("new", encoding="utf-8")

    real_rename = os.rename
    calls = {"count": 0}

    def flaky_rename(src, dst):
        calls["count"] += 1
        if calls["count"] == 2:
            raise OSError("second rename failed")
        return real_rename(src, dst)

    monkeypatch.setattr(os, "rename", flaky_rename)
    with pytest.raises(OSError):
        swap_directory(str(staged), str(target))
    assert (target / "old.txt").exists()
    assert not (target / "new.txt").exists()
    assert not [p for p in os.listdir(tmp_path) if ".bak" in p]


def test_swap_directory_reports_backup_when_rollback_also_fails(tmp_path, monkeypatch):
    target = tmp_path / "project"
    target.mkdir()
    (target / "old.txt").write_text("old", encoding="utf-8")
    staged = tmp_path / "staged"
    staged.mkdir()
    (staged / "new.txt").write_text("new", encoding="utf-8")

    real_rename = os.rename
    calls = {"count": 0}

    def flaky_rename(src, dst):
        calls["count"] += 1
        if calls["count"] == 1:
            return real_rename(src, dst)
        if calls["count"] == 2:
            raise OSError("swap failed")
        raise OSError("rollback failed")

    monkeypatch.setattr(os, "rename", flaky_rename)
    with pytest.raises(RuntimeError) as excinfo:
        swap_directory(str(staged), str(target))
    assert ".bak" in str(excinfo.value)
    assert "swap failed" in str(excinfo.value.__cause__)
    assert not target.exists()
    backup = tmp_path / "project.bak"
    assert backup.exists()
    assert (backup / "old.txt").exists()
