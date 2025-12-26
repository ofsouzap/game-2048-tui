from typing import Optional
import random
from time import time

from game2048.game import Game

SEED: Optional[int] = None


def main():
    game = Game(rand=random.Random(time.time() if SEED is None else SEED))

    while True:
        print(str(game))

        while True:
            inp = input("> ").lower().strip()
            if inp == "w":
                if game.move_up():
                    break
            elif inp == "s":
                if game.move_down():
                    break
            elif inp == "a":
                if game.move_left():
                    break
            elif inp == "d":
                if game.move_right():
                    break
            else:
                print("Invalid")

        game.place_random_new_block()


if __name__ == "__main__":
    main()
