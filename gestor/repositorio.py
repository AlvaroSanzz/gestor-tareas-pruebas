"""Acceso a datos de las tareas.

Todo el SQL de la aplicación está en este módulo (RNF-05). Las rutas llaman a
estas funciones y no conocen los detalles de la base de datos.

Todas las consultas usan parámetros (?) en lugar de concatenar texto, lo que
evita la inyección SQL.
"""

from .db import get_db


def listar():
    """Devuelve todas las tareas, las más recientes primero (RF-02).

    El filtrado, la búsqueda y la ordenación por fecha límite se añadirán en
    la fase 5.
    """
    return get_db().execute(
        """
        SELECT id, titulo, descripcion, fecha_limite, prioridad, categoria,
               completada
        FROM tareas
        ORDER BY id DESC
        """
    ).fetchall()


def crear(titulo, descripcion=None, fecha_limite=None, prioridad="media",
          categoria="Otros", completada=False):
    """Inserta una tarea y devuelve su id.

    fecha_limite debe ser un texto con formato AAAA-MM-DD o None.
    """
    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO tareas (titulo, descripcion, fecha_limite, prioridad,
                            categoria, completada)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (titulo, descripcion, fecha_limite, prioridad, categoria,
         int(completada)),
    )
    db.commit()
    return cursor.lastrowid


def existe_titulo(titulo):
    """Indica si ya hay una tarea con exactamente ese título."""
    fila = get_db().execute(
        "SELECT 1 FROM tareas WHERE titulo = ? LIMIT 1", (titulo,)
    ).fetchone()
    return fila is not None
