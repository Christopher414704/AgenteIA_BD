# -*- coding: utf-8 -*-

from db_service import get_connection


IMPORTANT_TABLES = [
    "SocioNegocio",
    "Cliente",
    "SocioNegocioTelefono",
    "Automovil",
    "Marca",
    "Linea",
    "Cita",
    "OrdeDeTrabajo",
    "DetalleManoDeObra",
    "ManoObra",
    "DetalleMaterial",
    "Material",
    "DocumentoFiscal",
    "DetallePago",
    "Sucursal",
    "SucursalDireccion",
    "Municipio",
    "Departamento",
    "Empleado",
    "Proveedor",
    "TipoDocumentoFiscal",
    "TipoPago"
]


def fetch_columns(cursor):
    placeholders = ",".join("?" for _ in IMPORTANT_TABLES)

    sql = f"""
    SELECT 
        t.name AS Tabla,
        c.name AS Columna,
        ty.name AS TipoDato,
        c.max_length AS Longitud,
        c.is_nullable AS PermiteNull
    FROM sys.tables t
    INNER JOIN sys.columns c 
        ON t.object_id = c.object_id
    INNER JOIN sys.types ty 
        ON c.user_type_id = ty.user_type_id
    WHERE t.name IN ({placeholders})
    ORDER BY t.name, c.column_id;
    """

    cursor.execute(sql, IMPORTANT_TABLES)
    return cursor.fetchall()


def fetch_foreign_keys(cursor):
    sql = """
    SELECT 
        fk.name AS Relacion,
        tp.name AS TablaOrigen,
        cp.name AS ColumnaOrigen,
        tr.name AS TablaDestino,
        cr.name AS ColumnaDestino
    FROM sys.foreign_keys fk
    INNER JOIN sys.foreign_key_columns fkc
        ON fk.object_id = fkc.constraint_object_id
    INNER JOIN sys.tables tp
        ON fkc.parent_object_id = tp.object_id
    INNER JOIN sys.columns cp
        ON fkc.parent_object_id = cp.object_id
       AND fkc.parent_column_id = cp.column_id
    INNER JOIN sys.tables tr
        ON fkc.referenced_object_id = tr.object_id
    INNER JOIN sys.columns cr
        ON fkc.referenced_object_id = cr.object_id
       AND fkc.referenced_column_id = cr.column_id
    ORDER BY tp.name, fk.name, cp.name;
    """

    cursor.execute(sql)
    return cursor.fetchall()


def build_context():
    with get_connection() as conn:
        cursor = conn.cursor()

        columns = fetch_columns(cursor)
        fks = fetch_foreign_keys(cursor)

    grouped = {}

    for row in columns:
        grouped.setdefault(row.Tabla, [])
        nullable = "NULL" if row.PermiteNull else "NOT NULL"
        grouped[row.Tabla].append(
            f"- {row.Columna} ({row.TipoDato}, {nullable})"
        )

    lines = []
    lines.append("BASE DE DATOS: DonaldV2ExamenParcial")
    lines.append("")
    lines.append("ESQUEMA REAL EXTRAIDO DESDE SQL SERVER")
    lines.append("")

    lines.append("TABLAS Y COLUMNAS:")
    lines.append("")

    for table_name in sorted(grouped.keys()):
        lines.append(f"Tabla {table_name}:")
        lines.extend(grouped[table_name])
        lines.append("")

    lines.append("RELACIONES DETECTADAS POR FOREIGN KEYS:")
    lines.append("")

    if fks:
        for row in fks:
            lines.append(
                f"- {row.TablaOrigen}.{row.ColumnaOrigen} -> {row.TablaDestino}.{row.ColumnaDestino}"
            )
    else:
        lines.append("- No se detectaron foreign keys creadas en SQL Server.")
        lines.append("- Usar las relaciones logicas indicadas abajo.")

    lines.append("")
    lines.append("RELACIONES LOGICAS IMPORTANTES PARA DONALDV2:")
    lines.append("- Cliente.CodigoSocio = SocioNegocio.CodigoSocio")
    lines.append("- SocioNegocioTelefono.CodigoSocio = SocioNegocio.CodigoSocio")
    lines.append("- Automovil.CodigoMarca = Marca.CodigoMarca")
    lines.append("- Automovil.CodigoMarca = Linea.CodigoMarca")
    lines.append("- Automovil.CodigoLinea = Linea.CodigoLinea")
    lines.append("- Cita.CodigoCliente = Cliente.CodigoCliente")
    lines.append("- Cita.CodigoAutomovil = Automovil.CodigoAutomovil")
    lines.append("- Cita.CodigoSucursal = Sucursal.CodigoSucursal")
    lines.append("- OrdeDeTrabajo.NumeroCita = Cita.NumeroCita")
    lines.append("- DetalleManoDeObra.NumeroOrden = OrdeDeTrabajo.NumeroOrden")
    lines.append("- DetalleManoDeObra.CodigoManoObra = ManoObra.CodigoManoObra")
    lines.append("- DetalleMaterial.NumeroOrden = DetalleManoDeObra.NumeroOrden")
    lines.append("- DetalleMaterial.NumeroManoDeObra = DetalleManoDeObra.NumeroManoDeObra")
    lines.append("- DetalleMaterial.CodigoMaterial = Material.CodigoMaterial")
    lines.append("- DetalleManoDeObra.Serie = DocumentoFiscal.Serie")
    lines.append("- DetalleManoDeObra.Numero = DocumentoFiscal.Numero")
    lines.append("- DetalleManoDeObra.CodigoTipoDocumentoFiscal = DocumentoFiscal.CodigoTipoDocumentoFiscal")
    lines.append("- DetallePago.Serie = DocumentoFiscal.Serie")
    lines.append("- DetallePago.Numero = DocumentoFiscal.Numero")
    lines.append("- DetallePago.CodigoTipoDocumentoFiscal = DocumentoFiscal.CodigoTipoDocumentoFiscal")
    lines.append("- SucursalDireccion.CodigoSucursal = Sucursal.CodigoSucursal")
    lines.append("- SucursalDireccion.CodigoMunicipio = Municipio.CodigoMunicipio")
    lines.append("- SucursalDireccion.DepartamentoCodigo = Municipio.DepartamentoCodigo")
    lines.append("- Municipio.DepartamentoCodigo = Departamento.CodigoDepartamento")
    lines.append("")
    lines.append("REGLAS CRITICAS:")
    lines.append("- La tabla correcta es OrdeDeTrabajo, no OrdenDeTrabajo.")
    lines.append("- El NIT de clientes esta en SocioNegocio.NIT.")
    lines.append("- El telefono esta en SocioNegocioTelefono.Numero.")
    lines.append("- Las ventas/facturas estan en DocumentoFiscal.")
    lines.append("- Para ventas por sucursal, unir DocumentoFiscal -> DetalleManoDeObra -> OrdeDeTrabajo -> Cita -> Sucursal.")
    lines.append("- No usar columnas Serie, Numero o CodigoTipoDocumentoFiscal en tablas que no las tengan.")
    lines.append("- Generar solamente SELECT.")

    return "\n".join(lines)


if __name__ == "__main__":
    context = build_context()

    with open("generated_schema_context.py", "w", encoding="utf-8") as file:
        file.write("# -*- coding: utf-8 -*-\n\n")
        file.write('DATABASE_CONTEXT_AUTO = r"""\n')
        file.write(context)
        file.write('\n"""\n')

    with open("../docs/schema_context_auto.md", "w", encoding="utf-8") as file:
        file.write("# Contexto automático de DonaldV2\n\n")
        file.write("```text\n")
        file.write(context)
        file.write("\n```\n")

    print("Contexto generado correctamente:")
    print("- generated_schema_context.py")
    print("- ../docs/schema_context_auto.md")
