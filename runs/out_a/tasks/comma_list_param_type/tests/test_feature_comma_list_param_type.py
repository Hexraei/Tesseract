import pytest

import click
import click.types
from click.testing import CliRunner


def test_splits_strips_and_drops_empty_pieces():
    t = click.types.CommaList()
    assert t.convert("a, b ,,c", None, None) == ["a", "b", "c"]
    assert t.convert("one", None, None) == ["one"]


def test_empty_and_blank_strings_give_empty_list():
    t = click.types.CommaList()
    assert t.convert("", None, None) == []
    assert t.convert("  ,  ", None, None) == []


def test_custom_separator():
    t = click.types.CommaList(separator=";")
    assert t.convert("a; b ;;c", None, None) == ["a", "b", "c"]
    assert t.convert("a,b", None, None) == ["a,b"]


def test_item_type_conversion():
    t = click.types.CommaList(int)
    assert t.convert("1, 2,3", None, None) == [1, 2, 3]
    f = click.types.CommaList(float)
    assert f.convert("1.5,2", None, None) == [1.5, 2.0]


def test_non_string_values_are_converted_not_split():
    t = click.types.CommaList(int)
    assert t.convert([1, "2"], None, None) == [1, 2]
    assert t.convert(("3", "4"), None, None) == [3, 4]
    s = click.types.CommaList()
    assert s.convert(["a,b", "c"], None, None) == ["a,b", "c"]
    original = ["x"]
    assert s.convert(original, None, None) is not original


def test_attributes_and_empty_separator():
    t = click.types.CommaList(int, separator="|")
    assert t.name == "list"
    assert t.separator == "|"
    assert t.item_type is click.INT
    with pytest.raises(ValueError, match="separator must not be empty"):
        click.types.CommaList(separator="")


def test_in_a_command_option():
    @click.command()
    @click.option("--ids", type=click.types.CommaList(int), default=None)
    def cli(ids):
        click.echo(repr(ids))

    runner = CliRunner()
    ok = runner.invoke(cli, ["--ids", "4, 5"])
    assert ok.exit_code == 0
    assert ok.output.strip() == "[4, 5]"
    assert runner.invoke(cli, []).output.strip() == "None"
    bad = runner.invoke(cli, ["--ids", "4,x"])
    assert bad.exit_code == 2
    assert "'x' is not a valid integer" in bad.output
