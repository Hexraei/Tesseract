Introduce a new exception class `HintedClickException` that subclasses `ClickException`. It accepts a `message` and an optional `hint` string in its constructor. The `format_message()` method returns the message followed by the hint on a new line (prefixed with "Hint: ") when a hint is provided. The `show()` method inherits from `ClickException` and will display the formatted message including the hint. The class should have the same `exit_code` and `show_color` behavior as `ClickException`.

Example:
```python
raise HintedClickException("Something went wrong", hint="Try running with --verbose")
# Error: Something went wrong
# Hint: Try running with --verbose
```
