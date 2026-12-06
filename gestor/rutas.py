"""Rutas (vistas) de la aplicación.

Este módulo solo se ocupa de la capa web: recibe las peticiones HTTP,
llama a las funciones de acceso a datos y devuelve plantillas o
redirecciones. No contiene SQL (RNF-05).
"""

from urllib.parse import parse_qsl, urlencode

from flask import (Blueprint, abort, flash, redirect, render_template,
                   request, url_for)
from werkzeug.datastructures import MultiDict

from . import repositorio
from .constantes import (CATEGORIAS, ESTADOS, ORDEN_POR_DEFECTO, ORDENES,
                         PRIORIDADES)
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


# ---------------------------------------------------------------------------
# Funciones auxiliares
# ---------------------------------------------------------------------------

def _leer_filtros(args):
    """Lee los filtros del listado desde los parámetros de la URL.

    Cualquier valor no permitido se descarta (se trata como "sin filtro"),
    así que una URL manipulada nunca provoca un error.
    Devuelve un diccionario con las claves estado, prioridad, q y orden.
    """
    estado = args.get("estado", "")
    prioridad = args.get("prioridad", "")
    orden = args.get("orden", "")
    return {
        "estado": estado if estado in ESTADOS else "",
        "prioridad": prioridad if prioridad in PRIORIDADES else "",
        "q": args.get("q", "").strip()[:TITULO_MAX],
        "orden": orden if orden in ORDENES else ORDEN_POR_DEFECTO,
    }


def _filtros_activos(filtros):
    """Deja solo los filtros con valor, para construir URLs limpias.

    El orden por defecto se omite: "/?orden=recientes" equivale a "/".
    """
    return {
        clave: valor for clave, valor in filtros.items()
        if valor and not (clave == "orden" and valor == ORDEN_POR_DEFECTO)
    }


def _leer_volver():
    """Lee el parámetro "volver": los filtros activos del listado.

    Llega en la URL (enlaces Editar y Eliminar) o en un campo oculto de los
    formularios (POST). request.values busca en ambos sitios.
    """
    return request.values.get("volver", "")


def _url_listado(volver):
    """URL del listado con los filtros que había antes de la acción.

    "volver" es una cadena de consulta como "estado=pendiente&q=examen".
    En lugar de redirigir a ella directamente, se vuelve a pasar por
    _leer_filtros() y se reconstruye la URL con url_for(). Así solo se
    redirige a nuestro propio listado con valores válidos, y nunca a una
    dirección externa aunque alguien manipule el parámetro.
    """
    filtros = _leer_filtros(MultiDict(parse_qsl(volver)))
    return url_for("tareas.lista", **_filtros_activos(filtros))


def _mostrar_formulario(titulo_pagina, texto_boton, valores, errores,
                        estado=200):
    """Muestra el formulario de tarea con los valores y errores indicados.

    Se usa para crear y para editar, tanto al abrir el formulario como al
    volver a mostrarlo tras un error de validación.
    """
    volver = _leer_volver()
    return render_template(
        "formulario.html",
        titulo_pagina=titulo_pagina,
        texto_boton=texto_boton,
        valores=valores,
        errores=errores,
        prioridades=PRIORIDADES,
        categorias=CATEGORIAS,
        titulo_max=TITULO_MAX,
        volver=volver,
        url_volver=_url_listado(volver),
    ), estado


def _obtener_o_404(tarea_id):
    """Devuelve la tarea o corta la petición con un error 404."""
    tarea = repositorio.obtener(tarea_id)
    if tarea is None:
        abort(404)
    return tarea


# ---------------------------------------------------------------------------
# Rutas
# ---------------------------------------------------------------------------

@bp.route("/")
def lista():
    """Listado de tareas (RF-02) con filtros, búsqueda y orden.

    Parámetros opcionales de la URL, combinables entre sí:
      - estado: pendiente | completada (RF-06)
      - prioridad: alta | media | baja (RF-06)
      - q: texto a buscar en el título (RF-10)
      - orden: recientes | fecha_asc | fecha_desc (RF-07)
    """
    filtros = _leer_filtros(request.args)
    activos = _filtros_activos(filtros)

    tareas = repositorio.listar(
        estado=filtros["estado"],
        prioridad=filtros["prioridad"],
        texto=filtros["q"],
        orden=filtros["orden"],
    )

    return render_template(
        "lista.html",
        tareas=tareas,
        filtros=filtros,
        # El orden no reduce resultados: solo cuentan estado, prioridad y q
        # para decidir si el listado vacío se debe a los filtros.
        hay_filtros=any(clave != "orden" for clave in activos),
        # Hay algo que limpiar si hay cualquier filtro o un orden no habitual.
        hay_cambios=bool(activos),
        # Filtros activos en forma de cadena de consulta, para que las
        # acciones de cada tarea vuelvan a este mismo listado.
        volver=urlencode(activos),
        estados=ESTADOS,
        prioridades=PRIORIDADES,
        ordenes=ORDENES,
    )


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
    return redirect(_url_listado(_leer_volver()))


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
    return redirect(_url_listado(_leer_volver()))


@bp.route("/tareas/<int:tarea_id>/eliminar", methods=["GET", "POST"])
def eliminar(tarea_id):
    """Elimina una tarea con confirmación previa (RF-04).

    - GET: muestra la página de confirmación (no borra nada).
    - POST: borra la tarea y vuelve al listado con un mensaje.
    El borrado solo se hace con POST, de modo que abrir el enlace o recargar
    la página nunca elimina una tarea por accidente.
    """
    tarea = _obtener_o_404(tarea_id)
    volver = _leer_volver()

    if request.method == "GET":
        return render_template("confirmar_eliminar.html", tarea=tarea,
                               volver=volver,
                               url_volver=_url_listado(volver))

    repositorio.eliminar(tarea_id)
    flash(f"Tarea «{tarea['titulo']}» eliminada.", "exito")
    return redirect(_url_listado(volver))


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
    return redirect(_url_listado(_leer_volver()))


@bp.app_errorhandler(404)
def pagina_no_encontrada(error):
    """Página propia para tareas o direcciones que no existen."""
    return render_template("404.html"), 404
