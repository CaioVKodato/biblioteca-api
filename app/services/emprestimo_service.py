from datetime import date, timedelta

from ..exceptions import (
    DadosInvalidosError,
    RecursoNaoEncontradoError,
    RegraDeNegocioError,
)
from ..models import Emprestimo


class EmprestimoService:
    def __init__(
        self,
        livro_repo,
        usuario_repo,
        emprestimo_repo,
        multa_service,
        prazo_dias=14,
        max_ativos=3,
        hoje=date.today,
    ):
        self._livros = livro_repo
        self._usuarios = usuario_repo
        self._emprestimos = emprestimo_repo
        self._multas = multa_service
        self.prazo_dias = prazo_dias
        self.max_ativos = max_ativos
        self._hoje = hoje

    def calcular_data_prevista(self, data_emprestimo):
        return data_emprestimo + timedelta(days=self.prazo_dias)

    def emprestar(self, usuario_id, livro_id, data_emprestimo=None):
        usuario = self._usuarios.buscar_por_id(usuario_id)
        if usuario is None:
            raise RecursoNaoEncontradoError("Usuário não encontrado")
        livro = self._livros.buscar_por_id(livro_id)
        if livro is None:
            raise RecursoNaoEncontradoError("Livro não encontrado")

        if usuario.tem_multa_pendente():
            raise RegraDeNegocioError("Usuário possui multa pendente")
        if self._emprestimos.contar_ativos_por_usuario(usuario_id) >= self.max_ativos:
            raise RegraDeNegocioError(
                f"Limite de {self.max_ativos} empréstimos ativos atingido"
            )
        if not livro.esta_disponivel():
            raise RegraDeNegocioError("Não há exemplares disponíveis")

        data = data_emprestimo or self._hoje()
        if data > self._hoje():
            raise DadosInvalidosError("Data de empréstimo não pode ser futura")

        emprestimo = Emprestimo(
            livro_id=livro_id,
            usuario_id=usuario_id,
            data_emprestimo=data,
            data_prevista=self.calcular_data_prevista(data),
        )
        livro.quantidade_disponivel -= 1
        self._livros.atualizar(livro)
        return self._emprestimos.adicionar(emprestimo)

    def devolver(self, emprestimo_id, data_devolucao=None):
        emprestimo = self.obter(emprestimo_id)
        if not emprestimo.esta_ativo():
            raise RegraDeNegocioError("Empréstimo já foi devolvido")

        data = data_devolucao or self._hoje()
        if data < emprestimo.data_emprestimo:
            raise DadosInvalidosError(
                "Data de devolução anterior à data do empréstimo"
            )

        emprestimo.data_devolucao = data
        emprestimo.multa = self._multas.calcular(emprestimo.data_prevista, data)
        self._emprestimos.registrar_devolucao(emprestimo)

        livro = self._livros.buscar_por_id(emprestimo.livro_id)
        livro.quantidade_disponivel += 1
        self._livros.atualizar(livro)

        if emprestimo.multa > 0:
            usuario = self._usuarios.buscar_por_id(emprestimo.usuario_id)
            self._usuarios.atualizar_multa(
                usuario.id, usuario.multa_pendente + emprestimo.multa
            )
        return emprestimo

    def obter(self, emprestimo_id):
        emprestimo = self._emprestimos.buscar_por_id(emprestimo_id)
        if emprestimo is None:
            raise RecursoNaoEncontradoError("Empréstimo não encontrado")
        return emprestimo

    def listar(self, usuario_id=None, apenas_ativos=False):
        return self._emprestimos.listar(usuario_id, apenas_ativos)

    def listar_atrasados(self, referencia=None):
        ref = referencia or self._hoje()
        return [
            e
            for e in self._emprestimos.listar(apenas_ativos=True)
            if e.esta_atrasado(ref)
        ]
