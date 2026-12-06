import click
from click.shell_completion import CompletionContext, CompletionItem, DynamicCompleter, ShellComplete


def test_dynamic_completion_context_signature():
    def complete_file(comp_ctx: CompletionContext):
        assert comp_ctx.param is not None
        assert comp_ctx.incomplete == "f"
        target_dir = comp_ctx.params.get("dir") or "default"
        return [CompletionItem(f"{target_dir}/file1.txt")]

    @click.command()
    @click.option("--dir", type=str)
    @click.argument("file", shell_complete=complete_file)
    def cli(dir, file):
        pass

    completer = ShellComplete(cli, {}, "test", "_TEST_COMPLETE")
    completions = completer.get_completions(["--dir", "custom_dir"], "f")
    assert len(completions) == 1
    assert completions[0].value == "custom_dir/file1.txt"


def test_dynamic_completer_wrapper():
    @DynamicCompleter
    def complete_output(comp_ctx: CompletionContext):
        prefix = comp_ctx.params.get("prefix", "out")
        return [f"{prefix}_1.log", f"{prefix}_2.log"]

    @click.command()
    @click.option("--prefix", type=str)
    @click.argument("output", shell_complete=complete_output)
    def cli(prefix, output):
        pass

    completer = ShellComplete(cli, {}, "test", "_TEST_COMPLETE")
    completions = completer.get_completions(["--prefix", "testrun"], "")
    assert len(completions) == 2
    assert completions[0].value == "testrun_1.log"
    assert completions[1].value == "testrun_2.log"


def test_backwards_compatible_3_arg_completer():
    def old_completer(ctx, param, incomplete):
        return [CompletionItem(f"legacy_{incomplete}")]

    @click.command()
    @click.argument("val", shell_complete=old_completer)
    def cli(val):
        pass

    completer = ShellComplete(cli, {}, "test", "_TEST_COMPLETE")
    completions = completer.get_completions([], "abc")
    assert len(completions) == 1
    assert completions[0].value == "legacy_abc"


def test_completion_context_attributes():
    captured = {}

    def completer_func(comp_ctx: CompletionContext):
        captured["ctx"] = comp_ctx.ctx
        captured["args"] = comp_ctx.args
        captured["incomplete"] = comp_ctx.incomplete
        captured["param"] = comp_ctx.param
        captured["params"] = comp_ctx.params
        return ["item"]

    @click.command()
    @click.option("--name", type=str)
    @click.argument("target", shell_complete=completer_func)
    def cli(name, target):
        pass

    completer = ShellComplete(cli, {}, "test", "_TEST_COMPLETE")
    completer.get_completions(["--name", "foo"], "bar")

    assert isinstance(captured["ctx"], click.Context)
    assert captured["args"] == ["--name", "foo"]
    assert captured["incomplete"] == "bar"
    assert captured["param"].name == "target"
    assert captured["params"] == {"name": "foo", "target": None}
