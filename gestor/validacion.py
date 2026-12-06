"""Validación de los datos del formulario de tareas (RF-09).

La validación se hace siempre en el servidor. Los atributos HTML del
formulario (required, type="date") solo son una ayuda para el usuario, ya que
el navegador se los puede saltar.
"""

import re
from datetime import date

from .constantes import CATEGORIAS, PRIORIDADES

# Longitud máxima del título, para evitar textos desproporcionados.
TITULO_MAX = 200

# Formato exacto AAAA-MM-DD. Se comprueba antes de date.fromisoformat()
# porque desde Python 3.11 esa función también acepta otros formatos ISO
# (por ejemplo "20261206" o "2026-W49-7") que no queremos guardar.
_PATRON_FECHA = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def validar_tarea(formulario):
    """Valida y limpia los datos recibidos del formulario.

    :param formulario: diccionario con los campos enviados (request.form).
    :return: tupla (datos, errores).
        - datos: diccionario listo para guardar en la base de datos.
        - errores: diccionario {campo: mensaje}; vacío si todo es correcto.
    """
    errores = {}

    # Título: obligatorio y no formado solo por espacios.
    titulo = formulario.get("titulo", "").strip()
    if not titulo:
        errores["titulo"] = "El título es obligatorio."
    elif len(titulo) > TITULO_MAX:
        errores["titulo"] = (
            f"El título no puede superar los {TITULO_MAX} caracteres."
        )

    # Descripción: opcional. Si está vacía se guarda como NULL.
    descripcion = formulario.get("descripcion", "").strip() or None

    # Fecha límite: opcional, pero si se indica debe ser una fecha real
    # con formato AAAA-MM-DD (el que envía <input type="date">).
    fecha_texto = formulario.get("fecha_limite", "").strip()
    fecha_limite = None
    if fecha_texto:
        try:
            if not _PATRON_FECHA.match(fecha_texto):
                raise ValueError
            # Detecta fechas inexistentes como 2026-02-30.
            fecha_limite = date.fromisoformat(fecha_texto).isoformat()
        except ValueError:
            errores["fecha_limite"] = (
                "La fecha no es válida. Usa el formato DD/MM/AAAA "
                "con una fecha que exista."
            )

    # Prioridad y categoría: deben ser uno de los valores permitidos.
    # En uso normal siempre lo son (vienen de un desplegable), pero se
    # comprueba por si el formulario se ha manipulado.
    prioridad = formulario.get("prioridad", "")
    if prioridad not in PRIORIDADES:
        errores["prioridad"] = "Elige una prioridad de la lista."

    categoria = formulario.get("categoria", "")
    if categoria not in CATEGORIAS:
        errores["categoria"] = "Elige una categoría de la lista."

    datos = {
        "titulo": titulo,
        "descripcion": descripcion,
        "fecha_limite": fecha_limite,
        "prioridad": prioridad,
        "categoria": categoria,
    }
    return datos, errores
