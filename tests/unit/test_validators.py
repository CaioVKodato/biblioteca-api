from datetime import date

import pytest

from app.exceptions import DadosInvalidosError
from app.validators import (
    converter_data,
    normalizar_isbn,
    validar_ano,
    validar_campos_obrigatorios,
    validar_email,
    validar_quantidade,
)


def test_campos_obrigatorios_ok():
    validar_campos_obrigatorios({"a": 1, "b": "x"}, ["a", "b"])


def test_campos_obrigatorios_ausentes():
    with pytest.raises(DadosInvalidosError, match="b, c"):
        validar_campos_obrigatorios({"a": 1, "b": ""}, ["a", "b", "c"])


def test_corpo_nao_json():
    with pytest.raises(DadosInvalidosError):
        validar_campos_obrigatorios(None, ["a"])


@pytest.mark.parametrize("email", ["ana@email.com", "  Ana@Email.COM "])
def test_email_valido_e_normalizado(email):
    assert validar_email(email.strip()) == "ana@email.com"


@pytest.mark.parametrize("email", ["ana", "ana@", "@email.com", 123, None])
def test_email_invalido(email):
    with pytest.raises(DadosInvalidosError):
        validar_email(email)


def test_isbn_normalizado():
    assert normalizar_isbn("978-85-333-0227-3") == "9788533302273"
    assert normalizar_isbn("8533302272") == "8533302272"


@pytest.mark.parametrize("isbn", ["123", "abc1234567", "97885333022731"])
def test_isbn_invalido(isbn):
    with pytest.raises(DadosInvalidosError):
        normalizar_isbn(isbn)


@pytest.mark.parametrize("valor", [0, -1, "3", 2.5, True])
def test_quantidade_invalida(valor):
    with pytest.raises(DadosInvalidosError):
        validar_quantidade(valor)


def test_ano_valido_e_opcional():
    assert validar_ano(None) is None
    assert validar_ano(1899) == 1899


@pytest.mark.parametrize("ano", [1000, date.today().year + 1, "2000"])
def test_ano_invalido(ano):
    with pytest.raises(DadosInvalidosError):
        validar_ano(ano)


def test_converter_data():
    assert converter_data("2026-11-29") == date(2026, 11, 29)
    assert converter_data(None) is None
    with pytest.raises(DadosInvalidosError):
        converter_data("29/11/2026")
