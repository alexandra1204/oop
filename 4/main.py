from typing import Protocol, List, Any

# Протокол для отслеживания изменений
class PropertyChangedListenerProtocol(Protocol):
    def on_property_changed(self, obj: Any, property_name: str) -> None:
        ...


# Протокол для классов, поддерживающих уведомления об изменениях
class DataChangedProtocol(Protocol):
    def add_property_changed_listener(self, listener: PropertyChangedListenerProtocol):
        ...

    def remove_property_changed_listener(self, listener: PropertyChangedListenerProtocol):
        ...


# Протокол для валидации изменений
class PropertyChangingListenerProtocol(Protocol):
    def on_property_changing(self, obj: Any, property_name: str, old_value: Any, new_value: Any) -> bool:
        ...


# Протокол для классов, поддерживающих валидацию изменений
class DataChangingProtocol(Protocol):
    def add_property_changing_listener(self, listener: PropertyChangingListenerProtocol):
        ...

    def remove_property_changing_listener(self, listener: PropertyChangingListenerProtocol):
        ...


# Реализация класса с поддержкой обоих протоколов
class Person(DataChangedProtocol, DataChangingProtocol):
    def __init__(self, name: str, age: int):
        self._name = name
        self._age = age
        self._changed_listeners: List[PropertyChangedListenerProtocol] = []
        self._changing_listeners: List[PropertyChangingListenerProtocol] = []

    def add_property_changed_listener(self, listener: PropertyChangedListenerProtocol):
        self._changed_listeners.append(listener)

    def remove_property_changed_listener(self, listener: PropertyChangedListenerProtocol):
        self._changed_listeners.remove(listener)

    def add_property_changing_listener(self, listener: PropertyChangingListenerProtocol):
        self._changing_listeners.append(listener)

    def remove_property_changing_listener(self, listener: PropertyChangingListenerProtocol):
        self._changing_listeners.remove(listener)

    def _notify_changing(self, property_name: str, old_value: Any, new_value: Any) -> bool:
        return all(listener.on_property_changing(self, property_name, old_value, new_value)
                   for listener in self._changing_listeners)

    def _notify_changed(self, property_name: str):
        for listener in self._changed_listeners:
            listener.on_property_changed(self, property_name)

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value: str):
        if self._notify_changing("name", self._name, value):
            self._name = value
            self._notify_changed("name")

    @property
    def age(self):
        return self._age

    @age.setter
    def age(self, value: int):
        if self._notify_changing("age", self._age, value):
            self._age = value
            self._notify_changed("age")


# Пример слушателя, который просто сообщает об изменении
class PrintChangedListener:
    def on_property_changed(self, obj: Any, property_name: str) -> None:
        print(f"[CHANGED] Property '{property_name}' changed on {obj}.")


# Пример валидатора, запрещающего отрицательный возраст
class AgeValidator:
    def on_property_changing(self, obj: Any, property_name: str, old_value: Any, new_value: Any) -> bool:
        if property_name == "age" and (not isinstance(new_value, int) or new_value < 0):
            print(f"[INVALID] Attempted to set invalid age: {new_value}")
            return False
        return True


# валидатор: имя не может быть пустым
class NameValidator:
    def on_property_changing(self, obj: Any, property_name: str, old_value: Any, new_value: Any) -> bool:
        if property_name == "name" and (not isinstance(new_value, str) or not new_value.strip()):
            print(f"[INVALID] Attempted to set empty name")
            return False
        return True


if __name__ == "__main__":
    person = Person("A", 30)
    person.add_property_changed_listener(PrintChangedListener())
    person.add_property_changing_listener(AgeValidator())
    person.add_property_changing_listener(NameValidator())

    person.age = 35
    person.name = "B"
    person.age = -5
    person.name = "   "
