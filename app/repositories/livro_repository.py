from ..models import Livro


def _para_livro(linha):
    if linha is None:
        return None
    return Livro(
        id=linha["id"],
        titulo=linha["titulo"],
        autor=linha["autor"],
        isbn=linha["isbn"],
        ano=linha["ano"],
        quantidade_total=linha["quantidade_total"],
        quantidade_disponivel=linha["quantidade_disponivel"],
    )


class LivroRepository:
    def __init__(self, db):
        self._db = db

    def adicionar(self, livro):
        livro.id = self._db.executar(
            "INSERT INTO livros (titulo, autor, isbn, ano, quantidade_total, "
            "quantidade_disponivel) VALUES (?, ?, ?, ?, ?, ?)",
            (
                livro.titulo,
                livro.autor,
                livro.isbn,
                livro.ano,
                livro.quantidade_total,
                livro.quantidade_disponivel,
            ),
        )
        return livro

    def buscar_por_id(self, livro_id):
        return _para_livro(
            self._db.buscar_um("SELECT * FROM livros WHERE id = ?", (livro_id,))
        )

    def buscar_por_isbn(self, isbn):
        return _para_livro(
            self._db.buscar_um("SELECT * FROM livros WHERE isbn = ?", (isbn,))
        )

    def listar(self, termo=None):
        if termo:
            padrao = f"%{termo}%"
            linhas = self._db.buscar_todos(
                "SELECT * FROM livros WHERE titulo LIKE ? OR autor LIKE ? "
                "ORDER BY titulo",
                (padrao, padrao),
            )
        else:
            linhas = self._db.buscar_todos("SELECT * FROM livros ORDER BY titulo")
        return [_para_livro(l) for l in linhas]

    def atualizar(self, livro):
        self._db.executar(
            "UPDATE livros SET titulo = ?, autor = ?, ano = ?, quantidade_total = ?, "
            "quantidade_disponivel = ? WHERE id = ?",
            (
                livro.titulo,
                livro.autor,
                livro.ano,
                livro.quantidade_total,
                livro.quantidade_disponivel,
                livro.id,
            ),
        )
        return livro

    def remover(self, livro_id):
        self._db.executar("DELETE FROM livros WHERE id = ?", (livro_id,))
