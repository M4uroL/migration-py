# Sistema de Migrações com SQLAlchemy

Gerenciador de migrações de banco de dados feito com SQLAlchemy puro — sem dependências extras como Alembic.

## Instalação

```bash
pip install sqlalchemy
# Para MySQL:
pip install pymysql
# Para PostgreSQL:
pip install psycopg2-binary
```

## Estrutura de arquivos

```
projeto/
├── manage.py              ← CLI principal
├── migration_manager.py   ← Motor de migrações
└── migrations/            ← Pasta com os arquivos de migração
    ├── V001_criar_usuarios.py
    ├── V002_criar_produtos.py
    └── ...
```

## Como criar uma migração

Crie um arquivo `.py` dentro da pasta `migrations/`:

```python
from sqlalchemy import text
from migration_manager import Migration

class V005_MinhaNovaTabela(Migration):
    version = "V005"
    name    = "Criar tabela nova_tabela"

    def up(self, session):
        session.execute(text("""
            CREATE TABLE nova_tabela (
                id   INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL
            )
        """))

    def down(self, session):
        session.execute(text("DROP TABLE IF EXISTS nova_tabela"))
```

## Comandos disponíveis

```bash
# Aplica todas as migrações pendentes
python manage.py migrate

# Exibe o estado atual (aplicada / pendente)
python manage.py status

# Reverte a última migração aplicada
python manage.py rollback

# Reverte as últimas 3 migrações
python manage.py rollback --steps 3

# Reverte TUDO (pede confirmação)
python manage.py reset
```

## Exemplo de saída do status

```
┌─────────────────────────────────────────────────────┐
│            STATUS DAS MIGRAÇÕES                     │
├──────────┬──────────────────────────────┬───────────┤
│ Versão   │ Nome                         │ Estado    │
├──────────┼──────────────────────────────┼───────────┤
│ V001     │ Criar tabela usuarios        │ ✅ Aplicada│
│ V002     │ Criar tabela produtos        │ ✅ Aplicada│
│ V003     │ Adicionar coluna telefone    │ ⏳ Pendente│
└──────────┴──────────────────────────────┴───────────┘
```

## Configurando a URL do banco

Edite `manage.py`:

```python
# SQLite (desenvolvimento)
DATABASE_URL = "sqlite:///meu_banco.db"

# MySQL
DATABASE_URL = "mysql+pymysql://usuario:senha@localhost/nome_db"

# PostgreSQL
DATABASE_URL = "postgresql+psycopg2://usuario:senha@localhost/nome_db"
```
