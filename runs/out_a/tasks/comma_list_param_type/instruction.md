Add a parameter type `click.types.CommaList` that turns one option value into a list.

Constructor: `CommaList(item_type=None, separator=",")`.
- `item_type` is anything click accepts as a type (for example `int`, `float`, `click.Choice([...])`, or a ParamType). `None` means plain text items.
- `separator` is the string the value is split on. An empty separator raises `ValueError` with the message `separator must not be empty`.

Attributes: the type is named `list` (its `name` attribute), and `item_type` and `separator` are available on the instance (`item_type` holds the converted ParamType).

Conversion of a string value:
1. Split it on the separator.
2. Strip leading and trailing whitespace from every piece.
3. Drop pieces that are empty after stripping.
4. Convert each remaining piece with the item type, passing on the same parameter and context, so that a bad item produces the item type's normal click error.
The result is a new `list`. An empty or blank string gives `[]`.

If the value is not a string (for example an existing list or tuple, such as a default), every element is converted with the item type and a new list is returned. Nothing is split in that case.

Examples: `CommaList(int)` converts "1, 2,3" to `[1, 2, 3]`; `CommaList(separator=";")` converts "a; b ;;c" to `["a", "b", "c"]`; used as `@click.option("--ids", type=CommaList(int))`, the input "--ids 4,x" ends in a usage error, exit code 2, mentioning that "x" is not a valid integer.
