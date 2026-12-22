import pandas as pd
import pytest

from etl.transformaciones import cargar_datos, validar_calidad
# PREPARAR LOS DATOS PARA LAS PRUEBAS
@pytest.fixture
def datos():
    citas, pacientes, medicos, especialidades = cargar_datos()

    return (
        citas.copy(),
        pacientes.copy(),
        medicos.copy(),
        especialidades.copy()
    )

# 2. FUNCION AUXILIAR PARA CONSULTAR LOS RESULTADOS
def obtener_error(reporte, nombre_validacion):
    resultado = reporte.loc[
        reporte["validacion"] == nombre_validacion,
        "registros_incorrectos"
    ]

    return int(resultado.iloc[0])

# 3. PRUEBA: LOS DATOS ORIGINALES DEBEN ESTAR LIMPIOS
def test_datos_originales_sin_errores(datos):

    citas, pacientes, medicos, especialidades = datos

    reporte = validar_calidad(
        citas, pacientes, medicos, especialidades
    )

    # Ninguna validacion debe detectar errores.
    assert reporte["registros_incorrectos"].sum() == 0

# 4. PRUEBA: DETECTAR CITAS DUPLICADAS
def test_detectar_citas_duplicadas(datos):

    citas, pacientes, medicos, especialidades = datos

    # Se duplica la primemra cita 
    citas = pd.concat(
        [citas, citas.iloc[[0]]],
        ignore_index=True
    )

    reporte = validar_calidad(
        citas, pacientes, medicos, especialidades
    )

    # Esperamos que detecte el duplicado.
    assert obtener_error(
        reporte, "Citas duplicadas"
    ) == 1

# 5. PRUEBA: DETECTAR PACIENTES INEXISTENTES
# ---------------------------------------------------------------------------------------

def test_detectar_pacientes_inexistentes(datos):

    citas, pacientes, medicos, especialidades = datos

    # Asignamos un paciente que no existe.
    citas.loc[0, "paciente_id"] = 99999

    reporte = validar_calidad(
        citas, pacientes, medicos, especialidades
    )

    assert obtener_error(
        reporte, "Citas con pacientes inexistentes"
    ) == 1

# 6. PRUEBA: DETECTAR ESTADOS NO PERMITIDOS
# ---------------------------------------------------------------------------------------

def test_detectar_estados_invalidos(datos):

    citas, pacientes, medicos, especialidades = datos

    # Inventamos un estado que no esta permitido.
    citas.loc[0, "estado"] = "Pendiente de autorizacion"

    reporte = validar_calidad(
        citas, pacientes, medicos, especialidades
    )

    assert obtener_error(
        reporte, "Estados de citas no permitidos"
    ) == 1

# 7. PRUEBA: DETECTAR EDADES INVALIDAS
# ---------------------------------------------------------------------------------------

def test_detectar_edades_invalidas(datos):

    citas, pacientes, medicos, especialidades = datos

    # Asignamos una edad fuera del rango permitido.
    pacientes.loc[0, "edad"] = 150

    reporte = validar_calidad(
        citas, pacientes, medicos, especialidades
    )

    assert obtener_error(
        reporte, "Edades invalidas"
    ) == 1

# 8. PRUEBA: ATENDIDAS SIN TIEMPO DE ESPERA
# ---------------------------------------------------------------------------------------

def test_atendida_sin_tiempo_espera(datos):

    citas, pacientes, medicos, especialidades = datos

    # Simulamos una cita atendida sin tiempo de espera.
    citas.loc[0, "estado"] = "Atendida"
    citas.loc[0, "tiempo_espera_minutos"] = 0

    reporte = validar_calidad(
        citas, pacientes, medicos, especialidades
    )

    assert obtener_error(
        reporte, "Citas atendidas sin tiempo de espera"
    ) >= 1

# 9. PRUEBA: NO ATENDIDAS CON TIEMPO DE ESPERA
# ---------------------------------------------------------------------------------------

def test_no_atendida_con_tiempo_espera(datos):

    citas, pacientes, medicos, especialidades = datos

    # Simulamos una cita cancelada con tiempo de espera.
    citas.loc[0, "estado"] = "Cancelada"
    citas.loc[0, "tiempo_espera_minutos"] = 30

    reporte = validar_calidad(
        citas, pacientes, medicos, especialidades
    )

    assert obtener_error(
        reporte, "Citas no atendidas con tiempo de espera"
    ) >= 1
