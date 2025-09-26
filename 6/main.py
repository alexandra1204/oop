# import json
# import os
# from abc import ABC, abstractmethod
# from typing import Dict, List
#
#
# # 1. Базовая команда
# class Command(ABC):
#     @abstractmethod
#     def execute(self) -> str: pass
#
#     @abstractmethod
#     def undo(self) -> str: pass
#
#
# # 2. Конкретные команды
# class PrintCharCommand(Command):
#     def __init__(self, output: List[str], char: str):
#         self.output = output
#         self.char = char
#
#     def execute(self) -> str:
#         self.output.append(self.char)
#         return self.char
#
#     def undo(self) -> str:
#         if self.output:
#             removed = self.output.pop()
#             return f"undo '{removed}'"
#         return "nothing to undo"
#
#
# class VolumeUpCommand(Command):
#     def execute(self) -> str:
#         return "volume increased +20%"
#
#     def undo(self) -> str:
#         return "volume decrease -20%"
#
#
# class VolumeDownCommand(Command):
#     def execute(self) -> str:
#         return "volume decreased -20%"
#
#     def undo(self) -> str:
#         return "volume increase +20%"
#
#
# class MediaPlayerCommand(Command):
#     def __init__(self):
#         self.playing = False
#
#     def execute(self) -> str:
#         self.playing = True
#         return "media player launched"
#
#     def undo(self) -> str:
#         if self.playing:
#             self.playing = False
#             return "media player closed"
#         return "media player was not running"
#
#
# # 3. Класс Memento для сохранения ассоциаций
# class KeyboardMemento:
#     def __init__(self, state: Dict[str, str]):
#         self.state = state.copy()
#
#     def get_state(self) -> Dict[str, str]:
#         return self.state
#
#
# # 4. Класс для сохранения/загрузки состояния
# class KeyboardStateSaver:
#     def __init__(self, filepath: str):
#         self.filepath = filepath
#
#     def save(self, memento: KeyboardMemento):
#         with open(self.filepath, 'w', encoding='utf-8') as f:
#             json.dump(memento.get_state(), f, indent=2)
#
#     def load(self) -> KeyboardMemento:
#         if not os.path.exists(self.filepath):
#             return KeyboardMemento({})
#         with open(self.filepath, 'r', encoding='utf-8') as f:
#             return KeyboardMemento(json.load(f))
#
#
# # 5. Класс клавиатуры
# class Keyboard:
#     def __init__(self, state_saver: KeyboardStateSaver):
#         self.output: List[str] = []
#         self.history: List[Command] = []
#         self.redo_stack: List[Command] = []
#         self.bindings: Dict[str, Command] = {}
#         self.state_saver = state_saver
#
#         # загрузка ассоциаций
#         memento = self.state_saver.load()
#         for key, cmd_type in memento.get_state().items():
#             self.bind_command_by_type(key, cmd_type)
#
#     def bind_command_by_type(self, key: str, cmd_type: str):
#         if cmd_type == "VolumeUp":
#             self.bindings[key] = VolumeUpCommand()
#         elif cmd_type == "VolumeDown":
#             self.bindings[key] = VolumeDownCommand()
#         elif cmd_type == "MediaPlayer":
#             self.bindings[key] = MediaPlayerCommand()
#
#     def bind(self, key: str, command: Command, command_type: str):
#         self.bindings[key] = command
#         # сохраняем ассоциации
#         save_dict = {k: self.get_command_type(v) for k, v in self.bindings.items()}
#         self.state_saver.save(KeyboardMemento(save_dict))
#
#     def get_command_type(self, command: Command) -> str:
#         if isinstance(command, VolumeUpCommand):
#             return "VolumeUp"
#         elif isinstance(command, VolumeDownCommand):
#             return "VolumeDown"
#         elif isinstance(command, MediaPlayerCommand):
#             return "MediaPlayer"
#         return "Unknown"
#
#     def press(self, key: str, log_file):
#         result = ""
#         if len(key) == 1:
#             command = PrintCharCommand(self.output, key)
#         else:
#             command = self.bindings.get(key)
#             if not command:
#                 result = f"{key} not bound"
#                 print(result)
#                 log_file.write(result + "\n")
#                 return
#
#         result = command.execute()
#         self.history.append(command)
#         self.redo_stack.clear()
#
#         print(result)
#         log_file.write(result + "\n")
#
#     def undo(self, log_file):
#         if self.history:
#             cmd = self.history.pop()
#             result = cmd.undo()
#             self.redo_stack.append(cmd)
#         else:
#             result = "nothing to undo"
#         print(result)
#         log_file.write(result + "\n")
#
#     def redo(self, log_file):
#         if self.redo_stack:
#             cmd = self.redo_stack.pop()
#             result = cmd.execute()
#             self.history.append(cmd)
#         else:
#             result = "nothing to redo"
#         print(result)
#         log_file.write(result + "\n")
#
#
# # 6. Демонстрация
# def main():
#     state_saver = KeyboardStateSaver("keyboard_state.json")
#     keyboard = Keyboard(state_saver)
#
#     # Настройка ассоциаций
#     keyboard.bind("ctrl++", VolumeUpCommand(), "VolumeUp")
#     keyboard.bind("ctrl+-", VolumeDownCommand(), "VolumeDown")
#     keyboard.bind("ctrl+p", MediaPlayerCommand(), "MediaPlayer")
#
#     with open("output.txt", "w", encoding="utf-8") as log:
#         keyboard.press("a", log)
#         keyboard.press("b", log)
#         keyboard.press("c", log)
#         keyboard.undo(log)
#         keyboard.undo(log)
#         keyboard.redo(log)
#         keyboard.press("ctrl++", log)
#         keyboard.press("ctrl+-", log)
#         keyboard.press("ctrl+p", log)
#         keyboard.press("d", log)
#         keyboard.undo(log)
#         keyboard.undo(log)
#
#
# if __name__ == "__main__":
#     main()




# import json
# import os
# from abc import ABC, abstractmethod
# from typing import Dict, List
#
# # --- Command interface ---
# class Command(ABC):
#     @abstractmethod
#     def execute(self):
#         pass
#
#     @abstractmethod
#     def undo(self):
#         pass
#
# # --- Concrete Commands ---
# class PrintCharacterCommand(Command):
#     def __init__(self, char: str, output: List[str]):
#         self.char = char
#         self.output = output
#
#     def execute(self):
#         self.output.append(self.char)
#
#     def undo(self):
#         if self.output:
#             self.output.pop()
#
# class VolumeUpCommand(Command):
#     def __init__(self, output: List[str]):
#         self.output = output
#
#     def execute(self):
#         self.output.append("volume increased +20%")
#
#     def undo(self):
#         self.output.append("volume decreased -20%")
#
# class VolumeDownCommand(Command):
#     def __init__(self, output: List[str]):
#         self.output = output
#
#     def execute(self):
#         self.output.append("volume decreased +20%")
#
#     def undo(self):
#         self.output.append("volume increased +20%")
#
# class MediaPlayerCommand(Command):
#     def __init__(self, output: List[str]):
#         self.output = output
#         self.launched = False
#
#     def execute(self):
#         if not self.launched:
#             self.output.append("media player launched")
#             self.launched = True
#
#     def undo(self):
#         if self.launched:
#             self.output.append("media player closed")
#             self.launched = False
#
# # --- Keyboard State Saver (Memento) ---
# class KeyboardStateSaver:
#     def __init__(self, filepath='bindings.json'):
#         self.filepath = filepath
#
#     def save(self, bindings: Dict[str, str]):
#         with open(self.filepath, 'w', encoding='utf-8') as f:
#             json.dump(bindings, f, indent=2)
#
#     def load(self) -> Dict[str, str]:
#         if os.path.exists(self.filepath):
#             with open(self.filepath, 'r', encoding='utf-8') as f:
#                 return json.load(f)
#         return {}
#
# # --- Keyboard class ---
# class Keyboard:
#     def __init__(self):
#         self.output: List[str] = []
#         self.history: List[Command] = []
#         self.redo_stack: List[Command] = []
#         self.bindings: Dict[str, Command] = {}
#         self.state_saver = KeyboardStateSaver()
#         self.load_bindings()
#
#     def bind_key(self, key: str, command: Command):
#         self.bindings[key] = command
#         self.save_bindings()
#
#     def press_key(self, key: str):
#         print(f"{key}")  # Вывод действия в консоль
#
#         if key in self.bindings:
#             command = self.bindings[key]
#             command.execute()
#             self.history.append(command)
#             self.redo_stack.clear()
#         else:
#             # Если это одиночный символ, создаём команду на лету
#             if len(key) == 1:
#                 command = PrintCharacterCommand(key, self.output)
#                 command.execute()
#                 self.history.append(command)
#                 self.redo_stack.clear()
#
#         self.save_output()
#
#     def undo(self):
#         if self.history:
#             command = self.history.pop()
#             command.undo()
#             self.redo_stack.append(command)
#             print("undo")
#             self.save_output()
#
#     def redo(self):
#         if self.redo_stack:
#             command = self.redo_stack.pop()
#             command.execute()
#             self.history.append(command)
#             print("redo")
#             self.save_output()
#
#     def save_output(self):
#         with open("output.txt", "w", encoding="utf-8") as f:
#             for line in self.output:
#                 f.write(line + "\n")
#
#     def save_bindings(self):
#         # Сохраняем строковые ключи команд
#         bindings_data = {key: cmd.__class__.__name__ for key, cmd in self.bindings.items()}
#         self.state_saver.save(bindings_data)
#
#     def load_bindings(self):
#         class_map = {
#             "VolumeUpCommand": lambda: VolumeUpCommand(self.output),
#             "VolumeDownCommand": lambda: VolumeDownCommand(self.output),
#             "MediaPlayerCommand": lambda: MediaPlayerCommand(self.output),
#         }
#
#         bindings_data = self.state_saver.load()
#         for key, class_name in bindings_data.items():
#             if class_name in class_map:
#                 self.bind_key(key, class_map[class_name]())
#
# # --- Main demo ---
# def main():
#     kb = Keyboard()
#
#     # Привязываем команды к клавишам
#     kb.bind_key("ctrl++", VolumeUpCommand(kb.output))
#     kb.bind_key("ctrl+-", VolumeDownCommand(kb.output))
#     kb.bind_key("ctrl+p", MediaPlayerCommand(kb.output))
#
#     # Демонстрация
#     kb.press_key("a")       # -> "a"
#     kb.press_key("b")       # -> "ab"
#     kb.press_key("c")       # -> "abc"
#     kb.undo()               # -> "ab"
#     kb.undo()               # -> "a"
#     kb.redo()               # -> "ab"
#     kb.press_key("ctrl++")  # -> volume increased
#     kb.press_key("ctrl+-")  # -> volume decreased
#     kb.press_key("ctrl+p")  # -> media player launched
#     kb.press_key("d")       # -> "abd"
#     kb.undo()               # -> "ab"
#     kb.undo()               # -> media player closed
#
# if __name__ == "__main__":
#     main()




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
    def __init__(self, char: str, output: List[str]):
        self.char = char
        self.output = output

    def execute(self):
        self.output.append(self.char)

    def undo(self):
        if self.output:
            self.output.pop()

class VolumeUpCommand(Command):
    def __init__(self, output: List[str]):
        self.output = output

    def execute(self):
        self.output.append("volume increased +20%")

    def undo(self):
        self.output.append("volume decreased -20%")

class VolumeDownCommand(Command):
    def __init__(self, output: List[str]):
        self.output = output

    def execute(self):
        self.output.append("volume decreased +20%")

    def undo(self):
        self.output.append("volume increased -20%")

class MediaPlayerCommand(Command):
    def __init__(self, output: List[str]):
        self.output = output
        self.launched = False

    def execute(self):
        self.output.append("media player launched")
        self.launched = True

    def undo(self):
        if self.launched:
            self.output.append("media player closed")
            self.launched = False

# --- Memento for key bindings ---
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
        self.output: List[str] = []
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
            command = PrintCharacterCommand(key, self.output)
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
            self.save_output()
        else:
            print("CONSOLE: ничего отменять.")

    def redo(self):
        if self.redo_stack:
            command = self.redo_stack.pop()
            command.execute()
            self.history.append(command)
            print("CONSOLE: redo")
            self.save_output()
        else:
            print("CONSOLE: ничего возвращать.")

    def save_output(self):
        with open("output.txt", "w", encoding="utf-8") as f:
            for line in self.output:
                f.write(line + "\n")

    def save_bindings(self):
        bindings_data = {key: cmd.__class__.__name__ for key, cmd in self.bindings.items()}
        self.state_saver.save(bindings_data)

    def load_bindings(self):
        class_map = {
            "VolumeUpCommand": lambda: VolumeUpCommand(self.output),
            "VolumeDownCommand": lambda: VolumeDownCommand(self.output),
            "MediaPlayerCommand": lambda: MediaPlayerCommand(self.output),
        }

        bindings_data = self.state_saver.load()
        for key, class_name in bindings_data.items():
            if class_name in class_map:
                self.bind_key(key, class_map[class_name]())

# --- Interactive Main ---
def main():
    kb = Keyboard()

    # Привязка команд (только при первом запуске, потом будет загружаться)
    if not kb.bindings:
        kb.bind_key("ctrl++", VolumeUpCommand(kb.output))
        kb.bind_key("ctrl+-", VolumeDownCommand(kb.output))
        kb.bind_key("ctrl+p", MediaPlayerCommand(kb.output))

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
