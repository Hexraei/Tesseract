Add a `default_factory` parameter to `click.Option` that accepts a zero-argument callable. When the option is not provided on the command line and no environment variable is set, the callable is invoked to produce the default value. This allows dynamic defaults (e.g., timestamps, random values, UUIDs) without eager evaluation at decoration time.

The `default_factory` parameter must be added to `Option.__init__`. The factory is called only when:
- The option is not provided by the user
- No environment variable provides a value
- The default value is actually needed (i.e., `call=True` in `get_default`, not during help generation)

The factory must be called each time a default is needed (no caching). If both `default` and `default_factory` are provided, `default` takes precedence (the factory is not used). The factory is not called for boolean flags when the flag is not set (they default to `False` via existing logic).

Changes required:
1. Add `default_factory: t.Callable[[], t.Any] | None = None` to `Option.__init__` and store as `self.default_factory`.
2. Modify `Option.get_default` to invoke `self.default_factory()` when the resolved value is `UNSET`, `default_factory` is set, and `call=True`.
3. Ensure the factory is not invoked during help text generation (`call=False`).
