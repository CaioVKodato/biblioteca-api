"""Entidades de domínio da biblioteca."""
from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class Livro:
    titulo: str
    autor: str
    isbn: str
    quantidade_total: int
    quantidade_disponivel: int
    ano: Optional[int] = None
    id: Optional[int] = None

    def esta_disponivel(self):
        return self.quantidade_disponivel > 0

    def to_dict(self):
        return {
            "id": self.id,
            "titulo": self.titulo,
            "autor": self.autor,
            "isbn": self.isbn,
            "ano": self.ano,
            "quantidade_total": self.quantidade_total,
            "quantidade_disponivel": self.quantidade_disponivel,
            "disponivel": self.esta_disponivel(),
        }


@dataclass
class Usuario:
    nome: str
    email: str
    multa_pendente: float = 0.0
    id: Optional[int] = None

    def tem_multa_pendente(self):
        return self.multa_pendente > 0

    def to_dict(self):
        return {
            "id": self.id,
            "nome": self.nome,
            "email": self.email,
            "multa_pendente": round(self.multa_pendente, 2),
        }


@dataclass
class Emprestimo:
    livro_id: int
    usuario_id: int
    data_emprestimo: date
    data_prevista: date
    data_devolucao: Optional[date] = None
    multa: float = 0.0
    id: Optional[int] = None

    def esta_ativo(self):
        return self.data_devolucao is None

    def esta_atrasado(self, referencia):
        return self.esta_ativo() and referencia > self.data_prevista

    def to_dict(self):
        return {
            "id": self.id,
            "livro_id": self.livro_id,
            "usuario_id": self.usuario_id,
            "data_emprestimo": self.data_emprestimo.isoformat(),
            "data_prevista": self.data_prevista.isoformat(),
            "data_devolucao": (
                self.data_devolucao.isoformat() if self.data_devolucao else None
            ),
            "multa": round(self.multa, 2),
            "ativo": self.esta_ativo(),
        }
