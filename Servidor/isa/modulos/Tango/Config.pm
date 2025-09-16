#!C:\perl\bin\perl.exe -w 
#-----------------------------------------------------------------------------
# Nombre del módulo: Config
# Ubicación:		 Operaciones
# Descripción: 		 Archivo de configuración del módulo de Tango
# Version:			 1.00
# Fecha de Release:	 01 de septiembre de 2007
# Autor:			 Diego Arcusin
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
package Tango::Config;

#-----------------------------------------------------------------------------
# Definición de Base de Datos de Tango
#-----------------------------------------------------------------------------
$dbtango			= "IsaTango";
$schematango		= "dbo";

#-----------------------------------------------------------------------------
# Tabla de Clientes
#-----------------------------------------------------------------------------
$tablaclientes						= "GVA14";
$tablacli_direntrega				= "DIRECCION_ENTREGA";
$campo_id_cliente					= "ID_GVA14"; 	# Tipo: INT
$campo_cod_cliente					= "COD_CLIENT" ; # varchar(6)
$campo_desc_cliente_solo			= "RAZON_SOCI"; 
$campo_desc_cliente					= "RAZON_SOCI + ' (' + COD_CLIENT COLLATE Modern_Spanish_CI_AI + ')'"; 	# Tipo: Varchar(30)
$campo_desc_cliente_sin_codigo		= "NOM_COM"; 	# Tipo: Varchar(30)
$tablacli_condventa                 = "GVA01";  ### CONDICIONES DE VENTA

#-----------------------------------------------------------------------------
# Tabla de Artículos
#-----------------------------------------------------------------------------
##$tablaarticulos						= "isa_articulos_tango";
$tablaarticulos						= "STA11";
$campo_id_articulo					= "ID_STA11"; 		# Tipo: INT
$campo_desc_articulo				= "desc_articulo";  # Tipo: Varchar(30)
$campo_desc_articulo_sin_codigo		= "DESCRIPCIO"; 	# Tipo: Varchar(30)
$campo_cod_articulo					= "COD_ARTICU"; 	# Tipo: Varchar(15)
$tablaarticulosUCompra				= "STA_ARTICULO_UNIDAD_COMPRA";

#-----------------------------------------------------------------------------
# Tabla de Proveedores
#-----------------------------------------------------------------------------
$tablaproveedores					= "CPA01";
$campo_id_proveedor					= "ID_CPA01"; 	# Tipo: INT
$campo_desc_proveedor				= "NOM_PROVEE + ' (' + COD_PROVEE COLLATE Modern_Spanish_CI_AI + ')' "; # Tipo: Varchar(30)
$campo_desc_proveedor_sin_codigo	= "NOM_PROVEE"; # Tipo: Varchar(30)
$campo_cod_ext_proveedor 			= "COD_PROVEE"; # Tipo: VARCHAR()

$proveedor_isa						= "111200"; ## Proveedor Independent Ship Agents SA.
$cod_provee_excl_IVA_compras		= "120041"; ## Proveedor Antares Naviera.
$cod_provee_exclic_antares			= "120041"; ## Proveedor Antares Naviera.
$cod_provee_exclic_nav_sur			= "120080"; ## Proveedor Naviera del Sur.

$tablacondcompra					= "CPA49";
#-----------------------------------------------------------------------------
# Tabla de comprobantes de compra
#-----------------------------------------------------------------------------
$tablaparametroscpa					= "CPA10";
$tablaproximonro					= "PROXIMO_NUMERO";
$tablacomprobantescpa				= "CPA04";
$tablacomprobimputaciones			= "CPA05";
$tablacuoasfacturacpa				= "CPA54";
$tablarenglonesfacturacpa			= "CPA46";
$tablaotrosimpuestos				= "CPA18";
$tablamodeloasientos				= "CPA09";
$tablaasientoscontables				= "CPA31";
$tablamovcentrocostos				= "CPA59";
$tablaauditaprob					= "CPA91";
$tablancrenglones					= "CPA47";
$tablaconceptos						= "CPA45";
$tablaclasifSIAP					= "CPA63";
$tablaoperaciones					= "GVA81";
$tablahistorial_cc					= "CPA_HISTORIAL_CUENTAS_CORRIENTES";
$tablacpa_oc_factura				= "CPA_OC_FACTURA";
$tablacpa_oc_remito_factura			= "CPA_OC_REMITO_FACTURA";
$tablacuentas						= "CUENTA";




$campo_id_operacion					= "COD_CLASIF"; 	# Varchar(6)
$campo_desc_operacion				= "DESCRIP"; 		# Varchar(40)

#-----------------------------------------------------------------------------
# Configuración de las NCIs 
#-----------------------------------------------------------------------------
$NCI_puntoventa		= '00001';
$NCI_letra			= 'P';
$NCI_comp			= 'NCI';
$NCI_letra_img		= 'N';

#-----------------------------------------------------------------------------
# Tablas de ASTOR
#-----------------------------------------------------------------------------
$tablaproviderid					= "PROVIDERID";

### Modulo de CPAS
$tablarenglon_modelo_cp				= "RENGLON_MODELO_CP";
$tablaasiento_comp_cp				= "ASIENTO_COMPROBANTE_CP";
$tablaasiento_cp					= "ASIENTO_CP";

### Modulo de SBA
$tablaasiento_comp_sb				= "ASIENTO_COMPROBANTE_SB";
$tablaasiento_sb					= "ASIENTO_SB";

#-----------------------------------------------------------------------------
# Tabla de comprobantes de stock
#-----------------------------------------------------------------------------
$tablacabmovstock					= "STA14";
$tabladetmovstock					= "STA20";
$tabla_rel_CpaStock					= "CPA48";
#-----------------------------------------------------------------------------
# Tabla de Comprobantes Compras
#-----------------------------------------------------------------------------
$tablacomprobantescompras			= "isa_comprobantes_cpa_tango";
$comprobante_cpa_int_pos            = "PRO";
$comprobante_cpa_int_neg            = "PRC";

#-----------------------------------------------------------------------------
# Tabla de Impuestos
#-----------------------------------------------------------------------------
$tablaimpuestos						= "isa_impuestos_tango";
$tablaalicuota						= "CPA14";
$campo_id_impuesto					= "ID_CPA14"; 	# Tipo: INT
$campo_desc_impuesto				= "DESC_IVA"; 	# Tipo: Varchar(20)
$campo_porc_iva						= "PORC_IVA"; 	# Tipo: Decimal
$campo_cod_iva			 			= "COD_IVA"; # Tipo: INT
#-----------------------------------------------------------------------------
# Tablas de Retenciones
#-----------------------------------------------------------------------------
$tablaretenciones					= "CPA28";
$tablaretxproveedor					= "CPA08";
$tablaretacumuladas					= "CPA29";
#-----------------------------------------------------------------------------
# Tablas de OCs
#-----------------------------------------------------------------------------
# Tabla talonarios de compras
$tablatalonarios_oc		= "CPA56";
$camproximonro_oc 		= "PROXIMO"; 	# Tipo: VARCHAR(8)
$nro_talonario			= "TALONARIO"; 	# Tipo: INT
$sucursal_oc			= "SUCURSAL"; 	# Tipo: VARCHAR(4)

## OC Cabecera
$tablacab_oc			= "CPA35";
$campo_id_oc			= "ID_CPA35"; 	

## OC Detalle
$tablaitems_oc			= "CPA36";
$campo_id_linea_oc		= "ID_CPA36";
 
## OC plan entrega items
$tablaitems_ent_oc		= "CPA37";
$campo_id_items_ent_oc	= "ID_CPA37"; 	

$porc_iva = 21;


#-----------------------------------------------------------------------------
# Otras tablas Tango
#-----------------------------------------------------------------------------

$tablafact_prov			= "isa_fact_prov_tango";
$campo_id_factura	    = "ID_CPA04"; 	# Tipo: INT

$tablarecibos			= "GVA12";
$campo_id_recibo		= "ID_GVA12"; 	# Tipo: INT

$tablatipo_provee		= "isa_2005_solo_informes.dbo.GVA151";
$tablarubros			= "GVA151";
$campo_cod_rubro		= "COD_RUBRO"; 		# Tipo: VARCHAR(4)
$campo_desc_rubro		= "DESC_RUBRO"; 	# Tipo: VARCHAR(40)

$tabla_lineas_comprobantes 	= "GVA53";

#-----------------------------------------------------------------------------
# tablas de PEdidos Tango
#-----------------------------------------------------------------------------
$tablapedidoscab		= "GVA21";
$campo_id_pedido		= "ID_GVA21"; 	# Tipo: INT

$tablapedidosfacturas	= "GVA55";
 
$tablapedidosdet		= "GVA03";
$campo_id_pedido_det	= "ID_GVA03"; 	# Tipo: INT

$tablatalonarioPedidos		= "GVA43";
$campo_id_talon_ped			= "ID_GVA43"; 	# Tipo: INT
$tablapedidosdetDescripciones	= "GVA45";
$campo_id_pedido_det_desc		= "ID_GVA45"; 	# Tipo: INT

$tablavendedores    = "GVA23";

$tablafacturas_clientes	= $tablarecibos;
$campo_id_factura		= $campo_id_items_ent_oc;

#-----------------------------------------------------------------------------
# Tablas de Tesorería
#-----------------------------------------------------------------------------
$tablates_cuentas			= "SBA01";
$tablates_bancos			= "BANCO";
$tablates_tipomov			= "SBA02";
$tablates_chequeras			= "SBA13";
$tablates_cheques_terceros	= "SBA14";
$tablates_cheques_propios 	= "SBA15";
$tablates_loqueos			= "SBA90";
$tablacpa_imagenes_comp		= "CPA04TY";

$tablates_cotizsb		= "COMPROBANTE_COTIZACION_SB";
$tablates_idsba04		= "INCREMENTAL_VALUE";
$tablates_cabmov		= "SBA04"; 
$tablates_detmov		= "SBA05"; 

#-----------------------------------------------------------------------------
# Tablas de CONTABILIDAD
#-----------------------------------------------------------------------------
$tablacuentasagrupadas 	= "ACT_CNA06";



$tipo_comp_oc		= "O";
$tipo_comp_op		= "P";
$tipo_comp_recibo	= "RC";
$tipo_comp_rec		= "REC";
$tipo_comp_cc		= "CC";
$tipo_comp_factura	= "FAC";
$tipo_comp_pagos    = "O/P";
$tipo_comp_nc       = "N/C";
$tipo_comp_nci      = "NCI";
$tipo_comp_nd       = "N/D";
$tipo_comp_ndi      = "NDI";
$cantidad_oc        = 10;
$cta_fees			= '511039.0'; # se define con el decimal ya que este valor, en la tabla de artículos está como float
$id_cuenta_fees		= 253;
$size_comprob		= 14;

# Utilizados en la Liquidacion de Operaciones
$tipo_comp_isa_fact 	= "FR";
$tipo_comp_isa_factc 	= "FC";
$tipo_comp_isa_nc   	= "CC";
$tipo_comp_isa_nd   	= "ND";
$tipo_comp_isa_ndi   	= "DC";

##$codigo_impuesto_perc_iva	= 56;
$codigo_impuesto_perc_iva	= 56;
$codigo_impuesto_perc_ib	= 60;
#-----------------------------------------------------------------------------
# Definición de URLS
#-----------------------------------------------------------------------------
$urloperaciones		= '/ope';

#-----------------------------------------------------------------------------
# Definición de Directorios
#-----------------------------------------------------------------------------
$diroperaciones		= $Std::Config::directorioraiz . "/ope";

#-----------------------------------------------------------------------------
# Definición de Template (Plantillas) de Pantallas
#-----------------------------------------------------------------------------
$tempsoperaciones			= $diroperaciones . "/plantillas";

#-----------------------------------------------------------------------------
# Definición de Formularios
#-----------------------------------------------------------------------------
$formsoperaciones		= $diroperaciones . "/plantillas";
$formcotizar1			= $formsoperaciones . "/cotizar1.html";
$formcotizar2			= $formsoperaciones . "/cotizar2.html";

#-----------------------------------------------------------------------------
# Definición de Templates (Plantillas) de Emails
#-----------------------------------------------------------------------------
$tempsmailoperaciones		= $Std::Config::directorioraiz . "/tempmails";

#-----------------------------------------------------------------------------
# TALONARIOS DE PEDIDOS x API
#-----------------------------------------------------------------------------
$API_KEY_TANGO      = '5BB0BA62-98D2-486F-982B-269D52D9F22D';
$TANGO_HOST         = 'http://isaglobal-sql01:17000';


$TALON_PED_AR		= 46;
$TALON_PED_UK		= 13;
$TALON_PED_CH		= 21;
$TALON_PED_INDEP_UY	= 21;
$TALON_PED_UY		= 1018;

$TALON_PED_NAVI_AR   = 21;
$TALON_PED_CRUISING  = 21;
$TALON_PED_NAVI_UY   = 22;


1;
