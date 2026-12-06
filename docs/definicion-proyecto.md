# Definición del proyecto: gestor de tareas

## 1. Descripción del proyecto

Se desarrolla una aplicación web para gestionar tareas personales. Permite registrar tareas pendientes, organizarlas por prioridad y categoría y seguir su estado hasta completarlas. Está pensada para un único usuario que la ejecuta en su propio equipo, y los datos se guardan en una base de datos local, así que no se pierden al cerrar la aplicación.

Para el proyecto se elige un alcance reducido: funcionalidad completa pero sin módulos accesorios. El objetivo de la actividad está en el proceso de desarrollo guiado por un asistente de IA, y no tanto en la complejidad de la aplicación.

## 2. Requisitos funcionales

| ID | Requisito |
|---|---|
| RF-01 | Crear una tarea con título (obligatorio), descripción, fecha límite, prioridad (alta, media, baja) y categoría (Estudios, Trabajo, Personal, Otros). |
| RF-02 | Mostrar el listado de todas las tareas con sus datos principales. |
| RF-03 | Editar cualquier campo de una tarea existente. |
| RF-04 | Eliminar una tarea, con confirmación previa. |
| RF-05 | Marcar una tarea como completada y devolverla a pendiente. |
| RF-06 | Filtrar el listado por estado (pendiente o completada) y por prioridad. |
| RF-07 | Ordenar el listado por fecha límite. |
| RF-08 | Señalar visualmente las tareas pendientes cuya fecha límite ya ha pasado. |
| RF-09 | Validar los formularios: título no vacío y fecha con formato correcto, con un mensaje de error cuando no se cumple. |
| RF-10 | Buscar tareas por texto contenido en el título. |

## 3. Requisitos no funcionales

| ID | Requisito |
|---|---|
| RNF-01 | Persistencia en SQLite, en un único archivo dentro del proyecto. |
| RNF-02 | Backend en Python con Flask y vistas con plantillas HTML (Jinja2) y CSS. |
| RNF-03 | Ejecución en local con un solo comando, después de instalar las dependencias de `requirements.txt`. |
| RNF-04 | Interfaz sencilla y legible, adaptada a pantallas de escritorio y móvil. |
| RNF-05 | Código organizado en módulos (rutas, acceso a datos, plantillas) y con comentarios. |
| RNF-06 | Instrucciones de instalación y ejecución en un `README.md`. |

## 4. Fuera del alcance

- Registro de usuarios, inicio de sesión y gestión de varios usuarios.
- Despliegue en un servidor público.
- Notificaciones, recordatorios y sincronización con calendarios.
- API REST independiente o frontend separado con un framework de JavaScript.

## 5. Herramientas

Todo el código se genera con Claude Code, el asistente de programación de Anthropic, desde Visual Studio Code. Las peticiones se hacen en lenguaje natural y no se escribe código a mano: cualquier corrección o mejora se pide al asistente. Se guardan las conversaciones más relevantes para documentar el proceso.
