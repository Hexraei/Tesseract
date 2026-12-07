import pytest
import time


def _make_progress_bar(**kwargs):
    """Create a ProgressBar instance with all required attributes for format_progress_line."""
    from click._termui_impl import ProgressBar

    # Default attributes needed for format_progress_line to work
    defaults = {
        "iterable": None,
        "length": 10,
        "show_elapsed": True,
        "show_eta": False,
        "show_pos": False,
        "show_percent": False,
        "label": "",
        "bar_template": "%(label)s  %(bar)s  %(info)s",
        "info_sep": "  ",
        "width": 30,
        "fill_char": "#",
        "empty_char": " ",
        "item_show_func": None,
    }
    # Extract attributes that are not constructor parameters
    start_time = kwargs.pop("start_time", None)
    finished = kwargs.pop("finished", False)
    pos = kwargs.pop("pos", 5)
    
    defaults.update(kwargs)
    bar = ProgressBar(**defaults)

    # Set additional attributes that format_progress_line and format_bar depend on
    bar.pos = pos
    bar.eta_known = False
    bar.finished = finished
    bar.current_item = None
    if start_time is not None:
        bar.start_time = start_time
    return bar


def test_format_elapsed_method_exists():
    from click._termui_impl import ProgressBar
    bar = ProgressBar(None, length=10)
    assert hasattr(bar, "format_elapsed")
    assert callable(bar.format_elapsed)


def test_show_elapsed_parameter_accepted():
    from click._termui_impl import ProgressBar
    bar = ProgressBar(None, length=10, show_elapsed=True)
    assert bar.show_elapsed is True

    bar2 = ProgressBar(None, length=10, show_elapsed=False)
    assert bar2.show_elapsed is False

    bar3 = ProgressBar(None, length=10)
    assert bar3.show_elapsed is False


def test_elapsed_displayed_in_progress_line():
    from click._termui_impl import ProgressBar
    start = time.time() - 5.5
    bar = _make_progress_bar(start_time=start, finished=False, pos=5)

    line = bar.format_progress_line()
    # Should contain elapsed time ~5 seconds
    assert "00:00:05" in line or "00:00:06" in line


def test_elapsed_not_displayed_when_false():
    from click._termui_impl import ProgressBar
    start = time.time() - 5.5
    bar = _make_progress_bar(start_time=start, finished=False, pos=5, show_elapsed=False)

    line = bar.format_progress_line()
    assert "00:00:05" not in line
    assert "00:00:06" not in line


def test_elapsed_format_method():
    from click._termui_impl import ProgressBar
    bar = ProgressBar(None, length=10)
    bar.start_time = time.time() - 3661  # 1 hour, 1 minute, 1 second

    elapsed = bar.format_elapsed()
    assert elapsed == "01:01:01" or elapsed == "1d 01:01:01"


def test_elapsed_not_shown_before_start():
    from click._termui_impl import ProgressBar
    bar = _make_progress_bar(finished=False, pos=0)
    # Don't set start_time
    if hasattr(bar, "start_time"):
        delattr(bar, "start_time")

    line = bar.format_progress_line()
    assert "00:00" not in line


def test_elapsed_shown_when_finished():
    from click._termui_impl import ProgressBar
    start = time.time() - 10
    bar = _make_progress_bar(start_time=start, finished=True, pos=10)

    line = bar.format_progress_line()
    assert "00:00:10" in line or "00:00:11" in line
