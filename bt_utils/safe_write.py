"""原子写入与目录替换工具：避免写入中断导致数据丢失。"""
import json
import os
import shutil
import tempfile


def atomic_write_text(path, text, encoding="utf-8"):
    """原子写入文本：先写同目录临时文件并 fsync，再用 os.replace 覆盖目标。"""
    directory = os.path.dirname(os.path.abspath(path))
    fd, tmp_path = tempfile.mkstemp(prefix=".tmp-", dir=directory)
    try:
        try:
            stream = os.fdopen(fd, "w", encoding=encoding, newline="\n")
        except BaseException:
            # fdopen 失败时句柄仍打开，须先关闭，否则 Windows 下无法删除临时文件
            os.close(fd)
            raise
        with stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp_path, path)
    except BaseException:
        # 任何失败都清理临时文件，保证原目标文件保持不变
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def atomic_write_json(path, data, indent=2):
    """原子写入 JSON：UTF-8 编码并保留中文（ensure_ascii=False）。"""
    text = json.dumps(data, ensure_ascii=False, indent=indent)
    atomic_write_text(path, text)


def _remove(path):
    """删除文件或目录，不存在时忽略。"""
    if os.path.isdir(path):
        shutil.rmtree(path)
    elif os.path.exists(path):
        os.unlink(path)


def swap_directory(staged_dir, target_dir, backup_suffix=".bak"):
    """用 staged_dir 替换 target_dir：旧目录先备份，失败则回滚。"""
    backup = target_dir + backup_suffix
    _remove(backup)  # 清理可能残留的旧备份
    if not os.path.exists(target_dir):
        os.rename(staged_dir, target_dir)
        return
    os.rename(target_dir, backup)
    try:
        os.rename(staged_dir, target_dir)
    except BaseException as exc:
        # 第二次重命名失败：先尝试恢复备份；回滚也失败则提示备份位置
        try:
            os.rename(backup, target_dir)
        except BaseException as rollback_exc:
            raise RuntimeError(
                f"目录替换失败且回滚失败，原数据备份保留在: {backup}（{rollback_exc}）"
            ) from exc
        raise
    # 替换已成功，清理备份失败不应影响结果
    try:
        _remove(backup)
    except OSError:
        pass
