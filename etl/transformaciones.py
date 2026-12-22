# OBJETIVO: Cargar e inspeccionar los datos y validar su calidad.
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Ruta de los archivos originales
RUTA_RAW = BASE_DIR / "data" / "raw"

def cargar_datos():
    """
    Lee los cuatro archivos CSV y los carga en DataFrames, un DataFrame es una estructura tabular de Pandas, similar a una hoja de Excel.
    """
    citas = pd.read_csv(RUTA_RAW / "citas.csv")
    pacientes = pd.read_csv(RUTA_RAW / "pacientes.csv")
    medicos = pd.read_csv(RUTA_RAW / "medicos.csv")
    especialidades = pd.read_csv(
        RUTA_RAW / "especialidades.csv"
    )

    return citas, pacientes, medicos, especialidades

# 3. Valida la calidad de los datos
def validar_calidad(citas, pacientes, medicos, especialidades):

    resultados = []

    # Funcion auxiliar para registrar cada validacion.
    def agregar_resultado(nombre, cantidad):
        resultados.append({
            "validacion": nombre,
            "registros_incorrectos": int(cantidad),
            "resultado": "OK" if cantidad == 0 else "ERROR"
        })

    # valida que no hayan registros duplicados

    agregar_resultado(
        "Citas duplicadas",
        citas["cita_id"].duplicated().sum()
    )

    agregar_resultado(
        "Pacientes duplicados",
        pacientes["paciente_id"].duplicated().sum()
    )

    agregar_resultado(
        "Medicos duplicados",
        medicos["medico_id"].duplicated().sum()
    )

    agregar_resultado(
        "Especialidades duplicadas",
        especialidades["especialidad_id"].duplicated().sum()
    )

    # VALIDA CAMPO OBLIGATORIOS VACIOS

    columnas_citas = [
        "cita_id",
        "paciente_id",
        "medico_id",
        "fecha",
        "hora",
        "estado"
    ]

    columnas_pacientes = [
        "paciente_id",
        "nombre",
        "edad",
        "genero"
    ]

    columnas_medicos = [
        "medico_id",
        "nombre",
        "especialidad_id"
    ]

    columnas_especialidades = [
        "especialidad_id",
        "nombre"
    ]

    nulos = (
        citas[columnas_citas].isna().sum().sum()
        + pacientes[columnas_pacientes].isna().sum().sum()
        + medicos[columnas_medicos].isna().sum().sum()
        + especialidades[columnas_especialidades].isna().sum().sum()
    )

    agregar_resultado(
        "Campos obligatorios vacios",
        nulos
    )

   # VALIDA LA RELACION ENTRE TABLAS

    # Todas las citas deben tener un paciente existente.
    pacientes_inexistentes = (
        ~citas["paciente_id"].isin(pacientes["paciente_id"])
    ).sum()

    agregar_resultado(
        "Citas con pacientes inexistentes",
        pacientes_inexistentes
    )

    # Todas las citas deben tener un medico existente.
    medicos_inexistentes = (
        ~citas["medico_id"].isin(medicos["medico_id"])
    ).sum()

    agregar_resultado(
        "Citas con medicos inexistentes",
        medicos_inexistentes
    )

    # Todos los medicos deben tener una especialidad existente.
    especialidades_invalidas = (
        ~medicos["especialidad_id"].isin(
            especialidades["especialidad_id"]
        )
    ).sum()

    agregar_resultado(
        "Medicos con especialidades inexistentes",
        especialidades_invalidas
    )

    # VALIDAR EDADDES DE LOS PACIENTES
    edades = pd.to_numeric(
        pacientes["edad"],
        errors="coerce"
    )

    edades_invalidas = (
        edades.isna() | ~edades.between(1, 120)
    ).sum()

    agregar_resultado(
        "Edades invalidas",
        edades_invalidas
    )

    #VALIDA ESTADO DE LAS CITAS

    estados_permitidos = [
        "Atendida",
        "Cancelada",
        "No asistio"
    ]

    estados_invalidos = (
        ~citas["estado"].isin(estados_permitidos)
    ).sum()

    agregar_resultado(
        "Estados de citas no permitidos",
        estados_invalidos
    )

    #VALIDA QUE LAS FECHAS SEAN ACORDES

    fechas = pd.to_datetime(
        citas["fecha"],
        errors="coerce"
    )

    fechas_invalidas = (
        fechas.isna()
        | ~fechas.between("2026-01-01", "2026-12-31")
    ).sum()

    agregar_resultado(
        "Fechas invalidas o fuera del a?o 2026",
        fechas_invalidas
    )

    #valida la hora

    horas_validas = (
        citas["hora"]
        .astype("string")
        .str.match(r"^(?:[01]\d|2[0-3]):[0-5]\d$")
        .fillna(False)
    )

    agregar_resultado(
        "Horas invalidas",
        (~horas_validas).sum()
    )

    # validar tiempos de espera

    tiempos = pd.to_numeric(
        citas["tiempo_espera_minutos"],
        errors="coerce"
    )

    tiempos_invalidos = tiempos.isna() | (tiempos < 0)

    agregar_resultado(
        "Tiempos de espera invalidos",
        tiempos_invalidos.sum()
    )

    # Una cita atendida debe tener tiempo de espera mayor a cero.
    espera_atendida_invalida = (
        (citas["estado"] == "Atendida") & (tiempos <= 0)
    )

    agregar_resultado(
        "Citas atendidas sin tiempo de espera",
        espera_atendida_invalida.sum()
    )

    # Las citas canceladas o no asistidas deben tener espera cero.
    espera_no_atendida_invalida = (
        (citas["estado"].isin(["Cancelada", "No asistio"]))
        & (tiempos != 0)
    )

    agregar_resultado(
        "Citas no atendidas con tiempo de espera",
        espera_no_atendida_invalida.sum()
    )

    #genera el reprote

    reporte = pd.DataFrame(resultados)

    return reporte


# EJECUTAR EL RPOCESO CUANDO SE LLAME AL MODULO

if __name__ == "__main__":

    print("\n========================================")
    print(" VALIDACIoN DE CALIDAD - AGENDA MeDICA")
    print("========================================")

    # se cargan los archivos.
    citas, pacientes, medicos, especialidades = cargar_datos()

    # Se muestra el volumen de la informacion
    print("\nREGISTROS CARGADOS")
    print("----------------------------------------")
    print(f"Citas: {len(citas)}")
    print(f"Pacientes: {len(pacientes)}")
    print(f"Medicos: {len(medicos)}")
    print(f"Especialidades: {len(especialidades)}")

    # Se ejecuta validacioens
    reporte = validar_calidad(
        citas,
        pacientes,
        medicos,
        especialidades
    )

    # Resultados de cada validacion
    print("\nRESULTADOS DE CALIDAD")
    print("----------------------------------------")
    print(reporte.to_string(index=False))

    #Se calculan cuantas validaciones tienen errores
    total_errores = (
        reporte["registros_incorrectos"] > 0
    ).sum()

    print("\nRESUMEN")
    print("----------------------------------------")
    print(f"Validaciones ejecutadas: {len(reporte)}")
    print(f"Validaciones con errores: {total_errores}")

    if total_errores == 0:
        print("\n[OK] TODOS LOS CONTROLES FUERON SUPERADOS")
    else:
        print("\n[ALERTA] SE DETECTARON PROBLEMAS DE CALIDAD")
