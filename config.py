import os
from dotenv import load_dotenv
from sqlalchemy import create_engine

# O 'load_dotenv' lê o arquivo .env e coloca as variáveis no "OS"
load_dotenv()

# MySQL
mysql_user = os.getenv("MYSQL_USER", "pyspark_user")
mysql_pass = os.getenv("MYSQL_PASSWORD", "pyspark_password")
mysql_database = os.getenv("MYSQL_DATABASE", "pyspark_db")
# PostgreSQL
pg_user = os.getenv("POSTGRES_USER", "postgres_user")
pg_pass = os.getenv("POSTGRES_PASSWORD", "postgres_password")
pg_database = os.getenv("POSTGRES_DATABASE", "pyspark_db")

# Conexões
engine_mysql = create_engine(
    f"mysql+pymysql://{mysql_user}:{mysql_pass}@localhost:3306/{mysql_database}",
    connect_args={'read_timeout': 5} # 5 segundos
)
engine_pg = create_engine(
    f"postgresql+psycopg2://{pg_user}:{pg_pass}@localhost:5432/{pg_database}",
    connect_args={'options': '-c statement_timeout=5000'} # 5 segundos
)

print(f"Conectando com o usuário: {engine_mysql.url.username} ao MySQL")
print(f"Conectando com o usuário: {engine_pg.url.username} ao PostgreSQL")
