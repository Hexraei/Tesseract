Add two public APIs to Click so that command subclasses can inject arbitrary extra sections into the help output.

1. `HelpFormatter.write_section(title: str, content: str) -> None` in `click.formatting.HelpFormatter`.

   Behaviour:
   - Writes a titled section into the formatter buffer.
   - The section consists of a heading line containing the title followed by a colon, and then the content text re-indented like `write_text` (i.e. wrapped to the formatter width and indented by the current indentation level).
   - The heading is written at the current indentation level, matching `write_heading`.
   - The content is written after the heading, indented one level deeper than the heading (the same indentation used inside `formatter.section(...)`).
   - The content is re-wrapped and preserves paragraphs, exactly like `write_text`.
   - The method does not add a trailing blank line after the content.
   - The content is written verbatim (it is not additionally indented by the method itself); only the formatter's current indentation level applies. So `formatter.write_section("Examples", "  click hello")` writes the content with two leading spaces preserved, and `formatter.write_section("Examples", "click hello")` writes the content with no extra leading spaces.
   - No blank line is inserted before the heading by this method; the caller is responsible for separating the section from previous output (for example by calling `formatter.write_paragraph()` first).

   Example: with a formatter of width 80 and no indentation, `formatter.write_section("Examples", "  click hello")` produces:

   ```
   Examples:
     click hello
   ```

   That is, the buffer contains `"Examples:\n    click hello\n"`: the heading is followed by the content indented by one indentation level (two spaces by default) in addition to whatever leading whitespace the content itself contains.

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
           formatter.write_paragraph()
           formatter.write_section("Examples", "  mycmd --help")

   cmd = MyCommand("mycmd", help="A command.")
   ```

   Running `mycmd --help` shows an `Examples:` section between `Options:` and the epilog.
