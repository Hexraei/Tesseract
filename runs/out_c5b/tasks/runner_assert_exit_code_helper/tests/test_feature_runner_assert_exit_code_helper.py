import pytest


def test_assert_success_passes_for_zero_exit_code():
    import click
    from click.testing import CliRunner

    @click.command()
    def cli():
        click.echo("hello")

    result = CliRunner().invoke(cli)
    assert result.exit_code == 0
    assert result.assert_success() is None


def test_assert_success_raises_with_details_on_failure():
    import click
    from click.testing import CliRunner

    @click.command()
    def cli():
        click.echo("out")
        click.echo("err", err=True)
        raise SystemExit(2)

    result = CliRunner().invoke(cli)
    assert result.exit_code == 2

    with pytest.raises(AssertionError) as exc_info:
        result.assert_success()

    message = str(exc_info.value)
    assert "Expected exit code 0, got 2." in message
    assert "--- stdout ---\nout\n" in message
    assert "--- stderr ---\nerr\n" in message


def test_assert_success_check_stderr_detects_output():
    import click
    from click.testing import CliRunner

    @click.command()
    def cli():
        click.echo("out")
        click.echo("err", err=True)

    result = CliRunner().invoke(cli)
    assert result.exit_code == 0

    with pytest.raises(AssertionError) as exc_info:
        result.assert_success(check_stderr=True)

    message = str(exc_info.value)
    assert "Expected empty stderr, but stderr was not empty." in message
    assert "--- stdout ---\nout\n" in message
    assert "--- stderr ---\nerr\n" in message


def test_assert_success_check_stderr_passes_when_empty():
    import click
    from click.testing import CliRunner

    @click.command()
    def cli():
        click.echo("out")

    result = CliRunner().invoke(cli)
    assert result.exit_code == 0
    assert result.stderr == ""
    assert result.assert_success(check_stderr=True) is None


def test_assert_success_check_stderr_ignores_stderr_by_default():
    import click
    from click.testing import CliRunner

    @click.command()
    def cli():
        click.echo("err", err=True)

    result = CliRunner().invoke(cli)
    assert result.exit_code == 0
    assert result.stderr != ""
    assert result.assert_success() is None


def test_assert_success_failure_message_contains_full_streams():
    import click
    from click.testing import CliRunner

    @click.command()
    def cli():
        click.echo("first line")
        click.echo("second line")
        click.echo("bad stuff", err=True)
        raise SystemExit(3)

    result = CliRunner().invoke(cli)
    assert result.exit_code == 3

    with pytest.raises(AssertionError) as exc_info:
        result.assert_success()

    message = str(exc_info.value)
    assert "Expected exit code 0, got 3." in message
    assert "--- stdout ---\nfirst line\nsecond line\n" in message
    assert "--- stderr ---\nbad stuff\n" in message
    assert message.index("--- stdout ---") < message.index("--- stderr ---")


def test_assert_success_check_stderr_message_contains_full_streams():
    import click
    from click.testing import CliRunner

    @click.command()
    def cli():
        click.echo("first line")
        click.echo("second line")
        click.echo("bad stuff", err=True)

    result = CliRunner().invoke(cli)
    assert result.exit_code == 0

    with pytest.raises(AssertionError) as exc_info:
        result.assert_success(check_stderr=True)

    message = str(exc_info.value)
    assert "Expected empty stderr, but stderr was not empty." in message
    assert "--- stdout ---\nfirst line\nsecond line\n" in message
    assert "--- stderr ---\nbad stuff\n" in message
    assert message.index("--- stdout ---") < message.index("--- stderr ---")


def test_assert_success_reports_exit_code_one():
    import click
    from click.testing import CliRunner

    @click.command()
    def cli():
        raise SystemExit(1)

    result = CliRunner().invoke(cli)
    assert result.exit_code == 1

    with pytest.raises(AssertionError) as exc_info:
        result.assert_success()

    message = str(exc_info.value)
    assert "Expected exit code 0, got 1." in message
    assert "--- stdout ---\n" in message
    assert "--- stderr ---\n" in message
