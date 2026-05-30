# -*- coding: utf-8 -*-

import datetime
import decimal
import pyodbc

from config import (
    DB_DRIVER,
    DB_SERVER,
    DB_NAME,
    DB_TRUSTED_CONNECTION,
    DB_TRUST_SERVER_CERTIFICATE,
    DB_ENCRYPT,
    DB_TIMEOUT
)


def get_connection():
    connection_string = (
        f"DRIVER={{{DB_DRIVER}}};"
        f"SERVER={DB_SERVER};"
        f"DATABASE={DB_NAME};"
        f"Trusted_Connection={DB_TRUSTED_CONNECTION};"
        f"Encrypt={DB_ENCRYPT};"
        f"TrustServerCertificate={DB_TRUST_SERVER_CERTIFICATE};"
        f"Connection Timeout={DB_TIMEOUT};"
    )

    return pyodbc.connect(connection_string, timeout=DB_TIMEOUT)


def serialize_value(value):
    if isinstance(value, (datetime.date, datetime.datetime)):
        return value.isoformat()

    if isinstance(value, decimal.Decimal):
        return float(value)

    return value


def test_connection():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT DB_NAME() AS BaseActual, @@SERVERNAME AS ServidorActual")
        row = cursor.fetchone()

        return {
            "base_actual": row.BaseActual,
            "servidor_actual": row.ServidorActual
        }


def execute_select(sql: str):
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute(sql)

        if cursor.description is None:
            return {
                "columns": [],
                "rows": [],
                "row_count": 0
            }

        columns = [column[0] for column in cursor.description]
        rows = []

        for row in cursor.fetchall():
            item = {}
            for index, column in enumerate(columns):
                item[column] = serialize_value(row[index])
            rows.append(item)

        return {
            "columns": columns,
            "rows": rows,
            "row_count": len(rows)
        }
