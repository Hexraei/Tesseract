import pytest




def test_command_alphabetical_order():
    import click

    @click.command()
    @click.option("--zeta")
    @click.option("--alpha")
    @click.option("--epsilon")
    @click.option("--beta")
    def cmd(zeta, alpha, epsilon, beta):
        pass
    cmd.help_options_order = "alphabetical"

    ctx = click.Context(cmd, info_name="cmd")
    help_text = cmd.get_help(ctx)

    lines = help_text.split("\n")
    in_options = False
    order = []
    for line in lines:
        if line.strip() == "Options:":
            in_options = True
            continue
        if in_options:
            if not line.strip():
                continue
            if not line.startswith(" "):
                break
            stripped = line.strip()
            if stripped.startswith("-"):
                first_flag = stripped.split()[0].rstrip(",")
                if first_flag != "--help":
                    order.append(first_flag)

    assert order == ["--alpha", "--beta", "--epsilon", "--zeta"]


def test_command_required_first_order():
    import click

    @click.command()
    @click.option("--zeta", required=True)
    @click.option("--alpha", required=False)
    @click.option("--epsilon", required=True)
    @click.option("--beta", required=False)
    def cmd(zeta, alpha, epsilon, beta):
        pass
    cmd.help_options_order = "required_first"

    ctx = click.Context(cmd, info_name="cmd")
    help_text = cmd.get_help(ctx)

    lines = help_text.split("\n")
    in_options = False
    order = []
    for line in lines:
        if line.strip() == "Options:":
            in_options = True
            continue
        if in_options:
            if not line.strip():
                continue
            if not line.startswith(" "):
                break
            stripped = line.strip()
            if stripped.startswith("-"):
                first_flag = stripped.split()[0].rstrip(",")
                if first_flag != "--help":
                    order.append(first_flag)

    # Required first (declaration order): zeta, epsilon
    # Then optional (declaration order): alpha, beta
    assert order == ["--zeta", "--epsilon", "--alpha", "--beta"]




def test_context_alphabetical_overrides_command_declaration():
    import click

    @click.command()
    @click.option("--zeta")
    @click.option("--alpha")
    def cmd(zeta, alpha):
        pass
    # Command default is declaration

    ctx = click.Context(cmd, info_name="cmd")
    ctx.help_options_order = "alphabetical"
    help_text = cmd.get_help(ctx)

    lines = help_text.split("\n")
    in_options = False
    order = []
    for line in lines:
        if line.strip() == "Options:":
            in_options = True
            continue
        if in_options:
            if not line.strip():
                continue
            if not line.startswith(" "):
                break
            stripped = line.strip()
            if stripped.startswith("-"):
                first_flag = stripped.split()[0].rstrip(",")
                if first_flag != "--help":
                    order.append(first_flag)

    # Context alphabetical: alpha, zeta
    assert order == ["--alpha", "--zeta"]


def test_context_required_first():
    import click

    @click.command()
    @click.option("--zeta", required=True)
    @click.option("--alpha", required=False)
    @click.option("--epsilon", required=True)
    @click.option("--beta", required=False)
    def cmd(zeta, alpha, epsilon, beta):
        pass
    # Command default declaration

    ctx = click.Context(cmd, info_name="cmd")
    ctx.help_options_order = "required_first"
    help_text = cmd.get_help(ctx)

    lines = help_text.split("\n")
    in_options = False
    order = []
    for line in lines:
        if line.strip() == "Options:":
            in_options = True
            continue
        if in_options:
            if not line.strip():
                continue
            if not line.startswith(" "):
                break
            stripped = line.strip()
            if stripped.startswith("-"):
                first_flag = stripped.split()[0].rstrip(",")
                if first_flag != "--help":
                    order.append(first_flag)

    # Required first: zeta, epsilon, then alpha, beta
    assert order == ["--zeta", "--epsilon", "--alpha", "--beta"]
