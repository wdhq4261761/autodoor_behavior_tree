from unittest.mock import Mock

from bt_gui.script_tab import ScriptTab


def _bare_script_tab():
    tab = ScriptTab.__new__(ScriptTab)
    tab._modified = True
    tab.script_text = Mock()
    tab.script_file_path_var = Mock()
    tab.file_path = None
    tab.script_original_content = ""
    tab.winfo_toplevel = lambda: None
    return tab


def test_new_script_saves_when_user_chooses_yes(monkeypatch):
    tab = _bare_script_tab()
    saved = {"called": False}

    monkeypatch.setattr("bt_gui.script_tab.messagebox.askyesnocancel", lambda *a, **k: True)
    tab._save_script = lambda: saved.__setitem__("called", True) or True

    tab._new_script()

    assert saved["called"] is True
    tab.script_text.delete.assert_called_once()


def test_new_script_aborts_when_save_fails(monkeypatch):
    tab = _bare_script_tab()
    monkeypatch.setattr("bt_gui.script_tab.messagebox.askyesnocancel", lambda *a, **k: True)
    tab._save_script = lambda: False

    tab._new_script()

    tab.script_text.delete.assert_not_called()
