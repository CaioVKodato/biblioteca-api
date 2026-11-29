"""Configurações da aplicação (lidas de variáveis de ambiente)."""
import os


class Config:
    DATABASE_PATH = os.getenv("DATABASE_PATH", "biblioteca.db")
    PRAZO_EMPRESTIMO_DIAS = int(os.getenv("PRAZO_EMPRESTIMO_DIAS", "14"))
    MAX_EMPRESTIMOS_ATIVOS = int(os.getenv("MAX_EMPRESTIMOS_ATIVOS", "3"))
    MULTA_POR_DIA = float(os.getenv("MULTA_POR_DIA", "2.0"))
    MULTA_MAXIMA = float(os.getenv("MULTA_MAXIMA", "50.0"))
    APP_VERSION = os.getenv("APP_VERSION", "dev")


class TestConfig(Config):
    TESTING = True
    DATABASE_PATH = ":memory:"
