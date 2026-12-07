# Resultados de las pruebas: gestor de tareas

Este documento recoge el resultado de aplicar el [plan de pruebas](plan-pruebas.md): cómo estaban las pruebas al empezar y cómo han quedado, la comprobación con fallos introducidos a propósito, el fallo real que se encontró y las limitaciones del entorno de pruebas.

Fecha de la última ejecución: 7 de diciembre de 2026.

## 1. Situación inicial y final

| | Inicial | Final |
|---|---|---|
| Pruebas unitarias | 14 (mezcladas con las demás) | **36** |
| Pruebas de integración | 38 (mezcladas con las demás) | **91** |
| Pruebas de interfaz (Playwright) | 0 | **12** |
| **Total** | **52** | **139** |
| Ejecutar un nivel por separado | No | Sí: `-m unitaria`, `-m integracion`, `-m interfaz` |
| Cobertura de líneas | 98,3 % (234 de 238) | **100 %** (238 de 238) |
| Cobertura de ramas | 91,1 % (51 de 56) | **100 %** (56 de 56) |
| Cobertura total (líneas + ramas) | 96,9 % | **100 %** |
| Umbral mínimo de cobertura | No había | 100 % (`fail_under` en `.coveragerc`) |
| Entorno reproducible | Solo `requirements.txt` | `requirements-dev.txt`, `scripts\instalar.ps1`, `scripts\probar.ps1` con log |

La cobertura se mide solo con las pruebas unitarias y de integración, para que las de interfaz, que recorren mucho código de una vez, no oculten huecos de las otras.

### Tiempos de ejecución

Medidos en el mismo equipo (Windows 11, Python 3.15.2), como mediana de tres ejecuciones:

| Ejecución | Inicial | Final |
|---|---|---|
| Unitarias | — | 0,1 s |
| Integración | — | 4,1 s |
| Interfaz | — | 12,4 s |
| **Todas** | **2,0 s** | **16,8 s** |

El aumento se debe casi todo a las pruebas de interfaz: cada una arranca la aplicación y usa un navegador real. Las unitarias y de integración, que se ejecutan con más frecuencia, siguen tardando menos de 5 segundos.

### Cobertura final por archivo

| Archivo | Inicial | Final |
|---|---|---|
| `gestor/__init__.py` | 88,9 % | 100 % |
| `gestor/config.py` | 100 % | 100 % |
| `gestor/constantes.py` | 100 % | 100 % |
| `gestor/datos_ejemplo.py` | 92,0 % | 100 % |
| `gestor/db.py` | 95,9 % | 100 % |
| `gestor/repositorio.py` | 100 % | 100 % |
| `gestor/rutas.py` | 97,8 % | 100 % |
| `gestor/validacion.py` | 100 % | 100 % |

### Cumplimiento de los criterios de finalización del plan

| Criterio | Resultado |
|---|---|
| Todas las pruebas pasan, en los tres niveles | Cumplido: 139 de 139. Las 12 de interfaz han pasado 3 veces seguidas, sin fallos intermitentes. |
| Cobertura igual o superior a la de partida | Cumplido: del 96,9 % al 100 %. |
| Cada funcionalidad de prioridad alta tiene pruebas de integración, y las que dependen del navegador también de interfaz | Cumplido (ver la tabla siguiente). |
| El entorno se instala y las pruebas se ejecutan desde cero siguiendo solo el README | Cumplido: sin `.venv` y sin Chromium, la instalación tarda 98 s y después pasan las 139 pruebas. |

| Funcionalidad de prioridad alta | Integración | Interfaz |
|---|---|---|
| Validación de datos (RF-09) | `test_tareas.py`, `test_esquema.py` | `test_validacion_navegador.py` (ambas) |
| Crear, editar y eliminar (RF-01, RF-03, RF-04) | `test_tareas.py` | `test_crear_y_editar_una_tarea`, `test_eliminar_pide_confirmacion_y_cancelar_no_borra` |
| Tareas vencidas (RF-08) | `test_listado.py` | `test_las_tareas_vencidas_se_distinguen_a_la_vista` |
| Búsqueda (RF-10) | `test_listado.py`, `test_seguridad.py` | `test_buscar_y_filtrar_desde_la_barra_y_volver_con_los_filtros` |
| Seguridad básica | `test_seguridad.py` | No depende del navegador |

## 2. Comprobación con fallos introducidos a propósito

Para comprobar que las pruebas detectan fallos, y no solo que pasan, se introdujeron 11 fallos en la aplicación, de uno en uno. Con cada fallo se ejecutaron las 139 pruebas y se anotaron las que fallaban. Después se restauró el archivo original. Al terminar, `git status` no mostraba ningún cambio en la aplicación y todas las pruebas volvieron a pasar.

| | Funcionalidad | Fallo introducido | Pruebas que lo detectaron |
|---|---|---|---|
| F1 | Validación | No se quitan los espacios del título (falta `.strip()` en `validacion.py`) | 5 en los tres niveles: unitarias `test_datos_validos_se_limpian` y `test_titulo_no_valido`; integración `test_crear_tarea_no_valida_no_guarda_y_conserva_datos` y `test_crear_guarda_los_datos_limpios_y_no_los_enviados`; interfaz `test_el_navegador_exige_el_titulo_y_el_servidor_rechaza_solo_espacios` |
| F2 | Vencidas | Una tarea que vence hoy se marca como vencida (`<` pasa a `<=` en `repositorio.py`) | 3: integración `test_regla_de_tareas_vencidas[hoy]` y `test_listado_marca_las_vencidas_con_texto`; interfaz `test_las_tareas_vencidas_se_distinguen_a_la_vista` |
| F3 | Búsqueda | La búsqueda usa `LIKE`, así que `%` y `_` actúan como comodines | 2 de integración: `test_busqueda_sin_distinguir_mayusculas_ni_tildes[%]` y `test_guion_bajo_se_busca_como_caracter_literal` |
| F4 | Búsqueda | La ñ se trata como una n con tilde (`db.py`) | 3: unitarias `test_normalizar_quita_tildes_y_mayusculas_pero_conserva_la_ene` y `test_normalizar_trata_igual_las_tildes_escritas_como_caracter_aparte`; integración `test_busqueda_sin_distinguir_mayusculas_ni_tildes[begona]` |
| F5 | Seguridad y filtros | El orden de la URL no se compara con la lista permitida (`rutas.py`) | 2 unitarias: `test_leer_filtros_descarta_valores_no_permitidos` (casos `orden`) |
| F6 | Eliminar | Abrir la página de confirmación (GET) ya borra la tarea | 2: integración `test_eliminar_pide_confirmacion_y_despues_borra`; interfaz `test_eliminar_pide_confirmacion_y_cancelar_no_borra` |
| F7 | Validación del navegador | El título pierde el atributo `required` (`formulario.html`) | **Solo interfaz**: `test_el_navegador_exige_el_titulo_y_el_servidor_rechaza_solo_espacios` |
| F8 | Conservar filtros | El botón Completar/Reabrir no envía los filtros activos (`lista.html`) | 2: integración `test_las_acciones_del_listado_llevan_los_filtros_activos`; interfaz `test_buscar_y_filtrar_desde_la_barra_y_volver_con_los_filtros` |
| F9 | Vencidas (visual) | La tarea vencida pierde el color propio del borde izquierdo (`estilos.css`) | **Ninguna en la primera ronda** (ver abajo). Tras reforzar la prueba, la detecta **solo interfaz**: `test_las_tareas_vencidas_se_distinguen_a_la_vista` |
| F10 | Móvil | Un título largo sin espacios ya no se parte (falta `overflow-wrap` en `estilos.css`) | **Solo interfaz**: `test_ninguna_pagina_se_desplaza_en_horizontal_en_movil[/]` |
| F11 | Base de datos | Se deshace la corrección del `CHECK` de la fecha (`schema.sql`) | 3 de integración: `test_la_base_de_datos_rechaza_fechas_con_formato_no_valido` |

**Resultado: 11 de 11 fallos detectados**, 10 en la primera ronda. Tres solo los detecta una prueba de interfaz (F7, F9 y F10), lo que confirma que ese nivel aporta algo que los otros no cubren.

**F9, el fallo que no se detectó al principio.** La prueba solo comprobaba que el borde izquierdo de una tarea vencida tuviera un color distinto del de una tarea normal. Sin la regla del borde izquierdo, ese borde toma el rojo claro del resto de la tarjeta y sigue siendo distinto del gris de una tarea normal, así que la prueba pasaba aunque se hubiera perdido el borde rojo intenso. Se reforzó para comprobar también que el borde izquierdo se distingue del resto del borde de la misma tarjeta. Así no depende de colores concretos y detecta este fallo. Con el código correcto sigue pasando.

## 3. Fallo real encontrado y su corrección

Al escribir las pruebas de las restricciones de la base de datos (`test_esquema.py`) se descubrió un fallo real en `gestor/schema.sql`.

- **Qué fallaba.** La restricción de la fecha límite era `fecha_limite IS NULL OR date(fecha_limite) = fecha_limite`. Rechazaba las fechas inexistentes como `2026-02-30`, pero aceptaba cualquier texto que no pareciera una fecha, como `20261220`, `mañana` o `20/12/2026`. Para esos textos, `date()` devuelve NULL, la comparación también da NULL, y un `CHECK` solo rechaza cuando el resultado es falso, no cuando es NULL.
- **Impacto.** Bajo. La validación de Python ya rechaza esos valores antes de guardarlos, así que en el uso normal no llegaban a la base de datos. Lo que fallaba era la segunda barrera que el esquema decía ofrecer.
- **Cómo se gestionó.** Primero se documentó con una prueba marcada como fallo conocido (`xfail(strict=True)`) y se consultó antes de corregirlo. Una vez aprobada la corrección, se comprobó que la marca avisaba al pasar la prueba y después se quitó.
- **Corrección.** Se añadió `date(fecha_limite) IS NOT NULL` a la condición (commit `8fa6d5c`). Las 3 pruebas pasan.
- **Limitación.** La corrección solo se aplica a las bases de datos nuevas: `CREATE TABLE IF NOT EXISTS` no modifica una tabla que ya existe. Está documentado en el apartado de limitaciones del README.

Este fallo es también un ejemplo de lo que la cobertura no mide: el código Python estaba cubierto, pero `schema.sql` no es Python y coverage no lo analiza.

## 4. Limitaciones del entorno de pruebas

- **La cobertura solo mide Python.** Las plantillas, el CSS y `schema.sql` no aparecen en el 100 %. Las pruebas de interfaz los comprueban en parte, pero sin una cifra de cobertura. `app.py` (3 líneas de arranque) se excluye a propósito.
- **Un solo navegador.** Solo Chromium, como indica el plan. Sin ventana se usa *Chromium headless shell*, que puede diferir en detalles del Chromium completo que se usa con `-Visible`.
- **El móvil es una emulación.** Se emula un teléfono de 375 × 667 px en Chromium de escritorio. Solo se comprueba que no haya desplazamiento horizontal y que los elementos principales se vean, no el aspecto en un dispositivo real.
- **Las pruebas de interfaz no usan `python app.py`.** La aplicación se arranca en un hilo con la misma fábrica `create_app()`, pero sin modo de depuración y con una base de datos temporal. El arranque con `app.py` se sigue comprobando a mano.
- **Dependencia de la fecha del sistema.** Las tareas de ejemplo y la regla de vencidas usan la fecha del equipo. Una prueba de interfaz que empiece justo antes de la medianoche y termine después podría fallar una vez. Las pruebas de la regla en sí usan una fecha fija.
- **Comprobación con fallos limitada.** Se hizo a mano, con 11 fallos elegidos, sin una herramienta de pruebas de mutación (fuera del alcance del plan). Indica que las pruebas detectan fallos realistas, pero no garantiza que detecten cualquiera.
- **Instalación desde cero en el mismo equipo.** La comprobación se hizo borrando `.venv` y con Chromium descargado en una carpeta vacía, pero con Python ya instalado y los paquetes de pip en la caché local. En un equipo nuevo, la descarga de paquetes tardará algo más.
- **Solo Windows y PowerShell.** Los scripts son de PowerShell (compatibles con la versión 5.1 y la 7). En otros sistemas se puede usar pytest directamente, pero no se ha probado. Tampoco hay integración continua: las pruebas se ejecutan a mano.
- **Umbral de cobertura del 100 %.** Cualquier línea o rama nueva sin probar hace fallar la ejecución con cobertura. Es intencionado, pero obliga a escribir pruebas para cada cambio.
- **Aviso de pytest-playwright filtrado.** La versión 0.10.0 del plugin produce un aviso de obsolescencia con pytest 9 que no se debe al proyecto. Se ha filtrado solo ese aviso en `pytest.ini`. `requirements.txt` limita pytest a una versión anterior a la 10.

## 5. Versiones utilizadas

| Herramienta | Versión |
|---|---|
| Python | 3.15.2 |
| Flask | 3.1.3 |
| pytest | 9.2.0 |
| pytest-cov | 7.1.0 |
| coverage | 7.18.0 |
| pytest-playwright | 0.10.0 |
| Playwright | 1.65.3 |
| Chromium | 159.0.8154.6 (Chrome for Testing; Playwright chromium v1255) |
| Windows | 11 Home (10.0.26300), Windows PowerShell 5.1 |
