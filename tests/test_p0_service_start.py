from bt_services.registry import ServiceRegistry


class _FakeService:
    def __init__(self):
        self.started = 0

    def start(self):
        self.started += 1

    def stop(self):
        pass


def test_start_all_can_exclude_tree_service():
    registry = ServiceRegistry()
    tree = _FakeService()
    other = _FakeService()
    registry.register("tree", tree)
    registry.register("data", other)

    registry.start_all(exclude={"tree"})

    assert tree.started == 0
    assert other.started == 1
