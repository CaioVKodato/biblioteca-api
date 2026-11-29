from datetime import date

from ..models import Emprestimo


def _para_emprestimo(linha):
    if linha is None:
        return None
    devolucao = linha["data_devolucao"]
    return Emprestimo(
        id=linha["id"],
        livro_id=linha["livro_id"],
        usuario_id=linha["usuario_id"],
        data_emprestimo=date.fromisoformat(linha["data_emprestimo"]),
        data_prevista=date.fromisoformat(linha["data_prevista"]),
        data_devolucao=date.fromisoformat(devolucao) if devolucao else None,
        multa=linha["multa"],
    )


class EmprestimoRepository:
    def __init__(self, db):
        self._db = db

    def adicionar(self, emprestimo):
        emprestimo.id = self._db.executar(
            "INSERT INTO emprestimos (livro_id, usuario_id, data_emprestimo, "
            "data_prevista) VALUES (?, ?, ?, ?)",
            (
                emprestimo.livro_id,
                emprestimo.usuario_id,
                emprestimo.data_emprestimo.isoformat(),
                emprestimo.data_prevista.isoformat(),
            ),
        )
        return emprestimo

    def buscar_por_id(self, emprestimo_id):
        return _para_emprestimo(
            self._db.buscar_um(
                "SELECT * FROM emprestimos WHERE id = ?", (emprestimo_id,)
            )
        )

    def listar(self, usuario_id=None, apenas_ativos=False):
        sql = "SELECT * FROM emprestimos WHERE 1 = 1"
        params = []
        if usuario_id is not None:
            sql += " AND usuario_id = ?"
            params.append(usuario_id)
        if apenas_ativos:
            sql += " AND data_devolucao IS NULL"
        sql += " ORDER BY id"
        return [_para_emprestimo(l) for l in self._db.buscar_todos(sql, params)]

    def contar_ativos_por_usuario(self, usuario_id):
        linha = self._db.buscar_um(
            "SELECT COUNT(*) AS total FROM emprestimos "
            "WHERE usuario_id = ? AND data_devolucao IS NULL",
            (usuario_id,),
        )
        return linha["total"]

    def contar_ativos_por_livro(self, livro_id):
        linha = self._db.buscar_um(
            "SELECT COUNT(*) AS total FROM emprestimos "
            "WHERE livro_id = ? AND data_devolucao IS NULL",
            (livro_id,),
        )
        return linha["total"]

    def registrar_devolucao(self, emprestimo):
        self._db.executar(
            "UPDATE emprestimos SET data_devolucao = ?, multa = ? WHERE id = ?",
            (emprestimo.data_devolucao.isoformat(), emprestimo.multa, emprestimo.id),
        )
        return emprestimo
