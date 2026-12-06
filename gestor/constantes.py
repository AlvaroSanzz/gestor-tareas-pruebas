"""Valores fijos de la aplicación (RF-01).

Es la única fuente de estas listas en el código Python: la usan los
desplegables de los formularios y la validación. Si se cambian, hay que
actualizar también las restricciones CHECK de schema.sql.
"""

# Prioridades, de mayor a menor importancia
PRIORIDADES = ("alta", "media", "baja")

# Categorías disponibles
CATEGORIAS = ("Estudios", "Trabajo", "Personal", "Otros")
