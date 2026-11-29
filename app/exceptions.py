"""Exceções de domínio, cada uma mapeada para um status HTTP."""


class BibliotecaError(Exception):
    status_code = 400

    def __init__(self, mensagem):
        super().__init__(mensagem)
        self.mensagem = mensagem


class DadosInvalidosError(BibliotecaError):
    status_code = 400


class RecursoNaoEncontradoError(BibliotecaError):
    status_code = 404


class RegraDeNegocioError(BibliotecaError):
    status_code = 409
