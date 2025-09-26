import os
import json
from typing import Protocol

# Базовый интерфейс команд
class Command(Protocol):
    def execute(self): ...
    def undo(self): ...

# Глобальный реестр команд
COMMAND_REGISTRY: dict[str, type[Command]] = {}
def register_command(cls: type[Command]):
    COMMAND_REGISTRY[cls.__name__] = cls
    return cls

# Команда ввода символа
class TypeCharCommand:
    def __init__(self, char: str, keyboard: "Keyboard"):
        self.char = char
        self.keyboard = keyboard

    def execute(self):
        self.keyboard.text += self.char
        self.keyboard._write_text_line()

    def undo(self):
        self.keyboard.text = self.keyboard.text[:-1]
        self.keyboard._write_text_line()

# Команды звука
@register_command
class VolumeUpCommand:
    def __init__(self, keyboard: "Keyboard"):
        self.keyboard = keyboard

    def execute(self):
        self.keyboard._write_command_line("volume increased +20%")

    def undo(self):
        self.keyboard._write_command_line("volume decreased -20%")

@register_command
class VolumeDownCommand:
    def __init__(self, keyboard: "Keyboard"):
        self.keyboard = keyboard

    def execute(self):
        self.keyboard._write_command_line("volume decreased +20%")

    def undo(self):
        self.keyboard._write_command_line("volume increased -20%")

@register_command
class MediaPlayerCommand:
    def __init__(self, keyboard: "Keyboard"):
        self.keyboard = keyboard
        self.started = False

    def execute(self):
        self.keyboard._write_command_line("media player launched")
        self.started = True

    def undo(self):
        if self.started:
            self.keyboard._write_command_line("media player closed")

# Хранение состояния клавиатуры
class KeyboardStateSaver:
    def __init__(self, path: str):
        self.path = path

    def save(self, associations: dict):
        with open(self.path, 'w', encoding='utf-8') as f:
            json.dump({k: v.__class__.__name__ for k, v in associations.items()}, f)

    def load(self, keyboard: "Keyboard") -> dict:
        if not os.path.exists(self.path):
            return {}
        with open(self.path, 'r', encoding='utf-8') as f:
            raw = json.load(f)
        result = {}
        for key, class_name in raw.items():
            cls = COMMAND_REGISTRY.get(class_name)
            if cls:
                result[key] = cls(keyboard)
        return result


# Основной класс клавиатуры
class Keyboard:
    def __init__(self, filepath: str, state_path: str):
        self.text = ""
        self.commands = []
        self.redo_stack = []
        self.last_line_is_text = True
        self.associations: dict[str, Command] = {}
        self.filepath = filepath
        self.state_saver = KeyboardStateSaver(state_path)
        self.associations = self.state_saver.load(self)
        self._init_file()

    def _init_file(self):
        open(self.filepath, 'w', encoding='utf-8').close()

    def _write_text_line(self):
        with open(self.filepath, 'r+', encoding='utf-8') as f:
            lines = f.readlines()

            last_text_index = None
            for i in reversed(range(len(lines))):
                line = lines[i].strip()
                if not (line.startswith("volume") or "player" in line.lower()):
                    last_text_index = i
                    break

            if last_text_index is not None:
                lines[last_text_index] = self.text + "\n"
            else:
                lines.append(self.text + "\n")

            f.seek(0)
            f.truncate()
            f.writelines(lines)

        self.last_line_is_text = True

    def _write_command_line(self, line: str):
        with open(self.filepath, 'a', encoding='utf-8') as f:
            f.write(line + "\n")
        self.last_line_is_text = False

    def bind(self, key: str, command: Command):
        self.associations[key] = command
        self.state_saver.save(self.associations)

    def input(self, key: str):
        if key in self.associations:
            command = self.associations[key]
            command.execute()
            self.commands.append(command)
            self.redo_stack.clear()
            print(key)
        elif len(key) == 1:
            command = TypeCharCommand(key, self)
            command.execute()
            self.commands.append(command)
            self.redo_stack.clear()
        elif key == 'undo':
            if self.commands:
                last = self.commands.pop()
                last.undo()
                self.redo_stack.append(last)
                print('undo')
        elif key == 'redo':
            if self.redo_stack:
                cmd = self.redo_stack.pop()
                cmd.execute()
                self.commands.append(cmd)
                print('redo')

# Пример использования
def main():
    kb = Keyboard("output.txt", "state.json")
    kb.bind("ctrl++", VolumeUpCommand(kb))
    kb.bind("ctrl+-", VolumeDownCommand(kb))
    kb.bind("ctrl+p", MediaPlayerCommand(kb))

    print("Введите символы или команды (ctrl++ / ctrl+- / ctrl+p / undo / redo). Для выхода — exit.")
    while True:
        key = input("> ")
        if key == "exit":
            break
        kb.input(key)

main()
