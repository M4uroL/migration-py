"""
CLI do sistema de migrações.

Uso:
    python manage.py migrate          # aplica todas as pendentes
    python manage.py rollback         # reverte a última
    python manage.py rollback --steps 3
    python manage.py status           # exibe o estado atual
    python manage.py reset            # reverte TUDO (pede confirmação)
"""

import sys
import argparse
from migration_manager import MigrationManager


# ── Configuração da conexão ──────────────────────────────────────────────────
# Troque pela sua URL real:
#   MySQL:      "mysql+pymysql://user:senha@localhost/meu_db"
#   PostgreSQL: "postgresql+psycopg2://user:senha@localhost/meu_db"
#   SQLite:     "sqlite:///meu_banco.db"

DATABASE_URL    = "sqlite:///meu_banco.db"
MIGRATIONS_DIR  = "migrations"          # pasta onde ficam os arquivos de migração


# ── Entry-point ──────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        prog="manage.py",
        description="Gerenciador de migrações SQLAlchemy"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("migrate",  help="Aplica todas as migrações pendentes")
    subparsers.add_parser("status",   help="Exibe o estado das migrações")
    subparsers.add_parser("reset",    help="Reverte TODAS as migrações (cuidado!)")

    rb = subparsers.add_parser("rollback", help="Reverte as últimas N migrações")
    rb.add_argument("--steps", type=int, default=1,
                    help="Quantidade de migrações a reverter (padrão: 1)")

    args = parser.parse_args()
    manager = MigrationManager(DATABASE_URL, MIGRATIONS_DIR)

    match args.command:
        case "migrate":
            print("🚀 Executando migrações...")
            manager.migrate()

        case "rollback":
            print(f"↩️  Revertendo {args.steps} migração(ões)...")
            manager.rollback(steps=args.steps)

        case "status":
            manager.status()

        case "reset":
            manager.reset()


if __name__ == "__main__":
    main()
