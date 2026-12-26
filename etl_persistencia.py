import sqlite3
from pathlib import Path
import pandas as pd


URL_ORIGEN = "https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv"
DB_PATH = Path("analytics.db")
SCHEMA_PATH = Path("schema.sql")


def extraer_datos(url: str) -> pd.DataFrame:
    """Extrae el dataset desde un origen remoto CSV con manejo de errores."""
    print(f"1. Extrayendo datos desde {url}...")
    try:
        df = pd.read_csv(url)
        print(f"   -> Registros extraídos: {len(df)}")
        return df
    except Exception as error:
        raise ConnectionError(f"Error al conectar o leer el origen de datos: {error}") from error


def transformar_datos(df: pd.DataFrame) -> pd.DataFrame:
    """Limpia nulos, normaliza columnas y crea una variable derivada."""
    print("2. Transformando y limpiando datos...")
    df_limpio = df.copy()

    # Normalizar nombres de columnas a snake_case
    df_limpio.columns = df_limpio.columns.str.strip().str.lower()

    # Seleccionar columnas clave para la capa analítica
    columnas = ["passengerid", "survived", "pclass", "sex", "age", "fare", "embarked"]
    df_limpio = df_limpio[columnas].rename(columns={"passengerid": "passenger_id"})

    # Eliminar duplicados por clave primaria
    df_limpio = df_limpio.drop_duplicates(subset=["passenger_id"])

    # Manejo de valores nulos
    df_limpio["age"] = df_limpio["age"].fillna(df_limpio["age"].median()).round(1)
    df_limpio["fare"] = df_limpio["fare"].fillna(df_limpio["fare"].median()).round(2)
    df_limpio["embarked"] = df_limpio["embarked"].fillna(df_limpio["embarked"].mode()[0])

    # Enriquecimiento: segmentación básica según tarifa
    df_limpio["fare_segment"] = pd.cut(
        df_limpio["fare"],
        bins=[-1, 15, 50, float("inf")],
        labels=["Baja", "Media", "Alta"],
    ).astype(str)

    print(f"   -> Registros listos para persistencia: {len(df_limpio)}")
    return df_limpio


def inicializar_base_datos(conn: sqlite3.Connection, schema_file: Path) -> None:
    """Ejecuta el DDL para crear la tabla de destino si no existe."""
    print(f"3. Verificando esquema DDL desde '{schema_file}'...")
    ddl = schema_file.read_text(encoding="utf-8")
    conn.executescript(ddl)


def cargar_datos(df: pd.DataFrame, db_path: Path, schema_file: Path) -> None:
    """Persiste los datos en SQLite de forma idempotente (evita duplicados)."""
    print(f"4. Cargando datos en SQLite ({db_path})...")
    conn = None
    try:
        conn = sqlite3.connect(db_path)
        inicializar_base_datos(conn, schema_file)

        # INSERT OR REPLACE evita duplicidad usando passenger_id como PRIMARY KEY
        query_upsert = """
            INSERT OR REPLACE INTO usuarios_ecommerce (
                passenger_id, survived, pclass, sex, age, fare, embarked, fare_segment
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """
        registros = list(df.itertuples(index=False, name=None))
        with conn:
            conn.executemany(query_upsert, registros)

        total_en_db = conn.execute("SELECT COUNT(*) FROM usuarios_ecommerce;").fetchone()[0]
        print(f"   -> Carga completada. Total actual en tabla: {total_en_db} filas.")
    except sqlite3.Error as error:
        raise RuntimeError(f"Error en la operación con SQLite: {error}") from error
    finally:
        if conn is not None:
            conn.close()


def ejecutar_pipeline() -> None:
    df_crudo = extraer_datos(URL_ORIGEN)
    df_transformado = transformar_datos(df_crudo)
    cargar_datos(df_transformado, DB_PATH, SCHEMA_PATH)
    print("\nPipeline ETL finalizado correctamente.")


if __name__ == "__main__":
    ejecutar_pipeline()
