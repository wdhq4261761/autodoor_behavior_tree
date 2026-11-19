from bt_gui.plugin_panel import merge_config_values


def test_saved_values_override_schema_defaults():
    schema = {
        "width": {"type": "number", "default": 1},
        "height": {"type": "number", "default": 2},
    }
    saved = {"width": 7, "height": 3}

    merged = merge_config_values(schema, saved)

    assert merged == {"width": 7, "height": 3}


def test_missing_saved_value_falls_back_to_default():
    schema = {"width": {"type": "number", "default": 1}}
    merged = merge_config_values(schema, {})
    assert merged == {"width": 1}
