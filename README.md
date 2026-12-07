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

## Ejecutar las pruebas

Con el entorno virtual activado:

```powershell
pytest
```

Para ver el nombre de cada prueba, usa `pytest -v`. Las pruebas usan una base de datos temporal y nunca modifican `instance\tareas.db`. Cubren:
- la validación de formularios;
- crear, editar, eliminar y cambiar el estado de tareas;
- los filtros y el orden;
- la búsqueda con tildes, ñ y mayúsculas;
- la regla de tareas vencidas.

## Estructura del proyecto

```
gestor-tareas/
├── app.py                    # Punto de entrada: python app.py
├── requirements.txt          # Dependencias (Flask y pytest)
├── pytest.ini                # Configuración de las pruebas
├── README.md                 # Este documento
├── docs/
│   ├── definicion-proyecto.md       # Requisitos del proyecto
│   └── verificacion-requisitos.md   # Dónde y cómo se cumple cada requisito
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
│   ├── conftest.py           # Aplicación de prueba con base de datos temporal
│   ├── test_validacion.py    # Validación de formularios
│   ├── test_tareas.py        # Crear, editar, eliminar y cambiar estado
│   └── test_listado.py       # Filtros, búsqueda, orden y vencidas
└── instance/                 # Se crea al arrancar; contiene tareas.db (no se versiona)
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
