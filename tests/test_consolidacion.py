import pandas as pd
import pytest
from etl.consolidacion import cargar_datos, consolidar_datos

@pytest.fixture
def consolidado():

    # Cargamos los cuatro archivos originales
    citas, pacientes, medicos, especialidades = cargar_datos()

    # SE EJECUTA LA CONSOLIDACION
    df = consolidar_datos(
        citas,
        pacientes,
        medicos,
        especialidades
    )
    return df

# 2 - VALIDA LA CANTIDAD DE REGISTROS
def test_conservar_cantidad_de_citas(consolidado):

    assert len(consolidado) == 1000


# 3 - VALIDA IDENTIFICADORES DUPLICADOS
def test_no_existir_citas_duplicadas(consolidado):

    assert consolidado["cita_id"].duplicated().sum() == 0

# 4. VALIDA VALORES NULOS
def test_no_existir_valores_nulos(consolidado):
    assert consolidado.isnull().sum().sum() == 0

# 5. VALIDA RELACION CON PACIENTES
def test_pacientes_relacionados(consolidado):
    assert consolidado["nombre_paciente"].notna().all()

# 6. VALIDA RELACION CON MEDICOS
def test_medicos_relacionados(consolidado):
    assert consolidado["nombre_medico"].notna().all()

# 7. VALIDA RELACION CON ESPECIALIDADES
def test_especialidades_relacionadas(consolidado):
    assert consolidado["especialidad"].notna().all()

# 8. VALIDA COLUMNAS CALCULADAS
def test_columnas_analiticas_generadas(consolidado):
    columnas_esperadas = [
        "mes",
        "dia_semana",
        "grupo_edad"
    ]
    for columna in columnas_esperadas:
        assert columna in consolidado.columns

    assert consolidado["mes"].between(1, 12).all()