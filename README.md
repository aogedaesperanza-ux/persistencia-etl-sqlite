# Pre-entrega: Persistencia e Integración de Scripts ETL

## Descripción del Proyecto
Flujo automatizado de **Extracción, Transformación y Carga (ETL)** en Python que ingesta un dataset público remoto, aplica reglas de limpieza y enriquecimiento con **Pandas**, y persiste el resultado en una base de datos analítica local **SQLite**.

## Estructura del Repositorio
```text
├── schema.sql            # Definición DDL de la tabla de destino
├── etl_persistencia.py   # Script principal de automatización ETL
├── requirements.txt      # Dependencias del proyecto
├── .gitignore            # Exclusión de bases .db locales y caché
└── README.md             # Documentación técnica y guía de ejecución
