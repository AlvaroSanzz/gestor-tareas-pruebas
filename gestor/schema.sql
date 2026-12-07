-- Esquema de la base de datos del gestor de tareas (RNF-01).
--
-- Se ejecuta en cada arranque. "IF NOT EXISTS" hace que solo cree la tabla
-- la primera vez y que nunca borre los datos existentes.
--
-- Las restricciones CHECK repiten las reglas de validación de Python para
-- que la base de datos rechace datos incorrectos aunque llegaran por otra vía.
-- Los valores permitidos de prioridad y categoría deben coincidir con los de
-- gestor/constantes.py.

CREATE TABLE IF NOT EXISTS tareas (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,

    -- Título obligatorio y no formado solo por espacios (RF-01, RF-09)
    titulo          TEXT    NOT NULL CHECK (length(trim(titulo)) > 0),

    descripcion     TEXT,

    -- Fecha límite opcional en formato ISO AAAA-MM-DD.
    --   - Fecha inexistente (2026-02-30): date() la convierte en otra
    --     (2026-03-02), así que la comparación es falsa y se rechaza.
    --   - Texto que no es una fecha (20261220, "mañana"): date() devuelve
    --     NULL y la comparación también da NULL. Un CHECK solo rechaza
    --     cuando el resultado es falso (no NULL), por eso hace falta
    --     comprobar antes "date(...) IS NOT NULL".
    fecha_limite    TEXT    CHECK (fecha_limite IS NULL
                                   OR (date(fecha_limite) IS NOT NULL
                                       AND date(fecha_limite) = fecha_limite)),

    prioridad       TEXT    NOT NULL DEFAULT 'media'
                            CHECK (prioridad IN ('alta', 'media', 'baja')),

    categoria       TEXT    NOT NULL DEFAULT 'Otros'
                            CHECK (categoria IN ('Estudios', 'Trabajo',
                                                 'Personal', 'Otros')),

    -- SQLite no tiene tipo booleano: 0 = pendiente, 1 = completada (RF-05)
    completada      INTEGER NOT NULL DEFAULT 0 CHECK (completada IN (0, 1)),

    -- Fechas de registro (UTC), útiles para el orden por defecto
    creada_en       TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actualizada_en  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);
