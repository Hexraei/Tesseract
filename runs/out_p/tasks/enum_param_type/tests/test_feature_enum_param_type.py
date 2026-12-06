import enum
import pytest
import click
from click.testing import CliRunner

class Color(enum.Enum):
    RED = "red"
    GREEN = "green"
    BLUE = 3

def test_enum_param_type_by_name():
    @click.command()
    @click.option("--color", type=click.EnumParamType(Color))
    def cli(color):
        click.echo(f"{type(color).__name__}:{color.name}={color.value}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--color", "RED"])
    assert result.exit_code == 0
    assert result.output == "Color:RED=red\n"

def test_enum_param_type_by_value():
    @click.command()
    @click.option("--color", type=click.EnumParamType(Color))
    def cli(color):
        click.echo(f"{color.name}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--color", "3"])
    assert result.exit_code == 0
    assert result.output == "BLUE\n"

def test_enum_param_type_case_insensitive():
    @click.command()
    @click.option("--color", type=click.EnumParamType(Color, case_sensitive=False))
    def cli(color):
        click.echo(f"{color.name}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--color", "red"])
    assert result.exit_code == 0
    assert result.output == "RED\n"

def test_enum_param_type_invalid_choice():
    @click.command()
    @click.option("--color", type=click.EnumParamType(Color))
    def cli(color):
        click.echo(color)

    runner = CliRunner()
    result = runner.invoke(cli, ["--color", "YELLOW"])
    assert result.exit_code != 0
    assert "'YELLOW' is not one of" in result.output

def test_enum_param_type_direct_instance():
    param = click.EnumParamType(Color)
    res = param.convert(Color.GREEN, None, None)
    assert res is Color.GREEN
