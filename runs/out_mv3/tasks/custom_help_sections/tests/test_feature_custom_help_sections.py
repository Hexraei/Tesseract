import pytest


def test_write_section_writes_heading_and_indented_content():
    from click.formatting import HelpFormatter

    formatter = HelpFormatter(width=80)
    formatter.write_section("Examples", "  click hello")

    assert formatter.getvalue() == "Examples:\n    click hello\n"


def test_write_section_separates_from_previous_output():
    from click.formatting import HelpFormatter

    formatter = HelpFormatter(width=80)
    formatter.write("Usage: cmd\n")
    formatter.write_paragraph()
    formatter.write_section("Examples", "  click hello")

    assert formatter.getvalue() == "Usage: cmd\n\nExamples:\n    click hello\n"


def test_write_section_indents_content_relative_to_current_indent():
    from click.formatting import HelpFormatter

    formatter = HelpFormatter(width=80)
    formatter.indent()
    formatter.write_section("Examples", "click hello")

    assert formatter.getvalue() == "  Examples:\n    click hello\n"


def test_write_section_wraps_long_content():
    from click.formatting import HelpFormatter

    formatter = HelpFormatter(width=20)
    formatter.write_section("Examples", "one two three four five six seven")

    value = formatter.getvalue()
    assert value.startswith("Examples:\n")
    assert "one two three four" in value
    assert "five six seven" in value




def test_format_custom_sections_hook_is_called():
    import click
    from click.testing import CliRunner

    class MyCommand(click.Command):
        def format_custom_sections(self, ctx, formatter):
            formatter.write_paragraph()
            formatter.write_section("Examples", "  mycmd --help")

    cmd = MyCommand("mycmd", help="A command.", epilog="The epilog.")

    result = CliRunner().invoke(cmd, ["--help"])

    assert result.exit_code == 0
    assert "Examples:" in result.output
    assert "mycmd --help" in result.output
    assert result.output.index("Options:") < result.output.index("Examples:")
    assert result.output.index("Examples:") < result.output.index("The epilog.")


def test_format_custom_sections_hook_receives_context_and_formatter():
    import click
    from click.testing import CliRunner

    seen = {}

    class MyCommand(click.Command):
        def format_custom_sections(self, ctx, formatter):
            seen["ctx"] = ctx
            seen["formatter"] = formatter
            formatter.write_paragraph()
            formatter.write_section("Environment", "  MY_VAR=value")

    cmd = MyCommand("mycmd")

    result = CliRunner().invoke(cmd, ["--help"])

    assert result.exit_code == 0
    assert seen["ctx"].command is cmd
    assert seen["formatter"] is not None
    assert "Environment:" in result.output
    assert "MY_VAR=value" in result.output
