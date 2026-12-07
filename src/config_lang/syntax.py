"""Синтаксический анализ исходного текста средствами Lark."""

from pathlib import Path

from lark import Lark, Tree
from lark.exceptions import UnexpectedCharacters, UnexpectedToken

_GRAMMAR = Path(__file__).with_name("grammar.lark")
_PARSER = Lark.open(str(_GRAMMAR), parser="lalr")
_END_OF_INPUT = "$END"
_TOKEN_LABELS = {
    _END_OF_INPUT: "конец файла",
    "NAME": "имя из букв A–Z",
    "NUMBER": "десятичное число",
    "_IS": "«is»",
    "_LBRACE": "«{»",
    "_RBRACE": "«}»",
    "_EQUAL": "«=»",
    "_OPEN_REFERENCE": "«.[»",
    "_CLOSE_REFERENCE": "«].»",
}


class TranslationError(ValueError):
    """Ошибка трансляции с позицией в исходном тексте."""

    def __init__(self, message: str, line: int, column: int) -> None:
        """Сохранить сообщение со строкой и столбцом, считая с единицы."""
        super().__init__(f"строка {line}, столбец {column} — {message}")


def _describe_syntax_error(
    source: str, error: UnexpectedCharacters | UnexpectedToken
) -> TranslationError:
    """Сформировать сообщение о неожиданном вводе и допустимых токенах."""
    if isinstance(error, UnexpectedToken):
        expected = error.expected
        if error.token.type == _END_OF_INPUT:
            line = source.count("\n") + 1
            column = len(source.rsplit("\n", 1)[-1]) + 1
            found = "конец файла"
        else:
            line, column = error.line, error.column
            found = repr(str(error.token))
    else:
        expected = error.allowed
        line, column = error.line, error.column
        found = repr(error.char)

    message = f"синтаксическая ошибка, получено {found}"
    if expected:
        names = ", ".join(_TOKEN_LABELS[name] for name in sorted(expected))
        message += f". Ожидалось {names}"
    return TranslationError(message, line, column)


def parse(source: str) -> Tree:
    """Разобрать документ и вернуть дерево объявлений и корневого значения."""
    try:
        return _PARSER.parse(source)
    except (UnexpectedCharacters, UnexpectedToken) as error:
        raise _describe_syntax_error(source, error) from None
