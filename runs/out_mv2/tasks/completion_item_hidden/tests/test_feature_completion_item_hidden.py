import pytest


def test_completion_item_hidden_defaults_to_false():
    import click.shell_completion

    item = click.shell_completion.CompletionItem("value")
    assert item.hidden is False




def test_completion_item_hidden_not_in_info():
    import click.shell_completion

    item = click.shell_completion.CompletionItem("value", hidden=True)
    assert "hidden" not in item._info


def test_complete_skips_hidden_items():
    import click
    from click.shell_completion import CompletionItem, ShellComplete

    class MyComplete(ShellComplete):
        name = "my"

        def get_completion_args(self):
            return [], ""

        def get_completions(self, args, incomplete):
            return [
                CompletionItem("visible"),
                CompletionItem("secret", hidden=True),
                CompletionItem("also-visible"),
            ]

        def format_completion(self, item):
            return item.value

    @click.command()
    def cli():
        pass

    comp = MyComplete(cli, {}, "cli", "_CLI_COMPLETE")
    assert comp.complete() == "visible\nalso-visible"




