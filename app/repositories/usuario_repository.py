from ..models import Usuario


def _para_usuario(linha):
    if linha is None:
        return None
    return Usuario(
        id=linha["id"],
        nome=linha["nome"],
        email=linha["email"],
        multa_pendente=linha["multa_pendente"],
    )


class UsuarioRepository:
    def __init__(self, db):
        self._db = db

    def adicionar(self, usuario):
        usuario.id = self._db.executar(
            "INSERT INTO usuarios (nome, email, multa_pendente) VALUES (?, ?, ?)",
            (usuario.nome, usuario.email, usuario.multa_pendente),
        )
        return usuario

    def buscar_por_id(self, usuario_id):
        return _para_usuario(
            self._db.buscar_um("SELECT * FROM usuarios WHERE id = ?", (usuario_id,))
        )

    def buscar_por_email(self, email):
        return _para_usuario(
            self._db.buscar_um("SELECT * FROM usuarios WHERE email = ?", (email,))
        )

    def listar(self):
        linhas = self._db.buscar_todos("SELECT * FROM usuarios ORDER BY nome")
        return [_para_usuario(l) for l in linhas]

    def atualizar_multa(self, usuario_id, valor):
        self._db.executar(
            "UPDATE usuarios SET multa_pendente = ? WHERE id = ?", (valor, usuario_id)
        )
