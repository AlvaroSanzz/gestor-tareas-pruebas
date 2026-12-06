"""Valores fijos de la aplicación.

Es la única fuente de estas listas en el código Python: la usan los
desplegables, la validación y los filtros. Si se cambian PRIORIDADES o
CATEGORIAS, hay que actualizar también las restricciones CHECK de schema.sql.
"""

# Prioridades, de mayor a menor importancia (RF-01)
PRIORIDADES = ("alta", "media", "baja")

# Categorías disponibles (RF-01)
CATEGORIAS = ("Estudios", "Trabajo", "Personal", "Otros")

# Valores del filtro por estado (RF-06)
ESTADOS = ("pendiente", "completada")

# Órdenes disponibles en el listado (RF-07): clave -> texto del desplegable.
# La traducción de cada clave a SQL está en repositorio.py.
ORDENES = {
    "recientes": "Más recientes primero",
    "fecha_asc": "Fecha límite: más próxima primero",
    "fecha_desc": "Fecha límite: más lejana primero",
}

# Orden que se aplica si no se elige ninguno
ORDEN_POR_DEFECTO = "recientes"
