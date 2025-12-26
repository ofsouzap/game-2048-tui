from typing import Optional
import random
from time import time
from enum import Enum

from game2048.game import Game
import game2048.tui as tui

SEED: Optional[int] = None


class InputAction(Enum):
    Up = "UP"
    Down = "DOWN"
    Left = "LEFT"
    Right = "RIGHT"
    Quit = "QUIT"


def input_action():
    while True:
        tui.erase_cursor_to_eol()
        inp = input("> ").lower().strip()
        if inp == "quit":
            return InputAction.Quit
        elif inp == "w":
            return InputAction.Up
        elif inp == "s":
            return InputAction.Down
        elif inp == "a":
            return InputAction.Left
        elif inp == "d":
            return InputAction.Right
        else:
            print("Invalid")


def main():
    tui.save_screen()
    tui.erase_entire_screen()

    game = Game(rand=random.Random(time() if SEED is None else SEED))

    running = True
    while running:
        tui.cursor_to_home()
        print(str(game))

        while True:
            match input_action():
                case InputAction.Quit:
                    running = False
                    break
                case InputAction.Up:
                    move_to_act = lambda: game.move_up()
                case InputAction.Down:
                    move_to_act = lambda: game.move_down()
                case InputAction.Left:
                    move_to_act = lambda: game.move_left()
                case InputAction.Right:
                    move_to_act = lambda: game.move_right()
                case action:
                    raise ValueError(f"Unexpected input action: {action}")

            if move_to_act():
                break
            else:
                print("Cannot do that")

        # TODO - need to detect game overs

        game.place_random_new_block()

    tui.restore_screen()


if __name__ == "__main__":
    main()
