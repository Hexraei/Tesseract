import os
import sys
import pytest
from unittest.mock import patch


def test_get_cache_dir_windows(monkeypatch):
    from click.utils import get_cache_dir, WIN

    with patch("click.utils.WIN", True):
        monkeypatch.setenv("LOCALAPPDATA", r"C:\Users\Test\AppData\Local")
        path = get_cache_dir("My App")
        assert path == r"C:\Users\Test\AppData\Local\Cache\My App"


def test_get_cache_dir_windows_no_localappdata(monkeypatch):
    from click.utils import get_cache_dir

    with patch("click.utils.WIN", True):
        monkeypatch.delenv("LOCALAPPDATA", raising=False)
        with patch("os.path.expanduser", return_value=r"C:\Users\Test"):
            path = get_cache_dir("My App")
            assert path == r"C:\Users\Test\Cache\My App"


def test_get_cache_dir_macos(monkeypatch):
    from click.utils import get_cache_dir

    with patch("sys.platform", "darwin"):
        with patch("os.path.expanduser", return_value="/Users/test"):
            path = get_cache_dir("My App")
            assert path == "/Users/test/Library/Caches/My App"


def test_get_cache_dir_linux(monkeypatch):
    from click.utils import get_cache_dir

    with patch("sys.platform", "linux"):
        monkeypatch.delenv("XDG_CACHE_HOME", raising=False)
        with patch("os.path.expanduser", return_value="/home/test"):
            path = get_cache_dir("My App")
            assert path == "/home/test/.cache/my-app"


def test_get_cache_dir_linux_xdg_cache_home(monkeypatch):
    from click.utils import get_cache_dir

    with patch("sys.platform", "linux"):
        monkeypatch.setenv("XDG_CACHE_HOME", "/custom/cache")
        path = get_cache_dir("My App")
        assert path == "/custom/cache/my-app"


def test_get_cache_dir_force_posix_on_linux(monkeypatch):
    from click.utils import get_cache_dir

    with patch("sys.platform", "linux"):
        monkeypatch.setenv("XDG_CACHE_HOME", "/custom/cache")
        with patch("os.path.expanduser", return_value="/home/test"):
            path = get_cache_dir("My App", force_posix=True)
            assert path == "/home/test/.cache/my-app"


def test_get_cache_dir_force_posix_on_macos(monkeypatch):
    from click.utils import get_cache_dir

    with patch("sys.platform", "darwin"):
        with patch("os.path.expanduser", return_value="/Users/test"):
            path = get_cache_dir("My App", force_posix=True)
            assert path == "/Users/test/.cache/my-app"


def test_get_cache_dir_posixifies_name(monkeypatch):
    from click.utils import get_cache_dir

    with patch("sys.platform", "linux"):
        monkeypatch.delenv("XDG_CACHE_HOME", raising=False)
        with patch("os.path.expanduser", return_value="/home/test"):
            path = get_cache_dir("Foo Bar Baz")
            assert path == "/home/test/.cache/foo-bar-baz"


def test_get_cache_dir_returns_string():
    from click.utils import get_cache_dir

    # Smoke test on current platform - just verify it returns a string path
    path = get_cache_dir("TestApp")
    assert isinstance(path, str)
    assert "TestApp" in path or "testapp" in path.lower()
