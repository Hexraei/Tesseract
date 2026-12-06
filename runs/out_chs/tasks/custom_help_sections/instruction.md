Add two public APIs to Click so that command subclasses can inject arbitrary extra sections into the help output.

1. `HelpFormatter.write_section(title: str, content: str) -> None` in `click.formatting.HelpFormatter`.

   Behaviour:
   - Writes a titled section into the formatter buffer.
   - The section consists of a heading line containing the title followed by a colon, and then the content text re-indented like `write_text` (i.e. wrapped to the formatter width and indented by the current indentation level).
   - The heading is written at the current indentation level, matching `write_heading`.
   - The content is written after the heading, indented one level deeper than the heading (the same indentation used inside `formatter.section(...)`).
   - The content is re-wrapped and preserves paragraphs, exactly like `write_text`.
   - The method does not add a trailing blank line after the content, and it does not add a leading blank line either. The heading is written immediately, so the section starts directly with the heading line.

   Example: with a formatter of width 80 and no indentation, `formatter.write_section("Examples", "  click hello")` produces:

   ```
   Examples:
     click hello
   ```

   That is, the buffer contains `"Examples:\n    click hello\n"`.

2. `Command.format_custom_sections(ctx: Context, formatter: HelpFormatter) -> None` in `click.core.Command`.

   Behaviour:
   - This is a hook that subclasses may override to write extra sections into the help output.
   - The default implementation does nothing, so existing help output is unchanged.
   - It is called by `Command.format_help` after `format_options` and before `format_epilog`, so custom sections appear between the options section and the epilog.
   - The method receives the active `Context` and the `HelpFormatter` being used, so implementations can use `formatter.write_section(...)` or any other formatter API.

   Example:

   ```python
   import click

   class MyCommand(click.Command):
       def format_custom_sections(self, ctx, formatter):
           formatter.write_section("Examples", "  mycmd --help")

   cmd = MyCommand("mycmd", help="A command.")
   ```

   Running `mycmd --help` shows an `Examples:` section between `Options:` and the epilog.
