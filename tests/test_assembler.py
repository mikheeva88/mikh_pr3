"""Тесты ассемблера: промежуточное представление и машинный код."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from assembler import AssemblerError, format_command, parse_program

SPEC_FILE = os.path.join(os.path.dirname(__file__), "..", "examples",
                         "spec_test.csv")


def parse_text(text):
    """Записать текст во временный файл и разобрать его."""
    file = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False,
                                       encoding="utf-8")
    file.write(text)
    file.close()
    try:
        return parse_program(file.name)
    finally:
        os.remove(file.name)


class TestIntermediate(unittest.TestCase):
    """Перевод текста в промежуточное представление (этап 1)."""

    def test_spec_fields(self):
        """Поля команд совпадают с тестами из спецификации."""
        expected = [
            "A=4, B=506, C=21",
            "A=8, B=28, C=500, D=614",
            "A=3, B=0, C=113, D=634",
            "A=5, B=274, C=985, D=58, E=21",
        ]
        program = parse_program(SPEC_FILE)
        self.assertEqual([format_command(c) for c in program], expected)

    def test_comments_and_empty_lines(self):
        """Комментарии и пустые строки пропускаются."""
        program = parse_text("# комментарий\n\nload_const,1,2\n")
        self.assertEqual(program, [{"A": 4, "B": 1, "C": 2}])

    def test_unknown_command(self):
        """Неизвестная команда — ошибка."""
        with self.assertRaises(AssemblerError):
            parse_text("jump,1,2\n")

    def test_wrong_operand_count(self):
        """Неверное число операндов — ошибка."""
        with self.assertRaises(AssemblerError):
            parse_text("read,1,2\n")

    def test_not_a_number(self):
        """Операнд не число — ошибка."""
        with self.assertRaises(AssemblerError):
            parse_text("load_const,abc,2\n")

    def test_field_overflow(self):
        """Константа больше 12 бит (4095) — ошибка."""
        with self.assertRaises(AssemblerError):
            parse_text("load_const,4096,2\n")

    def test_negative_value(self):
        """Отрицательное значение — ошибка."""
        with self.assertRaises(AssemblerError):
            parse_text("load_const,-1,2\n")


if __name__ == "__main__":
    unittest.main()
