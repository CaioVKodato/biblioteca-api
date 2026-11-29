def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_crud_de_livro(client, livro):
    assert livro["id"] == 1
    assert livro["disponivel"] is True

    resp = client.get(f"/livros/{livro['id']}")
    assert resp.status_code == 200
    assert resp.get_json()["titulo"] == "Dom Casmurro"

    resp = client.put(f"/livros/{livro['id']}", json={"titulo": "Dom Casmurro (ed. 2)"})
    assert resp.get_json()["titulo"] == "Dom Casmurro (ed. 2)"

    assert client.delete(f"/livros/{livro['id']}").status_code == 204
    assert client.get(f"/livros/{livro['id']}").status_code == 404


def test_busca_livros_por_autor(client, livro):
    client.post("/livros", json={"titulo": "Iracema", "autor": "José de Alencar",
                                 "isbn": "9788572326972", "quantidade": 1})
    resp = client.get("/livros?busca=Machado")
    titulos = [l["titulo"] for l in resp.get_json()]
    assert titulos == ["Dom Casmurro"]


def test_cadastro_de_livro_invalido_retorna_400(client):
    resp = client.post("/livros", json={"titulo": "Sem ISBN"})
    assert resp.status_code == 400
    assert "isbn" in resp.get_json()["erro"]


def test_isbn_duplicado_retorna_409(client, livro):
    resp = client.post("/livros", json={"titulo": "X", "autor": "Y",
                                        "isbn": "8533302272", "quantidade": 1})
    assert resp.status_code == 409


def test_cadastro_e_consulta_de_usuario(client, usuario):
    resp = client.get(f"/usuarios/{usuario['id']}")
    assert resp.status_code == 200
    assert resp.get_json()["multa_pendente"] == 0
    assert len(client.get("/usuarios").get_json()) == 1


def test_email_invalido_retorna_400(client):
    resp = client.post("/usuarios", json={"nome": "Ana", "email": "ana"})
    assert resp.status_code == 400


def test_rota_inexistente_retorna_json(client):
    resp = client.get("/nao-existe")
    assert resp.status_code == 404
    assert "erro" in resp.get_json()
