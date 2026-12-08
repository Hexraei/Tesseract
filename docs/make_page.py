"""Writes docs/index.html, a static self-contained results page, from the report cards and tamper results.
Standard library only. Run from the repository root: python3 docs/make_page.py"""
import json
from html import escape
from pathlib import Path

TASKS = [("out", "dynamic_shell_completion"), ("runs/out_v", "enum_param_type"),
         ("runs/out_mv2", "completion_item_hidden"), ("runs/out_chs", "custom_help_sections"),
         ("runs/out_q2", "style_hyperlink"), ("runs/out_q3", "option_aliases"), ("runs/out_q3", "regex_param_type"),
         ("runs/out_q4e", "help_options_ordering"), ("runs/out_q5b", "format_file_size"),
         ("runs/out_q5a", "deprecated_command_decorator"), ("runs/out_q5a", "hinted_click_exception"),
         ("runs/out_q5d", "option_default_factory"), ("runs/out_q5e", "normalize_output_for_testing_helper"),
         ("runs/out_q5e", "split_option_args_helper")]


def load(p):
    return json.loads(Path(p).read_text())


def bar(v, cls):
    return f'<span class="bar"><i class="{cls}" style="width:{round(v * 100)}%"></i></span> {v:.2f}'


rows, held_total, var_total = [], 0, 0
for d, t in TASKS:
    c, dk, tm = load(f"{d}/reports/{t}.json"), load(f"{d}/reports/docker_{t}.json"), load(f"{d}/reports/tamper_{t}.json")
    m, df = c["mutation"], c["difficulty"]
    held = sum(v["held"] for v in tm["variants"].values())
    held_total += held
    var_total += len(tm["variants"])
    oracle = ", ".join(str(o["reward"]) for o in dk["oracle_runs"])
    rows.append(f"<tr><td>{escape(t)}</td><td>{escape(c['category'].replace('_', ' '))}</td>"
                f"<td>{m['killed']}/{m['mutants']}</td><td>{dk['nop']['reward']}</td><td>{oracle}</td>"
                f"<td>{bar(df['weak']['mean_reward'], 'w')}</td><td>{bar(df['strong']['mean_reward'], 's')}</td>"
                f"<td>{escape(df['tag'])}</td><td>{held}/{len(tm['variants'])}</td></tr>")
cats = len({load(f"{d}/reports/{t}.json")["category"] for d, t in TASKS})

html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tesseract: results</title>
<style>
body{{font:15px/1.5 system-ui,sans-serif;margin:0 auto;max-width:1180px;padding:24px;color:#1c1c1c}}
h1{{margin:0 0 4px}} .sub{{color:#5f5f5f;margin:0 0 20px}}
.k{{display:flex;flex-wrap:wrap;gap:12px;margin:16px 0}} .k div{{border:1px solid #ddd;border-radius:8px;padding:10px 16px}}
.k b{{display:block;font-size:26px}} table{{border-collapse:collapse;width:100%;font-size:13px}}
th,td{{border-bottom:1px solid #e5e5e5;padding:6px 8px;text-align:left;white-space:nowrap}} th{{background:#f6f6f6}}
.bar{{display:inline-block;width:70px;height:9px;background:#eee;vertical-align:middle}} .bar i{{display:block;height:9px}}
.w{{background:#c27a1a}} .s{{background:#1f5f6b}} .scroll{{overflow-x:auto}} img{{max-width:100%}} li{{margin:4px 0}}
</style></head><body>
<h1>Tesseract</h1>
<p class="sub">Verified feature-development tasks for <code>pallets/click</code> 8.5.1, in Harbor format. Generated from the report cards by <code>docs/make_page.py</code>.</p>
<div class="k"><div><b>{len(TASKS)}</b>tasks pass every gate</div><div><b>{cats}</b>categories</div>
<div><b>{held_total}/{var_total}</b>wrong solutions scored 0.0</div><div><b>0.0 / 1.0</b>nop / oracle on all {len(TASKS)}</div></div>
<div class="scroll"><table><tr><th>Task</th><th>Category</th><th>Mutants killed</th><th>nop</th><th>oracle (3 runs)</th>
<th>Weak solver</th><th>Strong solver</th><th>Difficulty</th><th>Tamper blocked</th></tr>
{chr(10).join(rows)}</table></div>
<h2>Solve rates and tamper grid</h2><img src="results.svg" alt="Solve rates and tamper results">
<h2>Read with care</h2><ul>
<li>Solver columns are the mean reward over 3 runs per model, a small sample, so difficulty tags are rough.</li>
<li>The strong solver often scores below the weak one; part of that is edit format (edits that do not apply), not task difficulty.</li>
<li><code>option_default_factory</code> has only 3 mutants, so its 3/3 says little.</li>
<li>A solution running as root can replace the interpreter or system tools; this is not stopped (<code>docs/DESIGN.md</code>).</li>
<li>Only click was run end to end. Every dropped candidate and its reason is in <code>REPORT.md</code>.</li></ul>
</body></html>
"""
Path("docs/index.html").write_text(html, encoding="utf-8")
print(f"docs/index.html written: {len(TASKS)} tasks, {cats} categories, tamper {held_total}/{var_total}")
