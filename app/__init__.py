"""Fábrica da aplicação Flask da API de Biblioteca."""
from flask import Flask

from .config import Config
from .database import Database
from .errors import registrar_handlers
from .repositories.emprestimo_repository import EmprestimoRepository
from .repositories.livro_repository import LivroRepository
from .repositories.usuario_repository import UsuarioRepository
from .routes.emprestimos import emprestimos_bp
from .routes.health import health_bp
from .routes.livros import livros_bp
from .routes.usuarios import usuarios_bp
from .services.emprestimo_service import EmprestimoService
from .services.livro_service import LivroService
from .services.multa_service import MultaService
from .services.usuario_service import UsuarioService


def create_app(config=None):
    """Cria e configura a aplicação, montando todas as dependências."""
    app = Flask(__name__)
    app.config.from_object(config or Config)

    db = Database(app.config["DATABASE_PATH"])
    db.criar_tabelas()

    livro_repo = LivroRepository(db)
    usuario_repo = UsuarioRepository(db)
    emprestimo_repo = EmprestimoRepository(db)

    multa_service = MultaService(
        valor_por_dia=app.config["MULTA_POR_DIA"],
        teto=app.config["MULTA_MAXIMA"],
    )

    app.extensions["biblioteca"] = {
        "db": db,
        "livros": LivroService(livro_repo, emprestimo_repo),
        "usuarios": UsuarioService(usuario_repo),
        "emprestimos": EmprestimoService(
            livro_repo,
            usuario_repo,
            emprestimo_repo,
            multa_service,
            prazo_dias=app.config["PRAZO_EMPRESTIMO_DIAS"],
            max_ativos=app.config["MAX_EMPRESTIMOS_ATIVOS"],
        ),
    }

    app.register_blueprint(health_bp)
    app.register_blueprint(livros_bp)
    app.register_blueprint(usuarios_bp)
    app.register_blueprint(emprestimos_bp)
    registrar_handlers(app)

    return app
