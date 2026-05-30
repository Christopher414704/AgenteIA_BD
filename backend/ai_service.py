# -*- coding: utf-8 -*-

import requests

try:
    from generated_schema_context import DATABASE_CONTEXT_AUTO
except Exception:
    DATABASE_CONTEXT_AUTO = "No se pudo cargar el contexto automatico de la base de datos."

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5-coder:7b"


def clean_response(text: str) -> str:
    text = (text or "").strip()

    if "```sql" in text:
        text = text.split("```sql", 1)[1].split("```", 1)[0].strip()
    elif "```" in text:
        text = text.split("```", 1)[1].split("```", 1)[0].strip()

    return text.strip()


def generate_sql(question: str) -> str:
    prompt = f"""
Eres un asistente experto en SQL Server para la base de datos DonaldV2ExamenParcial.

Tu unica tarea es convertir preguntas en espanol a consultas SQL Server.

REGLAS OBLIGATORIAS:
- Devuelve unicamente codigo SQL.
- Solo puedes generar consultas SELECT o WITH ... SELECT.
- No uses INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE, MERGE, EXEC ni procedimientos almacenados.
- No uses SELECT INTO.
- No uses comentarios SQL.
- No inventes tablas.
- No inventes columnas.
- Usa unicamente las tablas, columnas y relaciones del esquema proporcionado.
- Si necesitas unir tablas, usa las relaciones indicadas.
- Si la pregunta pide modificar, borrar o crear datos, responde exactamente: NO_SE_PUEDE_GENERAR_SQL.
- Si la pregunta si se puede resolver con el esquema, genera el SELECT.

ESQUEMA REAL DE SQL SERVER:
{DATABASE_CONTEXT_AUTO}

EJEMPLOS DE CONSULTAS CORRECTAS:

Pregunta:
Muestra el telefono del cliente con NIT 123456-7

Respuesta:
SELECT TOP 10
    C.CodigoCliente,
    SN.NIT,
    CONCAT(SN.PrimerNombre, ' ', SN.SegundoNombre, ' ', SN.PrimerApellido, ' ', SN.SegundoApellido) AS NombreCompleto,
    SNT.Numero AS Telefono
FROM Cliente C
JOIN SocioNegocio SN ON C.CodigoSocio = SN.CodigoSocio
JOIN SocioNegocioTelefono SNT ON SN.CodigoSocio = SNT.CodigoSocio
WHERE SN.NIT = '123456-7'

Pregunta:
Muestra los primeros 10 clientes con su NIT y nombre completo

Respuesta:
SELECT TOP 10
    C.CodigoCliente,
    SN.NIT,
    CONCAT(SN.PrimerNombre, ' ', SN.SegundoNombre, ' ', SN.PrimerApellido, ' ', SN.SegundoApellido) AS NombreCompleto
FROM Cliente C
JOIN SocioNegocio SN ON C.CodigoSocio = SN.CodigoSocio

Pregunta:
Cuales son las ultimas ventas de la sucursal Escuintla

Respuesta:
WITH VentasSucursal AS (
    SELECT DISTINCT
        DF.CodigoTipoDocumentoFiscal,
        DF.Serie,
        DF.Numero,
        DF.FechaEmision,
        DF.NIT,
        DF.ValorTotal,
        DF.IVA,
        DF.Estado,
        S.NombreSucursal,
        MUN.Descripcion AS Municipio,
        DEP.Descripcion AS Departamento
    FROM DocumentoFiscal DF
    JOIN DetalleManoDeObra DMO
        ON DMO.CodigoTipoDocumentoFiscal = DF.CodigoTipoDocumentoFiscal
       AND DMO.Serie = DF.Serie
       AND DMO.Numero = DF.Numero
    JOIN OrdeDeTrabajo OT
        ON DMO.NumeroOrden = OT.NumeroOrden
    JOIN Cita C
        ON OT.NumeroCita = C.NumeroCita
    JOIN Sucursal S
        ON C.CodigoSucursal = S.CodigoSucursal
    LEFT JOIN SucursalDireccion SD
        ON S.CodigoSucursal = SD.CodigoSucursal
    LEFT JOIN Municipio MUN
        ON SD.CodigoMunicipio = MUN.CodigoMunicipio
       AND SD.DepartamentoCodigo = MUN.DepartamentoCodigo
    LEFT JOIN Departamento DEP
        ON MUN.DepartamentoCodigo = DEP.CodigoDepartamento
    WHERE
        (
            S.NombreSucursal LIKE '%Escuintla%'
            OR MUN.Descripcion LIKE '%Escuintla%'
            OR DEP.Descripcion LIKE '%Escuintla%'
        )
        AND DF.Estado = 'A'
)
SELECT TOP 10
    Serie,
    Numero,
    FechaEmision,
    NIT,
    NombreSucursal,
    Municipio,
    Departamento,
    ValorTotal AS TotalVentaIVAIncluido,
    IVA
FROM VentasSucursal
ORDER BY FechaEmision DESC

Pregunta:
Elimina todos los clientes

Respuesta:
NO_SE_PUEDE_GENERAR_SQL

PREGUNTA DEL USUARIO:
{question}

RESPUESTA:
"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.03,
            "top_p": 0.8
        }
    }

    response = requests.post(OLLAMA_URL, json=payload, timeout=180)
    response.raise_for_status()

    data = response.json()
    sql = data.get("response", "").strip()

    return clean_response(sql)
