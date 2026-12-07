"""Pruebas de persistencia (RNF-01): las tareas se guardan en un archivo
SQLite y siguen ahí al volver a arrancar la aplicación."""

from pathlib import Path

from gestor import create_app, repositorio

RAIZ_PROYECTO = Path(__file__).parents[2]


def test_las_tareas_siguen_tras_reiniciar_la_aplicacion(tmp_path):
    configuracion = {"TESTING": True,
                     "DATABASE": str(tmp_path / "persistente.db")}

    primera = create_app(configuracion)
    cliente = primera.test_client()
    cliente.post("/tareas/nueva", data={
        "titulo": "Sobrevivir al reinicio", "descripcion": "",
        "fecha_limite": "2026-12-20", "prioridad": "alta",
        "categoria": "Trabajo"})
    cliente.post("/tareas/1/estado")

    # Al crear la aplicación otra vez se vuelve a ejecutar schema.sql:
    # "CREATE TABLE IF NOT EXISTS" no debe borrar nada.
    segunda = create_app(configuracion)
    with segunda.app_context():
        tareas = [dict(fila) for fila in repositorio.listar()]

    assert len(tareas) == 1
    assert tareas[0]["titulo"] == "Sobrevivir al reinicio"
    assert tareas[0]["fecha_limite"] == "2026-12-20"
    assert tareas[0]["completada"] == 1


def test_sin_configuracion_la_base_de_datos_es_instance_tareas_db(
        monkeypatch):
    # create_app() sin configuración abriría la base de datos real. Para no
    # tocarla, se sustituye la inicialización de la base de datos por una
    # que no hace nada: solo se comprueba la ruta configurada.
    real = RAIZ_PROYECTO / "instance" / "tareas.db"
    antes = real.stat().st_mtime_ns if real.exists() else None
    monkeypatch.setattr("gestor.db.init_app", lambda app: None)

    app = create_app()

    assert Path(app.config["DATABASE"]) == real
    assert (real.stat().st_mtime_ns if real.exists() else None) == antes
