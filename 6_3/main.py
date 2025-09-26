import json
import os


# === Command Pattern ===

class Command:
    def execute(self, keyboard):
        pass

    def undo(self, keyboard):
        pass

    def redo(self, keyboard):
        self.execute(keyboard)


class PrintCharCommand(Command):
    def __init__(self, char):
        self.char = char

    def execute(self, keyboard):
        keyboard.text += self.char

    def undo(self, keyboard):
        if keyboard.text.endswith(self.char):
            keyboard.text = keyboard.text[:-1]


class VolumeUpCommand(Command):
    def execute(self, keyboard):
        keyboard.log_command("volume increased +20%")

    def undo(self, keyboard):
        keyboard.log_command("volume decrease -20% (undo volume up)")


class VolumeDownCommand(Command):
    def execute(self, keyboard):
        keyboard.log_command("volume decreased +20%")

    def undo(self, keyboard):
        keyboard.log_command("volume increase +20% (undo volume down)")


class MediaPlayerCommand(Command):
    def execute(self, keyboard):
        keyboard.log_command("media player launched")

    def undo(self, keyboard):
        keyboard.log_command("media player closed")


# === Memento Pattern ===

class KeyboardStateSaver:
    def __init__(self, filename="keymap.json"):
        self.filename = filename

    def save(self, state):
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)

    def load(self):
        if not os.path.exists(self.filename):
            return {}
        with open(self.filename, "r", encoding="utf-8") as f:
            return json.load(f)


# === Keyboard Class ===

class Keyboard:
    def __init__(self):
        self.associations = {}
        self.undo_stack = []
        self.redo_stack = []
        self.text = ""
        self.state_saver = KeyboardStateSaver()
        self.output_file = open("output.txt", "w", encoding="utf-8")
        self.last_logged_text = ""
        self.load_state()

    def bind_key(self, key, command_type, *args):
        self.associations[key] = (command_type.__name__, args)
        self.save_state()

    def press_key(self, key):
        if key == "undo":
            self.undo()
            return
        elif key == "redo":
            self.redo()
            return

        if key in self.associations:
            class_name, args = self.associations[key]
            command_class = globals()[class_name]
            command = command_class(*args)
            command.execute(self)
            self.undo_stack.append(command)
            self.redo_stack.clear()

            if isinstance(command, PrintCharCommand):
                self.log_text()
            else:
                self.log_command(f"{key}")
        else:
            self.log_command(f"[Unknown key: {key}]")

    def undo(self):
        if self.undo_stack:
            command = self.undo_stack.pop()
            command.undo(self)
            self.redo_stack.append(command)
            self.log_command("undo")
            self.log_text()
        else:
            self.log_command("nothing to undo")

    def redo(self):
        if self.redo_stack:
            command = self.redo_stack.pop()
            command.redo(self)
            self.undo_stack.append(command)
            self.log_command("redo")
            self.log_text()
        else:
            self.log_command("nothing to redo")

    def log_command(self, msg):
        print(msg)
        self.output_file.write(msg + "\n")

    def log_text(self):
        if self.text != self.last_logged_text:
            print(self.text)
            self.output_file.write(self.text + "\n")
            self.last_logged_text = self.text

    def save_state(self):
        serializable = {k: (v[0], list(v[1])) for k, v in self.associations.items()}
        self.state_saver.save(serializable)

    def load_state(self):
        loaded = self.state_saver.load()
        for key, (class_name, args) in loaded.items():
            command_class = globals()[class_name]
            self.associations[key] = (command_class.__name__, args)

    def close(self):
        self.output_file.close()


# === Пример использования ===

def main():
    kb = Keyboard()

    # Привязка клавиш (только один раз, сохраняются в JSON)
    kb.bind_key("a", PrintCharCommand, "a")
    kb.bind_key("b", PrintCharCommand, "b")
    kb.bind_key("c", PrintCharCommand, "c")
    kb.bind_key("d", PrintCharCommand, "d")
    kb.bind_key("ctrl++", VolumeUpCommand)
    kb.bind_key("ctrl+-", VolumeDownCommand)
    kb.bind_key("ctrl+p", MediaPlayerCommand)

    print("Вводите команды (например: a, b, ctrl+p, undo, redo). Для выхода — exit")
    try:
        while True:
            key = input("> ").strip()
            if key == "exit":
                break
            kb.press_key(key)
    finally:
        kb.close()


if __name__ == "__main__":
    main()
