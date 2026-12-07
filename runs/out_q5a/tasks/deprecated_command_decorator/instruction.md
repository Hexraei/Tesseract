Add a `deprecated_command` decorator to `click.decorators` that works like `command` but emits a deprecation warning to stderr when the command is invoked. The decorator must:
- Support all the same calling conventions as `command`: `@deprecated_command`, `@deprecated_command()`, `@deprecated_command("name")`, `@deprecated_command(name="name", cls=CustomCommand, **attrs)`.
- Print a warning of the form `Warning: command '<name>' is deprecated.` to stderr (using `echo(..., err=True)`) before executing the command.
- Preserve all command functionality (arguments, options, help, invoke behavior, metadata).
- Be exported from `click.decorators` and available as `click.deprecated_command`.
