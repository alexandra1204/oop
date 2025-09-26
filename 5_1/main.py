from typing import Protocol, TypeVar, Generic, Sequence, Optional
from dataclasses import dataclass, field
import json
import os

T = TypeVar("T")

# Класс пользователя
@dataclass(order=True)
class User:
    sort_index: str = field(init=False, repr=False)
    id: int
    name: str
    login: str
    password: str = field(repr=False)
    email: Optional[str] = None
    address: Optional[str] = None

    def __post_init__(self):
        self.sort_index = self.name

# Протокол CRUD-репозитория
class DataRepositoryProtocol(Protocol, Generic[T]):
    def get_all(self) -> Sequence[T]: ...
    def get_by_id(self, id: int) -> Optional[T]: ...
    def add(self, item: T) -> None: ...
    def update(self, item: T) -> None: ...
    def delete(self, item: T) -> None: ...

# Протокол репозитория пользователей
class UserRepositoryProtocol(DataRepositoryProtocol[User], Protocol):
    def get_by_login(self, login: str) -> Optional[User]: ...

# Общий репозиторий данных, хранение в файле
class FileDataRepository(Generic[T]):
    def __init__(self, path: str):
        self.path = path
        self.data: list[T] = []
        self.load()

    def load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path, 'r', encoding='utf-8') as f:
                    self.data = [User(**u) for u in json.load(f)]
            except (json.JSONDecodeError, IOError) as e:
                print(f"Ошибка при загрузке данных из {self.path}: {e}")
                self.data = []
        else:
            self.data = []

    def save(self):
        try:
            with open(self.path, 'w', encoding='utf-8') as f:
                json.dump([u.__dict__ for u in self.data], f, indent=2)
        except IOError as e:
            print(f"Ошибка при сохранении в {self.path}: {e}")

    def get_all(self) -> Sequence[T]:
        return sorted(self.data)

    def get_by_id(self, id: int) -> Optional[T]:
        return next((item for item in self.data if item.id == id), None)

    def add(self, item: T) -> None:
        self.data.append(item)
        self.save()

    def update(self, item: T) -> None:
        index = next((i for i, u in enumerate(self.data) if u.id == item.id), -1)
        if index != -1:
            self.data[index] = item
            self.save()

    def delete(self, item: T) -> None:
        self.data = [u for u in self.data if u.id != item.id]
        self.save()

# Репозиторий пользователей
class FileUserRepository(FileDataRepository[User], UserRepositoryProtocol):
    def get_by_login(self, login: str) -> Optional[User]:
        return next((u for u in self.data if u.login == login), None)

# Протокол сервиса авторизации
class AuthServiceProtocol(Protocol):
    def sign_in(self, user: User) -> None: ...
    def sign_out(self, user: User) -> None: ...
    @property
    def is_authorized(self) -> bool: ...
    @property
    def current_user(self) -> Optional[User]: ...

# Реализация авторизации с сохранением состояния
class FileAuthService(AuthServiceProtocol):
    def __init__(self, session_file: str, user_repo: UserRepositoryProtocol):
        self.session_file = session_file
        self.user_repo = user_repo
        self._current_user: Optional[User] = None
        self._auto_sign_in()

    def _auto_sign_in(self):
        if os.path.exists(self.session_file):
            try:
                with open(self.session_file, 'r', encoding='utf-8') as f:
                    login = f.read().strip()
                    user = self.user_repo.get_by_login(login)
                    if user:
                        self._current_user = user
            except IOError as e:
                print(f"Ошибка при чтении {self.session_file}: {e}")

    def sign_in(self, user: User) -> None:
        self._current_user = user
        try:
            with open(self.session_file, 'w', encoding='utf-8') as f:
                f.write(user.login)
        except IOError as e:
            print(f"Ошибка при записи в {self.session_file}: {e}")

    def sign_out(self, user: User) -> None:
        if self._current_user and self._current_user.id == user.id:
            self._current_user = None
            try:
                if os.path.exists(self.session_file):
                    os.remove(self.session_file)
            except OSError as e:
                print(f"Ошибка при удалении {self.session_file}: {e}")

    @property
    def is_authorized(self) -> bool:
        return self._current_user is not None

    @property
    def current_user(self) -> Optional[User]:
        return self._current_user

def main():
    try:
        repo = FileUserRepository("users.json")
        auth = FileAuthService("session.txt", repo)

        print("Авторизован:", auth.is_authorized)
        if auth.current_user:
            print("Текущий пользователь:", auth.current_user.name)

        # Добавление нового пользователя
        user1 = User(id=1, name="A", login="a", password="123", email="a@mail.com")
        repo.add(user1)

        # Редактирование пользователя
        user1.email = "aaaa@newmail.com"
        repo.update(user1)

        # Авторизация
        found = repo.get_by_login("a")
        if found and found.password == "123":
            auth.sign_in(found)

        print("Авторизован:", auth.is_authorized)
        if auth.current_user:
            print("Текущий пользователь:", auth.current_user.name)

        # Смена пользователя
        user2 = User(id=2, name="User", login="user", password="456")
        repo.add(user2)
        found2 = repo.get_by_login("user")
        if found2 and found2.password == "456":
            auth.sign_out(user1)
            auth.sign_in(found2)

        if auth.current_user:
            print("Сменили пользователя на:", auth.current_user.name)
            print("Если вы перезапустите программу, User будет авторизован автоматически.")
    except Exception as e:
        print(f"Необработанная ошибка: {e}")

main()