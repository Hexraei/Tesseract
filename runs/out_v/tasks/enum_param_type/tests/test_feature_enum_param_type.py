import enum
import pytest
import click
from click.testing import CliRunner

class Color(enum.Enum):
    RED = "red"
    GREEN = "green"
    BLUE = "blue"

class NumberEnum(enum.Enum):
    ONE = 1
    TWO = 2

def test_enum_param_type_by_name():
    @click.command()
    @click.option("--color", type=click.EnumParamType(Color))
    def cli(color):
        click.echo(f"Type: {type(color).__name__}, Value: {color.name}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--color", "RED"])
    assert result.exit_code == 0
    assert result.output == "Type: Color, Value: RED\n"

def test_enum_param_type_case_insensitive():
    @click.command()
    @click.option("--color", type=click.EnumParamType(Color, case_sensitive=False))
    def cli(color):
        click.echo(f"Value: {color.name}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--color", "red"])
    assert result.exit_code == 0
    assert result.output == "Value: RED\n"

def test_enum_param_type_use_values():
    @click.command()
    @click.option("--num", type=click.EnumParamType(NumberEnum, use_values=True))
    def cli(num):
        click.echo(f"Member: {num.name}, Value: {num.value}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--num", "1"])
    assert result.exit_code == 0
    assert result.output == "Member: ONE, Value: 1\n"

def test_enum_param_type_invalid_choice():
    @click.command()
    @click.option("--color", type=click.EnumParamType(Color))
    def cli(color):
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--color", "YELLOW"])
    assert result.exit_code != 0
    assert "Invalid value for '--color': 'YELLOW' is not one of 'RED', 'GREEN', 'BLUE'." in result.output

def test_enum_param_type_direct_instance():
    param = click.EnumParamType(Color)
    assert param.convert(Color.GREEN, None, None) == Color.GREEN
