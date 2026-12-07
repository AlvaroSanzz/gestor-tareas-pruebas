"""Pruebas unitarias de normalizar(), la función que prepara el texto para
la búsqueda sin distinguir mayúsculas ni tildes (RF-10).

Las pruebas de la búsqueda a través del listado están en
tests/integracion/test_listado.py.
"""

from gestor.db import normalizar


def test_normalizar_quita_tildes_y_mayusculas_pero_conserva_la_ene():
    assert normalizar("EXÁMENES de Begoña, PINGÜINO") == \
        "examenes de begoña, pinguino"
