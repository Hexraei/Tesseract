<instruction.md text:
Add dynamic shell completion capabilities to Click by introducing `CompletionContext` and `DynamicCompleter` (or accepting dynamic completion callbacks taking a `CompletionContext`).

### `CompletionContext`
`click.shell_completion.CompletionContext` encapsulates state about the partially parsed CLI invocation during completion resolution.

Attributes / Properties:
- `ctx: Context`: The Click `Context` object for the current command.
- `args: list[str]`: The raw command-line arguments preceding the incomplete value.
- `incomplete: str`: The string currently being completed.
- `param: Parameter | None`: The parameter object being completed, if applicable.
- `params: dict[str, t.Any]`: A dictionary mapping parameter names to their parsed/resolved values so far from `ctx.params`.

### Completion Callback Signature & Dynamic Completer Support
When a parameter is constructed with `shell_complete`, the callback can optionally accept either:
1. `(ctx, param, incomplete)` (the traditional 3-arg signature).
2. `(comp_ctx)` where `comp_ctx` is a `CompletionContext` instance.
3. Or a callback decorated with or inheriting from `DynamicCompleter`.

Specifically:
- `click.shell_completion.DynamicCompleter` is a class or callable wrapper. Calling or invoking a parameter's custom `shell_complete` callback should check if the callback takes a `CompletionContext` (e.g. via inspection or if it's an instance/subclass of `DynamicCompleter` or has dynamic signature).
- If the custom completion function takes 1 argument (or is a `DynamicCompleter`), Click passes a single `CompletionContext` instance to it.
- If it takes 3 arguments (or standard parameter shell completion signature `(ctx, param, incomplete)`), Click passes `(ctx, param, incomplete)`.

The `CompletionContext` is created during `ShellComplete.get_completions` and passed down or instantiated when resolving completions.

`CompletionItem` objects returned by completers (dynamic or static) remain standard `CompletionItem` objects. If string values are returned, Click converts them to `CompletionItem` objects as before.

### Example usage:

```python
import click
from click.shell_completion import CompletionContext, CompletionItem

def complete_files(comp_ctx: CompletionContext):
    # comp_ctx.params contains already parsed values, e.g. comp_ctx.params.get("dir")
    target_dir = comp_ctx.params.get("dir") or "."
    return [CompletionItem(f"{target_dir}/file1.txt"), CompletionItem(f"{target_dir}/file2.txt")]

@click.command()
@click.option("--dir", type=str)
@click.argument("file", shell_complete=complete_files)
def cli(dir, file):
    pass
```
>
