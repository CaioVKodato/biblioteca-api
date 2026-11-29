from ..exceptions import RecursoNaoEncontradoError, RegraDeNegocioError
from ..models import Livro
from ..validators import (
    normalizar_isbn,
    validar_ano,
    validar_campos_obrigatorios,
    validar_quantidade,
)


class LivroService:
    def __init__(self, livro_repo, emprestimo_repo):
        self._livros = livro_repo
        self._emprestimos = emprestimo_repo

    def cadastrar(self, dados):
        validar_campos_obrigatorios(dados, ["titulo", "autor", "isbn", "quantidade"])
        isbn = normalizar_isbn(dados["isbn"])
        if self._livros.buscar_por_isbn(isbn):
            raise RegraDeNegocioError("Já existe um livro com este ISBN")
        quantidade = validar_quantidade(dados["quantidade"])
        livro = Livro(
            titulo=dados["titulo"].strip(),
            autor=dados["autor"].strip(),
            isbn=isbn,
            ano=validar_ano(dados.get("ano")),
            quantidade_total=quantidade,
            quantidade_disponivel=quantidade,
        )
        return self._livros.adicionar(livro)

    def obter(self, livro_id):
        livro = self._livros.buscar_por_id(livro_id)
        if livro is None:
            raise RecursoNaoEncontradoError("Livro não encontrado")
        return livro

    def listar(self, termo=None):
        return self._livros.listar(termo)

    def atualizar(self, livro_id, dados):
        livro = self.obter(livro_id)
        if "titulo" in dados:
            livro.titulo = str(dados["titulo"]).strip()
        if "autor" in dados:
            livro.autor = str(dados["autor"]).strip()
        if "ano" in dados:
            livro.ano = validar_ano(dados["ano"])
        if "quantidade" in dados:
            nova = validar_quantidade(dados["quantidade"])
            emprestados = livro.quantidade_total - livro.quantidade_disponivel
            if nova < emprestados:
                raise RegraDeNegocioError(
                    "Quantidade menor que o número de exemplares emprestados"
                )
            livro.quantidade_total = nova
            livro.quantidade_disponivel = nova - emprestados
        return self._livros.atualizar(livro)

    def remover(self, livro_id):
        self.obter(livro_id)
        if self._emprestimos.contar_ativos_por_livro(livro_id) > 0:
            raise RegraDeNegocioError("Livro possui empréstimos ativos")
        self._livros.remover(livro_id)
