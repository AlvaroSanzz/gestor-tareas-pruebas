"""Elementos comunes a todas las pruebas (fixtures de pytest).

Cada prueba recibe una aplicación nueva con su propia base de datos en una
carpeta temporal, así que las pruebas no dependen unas de otras y nunca
tocan el archivo real instance/tareas.db.

También asigna a cada prueba el marcador de su nivel según la carpeta en la
que está (ver pytest_collection_modifyitems).
"""

import html
import re
from pathlib import Path

import pytest

from gestor import create_app, repositorio

# ---------------------------------------------------------------------------
# Niveles de prueba
# ---------------------------------------------------------------------------

CARPETA_PRUEBAS = Path(__file__).parent

# Carpeta de cada nivel -> marcador declarado en pytest.ini.
NIVELES = {
    "unitarias": "unitaria",
    "integracion": "integracion",
    "interfaz": "interfaz",
}


def pytest_collection_modifyitems(config, items):
    """Añade a cada prueba el marcador del nivel de su carpeta.

    Así se puede ejecutar un nivel con "pytest -m unitaria" sin tener que
    escribir el marcador a mano en cada prueba (y sin poder olvidarlo).
    Una prueba fuera de las carpetas de nivel detiene la ejecución, para que
    ninguna quede sin nivel sin que nadie lo note.
    """
    for item in items:
        carpeta = item.path.relative_to(CARPETA_PRUEBAS).parts[0]
        if carpeta not in NIVELES:
            raise pytest.UsageError(
                f"{item.nodeid}: la prueba debe estar en una de las carpetas "
                f"de nivel ({', '.join(NIVELES)}) dentro de tests/."
            )
        item.add_marker(NIVELES[carpeta])


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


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


@pytest.fixture
def titulos_del_listado():
    """Devuelve una función que abre el listado con la cadena de consulta
    indicada y devuelve los títulos de las tareas mostradas, en el orden en
    que aparecen.

    Es una fixture (y no una función importada de conftest) porque con
    varios conftest.py en carpetas distintas "from conftest import ..."
    podría cargar el que no es.
    """
    def _titulos(client, consulta=""):
        pagina = client.get("/?" + consulta).get_data(as_text=True)
        return [html.unescape(titulo) for titulo
                in re.findall(r'class="tarea-titulo">(.*?)<', pagina)]
    return _titulos
