"""Schema: um conjunto de campos, cada um com sua lista de regras.
Suporta campos aninhados (um Schema dentro de outro) e listas de itens
validados por um Schema."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .rules import Rule


@dataclass
class Field:
    name: str
    rules: list[Rule] = field(default_factory=list)
    nested_schema: "Schema | None" = None
    is_list_of_nested: bool = False


@dataclass
class ValidationResult:
    valid: bool
    errors: dict[str, list[str]]


class Schema:
    def __init__(self, fields: list[Field]):
        self.fields = fields

    def validate(self, data: dict) -> ValidationResult:
        errors = self._validate_into_dict(data)
        return ValidationResult(valid=len(errors) == 0, errors=errors)

    def _validate_into_dict(self, data: dict, path_prefix: str = "") -> dict[str, list[str]]:
        errors: dict[str, list[str]] = {}
        for field_def in self.fields:
            value = data.get(field_def.name) if isinstance(data, dict) else None
            full_name = f"{path_prefix}{field_def.name}"
            field_errors: list[str] = []

            for rule in field_def.rules:
                message = rule.check(value)
                if message is not None:
                    field_errors.append(message)

            if field_errors:
                errors[full_name] = field_errors
                continue  # nao desce para validacao aninhada se o campo ja esta invalido

            if field_def.nested_schema is not None and value is not None:
                if field_def.is_list_of_nested:
                    if not isinstance(value, list):
                        errors[full_name] = ["esperado uma lista de objetos"]
                    else:
                        for index, item in enumerate(value):
                            nested_errors = field_def.nested_schema._validate_into_dict(
                                item, path_prefix=f"{full_name}[{index}]."
                            )
                            errors.update(nested_errors)
                else:
                    nested_errors = field_def.nested_schema._validate_into_dict(value, path_prefix=f"{full_name}.")
                    errors.update(nested_errors)

        return errors
