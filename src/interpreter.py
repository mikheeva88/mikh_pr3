"""Интерпретатор учебной виртуальной машины (УВМ), вариант 18."""

import csv

from assembler import COMMANDS, NAMES_BY_CODE

MEMORY_SIZE = 4096
OPCODE_MASK = 0xF


class MachineError(Exception):
    """Ошибка при выполнении программы."""


def decode(code, address):
    """Прочитать команду из памяти команд и вернуть её поля и размер."""
    opcode = code[address] & OPCODE_MASK
    if opcode not in NAMES_BY_CODE:
        raise MachineError(f"неизвестный код операции {opcode} "
                           f"по адресу {address}")
    spec = COMMANDS[NAMES_BY_CODE[opcode]]
    end = address + spec["size"]
    if end > len(code):
        raise MachineError(f"команда по адресу {address} обрезана")
    value = int.from_bytes(code[address:end], "little")
    command = {}
    for field, start, width in spec["fields"]:
        command[field] = (value >> start) & ((1 << width) - 1)
    return command, spec["size"]


class Machine:
    """Учебная виртуальная машина: память команд и память данных."""

    def __init__(self, code):
        """Загрузить машинный код; память данных заполнить нулями."""
        self.code = code
        self.memory = [0] * MEMORY_SIZE
        self.handlers = {
            "load_const": self.load_const,
            "read": self.read,
            "write": self.write,
            "div": self.div,
        }

    def check(self, address):
        """Проверить, что адрес есть в памяти данных."""
        if address not in range(MEMORY_SIZE):
            raise MachineError(f"адрес {address} вне памяти "
                               f"(0..{MEMORY_SIZE - 1})")
        return address

    def load(self, address):
        """Прочитать значение из памяти данных."""
        return self.memory[self.check(address)]

    def store(self, address, value):
        """Записать значение в память данных."""
        self.memory[self.check(address)] = value

    def load_const(self, command):
        """Загрузка константы: память[C] = B."""
        self.store(command["C"], command["B"])

    def read(self, command):
        """Чтение: память[D] = память[память[C] + B]."""
        address = self.load(command["C"]) + command["B"]
        self.store(command["D"], self.load(address))

    def write(self, command):
        """Запись: память[память[C] + B] = память[D]."""
        address = self.load(command["C"]) + command["B"]
        self.store(address, self.load(command["D"]))

    def div(self, command):
        """Деление: память[D] = память[C] // память[память[B] + E]."""
        divisor = self.load(self.load(command["B"]) + command["E"])
        if not divisor:
            raise MachineError("деление на ноль")
        self.store(command["D"], self.load(command["C"]) // divisor)

    def run(self):
        """Основной цикл: прочитать команду, декодировать, выполнить."""
        address = 0
        while address < len(self.code):
            command, size = decode(self.code, address)
            name = NAMES_BY_CODE[command["A"]]
            if name not in self.handlers:
                raise MachineError(f"команда {name} не поддерживается")
            self.handlers[name](command)
            address += size

    def dump(self, path, start, end):
        """Сохранить значения памяти с адреса start по end в CSV."""
        if start > end:
            raise MachineError("начало диапазона больше конца")
        self.check(start)
        self.check(end)
        with open(path, "w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["address", "value"])
            for address in range(start, end + 1):
                writer.writerow([address, self.load(address)])
