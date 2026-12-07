"""Validación que hace el propio navegador en el formulario (RF-09):
atributos required y type="date". Las pruebas de integración no pueden
comprobarla porque el cliente de pruebas de Flask no es un navegador.
"""

from datetime import date, timedelta

from playwright.sync_api import expect

from gestor import repositorio


def campo(page, etiqueta):
    """Campo de formulario por el texto exacto de su etiqueta."""
    return page.get_by_label(etiqueta, exact=True)


def test_el_navegador_exige_el_titulo_y_el_servidor_rechaza_solo_espacios(
        page, url_base, contar_tareas_ui):
    envios = []

    def registrar_envio(peticion):
        if peticion.method == "POST":
            envios.append(peticion.url)

    page.on("request", registrar_envio)
    page.goto(url_base + "/tareas/nueva")
    titulo = campo(page, "Título (obligatorio)")
    crear = page.get_by_role("button", name="Crear tarea")

    # 1. Título vacío: el navegador no envía el formulario
    crear.click()
    assert titulo.evaluate("el => el.validity.valueMissing") is True

    # 2. Solo espacios: "required" lo da por bueno y el formulario se envía;
    #    es el servidor quien lo rechaza y marca el campo.
    titulo.fill("   ")
    crear.click()
    expect(page.locator(".mensaje-error")).to_contain_text(
        "No se ha guardado la tarea")
    expect(page.get_by_text("El título es obligatorio.")).to_be_visible()
    expect(titulo).to_have_attribute("aria-invalid", "true")

    # Solo hubo un envío, el segundo: si el primero se hubiera enviado, se
    # habría registrado antes que este.
    assert len(envios) == 1
    assert contar_tareas_ui() == 0


def test_el_campo_fecha_solo_admite_fechas_y_se_guarda_en_formato_iso(
        page, url_base, servidor):
    page.goto(url_base + "/tareas/nueva")
    fecha = campo(page, "Fecha límite")
    expect(fecha).to_have_attribute("type", "date")

    # Un campo de tipo fecha descarta cualquier valor que no sea una fecha:
    # no se puede escribir "20/12/2026" ni "mañana".
    for texto in ("20/12/2026", "mañana"):
        valor = fecha.evaluate(
            "(el, texto) => { el.value = texto; return el.value; }", texto)
        assert valor == ""

    plazo = date.today() + timedelta(days=30)
    campo(page, "Título (obligatorio)").fill("Con fecha")
    fecha.fill(plazo.isoformat())
    page.get_by_role("button", name="Crear tarea").click()

    expect(page.locator(".tarea")).to_contain_text(plazo.strftime("%d/%m/%Y"))
    with servidor.app.app_context():
        assert repositorio.obtener(1)["fecha_limite"] == plazo.isoformat()
