from etl.transformaciones import cargar_datos, validar_calidad
from etl.consolidacion import consolidar_datos, guardar_datos

def ejecutar_pipeline():
    print("\n====================================")
    print("      INICIANDO PIPELINE ETL        ")
    print("====================================")

    # ETAPA 1: EXTRACCION
    print("\n[1/4] EXTRACCION DE DATOS")

    citas, pacientes, medicos, especialidades = cargar_datos()
    print(f"Citas cargadas: {len(citas)}")
    print(f"Pacientes cargados: {len(pacientes)}")
    print(f"Medicos cargados: {len(medicos)}")
    print(f"Especialidades cargadas: {len(especialidades)}")


    # ETAPA 2: VALIDANDO CALIDAD
    print("\n[2/4] VALIDACION DE CALIDAD")

    reporte = validar_calidad(
        citas,
        pacientes,
        medicos,
        especialidades
    )
    print(reporte.to_string(index=False))

    # Se cuentan cuantas validacioens tienen error
    errores = reporte[
        (reporte["registros_incorrectos"] > 0) |
        (reporte["resultado"] != "OK")
    ]

    # Si existen errores, se detiene el pipeline
    if not errores.empty:
        print("\n[ERROR] SE ENCONTRARON PROBLEMAS DE CALIDAD.")
        print("El proceso ETL fue detenido.")
        print("No se generara un nuevo archivo consolidado.")
        return False

    print("\n[OK] TODAS LAS VALIDACIONES FUERON SUPERADAS.")


    # ETAPA 3: TRANSFORMACION
    print("\n[3/4] TRANSFORMACION DE DATOS")
    df_consolidado = consolidar_datos(
        citas,
        pacientes,
        medicos,
        especialidades
    )

    print(f"Registros consolidados: {len(df_consolidado)}")
    print(f"Columnas generadas: {len(df_consolidado.columns)}")

    # SE cverifica para que conerve la cantidades de las citas
    if len(df_consolidado) != len(citas):
        print("\n[ERROR] LA CANTIDAD DE REGISTROS CAMBIO.")
        print("El proceso ETL fue detenido.")
        return False

    # Se verifica que no existan citas duplicadas
    if df_consolidado["cita_id"].duplicated().any():
        print("\n[ERROR] SE DETECTARON CITAS DUPLICADAS.")
        print("El proceso ETL fue detenido.")
        return False

    # Se verifica que no hayan valores nulos
    if df_consolidado.isnull().any().any():
        print("\n[ERROR] SE DETECTARON VALORES NULOS.")
        print("El proceso ETL fue detenido.")
        return False

    print("[OK] TRANSFORMACION COMPLETADA.")


    # ETAPA 4: CARGA DE ADTOS
    print("\n[4/4] CARGA DE DATOS")

    guardar_datos(df_consolidado)

    print("\n====================================")
    print("       PIPELINE ETL FINALIZADO")
    print("====================================")
    print("Estado: EXITOSO")

    return True

# 2. PUNTO DE ENTRADA DEL PROGRAMA
if __name__ == "__main__":

    ejecutar_pipeline()