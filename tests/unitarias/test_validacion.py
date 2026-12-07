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
