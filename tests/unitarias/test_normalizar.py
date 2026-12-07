"""Pruebas unitarias de normalizar(), la función que prepara el texto para
la búsqueda sin distinguir mayúsculas ni tildes (RF-10).

Las pruebas de la búsqueda a través del listado están en
tests/integracion/test_listado.py.
"""

from gestor.db import normalizar


def test_normalizar_quita_tildes_y_mayusculas_pero_conserva_la_ene():
    assert normalizar("EXÁMENES de Begoña, PINGÜINO") == \
        "examenes de begoña, pinguino"


def test_normalizar_trata_igual_las_tildes_escritas_como_caracter_aparte():
    # Unicode permite escribir "Á" como un solo carácter (U+00C1) o como
    # "A" + tilde combinable (U+0301). Algunos teclados y sistemas usan la
    # segunda forma; la búsqueda debe dar el mismo resultado con ambas.
    assert normalizar("EXÁMEN") == normalizar("EXÁMEN") == "examen"
    # Lo mismo con la ñ: "n" + virgulilla combinable sigue siendo "ñ".
    assert normalizar("Begoña") == "begoña"


def test_normalizar_conserva_los_simbolos():
    # % y _ deben llegar tal cual a la búsqueda, que los trata como texto.
    assert normalizar("100%_A") == "100%_a"


def test_normalizar_none_devuelve_none():
    # SQLite llama a normalizar() con None si la columna es NULL.
    assert normalizar(None) is None
