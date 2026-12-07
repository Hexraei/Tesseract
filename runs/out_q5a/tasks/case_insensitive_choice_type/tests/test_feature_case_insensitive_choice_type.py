import pytest
import click
from click.testing import CliRunner
from click.decorators import CaseInsensitiveChoice


def test_case_insensitive_choice_basic_match():
    """Case-insensitive match returns original-cased choice."""
    @click.command()
    @click.option("--color", type=CaseInsensitiveChoice(["Red", "Green", "Blue"]))
    def cli(color):
        click.echo(color)

    runner = CliRunner()
    result = runner.invoke(cli, ["--color", "red"])
    assert result.exit_code == 0
    assert result.output.strip() == "Red"

    result = runner.invoke(cli, ["--color", "GREEN"])
    assert result.exit_code == 0
    assert result.output.strip() == "Green"

    result = runner.invoke(cli, ["--color", "BlUe"])
    assert result.exit_code == 0
    assert result.output.strip() == "Blue"


def test_case_insensitive_choice_invalid_raises():
    """Invalid value raises BadParameter with original-cased choices in message."""
    @click.command()
    @click.option("--color", type=CaseInsensitiveChoice(["Red", "Green", "Blue"]))
    def cli(color):
        click.echo(color)

    runner = CliRunner()
    result = runner.invoke(cli, ["--color", "yellow"])
    assert result.exit_code != 0
    assert "Invalid value: 'yellow'" in result.output
    assert "Red, Green, Blue" in result.output


def test_case_insensitive_choice_preserves_case_in_help():
    """get_metavar shows original-cased choices."""
    choice_type = CaseInsensitiveChoice(["Red", "Green", "Blue"])
    assert choice_type.get_metavar(None) == "[Red|Green|Blue]"


def test_case_insensitive_choice_works_with_argument():
    """CaseInsensitiveChoice works with @click.argument as well."""
    @click.command()
    @click.argument("color", type=CaseInsensitiveChoice(["Red", "Green", "Blue"]))
    def cli(color):
        click.echo(color)

    runner = CliRunner()
    result = runner.invoke(cli, ["green"])
    assert result.exit_code == 0
    assert result.output.strip() == "Green"


def test_case_insensitive_choice_repr():
    """__repr__ shows the choices list."""
    choice_type = CaseInsensitiveChoice(["Red", "Green", "Blue"])
    assert repr(choice_type) == "CaseInsensitiveChoice(['Red', 'Green', 'Blue'])"


def test_case_insensitive_choice_empty_choices():
    """Empty choices list raises on any input."""
    @click.command()
    @click.option("--color", type=CaseInsensitiveChoice([]))
    def cli(color):
        click.echo(color)

    runner = CliRunner()
    result = runner.invoke(cli, ["--color", "red"])
    assert result.exit_code != 0
    assert "Invalid value: 'red'" in result.output
    assert "Choose from" in result.output


def test_case_insensitive_choice_duplicate_lowercase_keeps_first():
    """If two choices differ only in case, the first one wins."""
    @click.command()
    @click.option("--color", type=CaseInsensitiveChoice(["Red", "red"]))
    def cli(color):
        click.echo(color)

    runner = CliRunner()
    result = runner.invoke(cli, ["--color", "RED"])
    assert result.exit_code == 0
    # First occurrence "Red" should be returned
    assert result.output.strip() == "Red"


def test_case_insensitive_choice_case_sensitive_param_ignored():
    """case_sensitive=True is accepted but ignored (always case-insensitive)."""
    @click.command()
    @click.option("--color", type=CaseInsensitiveChoice(["Red", "Green"], case_sensitive=True))
    def cli(color):
        click.echo(color)

    runner = CliRunner()
    result = runner.invoke(cli, ["--color", "red"])
    assert result.exit_code == 0
    assert result.output.strip() == "Red"
