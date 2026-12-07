import pytest


def test_completion_item_description_stored_as_attribute():
    """CompletionItem stores description as a real attribute, not in _info."""
    from click.shell_completion import CompletionItem

    item = CompletionItem("foo", help="short help", description="long description")
    assert item.description == "long description"
    assert "description" not in item._info
    assert "description" in CompletionItem.__slots__




def test_shell_complete_format_completion_with_description():
    """ShellComplete.format_completion returns tab-separated value and description."""
    from click.shell_completion import CompletionItem, ShellComplete
    import click

    class TestComplete(ShellComplete):
        pass

    complete = TestComplete(click.Command("test"), [], "test", "_CLICK_COMPLETE")
    item = CompletionItem("value", description="desc")
    formatted = complete.format_completion(item)
    assert formatted == "value\tdesc"


def test_shell_complete_format_completion_without_description():
    """ShellComplete.format_completion returns only value when no description."""
    from click.shell_completion import CompletionItem, ShellComplete
    import click

    class TestComplete(ShellComplete):
        pass

    complete = TestComplete(click.Command("test"), [], "test", "_CLICK_COMPLETE")
    item = CompletionItem("value")
    formatted = complete.format_completion(item)
    assert formatted == "value"
