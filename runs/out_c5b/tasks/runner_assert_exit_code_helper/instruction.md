Add a new method `assert_success` to `click.testing.Result`.

```python
result = runner.invoke(cli, ["--help"])
result.assert_success()
```

Behaviour:

- `Result.assert_success(check_stderr: bool = False) -> None` asserts that the invoked command exited with status code `0`.
- If the exit code is not `0`, it raises an `AssertionError` whose message contains the exit code and the full captured stdout and stderr, so failures are easy to debug.
- If `check_stderr` is `True`, it additionally asserts that the captured standard error is empty. If standard error is not empty, it raises an `AssertionError` whose message contains the full captured stdout and stderr.
- If the exit code is `0` and (when requested) standard error is empty, the method returns `None` and raises nothing.
- The method is backwards compatible: existing `Result` attributes and behaviour are unchanged.
