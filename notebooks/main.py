# %%
import pandas as pd
from sqlalchemy import text
from src.config import engine_mysql, engine_pg

# Configurações de exibição do Pandas para o terminal/notebook
pd.set_option('display.max_colwidth', None)
pd.set_option('display.max_columns', None)

# %% [markdown]
# ### 1. Extração MySQL com Filtro de Banco e Resiliência
# %%
sufix = "balance"
# Usamos LIKE no banco para performance e LIMIT para controle
query_mysql = f"SELECT * FROM products WHERE path LIKE '%{sufix}%' LIMIT 100"

try:
    # Teste de timeout: mude para conn.execution_options(timeout=0.1) para forçar erro
    with engine_mysql.connect() as conn:
        df_mysql = pd.read_sql(text(query_mysql), conn)
except Exception as e:
    print(f"❌ Erro no MySQL: {e}")
    df_mysql = pd.DataFrame()

# Extração robusta do ID: pega tudo entre v2/ e a próxima barra
df_mysql['urn_id'] = df_mysql['path'].str.extract(r"products/v2/([^/]+)")[0]

# %% [markdown]
# ### 2. Busca no Postgres e Cruzamento
# %%
lista_ids = df_mysql['urn_id'].dropna().unique().tolist()
ids_sql = ", ".join([f"'{i}'" for i in lista_ids])

if ids_sql:
    query_pg = f"SELECT * FROM products_postgres WHERE urn_id IN ({ids_sql})"
    df_pg = pd.read_sql(query_pg, engine_pg)
    
    # Merge Final
    df_final = pd.merge(df_mysql, df_pg, on='urn_id', how='inner', suffixes=('_mysql', '_pg'))
else:
    df_final = pd.DataFrame()

# DICA: No VS Code, clique no ícone de 'tabela' na aba de variáveis para abrir o Viewer
df_final