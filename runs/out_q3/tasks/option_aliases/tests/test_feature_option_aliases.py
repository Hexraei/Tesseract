import pytest
import click
from click.testing import CliRunner


def test_option_aliases_decorator():
    from click.core import Option

    @click.command()
    @click.option("--verbose", aliases=["-v"])
    def cmd(verbose: bool):
        pass

    assert len(cmd.params) == 1
    opt = cmd.params[0]
    assert isinstance(opt, Option)
    assert opt.canonical_name == "verbose"
    assert opt.aliases == ["-v"]


def test_option_aliases_parsing():
    @click.command()
    @click.option("--verbose", aliases=["-v"], is_flag=True)
    def cmd(verbose: bool):
        click.echo(verbose)

    runner = CliRunner()
    result = runner.invoke(cmd, ["--verbose"])
    assert result.exit_code == 0
    assert result.output.strip() == "True"

    result = runner.invoke(cmd, ["-v"])
    assert result.exit_code == 0
    assert result.output.strip() == "True"

    result = runner.invoke(cmd, [])
    assert result.exit_code == 0
    assert result.output.strip() == "False"


def test_option_aliases_callback_once():
    calls = []

    @click.command()
    @click.option("--count", aliases=["-c"], type=int, callback=lambda ctx, param, value: calls.append(value))
    def cmd(count: int):
        click.echo(count)

    runner = CliRunner()
    result = runner.invoke(cmd, ["--count", "5"])
    assert result.exit_code == 0
    assert calls == [5]

    calls.clear()
    result = runner.invoke(cmd, ["-c", "3"])
    assert result.exit_code == 0
    assert calls == [3]


def test_option_aliases_default_once():
    @click.command()
    @click.option("--name", aliases=["-n"], default="world")
    def cmd(name: str):
        click.echo(f"Hello, {name}!")

    runner = CliRunner()
    result = runner.invoke(cmd, [])
    assert result.exit_code == 0
    assert result.output.strip() == "Hello, world!"

    result = runner.invoke(cmd, ["--name", "Alice"])
    assert result.exit_code == 0
    assert result.output.strip() == "Hello, Alice!"

    result = runner.invoke(cmd, ["-n", "Bob"])
    assert result.exit_code == 0
    assert result.output.strip() == "Hello, Bob!"


def test_option_multiple_aliases():
    @click.command()
    @click.option("--verbose", aliases=["-v", "--verbosity"], is_flag=True)
    def cmd(verbose: bool):
        click.echo(verbose)

    runner = CliRunner()
    result = runner.invoke(cmd, ["--verbose"])
    assert result.exit_code == 0
    assert result.output.strip() == "True"

    result = runner.invoke(cmd, ["-v"])
    assert result.exit_code == 0
    assert result.output.strip() == "True"

    result = runner.invoke(cmd, ["--verbosity"])
    assert result.exit_code == 0
    assert result.output.strip() == "True"

    opt = cmd.params[0]
    assert opt.aliases == ["-v", "--verbosity"]
    assert opt.canonical_name == "verbose"


def test_option_without_aliases():
    from click.core import Option

    @click.command()
    @click.option("--verbose", is_flag=True)
    def cmd(verbose: bool):
        click.echo(verbose)

    opt = cmd.params[0]
    assert isinstance(opt, Option)
    assert opt.canonical_name == "verbose"
    assert opt.aliases == []


def test_option_aliases_with_value():
    @click.command()
    @click.option("--output", aliases=["-o"], type=str)
    def cmd(output: str):
        click.echo(output)

    runner = CliRunner()
    result = runner.invoke(cmd, ["--output", "file.txt"])
    assert result.exit_code == 0
    assert result.output.strip() == "file.txt"

    result = runner.invoke(cmd, ["-o", "out.txt"])
    assert result.exit_code == 0
    assert result.output.strip() == "out.txt"
