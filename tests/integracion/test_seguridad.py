"""Pruebas de seguridad básica: inyección SQL, inyección de HTML y
redirecciones a sitios externos.

Cada prueba envía a la aplicación lo que enviaría un atacante y comprueba
que se trata como texto normal y no cambia el comportamiento.
"""

from urllib.parse import urlencode

import pytest

from gestor import repositorio

FORMULARIO_VALIDO = {
    "titulo": "Tarea",
    "descripcion": "",
    "fecha_limite": "",
    "prioridad": "media",
    "categoria": "Otros",
}

SCRIPT = "<script>alert(1)</script>"
SCRIPT_ESCAPADO = "&lt;script&gt;alert(1)&lt;/script&gt;"


def contar_tareas(app):
    """Número de tareas en la base de datos (para ver que sigue intacta)."""
    with app.app_context():
        return len(repositorio.listar())


# ---------- Inyección SQL ----------

@pytest.mark.parametrize("filtros", [
    {"estado": "pendiente' OR '1'='1"},
    {"prioridad": "alta' OR '1'='1"},
    {"orden": "id; DROP TABLE tareas"},
    {"orden": "fecha_asc, (SELECT 1)"},
])
def test_inyeccion_sql_en_filtros_y_orden_se_ignora(app, client, con_ejemplos,
                                                    titulos_del_listado,
                                                    filtros):
    # El valor no está en la lista de permitidos: se trata como "sin filtro"
    # y se muestran las 8 tareas, con la tabla intacta.
    assert len(titulos_del_listado(client, urlencode(filtros))) == 8
    assert contar_tareas(app) == 8


@pytest.mark.parametrize("texto", [
    "' OR 1=1 --",
    "x'); DROP TABLE tareas; --",
])
def test_inyeccion_sql_en_la_busqueda_se_busca_como_texto(
        app, client, con_ejemplos, titulos_del_listado, texto):
    # Ningún título contiene ese texto: no hay resultados y la tabla sigue.
    assert titulos_del_listado(client, urlencode({"q": texto})) == []
    assert contar_tareas(app) == 8


def test_titulo_con_sql_se_guarda_literalmente(app, client, leer_tarea):
    titulo = "x'); DROP TABLE tareas; --"
    client.post("/tareas/nueva", data=dict(FORMULARIO_VALIDO, titulo=titulo))

    assert leer_tarea(1)["titulo"] == titulo
    assert contar_tareas(app) == 1


# ---------- Inyección de HTML ----------

@pytest.mark.parametrize("url", [
    "/",
    "/tareas/1/editar",
    "/tareas/1/eliminar",
])
def test_html_en_titulo_y_descripcion_se_muestra_escapado(client,
                                                          crear_tarea, url):
    crear_tarea(SCRIPT, descripcion=SCRIPT)
    pagina = client.get(url).get_data(as_text=True)

    assert SCRIPT not in pagina
    assert SCRIPT_ESCAPADO in pagina


def test_html_en_el_mensaje_de_confirmacion_se_muestra_escapado(client):
    # El mensaje flash incluye el título: «<script>...» creada.
    client.post("/tareas/nueva", data=dict(FORMULARIO_VALIDO, titulo=SCRIPT))
    pagina = client.get("/").get_data(as_text=True)

    assert SCRIPT not in pagina
    assert f"«{SCRIPT_ESCAPADO}» creada" in pagina


@pytest.mark.parametrize("url", [
    "/tareas/nueva",
    "/tareas/1/editar",
    "/tareas/1/eliminar",
])
def test_html_en_el_parametro_volver_se_muestra_escapado(client, crear_tarea,
                                                         url):
    # "volver" se copia en un campo oculto: value="{{ volver }}". Sin
    # escapar, las comillas cerrarían el atributo e insertarían el script.
    crear_tarea()
    pagina = client.get(url, query_string={"volver": '">' + SCRIPT}) \
        .get_data(as_text=True)

    assert SCRIPT not in pagina
    assert '">' + SCRIPT not in pagina


# ---------- Redirección a sitios externos ----------

@pytest.mark.parametrize("volver", [
    "/\\externo.example",
    "\\\\externo.example",
    "javascript:alert(1)",
    "https://externo.example/?estado=pendiente",
])
def test_volver_con_direcciones_externas_vuelve_al_listado(client,
                                                           crear_tarea,
                                                           volver):
    tarea_id = crear_tarea()
    respuesta = client.post(f"/tareas/{tarea_id}/estado",
                            data={"volver": volver})
    assert respuesta.headers["Location"] == "/"


@pytest.mark.parametrize("url, datos", [
    ("/tareas/nueva", FORMULARIO_VALIDO),
    ("/tareas/1/editar", FORMULARIO_VALIDO),
    ("/tareas/1/eliminar", {}),
])
def test_ninguna_accion_redirige_fuera_de_la_aplicacion(client, crear_tarea,
                                                        url, datos):
    # El cambio de estado ya se prueba en test_tareas.py; aquí, el resto.
    crear_tarea()
    respuesta = client.post(url, data=dict(datos,
                                           volver="//externo.example"))
    assert respuesta.status_code == 302
    assert respuesta.headers["Location"] == "/"
