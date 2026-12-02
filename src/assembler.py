"""Ассемблер учебной виртуальной машины (УВМ), вариант 18."""

import csv

COMMANDS = {
    "load_const": {
        "code": 4,
        "size": 6,
        "fields": [("A", 0, 4), ("B", 4, 12), ("C", 16, 31)],
    },
    "read": {
        "code": 8,
        "size": 9,
        "fields": [("A", 0, 4), ("B", 4, 5), ("C", 9, 31), ("D", 40, 31)],
    },
    "write": {
        "code": 3,
        "size": 9,
        "fields": [("A", 0, 4), ("B", 4, 5), ("C", 9, 31), ("D", 40, 31)],
    },
    "div": {
        "code": 5,
        "size": 13,
        "fields": [
            ("A", 0, 4), ("B", 4, 31), ("C", 35, 31),
            ("D", 66, 31), ("E", 97, 5),
        ],
    },
}

NAMES_BY_CODE = {spec["code"]: name for name, spec in COMMANDS.items()}


class AssemblerError(Exception):
    """Ошибка в тексте программы на языке ассемблера."""


def parse_number(text, line_number):
    """Перевести текст в целое число или сообщить об ошибке."""
    try:
        return int(text)
    except ValueError:
        raise AssemblerError(f"строка {line_number}: '{text}' — не число")


def parse_line(row, line_number):
    """Перевести одну строку CSV в команду — словарь «поле: значение»."""
    name = row[0].strip().lower()
    if name not in COMMANDS:
        raise AssemblerError(f"строка {line_number}: неизвестная команда "
                             f"'{name}'")
    spec = COMMANDS[name]
    operands = spec["fields"][1:]
    args = row[1:]
    if len(args) != len(operands):
        raise AssemblerError(f"строка {line_number}: у команды {name} "
                             f"должно быть операндов: {len(operands)}")
    command = {"A": spec["code"]}
    for (field, start, width), text in zip(operands, args):
        value = parse_number(text.strip(), line_number)
        if value not in range(1 << width):
            raise AssemblerError(f"строка {line_number}: поле {field}={value}"
                                 f" не помещается в {width} бит")
        command[field] = value
    return command


def is_skipped(row):
    """Пустая строка или комментарий (начинается с #) пропускаются."""
    return not row or not row[0].strip() or row[0].strip().startswith("#")


def parse_program(path):
    """Прочитать программу из CSV-файла в промежуточное представление."""
    program = []
    with open(path, encoding="utf-8", newline="") as file:
        for line_number, row in enumerate(csv.reader(file), start=1):
            if not is_skipped(row):
                program.append(parse_line(row, line_number))
    return program


def format_command(command):
    """Записать команду в виде «A=4, B=506, C=21»."""
    return ", ".join(f"{field}={value}" for field, value in command.items())


def encode(command):
    """Перевести команду в байты машинного кода (little-endian)."""
    spec = COMMANDS[NAMES_BY_CODE[command["A"]]]
    value = 0
    for field, start, width in spec["fields"]:
        value |= command[field] << start
    return value.to_bytes(spec["size"], "little")


def assemble(program):
    """Перевести всю программу в машинный код."""
    return b"".join(encode(command) for command in program)


def format_bytes(data):
    """Записать байты в виде «0xA4, 0x1F, ...»."""
    return ", ".join(f"0x{byte:02X}" for byte in data)
