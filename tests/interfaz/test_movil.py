"""Diseño adaptado a móvil (RNF-04, prioridad baja).

Según el plan, solo se comprueba que no hay desplazamiento horizontal y que
los elementos principales se ven. Se emula un móvil de 375 x 667 px con
is_mobile=True: así Chromium aplica la etiqueta <meta name="viewport"> como
un móvil real (sin ella, la página se dibujaría a 980 px y se reduciría).
"""

import pytest
from playwright.sync_api import expect

# Título largo y sin espacios: el caso que más fácilmente desborda una
# tarjeta (el CSS usa overflow-wrap: anywhere para evitarlo).
TITULO_LARGO = "Supercalifragilisticoespialidoso" * 4


@pytest.fixture
def movil(browser):
    """Pestaña que se comporta como la de un teléfono."""
    contexto = browser.new_context(
        viewport={"width": 375, "height": 667},
        is_mobile=True,
        has_touch=True,
        device_scale_factor=2,
    )
    pagina = contexto.new_page()
    pagina.set_default_timeout(5_000)
    yield pagina
    contexto.close()


@pytest.fixture
def datos_movil(con_ejemplos_ui, crear_tarea_ui):
    """Tareas de ejemplo y una con título largo (id 9)."""
    return crear_tarea_ui(TITULO_LARGO, descripcion=TITULO_LARGO)


@pytest.mark.parametrize("ruta", [
    "/",
    "/tareas/nueva",
    "/tareas/9/editar",
    "/tareas/9/eliminar",
])
def test_ninguna_pagina_se_desplaza_en_horizontal_en_movil(
        movil, url_base, datos_movil, ruta):
    movil.goto(url_base + ruta)

    ancho = movil.evaluate("""() => ({
        contenido: document.documentElement.scrollWidth,
        pantalla: document.documentElement.clientWidth,
    })""")
    assert ancho["pantalla"] == 375      # la meta viewport se ha aplicado
    assert ancho["contenido"] <= ancho["pantalla"]


def test_los_elementos_principales_del_listado_se_ven_en_movil(
        movil, url_base, datos_movil):
    movil.goto(url_base + "/")

    # Sin desplazarse: cabecera, botón de nueva tarea y búsqueda
    for elemento in (
        movil.get_by_role("link", name="Gestor de tareas"),
        movil.get_by_role("link", name="+ Nueva tarea"),
        movil.get_by_label("Buscar en el título", exact=True),
    ):
        expect(elemento).to_be_in_viewport()

    # La primera tarea (la de título largo) y sus acciones se ven enteras
    primera = movil.locator(".tarea").first
    expect(primera.locator(".tarea-titulo")).to_have_text(TITULO_LARGO)
    for accion in ("Completar", "Editar", "Eliminar"):
        boton = primera.get_by_role(
            "button" if accion == "Completar" else "link",
            name=f"{accion} «{TITULO_LARGO}»")
        boton.scroll_into_view_if_needed()
        expect(boton).to_be_in_viewport(ratio=1)
