"""Repositórios falsos em memória, usados para isolar os testes de unidade
do banco de dados."""
import copy


class _BaseFake:
    def __init__(self):
        self._itens = {}
        self._proximo_id = 1

    def _salvar(self, obj):
        if obj.id is None:
            obj.id = self._proximo_id
            self._proximo_id += 1
        self._itens[obj.id] = copy.copy(obj)
        return obj

    def buscar_por_id(self, item_id):
        item = self._itens.get(item_id)
        return copy.copy(item) if item else None


class FakeLivroRepository(_BaseFake):
    def adicionar(self, livro):
        return self._salvar(livro)

    def atualizar(self, livro):
        return self._salvar(livro)

    def buscar_por_isbn(self, isbn):
        return next((copy.copy(l) for l in self._itens.values() if l.isbn == isbn), None)

    def listar(self, termo=None):
        return list(self._itens.values())

    def remover(self, livro_id):
        self._itens.pop(livro_id, None)


class FakeUsuarioRepository(_BaseFake):
    def adicionar(self, usuario):
        return self._salvar(usuario)

    def buscar_por_email(self, email):
        return next(
            (copy.copy(u) for u in self._itens.values() if u.email == email), None
        )

    def listar(self):
        return list(self._itens.values())

    def atualizar_multa(self, usuario_id, valor):
        self._itens[usuario_id].multa_pendente = valor


class FakeEmprestimoRepository(_BaseFake):
    def adicionar(self, emprestimo):
        return self._salvar(emprestimo)

    def registrar_devolucao(self, emprestimo):
        return self._salvar(emprestimo)

    def listar(self, usuario_id=None, apenas_ativos=False):
        itens = list(self._itens.values())
        if usuario_id is not None:
            itens = [e for e in itens if e.usuario_id == usuario_id]
        if apenas_ativos:
            itens = [e for e in itens if e.esta_ativo()]
        return itens

    def contar_ativos_por_usuario(self, usuario_id):
        return len(self.listar(usuario_id, apenas_ativos=True))

    def contar_ativos_por_livro(self, livro_id):
        return len(
            [e for e in self.listar(apenas_ativos=True) if e.livro_id == livro_id]
        )
