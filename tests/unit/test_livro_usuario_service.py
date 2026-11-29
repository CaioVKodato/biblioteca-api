import pytest

from app.exceptions import RecursoNaoEncontradoError, RegraDeNegocioError
from app.models import Emprestimo
from app.services.livro_service import LivroService
from app.services.usuario_service import UsuarioService

from .fakes import FakeEmprestimoRepository, FakeLivroRepository, FakeUsuarioRepository

DADOS_LIVRO = {
    "titulo": " O Cortiço ",
    "autor": "Aluísio Azevedo",
    "isbn": "978-85-08-04040-4",
    "quantidade": 3,
    "ano": 1890,
}


@pytest.fixture
def emprestimos():
    return FakeEmprestimoRepository()


@pytest.fixture
def livros(emprestimos):
    return LivroService(FakeLivroRepository(), emprestimos)


@pytest.fixture
def usuarios():
    return UsuarioService(FakeUsuarioRepository())


def test_cadastra_livro_normalizando_dados(livros):
    livro = livros.cadastrar(DADOS_LIVRO)
    assert livro.id is not None
    assert livro.titulo == "O Cortiço"
    assert livro.isbn == "9788508040404"
    assert livro.quantidade_disponivel == 3


def test_nao_cadastra_isbn_duplicado(livros):
    livros.cadastrar(DADOS_LIVRO)
    with pytest.raises(RegraDeNegocioError):
        livros.cadastrar(DADOS_LIVRO)


def test_atualiza_quantidade_preservando_emprestados(livros):
    livro = livros.cadastrar(DADOS_LIVRO)
    livro.quantidade_disponivel = 1  # 2 emprestados
    livros._livros.atualizar(livro)
    atualizado = livros.atualizar(livro.id, {"quantidade": 5})
    assert atualizado.quantidade_disponivel == 3
    with pytest.raises(RegraDeNegocioError):
        livros.atualizar(livro.id, {"quantidade": 1})


def test_nao_remove_livro_com_emprestimo_ativo(livros, emprestimos):
    from datetime import date

    livro = livros.cadastrar(DADOS_LIVRO)
    emprestimos.adicionar(Emprestimo(livro.id, 1, date.today(), date.today()))
    with pytest.raises(RegraDeNegocioError):
        livros.remover(livro.id)


def test_obter_livro_inexistente(livros):
    with pytest.raises(RecursoNaoEncontradoError):
        livros.obter(42)


def test_cadastra_usuario_e_bloqueia_email_duplicado(usuarios):
    usuario = usuarios.cadastrar({"nome": "Ana", "email": "Ana@Email.com"})
    assert usuario.email == "ana@email.com"
    with pytest.raises(RegraDeNegocioError):
        usuarios.cadastrar({"nome": "Outra Ana", "email": "ana@email.com"})


def test_pagar_multa_zera_saldo(usuarios):
    usuario = usuarios.cadastrar({"nome": "Ana", "email": "ana@email.com"})
    usuarios._usuarios.atualizar_multa(usuario.id, 12.0)
    atualizado, pago = usuarios.pagar_multa(usuario.id)
    assert pago == 12.0
    assert atualizado.multa_pendente == 0


def test_pagar_multa_sem_debito(usuarios):
    usuario = usuarios.cadastrar({"nome": "Ana", "email": "ana@email.com"})
    with pytest.raises(RegraDeNegocioError):
        usuarios.pagar_multa(usuario.id)
