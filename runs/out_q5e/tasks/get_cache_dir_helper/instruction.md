Add a `get_cache_dir(app_name, *, force_posix=False)` function to `click.utils` that returns a platform-appropriate cache directory following the XDG Base Directory Specification:
- On Linux: `$XDG_CACHE_HOME` or `~/.cache`
- On macOS: `~/Library/Caches`
- On Windows: `%LOCALAPPDATA%\Cache`

The function mirrors `get_app_dir` but targets cache storage. The `force_posix` keyword-only argument forces `~/.cache/<posixified-app-name>` on any POSIX system. The app name is posixified (lowercased, spaces replaced with dashes) on POSIX systems unless `force_posix=False` on macOS where the original name is used under `~/Library/Caches`.
