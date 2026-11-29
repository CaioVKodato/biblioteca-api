from flask import Blueprint, current_app, jsonify

from . import servico

health_bp = Blueprint("health", __name__)


@health_bp.get("/health")
def health():
    banco_ok = servico("db").esta_saudavel()
    status = 200 if banco_ok else 503
    return (
        jsonify(
            {
                "status": "ok" if banco_ok else "erro",
                "banco": banco_ok,
                "versao": current_app.config["APP_VERSION"],
            }
        ),
        status,
    )
