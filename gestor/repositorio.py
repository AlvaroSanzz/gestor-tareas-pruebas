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


def obtener(tarea_id):
    """Devuelve la tarea con ese id, o None si no existe."""
    return get_db().execute(
        """
        SELECT id, titulo, descripcion, fecha_limite, prioridad, categoria,
               completada
        FROM tareas
        WHERE id = ?
        """,
        (tarea_id,),
    ).fetchone()


def actualizar(tarea_id, titulo, descripcion, fecha_limite, prioridad,
               categoria):
    """Modifica los campos editables de una tarea (RF-03).

    También actualiza actualizada_en con la fecha y hora actuales (UTC).
    Devuelve True si la tarea existía y se ha modificado.
    """
    db = get_db()
    cursor = db.execute(
        """
        UPDATE tareas
        SET titulo = ?, descripcion = ?, fecha_limite = ?, prioridad = ?,
            categoria = ?, actualizada_en = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (titulo, descripcion, fecha_limite, prioridad, categoria, tarea_id),
    )
    db.commit()
    return cursor.rowcount == 1


def eliminar(tarea_id):
    """Borra una tarea (RF-04). Devuelve True si existía."""
    db = get_db()
    cursor = db.execute("DELETE FROM tareas WHERE id = ?", (tarea_id,))
    db.commit()
    return cursor.rowcount == 1


def cambiar_estado(tarea_id):
    """Alterna una tarea entre pendiente y completada (RF-05).

    El cambio se hace en una sola sentencia (1 - completada), así no depende
    de un valor leído antes que podría estar desactualizado.
    Devuelve True si la tarea existía.
    """
    db = get_db()
    cursor = db.execute(
        """
        UPDATE tareas
        SET completada = 1 - completada,
            actualizada_en = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (tarea_id,),
    )
    db.commit()
    return cursor.rowcount == 1


def existe_titulo(titulo):
    """Indica si ya hay una tarea con exactamente ese título."""
    fila = get_db().execute(
        "SELECT 1 FROM tareas WHERE titulo = ? LIMIT 1", (titulo,)
    ).fetchone()
    return fila is not None
