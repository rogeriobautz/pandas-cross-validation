import streamlit as st
import pandas as pd
from sqlalchemy import text
from src.config import engine_mysql, engine_pg

st.set_page_config(page_title="Data Cross-Check", layout="wide")

st.title("📊 Cruzamento de Dados: MySQL ↔ Postgres")

@st.cache_data(show_spinner=False)
def load_data(sufixo_escolhido):
    # 1. Busca no MySQL já filtrando pelo sufixo (Menos custoso)
    # Simulação de timeout: adicione SLEEP(10) na query para testar o erro novamente
    query_m = f"SELECT * FROM products WHERE path LIKE '%{sufixo_escolhido}%' LIMIT 100"
    
    # timeout=5 segundos para proteção
    with engine_mysql.connect().execution_options(timeout=5) as conn:
        df_m = pd.read_sql(text(query_m), conn)
    
    # 2. Extração Universal do ID (Independente de barra final ou sufixo)
    df_m['urn_id'] = df_m['path'].str.extract(r"products/v2/([^/]+)")[0]
    
    lista_ids = df_m['urn_id'].dropna().unique().tolist()
    if not lista_ids:
        return pd.DataFrame()
    
    # 3. Busca no Postgres
    ids_sql = ", ".join([f"'{i}'" for i in lista_ids])
    df_p = pd.read_sql(f"SELECT * FROM products_postgres WHERE urn_id IN ({ids_sql})", engine_pg)
    
    return pd.merge(df_m, df_p, on='urn_id', how='inner', suffixes=('_mysql', '_pg'))

# --- Interface ---
sufix = st.sidebar.text_input("Sufixo do Path (ex: balance, details)", "balance")

try:
    with st.spinner(f'Buscando registros de "{sufix}"...'):
        df = load_data(sufix)

    if not df.empty:
        c1, c2 = st.columns(2)
        c1.metric("Encontrados", len(df))
        st.dataframe(df, use_container_width=True)
        
        st.download_button("📥 Baixar CSV", df.to_csv(index=False), "data.csv", "text/csv")
    else:
        st.info("Nenhum dado encontrado para este filtro.")

except Exception as e:
    if "2013" in str(e) or "timeout" in str(e).lower():
        st.error("⌛ Timeout! O banco demorou demais para responder.")
        if st.button("🔄 Forçar Recarga"):
            st.cache_data.clear()
            st.rerun()
    else:
        st.exception(e)