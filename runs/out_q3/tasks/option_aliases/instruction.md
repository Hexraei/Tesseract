Add support for explicit option aliases in the `Option` class and `option` decorator.

The `Option` class gains two new public members:
- `canonical_name` (property): returns the canonical parameter name (e.g., "verbose" for `--verbose`).
- `aliases` (property): returns a list of alias option strings (e.g., `["-v"]`).

The `option` decorator accepts a new keyword argument `aliases` (sequence of strings) that declares additional option names for the same parameter. These aliases are combined with the primary `param_decls` when creating the `Option` instance, so they share the same `Parameter` instance, callback, and default value.

Usage example:
```python
@click.command()
@click.option("--verbose", aliases=["-v"], is_flag=True)
def cmd(verbose: bool):
    ...
```

Both `--verbose` and `-v` invoke the same option. The `Option` instance for this parameter has `canonical_name == "verbose"` and `aliases == ["-v"]`.

The aliases are registered with the parser automatically via the existing `opts` mechanism. Callbacks and defaults apply once regardless of which alias is used.

Edge cases:
- `aliases` can be any sequence (list, tuple) or `None`.
- If `aliases` is not provided or empty, `aliases` property returns an empty list.
- Multiple aliases are supported (e.g., `aliases=["-v", "--verbosity"]`).
- The canonical parameter name is derived from the first long option in `param_decls` (standard Click behavior).
- Backward compatible: existing code using multiple `param_decls` (e.g., `@option("--verbose", "-v")`) continues to work; the new `aliases` kwarg is optional.
