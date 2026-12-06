"""Acceso a datos de las tareas.

Todo el SQL de la aplicación está en este módulo (RNF-05). Las rutas llaman a
estas funciones y no conocen los detalles de la base de datos.

Todas las consultas usan parámetros (?) en lugar de concatenar texto, lo que
evita la inyección SQL.
"""

from datetime import date

from .constantes import ORDEN_POR_DEFECTO
from .db import get_db, normalizar

# Traducción de cada orden del listado (constantes.ORDENES) a SQL (RF-07).
# El texto del ORDER BY sale siempre de este diccionario y nunca de lo que
# escribe el usuario, así que no hay riesgo de inyección SQL.
# "fecha_limite IS NULL" vale 0 para las tareas con fecha y 1 para las que no
# la tienen, por lo que estas quedan al final en ambos sentidos.
# "id DESC" desempata: entre tareas con la misma fecha, la más reciente antes.
_ORDEN_SQL = {
    "recientes": "id DESC",
    "fecha_asc": "fecha_limite IS NULL, fecha_limite ASC, id DESC",
    "fecha_desc": "fecha_limite IS NULL, fecha_limite DESC, id DESC",
}


def listar(estado=None, prioridad=None, texto=None,
           orden=ORDEN_POR_DEFECTO, hoy=None):
    """Devuelve las tareas que cumplen los filtros indicados (RF-02).

    Todos los filtros son opcionales y combinables:
    :param estado: "pendiente" o "completada" (RF-06).
    :param prioridad: "alta", "media" o "baja" (RF-06).
    :param texto: texto a buscar en el título, sin distinguir mayúsculas
        ni tildes (RF-10).
    :param orden: una de las claves de constantes.ORDENES (RF-07).
    :param hoy: fecha de referencia para calcular las vencidas (RF-08). Por
        defecto, la fecha local del equipo; las pruebas pueden fijar otra.

    Cada fila incluye la columna calculada "vencida": 1 si la tarea está
    pendiente y su fecha límite es anterior a hoy, 0 en otro caso. Una
    tarea que vence hoy no está vencida. Si no tiene fecha, la comparación
    con NULL no se cumple y tampoco se marca.
    """
    # La fecha se calcula en Python (hora local del equipo) y no con
    # date('now') de SQLite, que usa la hora UTC: cerca de la medianoche
    # ambas podrían dar días distintos.
    hoy = hoy or date.today().isoformat()

    condiciones = []
    parametros = [hoy]  # primer parámetro: el de la columna "vencida"

    if estado == "pendiente":
        condiciones.append("completada = 0")
    elif estado == "completada":
        condiciones.append("completada = 1")

    if prioridad:
        condiciones.append("prioridad = ?")
        parametros.append(prioridad)

    if texto:
        # instr() busca el texto literalmente. Con LIKE, los caracteres % y _
        # escritos por el usuario actuarían como comodines.
        condiciones.append("instr(normalizar(titulo), ?) > 0")
        parametros.append(normalizar(texto))

    where = "WHERE " + " AND ".join(condiciones) if condiciones else ""
    order_by = _ORDEN_SQL.get(orden, _ORDEN_SQL[ORDEN_POR_DEFECTO])

    return get_db().execute(
        f"""
        SELECT id, titulo, descripcion, fecha_limite, prioridad, categoria,
               completada,
               CASE WHEN completada = 0 AND fecha_limite < ?
                    THEN 1 ELSE 0 END AS vencida
        FROM tareas
        {where}
        ORDER BY {order_by}
        """,
        parametros,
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
