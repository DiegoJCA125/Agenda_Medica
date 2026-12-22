import pandas as pd
from pathlib import Path

# 1. SE DEFINEN LAS RUTAS DELL PROYECTO
BASE_DIR = Path(__file__).resolve().parent.parent
RUTA_RAW = BASE_DIR / "data" / "raw"
RUTA_PROCESSED = BASE_DIR / "data" / "processed"

# 2. CARGA ARCHIVOS CSV
def cargar_datos():
    citas = pd.read_csv(RUTA_RAW / "citas.csv")
    pacientes = pd.read_csv(RUTA_RAW / "pacientes.csv")
    medicos = pd.read_csv(RUTA_RAW / "medicos.csv")
    especialidades = pd.read_csv(RUTA_RAW / "especialidades.csv")

    return citas, pacientes, medicos, especialidades

# 3. CONSOLIDAR LA INFO
def consolidar_datos(citas, pacientes, medicos, especialidades):
    # Relacionamos las citas con los pacientes
    df = citas.merge(
        pacientes,
        on="paciente_id",
        how="left"
    )

    # Relacion citas con medicos
    df = df.merge(
        medicos,
        on="medico_id",
        how="left",
        suffixes=("_cita", "_medico")
    )

    # Relacion medicos con especialidades
    df = df.merge(
        especialidades,
        on="especialidad_id",
        how="left"
    )

    # 4. SE RENOMBRA COLUMNAS PARA QUE SEA MAS CLARO
    df = df.rename(columns={
        "nombre_cita": "nombre_paciente",
        "nombre_medico": "nombre_medico",
        "nombre": "especialidad"
    })

    # 5. LIMPIEZA Y ESTANDARIZACION
    # Convertimos la fecha al tipo fecha
    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")

    # Se eliminan espacio innecesario
    columnas_texto = [
        "nombre_paciente",
        "nombre_medico",
        "especialidad",
        "genero",
        "estado"
    ]

    for columna in columnas_texto:
        df[columna] = df[columna].astype("string").str.strip()

    # Se estandariza el estado
    df["estado"] = df["estado"].str.title()

    # 6. SE CREAN COLUMNAS PARA ANALISIS
    # Extraemos el mes de la fecha
    df["mes"] = df["fecha"].dt.month

    # Extraemos el nombre del dia de la semana
    df["dia_semana"] = df["fecha"].dt.day_name()

    # Clasificamos la edad de los pacientes
    df["grupo_edad"] = pd.cut(
        df["edad"],
        bins=[0, 17, 59, 120],
        labels=["Menor de edad", "Adulto", "Adulto mayor"]
    )

    return df

# 7. GUARDAR LOS DATOS QUE SE PROCESARON
def guardar_datos(df):

    # Creamos la carpeta si todavia no existe
    RUTA_PROCESSED.mkdir(parents=True, exist_ok=True)
    # Guardamos el consolidado sin el indice de pandas
    ruta_salida = RUTA_PROCESSED / "citas_consolidadas.csv"
    df.to_csv(ruta_salida, index=False, encoding="utf-8-sig")
    print(f"\nArchivo generado correctamente: {ruta_salida}")

# 8. SE EJECUTA EL PROCESO
if __name__ == "__main__":

    citas, pacientes, medicos, especialidades = cargar_datos()
    # transformaciones
    df_consolidado = consolidar_datos(
        citas,
        pacientes,
        medicos,
        especialidades
    )

    print("\nRESUMEN DEL PROCESO ETL")
    print("------------------------")
    print(f"Total de citas originales: {len(citas)}")
    print(f"Total de citas consolidadas: {len(df_consolidado)}")
    print(f"Total de columnas: {len(df_consolidado.columns)}")

    # Guardamos el resultado
    guardar_datos(df_consolidado)