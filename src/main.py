"""Командная строка ассемблера и интерпретатора УВМ (вариант 18)."""

import argparse
import sys

from assembler import (AssemblerError, assemble, encode, format_bytes,
                       parse_program)
from interpreter import Machine, MachineError


def build_arguments():
    """Описать аргументы командной строки."""
    parser = argparse.ArgumentParser(description="Ассемблер и "
                                     "интерпретатор УВМ (вариант 18)")
    modes = parser.add_subparsers(dest="mode", required=True)
    asm = modes.add_parser("asm", help="ассемблировать программу")
    asm.add_argument("source", help="исходный файл программы (CSV)")
    asm.add_argument("binary", help="двоичный файл-результат")
    asm.add_argument("--test", action="store_true",
                     help="режим тестирования")
    run = modes.add_parser("run", help="выполнить программу")
    run.add_argument("binary", help="двоичный файл с программой")
    run.add_argument("dump", help="файл для дампа памяти (CSV)")
    run.add_argument("start", type=int, help="начальный адрес дампа")
    run.add_argument("end", type=int, help="конечный адрес дампа")
    return parser


def run_assembler(args):
    """Ассемблировать программу и записать двоичный файл."""
    program = parse_program(args.source)
    code = assemble(program)
    with open(args.binary, "wb") as file:
        file.write(code)
    print(f"Ассемблировано команд: {len(program)}")
    if args.test:
        for command in program:
            print(format_bytes(encode(command)))


def run_interpreter(args):
    """Выполнить программу и сохранить дамп памяти."""
    with open(args.binary, "rb") as file:
        code = file.read()
    machine = Machine(code)
    machine.run()
    machine.dump(args.dump, args.start, args.end)
    print(f"Дамп памяти {args.start}..{args.end} сохранён в {args.dump}")


def main():
    """Точка входа: выбрать режим asm или run."""
    args = build_arguments().parse_args()
    try:
        if args.mode == "asm":
            run_assembler(args)
        else:
            run_interpreter(args)
    except (AssemblerError, MachineError) as error:
        print(f"Ошибка: {error}")
        return 1
    except OSError as error:
        print(f"Ошибка файла: {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
