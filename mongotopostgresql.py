import pandas as pd
from pymongo import MongoClient
import psycopg2
from psycopg2.extras import execute_values

# ========================
# CONFIGURACIÓN
# ========================
MONGO_URI = "mongodb://localhost:27017"
MONGO_DB = "sports_db"

POSTGRES_CONN = {
    "dbname": "sports_dw",
    "user": "postgres",      
    "password": "12345",          
    "host": "localhost",
    "port": 5432
}

# ========================
# CONEXIÓN A MONGO
# ========================
mongo_client = MongoClient(MONGO_URI)
mongo_db = mongo_client[MONGO_DB]

# ========================
# CONEXIÓN A POSTGRES
# ========================
pg_conn = psycopg2.connect(**POSTGRES_CONN)
pg_cursor = pg_conn.cursor()

# ========================
# FUNCIÓN PARA MIGRAR
# ========================
def mongo_to_postgres(mongo_collection, postgres_table, field_mapping):
    records = list(mongo_db[mongo_collection].find())
    if not records:
        print(f"⚠️ No hay datos en la colección {mongo_collection}")
        return

    # Eliminar campo '_id' de Mongo
    for rec in records:
        rec.pop('_id', None)

    df = pd.DataFrame(records)

    # --- DEBUG: Mostrar datos iniciales ---
    print(f"\n📊 Datos crudos desde Mongo ({mongo_collection}):")
    print(df.head())
    print(df.dtypes)

    # Filtrar y renombrar columnas
    df = df[list(field_mapping.keys())]
    df.rename(columns=field_mapping, inplace=True)

    # Conversión explícita a enteros para football
    if "team_founded" in df.columns:
        df["team_founded"] = df["team_founded"].fillna(0).astype(int)
    if "venue_capacity" in df.columns:
        df["venue_capacity"] = df["venue_capacity"].fillna(0).astype(int)

    # Conversión para mma_fighter: Age a NULL si es NaN, entero si no
    if "age" in df.columns:
        df["age"] = df["age"].fillna(0).astype(int)

    # Convertir a tuplas para PostgreSQL
    tuples = [tuple(x) for x in df.to_numpy()]

    # Construir query dinámica
    columns = ",".join(df.columns)
    query = f"INSERT INTO {postgres_table} ({columns}) VALUES %s"

    try:
        execute_values(pg_cursor, query, tuples)
        pg_conn.commit()
        print(f"✅ Datos insertados en {postgres_table}: {len(df)} registros")
    except psycopg2.Error as e:
        pg_conn.rollback()
        print(f"❌ Error al insertar en {postgres_table}: {e}")
        raise


# ========================
# MIGRACIÓN: FOOTBALL
# ========================
mongo_to_postgres(
    mongo_collection="football_teams",
    postgres_table="sports.dim_football_team",
    field_mapping={
        "team_name": "team_name",
        "team_code": "team_code",
        "team_founded": "team_founded",
        "team_logo": "team_logo",
        "venue_name": "venue_name",
        "venue_city": "venue_city",
        "venue_capacity": "venue_capacity"
    }
)

# ========================
# MIGRACIÓN: NBA
# ========================
mongo_to_postgres(
    mongo_collection="basketball_teams",
    postgres_table="sports.dim_nba_team",
    field_mapping={
        "id": "api_team_id",
        "name": "team_name",
        "code": "team_code",
        "city": "city",
        "leagues_standard_conference": "conference"
    }
)

# ========================
# MIGRACIÓN: MMA
# ========================
mongo_to_postgres(
    mongo_collection="mma_fighters",
    postgres_table="sports.dim_mma_fighter",
    field_mapping={
        "id": "api_fighter_id",
        "name": "fighter_name",
        "age": "age",
        "gender": "gender",
        "category": "category",
        "team_name": "team_name"
    }
)

# ========================
# CERRAR CONEXIONES
# ========================
pg_cursor.close()
pg_conn.close()
mongo_client.close()

print("\n🚀 Migración completada con éxito.")
