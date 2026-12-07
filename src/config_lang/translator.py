"""Вычисление констант и преобразование разобранного значения в JSON."""

from decimal import Decimal
from typing import TypeAlias, cast

import simplejson
from lark import Token, v_args
from lark.exceptions import VisitError
from lark.visitors import Transformer_NonRecursive

from .syntax import TranslationError, parse

Value: TypeAlias = Decimal | dict[str, "Value"]
Entry: TypeAlias = tuple[Token, Value]


@v_args(inline=True)
class _Evaluator(Transformer_NonRecursive):
    """Обойти дерево слева направо и хранить константы одного файла."""

    def __init__(self) -> None:
        """Подготовить таблицу объявлений для текущего документа."""
        super().__init__()
        self.constants: dict[str, Value] = {}

    def number(self, token: Token) -> Decimal:
        """Прочитать десятичное число с точностью исходного текста."""
        return Decimal(token)

    def entry(self, name: Token, value: Value) -> Entry:
        """Сохранить имя с его позицией и вычисленное значение поля."""
        return name, value

    def dictionary(self, *entries: Entry) -> dict[str, Value]:
        """Собрать поля словаря и выявить повторяющиеся ключи."""
        result: dict[str, Value] = {}
        for name, value in entries:
            if name in result:
                message = f"ключ «{name}» уже задан в этом словаре"
                raise TranslationError(message, name.line, name.column)
            result[str(name)] = value
        return result

    def declaration(self, name: Token, value: Value) -> None:
        """Добавить вычисленную константу в таблицу объявлений."""
        if name in self.constants:
            message = f"константа «{name}» уже объявлена"
            raise TranslationError(message, name.line, name.column)
        self.constants[str(name)] = value

    def reference(self, name: Token) -> Value:
        """Подставить значение ранее объявленной константы."""
        if name not in self.constants:
            message = f"константа «{name}» не объявлена"
            raise TranslationError(message, name.line, name.column)
        return self.constants[str(name)]

    def start(self, *items: Value | None) -> Value:
        """Вернуть последнее значение дерева после обработки объявлений."""
        return cast(Value, items[-1])


def translate(source: str) -> str:
    """Разобрать конфигурацию, вычислить константы и вернуть текст JSON."""
    try:
        value = _Evaluator().transform(parse(source))
    except VisitError as error:
        if isinstance(error.orig_exc, TranslationError):
            raise error.orig_exc from None
        raise
    return simplejson.dumps(value, use_decimal=True, indent=2)
