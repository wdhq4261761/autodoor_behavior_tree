import os
import time

from bt_utils.resource_service import ResourceService


def test_docs_are_never_moved_to_cache(tmp_path):
    project = tmp_path / "p"
    docs = project / "docs"
    docs.mkdir(parents=True)
    manual = docs / "manual.md"
    manual.write_text("用户手册", encoding="utf-8")
    old = time.time() - 30 * 24 * 3600
    os.utime(manual, (old, old))

    removed = ResourceService.cleanup_unreferenced_files(str(project), set())

    assert manual.exists()
    assert str(manual) not in removed


def test_moved_file_gets_fresh_cache_age(tmp_path):
    project = tmp_path / "p"
    templates = project / "images" / "templates"
    templates.mkdir(parents=True)
    image = templates / "a.png"
    image.write_bytes(b"x")
    old = time.time() - 30 * 24 * 3600
    os.utime(image, (old, old))

    moved = ResourceService.move_to_cache("./images/templates/a.png", str(project))

    assert moved and os.path.exists(moved)
    assert time.time() - os.path.getmtime(moved) < 60
