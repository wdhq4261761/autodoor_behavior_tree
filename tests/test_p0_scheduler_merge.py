import json
import os
import time

from bt_cli.scheduler import Scheduler


def test_two_schedulers_do_not_overwrite_each_other(tmp_path, monkeypatch):
    schedules = tmp_path / "schedules.json"
    monkeypatch.setattr(Scheduler, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(Scheduler, "SCHEDULES_FILE", str(schedules))

    tree = tmp_path / "tree.json"
    tree.write_text("{}", encoding="utf-8")

    s1 = Scheduler()
    s1.add_task("A", str(tree))
    s1.add_task("C", str(tree))

    s2 = Scheduler()
    s2.add_task("B", str(tree))

    data = json.loads(schedules.read_text(encoding="utf-8"))
    names = sorted(task["name"] for task in data["tasks"])

    assert names == ["A", "B", "C"]


def test_reload_picks_up_external_changes(tmp_path, monkeypatch):
    schedules = tmp_path / "schedules.json"
    monkeypatch.setattr(Scheduler, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(Scheduler, "SCHEDULES_FILE", str(schedules))

    tree = tmp_path / "tree.json"
    tree.write_text("{}", encoding="utf-8")

    s1 = Scheduler()
    s1.add_task("A", str(tree))

    s2 = Scheduler()
    s2.add_task("B", str(tree))

    s1._reload()

    assert {t.name for t in s1.list_tasks()} == {"A", "B"}


def test_stale_scheduler_save_keeps_external_tasks(tmp_path, monkeypatch):
    schedules = tmp_path / "schedules.json"
    monkeypatch.setattr(Scheduler, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(Scheduler, "SCHEDULES_FILE", str(schedules))

    tree = tmp_path / "tree.json"
    tree.write_text("{}", encoding="utf-8")

    # 两个实例都在写盘前创建，模拟 GUI 与 CLI 各自持有旧快照
    s1 = Scheduler()
    s2 = Scheduler()

    s1.add_task("A", str(tree))
    s2.add_task("B", str(tree))

    data = json.loads(schedules.read_text(encoding="utf-8"))
    names = sorted(task["name"] for task in data["tasks"])

    assert names == ["A", "B"]


def test_stale_lock_is_reclaimed(tmp_path, monkeypatch):
    schedules = tmp_path / "schedules.json"
    monkeypatch.setattr(Scheduler, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(Scheduler, "SCHEDULES_FILE", str(schedules))

    tree = tmp_path / "tree.json"
    tree.write_text("{}", encoding="utf-8")

    lock = tmp_path / "schedules.json.lock"
    lock.write_text("stale", encoding="utf-8")
    old = time.time() - 3600
    os.utime(lock, (old, old))

    scheduler = Scheduler()
    assert scheduler.add_task("A", str(tree))


def test_corrupt_schedule_file_is_backed_up(tmp_path, monkeypatch):
    schedules = tmp_path / "schedules.json"
    schedules.write_text("{broken", encoding="utf-8")
    monkeypatch.setattr(Scheduler, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(Scheduler, "SCHEDULES_FILE", str(schedules))

    tree = tmp_path / "tree.json"
    tree.write_text("{}", encoding="utf-8")

    scheduler = Scheduler()
    assert scheduler.add_task("A", str(tree))

    backups = list(tmp_path.glob("schedules.json.corrupt-*"))
    assert backups
    data = json.loads(schedules.read_text(encoding="utf-8"))
    assert [t["name"] for t in data["tasks"]] == ["A"]
