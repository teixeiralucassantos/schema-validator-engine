# Schema Validator Engine

Motor de **validação de schema** com regras compostas e reutilizáveis
(`Required`, `TypeIs`, `MinLength`, `Pattern`, `OneOf`, `Custom`, etc.),
suportando **campos aninhados** e **listas de objetos validados
recursivamente** — no espírito do JSON Schema, porém em Python puro.

## Problema resolvido

Validar a forma de um payload (API, formulário, arquivo de configuração)
manualmente com `if`s aninhados fica ilegível rapidamente e esconde
qual regra falhou em qual campo. Este motor declara o schema como dados
e devolve, para cada campo inválido, a lista exata de mensagens de erro
— incluindo campos de objetos aninhados e itens de listas, com o
caminho completo (`itens[1].quantidade`).

## Funcionalidades

- **Regras** (`rules.py`): `Required`, `TypeIs`, `MinLength`,
  `MaxLength`, `MinValue`, `MaxValue`, `Pattern` (regex), `OneOf`
  (enum) e `Custom` (predicado arbitrário) — todas combináveis
  livremente num mesmo campo.
- **Schema aninhado** (`schema.py`): um campo pode ter seu próprio
  `Schema` (objeto aninhado) ou ser uma lista de objetos validados por
  um `Schema` (`is_list_of_nested=True`), com caminhos de erro
  corretos em ambos os casos.
- **Short-circuit por campo**: se uma regra já falhou para um campo, as
  regras seguintes daquele campo específico ainda são avaliadas, mas a
  descida para validação aninhada é pulada (evita erros em cascata sem
  sentido quando o próprio valor já é inválido).

## Arquitetura

```
src/schema_validator/
├── rules.py     # regras individuais reutilizaveis
└── schema.py       # campo, schema e logica de validacao recursiva
```

Zero dependências.

## Instalação

```bash
pip install -r requirements.txt
```

## Uso

```python
from schema_validator import Field, Required, TypeIs, MinValue, Schema

item_schema = Schema([
    Field("sku", [Required(), TypeIs(str)]),
    Field("quantidade", [Required(), MinValue(1)]),
])
pedido_schema = Schema([
    Field("cliente", [Required(), TypeIs(str)]),
    Field("itens", [Required()], nested_schema=item_schema, is_list_of_nested=True),
])

resultado = pedido_schema.validate({"cliente": "Maria", "itens": [{"sku": "a", "quantidade": 0}]})
print(resultado.valid)   # False
print(resultado.errors)  # {'itens[0].quantidade': ['valor minimo e 1, recebido 0']}
```

## Testes

```bash
pytest
```

Os testes cobrem cada regra individualmente (incluindo o comportamento
de pular quando o valor é `None`, exceto `Required`), dados totalmente
válidos, campo obrigatório ausente, múltiplas violações no mesmo campo,
validação de enum, schema aninhado (objeto dentro de objeto) e lista de
objetos aninhados — confirmando que o caminho do erro aponta para o
índice exato do item inválido na lista.

## Limitações conhecidas

- Não gera um schema a partir de um dataclass/Pydantic automaticamente
  — as regras são declaradas explicitamente (trade-off deliberado por
  simplicidade e zero dependências).
- Sem suporte a validação condicional entre campos (ex.: "campo B é
  obrigatório apenas se campo A for X") — daria para adicionar via
  `Custom` operando sobre o dict completo, mas não está pronto aqui.

## Licença

MIT — ver [LICENSE](LICENSE).
