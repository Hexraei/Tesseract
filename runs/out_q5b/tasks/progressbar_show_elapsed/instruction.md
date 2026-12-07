Add a `show_elapsed` boolean parameter to ProgressBar and a `format_elapsed` method to display elapsed time alongside ETA and progress.

Changes:
1. Add `show_elapsed: bool = False` parameter to `ProgressBar.__init__`.
2. Store `self.show_elapsed = show_elapsed` in `__init__`.
3. Add `ProgressBar.format_elapsed() -> str` method that returns formatted elapsed time (e.g., "00:00:05" or "1d 01:02:03") since the progress bar started, or empty string if not started.
4. Modify `ProgressBar.format_progress_line()` to include elapsed time in the info section when `show_elapsed=True` and the bar has started.

Behavior:
- `show_elapsed` defaults to False for backward compatibility.
- Elapsed time is shown in the progress line info bits, after ETA (if shown).
- `format_elapsed()` returns empty string if `start_time` is not set.
- Time format matches `format_eta()`: "HH:MM:SS" for under 24 hours, "Nd HH:MM:SS" for days.
- No error messages; the feature is purely additive.
