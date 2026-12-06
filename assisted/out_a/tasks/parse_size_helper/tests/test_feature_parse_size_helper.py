import pytest

import click.utils


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("0", 0),
        ("10", 10),
        ("7B", 7),
        ("1KB", 1000),
        ("1MB", 1000**2),
        ("1GB", 1000**3),
        ("1TB", 1000**4),
        ("1KiB", 1024),
        ("1MiB", 1024**2),
        ("1GiB", 1024**3),
        ("1TiB", 1024**4),
    ],
)
def test_units(text, expected):
    assert click.utils.parse_size(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [("2kb", 2000), ("2Kb", 2000), ("3MIB", 3 * 1024**2), ("4gib", 4 * 1024**3)],
)
def test_unit_case_insensitive(text, expected):
    assert click.utils.parse_size(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [("  5 KB ", 5000), ("5   MiB", 5 * 1024**2), ("\t12\n", 12)],
)
def test_whitespace_ignored(text, expected):
    assert click.utils.parse_size(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("1.5MiB", 1572864),
        ("1.1KB", 1100),
        ("0.3KB", 300),
        ("0.5B", 0),
        ("2.999B", 2),
        ("10.0", 10),
    ],
)
def test_fractions_are_exact_and_truncated(text, expected):
    result = click.utils.parse_size(text)
    assert result == expected
    assert isinstance(result, int)


@pytest.mark.parametrize(
    "text", ["", "   ", "-5", "-1KB", "KB", "5.", ".5", "5XB", "5KBB", "5 K B", "5KB 6"]
)
def test_invalid_raises_value_error(text):
    with pytest.raises(ValueError):
        click.utils.parse_size(text)


def test_error_message_has_repr_of_original_text():
    with pytest.raises(ValueError) as info:
        click.utils.parse_size(" 5XB ")
    assert str(info.value) == "Invalid size: ' 5XB '"
