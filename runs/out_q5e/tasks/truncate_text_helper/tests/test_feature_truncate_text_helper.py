import pytest
from click.testing import CliRunner
import click


def test_truncate_text_ascii_fits():
    from click.utils import truncate_text
    assert truncate_text("hello", 10) == "hello"
    assert truncate_text("hello", 8) == "hello"  # available=5, text=5 fits


def test_truncate_text_ascii_truncates():
    from click.utils import truncate_text
    assert truncate_text("hello world", 8) == "hello..."  # available=5, "hello"=5
    assert truncate_text("hello world", 11) == "hello wo..."  # available=8, "hello wo"=8
    assert truncate_text("hello world", 10) == "hello w..."  # available=7, "hello w"=7


def test_truncate_text_wide_unicode():
    from click.utils import truncate_text
    # Each Japanese character is width 2
    assert truncate_text("こんにちは", 6) == "こ..."  # available=3, "こ"=2 fits
    assert truncate_text("こんにちは", 10) == "こんに..."  # available=7, "こんに"=6 fits
    assert truncate_text("こんにちは", 9) == "こんに..."  # available=6, "こんに"=6 fits


def test_truncate_text_combining_marks():
    from click.utils import truncate_text
    # é as e + combining acute (U+0301)
    assert truncate_text("cafe\u0301", 3) == "..."  # available=0, nothing fits
    # a + combining acute = 1 grapheme, width 1
    assert truncate_text("a\u0301bc", 3) == "..."  # available=0, nothing fits


def test_truncate_text_ellipsis_longer_than_width():
    from click.utils import truncate_text
    assert truncate_text("hello", 2, "...") == ".."
    assert truncate_text("hello", 1, "...") == "."
    assert truncate_text("hello", 0, "...") == ""
    assert truncate_text("hello", 3, "....") == "..."


def test_truncate_text_empty_and_zero_width():
    from click.utils import truncate_text
    assert truncate_text("", 10) == ""
    assert truncate_text("hello", 0) == ""
    assert truncate_text("hello", -5) == ""


def test_truncate_text_custom_ellipsis():
    from click.utils import truncate_text
    assert truncate_text("hello world", 8, ">>") == "hello >>"  # available=6, "hello "=6
    assert truncate_text("hello world", 12, ">>") == "hello worl>>"  # available=10, "hello worl"=10
    assert truncate_text("こんにちは", 6, ">>") == "こん>>"  # available=4, "こん"=4


def test_truncate_text_mixed_width():
    from click.utils import truncate_text
    # Mix of ASCII (width 1) and wide (width 2)
    text = "abこんにちは"  # 2 + 5*2 = 12
    assert truncate_text(text, 12) == "abこんに..."  # available=9, "abこんに"=8 fits
    assert truncate_text(text, 10) == "abこん..."  # available=7, "abこん"=6 fits
    assert truncate_text(text, 8) == "abこ..."  # available=5, "abこ"=4 fits
