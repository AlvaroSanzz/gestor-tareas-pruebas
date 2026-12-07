"""Pruebas de las acciones sobre tareas: crear (RF-01), editar (RF-03),
eliminar (RF-04) y cambiar estado (RF-05)."""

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


@pytest.mark.parametrize("volver", ["http://externo.example/", "//externo"])
def test_volver_nunca_redirige_fuera_de_la_aplicacion(client, crear_tarea,
                                                      volver):
    tarea_id = crear_tarea()
    respuesta = client.post(f"/tareas/{tarea_id}/estado",
                            data={"volver": volver})
    assert respuesta.headers["Location"] == "/"
