"""Команда для чтения файла и вывода результата трансляции."""

import argparse
from pathlib import Path
import sys

from .syntax import TranslationError
from .translator import translate


def main(argv: list[str] | None = None) -> int:
    """Прочитать файл UTF-8, вывести JSON и вернуть код завершения."""
    parser = argparse.ArgumentParser(
        prog="config12",
        description="Преобразует конфигурацию варианта № 12 в JSON.",
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        required=True,
        metavar="ФАЙЛ",
        help="путь к исходной конфигурации в UTF-8",
    )
    source_path = parser.parse_args(argv).input
    try:
        source = source_path.read_text(encoding="utf-8")
        result = translate(source)
    except OSError as error:
        print(f"{source_path} — {error.strerror or error}", file=sys.stderr)
        return 1
    except (UnicodeError, TranslationError) as error:
        print(f"{source_path} — {error}", file=sys.stderr)
        return 1

    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
