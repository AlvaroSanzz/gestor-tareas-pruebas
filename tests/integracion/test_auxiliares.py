"""Pruebas de la funcionalidad auxiliar: página 404 y comando
"cargar-ejemplos"."""

from gestor import repositorio


def test_direccion_desconocida_muestra_la_pagina_404_propia(client):
    respuesta = client.get("/no-existe")
    pagina = respuesta.get_data(as_text=True)

    assert respuesta.status_code == 404
    assert "No encontrado" in pagina
    assert "Volver al listado" in pagina


def test_cargar_ejemplos_dos_veces_no_duplica(app, con_ejemplos):
    # con_ejemplos ya ha cargado las 8 tareas una vez.
    resultado = app.test_cli_runner().invoke(args=["cargar-ejemplos"])

    assert "insertadas: 0" in resultado.output
    assert "omitidas): 8" in resultado.output
    with app.app_context():
        assert len(repositorio.listar()) == 8
