Add `EnumParamType` to `click.types` (and export it in `click`).

`EnumParamType` subclasses `Choice` to allow using Python `enum.Enum` classes as parameter types.

Class requirements:
- Inherits from `Choice`.
- `__init__(self, enum_type: type[enum.Enum], case_sensitive: bool = True)`:
  - Takes an Enum class `enum_type` and populates `choices` with all enum members (`list(enum_type)`).
  - Stores `enum_type` as an attribute `enum_type`.
  - Sets `self.name` to `"enum"` or uses type class name convention.
- Value matching in `convert`:
  - Values can be matched by member name (case-sensitive or insensitive based on `case_sensitive`) or by member value (if string or string representation matches, or if value is an instance of the enum itself).
  - When `value` is already an instance of `enum_type`, return `value` directly (or match it against choices).
  - Matching supports member names and member values. `normalize_choice` or conversion checks matching against member name or member value. Specifically, if a string input matches a member's `.name` or `str(member.value)` (or `member.value` when equal), it converts to that enum member.
- Export `EnumParamType` in `click` (`click/__init__.py`) and `click.types`.

Usage example:
```python
import enum
import click

class Color(enum.Enum):
    RED = "red"
    BLUE = "blue"

@click.command()
@click.option("--color", type=click.EnumParamType(Color))
def cli(color):
    click.echo(f"Color is {color.name}")
```
