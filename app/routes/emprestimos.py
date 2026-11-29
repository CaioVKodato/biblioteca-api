from flask import Blueprint, jsonify, request

from ..validators import converter_data, validar_campos_obrigatorios
from . import servico

emprestimos_bp = Blueprint("emprestimos", __name__, url_prefix="/emprestimos")


@emprestimos_bp.post("")
def criar_emprestimo():
    dados = request.get_json(silent=True)
    validar_campos_obrigatorios(dados, ["usuario_id", "livro_id"])
    emprestimo = servico("emprestimos").emprestar(
        dados["usuario_id"],
        dados["livro_id"],
        converter_data(dados.get("data_emprestimo"), "data_emprestimo"),
    )
    return jsonify(emprestimo.to_dict()), 201


@emprestimos_bp.get("")
def listar_emprestimos():
    ativos = request.args.get("ativos") == "true"
    emprestimos = servico("emprestimos").listar(apenas_ativos=ativos)
    return jsonify([e.to_dict() for e in emprestimos])


@emprestimos_bp.get("/atrasados")
def listar_atrasados():
    emprestimos = servico("emprestimos").listar_atrasados()
    return jsonify([e.to_dict() for e in emprestimos])


@emprestimos_bp.get("/<int:emprestimo_id>")
def obter_emprestimo(emprestimo_id):
    return jsonify(servico("emprestimos").obter(emprestimo_id).to_dict())


@emprestimos_bp.post("/<int:emprestimo_id>/devolucao")
def devolver(emprestimo_id):
    dados = request.get_json(silent=True) or {}
    emprestimo = servico("emprestimos").devolver(
        emprestimo_id,
        converter_data(dados.get("data_devolucao"), "data_devolucao"),
    )
    return jsonify(emprestimo.to_dict())
