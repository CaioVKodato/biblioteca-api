from datetime import date

import pytest

from app.services.multa_service import MultaService


@pytest.fixture
def multa():
    return MultaService(valor_por_dia=2.0, teto=50.0)


def test_sem_atraso_nao_gera_multa(multa):
    assert multa.calcular(date(2026, 1, 10), date(2026, 1, 10)) == 0


def test_devolucao_antecipada_nao_gera_multa(multa):
    assert multa.calcular(date(2026, 1, 10), date(2026, 1, 5)) == 0
    assert multa.dias_de_atraso(date(2026, 1, 10), date(2026, 1, 5)) == 0


def test_multa_proporcional_aos_dias_de_atraso(multa):
    assert multa.dias_de_atraso(date(2026, 1, 10), date(2026, 1, 15)) == 5
    assert multa.calcular(date(2026, 1, 10), date(2026, 1, 15)) == 10.0


def test_multa_limitada_ao_teto(multa):
    assert multa.calcular(date(2026, 1, 1), date(2026, 3, 1)) == 50.0


def test_valores_configuraveis():
    multa = MultaService(valor_por_dia=1.5, teto=5.0)
    assert multa.calcular(date(2026, 1, 1), date(2026, 1, 3)) == 3.0
    assert multa.calcular(date(2026, 1, 1), date(2026, 1, 10)) == 5.0
