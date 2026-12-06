"""Configuración de la aplicación."""

import os


class Config:
    """Valores de configuración por defecto.

    Las pruebas pueden sustituir cualquiera de ellos pasando un diccionario
    a create_app(), por ejemplo para usar una base de datos temporal.
    """

    # Clave usada por Flask para firmar la cookie de sesión, donde se guardan
    # los mensajes flash. Como la aplicación es local y de un solo usuario,
    # basta con un valor fijo; se puede cambiar con la variable de entorno
    # SECRET_KEY si se desea.
    SECRET_KEY = os.environ.get("SECRET_KEY", "clave-de-desarrollo-local")

    # Nombre del archivo SQLite. Se guarda dentro de la carpeta "instance"
    # del proyecto (RNF-01); la ruta completa se calcula en create_app().
    DATABASE_NOMBRE = "tareas.db"
