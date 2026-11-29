from datetime import date, timedelta


def _emprestar(client, usuario, livro, **extra):
    return client.post(
        "/emprestimos",
        json={"usuario_id": usuario["id"], "livro_id": livro["id"], **extra},
    )


def test_emprestimo_e_devolucao_persistem_no_banco(client, usuario, livro):
    resp = _emprestar(client, usuario, livro)
    assert resp.status_code == 201
    emp = resp.get_json()
    assert emp["ativo"] is True

    assert client.get(f"/livros/{livro['id']}").get_json()["quantidade_disponivel"] == 1

    resp = client.post(f"/emprestimos/{emp['id']}/devolucao")
    assert resp.status_code == 200
    assert resp.get_json()["ativo"] is False
    assert client.get(f"/livros/{livro['id']}").get_json()["quantidade_disponivel"] == 2


def test_devolucao_atrasada_registra_multa_no_usuario(client, usuario, livro):
    inicio = (date.today() - timedelta(days=20)).isoformat()
    emp = _emprestar(client, usuario, livro, data_emprestimo=inicio).get_json()

    devolvido = client.post(f"/emprestimos/{emp['id']}/devolucao").get_json()
    assert devolvido["multa"] == 12.0  # 6 dias x R$ 2,00

    assert client.get(f"/usuarios/{usuario['id']}").get_json()["multa_pendente"] == 12.0


def test_usuario_com_multa_e_bloqueado_ate_pagar(client, usuario, livro):
    inicio = (date.today() - timedelta(days=15)).isoformat()
    emp = _emprestar(client, usuario, livro, data_emprestimo=inicio).get_json()
    client.post(f"/emprestimos/{emp['id']}/devolucao")

    assert _emprestar(client, usuario, livro).status_code == 409

    pagamento = client.post(f"/usuarios/{usuario['id']}/multa/pagamento")
    assert pagamento.get_json()["valor_pago"] == 2.0
    assert _emprestar(client, usuario, livro).status_code == 201


def test_lista_emprestimos_ativos_do_usuario(client, usuario, livro):
    emp = _emprestar(client, usuario, livro).get_json()
    _emprestar(client, usuario, livro)
    client.post(f"/emprestimos/{emp['id']}/devolucao")

    ativos = client.get(f"/usuarios/{usuario['id']}/emprestimos?ativos=true").get_json()
    todos = client.get(f"/usuarios/{usuario['id']}/emprestimos").get_json()
    assert len(ativos) == 1
    assert len(todos) == 2


def test_lista_atrasados(client, usuario, livro):
    inicio = (date.today() - timedelta(days=30)).isoformat()
    _emprestar(client, usuario, livro, data_emprestimo=inicio)
    _emprestar(client, usuario, livro)
    atrasados = client.get("/emprestimos/atrasados").get_json()
    assert len(atrasados) == 1


def test_emprestimo_com_dados_invalidos(client, usuario, livro):
    assert client.post("/emprestimos", json={}).status_code == 400
    resp = _emprestar(client, usuario, livro, data_emprestimo="29/11/2026")
    assert resp.status_code == 400
    assert client.post("/emprestimos/999/devolucao").status_code == 404
