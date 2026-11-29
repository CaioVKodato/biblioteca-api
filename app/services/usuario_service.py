from ..exceptions import RecursoNaoEncontradoError, RegraDeNegocioError
from ..models import Usuario
from ..validators import validar_campos_obrigatorios, validar_email


class UsuarioService:
    def __init__(self, usuario_repo):
        self._usuarios = usuario_repo

    def cadastrar(self, dados):
        validar_campos_obrigatorios(dados, ["nome", "email"])
        email = validar_email(dados["email"])
        if self._usuarios.buscar_por_email(email):
            raise RegraDeNegocioError("E-mail já cadastrado")
        usuario = Usuario(nome=dados["nome"].strip(), email=email)
        return self._usuarios.adicionar(usuario)

    def obter(self, usuario_id):
        usuario = self._usuarios.buscar_por_id(usuario_id)
        if usuario is None:
            raise RecursoNaoEncontradoError("Usuário não encontrado")
        return usuario

    def listar(self):
        return self._usuarios.listar()

    def pagar_multa(self, usuario_id):
        usuario = self.obter(usuario_id)
        if not usuario.tem_multa_pendente():
            raise RegraDeNegocioError("Usuário não possui multa pendente")
        valor_pago = usuario.multa_pendente
        self._usuarios.atualizar_multa(usuario_id, 0.0)
        usuario.multa_pendente = 0.0
        return usuario, valor_pago
