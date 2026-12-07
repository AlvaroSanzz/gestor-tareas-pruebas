"""Pruebas de la validación del formulario (RF-09)."""

import pytest

from gestor.validacion import validar_tarea


def formulario(**cambios):
    """Formulario válido por defecto, con los cambios indicados."""
    datos = {
        "titulo": "Estudiar",
        "descripcion": "",
        "fecha_limite": "",
        "prioridad": "media",
        "categoria": "Otros",
    }
    datos.update(cambios)
    return datos


def test_datos_validos_se_limpian():
    datos, errores = validar_tarea(formulario(
        titulo="  Preparar examen  ", descripcion="   ",
        fecha_limite="2026-12-20", prioridad="alta", categoria="Estudios",
    ))
    assert errores == {}
    assert datos == {
        "titulo": "Preparar examen",   # sin espacios alrededor
        "descripcion": None,           # vacía -> NULL
        "fecha_limite": "2026-12-20",
        "prioridad": "alta",
        "categoria": "Estudios",
    }


def test_fecha_vacia_es_valida():
    datos, errores = validar_tarea(formulario(fecha_limite=""))
    assert errores == {}
    assert datos["fecha_limite"] is None


def test_titulo_de_200_caracteres_es_valido():
    _, errores = validar_tarea(formulario(titulo="x" * 200))
    assert errores == {}


@pytest.mark.parametrize("titulo", ["", "     ", "x" * 201])
def test_titulo_no_valido(titulo):
    _, errores = validar_tarea(formulario(titulo=titulo))
    assert "titulo" in errores


@pytest.mark.parametrize("fecha", [
    "2026-02-30",   # no existe
    "20/12/2026",   # formato español, no ISO
    "20261220",     # ISO compacto: lo acepta fromisoformat, no la app
    "2026-W49-7",   # semana ISO: ídem
    "mañana",
])
def test_fecha_no_valida(fecha):
    _, errores = validar_tarea(formulario(fecha_limite=fecha))
    assert "fecha_limite" in errores


@pytest.mark.parametrize("campo, valor", [
    ("prioridad", "urgente"),
    ("categoria", "Ocio"),
])
def test_prioridad_o_categoria_fuera_de_la_lista(campo, valor):
    _, errores = validar_tarea(formulario(**{campo: valor}))
    assert campo in errores


# ---------- Casos límite añadidos en la actividad de pruebas ----------

def test_formulario_sin_campos_da_error_en_los_obligatorios():
    # Un formulario manipulado puede no enviar ningún campo: no debe fallar,
    # sino marcar los obligatorios y dejar los opcionales vacíos.
    datos, errores = validar_tarea({})
    assert set(errores) == {"titulo", "prioridad", "categoria"}
    assert datos["descripcion"] is None
    assert datos["fecha_limite"] is None


def test_varios_errores_se_informan_a_la_vez():
    _, errores = validar_tarea(formulario(
        titulo="", fecha_limite="mañana", prioridad="x", categoria="y"))
    assert set(errores) == {"titulo", "fecha_limite", "prioridad",
                            "categoria"}


def test_fecha_con_espacios_alrededor_se_acepta_limpia():
    datos, errores = validar_tarea(formulario(fecha_limite=" 2026-12-20 "))
    assert errores == {}
    assert datos["fecha_limite"] == "2026-12-20"


@pytest.mark.parametrize("fecha, valida", [
    ("2028-02-29", True),    # 2028 es bisiesto
    ("2027-02-29", False),   # 2027 no lo es
])
def test_29_de_febrero_solo_es_valido_en_anio_bisiesto(fecha, valida):
    _, errores = validar_tarea(formulario(fecha_limite=fecha))
    assert ("fecha_limite" not in errores) == valida
