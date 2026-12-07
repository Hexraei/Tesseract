import pytest


def test_completion_item_append_space_default():
    from click.shell_completion import CompletionItem

    item = CompletionItem("test")
    # Before the change, this attribute doesn't exist (AttributeError)
    assert item.append_space is True


def test_completion_item_append_space_false():
    from click.shell_completion import CompletionItem

    item = CompletionItem("test", append_space=False)
    # Before the change, this would be stored in _info and accessible via __getattr__,
    # but now it's a real attribute with the correct value
    assert item.append_space is False
    # Verify it's a real attribute, not in _info
    assert "append_space" not in item._info


def test_completion_item_append_space_true_explicit():
    from click.shell_completion import CompletionItem

    item = CompletionItem("test", append_space=True)
    assert item.append_space is True
    assert "append_space" not in item._info


def test_completion_item_append_space_with_other_params():
    from click.shell_completion import CompletionItem

    item = CompletionItem("test", type="dir", help="a directory", append_space=False)
    assert item.value == "test"
    assert item.type == "dir"
    assert item.help == "a directory"
    assert item.append_space is False
    assert "append_space" not in item._info


def test_completion_item_append_space_not_in_info_other_kwargs_preserved():
    from click.shell_completion import CompletionItem

    item = CompletionItem("test", custom_meta="value", append_space=False)
    # append_space is a real attribute, not in _info
    assert item.append_space is False
    assert "append_space" not in item._info
    # Other kwargs still go to _info and accessible via __getattr__
    assert item.custom_meta == "value"
    assert item._info["custom_meta"] == "value"


def test_completion_item_append_space_default_not_in_info():
    from click.shell_completion import CompletionItem

    item = CompletionItem("test")
    # Default append_space should not be in _info
    assert item.append_space is True
    assert "append_space" not in item._info
