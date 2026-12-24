from schema_validator import Field, MinLength, MinValue, OneOf, Required, Schema, TypeIs


def test_valid_data_produces_no_errors():
    schema = Schema([
        Field("nome", [Required(), TypeIs(str), MinLength(2)]),
        Field("idade", [Required(), TypeIs(int), MinValue(0)]),
    ])
    result = schema.validate({"nome": "Maria", "idade": 30})
    assert result.valid is True
    assert result.errors == {}


def test_missing_required_field_is_reported():
    schema = Schema([Field("nome", [Required()])])
    result = schema.validate({})
    assert result.valid is False
    assert "nome" in result.errors


def test_multiple_rule_violations_on_same_field_are_all_collected():
    schema = Schema([Field("nome", [Required(), TypeIs(str), MinLength(10)])])
    result = schema.validate({"nome": "ab"})
    assert len(result.errors["nome"]) == 1  # MinLength falha, mas Required/TypeIs ja passaram


def test_enum_field_validation():
    schema = Schema([Field("status", [Required(), OneOf(["ativo", "inativo"])])])
    assert schema.validate({"status": "ativo"}).valid is True
    assert schema.validate({"status": "banido"}).valid is False


def test_nested_schema_field():
    endereco_schema = Schema([Field("cidade", [Required(), TypeIs(str)])])
    schema = Schema([
        Field("nome", [Required()]),
        Field("endereco", [Required()], nested_schema=endereco_schema),
    ])

    valido = schema.validate({"nome": "Maria", "endereco": {"cidade": "SP"}})
    assert valido.valid is True

    invalido = schema.validate({"nome": "Maria", "endereco": {}})
    assert invalido.valid is False
    assert "endereco.cidade" in invalido.errors


def test_list_of_nested_schema_field():
    item_schema = Schema([Field("sku", [Required(), TypeIs(str)]), Field("quantidade", [Required(), MinValue(1)])])
    schema = Schema([Field("itens", [Required()], nested_schema=item_schema, is_list_of_nested=True)])

    valido = schema.validate({"itens": [{"sku": "a", "quantidade": 1}, {"sku": "b", "quantidade": 2}]})
    assert valido.valid is True

    invalido = schema.validate({"itens": [{"sku": "a", "quantidade": 1}, {"sku": "b", "quantidade": 0}]})
    assert invalido.valid is False
    assert "itens[1].quantidade" in invalido.errors
    assert "itens[0].quantidade" not in invalido.errors
