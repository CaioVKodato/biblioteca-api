"""Funções de validação de dados de entrada."""
import re
from datetime import date

from .exceptions import DadosInvalidosError

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validar_campos_obrigatorios(dados, campos):
    if not isinstance(dados, dict):
        raise DadosInvalidosError("Corpo da requisição deve ser um objeto JSON")
    faltando = [c for c in campos if dados.get(c) in (None, "")]
    if faltando:
        raise DadosInvalidosError(
            "Campos obrigatórios ausentes: " + ", ".join(faltando)
        )


def validar_email(email):
    if not isinstance(email, str) or not EMAIL_REGEX.match(email):
        raise DadosInvalidosError("E-mail inválido")
    return email.strip().lower()


def normalizar_isbn(isbn):
    """Remove hífens/espaços e exige 10 ou 13 dígitos."""
    limpo = re.sub(r"[-\s]", "", str(isbn))
    if not limpo.isdigit() or len(limpo) not in (10, 13):
        raise DadosInvalidosError("ISBN deve ter 10 ou 13 dígitos")
    return limpo


def validar_quantidade(valor):
    if isinstance(valor, bool) or not isinstance(valor, int) or valor < 1:
        raise DadosInvalidosError("Quantidade deve ser um inteiro maior que zero")
    return valor


def validar_ano(ano):
    if ano is None:
        return None
    if isinstance(ano, bool) or not isinstance(ano, int):
        raise DadosInvalidosError("Ano deve ser um número inteiro")
    if ano < 1450 or ano > date.today().year:
        raise DadosInvalidosError("Ano de publicação fora do intervalo válido")
    return ano


def converter_data(valor, campo="data"):
    """Converte 'AAAA-MM-DD' em date. Aceita None (retorna None)."""
    if valor is None:
        return None
    try:
        return date.fromisoformat(valor)
    except (TypeError, ValueError):
        raise DadosInvalidosError(f"{campo} deve estar no formato AAAA-MM-DD")
