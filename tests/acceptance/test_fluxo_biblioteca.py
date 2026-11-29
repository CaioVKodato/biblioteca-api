"""Testes de aceitação: executados contra a aplicação REAL rodando
(servidor gunicorn), via HTTP, como um cliente de verdade faria.

URL alvo definida pela variável de ambiente BASE_URL
(padrão: http://localhost:5000).
"""
import os
import random
import time
from datetime import date, timedelta

import requests

BASE_URL = os.getenv("BASE_URL", "http://localhost:5000").rstrip("/")
TIMEOUT = 5


def _url(caminho):
    return f"{BASE_URL}{caminho}"


def _isbn_aleatorio():
    return "".join(random.choice("0123456789") for _ in range(13))


def _email_aleatorio():
    return f"leitor{random.randint(1, 10**9)}@teste.com"


def test_cenario_emprestimo_com_atraso_multa_e_pagamento():
    """
    Dado um livro e um leitor cadastrados,
    quando o leitor pega o livro e devolve 6 dias após o prazo,
    então recebe multa de R$ 12,00, fica bloqueado para novos empréstimos
    e, após pagar a multa, pode voltar a pegar livros.
    """
    livro = requests.post(_url("/livros"), timeout=TIMEOUT, json={
        "titulo": "Memórias Póstumas de Brás Cubas",
        "autor": "Machado de Assis",
        "isbn": _isbn_aleatorio(),
        "quantidade": 1,
    })
    assert livro.status_code == 201
    livro = livro.json()

    leitor = requests.post(_url("/usuarios"), timeout=TIMEOUT, json={
        "nome": "Leitor de Aceitação", "email": _email_aleatorio(),
    })
    assert leitor.status_code == 201
    leitor = leitor.json()

    inicio = (date.today() - timedelta(days=20)).isoformat()
    emp = requests.post(_url("/emprestimos"), timeout=TIMEOUT, json={
        "usuario_id": leitor["id"], "livro_id": livro["id"], "data_emprestimo": inicio,
    })
    assert emp.status_code == 201
    emp = emp.json()

    devolucao = requests.post(_url(f"/emprestimos/{emp['id']}/devolucao"), timeout=TIMEOUT)
    assert devolucao.status_code == 200
    assert devolucao.json()["multa"] == 12.0

    bloqueado = requests.post(_url("/emprestimos"), timeout=TIMEOUT, json={
        "usuario_id": leitor["id"], "livro_id": livro["id"],
    })
    assert bloqueado.status_code == 409

    pagamento = requests.post(
        _url(f"/usuarios/{leitor['id']}/multa/pagamento"), timeout=TIMEOUT
    )
    assert pagamento.status_code == 200
    assert pagamento.json()["valor_pago"] == 12.0

    liberado = requests.post(_url("/emprestimos"), timeout=TIMEOUT, json={
        "usuario_id": leitor["id"], "livro_id": livro["id"],
    })
    assert liberado.status_code == 201


def test_requisito_nao_funcional_tempo_de_resposta():
    """A listagem de livros deve responder em menos de 500 ms."""
    inicio = time.perf_counter()
    resp = requests.get(_url("/livros"), timeout=TIMEOUT)
    duracao = time.perf_counter() - inicio
    assert resp.status_code == 200
    assert duracao < 0.5, f"Resposta levou {duracao:.3f}s"
