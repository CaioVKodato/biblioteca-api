import pytest

from app import create_app
from app.config import TestConfig


@pytest.fixture
def app():
    """Aplicação real com banco SQLite em memória (novo a cada teste)."""
    app = create_app(TestConfig)
    yield app
    app.extensions["biblioteca"]["db"].fechar()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def livro(client):
    resp = client.post(
        "/livros",
        json={"titulo": "Dom Casmurro", "autor": "Machado de Assis",
              "isbn": "8533302272", "quantidade": 2, "ano": 1899},
    )
    return resp.get_json()


@pytest.fixture
def usuario(client):
    resp = client.post("/usuarios", json={"nome": "Ana", "email": "ana@email.com"})
    return resp.get_json()
