"""Командная строка ассемблера УВМ (вариант 18)."""

import argparse
import sys

from assembler import (AssemblerError, assemble, encode, format_bytes,
                       parse_program)


def build_arguments():
    """Описать аргументы командной строки."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ "
                                     "(вариант 18)")
    modes = parser.add_subparsers(dest="mode", required=True)
    asm = modes.add_parser("asm", help="ассемблировать программу")
    asm.add_argument("source", help="исходный файл программы (CSV)")
    asm.add_argument("binary", help="двоичный файл-результат")
    asm.add_argument("--test", action="store_true",
                     help="режим тестирования")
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


def main():
    """Точка входа."""
    args = build_arguments().parse_args()
    try:
        run_assembler(args)
    except AssemblerError as error:
        print(f"Ошибка: {error}")
        return 1
    except OSError as error:
        print(f"Ошибка файла: {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
