Add an optional `description` field to `CompletionItem` for rich shell completions (fish, zsh). The field stores a human-readable description shown alongside the completion value. Add a new method `ShellComplete.format_completion_with_desc` that formats a completion item including its description; the default implementation delegates to `format_completion` (ignoring description). Subclasses for fish and zsh will override this to emit description metadata, while bash and powershell inherit the default and ignore it gracefully.

Changes:
1. `CompletionItem.__slots__` adds `"description"`.
2. `CompletionItem.__init__` accepts `description: str | None = None` and stores it as `self.description`.
3. `CompletionItem` docstring documents the new parameter.
4. `ShellComplete.format_completion_with_desc` is a new method inserted before `complete()`; it takes a `CompletionItem[str]` and returns a formatted string, defaulting to `self.format_completion(item)`.
