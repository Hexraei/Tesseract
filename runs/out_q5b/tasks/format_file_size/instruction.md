Add a new utility function `format_file_size(bytes: int) -> str` to `click.utils` that converts a byte count into a human-readable string using binary (1024-based) units. The function should:
- Accept a non-negative integer number of bytes
- Return a string like "1.2 MB", "512 KB", "3 GB", etc.
- Use units: B, KB, MB, GB, TB, PB, EB (powers of 1024)
- Show one decimal place for values >= 1 KB, but no decimal for bytes
- Handle edge cases: 0 bytes returns "0 B", very large values use the largest unit
- Raise `ValueError` for negative input

The function should be placed near `format_filename` in `utils.py` since they are related formatting utilities.
