Add a `help_options_order` setting to `Command` and `Context` classes that controls the display order of options in the `--help` output's "Options" section.

- The setting accepts three values: `'declaration'` (default, preserves the order options were declared), `'alphabetical'` (sorts options alphabetically by their flag name), and `'required_first'` (shows required options first, then optional options, each group in declaration order).
- `Context.help_options_order` overrides `Command.help_options_order` when explicitly set (non-None).
- The default for `Command` is `'declaration'`; the default for `Context` is `None` (meaning "inherit from command") for backwards compatibility.
- Modify `Command.format_options` to respect this ordering when writing options to the help formatter.
- Options are `Option` instances (not `Argument` instances); arguments are not affected.
- The automatic `--help` option should be excluded from reordering and always appear last.
