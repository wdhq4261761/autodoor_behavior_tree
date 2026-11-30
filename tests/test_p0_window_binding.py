from bt_core.nodes import StartNode


class _Child:
    def __init__(self):
        self.ticks = 0
        self.config = type("C", (), {"enabled": True})()

    def tick(self, context):
        self.ticks += 1
        return "success"


def test_start_node_fails_when_required_window_not_found(monkeypatch):
    import bt_core.nodes as nodes_mod
    from bt_core.config import NodeConfig

    node = StartNode(config=NodeConfig(extra={
        "bind_window": True,
        "window_title": "不存在的窗口",
    }))
    child = _Child()
    node.children = [child]

    monkeypatch.setattr(nodes_mod.StartNode, "_bind_window_to_context", lambda self, ctx: False)

    status = node._tick_internal(context=object())

    assert str(status).lower().endswith("failure")
    assert child.ticks == 0
