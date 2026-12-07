"""Pruebas de las acciones sobre tareas: crear (RF-01), editar (RF-03),
eliminar (RF-04) y cambiar estado (RF-05)."""

import re

import pytest

from gestor.db import get_db

FORMULARIO_VALIDO = {
    "titulo": "Entregar la práctica",
    "descripcion": "Subirla al campus",
    "fecha_limite": "2026-12-20",
    "prioridad": "alta",
    "categoria": "Estudios",
}


# ---------- Crear (RF-01, RF-09) ----------

def test_crear_tarea_valida(client, leer_tarea):
    respuesta = client.post("/tareas/nueva", data=FORMULARIO_VALIDO)

    # Patrón Post/Redirect/Get: redirige al listado
    assert respuesta.status_code == 302
    assert respuesta.headers["Location"] == "/"

    tarea = leer_tarea(1)
    assert tarea["titulo"] == "Entregar la práctica"
    assert tarea["fecha_limite"] == "2026-12-20"
    assert tarea["completada"] == 0

    # El mensaje de confirmación aparece en el listado
    listado = client.get("/").get_data(as_text=True)
    assert "creada" in listado


def test_crear_tarea_no_valida_no_guarda_y_conserva_datos(client, leer_tarea):
    datos = dict(FORMULARIO_VALIDO, titulo="   ", descripcion="Texto escrito")
    respuesta = client.post("/tareas/nueva", data=datos)
    pagina = respuesta.get_data(as_text=True)

    assert respuesta.status_code == 400
    assert "El título es obligatorio." in pagina
    assert "Texto escrito" in pagina          # no se pierde lo escrito
    assert leer_tarea(1) is None              # no se ha guardado nada


def test_formulario_de_nueva_tarea_se_abre_vacio_con_valores_por_defecto(
        client):
    respuesta = client.get("/tareas/nueva")
    pagina = respuesta.get_data(as_text=True)

    assert respuesta.status_code == 200
    assert re.search(r'name="titulo"\s+value=""', pagina)
    # Prioridad "media" y categoría "Otros" vienen elegidas, y nada más
    assert re.search(r'<option value="media"\s+selected>', pagina)
    assert re.search(r'<option value="Otros"\s+selected>', pagina)
    assert pagina.count("selected>") == 2


def test_crear_guarda_los_datos_limpios_y_no_los_enviados(client,
                                                          leer_tarea):
    # La ruta debe guardar lo que devuelve la validación (sin espacios,
    # descripción vacía como NULL), no el texto tal como llegó.
    client.post("/tareas/nueva", data=dict(
        FORMULARIO_VALIDO, titulo="  Entregar  ", descripcion="   "))

    tarea = leer_tarea(1)
    assert tarea["titulo"] == "Entregar"
    assert tarea["descripcion"] is None
    assert tarea["prioridad"] == "alta"
    assert tarea["categoria"] == "Estudios"


# ---------- Editar (RF-03) ----------

def test_editar_carga_los_datos_y_guarda_los_cambios(app, client, crear_tarea,
                                                     leer_tarea):
    tarea_id = crear_tarea("Título original", prioridad="baja")
    # Se pone una fecha antigua para comprobar que actualizada_en cambia
    with app.app_context():
        get_db().execute("UPDATE tareas SET actualizada_en = '2000-01-01'")
        get_db().commit()

    formulario = client.get(f"/tareas/{tarea_id}/editar").get_data(as_text=True)
    assert 'value="Título original"' in formulario

    respuesta = client.post(f"/tareas/{tarea_id}/editar", data=FORMULARIO_VALIDO)
    assert respuesta.status_code == 302

    tarea = leer_tarea(tarea_id)
    assert tarea["titulo"] == "Entregar la práctica"
    assert tarea["prioridad"] == "alta"
    with app.app_context():
        actualizada_en = get_db().execute(
            "SELECT actualizada_en FROM tareas").fetchone()[0]
    assert actualizada_en > "2000-01-01"


def test_editar_con_errores_no_modifica(client, crear_tarea, leer_tarea):
    tarea_id = crear_tarea("No cambiar")
    datos = dict(FORMULARIO_VALIDO, fecha_limite="2026-02-30")
    respuesta = client.post(f"/tareas/{tarea_id}/editar", data=datos)

    assert respuesta.status_code == 400
    assert leer_tarea(tarea_id)["titulo"] == "No cambiar"


def test_editar_con_errores_conserva_lo_escrito_y_marca_el_campo(
        client, crear_tarea):
    tarea_id = crear_tarea("Título original")
    datos = dict(FORMULARIO_VALIDO, titulo="Título nuevo",
                 fecha_limite="2026-02-30")
    pagina = client.post(f"/tareas/{tarea_id}/editar",
                         data=datos).get_data(as_text=True)

    assert 'value="Título nuevo"' in pagina       # no se pierde lo escrito
    assert 'aria-invalid="true" aria-describedby="error-fecha_limite"' \
        in pagina


def test_editar_no_cambia_el_estado_de_la_tarea(client, crear_tarea,
                                                leer_tarea):
    tarea_id = crear_tarea(completada=True)
    client.post(f"/tareas/{tarea_id}/editar", data=FORMULARIO_VALIDO)
    assert leer_tarea(tarea_id)["completada"] == 1


@pytest.mark.parametrize("metodo, url", [
    ("get", "/tareas/999/editar"),
    ("post", "/tareas/999/editar"),
    ("get", "/tareas/999/eliminar"),
    ("post", "/tareas/999/eliminar"),
    ("post", "/tareas/999/estado"),
])
def test_tarea_inexistente_devuelve_404(client, metodo, url):
    respuesta = getattr(client, metodo)(url)
    assert respuesta.status_code == 404
    assert "No encontrado" in respuesta.get_data(as_text=True)


# ---------- Eliminar (RF-04) ----------

def test_eliminar_pide_confirmacion_y_despues_borra(client, crear_tarea,
                                                    leer_tarea):
    tarea_id = crear_tarea("Borrar esta")

    # GET solo muestra la confirmación: no borra nada
    confirmacion = client.get(f"/tareas/{tarea_id}/eliminar")
    assert "¿Seguro que quieres eliminar" in confirmacion.get_data(as_text=True)
    assert leer_tarea(tarea_id) is not None

    # POST borra y redirige con mensaje
    respuesta = client.post(f"/tareas/{tarea_id}/eliminar")
    assert respuesta.status_code == 302
    assert leer_tarea(tarea_id) is None
    assert "eliminada" in client.get("/").get_data(as_text=True)


def test_eliminar_solo_borra_la_tarea_indicada(client, crear_tarea,
                                               leer_tarea):
    borrar = crear_tarea("Borrar esta")
    conservar = crear_tarea("Conservar esta")

    client.post(f"/tareas/{borrar}/eliminar")

    assert leer_tarea(borrar) is None
    assert leer_tarea(conservar)["titulo"] == "Conservar esta"


# ---------- Cambiar estado (RF-05) ----------

def test_cambiar_estado_alterna_entre_pendiente_y_completada(client,
                                                             crear_tarea,
                                                             leer_tarea):
    tarea_id = crear_tarea()

    client.post(f"/tareas/{tarea_id}/estado")
    assert leer_tarea(tarea_id)["completada"] == 1
    assert "marcada como completada" in client.get("/").get_data(as_text=True)

    client.post(f"/tareas/{tarea_id}/estado")
    assert leer_tarea(tarea_id)["completada"] == 0
    assert "reabierta como pendiente" in client.get("/").get_data(as_text=True)


def test_cambiar_estado_no_admite_get(client, crear_tarea, leer_tarea):
    tarea_id = crear_tarea()
    assert client.get(f"/tareas/{tarea_id}/estado").status_code == 405
    assert leer_tarea(tarea_id)["completada"] == 0


# ---------- Volver al listado con los filtros activos ----------

def test_tras_una_accion_se_vuelve_al_listado_filtrado(client, crear_tarea):
    tarea_id = crear_tarea()
    filtros = "estado=pendiente&q=examen&orden=fecha_asc"
    respuesta = client.post(f"/tareas/{tarea_id}/estado",
                            data={"volver": filtros})
    assert respuesta.headers["Location"] == "/?" + filtros


@pytest.mark.parametrize("url, datos", [
    ("/tareas/nueva", FORMULARIO_VALIDO),
    ("/tareas/1/editar", FORMULARIO_VALIDO),
    ("/tareas/1/eliminar", {}),
])
def test_crear_editar_y_eliminar_vuelven_al_listado_filtrado(
        client, crear_tarea, url, datos):
    crear_tarea()
    filtros = "estado=pendiente&q=examen&orden=fecha_asc"
    respuesta = client.post(url, data=dict(datos, volver=filtros))
    assert respuesta.headers["Location"] == "/?" + filtros


def test_las_acciones_del_listado_llevan_los_filtros_activos(client,
                                                             crear_tarea):
    crear_tarea()
    pagina = client.get("/?estado=pendiente&q=tarea").get_data(as_text=True)
    volver = "volver=estado%3Dpendiente%26q%3Dtarea"

    assert f'href="/tareas/nueva?{volver}"' in pagina
    assert f'href="/tareas/1/editar?{volver}"' in pagina
    assert f'href="/tareas/1/eliminar?{volver}"' in pagina
    # Formulario de cambiar estado: campo oculto (el & se escapa en HTML)
    assert 'name="volver" value="estado=pendiente&amp;q=tarea"' in pagina


@pytest.mark.parametrize("url", [
    "/tareas/nueva",
    "/tareas/1/editar",
    "/tareas/1/eliminar",
])
def test_cancelar_vuelve_al_listado_filtrado(client, crear_tarea, url):
    crear_tarea()
    pagina = client.get(url, query_string={"volver": "estado=pendiente"}) \
        .get_data(as_text=True)
    assert '<a class="boton" href="/?estado=pendiente">Cancelar</a>' in pagina


@pytest.mark.parametrize("volver", ["http://externo.example/", "//externo"])
def test_volver_nunca_redirige_fuera_de_la_aplicacion(client, crear_tarea,
                                                      volver):
    tarea_id = crear_tarea()
    respuesta = client.post(f"/tareas/{tarea_id}/estado",
                            data={"volver": volver})
    assert respuesta.headers["Location"] == "/"
