import os
import pytest
from click.testing import CliRunner
import click


def test_help_width_envvar_basic(monkeypatch):
    """CLICK_HELP_WIDTH sets the help text width."""
    monkeypatch.setenv("CLICK_HELP_WIDTH", "40")

    @click.command()
    @click.option("--long-option-name", help="This is a very long help text that should wrap at the specified width of forty characters.")
    def cmd(long_option_name):
        pass

    runner = CliRunner()
    result = runner.invoke(cmd, ["--help"])
    assert result.exit_code == 0
    # The help text should wrap at ~40 columns
    lines = result.output.splitlines()
    # Find the option help line
    for line in lines:
        if "long-option-name" in line and "very long help text" in line:
            # The wrapped lines should not exceed ~40 chars (allowing some margin for indentation)
            assert all(len(l) <= 50 for l in lines if l.strip())
            break










def test_help_width_envvar_constant_exists():
    """CONTEXT_SETTINGS_HELP_WIDTH_ENVVAR constant is exposed."""
    from click.core import CONTEXT_SETTINGS_HELP_WIDTH_ENVVAR
    assert CONTEXT_SETTINGS_HELP_WIDTH_ENVVAR == "CLICK_HELP_WIDTH"




def test_help_width_envvar_epilog_wrapping(monkeypatch):
    """CLICK_HELP_WIDTH affects epilog text wrapping."""
    monkeypatch.setenv("CLICK_HELP_WIDTH", "35")

    @click.command(epilog="This is a long epilog text that should wrap at the specified width setting.")
    def cmd():
        pass

    runner = CliRunner()
    result = runner.invoke(cmd, ["--help"])
    assert result.exit_code == 0
    assert "epilog text" in result.output
    # Check that lines are reasonably short
    for line in result.output.splitlines():
        if "epilog" in line.lower() or "width" in line.lower() or "setting" in line.lower():
            assert len(line) <= 50  # generous margin for indentation
