Add a new public function `split_option_args(args)` in `src/click/utils.py` that takes an iterable of command-line tokens and splits any `--opt=value` or `-o=value` forms into separate `('--opt', 'value')` or `('-o', 'value')` pairs, leaving other tokens unchanged.

Behavior:
- For each token in the input iterable:
  - If the token matches `--<name>=<value>` (long option with equals), yield two tokens: `--<name>` and `<value>`
  - If the token matches `-<single_char>=<value>` (short option with equals), yield two tokens: `-<single_char>` and `<value>`
  - Otherwise, yield the token unchanged
- The function returns a list of the resulting tokens.
- Empty value after `=` is allowed (e.g., `--opt=` yields `('--opt', '')`).
- Only the first `=` is treated as the separator; additional `=` characters remain in the value.
- Short options combined without `=` (e.g., `-abc`) are NOT split; only the `-x=value` form is handled.
- The function does not validate whether the option names are known to Click; it purely splits on the syntactic pattern.

Example:
```python
split_option_args(['--name=John', '-o=output.txt', 'arg', '--flag'])
# Returns ['--name', 'John', '-o', 'output.txt', 'arg', '--flag']
```
