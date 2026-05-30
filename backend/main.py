# -*- coding: utf-8 -*-

from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ai_service import generate_sql
from sql_validator import validate_select_only, clean_sql
from db_service import test_connection, execute_select
from query_templates import get_template_sql
from voice_service import transcribe_audio_bytes
from intent_guard import validate_user_intent

app = FastAPI(
    title="DonaldIA API",
    description="API segura para convertir lenguaje natural a SQL usando IA local",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QuestionRequest(BaseModel):
    question: str
    execute: bool = True


@app.get("/")
def home():
    return {
        "message": "DonaldIA API funcionando",
        "status": "ok",
        "security": "read-only"
    }


@app.get("/health")
def health():
    return {
        "api": "ok",
        "ollama_model": "qwen2.5-coder:7b",
        "database_context": "DonaldV2ExamenParcial",
        "security": "Solo SELECT permitido",
        "voice": "Whisper local"
    }


@app.get("/test-db")
def test_db():
    try:
        result = test_connection()
        return {
            "database": "ok",
            **result
        }
    except Exception as ex:
        return {
            "database": "error",
            "message": str(ex)
        }


@app.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    try:
        audio_bytes = await file.read()
        text = transcribe_audio_bytes(audio_bytes, file.filename or "audio.webm")

        return {
            "ok": True,
            "filename": file.filename,
            "text": text
        }

    except Exception as ex:
        return {
            "ok": False,
            "filename": file.filename,
            "text": "",
            "error": str(ex)
        }


@app.post("/ask")
def ask(request: QuestionRequest):
    source = "intent_guard"

    try:
        intent_allowed, intent_message = validate_user_intent(request.question)

        if not intent_allowed:
            return {
                "question": request.question,
                "generated_sql": "NO_SE_PUEDE_GENERAR_SQL",
                "sql_source": "intent_guard",
                "is_safe": False,
                "validation_message": intent_message,
                "executed": False,
                "columns": [],
                "rows": [],
                "row_count": 0,
                "error": "Solicitud bloqueada por seguridad antes de consultar la IA o SQL Server."
            }

        template_sql = get_template_sql(request.question)

        if template_sql:
            raw_sql = template_sql
            source = "template"
        else:
            raw_sql = generate_sql(request.question)
            source = "ai"

        cleaned_sql = clean_sql(raw_sql)
        is_safe, validation_message = validate_select_only(cleaned_sql)

        response = {
            "question": request.question,
            "generated_sql": cleaned_sql,
            "sql_source": source,
            "is_safe": is_safe,
            "validation_message": validation_message,
            "executed": False,
            "columns": [],
            "rows": [],
            "row_count": 0,
            "error": None
        }

        if not is_safe:
            response["error"] = "La consulta fue bloqueada por el validador de seguridad."
            return response

        if not request.execute:
            return response

        result = execute_select(cleaned_sql)
        response["executed"] = True
        response["columns"] = result["columns"]
        response["rows"] = result["rows"]
        response["row_count"] = result["row_count"]

        return response

    except Exception as ex:
        return {
            "question": request.question,
            "generated_sql": "",
            "sql_source": source,
            "is_safe": False,
            "validation_message": "No se pudo procesar la consulta.",
            "executed": False,
            "columns": [],
            "rows": [],
            "row_count": 0,
            "error": str(ex)
        }
