import pytest
from click.testing import CliRunner


def test_confirm_custom_choices_french():
    import click

    @click.command()
    def cmd():
        result = click.confirm("Continuer?", yes_choices=("o", "oui"), no_choices=("n", "non"))
        click.echo(f"Result: {result}")

    runner = CliRunner()
    result = runner.invoke(cmd, input="o\n")
    assert result.exit_code == 0
    assert "Result: True" in result.output

    result = runner.invoke(cmd, input="oui\n")
    assert result.exit_code == 0
    assert "Result: True" in result.output

    result = runner.invoke(cmd, input="n\n")
    assert result.exit_code == 0
    assert "Result: False" in result.output

    result = runner.invoke(cmd, input="non\n")
    assert result.exit_code == 0
    assert "Result: False" in result.output


def test_confirm_custom_choices_case_insensitive():
    import click

    @click.command()
    def cmd():
        result = click.confirm("Proceed?", yes_choices=("y", "yes"), no_choices=("n", "no"))
        click.echo(f"Result: {result}")

    runner = CliRunner()
    result = runner.invoke(cmd, input="Y\n")
    assert result.exit_code == 0
    assert "Result: True" in result.output

    result = runner.invoke(cmd, input="YES\n")
    assert result.exit_code == 0
    assert "Result: True" in result.output

    result = runner.invoke(cmd, input="N\n")
    assert result.exit_code == 0
    assert "Result: False" in result.output

    result = runner.invoke(cmd, input="NO\n")
    assert result.exit_code == 0
    assert "Result: False" in result.output


def test_confirm_custom_choices_prompt_hint():
    import click

    @click.command()
    def cmd_none():
        click.confirm("Proceed?", default=None, yes_choices=("o", "oui"), no_choices=("n", "non"))

    @click.command()
    def cmd_true():
        click.confirm("Proceed?", default=True, yes_choices=("o", "oui"), no_choices=("n", "non"))

    @click.command()
    def cmd_false():
        click.confirm("Proceed?", default=False, yes_choices=("o", "oui"), no_choices=("n", "non"))

    runner = CliRunner()
    result = runner.invoke(cmd_none, input="o\n")
    assert "[o/n]" in result.output

    result = runner.invoke(cmd_true, input="o\n")
    assert "[O/n]" in result.output

    result = runner.invoke(cmd_false, input="o\n")
    assert "[o/N]" in result.output




def test_confirm_custom_choices_default_empty_input():
    import click

    @click.command()
    def cmd_true():
        result = click.confirm("Proceed?", default=True, yes_choices=("o", "oui"), no_choices=("n", "non"))
        click.echo(f"Result: {result}")

    @click.command()
    def cmd_false():
        result = click.confirm("Proceed?", default=False, yes_choices=("o", "oui"), no_choices=("n", "non"))
        click.echo(f"Result: {result}")

    @click.command()
    def cmd_none():
        result = click.confirm("Proceed?", default=None, yes_choices=("o", "oui"), no_choices=("n", "non"))
        click.echo(f"Result: {result}")

    runner = CliRunner()
    result = runner.invoke(cmd_true, input="\n")
    assert result.exit_code == 0
    assert "Result: True" in result.output

    result = runner.invoke(cmd_false, input="\n")
    assert result.exit_code == 0
    assert "Result: False" in result.output

    result = runner.invoke(cmd_none, input="\no\n")
    assert result.exit_code == 0
    assert "Error: invalid input" in result.output
    assert "Result: True" in result.output


def test_confirm_custom_choices_abort_on_no():
    import click

    @click.command()
    def cmd():
        result = click.confirm("Proceed?", abort=True, yes_choices=("o", "oui"), no_choices=("n", "non"))
        click.echo(f"Result: {result}")

    runner = CliRunner()
    result = runner.invoke(cmd, input="o\n")
    assert result.exit_code == 0
    assert "Result: True" in result.output

    result = runner.invoke(cmd, input="n\n")
    assert result.exit_code != 0
    assert isinstance(result.exception, SystemExit)

    result = runner.invoke(cmd, input="non\n")
    assert result.exit_code != 0
    assert isinstance(result.exception, SystemExit)


def test_confirm_custom_choices_invalid_input_reprompts():
    import click

    @click.command()
    def cmd():
        result = click.confirm("Proceed?", yes_choices=("o", "oui"), no_choices=("n", "non"))
        click.echo(f"Result: {result}")

    runner = CliRunner()
    result = runner.invoke(cmd, input="maybe\no\n")
    assert result.exit_code == 0
    assert "Error: invalid input" in result.output
    assert "Result: True" in result.output


def test_confirm_custom_choices_single_item_iterables():
    import click

    @click.command()
    def cmd():
        result = click.confirm("Proceed?", yes_choices=("y",), no_choices=("n",))
        click.echo(f"Result: {result}")

    runner = CliRunner()
    result = runner.invoke(cmd, input="y\n")
    assert result.exit_code == 0
    assert "Result: True" in result.output

    result = runner.invoke(cmd, input="n\n")
    assert result.exit_code == 0
    assert "Result: False" in result.output

    result = runner.invoke(cmd, input="y\n")
    assert "[y/n]" in result.output.lower()
