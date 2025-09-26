from typing import Protocol, List
import re
import socket
import logging


# Протокол фильтра
class LogFilterProtocol(Protocol):
    def match(self, text: str) -> bool:
        ...


# Реализация фильтров

class SimpleLogFilter:
    def __init__(self, pattern: str):
        self.pattern = pattern

    def match(self, text: str) -> bool:
        return self.pattern in text


class ReLogFilter:
    def __init__(self, pattern: str):
        self.pattern = re.compile(pattern)

    def match(self, text: str) -> bool:
        return bool(self.pattern.search(text))


# Протокол обработчика
class LogHandlerProtocol(Protocol):
    def handle(self, text: str) -> None:
        ...


# Реализация обработчиков

class ConsoleHandler:
    def handle(self, text: str) -> None:
        print(f"[CONSOLE] {text}")


class FileHandler:
    def __init__(self, filename: str):
        self.filename = filename

    def handle(self, text: str) -> None:
        with open(self.filename, 'a') as f:
            f.write(f"{text}\n")


class SocketHandler:
    def __init__(self, host: str, port: int):
        self.address = (host, port)

    def handle(self, text: str) -> None:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.sendto(text.encode(), self.address)
        except Exception as e:
            print(f"[SOCKET ERROR] {e}")


class SyslogHandler:
    def __init__(self):
        self.logger = logging.getLogger("SyslogLogger")
        self.logger.setLevel(logging.INFO)
        handler = logging.FileHandler("syslog.log")
        self.logger.addHandler(handler)

    def handle(self, text: str) -> None:
        self.logger.info(text)


# Класс логгера

class Logger:
    def __init__(self, filters: List[LogFilterProtocol], handlers: List[LogHandlerProtocol]):
        self.filters = filters
        self.handlers = handlers

    def log(self, text: str) -> None:
        if all(f.match(text) for f in self.filters):
            for handler in self.handlers:
                handler.handle(text)


if __name__ == "__main__":
    log_filters = [
        SimpleLogFilter("ERROR"),
        ReLogFilter(r"ERR\d+")
    ]

    log_handlers = [
        ConsoleHandler(),
        FileHandler("log.txt"),
        SyslogHandler()
    ]

    logger = Logger(log_filters, log_handlers)

    # Примеры
    logger.log("INFO: Everything is fine")
    logger.log("ERROR: Something went wrong")
    logger.log("ERROR: Critical failure ERR42")
