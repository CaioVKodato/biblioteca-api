"""Acesso ao banco SQLite."""
import os
import sqlite3
import threading

SCHEMA = """
CREATE TABLE IF NOT EXISTS livros (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    autor TEXT NOT NULL,
    isbn TEXT NOT NULL UNIQUE,
    ano INTEGER,
    quantidade_total INTEGER NOT NULL,
    quantidade_disponivel INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    multa_pendente REAL NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS emprestimos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    livro_id INTEGER NOT NULL REFERENCES livros(id),
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
    data_emprestimo TEXT NOT NULL,
    data_prevista TEXT NOT NULL,
    data_devolucao TEXT,
    multa REAL NOT NULL DEFAULT 0
);
"""


class Database:
    """Encapsula uma conexão SQLite compartilhada e thread-safe."""

    def __init__(self, caminho):
        if caminho != ":memory:":
            pasta = os.path.dirname(caminho)
            if pasta:
                os.makedirs(pasta, exist_ok=True)
        self._conn = sqlite3.connect(caminho, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._lock = threading.Lock()

    def criar_tabelas(self):
        with self._lock:
            self._conn.executescript(SCHEMA)
            self._conn.commit()

    def executar(self, sql, params=()):
        """Executa um comando de escrita e retorna o id da última linha."""
        with self._lock:
            cursor = self._conn.execute(sql, params)
            self._conn.commit()
            return cursor.lastrowid

    def buscar_um(self, sql, params=()):
        with self._lock:
            return self._conn.execute(sql, params).fetchone()

    def buscar_todos(self, sql, params=()):
        with self._lock:
            return self._conn.execute(sql, params).fetchall()

    def esta_saudavel(self):
        try:
            self.buscar_um("SELECT 1")
            return True
        except sqlite3.Error:
            return False

    def fechar(self):
        self._conn.close()
