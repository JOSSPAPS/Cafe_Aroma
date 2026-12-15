import os

import pymysql


# La API obtiene estos valores de las variables de entorno definidas en Docker Compose.
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "db"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "appuser"),
    "password": os.getenv("DB_PASSWORD", "apppass"),
    "database": os.getenv("DB_NAME", "cafeteria"),
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": False,
}


def get_connection() -> pymysql.connections.Connection:
    """Abre y devuelve una conexión con la base de datos MySQL."""
    return pymysql.connect(**DB_CONFIG)
