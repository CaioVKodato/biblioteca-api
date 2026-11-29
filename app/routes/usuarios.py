from flask import Blueprint, jsonify, request

from . import servico

usuarios_bp = Blueprint("usuarios", __name__, url_prefix="/usuarios")


@usuarios_bp.post("")
def cadastrar_usuario():
    usuario = servico("usuarios").cadastrar(request.get_json(silent=True))
    return jsonify(usuario.to_dict()), 201


@usuarios_bp.get("")
def listar_usuarios():
    return jsonify([u.to_dict() for u in servico("usuarios").listar()])


@usuarios_bp.get("/<int:usuario_id>")
def obter_usuario(usuario_id):
    return jsonify(servico("usuarios").obter(usuario_id).to_dict())


@usuarios_bp.get("/<int:usuario_id>/emprestimos")
def emprestimos_do_usuario(usuario_id):
    servico("usuarios").obter(usuario_id)
    ativos = request.args.get("ativos") == "true"
    emprestimos = servico("emprestimos").listar(usuario_id, ativos)
    return jsonify([e.to_dict() for e in emprestimos])


@usuarios_bp.post("/<int:usuario_id>/multa/pagamento")
def pagar_multa(usuario_id):
    usuario, valor = servico("usuarios").pagar_multa(usuario_id)
    return jsonify({"usuario": usuario.to_dict(), "valor_pago": round(valor, 2)})
