import pandas as pd
import pytest
import etl.pipeline as pipeline

# 1. SE PREPARAN DATOS 
@pytest.fixture
def datos_prueba():

    citas = pd.DataFrame({
        "cita_id": [1, 2]
    })
    pacientes = pd.DataFrame({"paciente_id": [1, 2]})
    medicos = pd.DataFrame({"medico_id": [1, 2]})
    especialidades = pd.DataFrame({"especialidad_id": [1, 2]})
    return citas, pacientes, medicos, especialidades


# 2. SIMULARA UN REPORTE EXITOS

def reporte_correcto():
    return pd.DataFrame({
        "validacion": ["Citas duplicadas"],
        "registros_incorrectos": [0],
        "resultado": ["OK"]
    })


# 3. SE PRUEBA EL PIPELINE EXITOSO
def test_pipeline_exitoso(monkeypatch, datos_prueba):
    citas, pacientes, medicos, especialidades = datos_prueba

    monkeypatch.setattr(
        pipeline,
        "cargar_datos",
        lambda: (citas, pacientes, medicos, especialidades)
    )

    monkeypatch.setattr(
        pipeline,
        "validar_calidad",
        lambda *args: reporte_correcto()
    )

    monkeypatch.setattr(
        pipeline,
        "consolidar_datos",
        lambda *args: citas.copy()
    )

    archivos_guardados = []

    monkeypatch.setattr(
        pipeline,
        "guardar_datos",
        lambda df: archivos_guardados.append(df.copy())
    )

    resultado = pipeline.ejecutar_pipeline()
    assert resultado is True
    assert len(archivos_guardados) == 1


# 4. SE PRUEBA LAS DETENCIONES POR ERRORES DE CALIDAD
def test_pipeline_se_detiene_por_calidad(
    monkeypatch,
    datos_prueba
):

    citas, pacientes, medicos, especialidades = datos_prueba

    monkeypatch.setattr(
        pipeline,
        "cargar_datos",
        lambda: (citas, pacientes, medicos, especialidades)
    )

    reporte_error = pd.DataFrame({
        "validacion": ["Citas duplicadas"],
        "registros_incorrectos": [2],
        "resultado": ["ERROR"]
    })

    monkeypatch.setattr(
        pipeline,
        "validar_calidad",
        lambda *args: reporte_error
    )

    # Si intenta transformar o guardar, la prueba falla
    monkeypatch.setattr(
        pipeline,
        "consolidar_datos",
        lambda *args: pytest.fail("No debiO transformar")
    )

    monkeypatch.setattr(
        pipeline,
        "guardar_datos",
        lambda df: pytest.fail("No debiO guardar")
    )

    resultado = pipeline.ejecutar_pipeline()

    assert resultado is False


# 5. PROBAR CAMBIO EN LA CANTIDAD DE REGISTROS
def test_pipeline_detecta_perdida_de_registros(
    monkeypatch,
    datos_prueba
):
    citas, pacientes, medicos, especialidades = datos_prueba

    monkeypatch.setattr(
        pipeline,
        "cargar_datos",
        lambda: (citas, pacientes, medicos, especialidades)
    )

    monkeypatch.setattr(
        pipeline,
        "validar_calidad",
        lambda *args: reporte_correcto()
    )

    # Originalmente hay 2 citas, pero devolvemos solamente 1
    df_incompleto = pd.DataFrame({
        "cita_id": [1]
    })

    monkeypatch.setattr(
        pipeline,
        "consolidar_datos",
        lambda *args: df_incompleto
    )

    monkeypatch.setattr(
        pipeline,
        "guardar_datos",
        lambda df: pytest.fail("No debiO guardar")
    )

    resultado = pipeline.ejecutar_pipeline()
    assert resultado is False


# 6. PROBANDO DETECCION DE CITAS DUPLICADAS

def test_pipeline_detecta_citas_duplicadas(
    monkeypatch,
    datos_prueba
):
    citas, pacientes, medicos, especialidades = datos_prueba

    monkeypatch.setattr(
        pipeline,
        "cargar_datos",
        lambda: (citas, pacientes, medicos, especialidades)
    )

    monkeypatch.setattr(
        pipeline,
        "validar_calidad",
        lambda *args: reporte_correcto()
    )

    df_duplicado = pd.DataFrame({
        "cita_id": [1, 1]
    })

    monkeypatch.setattr(
        pipeline,
        "consolidar_datos",
        lambda *args: df_duplicado
    )

    monkeypatch.setattr(
        pipeline,
        "guardar_datos",
        lambda df: pytest.fail("No debiO guardar")
    )

    resultado = pipeline.ejecutar_pipeline()

    assert resultado is False