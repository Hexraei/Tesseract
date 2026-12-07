import pytest
import re
import click
from click.testing import CliRunner
from click.types import RegexParamType


def test_regex_param_type_accepts_matching_string():
    runner = CliRunner()

    @click.command()
    @click.option("--code", type=RegexParamType(r"[A-Z]{3}-\d{4}"))
    def cmd(code):
        click.echo(f"code={code}")

    result = runner.invoke(cmd, ["--code", "ABC-1234"])
    assert result.exit_code == 0
    assert "code=ABC-1234" in result.output


def test_regex_param_type_rejects_non_matching_string():
    runner = CliRunner()

    @click.command()
    @click.option("--code", type=RegexParamType(r"[A-Z]{3}-\d{4}"))
    def cmd(code):
        click.echo(f"code={code}")

    result = runner.invoke(cmd, ["--code", "abc-1234"])
    assert result.exit_code != 0
    assert "does not match regex pattern" in result.output
    assert "[A-Z]{3}-\\d{4}" in result.output


def test_regex_param_type_accepts_compiled_pattern():
    runner = CliRunner()
    compiled = re.compile(r"\d+")

    @click.command()
    @click.option("--num", type=RegexParamType(compiled))
    def cmd(num):
        click.echo(f"num={num}")

    result = runner.invoke(cmd, ["--num", "42"])
    assert result.exit_code == 0
    assert "num=42" in result.output


def test_regex_param_type_rejects_non_string_value():
    runner = CliRunner()

    @click.command()
    @click.option("--code", type=RegexParamType(r"[A-Z]{3}-\d{4}"))
    def cmd(code):
        click.echo(f"code={code}")

    # Pass an integer via prompt simulation (ctx/param=None path)
    param_type = RegexParamType(r"[A-Z]{3}-\d{4}")
    with pytest.raises(click.BadParameter, match="does not match regex pattern"):
        param_type.convert(123, None, None)


def test_regex_param_type_shell_complete_returns_empty():
    param_type = RegexParamType(r".*")
    ctx = click.Context(click.Command("test"))
    param = click.Option(["--test"])
    completions = param_type.shell_complete(ctx, param, "partial")
    assert completions == []


def test_regex_param_type_repr():
    param_type = RegexParamType(r"[A-Z]{3}-\d{4}")
    # pattern_str is the raw string; repr escapes the backslash
    assert repr(param_type) == "REGEX('[A-Z]{3}-\\\\d{4}')"

    compiled = re.compile(r"\d+")
    param_type2 = RegexParamType(compiled)
    assert repr(param_type2) == "REGEX('\\\\d+')"


def test_regex_param_type_to_info_dict():
    param_type = RegexParamType(r"[A-Z]{3}-\d{4}", flags=re.IGNORECASE)
    info = param_type.to_info_dict()
    assert info["param_type"] == "Regex"
    assert info["name"] == "regex"
    assert info["pattern"] == "[A-Z]{3}-\\d{4}"


def test_regex_param_type_flags_used_when_pattern_is_string():
    runner = CliRunner()

    @click.command()
    @click.option("--code", type=RegexParamType(r"[a-z]{3}", flags=re.IGNORECASE))
    def cmd(code):
        click.echo(f"code={code}")

    # Should match uppercase due to IGNORECASE flag
    result = runner.invoke(cmd, ["--code", "ABC"])
    assert result.exit_code == 0
    assert "code=ABC" in result.output


def test_regex_param_type_flags_ignored_when_pattern_is_compiled():
    runner = CliRunner()
    # Compiled without IGNORECASE
    compiled = re.compile(r"[a-z]{3}")

    @click.command()
    @click.option("--code", type=RegexParamType(compiled, flags=re.IGNORECASE))
    def cmd(code):
        click.echo(f"code={code}")

    # Should NOT match uppercase because compiled pattern has no flags
    result = runner.invoke(cmd, ["--code", "ABC"])
    assert result.exit_code != 0
    assert "does not match regex pattern" in result.output
