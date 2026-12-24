"""Regras de validacao individuais, cada uma reutilizavel em qualquer
campo de qualquer schema."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Callable


class Rule:
    def check(self, value: Any) -> str | None:
        """Devolve uma mensagem de erro em portugues, ou None se o valor for valido."""
        raise NotImplementedError


@dataclass
class Required(Rule):
    def check(self, value: Any) -> str | None:
        if value is None:
            return "campo obrigatorio nao informado"
        return None


@dataclass
class TypeIs(Rule):
    expected_type: type

    def check(self, value: Any) -> str | None:
        if value is None:
            return None  # ausencia e responsabilidade da regra Required
        if not isinstance(value, self.expected_type):
            return f"esperado tipo '{self.expected_type.__name__}', recebido '{type(value).__name__}'"
        return None


@dataclass
class MinLength(Rule):
    minimum: int

    def check(self, value: Any) -> str | None:
        if value is None:
            return None
        if len(value) < self.minimum:
            return f"tamanho minimo e {self.minimum}, recebido {len(value)}"
        return None


@dataclass
class MaxLength(Rule):
    maximum: int

    def check(self, value: Any) -> str | None:
        if value is None:
            return None
        if len(value) > self.maximum:
            return f"tamanho maximo e {self.maximum}, recebido {len(value)}"
        return None


@dataclass
class MinValue(Rule):
    minimum: float

    def check(self, value: Any) -> str | None:
        if value is None:
            return None
        if value < self.minimum:
            return f"valor minimo e {self.minimum}, recebido {value}"
        return None


@dataclass
class MaxValue(Rule):
    maximum: float

    def check(self, value: Any) -> str | None:
        if value is None:
            return None
        if value > self.maximum:
            return f"valor maximo e {self.maximum}, recebido {value}"
        return None


@dataclass
class Pattern(Rule):
    regex: str
    description: str = "formato invalido"

    def check(self, value: Any) -> str | None:
        if value is None:
            return None
        if not re.fullmatch(self.regex, value):
            return self.description
        return None


@dataclass
class OneOf(Rule):
    allowed_values: list[Any]

    def check(self, value: Any) -> str | None:
        if value is None:
            return None
        if value not in self.allowed_values:
            return f"valor deve ser um de {self.allowed_values}, recebido '{value}'"
        return None


@dataclass
class Custom(Rule):
    predicate: Callable[[Any], bool]
    message: str

    def check(self, value: Any) -> str | None:
        if value is None:
            return None
        if not self.predicate(value):
            return self.message
        return None
