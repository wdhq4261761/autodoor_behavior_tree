from bt_core.registry import NodeRegistry
from bt_core.serializer import Serializer


def test_resolve_unique_suffix():
    NodeRegistry.register("demo_plugin.DemoNode", type("DemoNode", (), {}))
    try:
        assert NodeRegistry.resolve_type("DemoNode") == "demo_plugin.DemoNode"
    finally:
        NodeRegistry.unregister("demo_plugin.DemoNode")


def test_serializer_deserializes_short_plugin_name():
    class DemoNode:
        def __init__(self, config=None, **kwargs):
            self.config = config or {}
            self.name = "demo"
            self.children = []

        def add_child(self, child):
            self.children.append(child)

        def get_type(self):
            return "demo_plugin.DemoNode"

        @classmethod
        def from_dict(cls, data):
            return cls(config=data.get("config"))

    NodeRegistry.register("demo_plugin.DemoNode", DemoNode)
    try:
        root, _, _ = Serializer.deserialize({
            "root_node": "n1",
            "nodes": {"n1": {"id": "n1", "type": "DemoNode", "config": {}}},
            "connections": [],
        })
        assert root is not None
        assert root.children == []
    finally:
        NodeRegistry.unregister("demo_plugin.DemoNode")


def test_preflight_accepts_short_plugin_name():
    from bt_core.preflight import validate_tree_data

    NodeRegistry.register("demo_plugin.DemoNode", type("DemoNode", (), {}))
    try:
        report = validate_tree_data({
            "root_node": "n1",
            "nodes": {"n1": {"id": "n1", "type": "DemoNode", "config": {}}},
            "connections": [],
        }, None)

        assert not any(issue.code == "UNKNOWN_NODE_TYPE" for issue in report.issues)
    finally:
        NodeRegistry.unregister("demo_plugin.DemoNode")
