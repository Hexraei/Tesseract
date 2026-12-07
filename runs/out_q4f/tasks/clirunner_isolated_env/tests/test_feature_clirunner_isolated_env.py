import os
import pytest


def test_isolated_environment_sets_variables():
    from click.testing import CliRunner

    runner = CliRunner()
    var_name = "CLICK_TEST_ISOLATED_ENV_SET"
    original = os.environ.get(var_name)
    try:
        assert os.environ.get(var_name) != "hello"
        with runner.isolated_environment({var_name: "hello"}):
            assert os.environ[var_name] == "hello"
        assert os.environ.get(var_name) != "hello"
    finally:
        if original is None:
            os.environ.pop(var_name, None)
        else:
            os.environ[var_name] = original


def test_isolated_environment_deletes_variables():
    from click.testing import CliRunner

    runner = CliRunner()
    var_name = "CLICK_TEST_ISOLATED_ENV_DELETE"
    original = os.environ.get(var_name)
    try:
        os.environ[var_name] = "should_be_deleted"
        with runner.isolated_environment({var_name: None}):
            assert var_name not in os.environ
        assert os.environ[var_name] == "should_be_deleted"
    finally:
        if original is None:
            os.environ.pop(var_name, None)
        else:
            os.environ[var_name] = original


def test_isolated_environment_restores_on_exception():
    from click.testing import CliRunner

    runner = CliRunner()
    var_name = "CLICK_TEST_ISOLATED_ENV_EXC"
    original = os.environ.get(var_name)
    try:
        os.environ[var_name] = "original"
        with pytest.raises(ValueError):
            with runner.isolated_environment({var_name: "changed"}):
                assert os.environ[var_name] == "changed"
                raise ValueError("test")
        assert os.environ[var_name] == "original"
    finally:
        if original is None:
            os.environ.pop(var_name, None)
        else:
            os.environ[var_name] = original


def test_isolated_environment_nested():
    from click.testing import CliRunner

    runner = CliRunner()
    var_name = "CLICK_TEST_ISOLATED_ENV_NESTED"
    original = os.environ.get(var_name)
    try:
        os.environ[var_name] = "outer"
        with runner.isolated_environment({var_name: "middle"}):
            assert os.environ[var_name] == "middle"
            with runner.isolated_environment({var_name: "inner"}):
                assert os.environ[var_name] == "inner"
            assert os.environ[var_name] == "middle"
        assert os.environ[var_name] == "outer"
    finally:
        if original is None:
            os.environ.pop(var_name, None)
        else:
            os.environ[var_name] = original


def test_isolated_environment_does_not_affect_other_vars():
    from click.testing import CliRunner

    runner = CliRunner()
    var_name = "CLICK_TEST_ISOLATED_ENV_OTHER"
    other_var = "CLICK_TEST_ISOLATED_ENV_UNCHANGED"
    original = os.environ.get(var_name)
    original_other = os.environ.get(other_var)
    try:
        os.environ[other_var] = "unchanged"
        with runner.isolated_environment({var_name: "new"}):
            assert os.environ[var_name] == "new"
            assert os.environ[other_var] == "unchanged"
        assert var_name not in os.environ
        assert os.environ[other_var] == "unchanged"
    finally:
        if original is None:
            os.environ.pop(var_name, None)
        else:
            os.environ[var_name] = original
        if original_other is None:
            os.environ.pop(other_var, None)
        else:
            os.environ[other_var] = original_other


def test_isolated_environment_uses_make_env():
    from click.testing import CliRunner

    runner = CliRunner()
    var_name = "CLICK_TEST_ISOLATED_ENV_MAKE_ENV"
    original = os.environ.get(var_name)
    try:
        with runner.isolated_environment({var_name: "value"}):
            assert os.environ[var_name] == "value"
        assert var_name not in os.environ
    finally:
        if original is None:
            os.environ.pop(var_name, None)
        else:
            os.environ[var_name] = original
