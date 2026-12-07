# Gestor de tareas

Aplicación web para gestionar tareas personales. Permite crear, editar y eliminar tareas, marcarlas como completadas y localizarlas con filtros, búsqueda y orden por fecha límite. Las tareas pendientes cuyo plazo ya ha pasado se resaltan como vencidas.

Está pensada para un único usuario que la ejecuta en su propio equipo. Los datos se guardan en una base de datos SQLite local, así que no se pierden al cerrar la aplicación.

Está hecha con Python, Flask, plantillas Jinja2 y CSS propio, sin JavaScript ni frameworks de interfaz. Los requisitos completos están en [docs/definicion-proyecto.md](docs/definicion-proyecto.md).

> **Nota sobre la autoría del código:** todo el código de este proyecto (aplicación, pruebas y documentación) lo ha generado Claude Code, el asistente de programación de Anthropic, a partir de peticiones en lenguaje natural desde Visual Studio Code. No se ha escrito código a mano.

## Funcionalidades

- Crear tareas con título (obligatorio), descripción, fecha límite, prioridad (alta, media o baja) y categoría (Estudios, Trabajo, Personal u Otros).
- Ver el listado de tareas con sus datos principales.
- Editar cualquier campo de una tarea.
- Eliminar una tarea, con una página de confirmación previa.
- Marcar una tarea como completada y devolverla a pendiente con un solo botón.
- Filtrar el listado por estado y por prioridad.
- Buscar por texto en el título, sin distinguir mayúsculas ni tildes. Por ejemplo, `examen` encuentra «EXÁMENES». La ñ se trata como una letra distinta de la n.
- Ordenar por fecha límite, en sentido ascendente o descendente. Las tareas sin fecha quedan al final.
- Resaltar las tareas vencidas con la etiqueta «⚠ Vencida». Una tarea está vencida si sigue pendiente y su fecha límite es anterior a hoy.
- Validar los formularios: si hay un error, se muestra un mensaje junto al campo y se conserva lo ya escrito.
- Diseño adaptado a móvil y escritorio.

## Requisitos previos

| Herramienta | Versión | Para qué |
|---|---|---|
| [Python](https://www.python.org/downloads/) | 3.10 o superior (desarrollado y probado con 3.15.2) | Ejecutar la aplicación |
| [Git](https://git-scm.com/downloads) | Cualquier versión reciente | Descargar el proyecto (opcional: también se puede copiar la carpeta) |
| Conexión a Internet | — | Solo para instalar: dependencias y Chromium para las pruebas de interfaz |

Para comprobar las versiones instaladas, abre PowerShell y ejecuta:

```powershell
python --version
git --version
```

Si `python` no se reconoce, reinstala Python y marca la casilla **«Add python.exe to PATH»** del instalador.

## Instalación en Windows (PowerShell)

Todos los comandos se ejecutan en PowerShell, desde la carpeta del proyecto.

**1. Descargar el proyecto** (o copiar la carpeta `gestor-tareas` y entrar en ella):

```powershell
git clone <URL-del-repositorio> gestor-tareas
cd gestor-tareas
```

**2. Crear el entorno virtual.** Es una instalación de Python aislada para este proyecto, que no afecta al resto del sistema:

```powershell
python -m venv .venv
```

**3. Activar el entorno virtual:**

```powershell
.\.venv\Scripts\Activate.ps1
```

Si sale un error como *«la ejecución de scripts está deshabilitada en este sistema»*, PowerShell está bloqueando los scripts. Permítelos para tu usuario, ejecutando lo siguiente una sola vez, y vuelve a activar el entorno:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Con el entorno activado, la línea de comandos empieza por `(.venv)`.

**4. Instalar las dependencias:**

```powershell
pip install -r requirements.txt
```

## Cargar datos de ejemplo (opcional)

Con el entorno virtual activado:

```powershell
flask --app app cargar-ejemplos
```

El comando inserta 8 tareas variadas para probar todas las funciones:
- las tres prioridades y las cuatro categorías;
- tareas completadas y tareas sin fecha;
- tareas vencidas y una que vence hoy;
- títulos con tildes, ñ y mayúsculas.

Las fechas se calculan a partir del día en que se ejecuta el comando. Ejecutarlo más de una vez no duplica las tareas: solo crea las que falten.

## Arrancar la aplicación

Con el entorno virtual activado:

```powershell
python app.py
```

Abre http://127.0.0.1:5000 en el navegador. Para detener el servidor, pulsa `Ctrl+C` en PowerShell.

La base de datos se crea sola en `instance\tareas.db` la primera vez que se arranca. Para empezar de cero, detén el servidor y borra ese archivo:

```powershell
Remove-Item instance\tareas.db
```

## Pruebas

El proyecto tiene 139 pruebas automáticas en tres niveles:

| Nivel | Carpeta | Pruebas | Qué comprueban |
|---|---|---|---|
| Unitarias | `tests\unitarias\` | 36 | Funciones aisladas: validación, búsqueda sin tildes, filtros y formato de fechas |
| Integración | `tests\integracion\` | 91 | Rutas de Flask con la base de datos: operaciones con tareas, listado, seguridad, persistencia |
| Interfaz | `tests\interfaz\` | 12 | La aplicación arrancada y usada desde Chromium: flujos completos, validación del navegador y vista móvil |

Todas usan una base de datos temporal y nunca modifican `instance\tareas.db`. El plan está en [docs/plan-pruebas.md](docs/plan-pruebas.md) y los resultados en [docs/resultados-pruebas.md](docs/resultados-pruebas.md).

### 1. Instalar el entorno de pruebas

Requisito: Python en el PATH (ver [Requisitos previos](#requisitos-previos)) y conexión a Internet. Desde la carpeta del proyecto, en PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\instalar.ps1
```

El script crea el entorno virtual `.venv` (o reutiliza el que exista), instala las dependencias de `requirements-dev.txt` (las de la aplicación más pytest-cov y pytest-playwright) y descarga Chromium para las pruebas de interfaz (unos 330 MB, en `%LOCALAPPDATA%\ms-playwright`). Con `-Recrear` borra el entorno virtual y lo crea de nuevo.

`-ExecutionPolicy Bypass` permite ejecutar el script aunque PowerShell tenga bloqueados los scripts, solo para esa ejecución y sin cambiar la configuración del sistema.

### 2. Ejecutar las pruebas

No hace falta activar el entorno virtual: el script usa el de `.venv`.

```powershell
# Todas las pruebas (unos 20 segundos)
powershell -ExecutionPolicy Bypass -File scripts\probar.ps1

# Todas, midiendo la cobertura (es lo que hay que ejecutar para comprobar el umbral)
powershell -ExecutionPolicy Bypass -File scripts\probar.ps1 -Cobertura

# Un solo nivel: unitarias, integracion o interfaz
powershell -ExecutionPolicy Bypass -File scripts\probar.ps1 -Nivel unitarias

# Pruebas de interfaz viendo el navegador (para seguirlas o hacer capturas)
powershell -ExecutionPolicy Bypass -File scripts\probar.ps1 -Nivel interfaz -Visible

# Solo las pruebas cuyo nombre contiene un texto
powershell -ExecutionPolicy Bypass -File scripts\probar.ps1 -Filtro buscar
```

Al terminar, el script indica si todas han pasado. Su código de salida es 0 si todo ha ido bien y distinto de 0 si algo ha fallado.

### 3. Resultados

- **Log de cada ejecución:** `logs\pruebas_AAAA-MM-DD_HH-mm-ss_<nivel>.log`, con la fecha, el comando y la salida completa de pytest. Sirve como evidencia de la ejecución. La carpeta `logs\` no se sube a git.
- **Informe de cobertura** (con `-Cobertura`): abre `htmlcov\index.html` en el navegador. Muestra, archivo por archivo, qué líneas y ramas se han ejecutado.
- **Umbral de cobertura:** la cobertura se mide solo con las pruebas unitarias y de integración, y debe ser del 100 % de líneas y ramas (`fail_under` en `.coveragerc`). Si baja, la ejecución con `-Cobertura` falla. Con un solo nivel (`-Nivel unitarias -Cobertura`) se mide, pero sin exigir el umbral.

### Ejecutar pytest directamente

Con el entorno virtual activado también se puede usar pytest directamente:

```powershell
pytest                                   # todas
pytest -m unitaria                       # un nivel: unitaria, integracion o interfaz
pytest -m "not interfaz" --cov --cov-report=html   # con cobertura
pytest -m interfaz --headed --slowmo 500           # navegador visible
pytest -v                                # nombre de cada prueba
```

Cada prueba recibe el marcador de su nivel según la carpeta en la que está. Una prueba fuera de `unitarias\`, `integracion\` o `interfaz\` hace que pytest se detenga con un error.

## Estructura del proyecto

```
gestor-tareas/
├── app.py                    # Punto de entrada: python app.py
├── requirements.txt          # Dependencias de la aplicación (Flask y pytest)
├── requirements-dev.txt      # Dependencias de las pruebas (pytest-cov, pytest-playwright)
├── pytest.ini                # Configuración de pytest: niveles (marcadores) y avisos
├── .coveragerc               # Configuración de la cobertura: ramas, umbral, informe HTML
├── README.md                 # Este documento
├── docs/
│   ├── definicion-proyecto.md       # Requisitos del proyecto
│   ├── verificacion-requisitos.md   # Dónde y cómo se cumple cada requisito
│   ├── plan-pruebas.md              # Plan de pruebas: riesgos, niveles, criterios
│   └── resultados-pruebas.md        # Resultados: cobertura, fallos introducidos, limitaciones
├── scripts/
│   ├── instalar.ps1          # Instala el entorno de pruebas
│   └── probar.ps1            # Ejecuta las pruebas y guarda un log
├── gestor/                   # Código de la aplicación
│   ├── __init__.py           # Fábrica create_app(): configura y monta la aplicación
│   ├── config.py             # Configuración (clave secreta, ruta de la base de datos)
│   ├── constantes.py         # Prioridades, categorías, estados y órdenes permitidos
│   ├── db.py                 # Conexión a SQLite y función de búsqueda normalizar()
│   ├── schema.sql            # Definición de la tabla "tareas"
│   ├── repositorio.py        # Acceso a datos: todas las consultas SQL
│   ├── validacion.py         # Validación de los formularios
│   ├── rutas.py              # Rutas de Flask (capa web, sin SQL)
│   ├── datos_ejemplo.py      # Comando "flask cargar-ejemplos"
│   ├── templates/            # Plantillas HTML (Jinja2)
│   │   ├── base.html                # Estructura común y mensajes
│   │   ├── lista.html               # Listado con filtros, búsqueda y orden
│   │   ├── formulario.html          # Formulario para crear y editar
│   │   ├── confirmar_eliminar.html  # Confirmación de borrado
│   │   └── 404.html                 # Página "no encontrado"
│   └── static/css/estilos.css       # Estilos responsive
├── tests/                    # Pruebas automáticas (pytest)
│   ├── conftest.py           # Fixtures comunes y marcador de nivel según la carpeta
│   ├── unitarias/
│   │   ├── test_validacion.py       # Validación de formularios
│   │   ├── test_normalizar.py       # Texto de búsqueda sin tildes ni mayúsculas
│   │   ├── test_filtros.py          # Lectura de los filtros de la URL
│   │   └── test_formato_fecha.py    # Fecha en formato DD/MM/AAAA
│   ├── integracion/
│   │   ├── test_tareas.py           # Crear, editar, eliminar, cambiar estado, volver con filtros
│   │   ├── test_listado.py          # Filtros, búsqueda, orden y vencidas
│   │   ├── test_seguridad.py        # Inyección SQL y HTML, redirecciones externas
│   │   ├── test_esquema.py          # Restricciones CHECK de la base de datos
│   │   ├── test_persistencia.py     # Los datos siguen tras reiniciar
│   │   └── test_auxiliares.py       # Página 404 y datos de ejemplo
│   └── interfaz/
│       ├── conftest.py              # Arranca la aplicación en un puerto libre con BD temporal
│       ├── test_arranque.py         # El navegador abre la aplicación
│       ├── test_flujos.py           # Flujos completos de usuario
│       ├── test_validacion_navegador.py  # required y type="date"
│       └── test_movil.py            # Vista de 375 px de ancho
├── instance/                 # Se crea al arrancar; contiene tareas.db (no se versiona)
├── logs/                     # Logs de scripts\probar.ps1 (no se versiona)
└── htmlcov/                  # Informe de cobertura (no se versiona)
```

El código está organizado en capas. Las rutas (`rutas.py`) atienden las peticiones, el acceso a datos (`repositorio.py`) contiene todo el SQL, y la presentación está en `templates/` y `static/`.

## Limitaciones conocidas

- **Solo para uso local.** El servidor es el de desarrollo de Flask, en modo depuración, y solo acepta conexiones desde el propio equipo (`127.0.0.1`). No está preparado para publicarse en Internet: el modo depuración permite ejecutar código desde el navegador si se produce un error.
- **Sin protección CSRF.** Los formularios no llevan token CSRF. En teoría, una web maliciosa abierta en el mismo navegador podría enviar peticiones a la aplicación mientras está en marcha. El riesgo es bajo para una aplicación local de un solo usuario, y no se ha añadido para no incorporar más dependencias.
- **Fecha no válida que aparece vacía.** Si llega al servidor una fecha no válida (solo es posible manipulando el formulario, porque el selector de fecha del navegador no lo permite), se muestra el mensaje de error, pero el campo de fecha aparece vacío. El navegador no puede mostrar un valor no válido en un campo de tipo fecha. El resto de lo escrito sí se conserva.
- **Bases de datos creadas antes de la corrección de la fecha.** La restricción de `schema.sql` que rechaza fechas con formato no válido (por ejemplo `20261220` o `mañana`) se corrigió durante la actividad de pruebas. Solo se aplica a las bases de datos nuevas: la tabla se crea con `CREATE TABLE IF NOT EXISTS`, que no modifica una tabla ya existente. Una base de datos anterior conserva la restricción antigua, que acepta esas fechas. En el uso normal no llegan a guardarse, porque la validación del formulario las rechaza antes. Para aplicar la nueva restricción a una base de datos existente hay que borrar `instance\tareas.db` (se pierden sus tareas) y volver a arrancar la aplicación.
- **Un solo usuario.** No hay registro ni inicio de sesión: cualquiera con acceso al equipo puede ver y modificar las tareas.
- **Sin copias de seguridad.** Los datos están solo en `instance\tareas.db`, que no se guarda en Git. Para conservarlos hay que copiar ese archivo.
- **La búsqueda solo mira el título**, como indica el requisito RF-10. La descripción no se tiene en cuenta.
- **Clave secreta fija.** Por defecto, `SECRET_KEY` tiene un valor fijo de desarrollo. Se puede cambiar con la variable de entorno del mismo nombre.
