from typing import List

DEFAULT_FOREGROUND = "39"
DEFAULT_BACKGROUND = "49"


def flush():
    print(end="", flush=True)


def write(s: str):
    print(s, end="", flush=False)


def use_commands(codes: List[str]) -> None:
    print("\x1b[" + ";".join(codes), end="", flush=False)


def use_command(code: str) -> None:
    use_commands([code])


def save_screen():
    use_command("?47h")


def restore_screen():
    use_command("?47l")


def clear(foreground=None, background=None):
    if foreground is None:
        foreground = DEFAULT_FOREGROUND
    foreground = str(foreground)

    if background is None:
        background = DEFAULT_BACKGROUND
    background = str(background)

    use_commands(["38", "5", f"{foreground}m"])
    use_commands(["48", "5", f"{background}m"])


def reset():
    clear(foreground=0, background=0)


def cursor_to_home():
    use_command("H")


def cursor_to_pos(line=0, column=0):
    use_commands([str(line), f"{column}H"])
    use_commands([str(line), f"{column}f"])


def erase_entire_screen():
    use_command("2J")


def erase_cursor_to_eol():
    use_command("0K")


def render_grid(lines: List[str], *, foreground=None, background=None):
    clear(foreground=foreground, background=background)

    for i, line_contents in enumerate(lines):
        cursor_to_pos(line=i, column=0)
        write(line_contents)

    flush()
