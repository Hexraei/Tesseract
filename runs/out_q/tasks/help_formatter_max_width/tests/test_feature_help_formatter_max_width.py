import click
from click.formatting import HelpFormatter


def test_help_formatter_max_width_attribute_default():
    formatter = HelpFormatter()
    assert hasattr(formatter, "max_width")
    assert formatter.max_width is None


def test_help_formatter_max_width_attribute_custom():
    formatter = HelpFormatter(max_width=60)
    assert formatter.max_width == 60


def test_help_formatter_max_width_caps_explicit_width():
    formatter = HelpFormatter(width=100, max_width=45)
    assert formatter.width == 45


def test_help_formatter_max_width_caps_forced_width(monkeypatch):
    monkeypatch.setattr("click.formatting.FORCED_WIDTH", 120)
    formatter = HelpFormatter(max_width=40)
    assert formatter.width == 40


def test_help_formatter_max_width_wrapping_output(monkeypatch):
    monkeypatch.setattr("click.formatting.FORCED_WIDTH", 100)
    formatter = HelpFormatter(max_width=35)
    long_text = "This is a long sentence that should be wrapped at thirty five characters max width."
    formatter.write_text(long_text)
    output_lines = formatter.getvalue().strip().splitlines()
    assert len(output_lines) > 1
    for line in output_lines:
        assert len(line) <= 35
