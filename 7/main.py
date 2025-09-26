from enum import Enum
from typing import Type, Callable
from contextlib import contextmanager
import inspect

# Жизненные циклы
class LifeStyle(Enum):
    PER_REQUEST = 1
    SCOPED = 2
    SINGLETON = 3

# Инжектор
class Injector:
    def __init__(self):
        self._registrations = {}
        self._singletons = {}
        self._scoped_instances = {}

    def register(self, interface: Type, implementation: Type = None, lifestyle: LifeStyle = LifeStyle.PER_REQUEST, params: dict = None, factory: Callable = None):
        self._registrations[interface] = {
            'implementation': implementation,
            'lifestyle': lifestyle,
            'params': params or {},
            'factory': factory
        }

    def get_instance(self, interface: Type):
        reg = self._registrations.get(interface)
        if not reg:
            raise Exception(f"{interface} not registered")

        factory = reg['factory']
        lifestyle = reg['lifestyle']

        # Singleton
        if lifestyle == LifeStyle.SINGLETON:
            if interface not in self._singletons:
                self._singletons[interface] = factory() if factory else self._create_instance(reg['implementation'],
                                                                                              reg['params'])
            return self._singletons[interface]

        # Scoped
        if lifestyle == LifeStyle.SCOPED:
            if interface not in self._scoped_instances:
                self._scoped_instances[interface] = factory() if factory else self._create_instance(
                    reg['implementation'], reg['params'])
            return self._scoped_instances[interface]

        # PerRequest
        return factory() if factory else self._create_instance(reg['implementation'], reg['params'])

    def _create_instance(self, cls, params):
        sig = inspect.signature(cls.__init__)
        kwargs = {}
        for name, param in sig.parameters.items():
            if name == "self":
                continue
            if name in params:
                kwargs[name] = params[name]
            elif param.annotation in self._registrations:
                kwargs[name] = self.get_instance(param.annotation)
        return cls(**kwargs)

    @contextmanager
    def create_scope(self):
        self._scoped_instances = {}
        yield self
        self._scoped_instances = {}

# Интерфейсы
class ILogger:
    def log(self, message: str): ...

class IDataService:
    def get_data(self): ...

class IProcessor:
    def process(self): ...

# Реализации
class ConsoleLogger(ILogger):
    def log(self, message: str):
        print(f"[Console] {message}")

class FileLogger(ILogger):
    def log(self, message: str):
        print(f"[File] {message}")

class ApiDataService(IDataService):
    def __init__(self, logger: ILogger):
        self.logger = logger

    def get_data(self):
        self.logger.log("Получение данных из API")
        return "API_DATA"

class DbDataService(IDataService):
    def __init__(self, logger: ILogger):
        self.logger = logger

    def get_data(self):
        self.logger.log("Получение данных из БД")
        return "DB_DATA"

class SimpleProcessor(IProcessor):
    def __init__(self, data_service: IDataService, logger: ILogger):
        self.data_service = data_service
        self.logger = logger

    def process(self):
        data = self.data_service.get_data()
        self.logger.log(f"Обработка: {data}")

def custom_logger_factory():
    print("Фабрика создала логгер")
    return ConsoleLogger()

def configure_debug(injector: Injector):
    injector.register(ILogger, factory=custom_logger_factory, lifestyle=LifeStyle.SINGLETON)
    injector.register(IDataService, ApiDataService, LifeStyle.SCOPED)
    injector.register(IProcessor, SimpleProcessor, LifeStyle.PER_REQUEST)

def configure_release(injector: Injector):
    injector.register(ILogger, FileLogger, LifeStyle.SINGLETON)
    injector.register(IDataService, DbDataService, LifeStyle.SCOPED)
    injector.register(IProcessor, SimpleProcessor, LifeStyle.PER_REQUEST)

def main():
    injector = Injector()
    configure_debug(injector)

    print("1:")
    with injector.create_scope():
        processor1 = injector.get_instance(IProcessor)
        processor1.process()

        processor2 = injector.get_instance(IProcessor)
        processor2.process()

    print("\n2:")
    with injector.create_scope():
        processor3 = injector.get_instance(IProcessor)
        processor3.process()

main()
