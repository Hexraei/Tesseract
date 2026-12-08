import pytest
from click.testing import CliRunner
import click


def test_split_option_args_long_option_with_value():
    from click.utils import split_option_args

    result = split_option_args(["--name=John", "--age=30"])
    assert result == ["--name", "John", "--age", "30"]


def test_split_option_args_short_option_with_value():
    from click.utils import split_option_args

    result = split_option_args(["-o=output.txt", "-v=verbose"])
    assert result == ["-o", "output.txt", "-v", "verbose"]


def test_split_option_args_mixed_with_regular_args():
    from click.utils import split_option_args

    result = split_option_args(["--name=John", "positional", "-o=out", "--flag"])
    assert result == ["--name", "John", "positional", "-o", "out", "--flag"]


def test_split_option_args_empty_value():
    from click.utils import split_option_args

    result = split_option_args(["--opt=", "-o="])
    assert result == ["--opt", "", "-o", ""]


def test_split_option_args_multiple_equals_in_value():
    from click.utils import split_option_args

    result = split_option_args(["--opt=a=b=c", "-o=x=y"])
    assert result == ["--opt", "a=b=c", "-o", "x=y"]


def test_split_option_args_combined_short_options_not_split():
    from click.utils import split_option_args

    # Combined short options like -abc are not split (no = present)
    result = split_option_args(["-abc", "-xyz"])
    assert result == ["-abc", "-xyz"]


def test_split_option_args_long_option_without_equals_unchanged():
    from click.utils import split_option_args

    # --opt value form (already separate tokens) should be unchanged
    result = split_option_args(["--name", "John", "--flag"])
    assert result == ["--name", "John", "--flag"]


def test_split_option_args_short_option_without_equals_unchanged():
    from click.utils import split_option_args

    # -o value form (already separate tokens) should be unchanged
    result = split_option_args(["-o", "output", "-v"])
    assert result == ["-o", "output", "-v"]


def test_split_option_args_invalid_short_option_with_equals_not_split():
    from click.utils import split_option_args

    # -abc=value is not a valid single-char short option, should not split
    result = split_option_args(["-abc=value", "--long=value"])
    assert result == ["-abc=value", "--long", "value"]


def test_split_option_args_empty_input():
    from click.utils import split_option_args

    result = split_option_args([])
    assert result == []


def test_split_option_args_returns_list():
    from click.utils import split_option_args

    result = split_option_args(["--a=1"])
    assert isinstance(result, list)


def test_split_option_args_works_with_tuple_input():
    from click.utils import split_option_args

    result = split_option_args(("--a=1", "-b=2"))
    assert result == ["--a", "1", "-b", "2"]


def test_split_option_args_integration_with_cli():
    from click.utils import split_option_args

    @click.command()
    @click.option("--name", default="World")
    @click.option("-o", "--output", default="stdout")
    def cli(name, output):
        click.echo(f"name={name}, output={output}")

    runner = CliRunner()
    # Simulate pre-processing argv with split_option_args
    raw_args = ["--name=John", "-o=file.txt"]
    processed = split_option_args(raw_args)
    result = runner.invoke(cli, processed)
    assert result.exit_code == 0
    assert "name=John" in result.output
    assert "output=file.txt" in result.output
