"""Тесты интерпретатора: память, команды, дамп."""

import csv
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from assembler import assemble, encode, parse_program
from interpreter import Machine, MachineError, decode

EXAMPLES = os.path.join(os.path.dirname(__file__), "..", "examples")


def run_example(name):
    """Ассемблировать и выполнить программу из папки examples."""
    machine = Machine(assemble(parse_program(os.path.join(EXAMPLES, name))))
    machine.run()
    return machine


def run_commands(commands):
    """Выполнить список команд в промежуточном представлении."""
    machine = Machine(assemble(commands))
    machine.run()
    return machine


class TestCommands(unittest.TestCase):
    """Команды загрузки константы, чтения и записи (этап 3)."""

    def test_decode(self):
        """Декодирование возвращает те же поля и размер."""
        command = {"A": 8, "B": 28, "C": 500, "D": 614}
        self.assertEqual(decode(encode(command), 0), (command, 9))

    def test_load_const(self):
        """память[C] = B."""
        machine = run_commands([{"A": 4, "B": 506, "C": 21}])
        self.assertEqual(machine.memory[21], 506)

    def test_read(self):
        """память[D] = память[память[C] + B]."""
        machine = run_commands([
            {"A": 4, "B": 77, "C": 105},
            {"A": 4, "B": 100, "C": 1},
            {"A": 8, "B": 5, "C": 1, "D": 2},
        ])
        self.assertEqual(machine.memory[2], 77)

    def test_write(self):
        """память[память[C] + B] = память[D]."""
        machine = run_commands([
            {"A": 4, "B": 99, "C": 2},
            {"A": 4, "B": 200, "C": 1},
            {"A": 3, "B": 3, "C": 1, "D": 2},
        ])
        self.assertEqual(machine.memory[203], 99)

    def test_copy_program(self):
        """Программа копирования массива 10..14 -> 20..24."""
        machine = run_example("copy.csv")
        self.assertEqual(machine.memory[20:25], [11, 22, 33, 44, 55])
        self.assertEqual(machine.memory[10:15], [11, 22, 33, 44, 55])

    def test_address_out_of_memory(self):
        """Адрес за пределами памяти — ошибка."""
        with self.assertRaises(MachineError):
            run_commands([{"A": 4, "B": 1, "C": 5000}])

    def test_unknown_opcode(self):
        """Неизвестный код операции — ошибка."""
        with self.assertRaises(MachineError):
            Machine(bytes([0x0F, 0, 0, 0, 0, 0])).run()

    def test_dump(self):
        """Дамп памяти в CSV: заголовок и строки «адрес,значение»."""
        machine = run_commands([{"A": 4, "B": 7, "C": 3}])
        path = os.path.join(tempfile.gettempdir(), "uvm_dump_test.csv")
        machine.dump(path, 2, 4)
        with open(path, encoding="utf-8", newline="") as file:
            rows = list(csv.reader(file))
        os.remove(path)
        expected = [["address", "value"], ["2", "0"], ["3", "7"], ["4", "0"]]
        self.assertEqual(rows, expected)


class TestDivision(unittest.TestCase):
    """Команда деления (этап 4)."""

    def test_div(self):
        """память[D] = память[C] // память[память[B] + E]."""
        machine = run_commands([
            {"A": 4, "B": 100, "C": 10},
            {"A": 4, "B": 7, "C": 20},
            {"A": 4, "B": 15, "C": 11},
            {"A": 5, "B": 11, "C": 10, "D": 12, "E": 5},
        ])
        self.assertEqual(machine.memory[12], 14)

    def test_div_program(self):
        """Программа examples/div.csv."""
        machine = run_example("div.csv")
        self.assertEqual(machine.memory[12], 14)
        self.assertEqual(machine.memory[14], 585)

    def test_division_by_zero(self):
        """Деление на ноль — ошибка."""
        with self.assertRaises(MachineError):
            run_commands([{"A": 5, "B": 0, "C": 0, "D": 1, "E": 0}])


if __name__ == "__main__":
    unittest.main()
