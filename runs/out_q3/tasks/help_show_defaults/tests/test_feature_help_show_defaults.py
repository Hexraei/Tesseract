import pytest


def test_help_formatter_default_show_defaults_false():
    from click.formatting import HelpFormatter

    formatter = HelpFormatter()
    assert formatter.show_defaults is False


def test_help_formatter_show_defaults_true():
    from click.formatting import HelpFormatter

    formatter = HelpFormatter(show_defaults=True)
    assert formatter.show_defaults is True


def test_write_dl_appends_default_when_show_defaults_true():
    from click.formatting import HelpFormatter

    formatter = HelpFormatter(width=80, show_defaults=True)
    rows = [("--option", "Help text", "default_value")]
    formatter.write_dl(rows)
    output = formatter.getvalue()
    assert "(default: default_value)" in output
    assert "Help text" in output


def test_write_dl_does_not_append_default_when_show_defaults_false():
    from click.formatting import HelpFormatter

    formatter = HelpFormatter(width=80, show_defaults=False)
    rows = [("--option", "Help text", "default_value")]
    formatter.write_dl(rows)
    output = formatter.getvalue()
    assert "(default: default_value)" not in output
    assert "Help text" in output


def test_write_dl_backwards_compatible_with_two_tuples():
    from click.formatting import HelpFormatter

    formatter = HelpFormatter(width=80, show_defaults=True)
    rows = [("--option", "Help text")]
    formatter.write_dl(rows)
    output = formatter.getvalue()
    assert "Help text" in output
    assert "(default:" not in output


def test_format_help_passes_show_defaults_from_context():
    import click
    from click.core import Command, Context
    from click.formatting import HelpFormatter

    @click.command()
    @click.option("--option", default="foo")
    def cmd(option):
        pass

    ctx = Context(cmd, info_name="cmd")
    ctx.show_defaults = True

    formatter = HelpFormatter()
    cmd.format_help(ctx, formatter)

    assert formatter.show_defaults is True


def test_format_help_uses_false_when_context_lacks_show_defaults():
    import click
    from click.core import Command, Context
    from click.formatting import HelpFormatter

    @click.command()
    def cmd():
        pass

    ctx = Context(cmd, info_name="cmd")
    # ctx.show_defaults not set

    formatter = HelpFormatter()
    cmd.format_help(ctx, formatter)

    assert formatter.show_defaults is False
