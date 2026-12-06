"""Rutas (vistas) de la aplicación.

Este módulo solo se ocupa de la capa web: recibe las peticiones HTTP,
llama a las funciones de acceso a datos y devuelve plantillas o
redirecciones. No contiene SQL (RNF-05).
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from . import repositorio
from .constantes import CATEGORIAS, PRIORIDADES
from .validacion import TITULO_MAX, validar_tarea

# Blueprint que agrupa todas las rutas del gestor de tareas.
bp = Blueprint("tareas", __name__)

# Valores con los que aparece el formulario de una tarea nueva.
VALORES_INICIALES = {
    "titulo": "",
    "descripcion": "",
    "fecha_limite": "",
    "prioridad": "media",
    "categoria": "Otros",
}


def _mostrar_formulario(valores, errores, estado=200):
    """Muestra el formulario de tarea con los valores y errores indicados.

    Se separa en una función porque se usa tanto al abrir el formulario como
    al volver a mostrarlo tras un error de validación (y en la fase 3, para
    editar).
    """
    return render_template(
        "formulario.html",
        titulo_pagina="Nueva tarea",
        texto_boton="Crear tarea",
        valores=valores,
        errores=errores,
        prioridades=PRIORIDADES,
        categorias=CATEGORIAS,
        titulo_max=TITULO_MAX,
    ), estado


@bp.route("/")
def lista():
    """Listado de todas las tareas con sus datos principales (RF-02)."""
    tareas = repositorio.listar()
    return render_template("lista.html", tareas=tareas)


@bp.route("/tareas/nueva", methods=["GET", "POST"])
def nueva():
    """Crea una tarea nueva (RF-01) validando los datos (RF-09).

    - GET: muestra el formulario vacío.
    - POST: valida los datos. Si hay errores, vuelve a mostrar el formulario
      con los mensajes y lo que ya se había escrito. Si son correctos, guarda
      la tarea y redirige al listado (patrón Post/Redirect/Get).
    """
    if request.method == "GET":
        return _mostrar_formulario(VALORES_INICIALES, {})

    datos, errores = validar_tarea(request.form)
    if errores:
        flash("No se ha guardado la tarea: revisa los campos marcados.",
              "error")
        # Se devuelven los datos tal como se enviaron (request.form), para que
        # el usuario vea exactamente lo que escribió. El código 400 indica que
        # la petición no era válida.
        return _mostrar_formulario(request.form, errores, estado=400)

    repositorio.crear(**datos)
    flash(f"Tarea «{datos['titulo']}» creada.", "exito")
    return redirect(url_for("tareas.lista"))
