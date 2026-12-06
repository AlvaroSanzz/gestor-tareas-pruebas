"""Rutas (vistas) de la aplicación.

Este módulo solo se ocupa de la capa web: recibe las peticiones HTTP,
llama a las funciones de acceso a datos y devuelve plantillas o
redirecciones. No contiene SQL (RNF-05).
"""

from flask import (Blueprint, abort, flash, redirect, render_template,
                   request, url_for)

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


def _mostrar_formulario(titulo_pagina, texto_boton, valores, errores,
                        estado=200):
    """Muestra el formulario de tarea con los valores y errores indicados.

    Se usa para crear y para editar, tanto al abrir el formulario como al
    volver a mostrarlo tras un error de validación.
    """
    return render_template(
        "formulario.html",
        titulo_pagina=titulo_pagina,
        texto_boton=texto_boton,
        valores=valores,
        errores=errores,
        prioridades=PRIORIDADES,
        categorias=CATEGORIAS,
        titulo_max=TITULO_MAX,
    ), estado


def _obtener_o_404(tarea_id):
    """Devuelve la tarea o corta la petición con un error 404."""
    tarea = repositorio.obtener(tarea_id)
    if tarea is None:
        abort(404)
    return tarea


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
        return _mostrar_formulario("Nueva tarea", "Crear tarea",
                                   VALORES_INICIALES, {})

    datos, errores = validar_tarea(request.form)
    if errores:
        flash("No se ha guardado la tarea: revisa los campos marcados.",
              "error")
        # Se devuelven los datos tal como se enviaron (request.form), para que
        # el usuario vea exactamente lo que escribió. El código 400 indica que
        # la petición no era válida.
        return _mostrar_formulario("Nueva tarea", "Crear tarea",
                                   request.form, errores, estado=400)

    repositorio.crear(**datos)
    flash(f"Tarea «{datos['titulo']}» creada.", "exito")
    return redirect(url_for("tareas.lista"))


@bp.route("/tareas/<int:tarea_id>/editar", methods=["GET", "POST"])
def editar(tarea_id):
    """Edita una tarea existente (RF-03) con la misma validación (RF-09).

    - GET: muestra el formulario con los datos actuales de la tarea.
    - POST: valida y guarda los cambios, o vuelve a mostrar el formulario
      con los errores.
    Si el id no existe, responde con la página 404.
    """
    tarea = _obtener_o_404(tarea_id)

    if request.method == "GET":
        return _mostrar_formulario("Editar tarea", "Guardar cambios",
                                   tarea, {})

    datos, errores = validar_tarea(request.form)
    if errores:
        flash("No se han guardado los cambios: revisa los campos marcados.",
              "error")
        return _mostrar_formulario("Editar tarea", "Guardar cambios",
                                   request.form, errores, estado=400)

    repositorio.actualizar(tarea_id, **datos)
    flash(f"Tarea «{datos['titulo']}» actualizada.", "exito")
    return redirect(url_for("tareas.lista"))


@bp.route("/tareas/<int:tarea_id>/eliminar", methods=["GET", "POST"])
def eliminar(tarea_id):
    """Elimina una tarea con confirmación previa (RF-04).

    - GET: muestra la página de confirmación (no borra nada).
    - POST: borra la tarea y vuelve al listado con un mensaje.
    El borrado solo se hace con POST, de modo que abrir el enlace o recargar
    la página nunca elimina una tarea por accidente.
    """
    tarea = _obtener_o_404(tarea_id)

    if request.method == "GET":
        return render_template("confirmar_eliminar.html", tarea=tarea)

    repositorio.eliminar(tarea_id)
    flash(f"Tarea «{tarea['titulo']}» eliminada.", "exito")
    return redirect(url_for("tareas.lista"))


@bp.route("/tareas/<int:tarea_id>/estado", methods=["POST"])
def cambiar_estado(tarea_id):
    """Marca una tarea como completada o la devuelve a pendiente (RF-05).

    Solo admite POST porque modifica datos; un GET recibe el error 405.
    """
    tarea = _obtener_o_404(tarea_id)
    repositorio.cambiar_estado(tarea_id)

    # El mensaje describe el estado nuevo (el contrario del que tenía).
    if tarea["completada"]:
        flash(f"Tarea «{tarea['titulo']}» reabierta como pendiente.", "exito")
    else:
        flash(f"Tarea «{tarea['titulo']}» marcada como completada.", "exito")
    return redirect(url_for("tareas.lista"))


@bp.app_errorhandler(404)
def pagina_no_encontrada(error):
    """Página propia para tareas o direcciones que no existen."""
    return render_template("404.html"), 404
