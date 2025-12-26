from typing import List, Union

DEFAULT_FOREGROUND_COLOR_CODE = 39
DEFAULT_BACKGROUND_COLOR_CODE = 49


def use_commands(codes: List[str]) -> str:
    return "\x1b[" + ";".join(codes)


def use_command(code: str) -> str:
    return use_commands([code])


def concat(*args) -> str:
    return "\n".join(args)


def save_screen():
    return use_command("?47h")


def restore_screen():
    return use_command("?47l")


def cursor_to_home():
    return use_command("H")


def cursor_to_pos(line=0, column=0):
    return concat(
        use_commands([str(line), f"{column}H"]),
        use_commands([str(line), f"{column}f"]),
    )


def erase_entire_screen():
    return use_command("2J")


def erase_cursor_to_eol():
    return use_command("0K")


def set_foreground_color(color_code: Union[str, int, None]):
    if color_code is None:
        color_code = 0

    if isinstance(color_code, str):
        assert 0 <= int(color_code) <= 255
    else:
        assert 0 <= color_code <= 255
        color_code = str(color_code)

    return use_command(f"{color_code}m")
