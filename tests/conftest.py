"""Elementos comunes a todas las pruebas (fixtures de pytest).

Cada prueba recibe una aplicación nueva con su propia base de datos en una
carpeta temporal, así que las pruebas no dependen unas de otras y nunca
tocan el archivo real instance/tareas.db.
"""

import html
import re

import pytest

from gestor import create_app, repositorio


@pytest.fixture
def app(tmp_path):
    """Aplicación configurada con una base de datos temporal y vacía."""
    return create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "pruebas.db"),
    })


@pytest.fixture
def client(app):
    """Cliente de pruebas: simula un navegador sin arrancar el servidor."""
    return app.test_client()


@pytest.fixture
def con_ejemplos(app):
    """Carga las 8 tareas de ejemplo con el comando "cargar-ejemplos"."""
    resultado = app.test_cli_runner().invoke(args=["cargar-ejemplos"])
    assert "insertadas: 8" in resultado.output
    return app


@pytest.fixture
def crear_tarea(app):
    """Devuelve una función para crear tareas directamente en la BD."""
    def _crear(titulo="Tarea de prueba", **datos):
        with app.app_context():
            return repositorio.crear(titulo=titulo, **datos)
    return _crear


@pytest.fixture
def leer_tarea(app):
    """Devuelve una función que lee una tarea de la BD (o None)."""
    def _leer(tarea_id):
        with app.app_context():
            fila = repositorio.obtener(tarea_id)
            return dict(fila) if fila else None
    return _leer


def titulos_del_listado(client, consulta=""):
    """Abre el listado con la cadena de consulta indicada y devuelve los
    títulos de las tareas mostradas, en el orden en que aparecen."""
    pagina = client.get("/?" + consulta).get_data(as_text=True)
    return [html.unescape(titulo) for titulo
            in re.findall(r'class="tarea-titulo">(.*?)<', pagina)]
