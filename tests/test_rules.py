from schema_validator.rules import Custom, MaxLength, MaxValue, MinLength, MinValue, OneOf, Pattern, Required, TypeIs


def test_required_rejects_none():
    assert Required().check(None) == "campo obrigatorio nao informado"


def test_required_accepts_value():
    assert Required().check("x") is None


def test_type_is_rejects_wrong_type():
    assert TypeIs(int).check("texto") is not None


def test_type_is_accepts_correct_type():
    assert TypeIs(int).check(5) is None


def test_min_length_rejects_short_string():
    assert MinLength(3).check("ab") is not None


def test_min_length_accepts_long_enough_string():
    assert MinLength(3).check("abc") is None


def test_max_length_rejects_long_string():
    assert MaxLength(5).check("abcdef") is not None


def test_min_value_rejects_below_minimum():
    assert MinValue(10).check(5) is not None


def test_max_value_rejects_above_maximum():
    assert MaxValue(10).check(15) is not None


def test_pattern_rejects_non_matching_value():
    assert Pattern(r"\d{5}-\d{3}", "CEP invalido").check("abc") is not None


def test_pattern_accepts_matching_value():
    assert Pattern(r"\d{5}-\d{3}", "CEP invalido").check("12345-678") is None


def test_one_of_rejects_value_not_in_list():
    assert OneOf(["ativo", "inativo"]).check("pendente") is not None


def test_one_of_accepts_value_in_list():
    assert OneOf(["ativo", "inativo"]).check("ativo") is None


def test_custom_rule_with_predicate():
    is_even = Custom(predicate=lambda v: v % 2 == 0, message="deve ser par")
    assert is_even.check(3) == "deve ser par"
    assert is_even.check(4) is None


def test_rules_skip_none_except_required():
    assert MinLength(5).check(None) is None
    assert Pattern(r"\d+", "erro").check(None) is None
