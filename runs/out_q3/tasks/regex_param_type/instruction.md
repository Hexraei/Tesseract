Add a `RegexParamType` parameter type to Click that validates input against a regular expression pattern.

**Behaviour:**
- `RegexParamType` is a subclass of `ParamType[str]` with `name = "regex"`.
- Constructor accepts `pattern` (a string or a compiled `re.Pattern[str]`) and optional `flags` (int, default 0). If a string is given, it is compiled with the flags. The original pattern string is stored for error messages and repr.
- `convert(value, param, ctx)` accepts a string value. If the value fully matches the pattern (`pattern.fullmatch(value)`), the value is returned unchanged. Otherwise, `self.fail()` is called with a message: `"value does not match regex pattern '<pattern>'"` where `<pattern>` is the stored pattern string.
- `shell_complete(ctx, param, incomplete)` returns an empty list (opaque validation, no completions).
- `__repr__` returns `f"REGEX({self.pattern_str!r})"`.
- `to_info_dict()` extends the base dict with a `"pattern"` key containing the pattern string.

**Public API:**
- `click.types.RegexParamType` (exported from `click.types`)

**Edge cases:**
- Non-string values are rejected (fail with the same message).
- `None` is handled by the base `__call__` (not passed to `convert`).
- Flags are only used when pattern is a string; if a compiled pattern is passed, flags are ignored.

**Example usage:**
```python
import click
from click.types import RegexParamType

@click.command()
@click.option('--code', type=RegexParamType(r'[A-Z]{3}-\d{4}'))
def validate(code):
    click.echo(f"Valid code: {code}")
```
