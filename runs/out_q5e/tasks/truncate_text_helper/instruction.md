Add a `truncate_text(text, width, ellipsis='...')` helper function to `click.utils` that truncates a string to a given visual width, correctly handling wide Unicode characters (East Asian Width) and grapheme clusters. The function returns the original string if it fits within the available width (width minus ellipsis width), otherwise it cuts at the nearest grapheme boundary before the available width limit and appends the ellipsis. The ellipsis itself counts toward the width budget. If the width is too small to fit even the ellipsis, return the ellipsis truncated to the width.

Behavior details:
- Visual width: ASCII characters and most Latin scripts have width 1. East Asian Wide (W) and Fullwidth (F) characters have width 2. Other characters (including combining marks) have width 0 or 1 per Unicode standard.
- Grapheme clusters: A base character followed by combining marks should be kept together. For simplicity, treat any character with combining class > 0 as part of the previous grapheme cluster.
- The function signature: `def truncate_text(text: str, width: int, ellipsis: str = '...') -> str`
- Edge cases: width <= 0 returns empty string; ellipsis longer than width returns ellipsis truncated to width; empty text returns empty string.

Usage example:
```python
from click.utils import truncate_text
truncate_text("hello world", 8)           # "hello..."
truncate_text("こんにちは", 6)             # "こ..." (each char width 2)
truncate_text("café", 3)                  # "..." (é is one grapheme, width 1)
truncate_text("a\u0301bc", 3)             # "..." (a + combining acute = 1 grapheme)
```
