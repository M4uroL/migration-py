"""
Migrações de exemplo para o sistema de gerenciamento.

Convenção de nomes: V{número}_{descricao}.py
As migrações são ordenadas pelo campo 'version'.
"""

from sqlalchemy.orm import Session
from sqlalchemy import text
from migration_manager import Migration


# ─── Migração 1: Criar tabela de usuários ───────────────────────────────────

class V001_CriarTabelaUsuarios(Migration):
    version = "V001"
    name    = "Criar tabela usuarios"

    def up(self, session: Session):
        session.execute(text("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                nome       TEXT    NOT NULL,
                email      TEXT    NOT NULL UNIQUE,
                criado_em  TEXT    DEFAULT (datetime('now'))
            )
        """))

    def down(self, session: Session):
        session.execute(text("DROP TABLE IF EXISTS usuarios"))


# ─── Migração 2: Criar tabela de produtos ───────────────────────────────────

class V002_CriarTabelaProdutos(Migration):
    version = "V002"
    name    = "Criar tabela produtos"

    def up(self, session: Session):
        session.execute(text("""
            CREATE TABLE IF NOT EXISTS produtos (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                nome       TEXT    NOT NULL,
                preco      REAL    NOT NULL DEFAULT 0.0,
                estoque    INTEGER NOT NULL DEFAULT 0,
                criado_em  TEXT    DEFAULT (datetime('now'))
            )
        """))

    def down(self, session: Session):
        session.execute(text("DROP TABLE IF EXISTS produtos"))


# ─── Migração 3: Adicionar coluna 'telefone' em usuarios ─────────────────────

class V003_AdicionarTelefoneUsuario(Migration):
    version = "V003"
    name    = "Adicionar coluna telefone em usuarios"

    def up(self, session: Session):
        session.execute(text("""
            ALTER TABLE usuarios ADD COLUMN telefone TEXT
        """))

    def down(self, session: Session):
        # SQLite não suporta DROP COLUMN diretamente — recriamos a tabela
        session.execute(text("""
            CREATE TABLE usuarios_backup AS
            SELECT id, nome, email, criado_em FROM usuarios
        """))
        session.execute(text("DROP TABLE usuarios"))
        session.execute(text("""
            ALTER TABLE usuarios_backup RENAME TO usuarios
        """))


# ─── Migração 4: Criar tabela de pedidos ────────────────────────────────────

class V004_CriarTabelaPedidos(Migration):
    version = "V004"
    name    = "Criar tabela pedidos com FK para usuarios"

    def up(self, session: Session):
        session.execute(text("""
            CREATE TABLE IF NOT EXISTS pedidos (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id   INTEGER NOT NULL,
                total        REAL    NOT NULL DEFAULT 0.0,
                status       TEXT    NOT NULL DEFAULT 'pendente',
                criado_em    TEXT    DEFAULT (datetime('now')),
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
            )
        """))

    def down(self, session: Session):
        session.execute(text("DROP TABLE IF EXISTS pedidos"))
