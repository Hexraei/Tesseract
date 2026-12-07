import pytest
from click.testing import CliRunner


def test_option_default_factory_basic():
    import click

    call_count = 0

    def factory():
        nonlocal call_count
        call_count += 1
        return "dynamic_default"

    @click.command()
    @click.option("--value", default_factory=factory)
    def cmd(value):
        click.echo(value)

    runner = CliRunner()
    result = runner.invoke(cmd, [])
    assert result.exit_code == 0
    assert result.output.strip() == "dynamic_default"
    assert call_count == 1


def test_option_default_factory_called_each_invocation():
    import click

    call_count = 0

    def factory():
        nonlocal call_count
        call_count += 1
        return str(call_count)

    @click.command()
    @click.option("--value", default_factory=factory)
    def cmd(value):
        click.echo(value)

    runner = CliRunner()
    result1 = runner.invoke(cmd, [])
    result2 = runner.invoke(cmd, [])
    assert result1.output.strip() == "1"
    assert result2.output.strip() == "2"
    assert call_count == 2


def test_option_default_factory_not_called_when_option_provided():
    import click

    call_count = 0

    def factory():
        nonlocal call_count
        call_count += 1
        return "default"

    @click.command()
    @click.option("--value", default_factory=factory)
    def cmd(value):
        click.echo(value)

    runner = CliRunner()
    result = runner.invoke(cmd, ["--value", "provided"])
    assert result.exit_code == 0
    assert result.output.strip() == "provided"
    assert call_count == 0


def test_option_default_factory_not_called_when_envvar_set():
    import click

    call_count = 0

    def factory():
        nonlocal call_count
        call_count += 1
        return "default"

    @click.command()
    @click.option("--value", default_factory=factory, envvar="MY_VALUE")
    def cmd(value):
        click.echo(value)

    runner = CliRunner()
    result = runner.invoke(cmd, [], env={"MY_VALUE": "from_env"})
    assert result.exit_code == 0
    assert result.output.strip() == "from_env"
    assert call_count == 0


def test_option_default_factory_not_called_for_help():
    import click

    call_count = 0

    def factory():
        nonlocal call_count
        call_count += 1
        return "default"

    @click.command()
    @click.option("--value", default_factory=factory)
    def cmd(value):
        click.echo(value)

    runner = CliRunner()
    result = runner.invoke(cmd, ["--help"])
    assert result.exit_code == 0
    assert call_count == 0


def test_option_default_factory_with_type_conversion():
    import click

    def factory():
        return "42"

    @click.command()
    @click.option("--value", default_factory=factory, type=int)
    def cmd(value):
        click.echo(value)

    runner = CliRunner()
    result = runner.invoke(cmd, [])
    assert result.exit_code == 0
    assert result.output.strip() == "42"


def test_option_default_factory_precedence_over_default():
    import click

    call_count = 0

    def factory():
        nonlocal call_count
        call_count += 1
        return "from_factory"

    @click.command()
    @click.option("--value", default="from_default", default_factory=factory)
    def cmd(value):
        click.echo(value)

    runner = CliRunner()
    result = runner.invoke(cmd, [])
    assert result.exit_code == 0
    assert result.output.strip() == "from_default"
    assert call_count == 0


def test_option_default_factory_boolean_flag_not_affected():
    import click

    call_count = 0

    def factory():
        nonlocal call_count
        call_count += 1
        return True

    @click.command()
    @click.option("--flag", is_flag=True, default_factory=factory)
    def cmd(flag):
        click.echo(str(flag))

    runner = CliRunner()
    # When flag not provided, boolean flags default to False via existing logic
    result = runner.invoke(cmd, [])
    assert result.exit_code == 0
    assert result.output.strip() == "False"
    assert call_count == 0

    # When flag provided, it's True
    result = runner.invoke(cmd, ["--flag"])
    assert result.exit_code == 0
    assert result.output.strip() == "True"
    assert call_count == 0
