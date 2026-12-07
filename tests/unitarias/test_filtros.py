"""Pruebas unitarias de las funciones auxiliares de filtros del listado
(rutas.py): _leer_filtros() y _filtros_activos().

Son funciones privadas (empiezan por "_"); se prueban directamente porque
contienen la lógica que impide que una URL manipulada llegue a la consulta.
No necesitan la aplicación: reciben y devuelven diccionarios.
"""

import pytest

from gestor.rutas import _filtros_activos, _leer_filtros
from gestor.validacion import TITULO_MAX

SIN_FILTROS = {"estado": "", "prioridad": "", "q": "", "orden": "recientes"}


def test_leer_filtros_sin_parametros_da_los_valores_por_defecto():
    assert _leer_filtros({}) == SIN_FILTROS


def test_leer_filtros_conserva_los_valores_permitidos():
    filtros = _leer_filtros({"estado": "completada", "prioridad": "baja",
                             "q": "examen", "orden": "fecha_desc"})
    assert filtros == {"estado": "completada", "prioridad": "baja",
                       "q": "examen", "orden": "fecha_desc"}


@pytest.mark.parametrize("campo, valor", [
    ("estado", "todas"),
    ("estado", "Pendiente"),                 # distingue mayúsculas
    ("prioridad", "urgente"),
    ("prioridad", "alta' OR '1'='1"),
    ("orden", "titulo"),
    ("orden", "id; DROP TABLE tareas"),
])
def test_leer_filtros_descarta_valores_no_permitidos(campo, valor):
    # Un valor fuera de la lista se trata como "sin filtro": nunca llega
    # a la consulta SQL.
    assert _leer_filtros({campo: valor}) == SIN_FILTROS


def test_leer_filtros_quita_espacios_y_recorta_la_busqueda():
    assert _leer_filtros({"q": "  examen  "})["q"] == "examen"
    larga = "x" * (TITULO_MAX + 50)
    assert _leer_filtros({"q": larga})["q"] == "x" * TITULO_MAX


def test_filtros_activos_omite_los_vacios_y_el_orden_por_defecto():
    assert _filtros_activos(SIN_FILTROS) == {}
    assert _filtros_activos(dict(SIN_FILTROS, q="examen")) == {"q": "examen"}


def test_filtros_activos_conserva_un_orden_distinto_del_habitual():
    assert _filtros_activos(dict(SIN_FILTROS, orden="fecha_asc")) == \
        {"orden": "fecha_asc"}
