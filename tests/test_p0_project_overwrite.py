import pytest

from bt_utils.project_manager import ProjectManager


def test_create_project_refuses_non_empty_existing_dir(tmp_path):
    root = tmp_path / "demo"
    root.mkdir()
    (root / "keep.txt").write_text("keep", encoding="utf-8")

    with pytest.raises(FileExistsError):
        ProjectManager(str(root)).create_project("demo")

    assert (root / "keep.txt").read_text(encoding="utf-8") == "keep"


def test_create_project_allows_empty_dir(tmp_path):
    root = tmp_path / "demo"
    root.mkdir()

    ProjectManager(str(root)).create_project("demo")

    assert (root / "project.json").exists()
