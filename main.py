import streamlit as st
from sqlalchemy import create_engine,inspect
import pandas as pd
from sql_generator import generate_sql
st.title("DB Agent")

db_type = st.sidebar.selectbox("Select DB Type", ["postgresql", "mysql"])
host = st.sidebar.text_input("Host")
port = st.sidebar.number_input("Port", min_value=1, max_value=65535, value=5432 if db_type == "postgresql" else 3306)
username = st.sidebar.text_input("Username")
password = st.sidebar.text_input("Password", type="password")
db_name = st.sidebar.text_input("Database Name")



def build_connection_uri(db_type, host, port, username, password, db_name):
    if db_type == "postgresql":
        return f"postgresql+psycopg2://{username}:{password}@{host}:{port}/{db_name}"
    elif db_type == "mysql":
        return f"mysql+pymysql://{username}:{password}@{host}:{port}/{db_name}"
    else:
        raise ValueError("Unsupported DB type")


uri = build_connection_uri(db_type, host, port, username, password, db_name)
engine = create_engine(uri)


try:
    df = pd.read_sql("SELECT 1", engine)
    st.success("Connected to DB!")
except Exception as e:
    st.error(f"Connection failed: {e}")



def get_schema(engine):
    inspector = inspect(engine)
    schema_lines = []

    for table_name in inspector.get_table_names():
        columns = inspector.get_columns(table_name)
        col_defs = ", ".join([f"{col['name']} ({col['type']})" for col in columns])
        schema_lines.append(f"{table_name}: {col_defs}")

    # Add relationships
    for table_name in inspector.get_table_names():
        foreign_keys = inspector.get_foreign_keys(table_name)
        for fk in foreign_keys:
            referred_table = fk.get('referred_table')
            referred_columns = fk.get('referred_columns', [])
            constrained_columns = fk.get('constrained_columns', [])
            for src, ref in zip(constrained_columns, referred_columns):
                schema_lines.append(f"{table_name}.{src} references {referred_table}.{ref}")

    return "\n".join(schema_lines)


schema = get_schema(engine)
natural_question = st.text_input("Ask your question (in plain English):")

if st.button("Generate SQL"):
    try:
        sql = generate_sql(natural_question, schema).replace("```sql", "").replace("```", "").strip()
        st.code(sql, language="sql")
        
        if sql.lower().startswith("select"):
            df = pd.read_sql(sql, engine)
            st.dataframe(df)
    except Exception as e:
        st.error(f"Error: {e}")


#st button to generate sql and run it





