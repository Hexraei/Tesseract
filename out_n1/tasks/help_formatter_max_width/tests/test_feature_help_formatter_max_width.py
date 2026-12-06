import pytest
from click.formatting import HelpFormatter
from click._compat import term_len
from unittest.mock import patch


def test_help_formatter_default_max_width():
    formatter = HelpFormatter()
    assert formatter.max_width == 80


def test_help_formatter_custom_max_width():
    formatter = HelpFormatter(max_width=120)
    assert formatter.max_width == 120


def test_help_formatter_explicit_width_not_capped_by_max_width():
    formatter = HelpFormatter(width=200, max_width=80)
    assert formatter.width == 200
    assert formatter.max_width == 80


def test_help_formatter_auto_width_capped_by_max_width():
    with patch("shutil.get_terminal_size") as mock_terminal:
        mock_terminal.return_value.columns = 200
        formatter = HelpFormatter(max_width=80)
        # Effective width should be capped at max_width - 2 = 78
        assert formatter.width == 78
        assert formatter.max_width == 80


def test_help_formatter_auto_width_respects_minimum():
    with patch("shutil.get_terminal_size") as mock_terminal:
        mock_terminal.return_value.columns = 40
        formatter = HelpFormatter(max_width=80)
        # Minimum width is 50
        assert formatter.width == 50
        assert formatter.max_width == 80


def test_help_formatter_auto_width_between_min_and_max():
    with patch("shutil.get_terminal_size") as mock_terminal:
        mock_terminal.return_value.columns = 70
        formatter = HelpFormatter(max_width=80)
        # 70 - 2 = 68, which is between 50 and 78
        assert formatter.width == 68
        assert formatter.max_width == 80


def test_help_formatter_max_width_attribute_accessible_after_write():
    formatter = HelpFormatter(max_width=90)
    formatter.write_text("Hello world")
    assert formatter.max_width == 90
    assert "Hello world" in formatter.getvalue()


def test_help_formatter_max_width_used_in_write_dl():
    formatter = HelpFormatter(max_width=60)
    formatter.write_dl([("option", "description")])
    assert formatter.max_width == 60
    assert "option" in formatter.getvalue()
