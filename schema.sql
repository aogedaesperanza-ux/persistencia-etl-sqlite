-- =============================================================================
-- DDL: Capa de Persistencia Analítica (SQLite)
-- Tabla: usuarios_ecommerce
-- Objetivo: Almacenar datos limpios de usuarios y pedidos evitando duplicados
-- =============================================================================

CREATE TABLE IF NOT EXISTS usuarios_ecommerce (
    passenger_id INTEGER PRIMARY KEY,
    survived     INTEGER NOT NULL,
    pclass       INTEGER NOT NULL,
    sex          TEXT    NOT NULL,
    age          REAL    NOT NULL,
    fare         REAL    NOT NULL,
    embarked     TEXT    NOT NULL,
    fare_segment TEXT    NOT NULL
);
