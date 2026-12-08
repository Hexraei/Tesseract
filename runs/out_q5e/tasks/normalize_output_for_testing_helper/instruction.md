Add a new public function `normalize_output_for_testing(text, *, strip_ansi=True, normalize_line_endings=True, collapse_spaces=False)` to `click.utils`. It takes a string and returns a normalized string suitable for stable snapshot testing of CLI output.

Behavior:
- If `strip_ansi=True` (default), remove ANSI escape sequences (CSI, OSC, etc.) using the existing `strip_ansi` helper.
- If `normalize_line_endings=True` (default), convert all `\r\n` and `\r` to `\n`.
- If `collapse_spaces=True` (default False), collapse any run of whitespace characters (spaces, tabs, newlines) into a single space, and strip leading/trailing whitespace.
- The function must accept `str` input; if `bytes` are passed, decode as UTF-8 with replacement characters (reuse `make_str` logic).
- Return the processed `str`.

The function is intended for test code that captures `CliRunner().invoke(...).output` and wants deterministic assertions across platforms and color modes.
