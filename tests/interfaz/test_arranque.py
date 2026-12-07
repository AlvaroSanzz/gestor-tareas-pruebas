"""Prueba mínima de la infraestructura de interfaz: el servidor arranca, el
navegador abre el listado y la aplicación usa la base de datos temporal."""

from pathlib import Path

from playwright.sync_api import expect

BD_REAL = Path(__file__).parents[2] / "instance" / "tareas.db"


def test_el_navegador_abre_el_listado_servido_desde_la_base_temporal(
        page, url_base, crear_tarea_ui):
    antes = BD_REAL.stat().st_mtime_ns if BD_REAL.exists() else None
    # Esta tarea solo existe en la base temporal: si se ve en el navegador,
    # el servidor está usando esa base y no la real.
    crear_tarea_ui("Solo en la base temporal")

    page.goto(url_base + "/")

    expect(page).to_have_title("Gestor de tareas")
    expect(page.get_by_role("heading", name="Mis tareas")).to_be_visible()
    expect(page.locator(".tarea-titulo")).to_have_text(
        ["Solo en la base temporal"])
    despues = BD_REAL.stat().st_mtime_ns if BD_REAL.exists() else None
    assert despues == antes
