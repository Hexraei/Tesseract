Add a `mixin_stdin` method to `CliRunner` that returns a context manager. Inside the context, writes to the yielded file-like object are captured and used as stdin for the next `invoke()` call that does not explicitly provide an `input` argument. The mixin stdin is consumed after one invocation. Original stdin behavior (empty or explicit input) is restored afterward. This enables testing interactive prompts without threading.

The method signature: `mixin_stdin(self) -> contextlib.Iterator[io.BytesIO]`.

Behavior:
- `with runner.mixin_stdin() as stdin:` yields a `BytesIO` buffer.
- Writes to `stdin` (e.g., `stdin.write(b"data")`) are accumulated.
- On context exit, the accumulated bytes are stored on the runner.
- The next `runner.invoke(cli, ...)` call with `input=None` uses those bytes as stdin.
- After that invocation, the mixin is cleared.
- Explicit `input` argument to `invoke` takes precedence over mixin stdin.
- Multiple writes are concatenated.
- If no `invoke` occurs, the mixin remains until the next `invoke` or next `mixin_stdin` context.

Example:
```python
runner = CliRunner()
with runner.mixin_stdin() as stdin:
    stdin.write(b"yes\n")
result = runner.invoke(cli, ["confirm"])  # receives "yes\n" as stdin
```
