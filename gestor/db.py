"""Gestión de la conexión con la base de datos SQLite (RNF-01).

Se abre una conexión por petición, se guarda en el objeto g de Flask para
reutilizarla durante esa petición y se cierra automáticamente al terminar.
"""

import sqlite3
import unicodedata

from flask import current_app, g


def normalizar(texto):
    """Prepara un texto para buscar sin distinguir mayúsculas ni tildes (RF-10).

    - Pasa a minúsculas con casefold() (más completo que lower()).
    - Quita tildes y diéresis: "á" -> "a", "ü" -> "u".
    - Conserva la "ñ", que en español es una letra distinta de la "n" y no
      una "n" con acento: así "año" no coincide con "ano".

    Ejemplo: normalizar("EXÁMENES de Begoña") -> "examenes de begoña"
    """
    if texto is None:
        return None
    # NFC agrupa las letras que vengan descompuestas (letra + tilde por
    # separado), para tratar igual cualquier forma de escribirlas.
    texto = unicodedata.normalize("NFC", texto).casefold()
    resultado = []
    for caracter in texto:
        if caracter == "ñ":
            resultado.append(caracter)
            continue
        # NFD separa la letra base de su tilde ("á" -> "a" + "´");
        # se descartan las marcas diacríticas (categoría Unicode "Mn").
        for parte in unicodedata.normalize("NFD", caracter):
            if unicodedata.category(parte) != "Mn":
                resultado.append(parte)
    return "".join(resultado)


def get_db():
    """Devuelve la conexión de la petición actual, creándola si no existe."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        # sqlite3.Row permite acceder a las columnas por nombre:
        # tarea["titulo"] en lugar de tarea[1].
        g.db.row_factory = sqlite3.Row
        # Se registra normalizar() como función SQL para usarla en las
        # consultas de búsqueda: WHERE instr(normalizar(titulo), ?) > 0
        g.db.create_function("normalizar", 1, normalizar, deterministic=True)
    return g.db


def close_db(error=None):
    """Cierra la conexión al final de la petición, si se llegó a abrir."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Crea la tabla de tareas si todavía no existe (ejecuta schema.sql)."""
    db = get_db()
    with current_app.open_resource("schema.sql") as archivo:
        db.executescript(archivo.read().decode("utf-8"))
    db.commit()


def init_app(app):
    """Conecta la base de datos con la aplicación.

    - Registra el cierre automático de la conexión.
    - Crea el esquema al arrancar, de modo que la aplicación funciona con un
      solo comando sin pasos previos de inicialización (RNF-03).
    """
    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()
