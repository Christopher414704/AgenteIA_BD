# -*- coding: utf-8 -*-

DATABASE_CONTEXT_AUTO = r"""
BASE DE DATOS: DonaldV2ExamenParcial

ESQUEMA REAL EXTRAIDO DESDE SQL SERVER

TABLAS Y COLUMNAS:

Tabla Automovil:
- CodigoAutomovil (int, NOT NULL)
- Placa (varchar, NULL)
- Color (varchar, NOT NULL)
- VIN (varchar, NOT NULL)
- Motor (varchar, NULL)
- Modelo (int, NOT NULL)
- CodigoLinea (int, NULL)
- CodigoMarca (int, NULL)

Tabla Cita:
- NumeroCita (int, NOT NULL)
- CodigoSucursal (int, NULL)
- CodigoCliente (int, NULL)
- FechaCita (date, NULL)
- FechaRecepcion (datetime, NULL)
- Observaciones (varchar, NULL)
- CodigoEmpleado (int, NULL)
- CodigoAutomovil (int, NULL)

Tabla Cliente:
- CodigoCliente (int, NOT NULL)
- CodigoSocio (int, NOT NULL)

Tabla Departamento:
- CodigoDepartamento (smallint, NOT NULL)
- Descripcion (varchar, NOT NULL)

Tabla DetalleManoDeObra:
- NumeroOrden (int, NOT NULL)
- NumeroManoDeObra (int, NOT NULL)
- Unidades (int, NOT NULL)
- CodigoManoObra (int, NULL)
- FechaInicio (datetime, NOT NULL)
- FechaFin (datetime, NULL)
- CodigoEmpleado (int, NULL)
- Serie (varchar, NULL)
- Numero (int, NULL)
- CodigoTipoDocumentoFiscal (int, NULL)

Tabla DetalleMaterial:
- NumeroOrden (int, NOT NULL)
- NumeroManoDeObra (int, NOT NULL)
- CodigoMaterial (int, NULL)
- NumeroDetalleMaterial (int, NOT NULL)
- Unidades (numeric, NULL)
- PrecioVenta (money, NULL)

Tabla DetallePago:
- Serie (varchar, NOT NULL)
- Numero (int, NOT NULL)
- CodigoTipoDocumentoFiscal (int, NOT NULL)
- NumeroPago (int, NOT NULL)
- Valor (money, NULL)
- CodigoTipoPago (int, NULL)

Tabla DocumentoFiscal:
- CodigoTipoDocumentoFiscal (int, NOT NULL)
- Serie (varchar, NOT NULL)
- Numero (int, NOT NULL)
- FechaEmision (date, NOT NULL)
- NIT (varchar, NULL)
- ValorTotal (money, NOT NULL)
- IVA (money, NULL)
- Estado (varchar, NOT NULL)

Tabla Empleado:
- CodigoEmpleado (int, NOT NULL)
- CodigoSocio (int, NULL)

Tabla Linea:
- CodigoMarca (int, NOT NULL)
- CodigoLinea (int, NOT NULL)
- Descripcion (varchar, NULL)

Tabla ManoObra:
- CodigoManoObra (int, NOT NULL)
- Descripcion (varchar, NULL)
- Precio (money, NULL)

Tabla Marca:
- CodigoMarca (int, NOT NULL)
- Descripcion (varchar, NULL)

Tabla Material:
- CodigoMaterial (int, NOT NULL)
- Descripcion (varchar, NOT NULL)
- PrecioCosto (money, NOT NULL)
- PrecioVenta (money, NOT NULL)
- Saldo (numeric, NOT NULL)

Tabla Municipio:
- DepartamentoCodigo (smallint, NOT NULL)
- CodigoMunicipio (smallint, NOT NULL)
- Descripcion (varchar, NULL)

Tabla OrdeDeTrabajo:
- NumeroOrden (int, NOT NULL)
- FechaOrden (date, NOT NULL)
- Estado (char, NULL)
- NumeroCita (int, NULL)

Tabla Proveedor:
- CodigoProveedor (int, NOT NULL)
- CodigoSocio (int, NULL)

Tabla SocioNegocio:
- CodigoSocio (int, NOT NULL)
- PrimerNombre (varchar, NULL)
- SegundoNombre (varchar, NULL)
- PrimerApellido (varchar, NULL)
- SegundoApellido (varchar, NULL)
- FechaNacimiento (date, NULL)
- CUI (varchar, NULL)
- NIT (varchar, NULL)
- RazonSocial (varchar, NULL)
- Genero (char, NOT NULL)
- CodigoTipoSocioNegocio (int, NULL)

Tabla SocioNegocioTelefono:
- CodigoSocio (int, NOT NULL)
- CodigoSocioNegocioTelefono (int, NOT NULL)
- Numero (varchar, NULL)
- CodigoTipoTelefono (smallint, NULL)

Tabla Sucursal:
- CodigoSucursal (int, NOT NULL)
- NombreSucursal (varchar, NOT NULL)
- CodigoTaller (int, NOT NULL)

Tabla SucursalDireccion:
- CodigoSucursal (int, NOT NULL)
- CodigoSucursalDireccion (int, NOT NULL)
- Calle (varchar, NULL)
- Avenida (varchar, NULL)
- Otro (varchar, NULL)
- Zona (smallint, NULL)
- Colonia (varchar, NULL)
- CodigoMunicipio (smallint, NULL)
- DepartamentoCodigo (smallint, NULL)
- CodigoTipoDireccion (smallint, NULL)

Tabla TipoDocumentoFiscal:
- CodigoTipoDocumentoFiscal (int, NOT NULL)
- Descripcion (varchar, NULL)

Tabla TipoPago:
- CodigoTipoPago (int, NOT NULL)
- Descripcion (varchar, NULL)

RELACIONES DETECTADAS POR FOREIGN KEYS:

- Asistencia.CodigoEmpleado -> Empleado.CodigoEmpleado
- Asistencia.CodigoTipoAsistencia -> TipoAsistencia.CodigoTipoAsistencia
- Automovil.CodigoLinea -> Linea.CodigoLinea
- Automovil.CodigoMarca -> Linea.CodigoMarca
- Bodega.CodigoSucursal -> Sucursal.CodigoSucursal
- Cita.CodigoSucursal -> Sucursal.CodigoSucursal
- Cita.CodigoCliente -> Cliente.CodigoCliente
- Cita.CodigoEmpleado -> Empleado.CodigoEmpleado
- Cita.CodigoAutomovil -> Automovil.CodigoAutomovil
- Cliente.CodigoSocio -> SocioNegocio.CodigoSocio
- ContratroTrabajo.CodigoTaller -> Taller.CodigoTaller
- ContratroTrabajo.CodigoEmpleado -> Empleado.CodigoEmpleado
- ContratroTrabajo.CodigoDepartamentoTrabajo -> DepartamentoTrabajo.CodigoDepartamentoTrabajo
- ContratroTrabajo.CodigoPuestoTrabajo -> PuestoTrabajo.CodigoPuestoTrabajo
- Cotizacion.NumeroRequision -> Requisicion.NumeroRequision
- Cotizacion.CodigoProveedore -> Proveedor.CodigoProveedor
- DetalleCotizacion.NumeroCotizacion -> Cotizacion.NumeroCotizacion
- DetalleCotizacion.NumeroRequision -> Cotizacion.NumeroRequision
- DetalleCotizacion.CodigoMaterial -> Material.CodigoMaterial
- DetalleManoDeObra.CodigoManoObra -> ManoObra.CodigoManoObra
- DetalleManoDeObra.NumeroOrden -> OrdeDeTrabajo.NumeroOrden
- DetalleManoDeObra.CodigoEmpleado -> Empleado.CodigoEmpleado
- DetalleManoDeObra.CodigoTipoDocumentoFiscal -> DocumentoFiscal.CodigoTipoDocumentoFiscal
- DetalleManoDeObra.Numero -> DocumentoFiscal.Numero
- DetalleManoDeObra.Serie -> DocumentoFiscal.Serie
- DetalleMaterial.CodigoMaterial -> Material.CodigoMaterial
- DetalleMaterial.NumeroManoDeObra -> DetalleManoDeObra.NumeroManoDeObra
- DetalleMaterial.NumeroOrden -> DetalleManoDeObra.NumeroOrden
- DetalleMovimientoMaterial.NumeroMovimiento -> MovimientoMaterial.NumeroMovimiento
- DetalleMovimientoMaterial.CodigoMaterial -> Material.CodigoMaterial
- DetalleNomina.CodigoNomina -> Nomina.CodigoNomina
- DetalleNomina.CodigoSucursal -> Nomina.CodigoSucursal
- DetalleNomina.CodigoTipoMovimientoNomina -> TipoMovimientoNomina.CodigoTipoMovimientoNomina
- DetalleNomina.CodigoEmpleado -> Empleado.CodigoEmpleado
- DetallePago.CodigoTipoDocumentoFiscal -> DocumentoFiscal.CodigoTipoDocumentoFiscal
- DetallePago.Numero -> DocumentoFiscal.Numero
- DetallePago.Serie -> DocumentoFiscal.Serie
- DetallePago.CodigoTipoPago -> TipoPago.CodigoTipoPago
- DetallePedido.NumeroPedido -> Pedido.NumeroPedido
- DetallePedido.CodigoMaterial -> Material.CodigoMaterial
- Diagnostico.NumeroCita -> Cita.NumeroCita
- Diagnostico.CodigoDiagnostico -> TipoDiagnostico.CodigoDiagnostico
- DocumentoFiscal.CodigoTipoDocumentoFiscal -> TipoDocumentoFiscal.CodigoTipoDocumentoFiscal
- Empleado.CodigoSocio -> SocioNegocio.CodigoSocio
- Linea.CodigoMarca -> Marca.CodigoMarca
- MovimientoMaterial.CodigoBodega -> Bodega.CodigoBodega
- MovimientoMaterial.CodigoSucursal -> Bodega.CodigoSucursal
- MovimientoMaterial.CodigoTipoMovimiento -> TipoMovimiento.CodigoTipoMovimiento
- Municipio.DepartamentoCodigo -> Departamento.CodigoDepartamento
- Nomina.CodigoSucursal -> Sucursal.CodigoSucursal
- NominaResumen.CodigoNomina -> Nomina.CodigoNomina
- NominaResumen.CodigoSucursal -> Nomina.CodigoSucursal
- NominaResumen.CodigoEmpleado -> Empleado.CodigoEmpleado
- OrdeDeTrabajo.NumeroCita -> Cita.NumeroCita
- Pedido.NumeroCotizacion -> Cotizacion.NumeroCotizacion
- Pedido.NumeroRequision -> Cotizacion.NumeroRequision
- Proveedor.CodigoSocio -> SocioNegocio.CodigoSocio
- Requisicion.CodigoSucursal -> Sucursal.CodigoSucursal
- Requisicion.CodigoEmpleado -> Empleado.CodigoEmpleado
- SocioNegocio.CodigoTipoSocioNegocio -> TipoSocioNegocio.CodigoTipoSocioNegocio
- SocioNegocioDireccion.CodigoTipoDireccion -> TipoDireccion.CodigoTipoDireccion
- SocioNegocioDireccion.CodigoMunicipio -> Municipio.CodigoMunicipio
- SocioNegocioDireccion.DepartamentoCodigo -> Municipio.DepartamentoCodigo
- SocioNegocioTelefono.CodigoSocio -> SocioNegocio.CodigoSocio
- SocioNegocioTelefono.CodigoTipoTelefono -> TipoTelefono.CodigoTipoTelefono
- Sucursal.CodigoTaller -> Taller.CodigoTaller
- SucursalDireccion.CodigoTipoDireccion -> TipoDireccion.CodigoTipoDireccion
- SucursalDireccion.CodigoMunicipio -> Municipio.CodigoMunicipio
- SucursalDireccion.DepartamentoCodigo -> Municipio.DepartamentoCodigo
- SucursalDireccion.CodigoSucursal -> Sucursal.CodigoSucursal

RELACIONES LOGICAS IMPORTANTES PARA DONALDV2:
- Cliente.CodigoSocio = SocioNegocio.CodigoSocio
- SocioNegocioTelefono.CodigoSocio = SocioNegocio.CodigoSocio
- Automovil.CodigoMarca = Marca.CodigoMarca
- Automovil.CodigoMarca = Linea.CodigoMarca
- Automovil.CodigoLinea = Linea.CodigoLinea
- Cita.CodigoCliente = Cliente.CodigoCliente
- Cita.CodigoAutomovil = Automovil.CodigoAutomovil
- Cita.CodigoSucursal = Sucursal.CodigoSucursal
- OrdeDeTrabajo.NumeroCita = Cita.NumeroCita
- DetalleManoDeObra.NumeroOrden = OrdeDeTrabajo.NumeroOrden
- DetalleManoDeObra.CodigoManoObra = ManoObra.CodigoManoObra
- DetalleMaterial.NumeroOrden = DetalleManoDeObra.NumeroOrden
- DetalleMaterial.NumeroManoDeObra = DetalleManoDeObra.NumeroManoDeObra
- DetalleMaterial.CodigoMaterial = Material.CodigoMaterial
- DetalleManoDeObra.Serie = DocumentoFiscal.Serie
- DetalleManoDeObra.Numero = DocumentoFiscal.Numero
- DetalleManoDeObra.CodigoTipoDocumentoFiscal = DocumentoFiscal.CodigoTipoDocumentoFiscal
- DetallePago.Serie = DocumentoFiscal.Serie
- DetallePago.Numero = DocumentoFiscal.Numero
- DetallePago.CodigoTipoDocumentoFiscal = DocumentoFiscal.CodigoTipoDocumentoFiscal
- SucursalDireccion.CodigoSucursal = Sucursal.CodigoSucursal
- SucursalDireccion.CodigoMunicipio = Municipio.CodigoMunicipio
- SucursalDireccion.DepartamentoCodigo = Municipio.DepartamentoCodigo
- Municipio.DepartamentoCodigo = Departamento.CodigoDepartamento

REGLAS CRITICAS:
- La tabla correcta es OrdeDeTrabajo, no OrdenDeTrabajo.
- El NIT de clientes esta en SocioNegocio.NIT.
- El telefono esta en SocioNegocioTelefono.Numero.
- Las ventas/facturas estan en DocumentoFiscal.
- Para ventas por sucursal, unir DocumentoFiscal -> DetalleManoDeObra -> OrdeDeTrabajo -> Cita -> Sucursal.
- No usar columnas Serie, Numero o CodigoTipoDocumentoFiscal en tablas que no las tengan.
- Generar solamente SELECT.
"""
