# Plan de pruebas: gestor de tareas

## 1. Punto de partida

La aplicación se desarrolló en una actividad anterior y ya incluye 52 pruebas con pytest, escritas para comprobar que se cumplían los requisitos. Casi todas recorren la aplicación a través del cliente de pruebas de Flask, con una base de datos temporal, y están repartidas en tres archivos sin separar por niveles.

Estas pruebas tienen tres carencias que justifican la actividad:

- No distinguen entre pruebas unitarias y de integración, así que no se puede ejecutar cada nivel por separado.
- No prueban nada en un navegador real. Quedan fuera la validación del propio navegador (`required`, `type="date"`), los flujos completos que sigue un usuario y el diseño en móvil.
- No se ha medido qué parte del código cubren ni existe un entorno reproducible (dependencias de desarrollo, scripts, informes) para ejecutarlas.

El objetivo es convertir esas pruebas en un entorno de pruebas completo, organizado por niveles, con pruebas de interfaz y con medición de cobertura.

## 2. Funcionalidades priorizadas por riesgo

El riesgo de cada funcionalidad combina el impacto de un fallo (pérdida o corrupción de datos, información errónea, molestia visual) y la probabilidad de que falle (complejidad de la lógica, casos límite, dependencia del navegador).

| Prioridad | Funcionalidad | Requisitos | Por qué |
|---|---|---|---|
| Alta | Validación de datos | RF-09 | Un fallo deja entrar datos no válidos en la base de datos. Tiene casos límite (fechas inexistentes, formatos que Python acepta y SQLite no, títulos solo con espacios). |
| Alta | Crear, editar y eliminar tareas | RF-01, RF-03, RF-04 | Un fallo provoca pérdida o corrupción de datos. El borrado debe pasar siempre por la confirmación. |
| Alta | Regla de tareas vencidas | RF-08 | Depende de la fecha actual y tiene un caso límite claro (la tarea que vence hoy). Un fallo da información errónea al usuario. |
| Alta | Búsqueda | RF-10 | Lógica propia de normalización de mayúsculas, tildes y ñ, con varios casos que pueden fallar sin que se note. |
| Alta | Seguridad básica | — | Inyección SQL en filtros y orden, redirección a sitios externos e inyección de HTML. Un fallo sería explotable. |
| Media | Filtros y orden combinados | RF-06, RF-07 | Lógica sencilla, pero con combinaciones y tareas sin fecha al final del orden. |
| Media | Cambio de estado | RF-05 | Lógica sencilla. Debe funcionar en los dos sentidos y no aceptar peticiones GET. |
| Media | Conservación de filtros tras una acción | — | Un fallo es molesto pero no pierde datos. |
| Media | Persistencia | RNF-01 | Las tareas deben seguir ahí tras reiniciar la aplicación. |
| Baja | Diseño adaptado a móvil | RNF-04 | Impacto visual. Se comprueba solo que no hay desplazamiento horizontal y que los elementos principales se ven. |
| Baja | Página 404 y comando de datos de ejemplo | — | Funcionalidad auxiliar. |

## 3. Niveles de prueba

| Nivel | Qué prueba | Herramienta |
|---|---|---|
| Unitarias | Funciones aisladas, sin servidor ni rutas: validación, normalización del texto de búsqueda y funciones auxiliares de filtros. | pytest |
| Integración | Rutas de Flask junto con la base de datos SQLite temporal: operaciones sobre tareas, filtros, búsqueda, orden, vencidas, errores 404 y seguridad. | pytest y cliente de pruebas de Flask |
| Interfaz (extremo a extremo) | La aplicación arrancada de verdad y usada desde un navegador: flujos completos de usuario, validación del navegador, búsqueda y filtros desde la barra, tareas vencidas visibles y vista móvil. | pytest y Playwright (Chromium) |

Las pruebas de interfaz serán pocas y centradas en los flujos de prioridad alta. Son más lentas y más frágiles que las demás, así que no repiten lo que ya comprueban las de integración.

## 4. Entorno de pruebas

- Dependencias de desarrollo separadas de las de la aplicación (`requirements-dev.txt`).
- Marcadores de pytest para ejecutar cada nivel por separado.
- Base de datos temporal en todas las pruebas: nunca se toca la base de datos real.
- Para las pruebas de interfaz, la aplicación se arranca automáticamente en un puerto libre con su propia base de datos temporal.
- Medición de cobertura de líneas y ramas, con informe en HTML.
- Scripts de PowerShell para instalar el entorno y ejecutar las pruebas.
- Instrucciones en el `README.md`.

## 5. Criterios de finalización

- Todas las pruebas pasan, en los tres niveles.
- Cobertura de líneas y ramas igual o superior a la de partida.
- Cada funcionalidad de prioridad alta tiene pruebas de integración, y las que dependen del navegador tienen también al menos una prueba de interfaz.
- El entorno se instala y las pruebas se ejecutan desde cero siguiendo solo el README.

## 6. Fuera del alcance

- Pruebas de rendimiento y de carga.
- Pruebas en varios navegadores: solo se usa Chromium.
- Pruebas de accesibilidad automatizadas.
- Herramientas de pruebas de mutación. Se hará solo una comprobación manual, con algunos fallos introducidos a propósito.
