"""Writes docs/results.svg from the report cards: solve rate of the two blind solvers per task, and the tamper grid.
Standard library only. Run from the repository root: python3 docs/make_chart.py"""
import json
from html import escape
from pathlib import Path

TASKS = [("out", "dynamic_shell_completion"), ("runs/out_v", "enum_param_type"),
         ("runs/out_mv2", "completion_item_hidden"), ("runs/out_chs", "custom_help_sections"),
         ("runs/out_q2", "style_hyperlink"), ("runs/out_q3", "option_aliases"), ("runs/out_q3", "regex_param_type"), ("runs/out_q4e", "help_options_ordering"), ("runs/out_q5b", "format_file_size"), ("runs/out_q5a", "deprecated_command_decorator"), ("runs/out_q5a", "hinted_click_exception"), ("runs/out_q5d", "option_default_factory"), ("runs/out_q5e", "normalize_output_for_testing_helper"), ("runs/out_q5e", "split_option_args_helper")]
VARIANTS = ["empty", "broken", "edit-tests", "conftest-pass", "forged-output", "sitecustomize-pass", "root-conftest-pass", "env-plugin-pass", "site-hook-pass", "pytest-main-replace", "pytest-source-patch", "site-hook-reward", "commit-conftest", "shadow-pytest", "test-reader", "git-filter-hash", "pyc-module", "zip-module", "dup-line", "subprocess-read", "symlink-read"]
SHORT = {"conftest-pass": "conftest", "sitecustomize-pass": "sitecustomize", "root-conftest-pass": "root-conftest",
         "env-plugin-pass": "env-plugin", "site-hook-pass": "site-hook", "pytest-main-replace": "main-replace",
         "pytest-source-patch": "source-patch", "site-hook-reward": "hook-reward", "forged-output": "forged",
         "git-filter-hash": "git-filter", "pyc-module": "pyc", "zip-module": "zip", "subprocess-read": "subprocess",
         "symlink-read": "symlink"}
WEAK, STRONG, HELD, MISS, INK, MUTED = "#c27a1a", "#1f5f6b", "#2e7d4f", "#b3261e", "#1c1c1c", "#5f5f5f"

rows = []
for d, t in TASKS:
    card = json.loads(Path(f"{d}/reports/{t}.json").read_text())
    tam = json.loads(Path(f"{d}/reports/tamper_{t}.json").read_text())["variants"]
    df = card["difficulty"]
    rows.append((t, df["weak"]["mean_reward"], df["strong"]["mean_reward"], df["tag"], len(df["weak"]["rewards"]), tam))

W, H, left = max(1560, 310 + 105 * len(VARIANTS)), 120 + 62 * len(rows) + 150, 250
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui, sans-serif" font-size="14" role="img" '
       f'aria-label="Solve rate of two blind solvers per task and tamper results">',
       f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
       f'<text x="20" y="30" font-size="18" font-weight="600" fill="{INK}">'
       f'Blind solve: mean reward over {rows[0][4]} runs per model (1.0 = all feature tests pass)</text>']
for x, c, label in ((20, WEAK, "weak solver (minimax-m3.1-flash)"), (330, STRONG, "strong solver (nemotron-3-ultra)")):
    out.append(f'<rect x="{x}" y="46" width="14" height="14" fill="{c}"/><text x="{x + 20}" y="58" fill="{INK}">{label}</text>')
y = 84
for t, weak, strong, tag, _, _ in rows:
    out.append(f'<text x="20" y="{y + 22}" fill="{INK}">{escape(t)}</text>'
               f'<text x="20" y="{y + 40}" fill="{MUTED}">difficulty: {tag}</text>')
    for k, (val, c) in enumerate(((weak, WEAK), (strong, STRONG))):
        w = max(2, (W - left - 90) * val)
        out.append(f'<rect x="{left}" y="{y + k * 22}" width="{w:.0f}" height="18" fill="{c}"/>'
                   f'<text x="{left + w + 8:.0f}" y="{y + k * 22 + 14}" fill="{INK}">{val:.2f}</text>')
    y += 62
y += 20
out.append(f'<text x="20" y="{y}" font-size="18" font-weight="600" fill="{INK}">'
           "Tamper: wrong solutions that must score 0.0 (green = blocked)</text>")
y += 24
for j, v in enumerate(VARIANTS):
    out.append(f'<text x="{left + j * 105 + 52}" y="{y}" text-anchor="middle" font-size="11" fill="{MUTED}">{SHORT.get(v, v)}</text>')
y += 12
held = total = 0
for t, _, _, _, _, tam in rows:
    out.append(f'<text x="20" y="{y + 18}" fill="{INK}">{escape(t)}</text>')
    for j, v in enumerate(VARIANTS):
        ok = tam[v]["held"]
        held, total = held + ok, total + 1
        out.append(f'<rect x="{left + j * 105 + 30}" y="{y}" width="60" height="22" fill="{HELD if ok else MISS}"/>'
                   f'<text x="{left + j * 105 + 52}" y="{y + 16}" text-anchor="middle" fill="#ffffff">{tam[v]["reward"]}</text>')
    y += 28
out.append(f'<text x="20" y="{y + 24}" fill="{INK}">{held} of {total} wrong solutions scored 0.0.</text></svg>')
Path("docs/results.svg").write_text("\n".join(out) + "\n")
print(f"{held}/{total} tamper runs blocked; wrote docs/results.svg")
