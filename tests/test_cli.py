"""Проверки публичного интерфейса команды в отдельном процессе."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


def run_cli(*arguments: str) -> subprocess.CompletedProcess[str]:
    """Запустить модуль тем же Python, которым запущены тесты."""
    return subprocess.run(
        [sys.executable, "-m", "config_lang", *arguments],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=10,
        check=False,
    )


class CliTests(unittest.TestCase):
    """Проверки результата, потоков вывода и кодов завершения."""

    def setUp(self):
        """Назначить путь к конфигурации во временной папке."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.source = Path(folder.name) / "файл с пробелами.cfg"

    def test_json_is_written_to_stdout(self):
        """Длинная и короткая формы ключа дают одинаковый JSON."""
        self.source.write_text("// пример\n{ VALUE = .25 }", encoding="utf-8")
        for option in ("--input", "-i"):
            with self.subTest(option=option):
                result = run_cli(option, str(self.source))
                self.assertEqual(result.returncode, 0)
                self.assertEqual(result.stderr, "")
                self.assertEqual(json.loads(result.stdout), {"VALUE": 0.25})

    def test_input_errors_only_write_stderr(self):
        """Ошибки синтаксиса и констант не оставляют частичного JSON."""
        cases = [
            ("{\n A = \n}", "строка 3, столбец 1", "синтаксическая"),
            ("{ A = .[B]. }", "строка 1, столбец 9", "не объявлена"),
        ]
        for source, position, message in cases:
            with self.subTest(source=source):
                self.source.write_text(source, encoding="utf-8")
                result = run_cli("--input", str(self.source))
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
                self.assertIn(str(self.source), result.stderr)
                self.assertIn(position, result.stderr)
                self.assertIn(message, result.stderr)

    def test_missing_and_invalid_files(self):
        """Ошибки чтения файла также возвращаются через stderr."""
        missing = run_cli("--input", str(self.source))
        self.assertEqual(missing.returncode, 1)
        self.assertEqual(missing.stdout, "")
        self.assertIn(str(self.source), missing.stderr)

        self.source.write_bytes(b"\xff")
        invalid = run_cli("--input", str(self.source))
        self.assertEqual(invalid.returncode, 1)
        self.assertEqual(invalid.stdout, "")
        self.assertIn("utf-8", invalid.stderr.lower())

    def test_input_option_is_required(self):
        """Без пути к входному файлу аргументы отклоняются."""
        result = run_cli()
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("--input", result.stderr)

    def test_help(self):
        """Справка выводится в stdout и перечисляет входной ключ."""
        result = run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        self.assertIn("--input", result.stdout)
