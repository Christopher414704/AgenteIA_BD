# -*- coding: utf-8 -*-

import re
import unicodedata


def normalize_text(text: str) -> str:
    text = (text or "").lower().strip()
    text = unicodedata.normalize("NFD", text)
    text = "".join(char for char in text if unicodedata.category(char) != "Mn")
    text = re.sub(r"\s+", " ", text)
    return text


BLOCK_PATTERNS = [
    r"\b(crea|crear|cree|creame)\b",
    r"\b(inserta|insertar|ingresa|ingresar)\b",
    r"\b(registra|registrar|agrega|agregar|anade|anadir|añade|añadir)\b",
    r"\b(actualiza|actualizar|modifica|modificar|cambia|cambiar|edita|editar)\b",
    r"\b(elimina|eliminar|borra|borrar|quita|quitar)\b",
    r"\b(drop|delete|update|insert|alter|truncate|merge|create|exec|execute)\b",
    r";"
]


def validate_user_intent(question: str) -> tuple[bool, str]:
    text = normalize_text(question)

    for pattern in BLOCK_PATTERNS:
        if re.search(pattern, text, flags=re.IGNORECASE):
            return (
                False,
                "Solicitud bloqueada antes de generar SQL: el usuario intenta crear, modificar, eliminar o ejecutar una acción no permitida. El sistema es solo de lectura."
            )

    return True, "Intención permitida: consulta de solo lectura."
