import pytest
from click.testing import CliRunner
import click


def test_deprecated_command_basic():
    """Test basic deprecated_command decorator without parentheses."""
    @click.deprecated_command
    def hello():
        click.echo("Hello!")

    runner = CliRunner()
    result = runner.invoke(hello, [])
    assert result.exit_code == 0
    assert "Warning: command 'hello' is deprecated." in result.output
    assert "Hello!" in result.output


def test_deprecated_command_with_parentheses():
    """Test deprecated_command with empty parentheses."""
    @click.deprecated_command()
    def hello():
        click.echo("Hello!")

    runner = CliRunner()
    result = runner.invoke(hello, [])
    assert result.exit_code == 0
    assert "Warning: command 'hello' is deprecated." in result.output
    assert "Hello!" in result.output


def test_deprecated_command_with_explicit_name():
    """Test deprecated_command with explicit name argument."""
    @click.deprecated_command("greet")
    def hello():
        click.echo("Hello!")

    runner = CliRunner()
    result = runner.invoke(hello, [])
    assert result.exit_code == 0
    assert "Warning: command 'greet' is deprecated." in result.output
    assert "Hello!" in result.output


def test_deprecated_command_with_arguments_and_options():
    """Test deprecated_command preserves arguments and options."""
    @click.deprecated_command()
    @click.argument("name")
    @click.option("--count", default=1)
    def hello(name, count):
        for _ in range(count):
            click.echo(f"Hello, {name}!")

    runner = CliRunner()
    result = runner.invoke(hello, ["World", "--count", "3"])
    assert result.exit_code == 0
    assert "Warning: command 'hello' is deprecated." in result.output
    assert result.output.count("Hello, World!") == 3


def test_deprecated_command_preserves_metadata():
    """Test that deprecated_command preserves command metadata like name and help."""
    @click.deprecated_command("greet", help="Say hello")
    def hello():
        """Say hello."""
        click.echo("Hello!")

    assert hello.name == "greet"
    assert hello.help == "Say hello"

    runner = CliRunner()
    result = runner.invoke(hello, ["--help"])
    assert result.exit_code == 0
    assert "Say hello" in result.output
    # Help invocation should not trigger deprecation warning
    assert "Warning: command 'greet' is deprecated." not in result.output


def test_deprecated_command_warning_goes_to_stderr():
    """Test that deprecation warning is written to stderr, not stdout."""
    @click.deprecated_command
    def hello():
        click.echo("Hello!")

    runner = CliRunner()
    result = runner.invoke(hello, [])
    assert result.exit_code == 0
    assert "Warning: command 'hello' is deprecated." in result.stderr
    assert "Hello!" in result.stdout


def test_deprecated_command_with_custom_class():
    """Test deprecated_command works with custom command class."""
    class CustomCommand(click.Command):
        pass

    @click.deprecated_command(cls=CustomCommand)
    def hello():
        click.echo("Hello!")

    assert isinstance(hello, CustomCommand)
    runner = CliRunner()
    result = runner.invoke(hello, [])
    assert result.exit_code == 0
    assert "Warning: command 'hello' is deprecated." in result.output
    assert "Hello!" in result.output


def test_deprecated_command_invoke_preserves_return_value():
    """Test that deprecated_command preserves the command's return value."""
    @click.deprecated_command()
    def hello():
        return "return-value"

    runner = CliRunner()
    result = runner.invoke(hello, [], standalone_mode=False)
    assert result.exit_code == 0
    assert "Warning: command 'hello' is deprecated." in result.output
    assert result.return_value == "return-value"
