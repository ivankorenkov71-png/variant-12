"""Проверки трёх конфигураций из разных предметных областей."""

import json
from pathlib import Path
import unittest

from config_lang.translator import translate

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class ExampleTests(unittest.TestCase):
    """Каждый входной файл даёт ожидаемый JSON-объект."""

    def check_example(self, filename, expected):
        """Сравнить результат трансляции примера с ожидаемыми значениями."""
        source = (EXAMPLES / filename).read_text(encoding="utf-8")
        self.assertEqual(json.loads(translate(source)), expected)

    def test_web_service(self):
        """Проверить порт, тайм-аут и параметры повторных запросов."""
        self.check_example(
            "web.cfg",
            {
                "SERVER": {"PORT": 8080, "TIMEOUT": 2.5},
                "RETRY": {"ATTEMPTS": 3, "BACKOFF": 0.25},
            },
        )

    def test_greenhouse(self):
        """Проверить переиспользуемый профиль полива."""
        self.check_example(
            "greenhouse.cfg",
            {
                "NORTH": {"MINIMUM": 0.35, "FLOW": 1.6},
                "SOUTH": {"MINIMUM": 0.35, "FLOW": 1.9},
            },
        )

    def test_printer(self):
        """Проверить температуры и вложенные параметры движения."""
        self.check_example(
            "printer.cfg",
            {
                "EXTRUDER": {"TEMPERATURE": 205},
                "BED": {"TEMPERATURE": 60},
                "MOTION": {
                    "SPEED": 45,
                    "LAYER": {"HEIGHT": 0.2, "WIDTH": 0.42},
                },
            },
        )
