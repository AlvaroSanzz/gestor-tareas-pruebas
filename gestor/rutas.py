"""Rutas (vistas) de la aplicación.

Este módulo solo se ocupa de la capa web: recibe las peticiones HTTP,
llama a las funciones de acceso a datos y devuelve plantillas o
redirecciones. No contiene SQL (RNF-05).
"""

from flask import Blueprint, render_template

# Blueprint que agrupa todas las rutas del gestor de tareas.
bp = Blueprint("tareas", __name__)


@bp.route("/")
def inicio():
    """Página de inicio provisional (fase 0).

    En la fase 1 se sustituirá por el listado de tareas (RF-02).
    """
    return render_template("inicio.html")
