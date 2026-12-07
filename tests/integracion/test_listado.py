"""Pruebas del listado: filtros (RF-06), orden (RF-07), tareas vencidas
(RF-08) y búsqueda (RF-10).

La mayoría usan las 8 tareas de ejemplo (fixture con_ejemplos), cuyas fechas
se calculan respecto al día en que se ejecutan las pruebas.

La prueba unitaria de normalizar() está en tests/unitarias/test_normalizar.py.
"""

from datetime import date, timedelta

import pytest

from gestor import repositorio

INFORME = "Enviar el informe trimestral al cliente"
ITV = "Llevar el coche a la ITV"
REGALO = "Comprar el regalo de cumpleaños de Begoña"
REUNION = "Reunión de seguimiento del proyecto"
EXAMEN = "Preparar el examen de Estadística"
EXAMENES = "Repasar los EXÁMENES de años anteriores"
INGLES = "Apuntarse a clases de inglés"


# ---------- Filtros (RF-06) ----------

@pytest.mark.parametrize("consulta, cantidad", [
    ("", 8),
    ("estado=pendiente", 6),
    ("estado=completada", 2),
    ("prioridad=alta", 2),
    ("estado=completada&prioridad=baja", 1),
    ("estado=pendiente&prioridad=alta&q=informe", 1),   # todo combinado
    ("estado=xxx&prioridad=urgente&orden=hack", 8),     # valores no válidos
])
def test_filtros(client, con_ejemplos, titulos_del_listado, consulta,
                 cantidad):
    assert len(titulos_del_listado(client, consulta)) == cantidad


def test_mensaje_cuando_ningun_resultado_coincide(client, con_ejemplos):
    pagina = client.get("/?q=zzz").get_data(as_text=True)
    assert "Ninguna tarea coincide" in pagina
    assert "Limpiar filtros" in pagina


# ---------- Búsqueda (RF-10) ----------

@pytest.mark.parametrize("texto, esperados", [
    ("examen", {EXAMEN, EXAMENES}),     # minúsculas sin tilde
    ("EXÁMEN", {EXAMEN, EXAMENES}),     # mayúsculas con tilde
    ("Exámenes", {EXAMENES}),
    ("reunion", {REUNION}),             # sin tilde encuentra con tilde
    ("INGLÉS", {INGLES}),
    ("BEGOÑA", {REGALO}),               # mayúsculas con ñ
    ("begona", set()),                  # la ñ es una letra distinta de la n
    ("%", set()),                       # símbolos literales, no comodines
])
def test_busqueda_sin_distinguir_mayusculas_ni_tildes(client, con_ejemplos,
                                                      titulos_del_listado,
                                                      texto, esperados):
    assert set(titulos_del_listado(client, "q=" + texto)) == esperados


def test_guion_bajo_se_busca_como_caracter_literal(client, crear_tarea,
                                                   titulos_del_listado):
    # Con LIKE, "_" sería un comodín y "a_1" encontraría también "tareas1".
    crear_tarea("tarea_1")
    crear_tarea("tareas1")
    assert titulos_del_listado(client, "q=a_1") == ["tarea_1"]


def test_busqueda_ignora_los_espacios_alrededor(client, con_ejemplos,
                                                titulos_del_listado):
    encontrados = titulos_del_listado(client, "q=%20%20examen%20%20")
    assert set(encontrados) == {EXAMEN, EXAMENES}


# ---------- Orden por fecha límite (RF-07) ----------

def test_orden_ascendente_y_descendente_con_sin_fecha_al_final(
        client, con_ejemplos, titulos_del_listado):
    ascendente = titulos_del_listado(client, "orden=fecha_asc")
    descendente = titulos_del_listado(client, "orden=fecha_desc")

    assert ascendente[0] == INFORME                  # la más antigua (-5 días)
    assert descendente[0] == "Revisar el diseño de la página web"  # +10 días
    # Las dos tareas sin fecha quedan al final en ambos sentidos
    for orden in (ascendente, descendente):
        assert set(orden[-2:]) == {EXAMENES, INGLES}


# ---------- Tareas vencidas (RF-08) ----------

@pytest.mark.parametrize("fecha, completada, vencida", [
    ("2026-06-14", False, 1),   # ayer y pendiente -> vencida
    ("2026-06-15", False, 0),   # hoy -> todavía no vencida
    ("2026-06-16", False, 0),   # mañana
    (None, False, 0),           # sin fecha
    ("2026-06-14", True, 0),    # ayer pero completada
])
def test_regla_de_tareas_vencidas(app, crear_tarea, fecha, completada,
                                  vencida):
    crear_tarea(fecha_limite=fecha, completada=completada)
    with app.app_context():
        tarea = repositorio.listar(hoy="2026-06-15")[0]
    assert tarea["vencida"] == vencida


def test_listado_marca_las_vencidas_con_texto(client, con_ejemplos):
    pagina = client.get("/?q=itv").get_data(as_text=True)
    assert "⚠ Vencida" in pagina and "(plazo superado)" in pagina

    # Vence hoy: no se marca
    pagina = client.get("/?q=regalo").get_data(as_text=True)
    assert "Vencida" not in pagina


def test_completar_una_tarea_vencida_le_quita_la_marca(client, crear_tarea):
    ayer = (date.today() - timedelta(days=1)).isoformat()
    tarea_id = crear_tarea("Plazo pasado", fecha_limite=ayer)
    assert "⚠ Vencida" in client.get("/").get_data(as_text=True)

    client.post(f"/tareas/{tarea_id}/estado")

    pagina = client.get("/").get_data(as_text=True)
    assert "⚠ Vencida" not in pagina
    assert "(plazo superado)" not in pagina
    assert "✓ Completada" in pagina
