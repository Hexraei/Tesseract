Add a `CaseInsensitiveChoice` parameter type to `click.decorators` that behaves like `click.Choice` but matches input values case-insensitively while returning the original-cased choice from the allowed list.

Requirements:
- Class name: `CaseInsensitiveChoice` (public, importable from `click.decorators`).
- Constructor takes `choices` (sequence of strings) and optional `case_sensitive=False` (kept for API compatibility but ignored; matching is always case-insensitive).
- `convert(value, param, ctx)` returns the choice from the original `choices` list that matches `value` case-insensitively, preserving that choice's original casing.
- If no case-insensitive match exists, raise `click.BadParameter` with a message listing the allowed choices in their original casing.
- The type must work when passed as `type=CaseInsensitiveChoice([...])` to `@click.option` or `@click.argument`.
- Backwards compatible: no existing behaviour changes.

Usage example:
```python
@click.option("--color", type=CaseInsensitiveChoice(["Red", "Green", "Blue"]))
def cli(color):
    click.echo(color)
```
Invoking `--color red` prints `Red`; `--color GREEN` prints `Green`; `--color yellow` raises an error showing `Red, Green, Blue`.
