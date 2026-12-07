import pytest


def test_format_file_size_zero():
    from click.utils import format_file_size

    assert format_file_size(0) == "0 B"


def test_format_file_size_bytes():
    from click.utils import format_file_size

    assert format_file_size(1) == "1 B"
    assert format_file_size(512) == "512 B"
    assert format_file_size(1023) == "1023 B"


def test_format_file_size_kilobytes():
    from click.utils import format_file_size

    assert format_file_size(1024) == "1.0 KB"
    assert format_file_size(1536) == "1.5 KB"
    assert format_file_size(1024 * 1024 - 1) == "1024.0 KB"


def test_format_file_size_megabytes():
    from click.utils import format_file_size

    assert format_file_size(1024 * 1024) == "1.0 MB"
    assert format_file_size(int(1.5 * 1024 * 1024)) == "1.5 MB"
    assert format_file_size(1024 * 1024 * 1024 - 1) == "1024.0 MB"


def test_format_file_size_gigabytes_and_larger():
    from click.utils import format_file_size

    assert format_file_size(1024 * 1024 * 1024) == "1.0 GB"
    assert format_file_size(1024**4) == "1.0 TB"
    assert format_file_size(1024**5) == "1.0 PB"
    assert format_file_size(1024**6) == "1.0 EB"


def test_format_file_size_very_large():
    from click.utils import format_file_size

    # Larger than EB, should cap at EB
    huge = 1024**7 * 5
    assert format_file_size(huge) == "5120.0 EB"


def test_format_file_size_negative_raises():
    from click.utils import format_file_size

    with pytest.raises(ValueError, match="non-negative"):
        format_file_size(-1)
    with pytest.raises(ValueError, match="non-negative"):
        format_file_size(-1024)


def test_format_file_size_exact_boundaries():
    from click.utils import format_file_size

    # Exact boundaries between units
    assert format_file_size(1024) == "1.0 KB"
    assert format_file_size(1024 * 1024) == "1.0 MB"
    assert format_file_size(1024 * 1024 * 1024) == "1.0 GB"
