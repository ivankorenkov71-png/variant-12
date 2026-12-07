"""Проверки грамматики и сообщений о синтаксических ошибках."""

import unittest

from config_lang.syntax import TranslationError, parse


class SyntaxTests(unittest.TestCase):
    """Примеры корректного и некорректного исходного текста."""

    def test_declaration_and_root(self):
        """Объявление и словарь разбираются как отдельные узлы."""
        tree = parse("LIMIT is 1.5\n{ VALUE = .[LIMIT]. }")
        self.assertEqual(
            [child.data for child in tree.children],
            ["declaration", "dictionary"],
        )

    def test_invalid_syntax(self):
        """Синтаксис отвергает лишние конструкции и сообщает позицию."""
        cases = {
            "": (1, 1),
            "{\n  A 1.0\n}": (2, 5),
            "{\n  b = .5\n}": (2, 3),
            "{A = 1}": (1, 6),
            "{A = 1.}": (1, 6),
            "{A = -.5}": (1, 6),
            "{A = 1.2e3}": (1, 9),
            "{A = 1.0, B = 2.0}": (1, 9),
            "{A = [1.0]}": (1, 6),
            "{A = \"text\"}": (1, 6),
            "{A = true}": (1, 6),
            "{A = .[B]}": (1, 9),
            "{A = .[B].": (1, 11),
            "{A = .[B].\n": (2, 1),
            "A = 1.0": (1, 3),
            "A is 1.0": (1, 9),
            "1.0 2.0": (1, 5),
            "1.0 /* комментарий */": (1, 5),
        }
        for source, (line, column) in cases.items():
            with self.subTest(source=source):
                expected = f"строка {line}, столбец {column}.*синтаксическая"
                with self.assertRaisesRegex(TranslationError, expected):
                    parse(source)
