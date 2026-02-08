# Estrutura

projeto-pandas/
├── pyproject.toml       # (Seu pom.xml - gerenciado pelo Poetry)
├── src/
│   ├── __init__.py
│   ├── database.py      # Configuração dos Engines (SQLAlchemy)
│   ├── repositories.py  # Queries SQL (Separadas da lógica)
│   ├── service.py       # Lógica de cruzamento (Pandas)
│   └── main.py          # Ponto de entrada (Typer/CLI)
└── .env                 # Senhas (NUNCA no código)