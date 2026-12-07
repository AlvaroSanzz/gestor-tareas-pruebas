"""Pruebas unitarias de formato_fecha(), el filtro de plantilla que muestra
las fechas en formato español."""

import pytest

from gestor import formato_fecha


def test_formato_fecha_pasa_de_iso_a_dia_mes_anio():
    assert formato_fecha("2026-12-07") == "07/12/2026"


@pytest.mark.parametrize("vacio", [None, ""])
def test_formato_fecha_sin_fecha_devuelve_texto_vacio(vacio):
    # Las tareas sin fecha límite tienen NULL en la base de datos.
    assert formato_fecha(vacio) == ""
