import pytest
import click
from click.testing import CliRunner
from click.utils import normalize_output_for_testing


def test_normalize_output_strips_ansi_by_default():
    text = "\x1b[31mred\x1b[0m text"
    result = normalize_output_for_testing(text)
    assert result == "red text"


def test_normalize_output_keeps_ansi_when_disabled():
    text = "\x1b[31mred\x1b[0m text"
    result = normalize_output_for_testing(text, strip_ansi=False)
    assert result == "\x1b[31mred\x1b[0m text"


def test_normalize_output_normalizes_crlf_to_lf():
    text = "line1\r\nline2\rline3\n"
    result = normalize_output_for_testing(text)
    assert result == "line1\nline2\nline3\n"


def test_normalize_output_keeps_crlf_when_disabled():
    text = "line1\r\nline2\rline3\n"
    result = normalize_output_for_testing(text, normalize_line_endings=False)
    assert result == "line1\r\nline2\rline3\n"


def test_normalize_output_collapses_spaces_when_enabled():
    text = "  hello   world\n\n\tfoo  bar  "
    result = normalize_output_for_testing(text, collapse_spaces=True)
    assert result == "hello world foo bar"


def test_normalize_output_does_not_collapse_spaces_by_default():
    text = "  hello   world\n\n\tfoo  bar  "
    result = normalize_output_for_testing(text)
    assert result == "  hello   world\n\n\tfoo  bar  "


def test_normalize_output_accepts_bytes_input():
    text = b"\x1b[32mgreen\x1b[0m\n"
    result = normalize_output_for_testing(text)
    assert result == "green\n"


def test_normalize_output_works_with_cli_runner_output():
    @click.command()
    def cmd():
        click.echo("\x1b[1mbold\x1b[0m")
        click.echo("line2")

    runner = CliRunner()
    result = runner.invoke(cmd, color=True)
    normalized = normalize_output_for_testing(result.output)
    assert normalized == "bold\nline2\n"


def test_normalize_output_combined_options():
    text = "\x1b[31mHello\x1b[0m\r\n  World  \t\n"
    result = normalize_output_for_testing(
        text, strip_ansi=True, normalize_line_endings=True, collapse_spaces=True
    )
    assert result == "Hello World"
