from bt_core.serializer import Serializer


def _tree(connections=None, children=None):
    node = {"id": "root", "type": "StartNode", "config": {}}
    if children is not None:
        node["children"] = children
    return {
        "root_node": "root",
        "nodes": {
            "root": node,
            "child": {"id": "child", "type": "StartNode", "config": {}},
        },
        "connections": connections or [],
    }


def test_top_level_connections_are_read_in_order():
    data = _tree(connections=[
        {"parent_id": "root", "child_id": "child"},
    ])

    assert list(Serializer.iter_edges(data)) == [("root", "child")]


def test_per_node_children_still_supported():
    data = _tree(children=["child"])

    assert list(Serializer.iter_edges(data)) == [("root", "child")]


def test_connections_take_precedence_when_both_exist():
    data = _tree(
        connections=[{"parent_id": "root", "child_id": "child"}],
        children=[],
    )

    assert list(Serializer.iter_edges(data)) == [("root", "child")]


def test_deserialize_uses_top_level_connections():
    root, _, _ = Serializer.deserialize(_tree(connections=[
        {"parent_id": "root", "child_id": "child"},
    ]))

    assert root is not None
    assert len(root.children) == 1


def test_non_dict_connection_is_ignored():
    data = _tree(connections=["bad"])

    assert list(Serializer.iter_edges(data)) == []
