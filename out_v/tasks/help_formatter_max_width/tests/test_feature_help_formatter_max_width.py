def test_help_formatter_max_width_attribute_default():
    from click.formatting import HelpFormatter

    formatter = HelpFormatter()
    assert hasattr(formatter, "max_width")
    assert formatter.max_width is None


def test_help_formatter_max_width_attribute_custom():
    from click.formatting import HelpFormatter

    formatter = HelpFormatter(max_width=120)
    assert hasattr(formatter, "max_width")
    assert formatter.max_width == 120


def test_help_formatter_max_width_effective_width(monkeypatch):
    import shutil
    from click.formatting import HelpFormatter

    monkeypatch.setattr(shutil, "get_terminal_size", lambda: os_terminal_size(150))

    class os_terminal_size:
        def __init__(self, columns):
            self.columns = columns

    # With max_width=60 and terminal width 150, width should be min(150, 60) - 2 = 58
    formatter = HelpFormatter(max_width=60)
    assert formatter.max_width == 60
    assert formatter.width == 58


def test_help_formatter_max_width_explicit_width_override(monkeypatch):
    import shutil
    from click.formatting import HelpFormatter

    class os_terminal_size:
        def __init__(self, columns):
            self.columns = columns

    monkeypatch.setattr(shutil, "get_terminal_size", lambda: os_terminal_size(150))

    formatter = HelpFormatter(width=100, max_width=60)
    assert formatter.max_width == 60
    assert formatter.width == 100
