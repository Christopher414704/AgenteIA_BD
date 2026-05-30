# -*- coding: utf-8 -*-

import re


FORBIDDEN_KEYWORDS = [
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "CREATE",
    "TRUNCATE",
    "MERGE",
    "EXEC",
    "EXECUTE",
    "GRANT",
    "REVOKE",
    "DENY",
    "BACKUP",
    "RESTORE",
    "SHUTDOWN",
    "KILL",
    "DBCC",
    "USE",
    "DECLARE",
    "SET",
    "BEGIN",
    "COMMIT",
    "ROLLBACK",
    "WAITFOR",
    "OPENROWSET",
    "OPENDATASOURCE",
    "BULK",
    "XP_CMDSHELL",
    "INTO"
]


FORBIDDEN_PATTERNS = [
    r"--",
    r"/\*",
    r"\*/",
    r"\bsp_",
    r"\bxp_",
    r"\bINFORMATION_SCHEMA\b",
    r"\bsys\.",
    r"\bmaster\.",
    r"\bmsdb\.",
    r"\btempdb\."
]


ALLOWED_STARTS = [
    "SELECT",
    "WITH"
]


def clean_sql(sql: str) -> str:
    if not sql:
        return ""

    sql = sql.strip()

    if "```sql" in sql:
        sql = sql.split("```sql", 1)[1].split("```", 1)[0].strip()
    elif "```" in sql:
        sql = sql.split("```", 1)[1].split("```", 1)[0].strip()

    if sql.upper().startswith("SQL"):
        sql = sql[3:].strip()

    if sql.endswith(";"):
        sql = sql[:-1].strip()

    return sql


def contains_multiple_statements(sql: str) -> bool:
    sql = sql.strip()

    if sql.endswith(";"):
        sql = sql[:-1]

    return ";" in sql


def starts_with_allowed_keyword(sql: str) -> bool:
    upper_sql = sql.upper().strip()
    return any(upper_sql.startswith(start) for start in ALLOWED_STARTS)


def has_forbidden_keyword(sql: str):
    upper_sql = sql.upper()

    for keyword in FORBIDDEN_KEYWORDS:
        pattern = r"\b" + re.escape(keyword) + r"\b"
        if re.search(pattern, upper_sql):
            return keyword

    return None


def has_forbidden_pattern(sql: str):
    for pattern in FORBIDDEN_PATTERNS:
        if re.search(pattern, sql, flags=re.IGNORECASE):
            return pattern

    return None


def validate_select_only(sql: str) -> tuple[bool, str]:
    original_sql = sql or ""
    cleaned_sql = clean_sql(original_sql)

    if not cleaned_sql:
        return False, "La IA no genero ninguna consulta."

    upper_sql = cleaned_sql.upper().strip()

    if upper_sql == "NO_SE_PUEDE_GENERAR_SQL":
        return False, "La IA indico que no puede generar una consulta segura."

    if not starts_with_allowed_keyword(cleaned_sql):
        return False, "Bloqueado: solo se permiten consultas SELECT."

    if contains_multiple_statements(original_sql):
        return False, "Bloqueado: no se permiten multiples sentencias SQL."

    forbidden_keyword = has_forbidden_keyword(cleaned_sql)
    if forbidden_keyword:
        return False, f"Bloqueado: palabra no permitida detectada ({forbidden_keyword})."

    forbidden_pattern = has_forbidden_pattern(cleaned_sql)
    if forbidden_pattern:
        return False, "Bloqueado: patron peligroso detectado."

    return True, "Consulta segura. Solo lectura permitida."
