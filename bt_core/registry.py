from typing import Dict, Type, Any, Optional

from .nodes import Node


class NodeRegistry:
    _node_types: Dict[str, Type[Node]] = {}

    @classmethod
    def register(cls, node_type: str, node_class: Type[Node]) -> None:
        cls._node_types[node_type] = node_class

    @classmethod
    def unregister(cls, node_type: str) -> None:
        if node_type in cls._node_types:
            del cls._node_types[node_type]

    @classmethod
    def get(cls, node_type: str) -> Optional[Type[Node]]:
        return cls._node_types.get(node_type)

    @classmethod
    def resolve_type(cls, node_type: str) -> str:
        """把裸类名解析为实际注册 key；歧义时保持原样。"""
        if node_type in cls._node_types:
            return node_type
        matches = [
            key for key in cls._node_types
            if key.rsplit(".", 1)[-1] == node_type
        ]
        return matches[0] if len(matches) == 1 else node_type

    @classmethod
    def create_node(cls, data: Dict[str, Any]) -> Optional[Node]:
        node_type = cls.resolve_type(data.get("type", ""))
        node_class = cls.get(node_type)

        if node_class is None:
            return None

        return node_class.from_dict({**data, "type": node_type})

    @classmethod
    def list_types(cls) -> Dict[str, Type[Node]]:
        return dict(cls._node_types)


def register_core_nodes():
    from .nodes import SequenceNode, SelectorNode, ParallelNode, StartNode, RandomNode, SubtreeNode

    NodeRegistry.register("SequenceNode", SequenceNode)
    NodeRegistry.register("SelectorNode", SelectorNode)
    NodeRegistry.register("ParallelNode", ParallelNode)
    NodeRegistry.register("RandomNode", RandomNode)
    NodeRegistry.register("StartNode", StartNode)
    NodeRegistry.register("SubtreeNode", SubtreeNode)


def register_all_nodes():
    from .nodes import SequenceNode, SelectorNode, ParallelNode, StartNode, RandomNode, SubtreeNode
    
    NodeRegistry.register("SequenceNode", SequenceNode)
    NodeRegistry.register("SelectorNode", SelectorNode)
    NodeRegistry.register("ParallelNode", ParallelNode)
    NodeRegistry.register("RandomNode", RandomNode)
    NodeRegistry.register("StartNode", StartNode)
    NodeRegistry.register("SubtreeNode", SubtreeNode)
    
    from bt_nodes.actions.keyboard import KeyPressNode
    from bt_nodes.actions.mouse import MouseClickNode, MouseMoveNode
    from bt_nodes.actions.scroll import MouseScrollNode
    from bt_nodes.actions.delay import DelayNode
    from bt_nodes.actions.variable import SetVariableNode
    from bt_nodes.actions.script import ScriptNode
    from bt_nodes.actions.code import CodeNode
    from bt_nodes.actions.alarm import AlarmNode
    from bt_nodes.actions.text_input import TextInputNode
    from bt_nodes.actions.start_tree import StartTreeNode
    from bt_nodes.actions.stop_tree import StopTreeNode

    NodeRegistry.register("KeyPressNode", KeyPressNode)
    NodeRegistry.register("MouseClickNode", MouseClickNode)
    NodeRegistry.register("MouseMoveNode", MouseMoveNode)
    NodeRegistry.register("MouseScrollNode", MouseScrollNode)
    NodeRegistry.register("DelayNode", DelayNode)
    NodeRegistry.register("SetVariableNode", SetVariableNode)
    NodeRegistry.register("ScriptNode", ScriptNode)
    NodeRegistry.register("CodeNode", CodeNode)
    NodeRegistry.register("AlarmNode", AlarmNode)
    NodeRegistry.register("TextInputNode", TextInputNode)
    NodeRegistry.register("StartTreeNode", StartTreeNode)
    NodeRegistry.register("StopTreeNode", StopTreeNode)
    
    from bt_nodes.conditions.ocr import OCRConditionNode
    from bt_nodes.conditions.image import ImageConditionNode
    from bt_nodes.conditions.color import ColorConditionNode
    from bt_nodes.conditions.number import NumberConditionNode
    from bt_nodes.conditions.variable import VariableConditionNode
    from bt_nodes.conditions.text_extract import TextExtractNode
    
    NodeRegistry.register("OCRConditionNode", OCRConditionNode)
    NodeRegistry.register("ImageConditionNode", ImageConditionNode)
    NodeRegistry.register("ColorConditionNode", ColorConditionNode)
    NodeRegistry.register("NumberConditionNode", NumberConditionNode)
    NodeRegistry.register("VariableConditionNode", VariableConditionNode)
    NodeRegistry.register("TextExtractNode", TextExtractNode)

    from bt_nodes.network.http_request_node import HTTPRequestNode
    from bt_nodes.network.api_condition_node import APIConditionNode
    from bt_nodes.network.websocket_node import WebSocketNode
    from bt_nodes.message.publish_node import MessagePublishNode
    from bt_nodes.message.subscribe_node import MessageSubscribeNode

    NodeRegistry.register("HTTPRequestNode", HTTPRequestNode)
    NodeRegistry.register("APIConditionNode", APIConditionNode)
    NodeRegistry.register("WebSocketNode", WebSocketNode)
    NodeRegistry.register("MessagePublishNode", MessagePublishNode)
    NodeRegistry.register("MessageSubscribeNode", MessageSubscribeNode)
