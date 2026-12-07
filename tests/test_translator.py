"""Проверки значений конфигурации и правил работы с константами."""

from decimal import Decimal
import json
import unittest

from config_lang.syntax import TranslationError
from config_lang.translator import translate


class TranslatorTests(unittest.TestCase):
    """Проверки результата разбора, подстановки и сериализации."""

    def test_exact_decimal_numbers(self):
        """Слова грамматики преобразуются в JSON-числа без потерь."""
        cases = {
            "17.25": Decimal("17.25"),
            ".5": Decimal(".5"),
            "0007.050": Decimal("7.050"),
            "0.0": Decimal("0.0"),
            "0.0000000000000000000000000000001234": Decimal("1.234e-31"),
            "99999999999999999999.1234567890123456789": Decimal(
                "99999999999999999999.1234567890123456789"
            ),
        }
        for source, expected in cases.items():
            with self.subTest(source=source):
                actual = json.loads(translate(source), parse_float=Decimal)
                self.assertIsInstance(actual, Decimal)
                self.assertEqual(actual, expected)

    def test_comments_and_nested_dictionaries(self):
        """Комментарии игнорируются на разных уровнях и в конце файла."""
        source = (
            "// заголовок\r\n"
            "{ // корень\r\n"
            "  VALUE = .5 // число\r\n"
            "  CHILD = {\r\n"
            "    VALUE = 1.0\r\n"
            "    EMPTY = {} // пустой словарь\r\n"
            "  }\r\n"
            "} // конец файла"
        )
        self.assertEqual(
            json.loads(translate(source)),
            {"VALUE": 0.5, "CHILD": {"VALUE": 1.0, "EMPTY": {}}},
        )

    def test_constant_aliases_and_nested_references(self):
        """Подставляются числа и словари, включая вложенные обращения."""
        source = """
RATIO is .25
BASE is { NESTED = { VALUE = .[RATIO]. } }
ALIAS is .[BASE].
{
    COPY = .[ALIAS].
    NUM = .[RATIO].
    NEXT = { COPY = .[BASE]. }
}
"""
        dictionary = {"NESTED": {"VALUE": 0.25}}
        self.assertEqual(
            json.loads(translate(source)),
            {"COPY": dictionary, "NUM": 0.25, "NEXT": {"COPY": dictionary}},
        )

    def test_root_reference(self):
        """Корень может быть обращением к числу или словарю."""
        self.assertEqual(json.loads(translate("N is .25\n.[N].")), 0.25)
        self.assertEqual(
            json.loads(translate("X is { A = 5.0 }\n.[X].")),
            {"A": 5.0},
        )

    def test_empty_root_dictionary(self):
        """Пустой словарь образует корректный JSON-объект."""
        self.assertEqual(json.loads(translate("{}")), {})

    def test_constant_table_is_local_to_each_file(self):
        """Константы между вызовами транслятора хранятся отдельно."""
        self.assertEqual(json.loads(translate("X is 1.0\n.[X].")), 1.0)
        with self.assertRaisesRegex(TranslationError, "не объявлена"):
            translate(".[X].")

    def test_semantic_errors_with_source_positions(self):
        """Проверяются необъявленные имена и повторные определения."""
        cases = [
            ("{X = .[MISSING].}", 1, 8, "не объявлена"),
            ("X is .[Y].\nY is 1.0\n.[X].", 1, 8, "не объявлена"),
            ("X is .[X].\n.[X].", 1, 8, "не объявлена"),
            ("X is 1.0\nX is 2.0\n{}", 2, 1, "уже объявлена"),
            ("{X = 1.0\n X = 2.0}", 2, 2, "уже задан"),
        ]
        for source, line, column, message in cases:
            with self.subTest(source=source):
                expected = f"строка {line}, столбец {column}.*{message}"
                with self.assertRaisesRegex(TranslationError, expected):
                    translate(source)
