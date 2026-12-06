<instruction.md text:
Add `EnumParamType` to `click.types` (and expose it in top-level `click`), a parameter type subclassing `Choice` for Python `enum.Enum` types.

`EnumParamType(enum_type, case_sensitive=True, use_values=False)`
- `enum_type`: A Python `enum.Enum` subclass.
- `case_sensitive`: Boolean indicating whether string matching against enum members or values is case-sensitive (defaults to `True`).
- `use_values`: Boolean indicating whether matching and string representation use enum member values instead of enum member names (defaults to `False`).

Behavior:
- Inherits from `Choice` initialized with all members of `enum_type`.
- The instance attribute `name` is `"enum"`.
- Attributes `enum_type` and `use_values` are stored on the instance.
- `normalize_choice(choice, ctx)`: If `use_values` is `True`, the string representation used for normalization of an enum member `choice` is `str(choice.value)`. Otherwise, it uses `choice.name`. String inputs and contexts are normalized consistent with `Choice`.
- `convert(value, param, ctx)`: If `value` is already an instance of `enum_type`, it is returned directly. If matching by value (`use_values=False` or `True`), `value` can also match the enum member directly or via its string representation. When `value` matches an enum member (by name or value depending on `use_values`, or if passed as a raw member), it returns the matching enum member instance. If no match is found, it raises a `BadParameter` exception using `get_invalid_choice_message`.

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
    click.echo(f"Selected {color.name}")
```
>
