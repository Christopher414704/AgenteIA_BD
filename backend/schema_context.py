# -*- coding: utf-8 -*-

DATABASE_CONTEXT = """
BASE DE DATOS: DonaldV2ExamenParcial

TABLAS PRINCIPALES Y RELACIONES:

1. SocioNegocio
Columnas:
- CodigoSocio
- PrimerNombre
- SegundoNombre
- PrimerApellido
- SegundoApellido
- FechaNacimiento
- CUI
- NIT
- RazonSocial
- Genero
- CodigoTipoSocioNegocio

2. Cliente
Columnas:
- CodigoCliente
- CodigoSocio

Relacion:
Cliente.CodigoSocio = SocioNegocio.CodigoSocio

Regla:
Cuando el usuario pida clientes con NIT, nombre o datos personales, usar Cliente unido con SocioNegocio.

3. SocioNegocioTelefono
Columnas:
- CodigoSocio
- CodigoSocioNegocioTelefono
- Numero
- CodigoTipoTelefono

Relacion:
SocioNegocioTelefono.CodigoSocio = SocioNegocio.CodigoSocio

Regla:
Cuando el usuario pida telefono de un cliente, usar:
Cliente -> SocioNegocio -> SocioNegocioTelefono.
El telefono esta en SocioNegocioTelefono.Numero.
El NIT esta en SocioNegocio.NIT.

4. Automovil
Columnas:
- CodigoAutomovil
- Placa
- Color
- VIN
- Motor
- Modelo
- CodigoLinea
- CodigoMarca

5. Marca
Columnas:
- CodigoMarca
- Descripcion

6. Linea
Columnas:
- CodigoMarca
- CodigoLinea
- Descripcion

Relaciones:
Automovil.CodigoMarca = Marca.CodigoMarca
Automovil.CodigoLinea = Linea.CodigoLinea
Automovil.CodigoMarca = Linea.CodigoMarca

7. Empleado
Columnas:
- CodigoEmpleado
- CodigoSocio

Relacion:
Empleado.CodigoSocio = SocioNegocio.CodigoSocio

8. Cita
Columnas:
- NumeroCita
- CodigoSucursal
- CodigoCliente
- FechaCita
- FechaRecepcion
- Observaciones
- CodigoEmpleado
- CodigoAutomovil

Relaciones:
Cita.CodigoCliente = Cliente.CodigoCliente
Cita.CodigoEmpleado = Empleado.CodigoEmpleado
Cita.CodigoAutomovil = Automovil.CodigoAutomovil

9. OrdeDeTrabajo
Columnas:
- NumeroOrden
- FechaOrden
- Estado
- NumeroCita

Relacion:
OrdeDeTrabajo.NumeroCita = Cita.NumeroCita

IMPORTANTE:
La tabla se llama OrdeDeTrabajo, no OrdenDeTrabajo.

10. DocumentoFiscal
Columnas:
- CodigoTipoDocumentoFiscal
- Serie
- Numero
- FechaEmision
- NIT
- ValorTotal
- IVA
- Estado

Regla:
Para facturas, ventas, valor total, IVA o fechas de emision, usar DocumentoFiscal.

11. DetallePago
Columnas:
- Serie
- Numero
- CodigoTipoDocumentoFiscal
- NumeroPago
- Valor
- CodigoTipoPago

Relacion:
DetallePago.Serie = DocumentoFiscal.Serie
DetallePago.Numero = DocumentoFiscal.Numero
DetallePago.CodigoTipoDocumentoFiscal = DocumentoFiscal.CodigoTipoDocumentoFiscal

12. ManoObra
Columnas:
- CodigoManoObra
- Descripcion
- Precio

13. DetalleManoDeObra
Columnas:
- NumeroOrden
- NumeroManoDeObra
- Unidades
- CodigoManoObra
- FechaInicio
- FechaFin
- CodigoEmpleado
- Serie
- Numero
- CodigoTipoDocumentoFiscal

Relaciones:
DetalleManoDeObra.NumeroOrden = OrdeDeTrabajo.NumeroOrden
DetalleManoDeObra.CodigoManoObra = ManoObra.CodigoManoObra
DetalleManoDeObra.CodigoEmpleado = Empleado.CodigoEmpleado
DetalleManoDeObra.Serie = DocumentoFiscal.Serie
DetalleManoDeObra.Numero = DocumentoFiscal.Numero
DetalleManoDeObra.CodigoTipoDocumentoFiscal = DocumentoFiscal.CodigoTipoDocumentoFiscal

14. Material
Columnas:
- CodigoMaterial
- Descripcion
- PrecioCosto
- PrecioVenta
- Saldo

15. DetalleMaterial
Columnas:
- NumeroOrden
- NumeroManoDeObra
- CodigoMaterial
- NumeroDetalleMaterial
- Unidades
- PrecioVenta

Relaciones:
DetalleMaterial.NumeroOrden = DetalleManoDeObra.NumeroOrden
DetalleMaterial.NumeroManoDeObra = DetalleManoDeObra.NumeroManoDeObra
DetalleMaterial.CodigoMaterial = Material.CodigoMaterial

16. Sucursal
Columnas:
- CodigoSucursal
- NombreSucursal
- CodigoTaller

17. SucursalDireccion
Columnas:
- CodigoSucursal
- CodigoSucursalDireccion
- Calle
- Avenida
- Otro
- Zona
- Colonia
- CodigoMunicipio
- DepartamentoCodigo
- CodigoTipoDireccion

Relacion:
SucursalDireccion.CodigoSucursal = Sucursal.CodigoSucursal

18. Municipio
Columnas:
- DepartamentoCodigo
- CodigoMunicipio
- Descripcion

19. Departamento
Columnas:
- CodigoDepartamento
- Descripcion

Relaciones:
SucursalDireccion.CodigoMunicipio = Municipio.CodigoMunicipio
SucursalDireccion.DepartamentoCodigo = Municipio.DepartamentoCodigo
Municipio.DepartamentoCodigo = Departamento.CodigoDepartamento

REGLAS GENERALES:
- Usar sintaxis de SQL Server.
- Usar TOP 100 si el usuario pide listar datos y no indica cantidad.
- No usar INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE, MERGE ni EXEC.
- No inventar tablas.
- No inventar columnas.
- Si se pide NIT, buscarlo en SocioNegocio.NIT o DocumentoFiscal.NIT segun el contexto.
- Si se pide telefono de cliente, usar SocioNegocioTelefono.Numero.
- Si se pide historial de vehiculo por placa, usar Automovil, Cita, OrdeDeTrabajo, DetalleManoDeObra y ManoObra.
- Si se pide ventas o facturacion, usar DocumentoFiscal.
"""
