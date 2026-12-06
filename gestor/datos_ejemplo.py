"""Comando de Flask para cargar tareas de ejemplo.

Uso (con el entorno virtual activado):

    flask --app app cargar-ejemplos

Las fechas se calculan respecto al día de hoy, de modo que las tareas
"vencidas" lo siguen estando y las "futuras" siguen siendo futuras sea cual
sea el día en que se carguen.

Ejecutarlo varias veces no duplica nada: solo se inserta cada tarea si no
existe ya otra con el mismo título.
"""

from datetime import date, timedelta

import click
# with_appcontext garantiza que el comando se ejecuta dentro del contexto de
# la aplicación (necesario para acceder a la base de datos), también cuando
# se invoca desde las pruebas y no desde la terminal.
from flask.cli import with_appcontext

from . import repositorio


def _dentro_de(dias):
    """Fecha ISO (AAAA-MM-DD) a 'dias' de hoy; negativo = en el pasado."""
    return (date.today() + timedelta(days=dias)).isoformat()


def _tareas_ejemplo():
    """Lista de tareas de ejemplo, variadas para probar todos los requisitos.

    Se construye en una función (y no como constante) para que las fechas se
    calculen en el momento de ejecutar el comando.
    """
    return [
        # --- Estudios ---
        dict(titulo="Preparar el examen de Estadística",
             descripcion="Temas 1 a 5 y ejercicios resueltos del campus.",
             fecha_limite=_dentro_de(3), prioridad="alta",
             categoria="Estudios"),
        # Mayúsculas y tildes: debe encontrarse al buscar "examen" (RF-10)
        dict(titulo="Repasar los EXÁMENES de años anteriores",
             descripcion="Descargar los modelos de las últimas convocatorias.",
             fecha_limite=None, prioridad="media",  # sin fecha
             categoria="Estudios"),
        # --- Trabajo ---
        # Pendiente con fecha pasada: debe aparecer como vencida (RF-08)
        dict(titulo="Enviar el informe trimestral al cliente",
             descripcion="Incluir las cifras de ventas y la previsión.",
             fecha_limite=_dentro_de(-5), prioridad="alta",
             categoria="Trabajo"),
        # Completada con fecha pasada: NO debe aparecer como vencida
        dict(titulo="Reunión de seguimiento del proyecto",
             descripcion="Revisar el calendario de entregas con el equipo.",
             fecha_limite=_dentro_de(-1), prioridad="media",
             categoria="Trabajo", completada=True),
        dict(titulo="Revisar el diseño de la página web",
             descripcion=None,
             fecha_limite=_dentro_de(10), prioridad="baja",
             categoria="Trabajo"),
        # --- Personal ---
        # Vence hoy: NO debe aparecer como vencida (caso límite de RF-08)
        dict(titulo="Comprar el regalo de cumpleaños de Begoña",
             descripcion="Mirar libros o entradas para un concierto.",
             fecha_limite=_dentro_de(0), prioridad="media",
             categoria="Personal"),
        dict(titulo="Apuntarse a clases de inglés",
             descripcion=None,
             fecha_limite=None, prioridad="baja",  # sin fecha
             categoria="Personal", completada=True),
        # --- Otros ---
        # Venció ayer: el caso límite opuesto, sí debe aparecer como vencida
        dict(titulo="Llevar el coche a la ITV",
             descripcion="Pedir cita antes y llevar la documentación.",
             fecha_limite=_dentro_de(-1), prioridad="baja",
             categoria="Otros"),
    ]


@click.command("cargar-ejemplos")
@with_appcontext
def cargar_ejemplos():
    """Carga tareas de ejemplo en la base de datos sin duplicarlas."""
    insertadas = 0
    for tarea in _tareas_ejemplo():
        if repositorio.existe_titulo(tarea["titulo"]):
            continue
        repositorio.crear(**tarea)
        insertadas += 1

    omitidas = len(_tareas_ejemplo()) - insertadas
    click.echo(f"Tareas de ejemplo insertadas: {insertadas}. "
               f"Ya existentes (omitidas): {omitidas}.")


def init_app(app):
    """Registra el comando en la aplicación."""
    app.cli.add_command(cargar_ejemplos)
