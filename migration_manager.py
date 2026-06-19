"""
Sistema de Migrações com SQLAlchemy
Autor: Mauro de Lima
Descrição: Gerenciador de migrações de banco de dados usando SQLAlchemy puro.
"""

import os
import importlib.util
from datetime import datetime
from sqlalchemy import (
    create_engine, text, Column, Integer, String,
    DateTime, MetaData, Table, inspect
)
from sqlalchemy.orm import DeclarativeBase, Session


# ─────────────────────────────────────────────
# BASE E CONFIGURAÇÃO
# ─────────────────────────────────────────────

class Base(DeclarativeBase):
    pass


class MigrationRecord(Base):
    """Tabela de controle que registra cada migração aplicada."""
    __tablename__ = "migration_history"

    id        = Column(Integer, primary_key=True, autoincrement=True)
    version   = Column(String(50), unique=True, nullable=False)
    name      = Column(String(200), nullable=False)
    applied_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Migration {self.version} – {self.name}>"


# ─────────────────────────────────────────────
# CLASSE BASE PARA MIGRAÇÕES
# ─────────────────────────────────────────────

class Migration:
    """
    Classe base que toda migração deve herdar.

    Exemplo de uso:
        class V001_CriarTabelaUsuarios(Migration):
            version = "V001"
            name    = "Criar tabela usuarios"

            def up(self, session):
                session.execute(text('''
                    CREATE TABLE usuarios (
                        id    INTEGER PRIMARY KEY AUTOINCREMENT,
                        nome  TEXT NOT NULL,
                        email TEXT UNIQUE NOT NULL
                    )
                '''))

            def down(self, session):
                session.execute(text('DROP TABLE IF EXISTS usuarios'))
    """
    version: str = ""
    name: str    = ""

    def up(self, session: Session) -> None:
        """Aplica a migração (obrigatório implementar)."""
        raise NotImplementedError("Implemente o método up()")

    def down(self, session: Session) -> None:
        """Reverte a migração (obrigatório implementar)."""
        raise NotImplementedError("Implemente o método down()")


# ─────────────────────────────────────────────
# GERENCIADOR DE MIGRAÇÕES
# ─────────────────────────────────────────────

class MigrationManager:
    """
    Gerencia o ciclo de vida das migrações:
    - Carrega arquivos de migração de uma pasta
    - Aplica migrações pendentes (migrate)
    - Reverte a última migração (rollback)
    - Exibe o status atual (status)
    """

    def __init__(self, database_url: str, migrations_dir: str = "migrations"):
        self.engine = create_engine(database_url, echo=False)
        self.migrations_dir = migrations_dir
        self._ensure_history_table()

    # ── Inicialização ──────────────────────────

    def _ensure_history_table(self):
        """Cria a tabela de histórico se ainda não existir."""
        Base.metadata.create_all(self.engine)

    # ── Carregamento de arquivos ───────────────

    def _load_migrations(self) -> list[Migration]:
        """
        Lê a pasta de migrações, importa cada módulo e
        retorna instâncias ordenadas por versão.
        """
        if not os.path.isdir(self.migrations_dir):
            print(f"[AVISO] Pasta '{self.migrations_dir}' não encontrada.")
            return []

        instances: list[Migration] = []

        for filename in sorted(os.listdir(self.migrations_dir)):
            if not filename.endswith(".py") or filename.startswith("_"):
                continue

            filepath = os.path.join(self.migrations_dir, filename)
            module_name = filename[:-3]

            spec   = importlib.util.spec_from_file_location(module_name, filepath)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            # Procura classes que herdam de Migration
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if (
                    isinstance(attr, type)
                    and issubclass(attr, Migration)
                    and attr is not Migration
                    and attr.version
                ):
                    instances.append(attr())

        return sorted(instances, key=lambda m: m.version)

    # ── Consulta de estado ─────────────────────

    def _applied_versions(self, session: Session) -> set[str]:
        records = session.query(MigrationRecord).all()
        return {r.version for r in records}

    # ── Operações principais ───────────────────

    def migrate(self):
        """Aplica todas as migrações pendentes."""
        migrations = self._load_migrations()

        with Session(self.engine) as session:
            applied = self._applied_versions(session)
            pendentes = [m for m in migrations if m.version not in applied]

            if not pendentes:
                print("✅ Banco já está atualizado. Nenhuma migração pendente.")
                return

            for m in pendentes:
                print(f"  ⬆  Aplicando {m.version} – {m.name} ...", end=" ")
                try:
                    m.up(session)
                    session.add(MigrationRecord(version=m.version, name=m.name))
                    session.commit()
                    print("OK")
                except Exception as exc:
                    session.rollback()
                    print(f"ERRO\n     {exc}")
                    raise

    def rollback(self, steps: int = 1):
        """Reverte as últimas `steps` migrações aplicadas."""
        migrations = self._load_migrations()
        migration_map = {m.version: m for m in migrations}

        with Session(self.engine) as session:
            registros = (
                session.query(MigrationRecord)
                .order_by(MigrationRecord.applied_at.desc())
                .limit(steps)
                .all()
            )

            if not registros:
                print("ℹ️  Nenhuma migração aplicada para reverter.")
                return

            for registro in registros:
                m = migration_map.get(registro.version)
                if not m:
                    print(f"  ⚠️  Arquivo da migração {registro.version} não encontrado!")
                    continue

                print(f"  ⬇  Revertendo {m.version} – {m.name} ...", end=" ")
                try:
                    m.down(session)
                    session.delete(registro)
                    session.commit()
                    print("OK")
                except Exception as exc:
                    session.rollback()
                    print(f"ERRO\n     {exc}")
                    raise

    def status(self):
        """Exibe o estado atual de todas as migrações."""
        migrations = self._load_migrations()

        with Session(self.engine) as session:
            applied = self._applied_versions(session)

        print("\n┌─────────────────────────────────────────────────────┐")
        print("│            STATUS DAS MIGRAÇÕES                     │")
        print("├──────────┬──────────────────────────────┬───────────┤")
        print("│ Versão   │ Nome                         │ Estado    │")
        print("├──────────┼──────────────────────────────┼───────────┤")

        for m in migrations:
            estado = "✅ Aplicada" if m.version in applied else "⏳ Pendente"
            nome_truncado = m.name[:28].ljust(28)
            versao = m.version[:8].ljust(8)
            print(f"│ {versao} │ {nome_truncado} │ {estado} │")

        print("└──────────┴──────────────────────────────┴───────────┘\n")

    def reset(self):
        """Reverte TODAS as migrações aplicadas (cuidado!)."""
        with Session(self.engine) as session:
            total = session.query(MigrationRecord).count()

        if total == 0:
            print("ℹ️  Nenhuma migração aplicada.")
            return

        print(f"⚠️  Isso vai reverter {total} migração(ões). Confirme: [s/N] ", end="")
        resp = input().strip().lower()
        if resp == "s":
            self.rollback(steps=total)
        else:
            print("Operação cancelada.")
