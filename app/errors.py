"""Tratamento centralizado de erros, sempre respondendo em JSON."""
from flask import jsonify

from .exceptions import BibliotecaError


def registrar_handlers(app):
    @app.errorhandler(BibliotecaError)
    def tratar_erro_dominio(erro):
        return jsonify({"erro": erro.mensagem}), erro.status_code

    @app.errorhandler(404)
    def tratar_404(_erro):
        return jsonify({"erro": "Rota não encontrada"}), 404

    @app.errorhandler(405)
    def tratar_405(_erro):
        return jsonify({"erro": "Método não permitido"}), 405
