"""Тесты задачи: вектор длины 8 делится на 196 (этап 5)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from assembler import assemble, parse_program
from interpreter import Machine

EXAMPLES = os.path.join(os.path.dirname(__file__), "..", "examples")
DIVISOR = 196


def run_task(name):
    """Выполнить программу задачи и вернуть вектор 10..17."""
    machine = Machine(assemble(parse_program(os.path.join(EXAMPLES, name))))
    machine.run()
    return machine.memory[10:18]


def expected(values):
    """Ожидаемый результат: каждый элемент, делённый нацело на 196."""
    return [value // DIVISOR for value in values]


class TestTask(unittest.TestCase):
    """Три примера с разными данными."""

    def test_task1(self):
        """Вектор 196, 392, ..., 1568."""
        values = [196, 392, 588, 784, 980, 1176, 1372, 1568]
        self.assertEqual(run_task("task1.csv"), expected(values))

    def test_task2(self):
        """Вектор с максимальным значением 4095 и нулём."""
        values = [4095, 3000, 2000, 1000, 500, 196, 195, 0]
        self.assertEqual(run_task("task2.csv"), expected(values))

    def test_task3(self):
        """Вектор с произвольными значениями."""
        values = [1960, 3920, 2940, 98, 1234, 2500, 3333, 4000]
        self.assertEqual(run_task("task3.csv"), expected(values))


if __name__ == "__main__":
    unittest.main()
