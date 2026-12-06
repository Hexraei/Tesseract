Add a public helper `click.utils.parse_size(text)` that converts a human-readable size string into an integer number of bytes.

Signature: `parse_size(text: str) -> int`.

Input format: a non-negative number, then optionally a unit. The number is digits with an optional fractional part ("10", "1.5"). Whitespace around the whole string and between the number and the unit is ignored. Unit names are case-insensitive. No unit means bytes.

Units:
- `B` is 1 byte.
- Decimal units are powers of 1000: `KB` is 1000, `MB` is 1000 squared, `GB` is 1000 cubed, `TB` is 1000 to the fourth power.
- Binary units are powers of 1024: `KiB` is 1024, `MiB` is 1024 squared, `GiB` is 1024 cubed, `TiB` is 1024 to the fourth power.

The result is the number multiplied by the unit size, with any fractional byte dropped (rounded toward zero). Do the arithmetic exactly, so that "1.1KB" is 1100 and "0.3KB" is 300. Examples: `parse_size("10")` is 10, `parse_size("2 kb")` is 2000, `parse_size("1.5MiB")` is 1572864, `parse_size("0.5B")` is 0.

Invalid input raises `ValueError` with the message `Invalid size: ` followed by the `repr` of the original text. Invalid means: an empty or blank string, a negative number, a missing number such as "KB", a number with a trailing dot such as "5.", an unknown unit such as "5XB", or more than one unit.
