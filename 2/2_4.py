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
    _fonts: dict[str, dict[str, list[str]]] = {}

    @classmethod
    def load_font(cls, filename: str, font_name: str) -> None:
        cls._fonts[font_name] = {}

        with open(filename, 'r') as file:
            content = file.read().split('\n\n')
            for block in content:
                lines = block.strip().splitlines()
                if not lines:
                    continue
                letter = lines[0][0]
                cls._fonts[font_name][letter.upper()] = lines[1:]

    @classmethod
    def get_letter(cls, char: str, font: str = 'default') -> list[str]:
        font_letters = cls._fonts.get(font, {})
        letter = font_letters.get(char.upper(), [" " * 6] * cls.get_height(font))

        # Нормализуем ширину
        max_width = max(len(line) for line in letter) if letter else 6
        normalized_letter = [line.ljust(max_width) for line in letter]

        return normalized_letter

    @classmethod
    def get_height(cls, font: str = 'default') -> int:
        font_letters = cls._fonts.get(font, {})
        if font_letters:
            return len(next(iter(font_letters.values())))
        return 5


class Printer:
    def __init__(self, color: Color, position: Tuple[int, int], symbol: str = '*', font: str = 'default') -> None:
        self.color = color
        self.position = position
        self.symbol = symbol
        self.font = font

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
        height = Font.get_height(self.font)
        rows = ['' for _ in range(height)]
        for char in text:
            letter = Font.get_letter(char, self.font)
            for i in range(height):
                rows[i] += letter[i].replace('*', self.symbol) + '  '

        x, y = self.position
        print(self.color.value, end='')

        for i, row in enumerate(rows):
            print(f"\033[{y + i};{x}H{row}")
        print(Color.RESET.value, end='')

    @classmethod
    def print_static(cls, text: str, color: Color, position: Tuple[int, int], symbol: str = '*', font: str = 'default'):
        pr = cls(color, position, symbol, font)
        pr.print(text)


if __name__ == "__main__":
    Font.load_font("font1.txt", "1")
    Font.load_font("font2.txt", "2")
    print("\033[2J")

    # Теперь все символы будут выровнены!
    Printer.print_static("HELLO", Color.CYAN, (10, 10), '#', font='1')
    Printer.print_static("WORLD", Color.RED, (10, 20), '@', font='1')
    Printer.print_static("ABC", Color.GREEN, (10, 30), '$', font='2')

    Printer.print_static("HHELLHOHABCDEFGHIJKLMNOPQRSTUVWXYZ", Color.CYAN, (10, 5), '#', font='1')
    Printer.print_static("OAHHELLOABCDEFGHIJKLMNOPQRSTUVWXYZ", Color.CYAN, (10, 5), '#', font='1')
    Printer.print_static("AHHELLAEGIJKLMNOPQRSTUVWXYZ", Color.CYAN, (10, 5), '#', font='5')

    with Printer(Color.RED, (30, 30), '@', font='1') as printer:
        printer.print("WORLD")