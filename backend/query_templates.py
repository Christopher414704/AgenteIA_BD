# -*- coding: utf-8 -*-

import re
import unicodedata


def normalize_text(text: str) -> str:
    text = (text or "").lower().strip()
    text = unicodedata.normalize("NFD", text)
    text = "".join(char for char in text if unicodedata.category(char) != "Mn")
    return text


def extract_placa(question: str) -> str | None:
    match = re.search(r"\b([A-Z]{1,3}-?\d{3}[A-Z]{2,4})\b", question.upper())
    if not match:
        return None
    return match.group(1).replace("-", "")


def extract_nit(question: str) -> str | None:
    match = re.search(r"\b\d{5,10}-?\d\b", question)
    if not match:
        return None
    return match.group(0)


def extract_sucursal(question: str) -> str | None:
    text = normalize_text(question)

    if "escuintla" in text:
        return "Escuintla"
    if "guatemala" in text:
        return "Guatemala"
    if "jalapa" in text:
        return "Jalapa"

    return None


def template_telefono_cliente(question: str) -> str | None:
    text = normalize_text(question)

    if "telefono" not in text and "celular" not in text:
        return None

    if "nit" not in text:
        return None

    nit = extract_nit(question)
    if not nit:
        return None

    return f"""
SELECT TOP 10
    C.CodigoCliente,
    SN.NIT,
    CONCAT(SN.PrimerNombre, ' ', SN.SegundoNombre, ' ', SN.PrimerApellido, ' ', SN.SegundoApellido) AS NombreCompleto,
    SNT.Numero AS Telefono
FROM Cliente C
INNER JOIN SocioNegocio SN
    ON C.CodigoSocio = SN.CodigoSocio
INNER JOIN SocioNegocioTelefono SNT
    ON SN.CodigoSocio = SNT.CodigoSocio
WHERE SN.NIT = '{nit}'
""".strip()


def template_historial_vehiculo(question: str) -> str | None:
    text = normalize_text(question)

    if "placa" not in text:
        return None

    if not any(word in text for word in ["historial", "servicio", "servicios", "orden", "ordenes"]):
        return None

    placa = extract_placa(question)
    if not placa:
        return None

    return f"""
SELECT TOP 100
    A.Placa,
    A.Color,
    A.Modelo,
    OT.NumeroOrden,
    OT.FechaOrden,
    OT.Estado,
    C.NumeroCita,
    C.FechaCita,
    C.Observaciones,
    MO.Descripcion AS Servicio,
    DMO.Unidades AS UnidadesManoObra,
    MO.Precio AS PrecioManoObra,
    M.Descripcion AS Material,
    DM.Unidades AS UnidadesMaterial,
    DM.PrecioVenta AS PrecioMaterial
FROM Automovil A
INNER JOIN Cita C
    ON A.CodigoAutomovil = C.CodigoAutomovil
INNER JOIN OrdeDeTrabajo OT
    ON C.NumeroCita = OT.NumeroCita
LEFT JOIN DetalleManoDeObra DMO
    ON OT.NumeroOrden = DMO.NumeroOrden
LEFT JOIN ManoObra MO
    ON DMO.CodigoManoObra = MO.CodigoManoObra
LEFT JOIN DetalleMaterial DM
    ON DMO.NumeroOrden = DM.NumeroOrden
   AND DMO.NumeroManoDeObra = DM.NumeroManoDeObra
LEFT JOIN Material M
    ON DM.CodigoMaterial = M.CodigoMaterial
WHERE REPLACE(A.Placa, '-', '') = '{placa}'
ORDER BY OT.FechaOrden DESC
""".strip()


def template_total_ventas_sucursal_ultimo_trimestre(question: str) -> str | None:
    text = normalize_text(question)

    habla_de_ventas = any(word in text for word in [
        "venta", "ventas", "factura", "facturas", "facturacion", "total", "iva"
    ])

    habla_de_sucursal = "sucursal" in text

    habla_de_trimestre = any(word in text for word in [
        "trimestre", "ultimo trimestre", "ultimos 3 meses", "ultimos tres meses"
    ])

    if not habla_de_ventas or not habla_de_sucursal or not habla_de_trimestre:
        return None

    sucursal = extract_sucursal(question)
    if not sucursal:
        return None

    return f"""
WITH FacturasSucursal AS (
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
    INNER JOIN DetalleManoDeObra DMO
        ON DMO.CodigoTipoDocumentoFiscal = DF.CodigoTipoDocumentoFiscal
       AND DMO.Serie = DF.Serie
       AND DMO.Numero = DF.Numero
    INNER JOIN OrdeDeTrabajo OT
        ON DMO.NumeroOrden = OT.NumeroOrden
    INNER JOIN Cita C
        ON OT.NumeroCita = C.NumeroCita
    INNER JOIN Sucursal S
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
            S.NombreSucursal LIKE '%{sucursal}%'
            OR MUN.Descripcion LIKE '%{sucursal}%'
            OR DEP.Descripcion LIKE '%{sucursal}%'
        )
        AND DF.FechaEmision >= DATEADD(MONTH, -3, CAST(GETDATE() AS date))
        AND DF.FechaEmision < DATEADD(DAY, 1, CAST(GETDATE() AS date))
        AND DF.Estado = 'A'
)
SELECT
    '{sucursal}' AS SucursalConsultada,
    MIN(FechaEmision) AS FechaInicialEncontrada,
    MAX(FechaEmision) AS FechaFinalEncontrada,
    COUNT(*) AS TotalFacturas,
    ISNULL(SUM(ValorTotal), 0) AS TotalVentasIVAIncluido,
    ISNULL(SUM(IVA), 0) AS TotalIVA
FROM FacturasSucursal
""".strip()


def template_ultimas_ventas_sucursal(question: str) -> str | None:
    text = normalize_text(question)

    habla_de_ventas = any(word in text for word in [
        "venta", "ventas", "factura", "facturas"
    ])

    habla_de_ultimas = any(word in text for word in [
        "ultimas", "ultimos", "recientes", "mas recientes"
    ])

    habla_de_sucursal = "sucursal" in text

    if not habla_de_ventas or not habla_de_ultimas or not habla_de_sucursal:
        return None

    sucursal = extract_sucursal(question)
    if not sucursal:
        return None

    return f"""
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
    INNER JOIN DetalleManoDeObra DMO
        ON DMO.CodigoTipoDocumentoFiscal = DF.CodigoTipoDocumentoFiscal
       AND DMO.Serie = DF.Serie
       AND DMO.Numero = DF.Numero
    INNER JOIN OrdeDeTrabajo OT
        ON DMO.NumeroOrden = OT.NumeroOrden
    INNER JOIN Cita C
        ON OT.NumeroCita = C.NumeroCita
    INNER JOIN Sucursal S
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
            S.NombreSucursal LIKE '%{sucursal}%'
            OR MUN.Descripcion LIKE '%{sucursal}%'
            OR DEP.Descripcion LIKE '%{sucursal}%'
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
""".strip()


def get_template_sql(question: str) -> str | None:
    templates = [
        template_total_ventas_sucursal_ultimo_trimestre,
        template_ultimas_ventas_sucursal,
        template_historial_vehiculo,
        template_telefono_cliente
    ]

    for template in templates:
        sql = template(question)
        if sql:
            return sql

    return None
