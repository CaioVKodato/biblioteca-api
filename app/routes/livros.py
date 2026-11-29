from flask import Blueprint, jsonify, request

from . import servico

livros_bp = Blueprint("livros", __name__, url_prefix="/livros")


@livros_bp.post("")
def cadastrar_livro():
    livro = servico("livros").cadastrar(request.get_json(silent=True))
    return jsonify(livro.to_dict()), 201


@livros_bp.get("")
def listar_livros():
    livros = servico("livros").listar(request.args.get("busca"))
    return jsonify([l.to_dict() for l in livros])


@livros_bp.get("/<int:livro_id>")
def obter_livro(livro_id):
    return jsonify(servico("livros").obter(livro_id).to_dict())


@livros_bp.put("/<int:livro_id>")
def atualizar_livro(livro_id):
    dados = request.get_json(silent=True) or {}
    return jsonify(servico("livros").atualizar(livro_id, dados).to_dict())


@livros_bp.delete("/<int:livro_id>")
def remover_livro(livro_id):
    servico("livros").remover(livro_id)
    return "", 204
