import pytest
import click
from click.testing import CliRunner


def test_style_hyperlink_basic():
    from click import style
    result = style("Click", link="https://example.com")
    assert "\033]8;;https://example.com\033\\" in result
    assert "Click" in result
    assert "\033]8;;\033\\" in result


def test_style_hyperlink_with_other_styles():
    from click import style
    result = style("Link", fg="red", bold=True, link="https://example.com")
    assert "\033]8;;https://example.com\033\\" in result
    assert "\033[31m" in result  # red fg
    assert "\033[1m" in result   # bold
    assert "Link" in result
    assert "\033]8;;\033\\" in result
    assert result.endswith("\033[0m")  # reset


def test_style_hyperlink_none_no_sequence():
    from click import style
    result = style("No link", link=None)
    assert "\033]8;;" not in result
    assert result == "No link\033[0m"


def test_unstyle_strips_hyperlink():
    from click import unstyle
    text = "\033]8;;https://example.com\033\\Click\033]8;;\033\\"
    result = unstyle(text)
    assert result == "Click"


def test_unstyle_strips_hyperlink_with_other_ansi():
    from click import unstyle
    text = "\033[31m\033]8;;https://example.com\033\\Click\033]8;;\033\\\033[0m"
    result = unstyle(text)
    assert result == "Click"


def test_secho_hyperlink():
    from click import secho
    runner = CliRunner()
    
    @click.command()
    def cmd():
        secho("Link", link="https://example.com")
    
    result = runner.invoke(cmd, color=True)
    assert "\033]8;;https://example.com\033\\" in result.output
    assert "Link" in result.output
    assert "\033]8;;\033\\" in result.output


def test_style_hyperlink_reset_false():
    from click import style
    result = style("Link", link="https://example.com", reset=False)
    assert result.startswith("\033]8;;https://example.com\033\\")
    assert result.endswith("\033]8;;\033\\")
    assert "\033[0m" not in result


def test_make_hyperlink_helper():
    from click._compat import _make_hyperlink
    assert _make_hyperlink("https://example.com") == "\033]8;;https://example.com\033\\"
    assert _make_hyperlink(None) == "\033]8;;\033\\"
