import pytest
import click
from click.testing import CliRunner


class TestContextTypedObject:
    def test_get_typed_obj_returns_object_when_type_matches(self):
        ctx = click.Context(click.Command("test"))

        class Config:
            def __init__(self, value: int):
                self.value = value

        config = Config(42)
        ctx.obj = config

        retrieved = ctx.get_typed_obj(Config)
        assert retrieved is config
        assert retrieved.value == 42

    def test_get_typed_obj_returns_none_when_type_mismatch_no_default(self):
        ctx = click.Context(click.Command("test"))

        class Config:
            pass

        class Other:
            pass

        ctx.obj = Other()

        result = ctx.get_typed_obj(Config)
        assert result is None

    def test_get_typed_obj_calls_default_factory_on_mismatch(self):
        ctx = click.Context(click.Command("test"))

        class Config:
            def __init__(self, value: int):
                self.value = value

        class Other:
            pass

        ctx.obj = Other()

        new_config = ctx.get_typed_obj(Config, default=lambda: Config(99))
        assert isinstance(new_config, Config)
        assert new_config.value == 99
        assert ctx.obj is new_config

    def test_get_typed_obj_does_not_traverse_parents(self):
        parent = click.Context(click.Command("parent"))
        child = click.Context(click.Command("child"), parent=parent)

        class Config:
            def __init__(self, value: int):
                self.value = value

        parent.obj = Config(100)
        child.obj = None

        # Should not find parent's object
        result = child.get_typed_obj(Config)
        assert result is None

        # But parent can find its own
        assert parent.get_typed_obj(Config).value == 100

    def test_set_typed_obj_sets_object_when_type_matches(self):
        ctx = click.Context(click.Command("test"))

        class Config:
            def __init__(self, value: int):
                self.value = value

        config = Config(42)
        ctx.set_typed_obj(config, Config)
        assert ctx.obj is config

    def test_set_typed_obj_raises_type_error_on_mismatch(self):
        ctx = click.Context(click.Command("test"))

        class Config:
            pass

        class Other:
            pass

        with pytest.raises(TypeError) as exc_info:
            ctx.set_typed_obj(Other(), Config)
        assert "Object is of type Other, expected Config" in str(exc_info.value)
        assert ctx.obj is None  # obj should not be set on error

    def test_set_typed_obj_works_without_object_type(self):
        ctx = click.Context(click.Command("test"))

        class Config:
            pass

        config = Config()
        ctx.set_typed_obj(config)  # No type check
        assert ctx.obj is config

    def test_typed_obj_roundtrip(self):
        ctx = click.Context(click.Command("test"))

        class Config:
            def __init__(self, value: int):
                self.value = value

        # Set via set_typed_obj
        config = Config(42)
        ctx.set_typed_obj(config, Config)
        assert ctx.obj is config

        # Get via get_typed_obj
        retrieved = ctx.get_typed_obj(Config)
        assert retrieved is config
        assert retrieved.value == 42

        # Replace with new instance via default factory
        new_config = ctx.get_typed_obj(Config, default=lambda: Config(100))
        assert new_config is not config
        assert new_config.value == 100
        assert ctx.obj is new_config
