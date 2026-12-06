Add support for storing and enforcing a `max_width` attribute on `HelpFormatter` instances.

When `HelpFormatter` is initialized:
- `self.max_width` must store the `max_width` argument passed to `HelpFormatter.__init__` (defaulting to `None`).
- If `max_width` is specified (`max_width is not None`), the resulting `self.width` must be capped at `max_width` (i.e. `self.width` will not exceed `max_width`), even if `width` is passed explicitly or `FORCED_WIDTH` is set.

Example usage:
```python
formatter = HelpFormatter(width=100, max_width=50)
assert formatter.max_width == 50
assert formatter.width == 50
```
