#!C:\perl\bin\perl.exe
#-----------------------------------------------------------------------------
# Nombre del módulo: Config
# Ubicación:		 Pagos
# Descripción: 		 Archivo de configuración del módulo de Pagos de ISA
# Version:			 1.00
# Fecha de Release:	 27/02/2013
# Autor:			 Martha Quinteros
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
package Pag::Config;

#-----------------------------------------------------------------------------
# Definición de CGIS
#-----------------------------------------------------------------------------
$cgipagos				= $Std::Config::urlcgibin . "/pag";
$cgiliscomp_pago		= $cgipagos . "/pag_liscomprobantes.cgi";
$cgiabmpropuestas		= $cgipagos . "/pag_abmpropuestas.cgi";
$cgiabmlotes			= $cgipagos . "/pag_abmproplotes.cgi";
$cgiimpresion_opfs		= $cgipagos . "/pag_impresion_opfs.cgi";
$cgigeneroOPsCuenta		= $cgipagos . "/pag_generoOPsCuenta.cgi";
$cgigeneroCancelaciones	= $cgipagos . "/pag_generoCancelaciones.cgi";
$cgirecepcioncompcpa	= $cgipagos . "/pag_recepcioncompcpa.cgi";
$cgiliscomppendientes 	= $cgipagos . "/pag_liscomppendientes.cgi";
$cgiliscompcreditos 	= $cgipagos . "/pag_liscompcreditos.cgi";
$cgiliscashflow		 	= $cgipagos . "/pag_cashflow.cgi";
$cgilispagos 			= $cgipagos . "/pag_lispagos.cgi";
$cgilispagoscmp			= $cgipagos . "/pag_lispagoscmp.cgi";
$cgilisdeudaprov 		= $cgipagos . "/pag_lisdeudaprov.cgi";
$cgilistransferencias	= $cgipagos . "/pag_lisTransferencias.cgi";
$cgicotizacion			= $cgipagos . "/pag_cotizacion.cgi";
$cgilistransferenciasNavi	= $cgipagos . "/pag_lisTransferenciasNavi.cgi";
$cgilistransferenciasCruising	= $cgipagos . "/pag_lisTransferenciasCruising.cgi";

#-----------------------------------------------------------------------------
# Definición de URLS
#-----------------------------------------------------------------------------
$urlpagos		= '/pag';

#-----------------------------------------------------------------------------
# Definición de Directorios
#-----------------------------------------------------------------------------
$dirpagos		= $Std::Config::directorioraiz . "/pag";

#-----------------------------------------------------------------------------
# Settings para carpeta de archivos de informes históricos
#-----------------------------------------------------------------------------
##$dirarchivosinfGoogle	= $Std::Config::directorioraiz . "/archivos_infGoogle/";

#-----------------------------------------------------------------------------
# Settings para asociar imágenes
#-----------------------------------------------------------------------------
$dirimagenes_pag	= $Std::Config::directorioraiz . "/impresiones_ops";
$dirimagenes_pag_ar	= $dirimagenes_pag . "/ar";
$dirimagenes_pag_uk	= $dirimagenes_pag . "/uk";
$dirimagenes_pag_nav= $dirimagenes_pag . "/nav";
$dirimagenes_pag_ush= $dirimagenes_pag . "/ush";																
$ext_img			= "pdf";
#-----------------------------------------------------------------------------
# Definición de Template (Plantillas) de Pantallas
#-----------------------------------------------------------------------------
$tempspagos			= $dirpagos . "/plantillas";

#-----------------------------------------------------------------------------
#-----------------------------------------------------------------------------
# Definición de Esquema Tango por default para el módulo
#-----------------------------------------------------------------------------
$schema_db_default			= "isa_2005_solo_informes.dbo.";
$cuenta_dc					= '420025';
$tipo_reten_dc				= '99';
$cod_reten_dc				= 'X';


#-----------------------------------------------------------------------------
# Definición de Formularios
#-----------------------------------------------------------------------------
$formspagos	 			= $dirpagos   . "/plantillas";
$formfiltroscomppend 	= $formspagos . "/liscomprobantesprovee.html";
$formfiltroscomppendgral= $formspagos . "/liscomprobantespendientes.html";
$formgenerar_op			= $formspagos . "/generar_op.html";
$formgenerar_presup		= $formspagos . "/generar_presup.html";
$formlistaropfs			= $formspagos . "/lisopfs.html";
$formgenerar_presup2	= $formspagos . "/generar_presup2.html";
$formgenerar_op2		= $formspagos . "/generar_op2.html";
$formgenerar_op3		= $formspagos . "/generar_op3.html";
$formconsulta			= $formspagos . "/consulta_presup.html";
$formimpresion			= $formspagos . "/impresion_presup.html";
$formfiltrosopfs		= $formspagos . "/filtros_opfs.html";
$formbasePropuesta		= $formspagos . "/basePropuestas.html";
$formbaseLotePropuesta	= $formspagos . "/baseLotePropuestas.html";
$formcargaarchivos		= $formspagos . "/cargararchivorecl.html";
$formcargarcpa			= $formspagos . "/recepcioncomp.html";
$formconcomprecib		= $formspagos . "/concomprecibidos.html";
$formlispagos			= $formspagos . "/lispagos.html";
$formlispagoscmp		= $formspagos . "/lispagoscmp.html";
$formlispagos_gen		= $formspagos . "/lispagos_gen.html";
$formfiltrospend 		= $formspagos . "/filtrospend.html";
$formfiltroscred		= $formspagos . "/filtroscred.html";
$formlispagos_op 		= $formspagos . "/lispagos_op.html";
$formlispagos_fac 		= $formspagos . "/lispagos_fac.html";
$formlisdeuda1			= $formspagos . "/lisdeuda1.html";
$formlisdeuda2			= $formspagos . "/lisdeuda2.html";
$formlistrans1			= $formspagos . "/listrans1.html";
$formcotizacion			= $formspagos . "/cotizacion.html";
$formlistrans2			= $formspagos . "/listrans2.html";
$formfiltroscashflow	= $formspagos . "/filtroscashflow.html";
$formcotizacion2		= $formspagos . "/cotizacion2.html";

## --------------------------------------------------------------------------
# OPs a cuenta
## --------------------------------------------------------------------------
$forminfopagoscuenta	= $formspagos . "/lisinfopagoscuenta.html";
$formpagoscuenta2		= $formspagos . "/pagoscuenta2.html";
## --------------------------------------------------------------------------
# Cancelaciones
## --------------------------------------------------------------------------
$forminfopagoscancelaciones	= $formspagos . "/lisinfopagoscancelaciones.html";

$linea = 1;
$id_cargo_generico	= 0;
$id_type_generico	= 0;
$id_estado_generico	= 4;
1;
