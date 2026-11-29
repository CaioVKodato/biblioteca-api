from datetime import date

import pytest

from app.exceptions import (
    DadosInvalidosError,
    RecursoNaoEncontradoError,
    RegraDeNegocioError,
)
from app.models import Livro, Usuario
from app.services.emprestimo_service import EmprestimoService
from app.services.multa_service import MultaService

from .fakes import FakeEmprestimoRepository, FakeLivroRepository, FakeUsuarioRepository

HOJE = date(2026, 11, 29)


@pytest.fixture
def repos():
    return FakeLivroRepository(), FakeUsuarioRepository(), FakeEmprestimoRepository()


@pytest.fixture
def service(repos):
    livros, usuarios, emprestimos = repos
    return EmprestimoService(
        livros, usuarios, emprestimos, MultaService(), prazo_dias=14,
        max_ativos=2, hoje=lambda: HOJE,
    )


def _livro(repos, quantidade=1):
    return repos[0].adicionar(
        Livro("Dom Casmurro", "Machado", "8533302272", quantidade, quantidade)
    )


def _usuario(repos, multa=0.0):
    return repos[1].adicionar(Usuario("Ana", "ana@email.com", multa_pendente=multa))


def test_emprestimo_reduz_disponibilidade_e_define_prazo(service, repos):
    livro, usuario = _livro(repos, 2), _usuario(repos)
    emp = service.emprestar(usuario.id, livro.id)
    assert emp.data_prevista == date(2026, 12, 13)
    assert repos[0].buscar_por_id(livro.id).quantidade_disponivel == 1


def test_nao_empresta_livro_indisponivel(service, repos):
    livro = _livro(repos, 1)
    u1 = _usuario(repos)
    u2 = repos[1].adicionar(Usuario("Bia", "bia@email.com"))
    service.emprestar(u1.id, livro.id)
    with pytest.raises(RegraDeNegocioError, match="exemplares"):
        service.emprestar(u2.id, livro.id)


def test_nao_empresta_para_usuario_com_multa(service, repos):
    livro, usuario = _livro(repos), _usuario(repos, multa=4.0)
    with pytest.raises(RegraDeNegocioError, match="multa"):
        service.emprestar(usuario.id, livro.id)


def test_respeita_limite_de_emprestimos_ativos(service, repos):
    livro, usuario = _livro(repos, 5), _usuario(repos)
    service.emprestar(usuario.id, livro.id)
    service.emprestar(usuario.id, livro.id)
    with pytest.raises(RegraDeNegocioError, match="Limite"):
        service.emprestar(usuario.id, livro.id)


def test_usuario_ou_livro_inexistente(service, repos):
    livro, usuario = _livro(repos), _usuario(repos)
    with pytest.raises(RecursoNaoEncontradoError):
        service.emprestar(999, livro.id)
    with pytest.raises(RecursoNaoEncontradoError):
        service.emprestar(usuario.id, 999)


def test_data_de_emprestimo_futura_e_rejeitada(service, repos):
    livro, usuario = _livro(repos), _usuario(repos)
    with pytest.raises(DadosInvalidosError):
        service.emprestar(usuario.id, livro.id, date(2026, 12, 25))


def test_devolucao_no_prazo_sem_multa(service, repos):
    livro, usuario = _livro(repos), _usuario(repos)
    emp = service.emprestar(usuario.id, livro.id)
    devolvido = service.devolver(emp.id, date(2026, 12, 10))
    assert devolvido.multa == 0
    assert not devolvido.esta_ativo()
    assert repos[0].buscar_por_id(livro.id).quantidade_disponivel == 1


def test_devolucao_atrasada_gera_multa_para_usuario(service, repos):
    livro, usuario = _livro(repos), _usuario(repos)
    emp = service.emprestar(usuario.id, livro.id, date(2026, 11, 1))
    devolvido = service.devolver(emp.id, HOJE)  # 14 dias de atraso
    assert devolvido.multa == 28.0
    assert repos[1].buscar_por_id(usuario.id).multa_pendente == 28.0


def test_nao_devolve_duas_vezes(service, repos):
    livro, usuario = _livro(repos), _usuario(repos)
    emp = service.emprestar(usuario.id, livro.id)
    service.devolver(emp.id)
    with pytest.raises(RegraDeNegocioError, match="devolvido"):
        service.devolver(emp.id)


def test_lista_apenas_atrasados(service, repos):
    livro, usuario = _livro(repos, 3), _usuario(repos)
    service.emprestar(usuario.id, livro.id, date(2026, 11, 1))
    service.emprestar(usuario.id, livro.id, HOJE)
    atrasados = service.listar_atrasados()
    assert len(atrasados) == 1
    assert atrasados[0].data_emprestimo == date(2026, 11, 1)
