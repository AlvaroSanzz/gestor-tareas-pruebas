"""Paquete principal del gestor de tareas.

Contiene la fábrica de aplicación create_app(), que construye y configura
la aplicación Flask. Usar una fábrica (en lugar de crear la aplicación al
importar el módulo) permite crear instancias distintas, por ejemplo una con
una base de datos temporal para las pruebas.
"""

import os

from flask import Flask

from .config import Config


def create_app(config_extra=None):
    """Crea y devuelve la aplicación Flask configurada.

    :param config_extra: diccionario opcional con valores que sustituyen a
        los de Config (se usa en las pruebas).
    """
    # instance_relative_config=True hace que app.instance_path apunte a la
    # carpeta "instance" situada en la raíz del proyecto.
    app = Flask(__name__, instance_relative_config=True)

    # 1. Configuración por defecto y, si se indica, valores adicionales.
    app.config.from_object(Config)
    app.config["DATABASE"] = os.path.join(
        app.instance_path, app.config["DATABASE_NOMBRE"]
    )
    if config_extra:
        app.config.update(config_extra)

    # 2. La carpeta "instance" guardará el archivo SQLite; se crea si no existe.
    os.makedirs(app.instance_path, exist_ok=True)

    # 3. Registro de las rutas (definidas en el blueprint de rutas.py).
    from . import rutas

    app.register_blueprint(rutas.bp)

    return app
