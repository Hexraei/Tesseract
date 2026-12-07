import pytest


def test_mixin_stdin_basic():
    from click.testing import CliRunner
    import click

    @click.command()
    def read_stdin():
        import sys
        click.echo(sys.stdin.read(), nl=False)

    runner = CliRunner()
    with runner.mixin_stdin() as stdin:
        stdin.write(b"hello world")
    result = runner.invoke(read_stdin)
    assert result.output == "hello world"


def test_mixin_stdin_multiple_writes():
    from click.testing import CliRunner
    import click

    @click.command()
    def read_stdin():
        import sys
        click.echo(sys.stdin.read(), nl=False)

    runner = CliRunner()
    with runner.mixin_stdin() as stdin:
        stdin.write(b"hello")
        stdin.write(b" ")
        stdin.write(b"world")
    result = runner.invoke(read_stdin)
    assert result.output == "hello world"


def test_mixin_stdin_explicit_input_overrides():
    from click.testing import CliRunner
    import click

    @click.command()
    def read_stdin():
        import sys
        click.echo(sys.stdin.read(), nl=False)

    runner = CliRunner()
    with runner.mixin_stdin() as stdin:
        stdin.write(b"mixin input")
    result = runner.invoke(read_stdin, input="explicit input")
    assert result.output == "explicit input"


def test_mixin_stdin_consumed_after_invoke():
    from click.testing import CliRunner
    import click

    @click.command()
    def read_stdin():
        import sys
        click.echo(sys.stdin.read(), nl=False)

    runner = CliRunner()
    with runner.mixin_stdin() as stdin:
        stdin.write(b"test input")
    result1 = runner.invoke(read_stdin)
    assert result1.output == "test input"
    # Second invoke should not get the mixin stdin
    result2 = runner.invoke(read_stdin)
    assert result2.output == ""


def test_mixin_stdin_with_prompt():
    from click.testing import CliRunner
    import click

    @click.command()
    def ask():
        name = click.prompt("Name", type=str)
        click.echo(f"Hello {name}")

    runner = CliRunner()
    with runner.mixin_stdin() as stdin:
        stdin.write(b"World\n")
    result = runner.invoke(ask)
    assert "Hello World" in result.output


def test_mixin_stdin_empty():
    from click.testing import CliRunner
    import click

    @click.command()
    def read_stdin():
        import sys
        data = sys.stdin.read()
        click.echo(f"[{data}]", nl=False)

    runner = CliRunner()
    with runner.mixin_stdin() as stdin:
        pass  # Write nothing
    result = runner.invoke(read_stdin)
    assert result.output == "[]"


def test_mixin_stdin_restored_after_context():
    from click.testing import CliRunner
    import click

    @click.command()
    def read_stdin():
        import sys
        click.echo(sys.stdin.read(), nl=False)

    runner = CliRunner()
    # Without any mixin, invoke should get empty stdin
    result = runner.invoke(read_stdin)
    assert result.output == ""

    with runner.mixin_stdin() as stdin:
        stdin.write(b"during context")
    result = runner.invoke(read_stdin)
    assert result.output == "during context"

    # After context and invoke, back to normal
    result = runner.invoke(read_stdin)
    assert result.output == ""
