from bt_core.context import ExecutionContext


class _Manager:
    def get_keyboard_method(self):
        return "pyautogui"

    def get_keyboard_engine(self, **kwargs):
        return None

    def get_mouse_method(self):
        return "pyautogui"

    def get_mouse_engine(self, **kwargs):
        return None


def test_key_press_returns_false_without_engine(monkeypatch):
    ctx = ExecutionContext.__new__(ExecutionContext)
    ctx._bound_window = None
    ctx._screenshot_cache = set()
    monkeypatch.setattr(ExecutionContext, "_get_input_manager", lambda self: _Manager())

    assert ctx.execute_key_press("a", "press", 0) is False
    assert ctx.execute_mouse_click("left", (1, 1)) is False
