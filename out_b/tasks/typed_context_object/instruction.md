Add two methods to the `Context` class in `src/click/core.py` for type-safe storage and retrieval of the context object:

1. `get_typed_obj(object_type, default=None)` - Returns the context object (`self.obj`) if it is an instance of `object_type`. If a `default` callable is provided, it is invoked to create a new object, which is then set as `self.obj` and returned (replacing any existing object). If no default is provided and the object doesn't match the type, returns `None`. Does not traverse parent contexts.

2. `set_typed_obj(obj, object_type=None)` - Sets `self.obj = obj`. If `object_type` is provided, verifies that `obj` is an instance of that type, raising `TypeError` otherwise.

Both methods use the module-level type variable `V` for generic type hints. The existing `obj` attribute and `find_object`/`ensure_object` methods remain unchanged.

Usage example:
```python
ctx = click.Context(command)

class Config:
    def __init__(self, value: int):
        self.value = value

# Set with type checking
ctx.set_typed_obj(Config(42), Config)

# Get with type checking
config = ctx.get_typed_obj(Config)
assert config.value == 42

# Get or create with default factory (replaces existing)
new_config = ctx.get_typed_obj(Config, default=lambda: Config(100))
assert new_config.value == 100
```
