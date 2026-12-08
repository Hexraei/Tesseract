Add `yes_choices` and `no_choices` keyword arguments to `click.confirm`, each accepting an iterable of strings (default `('y', 'yes')` and `('n', 'no')`). The prompt displays the first item of each as the hint (e.g., `[Y/n]`), and input is matched case-insensitively against the full sets. This supports localized or domain-specific confirmations (e.g., `['o', 'oui']` / `['n', 'non']`) without subclassing.

The function signature becomes:
```python
def confirm(
    text: str,
    default: bool | None = False,
    abort: bool = False,
    prompt_suffix: str = ": ",
    show_default: bool = True,
    err: bool = False,
    yes_choices: Iterable[str] = ("y", "yes"),
    no_choices: Iterable[str] = ("n", "no"),
) -> bool:
```

Behavior:
- `yes_choices` and `no_choices` default to `('y', 'yes')` and `('n', 'no')` for backward compatibility.
- The prompt hint uses the first item of each iterable (e.g., `yes_choices=('o', 'oui')` shows `o` in the hint).
- The hint capitalizes the first character of the default choice (e.g., `[O/n]` when default=True, `[o/N]` when default=False, `[o/n]` when default=None).
- User input is stripped, lowercased, and matched against the lowercased choice sets.
- Empty input returns `default` if not `None`; otherwise reprompts with "Error: invalid input".
- `abort=True` raises `Abort` on a negative answer.
- Invalid input shows "Error: invalid input" and reprompts.

Example:
```python
click.confirm("Continuer?", yes_choices=("o", "oui"), no_choices=("n", "non"))
# Prompt: "Continuer? [o/n]: "
click.confirm("Proceed?", default=True, yes_choices=("y", "yes"), no_choices=("n", "no"))
# Prompt: "Proceed? [Y/n]: "
```
