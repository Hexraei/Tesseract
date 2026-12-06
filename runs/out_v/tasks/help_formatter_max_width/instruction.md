<instruction.md text:
Add a `max_width` attribute to `HelpFormatter` that is populated upon initialization.

`HelpFormatter.__init__` accepts a new keyword argument `max_width: int | None = None`.
- The instance stores `self.max_width: int | None = max_width`.
- When `max_width` is given (not `None`), if `width` is not specified explicitly, the default calculated width should cap the terminal size against `max_width` instead of the hardcoded 80 (clamping width to `max(min(terminal_size, max_width) - 2, 50)`).
- `HelpFormatter.max_width` is accessible as a public instance attribute (`formatter.max_width`).

Example usage:
```python
formatter = HelpFormatter(max_width=60)
assert formatter.max_width == 60
```
>
