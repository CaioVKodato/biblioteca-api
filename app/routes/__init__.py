"""Rotas HTTP (Blueprints Flask)."""
from flask import current_app


def servico(nome):
    """Obtém um serviço registrado na aplicação."""
    return current_app.extensions["biblioteca"][nome]
