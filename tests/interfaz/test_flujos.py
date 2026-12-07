"""Flujos completos de usuario en el navegador (prioridad alta).

No repiten los casos que ya prueban las pruebas de integración: comprueban
que las páginas, los enlaces y los formularios encajan entre sí cuando una
persona los usa con clics.
"""

from datetime import date, timedelta
from urllib.parse import parse_qs, urlsplit

from playwright.sync_api import expect

# Títulos de las tareas de ejemplo (gestor/datos_ejemplo.py)
EXAMEN = "Preparar el examen de Estadística"
EXAMENES = "Repasar los EXÁMENES de años anteriores"
ITV = "Llevar el coche a la ITV"                       # venció ayer
REGALO = "Comprar el regalo de cumpleaños de Begoña"   # vence hoy


def campo(page, etiqueta):
    """Campo de formulario por el texto exacto de su etiqueta. Exacto porque
    por defecto Playwright busca subcadenas y también mira los aria-label
    de los botones ("Completar «...»")."""
    return page.get_by_label(etiqueta, exact=True)


def filtros_de(url):
    """Parámetros de la URL como diccionario {nombre: valor}."""
    return {clave: valores[0]
            for clave, valores in parse_qs(urlsplit(url).query).items()}


def test_crear_y_editar_una_tarea(page, url_base):
    # Fecha futura calculada para que la tarea nunca aparezca como vencida
    plazo = date.today() + timedelta(days=30)

    page.goto(url_base + "/")
    page.get_by_role("link", name="+ Nueva tarea").click()
    campo(page, "Título (obligatorio)").fill("Entregar la práctica")
    campo(page, "Fecha límite").fill(plazo.isoformat())
    campo(page, "Prioridad").select_option("alta")
    campo(page, "Categoría").select_option("Estudios")
    page.get_by_role("button", name="Crear tarea").click()

    expect(page).to_have_url(url_base + "/")
    expect(page.locator(".mensaje-exito")).to_contain_text(
        "«Entregar la práctica» creada")
    tarea = page.locator(".tarea")
    expect(tarea).to_have_count(1)
    expect(tarea).to_contain_text(plazo.strftime("%d/%m/%Y"))
    expect(tarea).to_contain_text("Prioridad alta")
    expect(tarea).to_contain_text("Estudios")

    page.get_by_role("link", name="Editar «Entregar la práctica»").click()
    titulo = campo(page, "Título (obligatorio)")
    expect(titulo).to_have_value("Entregar la práctica")
    titulo.fill("Entregar la práctica final")
    page.get_by_role("button", name="Guardar cambios").click()

    expect(page.locator(".mensaje-exito")).to_contain_text(
        "«Entregar la práctica final» actualizada")
    expect(page.locator(".tarea-titulo")).to_have_text(
        ["Entregar la práctica final"])


def test_eliminar_pide_confirmacion_y_cancelar_no_borra(page, url_base,
                                                        crear_tarea_ui,
                                                        contar_tareas_ui):
    crear_tarea_ui("Borrar esta")
    page.goto(url_base + "/")
    eliminar = page.get_by_role("link", name="Eliminar «Borrar esta»")

    # Cancelar: vuelve al listado y la tarea sigue
    eliminar.click()
    expect(page.get_by_role("heading", name="Eliminar tarea")).to_be_visible()
    page.get_by_role("link", name="Cancelar").click()
    expect(page).to_have_url(url_base + "/")
    expect(page.locator(".tarea-titulo")).to_have_text(["Borrar esta"])
    assert contar_tareas_ui() == 1

    # Confirmar: la tarea desaparece
    eliminar.click()
    page.get_by_role("button", name="Sí, eliminar").click()
    expect(page.locator(".mensaje-exito")).to_contain_text(
        "«Borrar esta» eliminada")
    expect(page.locator(".tarea")).to_have_count(0)
    assert contar_tareas_ui() == 0


def test_buscar_y_filtrar_desde_la_barra_y_volver_con_los_filtros(
        page, url_base, con_ejemplos_ui):
    page.goto(url_base + "/")
    busqueda = campo(page, "Buscar en el título")
    estado = campo(page, "Estado")
    busqueda.fill("EXÁMEN")
    estado.select_option("pendiente")
    page.get_by_role("button", name="Aplicar").click()

    # Orden por defecto: más recientes primero (EXAMENES se crea después)
    titulos = page.locator(".tarea-titulo")
    expect(titulos).to_have_text([EXAMENES, EXAMEN])
    assert filtros_de(page.url)["q"] == "EXÁMEN"
    assert filtros_de(page.url)["estado"] == "pendiente"

    # Completar una tarea desde el listado filtrado vuelve al mismo listado:
    # la completada ya no es "pendiente" y desaparece.
    page.get_by_role("button", name=f"Completar «{EXAMEN}»").click()

    expect(page.locator(".mensaje-exito")).to_contain_text(
        "marcada como completada")
    expect(titulos).to_have_text([EXAMENES])
    expect(busqueda).to_have_value("EXÁMEN")
    expect(estado).to_have_value("pendiente")


def test_las_tareas_vencidas_se_distinguen_a_la_vista(page, url_base,
                                                      con_ejemplos_ui):
    page.goto(url_base + "/")
    vencida = page.locator(".tarea", has_text=ITV)
    vence_hoy = page.locator(".tarea", has_text=REGALO)

    expect(vencida.get_by_text("⚠ Vencida")).to_be_visible()
    expect(vencida.get_by_text("(plazo superado)")).to_be_visible()
    expect(vence_hoy.get_by_text("⚠ Vencida")).to_have_count(0)

    # La marca no depende solo del texto: el borde izquierdo de la vencida
    # tiene otro color que el de una tarea normal y que el resto de su
    # propio borde (se destaca el lateral, no solo se colorea la tarjeta).
    def color_del_borde(tarea, lado):
        return tarea.evaluate(
            "(el, lado) => getComputedStyle(el)[`border${lado}Color`]", lado)

    izquierdo = color_del_borde(vencida, "Left")
    assert izquierdo != color_del_borde(vence_hoy, "Left")
    assert izquierdo != color_del_borde(vencida, "Top")
