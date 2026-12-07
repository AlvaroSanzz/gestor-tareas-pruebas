"""Restricciones CHECK de gestor/schema.sql (RF-09).

Son la segunda barrera: si un dato no válido se saltara la validación de
Python (por un fallo o por otra vía de entrada), la base de datos debería
rechazarlo. Por eso se prueban llamando directamente al repositorio, sin
pasar por la validación.
"""

import sqlite3

import pytest

from gestor import repositorio


def crear_sin_validar(app, **datos):
    with app.app_context():
        return repositorio.crear(**{"titulo": "Válida", **datos})


def test_la_base_de_datos_acepta_una_tarea_valida(app):
    assert crear_sin_validar(app, fecha_limite="2026-12-20") == 1


@pytest.mark.parametrize("datos", [
    {"titulo": "   "},                  # solo espacios
    {"fecha_limite": "2026-02-30"},     # fecha que no existe
    {"prioridad": "urgente"},
    {"categoria": "Ocio"},
    {"completada": 2},                  # solo 0 o 1
])
def test_la_base_de_datos_rechaza_datos_no_validos(app, datos):
    with pytest.raises(sqlite3.IntegrityError):
        crear_sin_validar(app, **datos)


# FALLO CONOCIDO, pendiente de decidir si se corrige.
# La restricción es "fecha_limite IS NULL OR date(fecha_limite) =
# fecha_limite". Para un texto que no parece una fecha, date() devuelve
# NULL; la comparación da NULL (no falso) y un CHECK solo rechaza cuando el
# resultado es falso, así que estos valores se aceptan. La validación de
# Python sí los rechaza, por lo que en el uso normal no llegan a la base.
# strict=True: si se corrige el esquema, la prueba pasará y pytest avisará
# de que hay que quitar esta marca.
@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "schema.sql acepta fechas con formato no válido porque date() devuelve "
    "NULL y el CHECK no se incumple"))
@pytest.mark.parametrize("fecha", ["20261220", "mañana", "20/12/2026"])
def test_la_base_de_datos_rechaza_fechas_con_formato_no_valido(app, fecha):
    try:
        crear_sin_validar(app, fecha_limite=fecha)
    except sqlite3.IntegrityError:
        return
    raise AssertionError(f"La base de datos ha aceptado la fecha {fecha!r}")
