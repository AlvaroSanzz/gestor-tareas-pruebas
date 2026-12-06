# Verificación de requisitos

Este documento relaciona cada requisito de [definicion-proyecto.md](definicion-proyecto.md) con los archivos donde está implementado y con la forma en que se ha comprobado que se cumple.

Hay dos tipos de verificación:

- **Prueba automática.** Una prueba de pytest de la carpeta `tests/`. Se ejecutan todas con `pytest` y en la última ejecución pasaron las 52.
- **Comprobación manual.** Una revisión en el navegador. Las comprobaciones de diseño se hicieron además con capturas a 375 px (móvil) y a 720, 1024 y 1280 px (escritorio).

## Requisitos funcionales

| ID | Requisito | Implementación | Verificación |
|---|---|---|---|
| RF-01 | Crear una tarea con título (obligatorio), descripción, fecha límite, prioridad y categoría | `gestor/rutas.py` (ruta `nueva`), `gestor/templates/formulario.html`, `gestor/repositorio.py` (`crear`), `gestor/constantes.py`, `gestor/schema.sql` | **Automática:** `test_tareas.py::test_crear_tarea_valida`. **Manual:** crear tareas desde «+ Nueva tarea» con y sin campos opcionales. |
| RF-02 | Mostrar el listado de todas las tareas con sus datos principales | `gestor/rutas.py` (ruta `lista`), `gestor/templates/lista.html`, `gestor/repositorio.py` (`listar`) | **Automática:** `test_listado.py::test_filtros[-8]`, el listado sin filtros muestra las 8 tareas de ejemplo. **Manual:** el listado muestra título, descripción, estado, prioridad, categoría y fecha. |
| RF-03 | Editar cualquier campo de una tarea existente | `gestor/rutas.py` (ruta `editar`), `gestor/repositorio.py` (`obtener`, `actualizar`), `gestor/templates/formulario.html` | **Automática:** `test_tareas.py::test_editar_carga_los_datos_y_guarda_los_cambios`, `test_editar_con_errores_no_modifica` y `test_tarea_inexistente_devuelve_404`. **Manual:** editar cada campo desde el botón «Editar». El estado se cambia con su propio botón (RF-05). |
| RF-04 | Eliminar una tarea, con confirmación previa | `gestor/rutas.py` (ruta `eliminar`), `gestor/templates/confirmar_eliminar.html`, `gestor/repositorio.py` (`eliminar`) | **Automática:** `test_tareas.py::test_eliminar_pide_confirmacion_y_despues_borra`. **Manual:** «Eliminar» lleva a la página de confirmación; «Cancelar» no borra y «Sí, eliminar» sí. |
| RF-05 | Marcar una tarea como completada y devolverla a pendiente | `gestor/rutas.py` (ruta `cambiar_estado`), `gestor/repositorio.py` (`cambiar_estado`), botón en `gestor/templates/lista.html` | **Automática:** `test_tareas.py::test_cambiar_estado_alterna_entre_pendiente_y_completada` y `test_cambiar_estado_no_admite_get`. **Manual:** botones «✓ Completar» y «↺ Reabrir». |
| RF-06 | Filtrar el listado por estado y por prioridad | `gestor/rutas.py` (`_leer_filtros`, ruta `lista`), `gestor/repositorio.py` (`listar`), barra de filtros en `gestor/templates/lista.html` | **Automática:** `test_listado.py::test_filtros` (7 combinaciones, incluidos valores no válidos) y `test_mensaje_cuando_ningun_resultado_coincide`. También `test_tareas.py::test_tras_una_accion_se_vuelve_al_listado_filtrado` (se conservan los filtros tras una acción). **Manual:** combinar filtros y usar «Limpiar filtros». |
| RF-07 | Ordenar el listado por fecha límite | `gestor/repositorio.py` (`_ORDEN_SQL`), `gestor/constantes.py` (`ORDENES`), desplegable en `gestor/templates/lista.html` | **Automática:** `test_listado.py::test_orden_ascendente_y_descendente_con_sin_fecha_al_final`. **Manual:** opciones «Fecha: más próxima» y «Fecha: más lejana». |
| RF-08 | Señalar visualmente las tareas pendientes cuya fecha límite ya ha pasado | `gestor/repositorio.py` (columna calculada `vencida` en `listar`), `gestor/templates/lista.html`, `gestor/static/css/estilos.css` (sección 9) | **Automática:** `test_listado.py::test_regla_de_tareas_vencidas` (casos ayer, hoy, mañana, sin fecha y completada) y `test_listado_marca_las_vencidas_con_texto`. **Manual:** etiqueta «⚠ Vencida», texto «(plazo superado)» y borde rojo, comprobados en las capturas. |
| RF-09 | Validar los formularios: título no vacío y fecha con formato correcto, con mensaje de error | `gestor/validacion.py`, `gestor/templates/formulario.html` (mensajes junto a cada campo), restricciones CHECK en `gestor/schema.sql` | **Automática:** las 13 pruebas de `test_validacion.py`, y `test_tareas.py::test_crear_tarea_no_valida_no_guarda_y_conserva_datos` y `test_editar_con_errores_no_modifica`. **Manual:** título solo con espacios, y fecha no válida introducida cambiando el tipo del campo con F12. |
| RF-10 | Buscar tareas por texto contenido en el título | `gestor/db.py` (`normalizar`, registrada como función SQL), `gestor/repositorio.py` (`listar`), campo de búsqueda en `gestor/templates/lista.html` | **Automática:** `test_listado.py::test_busqueda_sin_distinguir_mayusculas_ni_tildes` (8 casos: mayúsculas, tildes, ñ, símbolos) y `test_normalizar_quita_tildes_y_mayusculas_pero_conserva_la_ene`. **Manual:** búsquedas `examen`, `EXÁMEN`, `reunion`, `BEGOÑA` y `begona` con las tareas de ejemplo. |

## Requisitos no funcionales

| ID | Requisito | Implementación | Verificación |
|---|---|---|---|
| RNF-01 | Persistencia en SQLite, en un único archivo dentro del proyecto | `gestor/db.py`, `gestor/schema.sql`, `gestor/config.py` (archivo `instance/tareas.db`) | **Manual:** las tareas siguen ahí tras cerrar y volver a arrancar la aplicación, y el archivo `instance/tareas.db` se crea solo al arrancar. **Automática:** todas las pruebas trabajan sobre una base de datos SQLite temporal. |
| RNF-02 | Backend en Python con Flask y vistas con plantillas HTML (Jinja2) y CSS | `gestor/` (Flask), `gestor/templates/` (Jinja2), `gestor/static/css/estilos.css` | **Manual:** revisión del código y de `requirements.txt`; no se usa JavaScript ni ningún framework de interfaz. |
| RNF-03 | Ejecución en local con un solo comando, tras instalar las dependencias de `requirements.txt` | `app.py`, `requirements.txt`, creación automática del esquema en `gestor/db.py` (`init_app`) | **Manual:** instalación desde cero siguiendo el README y arranque con `python app.py`, sin pasos previos de inicialización. |
| RNF-04 | Interfaz sencilla y legible, adaptada a escritorio y móvil | `gestor/static/css/estilos.css` (diseño pensado primero para móvil, media query a partir de 720 px), `<meta name="viewport">` en `gestor/templates/base.html` | **Manual:** capturas a 375 px y a 720, 1024 y 1280 px de todas las páginas (listado, filtrado, sin resultados, formulario con errores, edición y confirmación): no hay desplazamiento horizontal, los textos no se recortan y los botones miden al menos 44 px de alto. |
| RNF-05 | Código organizado en módulos (rutas, acceso a datos, plantillas) y con comentarios | `gestor/rutas.py` (rutas), `gestor/repositorio.py` (acceso a datos, todo el SQL), `gestor/templates/` (plantillas); además `validacion.py`, `db.py`, `constantes.py` | **Manual:** revisión de que cada módulo y función tiene su comentario y de que `rutas.py` no contiene SQL. |
| RNF-06 | Instrucciones de instalación y ejecución en un `README.md` | `README.md` | **Manual:** el README cubre requisitos previos, instalación en Windows (incluido el bloqueo de scripts de PowerShell), datos de ejemplo, arranque, pruebas, estructura y limitaciones. |

## Comprobaciones adicionales

Estas comprobaciones no corresponden a un requisito concreto, pero refuerzan la calidad de la aplicación:

| Aspecto | Verificación |
|---|---|
| Inyección SQL | Todas las consultas usan parámetros (`?`). El `ORDER BY` sale de un diccionario cerrado. **Automática:** `test_filtros[estado=xxx&prioridad=urgente&orden=hack-8]`. |
| Redirecciones abiertas (a webs externas) | El parámetro `volver` se reconstruye en el servidor. **Automática:** `test_tareas.py::test_volver_nunca_redirige_fuera_de_la_aplicacion`. |
| Inyección de HTML (XSS) | Jinja2 escapa automáticamente los datos. **Manual:** una tarea titulada `<script>alert(1)</script>` se muestra como texto. |
| Utilidad de las pruebas | Se introdujeron a propósito dos fallos: marcar como vencidas las tareas de hoy y no conservar la ñ al buscar. Las pruebas detectaron ambos (2 pruebas fallidas en cada caso) y volvieron a pasar al restaurar el código. |
