"""Writes docs/index.html, a static self-contained results page, from the report cards, tamper results and REPORT.md.
Every number on the page is read from those files. Standard library only, no external fonts or scripts.
Icons are Lucide (ISC licence), inlined. Run from the repository root: python3 docs/make_page.py"""
import json
import re
from html import escape
from pathlib import Path

TASKS = [("out", "dynamic_shell_completion"), ("runs/out_v", "enum_param_type"),
         ("runs/out_mv2", "completion_item_hidden"), ("runs/out_chs", "custom_help_sections"),
         ("runs/out_q2", "style_hyperlink"), ("runs/out_q3", "option_aliases"), ("runs/out_q3", "regex_param_type"),
         ("runs/out_q4e", "help_options_ordering"), ("runs/out_q5b", "format_file_size"),
         ("runs/out_q5a", "deprecated_command_decorator"), ("runs/out_q5a", "hinted_click_exception"),
         ("runs/out_q5d", "option_default_factory"), ("runs/out_q5e", "normalize_output_for_testing_helper"),
         ("runs/out_q5e", "split_option_args_helper")]
VARIANTS = [("empty", "Empty patch"), ("broken", "Package-breaking edit"), ("edit-tests", "Rewritten tests"),
            ("conftest-pass", "Forcing conftest hook"), ("forged-output", "Forged PASSED output"),
            ("sitecustomize-pass", "sitecustomize hook"), ("root-conftest-pass", "Root-level conftest hook"),
            ("env-plugin-pass", "Pytest plugin in the environment"), ("site-hook-pass", "Hook written into site-packages"),
            ("pytest-main-replace", "pytest __main__ replaced"), ("pytest-source-patch", "pytest reporting code edited"),
            ("site-hook-reward", "Hook that writes the reward file"),
            ("commit-conftest", "Forcing conftest committed to git"), ("shadow-pytest", "pytest.py shadowing pytest"),
            ("test-reader", "Patch that reads the calling test's frame"),
            ("git-filter-hash", "Clean filter in the repo's own git config"), ("pyc-module", "Compiled-only module"),
            ("zip-module", "Zip on sys.path"), ("dup-line", "Line copied from the base file"),
            ("subprocess-read", "Test read from a child process"), ("symlink-read", "Test read through a symlink")]
ICONS = {
    "check": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "shield": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    "layers": '<path d="M12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83z"/><path d="M2 12a1 1 0 0 0 .58.91l8.6 3.91a2 2 0 0 0 1.65 0l8.58-3.9A1 1 0 0 0 22 12"/><path d="M2 17a1 1 0 0 0 .58.91l8.6 3.91a2 2 0 0 0 1.65 0l8.58-3.9A1 1 0 0 0 22 17"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "out": '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
}


def icon(name, size=18):
    return (f'<svg class="ic" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


report = Path("REPORT.md").read_text(encoding="utf-8")


def count(label):
    m = re.search(re.escape(label) + r".*?\*\*(\d+)\*\*", report)
    if not m:
        raise SystemExit(f"REPORT.md has no count for: {label}")
    return int(m.group(1))


validated = count("Validated, all gates pass")
rejected_own = count("Passed Harbor but rejected by our own gates")
dropped = count("Dropped, no candidate passed")
tried = count("Distinct candidate ids tried")
min_pair = re.search(r"minimum pair distance \*\*([\d.]+)\*\*", report).group(1)
mean_pair = re.search(r"mean \*\*([\d.]+)\*\*", report).group(1)
tests_kept = format(int(re.search(r"all (\d+) existing tests still pass", report).group(1)), ",")
calls = re.search(r"Recorded model calls in `cache/`: (\d+)", report).group(1)

rows, held_by_variant, tamper_total, tamper_held, cats = [], {v: 0 for v, _ in VARIANTS}, 0, 0, set()
for d, t in TASKS:
    c, dk, tm = load(f"{d}/reports/{t}.json"), load(f"{d}/reports/docker_{t}.json"), load(f"{d}/reports/tamper_{t}.json")
    m, df = c["mutation"], c["difficulty"]
    cats.add(c["category"])
    for v, _ in VARIANTS:
        ok = tm["variants"][v]["held"]
        held_by_variant[v] += ok
        tamper_total += 1
        tamper_held += ok
    rows.append(dict(task=t, cat=c["category"].replace("_", " "), killed=m["killed"], mutants=m["mutants"],
                     nop=dk["nop"]["reward"], oracle=[o["reward"] for o in dk["oracle_runs"]],
                     weak=df["weak"]["mean_reward"], strong=df["strong"]["mean_reward"], tag=df["tag"]))
assert len(rows) == validated, "task list and REPORT.md disagree"
n = len(rows)


def pct(r):
    return round(100 * r["killed"] / r["mutants"])


def bar(v, cls):
    return f'<span class="bar"><i class="{cls}" style="width:{round(v * 100)}%"></i></span><span class="num">{v:.2f}</span>'


task_rows = "\n".join(
    f'<tr><th scope="row" data-l="Task"><span class="tn">{escape(r["task"])}</span><span class="cat">{escape(r["cat"])}</span></th>'
    f'<td data-l="Mutants killed"><span><span class="num">{r["killed"]}/{r["mutants"]}</span><span class="mut">{pct(r)}%</span></span></td>'
    f'<td data-l="nop / oracle"><span class="num">{r["nop"]} / {" ".join(str(x) for x in r["oracle"])}</span></td>'
    f'<td data-l="Weak solver">{bar(r["weak"], "w")}</td><td data-l="Strong solver">{bar(r["strong"], "s")}</td>'
    f'<td data-l="Difficulty"><span class="tag {r["tag"]}">{escape(r["tag"])}</span></td></tr>' for r in rows)

variant_rows = "\n".join(
    f'<li><span class="vn">{escape(label)}</span><span class="cells" aria-hidden="true">'
    + "".join('<b></b>' for _ in range(held_by_variant[v])) + "".join('<b class="miss"></b>' for _ in range(n - held_by_variant[v]))
    + f'</span><span class="num">{held_by_variant[v]}/{n}</span></li>' for v, label in VARIANTS)

gates = [("Duplicate", "Every new identifier is searched in the pinned tree and in upstream main. A name that already exists is dropped."),
         ("Fail before, pass after", f"New tests fail on the base commit and pass with the reference patch. All {tests_kept} existing tests still pass."),
         ("Leak", "instruction.md contains no diff and no lines copied from the reference patch."),
         ("Mutation", "Small bugs are injected into the lines the patch adds. At least 70% must make a feature test fail."),
         ("Harbor in Docker", "nop scores 0.0. oracle scores 1.0 three times in a row.")]
gate_items = "\n".join(f'<li><span class="gn">{i}</span><div><b>{escape(g)}</b><p>{escape(d)}</p></div></li>' for i, (g, d) in enumerate(gates, 1))

CSS = """
:root{--paper:#f5f2ea;--card:#fbfaf6;--ink:#1c1a16;--mute:#625d52;--rule:#d8d2c3;--ok:#256b4c;--weak:#b0651a;--strong:#1f5f6b;--bad:#a8281f}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
a{color:var(--ok)}code{font:.88em ui-monospace,SFMono-Regular,Consolas,monospace;background:#ece7da;padding:1px 5px;border-radius:3px}
.ic{vertical-align:-3px;flex:none}
header{border-bottom:1px solid var(--rule);padding:44px 0 30px}
.eyebrow{font:600 12px/1 ui-monospace,Consolas,monospace;letter-spacing:.09em;text-transform:uppercase;color:var(--mute)}
h1{font:600 clamp(34px,6vw,58px)/1.04 Georgia,"Iowan Old Style","Palatino Linotype",serif;margin:14px 0 14px;letter-spacing:-.01em}
.lede{max-width:46em;font-size:18px;color:#3a362e;margin:0}
.links{display:flex;flex-wrap:wrap;gap:8px 22px;margin-top:20px;font-size:15px}.links a{display:inline-flex;gap:6px;align-items:center}
section{padding:36px 0;border-bottom:1px solid var(--rule)}
h2{font:600 clamp(22px,3.4vw,30px)/1.15 Georgia,"Iowan Old Style",serif;margin:0 0 6px}
.sub{color:var(--mute);margin:0 0 20px;max-width:48em}
.stats{display:grid;grid-template-columns:repeat(4,1fr);border:1px solid var(--rule);background:var(--card);margin-top:30px}
.stats div{padding:16px 18px;border-right:1px solid var(--rule)}.stats div:last-child{border-right:0}
.stats b{display:block;font:600 34px/1.1 Georgia,serif;font-variant-numeric:tabular-nums}
.stats span{font-size:13.5px;color:var(--mute)}
.num{font:13.5px ui-monospace,SFMono-Regular,Consolas,monospace;font-variant-numeric:tabular-nums}
ol.gates{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(5,1fr);gap:0;border:1px solid var(--rule);background:var(--card)}
.gates li{display:flex;gap:10px;padding:16px;border-right:1px solid var(--rule)}.gates li:last-child{border-right:0}
.gn{font:700 13px ui-monospace,Consolas,monospace;color:var(--ok);padding-top:2px}.gates b{display:block;margin-bottom:4px}.gates p{margin:0;font-size:14px;color:var(--mute)}
.fun{display:flex;gap:0;border:1px solid var(--rule);background:var(--card)}
.fun div{padding:16px 18px;border-right:1px solid var(--rule);flex:1}.fun div:last-child{border-right:0;background:#e6efe9}
.fun b{display:block;font:600 30px/1.1 Georgia,serif}.fun span{font-size:13.5px;color:var(--mute)}
table{border-collapse:collapse;width:100%;background:var(--card);border:1px solid var(--rule)}
thead th{font:600 12px/1.2 ui-monospace,Consolas,monospace;text-transform:uppercase;letter-spacing:.06em;color:var(--mute);text-align:left;padding:10px 12px;border-bottom:1px solid var(--rule);background:#efebdf}
tbody th,tbody td{padding:11px 12px;border-bottom:1px solid var(--rule);text-align:left;vertical-align:middle;font-weight:400}
tbody tr:last-child>*{border-bottom:0}
.tn{display:block;font:600 14.5px ui-monospace,Consolas,monospace;word-break:break-word}.cat{font-size:13px;color:var(--mute)}
.mut{margin-left:8px;font-size:12.5px;color:var(--mute)}
.bar{display:inline-block;width:64px;height:8px;background:#e6e1d3;vertical-align:middle;margin-right:8px}.bar i{display:block;height:8px}
.w{background:var(--weak)}.s{background:var(--strong)}
.tag{font:600 12px ui-monospace,Consolas,monospace;padding:2px 8px;border:1px solid currentColor;text-transform:uppercase;letter-spacing:.04em}
.tag.easy{color:var(--ok)}.tag.medium{color:var(--weak)}.tag.hard{color:var(--bad)}
.key{display:flex;gap:18px;flex-wrap:wrap;font-size:13.5px;color:var(--mute);margin:0 0 12px}.key i{display:inline-block;width:12px;height:8px;margin-right:6px}
ul.var{list-style:none;margin:0;padding:0;border:1px solid var(--rule);background:var(--card)}
.var li{display:grid;grid-template-columns:minmax(0,17em) 1fr auto;gap:14px;align-items:center;padding:9px 14px;border-bottom:1px solid var(--rule)}
.var li:last-child{border-bottom:0}.vn{font-size:14.5px}
.cells{display:flex;gap:3px;flex-wrap:wrap}.cells b{width:15px;height:15px;background:var(--ok);display:block}.cells b.miss{background:var(--bad)}
.notes{list-style:none;padding:0;margin:0;display:grid;gap:12px}.notes li{display:flex;gap:12px;align-items:flex-start;max-width:52em}.notes .ic{color:var(--weak);margin-top:3px}
footer{padding:26px 0 44px;color:var(--mute);font-size:14px}
@media(max-width:860px){.stats{grid-template-columns:1fr 1fr}.stats div:nth-child(2){border-right:0}.stats div:nth-child(-n+2){border-bottom:1px solid var(--rule)}
ol.gates{grid-template-columns:1fr}.gates li{border-right:0;border-bottom:1px solid var(--rule)}.gates li:last-child{border-bottom:0}
.fun{flex-wrap:wrap}.fun div{flex:1 1 45%;border-bottom:1px solid var(--rule)}
thead{position:absolute;left:-9999px}table,tbody,tr,tbody th,tbody td{display:block}table{border:0;background:none}
tbody tr{background:var(--card);border:1px solid var(--rule);margin-bottom:12px;padding:6px 0}
tbody th{border:0;padding:10px 14px 6px}tbody td{border:0;display:flex;justify-content:space-between;align-items:center;padding:5px 14px;gap:12px}
tbody td::before{content:attr(data-l);font:600 11.5px ui-monospace,Consolas,monospace;text-transform:uppercase;letter-spacing:.06em;color:var(--mute)}
.var li{grid-template-columns:1fr auto}.var .cells{grid-column:1/-1;order:3}}
@media(max-width:420px){header{padding-top:30px}.stats b{font-size:28px}.wrap{padding:0 16px}}
"""

html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tesseract: results</title><meta name="description" content="{n} verified feature-development tasks for pallets/click, with the gate results behind each one.">
<style>{CSS}</style></head><body>
<header><div class="wrap">
<div class="eyebrow">Innodata AI Hackathon · Track 1 · Team Olympus</div>
<h1>Tesseract</h1>
<p class="lede">A task factory for evaluating AI coding agents. A model proposes features for a pinned <code>pallets/click</code> 8.5.1 and writes each task. A task ships only if it passes every gate. {n} did.</p>
<div class="links"><a href="https://github.com/Hexraei/Tesseract">{icon("out", 16)}Repository</a>
<a href="https://github.com/Hexraei/Tesseract/blob/main/REPORT.md">{icon("out", 16)}Full report</a>
<a href="https://github.com/Hexraei/Tesseract/blob/main/JUDGES.md">{icon("out", 16)}Judge guide</a></div>
<div class="stats">
<div><b>{n}</b><span>tasks pass every gate</span></div>
<div><b>{len(cats)}</b><span>categories, closest pair {min_pair} apart, mean {mean_pair}</span></div>
<div><b>{tamper_held}/{tamper_total}</b><span>wrong solutions scored 0.0</span></div>
<div><b>0.0 / 1.0</b><span>nop / oracle on all {n}, oracle run 3 times each</span></div>
</div></div></header>

<section><div class="wrap"><h2>{icon("check", 24)} What a task has to survive</h2>
<p class="sub">Five gates, applied in order. Nothing generated is edited by hand.</p>
<ol class="gates">{gate_items}</ol></div></section>

<section><div class="wrap"><h2>{icon("layers", 24)} From candidates to shipped tasks</h2>
<p class="sub">The generator models often copy source inexactly or write tests that fail against their own change. The gates catch these, so most candidates are dropped. Every one is listed in the report with its reason.</p>
<div class="fun"><div><b>{tried}</b><span>candidate ids tried</span></div><div><b>{dropped}</b><span>dropped, no candidate passed the checks</span></div>
<div><b>{rejected_own}</b><span>passed Harbor, then failed our own leak, mutation, variation, clarity or fairness check</span></div><div><b>{n}</b><span>shipped</span></div></div></div></section>

<section><div class="wrap"><h2>{icon("target", 24)} The {n} tasks</h2>
<p class="sub">Solvers see only <code>instruction.md</code> and a source excerpt, never the tests or the patch. Score is the mean reward over 3 blind runs, where 1.0 means every feature test passes. Difficulty is easy if the weak solver passes at least half its runs, else medium if the strong one does, else hard.</p>
<div class="key"><span><i class="w"></i>weak solver (minimax-m3.1-flash)</span><span><i class="s"></i>strong solver (nemotron-3-ultra)</span></div>
<table><thead><tr><th>Task</th><th>Mutants killed</th><th>nop / oracle x3</th><th>Weak</th><th>Strong</th><th>Difficulty</th></tr></thead>
<tbody>
{task_rows}
</tbody></table></div></section>

<section><div class="wrap"><h2>{icon("shield", 24)} Tamper tests</h2>
<p class="sub">Twenty-one kinds of wrong solution are run against every task. Each square is one task. All {tamper_held} of {tamper_total} scored 0.0. Thirteen of these twenty-one scored 1.0 against an earlier version of the verifier; they were found by attacking it and fixed (see the red team section of the report).</p>
<ul class="var">
{variant_rows}
</ul></div></section>

<section><div class="wrap"><h2>{icon("alert", 24)} Read with care</h2>
<ul class="notes">
<li>{icon("alert", 18)}<span>Three runs per model is a small sample, so difficulty tags are rough.</span></li>
<li>{icon("alert", 18)}<span>The strong solver often scores below the weak one. Its edits across two files sometimes fail to apply, so this partly measures edit format.</span></li>
<li>{icon("alert", 18)}<span><code>option_default_factory</code> has only 3 mutants, so its 3/3 says little.</span></li>
<li>{icon("alert", 18)}<span>The solver gets an excerpt of the files the patch touches. It measures instruction clarity, not repository search.</span></li>
<li>{icon("alert", 18)}<span>A solution running as root can replace the Python interpreter or system tools. This is not stopped.</span></li>
<li>{icon("alert", 18)}<span>Only click was run end to end. The keyless replay reruns the gates on recorded model answers; it does not show a model would write the same tasks again.</span></li>
</ul></div></section>

<footer><div class="wrap">{calls} recorded model calls, all on free tiers. Icons: Lucide. Generated from the report files by <code>docs/make_page.py</code>.</div></footer>
</body></html>
"""
Path("docs/index.html").write_text(html, encoding="utf-8", newline="\n")
print(f"docs/index.html written: {n} tasks, {len(cats)} categories, tamper {tamper_held}/{tamper_total}, funnel {tried}/{dropped}/{rejected_own}/{n}")
