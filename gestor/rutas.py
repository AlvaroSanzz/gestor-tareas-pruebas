"""Rutas (vistas) de la aplicación.

Este módulo solo se ocupa de la capa web: recibe las peticiones HTTP,
llama a las funciones de acceso a datos y devuelve plantillas o
redirecciones. No contiene SQL (RNF-05).
"""

from flask import Blueprint, render_template

from . import repositorio

# Blueprint que agrupa todas las rutas del gestor de tareas.
bp = Blueprint("tareas", __name__)


@bp.route("/")
def lista():
    """Listado de todas las tareas con sus datos principales (RF-02)."""
    tareas = repositorio.listar()
    return render_template("lista.html", tareas=tareas)
