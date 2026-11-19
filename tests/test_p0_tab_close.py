from unittest.mock import Mock

from bt_gui.bt_editor.editor import BehaviorTreeEditor


def test_close_aborts_when_save_fails(monkeypatch):
    monkeypatch.setattr(
        "bt_gui.bt_editor.editor.messagebox.askyesnocancel",
        lambda *a, **k: True,
    )
    editor = BehaviorTreeEditor.__new__(BehaviorTreeEditor)
    editor.tab_bar = Mock()
    editor.tab_manager = Mock()
    editor._fallback_project_root = None
    editor._fallback_file_path = None
    editor._fallback_project_manager = None

    instance = Mock()
    instance.is_running = False
    instance.modified = True
    instance.canvas = None
    editor.tab_manager.get_tab.return_value = instance

    editor._save_tab = Mock(return_value=False)

    editor._handle_tab_close("tab-1")

    editor.tab_manager.remove_tab.assert_not_called()
    editor.tab_bar.remove_tab.assert_not_called()
