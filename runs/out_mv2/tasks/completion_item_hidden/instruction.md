Add support for hidden shell completion items.

`click.shell_completion.CompletionItem` gains a new public boolean attribute `hidden`.

- `CompletionItem(value, type="plain", help=None, **kwargs)` keeps its current signature and behaviour.
- The new attribute `hidden` is a real attribute (not stored in the arbitrary `kwargs` info dict) and defaults to `False`.
- `hidden` may be passed as a keyword argument to the constructor: `CompletionItem("value", hidden=True)` creates an item whose `hidden` attribute is `True`.
- `hidden` must not be stored in the arbitrary metadata dict, so `CompletionItem("value", hidden=True)._info` must not contain the key `"hidden"`.
- `CompletionItem.hidden` is a documented public attribute; it is not resolved through `__getattr__`, so accessing `hidden` on an item always returns a bool.

`ShellComplete.complete()` must suppress hidden items from the output it produces. It calls `get_completion_args()`, then `get_completions(args, incomplete)`, then formats each item with `format_completion(item)` and joins the results with newlines. Items whose `hidden` attribute is truthy must be skipped entirely, so they do not appear in the returned string at all. Non-hidden items are formatted and included exactly as before.

Example:

```python
from click.shell_completion import CompletionItem

item = CompletionItem("value", hidden=True)
assert item.hidden is True
assert CompletionItem("value").hidden is False
```

`ShellComplete.get_completions()` is unchanged and still returns all items, including hidden ones; only the final output of `complete()` filters them out.
