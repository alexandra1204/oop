from enum import Enum
from typing import Tuple


class Color(Enum):
    RESET = "\033[0m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"


class Font:
    _letters = {}

    @classmethod
    def load_font(cls, filename: str) -> None:
        with open(filename, 'r') as file:
            content = file.read().split('\n\n')
            for block in content:
                lines = block.splitlines()
                if not lines:
                    continue
                letter = lines[0][0]
                cls._letters[letter.upper()] = lines[1:]

    @classmethod
    def get_letter(cls, char: str) -> list[str]:
        return cls._letters.get(char.upper(), [" " * 6] * 5)


class Printer:
    def __init__(self, color: Color, position: Tuple[int, int], symbol: str = '*') -> None:
        self.color = color
        self.position = position
        self.symbol = symbol

    def __enter__(self):
        self._save_cursor()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self._restore_cursor()
        print(Color.RESET.value, end='')

    @staticmethod
    def _save_cursor() -> None:
        print("\033[s", end='')

    @staticmethod
    def _restore_cursor() -> None:
        print("\033[u", end='')

    def print(self, text: str) -> None:
        rows = ['' for _ in range(5)]
        for char in text:
            letter = Font.get_letter(char)
            for i in range(5):
                rows[i] += letter[i].replace('*', self.symbol) + '  '

        x, y = self.position
        print(self.color.value, end='')

        for i, row in enumerate(rows):
            print(f"\033[{y + i};{x}H{row}")
        print(Color.RESET.value, end='')

    @classmethod
    def print_static(cls, text: str, color: Color, position: Tuple[int, int], symbol: str = '*'):
        pr = cls(color, position, symbol)
        pr.print(text)

if __name__ == "__main__":
    Font.load_font("font.txt")
    print("\033[2J")

    # Статический вывод
    Printer.print_static("HELLO", Color.CYAN, (10, 10), '#')

    # Контекстный вывод
    with Printer(Color.RED, (30, 20), '@') as printer:
        printer.print("WORLD")
