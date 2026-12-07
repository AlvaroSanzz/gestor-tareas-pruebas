"""Infraestructura de las pruebas de interfaz (Playwright).

Cada prueba arranca la aplicación de verdad, con un servidor HTTP en un hilo
de este mismo proceso:

- create_app() con una base de datos temporal propia: nunca se toca
  instance/tareas.db y cada prueba empieza con los datos que necesita.
- Puerto 0: el sistema operativo asigna uno libre, así que no choca con una
  aplicación ya arrancada en el 5000 ni con otras pruebas.
- Sin modo depuración ni recarga automática.

Las fixtures "page" (pestaña de Chromium) y "browser" las aporta el plugin
pytest-playwright. Aquí se añaden:
- servidor: la aplicación arrancada (con .app y .url).
- url_base: dirección del servidor, p. ej. "http://127.0.0.1:53124".
- crear_tarea_ui / con_ejemplos_ui: preparan datos en la base temporal del
  servidor sin pasar por el navegador.

Se usa "url_base" y no "base_url" porque pytest-playwright ya tiene una
fixture base_url de ámbito de sesión de la que dependen otras.
"""

import threading
from dataclasses import dataclass

import pytest
from flask import Flask
from playwright.sync_api import expect
from werkzeug.serving import make_server

from gestor import create_app, repositorio

# Tiempo máximo que expect() espera a que se cumpla una condición. El valor
# por defecto de Playwright (5 s) es suficiente para una aplicación local;
# se fija aquí para que sea explícito y igual en todos los equipos.
expect.set_options(timeout=5_000)


@dataclass
class Servidor:
    app: Flask
    url: str


@pytest.fixture
def servidor(tmp_path):
    """Arranca la aplicación en 127.0.0.1, en un puerto libre, y la detiene
    al terminar la prueba."""
    app = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "interfaz.db"),
    })
    http = make_server("127.0.0.1", 0, app, threaded=True)
    hilo = threading.Thread(target=http.serve_forever, daemon=True)
    hilo.start()
    try:
        yield Servidor(app=app, url=f"http://127.0.0.1:{http.server_port}")
    finally:
        http.shutdown()
        hilo.join(timeout=5)


@pytest.fixture
def url_base(servidor):
    return servidor.url


@pytest.fixture
def page(page):
    """La pestaña de pytest-playwright, con un tiempo máximo de 5 s para cada
    acción (clic, escribir...) en lugar de 30 s: si algo falla, falla
    pronto y con un mensaje claro."""
    page.set_default_timeout(5_000)
    return page


@pytest.fixture
def crear_tarea_ui(servidor):
    """Devuelve una función que crea una tarea en la base del servidor."""
    def _crear(titulo="Tarea de prueba", **datos):
        with servidor.app.app_context():
            return repositorio.crear(titulo=titulo, **datos)
    return _crear


@pytest.fixture
def contar_tareas_ui(servidor):
    """Devuelve una función que cuenta las tareas de la base del servidor."""
    def _contar():
        with servidor.app.app_context():
            return len(repositorio.listar())
    return _contar


@pytest.fixture
def con_ejemplos_ui(servidor):
    """Carga las 8 tareas de ejemplo en la base del servidor."""
    resultado = servidor.app.test_cli_runner().invoke(
        args=["cargar-ejemplos"])
    assert "insertadas: 8" in resultado.output
