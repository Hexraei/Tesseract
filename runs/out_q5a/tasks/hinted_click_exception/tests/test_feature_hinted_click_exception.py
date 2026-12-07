import pytest
from click.testing import CliRunner
import click
from click.exceptions import HintedClickException


def test_hinted_click_exception_basic():
    """Test HintedClickException with a hint."""
    exc = HintedClickException("Something went wrong", hint="Try running with --verbose")
    assert exc.message == "Something went wrong"
    assert exc.hint == "Try running with --verbose"
    assert exc.format_message() == "Something went wrong\nHint: Try running with --verbose"
    assert exc.exit_code == 1


def test_hinted_click_exception_no_hint():
    """Test HintedClickException without a hint behaves like ClickException."""
    exc = HintedClickException("Something went wrong")
    assert exc.message == "Something went wrong"
    assert exc.hint is None
    assert exc.format_message() == "Something went wrong"
    assert exc.exit_code == 1


def test_hinted_click_exception_empty_hint():
    """Test HintedClickException with empty string hint."""
    exc = HintedClickException("Something went wrong", hint="")
    assert exc.hint == ""
    # Empty string is falsy, so no hint should be added
    assert exc.format_message() == "Something went wrong"


def test_hinted_click_exception_show_output(capsys):
    """Test that show() outputs the formatted message with hint."""
    exc = HintedClickException("Error occurred", hint="Check the logs")
    exc.show()
    captured = capsys.readouterr()
    assert "Error: Error occurred" in captured.err
    assert "Hint: Check the logs" in captured.err


def test_hinted_click_exception_show_without_hint(capsys):
    """Test that show() works without a hint."""
    exc = HintedClickException("Error occurred")
    exc.show()
    captured = capsys.readouterr()
    assert "Error: Error occurred" in captured.err
    assert "Hint:" not in captured.err


def test_hinted_click_exception_inherits_from_click_exception():
    """Test that HintedClickException is a subclass of ClickException."""
    from click.exceptions import ClickException
    assert issubclass(HintedClickException, ClickException)
    exc = HintedClickException("test")
    assert isinstance(exc, ClickException)


def test_hinted_click_exception_str():
    """Test that str() returns the message (not including hint, like ClickException)."""
    exc = HintedClickException("Something went wrong", hint="Try again")
    assert str(exc) == "Something went wrong"


def test_hinted_click_exception_used_in_cli():
    """Test using HintedClickException in a Click command."""
    @click.command()
    def cmd():
        raise HintedClickException("Command failed", hint="Use --help for usage")

    runner = CliRunner()
    result = runner.invoke(cmd, [])
    assert result.exit_code == 1
    assert "Error: Command failed" in result.output
    assert "Hint: Use --help for usage" in result.output
