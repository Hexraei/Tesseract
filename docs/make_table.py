"""Prints the per-task results table (markdown) from the report cards, so the README table is never typed by hand.
Run from the repository root: python3 docs/make_table.py"""
import json
from pathlib import Path

TASKS = [("out", "dynamic_shell_completion"), ("runs/out_b", "typed_context_object"), ("runs/out_v", "enum_param_type"),
         ("runs/out_mv2", "completion_item_hidden"), ("runs/out_chs", "custom_help_sections"),
         ("runs/out_c5b", "runner_assert_exit_code_helper"), ("runs/out_q2", "style_hyperlink"), ("runs/out_q3", "option_aliases"), ("runs/out_q3", "regex_param_type"), ("runs/out_q4e", "help_options_ordering"), ("runs/out_q5b", "format_file_size"), ("runs/out_q5a", "deprecated_command_decorator"), ("runs/out_q5a", "hinted_click_exception"), ("runs/out_q5a", "case_insensitive_choice_type"), ("runs/out_q5d", "option_default_factory"), ("runs/out_q5e", "get_cache_dir_helper"), ("runs/out_q5e", "normalize_output_for_testing_helper"), ("runs/out_q5e", "split_option_args_helper"), ("runs/out_q5e", "truncate_text_helper")]


def load(path):
    return json.loads(Path(path).read_text())


def rate(side):
    return f"{side['mean_reward']:.2f} (n={len(side['rewards'])})"


print("| Task | Category | Mutation killed | nop | oracle (3 runs) | Weak solver | Strong solver | Difficulty | Tamper blocked |")
print("|---|---|---|---|---|---|---|---|---|")
for d, t in TASKS:
    card, dock, tam = load(f"{d}/reports/{t}.json"), load(f"{d}/reports/docker_{t}.json"), load(f"{d}/reports/tamper_{t}.json")
    m, df = card["mutation"], card["difficulty"]
    held = sum(v["held"] for v in tam["variants"].values())
    print(f"| {t} | {card['category'].replace('_', ' ')} | {m['killed']}/{m['mutants']} | {dock['nop']['reward']} | "
          f"{', '.join(str(o['reward']) for o in dock['oracle_runs'])} | {rate(df['weak'])} | {rate(df['strong'])} | {df['tag']} | "
          f"{held}/{len(tam['variants'])} |")
