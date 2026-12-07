import pytest


def test_completion_item_description_explicit_attribute():
    from click.shell_completion import CompletionItem

    item = CompletionItem("test-value", description="A test description")
    # On unmodified code, description goes into _info and __getattr__ returns it,
    # but it's not an explicit attribute. After the change, it's a real attribute.
    assert item.description == "A test description"
    # Verify it's stored as an explicit attribute, not just in _info
    assert "description" not in item._info
    assert hasattr(item, "description")




def test_completion_item_description_not_in_kwargs():
    from click.shell_completion import CompletionItem

    item = CompletionItem("test-value", description="From param")
    # On unmodified code, description would be in _info via **kwargs.
    # After the change, it's stored as explicit attribute, not in _info.
    assert item.description == "From param"
    assert "description" not in item._info


def test_completion_item_description_in_slots():
    from click.shell_completion import CompletionItem

    # On unmodified code, "description" is not in __slots__.
    # After the change, it is.
    assert "description" in CompletionItem.__slots__


def test_shell_complete_has_format_completion_with_desc_method():
    from click.shell_completion import ShellComplete
    import click

    # On unmodified code, ShellComplete does not have this method.
    # After the change, it does.
    assert hasattr(ShellComplete, "format_completion_with_desc")
    # Verify it's a method on the class, not just on a subclass
    assert callable(getattr(ShellComplete, "format_completion_with_desc"))


def test_shell_complete_format_completion_with_desc_default_delegates():
    from click.shell_completion import ShellComplete, CompletionItem
    import click

    class TestComplete(ShellComplete):
        def format_completion(self, item):
            return f"value:{item.value}"

    complete = TestComplete(click.Command("test"), [], "test", "_TEST_COMPLETE")
    item = CompletionItem("test", description="A description")
    # On unmodified code, this method doesn't exist on ShellComplete.
    # After the change, it exists and delegates to format_completion.
    result = complete.format_completion_with_desc(item)
    assert result == "value:test"




def test_fish_complete_overrides_format_completion_with_desc():
    from click.shell_completion import FishComplete, CompletionItem
    import click

    # On unmodified code, FishComplete doesn't have format_completion_with_desc.
    # After the change, it should override it (or at least the method exists on ShellComplete).
    # This test verifies the method exists on FishComplete (inherited or overridden).
    complete = FishComplete(click.Command("test"), [], "test", "_TEST_COMPLETE")
    assert hasattr(complete, "format_completion_with_desc")
    item = CompletionItem("test", description="Fish description")
    # Should not raise AttributeError
    result = complete.format_completion_with_desc(item)
    assert isinstance(result, str)


def test_zsh_complete_overrides_format_completion_with_desc():
    from click.shell_completion import ZshComplete, CompletionItem
    import click

    complete = ZshComplete(click.Command("test"), [], "test", "_TEST_COMPLETE")
    assert hasattr(complete, "format_completion_with_desc")
    item = CompletionItem("test", description="Zsh description")
    result = complete.format_completion_with_desc(item)
    assert isinstance(result, str)


def test_bash_complete_inherits_format_completion_with_desc():
    from click.shell_completion import BashComplete, CompletionItem
    import click

    complete = BashComplete(click.Command("test"), [], "test", "_TEST_COMPLETE")
    # BashComplete should inherit the default implementation from ShellComplete
    assert hasattr(complete, "format_completion_with_desc")
    item = CompletionItem("test", description="Bash description")
    result = complete.format_completion_with_desc(item)
    # Default implementation ignores description
    assert result == complete.format_completion(item)


def test_powershell_complete_inherits_format_completion_with_desc():
    from click.shell_completion import PowerShellComplete, CompletionItem
    import click

    complete = PowerShellComplete(click.Command("test"), [], "test", "_TEST_COMPLETE")
    assert hasattr(complete, "format_completion_with_desc")
    item = CompletionItem("test", description="PowerShell description")
    result = complete.format_completion_with_desc(item)
    assert result == complete.format_completion(item)
