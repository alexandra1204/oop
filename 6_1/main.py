import json
import os
from abc import ABC, abstractmethod
from typing import Dict, List


# --- Command interface ---
class Command(ABC):
    @abstractmethod
    def execute(self): pass

    @abstractmethod
    def undo(self): pass


# --- Concrete Commands ---
class PrintCharacterCommand(Command):
    def __init__(self, char: str, text: List[str]):
        self.char = char
        self.text = text

    def execute(self):
        self.text.append(self.char)

    def undo(self):
        if self.text:
            self.text.pop()


class VolumeUpCommand(Command):
    def __init__(self, actions: List[str]):
        self.actions = actions

    def execute(self):
        self.actions.append("volume increased +20%")

    def undo(self):
        self.actions.append("volume decreased -20%")


class VolumeDownCommand(Command):
    def __init__(self, actions: List[str]):
        self.actions = actions

    def execute(self):
        self.actions.append("volume decreased +20%")

    def undo(self):
        self.actions.append("volume increased -20%")


class MediaPlayerCommand(Command):
    def __init__(self, actions: List[str]):
        self.actions = actions
        self.launched = False

    def execute(self):
        self.actions.append("media player launched")
        self.launched = True

    def undo(self):
        if self.launched:
            self.actions.append("media player closed")
            self.launched = False


# --- Memento for bindings ---
class KeyboardStateSaver:
    def __init__(self, filepath='bindings.json'):
        self.filepath = filepath

    def save(self, bindings: Dict[str, str]):
        with open(self.filepath, 'w', encoding='utf-8') as f:
            json.dump(bindings, f, indent=2)

    def load(self) -> Dict[str, str]:
        if os.path.exists(self.filepath):
            with open(self.filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}


# --- Keyboard class ---
class Keyboard:
    def __init__(self):
        self.text: List[str] = []     # Символы в одну строку
        self.actions: List[str] = []  # Остальные действия построчно
        self.history: List[Command] = []
        self.redo_stack: List[Command] = []
        self.bindings: Dict[str, Command] = {}
        self.state_saver = KeyboardStateSaver()
        self.load_bindings()

    def bind_key(self, key: str, command: Command):
        self.bindings[key] = command
        self.save_bindings()

    def press_key(self, key: str):
        print(f"CONSOLE: {key}")

        if key in self.bindings:
            command = self.bindings[key]
        elif len(key) == 1:
            command = PrintCharacterCommand(key, self.text)
        else:
            print("Неизвестная команда или символ.")
            return

        command.execute()
        self.history.append(command)
        self.redo_stack.clear()
        self.save_output()

    def undo(self):
        if self.history:
            command = self.history.pop()
            command.undo()
            self.redo_stack.append(command)
            print("CONSOLE: undo")
            self.actions.append("undo")
            self.save_output()

    def redo(self):
        if self.redo_stack:
            command = self.redo_stack.pop()
            command.execute()
            self.history.append(command)
            print("CONSOLE: redo")
            self.actions.append("redo")
            self.save_output()

    def save_output(self):
        with open("output.txt", "w", encoding="utf-8") as f:
            f.write("".join(self.text) + "\n")
            for action in self.actions:
                f.write(action + "\n")
            f.flush()  # Немедленная запись

    def save_bindings(self):
        bindings_data = {key: cmd.__class__.__name__ for key, cmd in self.bindings.items()}
        self.state_saver.save(bindings_data)

    def load_bindings(self):
        class_map = {
            "VolumeUpCommand": lambda: VolumeUpCommand(self.actions),
            "VolumeDownCommand": lambda: VolumeDownCommand(self.actions),
            "MediaPlayerCommand": lambda: MediaPlayerCommand(self.actions),
        }

        bindings_data = self.state_saver.load()
        for key, class_name in bindings_data.items():
            if class_name in class_map:
                self.bind_key(key, class_map[class_name]())


# --- Interactive Main ---
def main():
    kb = Keyboard()

    # Привязка команд (только при первом запуске, потом загружается из файла)
    if not kb.bindings:
        kb.bind_key("ctrl++", VolumeUpCommand(kb.actions))
        kb.bind_key("ctrl+-", VolumeDownCommand(kb.actions))
        kb.bind_key("ctrl+p", MediaPlayerCommand(kb.actions))

    print("Введите символы или команды (undo, redo, ctrl++, ctrl+-, ctrl+p). 'exit' — выход.")
    while True:
        user_input = input(">>> ").strip()

        if user_input == "exit":
            print("Завершение работы.")
            break
        elif user_input == "undo":
            kb.undo()
        elif user_input == "redo":
            kb.redo()
        else:
            kb.press_key(user_input)


if __name__ == "__main__":
    main()
