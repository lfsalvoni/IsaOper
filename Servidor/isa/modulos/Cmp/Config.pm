#!C:\perl\bin\perl.exe
#-----------------------------------------------------------------------------
# Nombre del módulo: Config
# Ubicación:		 Containers
# Descripción: 		 Archivo de configuración del módulo de Contenedores de ISA
# Version:			 1.00
# Fecha de Release:	 12/12/2009
# Autor:			 Martha Quinteros
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
package Cmp::Config;

#-----------------------------------------------------------------------------
# Definicion Base
#-----------------------------------------------------------------------------
$dbcmp			= "isa_comprobantes";
$schemacmp		= "dbo";
$tablaempresas	= "cmp_empresas";

#-----------------------------------------------------------------------------
# Definición de CGIS
#-----------------------------------------------------------------------------
$cgicomprobantes		= $Std::Config::urlcgibin . "/cmp";
$cgiliscomprobantes		= $cgicomprobantes . "/cmp_liscomprobantes.cgi";
$cgiabmcomprobantes		= $cgicomprobantes . "/cmp_abmcomprobantes.cgi";
$cgiabmdigitalizador		= $cgicomprobantes . "/cmp_abm_digitalizador.cgi";
#-----------------------------------------------------------------------------
# Definición de URLS
#-----------------------------------------------------------------------------
$urlcomprobantes		= '/cmp';

#-----------------------------------------------------------------------------
# Definición de Directorios
#-----------------------------------------------------------------------------
$dircomprobantes		= $Std::Config::directorioraiz . "/cmp";

#-----------------------------------------------------------------------------
# Settings para asociar imágenes
#-----------------------------------------------------------------------------
$directorioraizabsoluto	='C:/Servidor/isa/public_html/';
$dirimagenes		= $Std::Config::directorioraiz . "/imagenes";
$url_img_isauyapps	= "http://isauy-apps.isa-agents.com.ar/imagenes/";
$dirimagenes_ar		= $dirimagenes . "/ar";
$dirimagenes_uk		= $dirimagenes . "/uk";
$dirimagenes_uy		= $dirimagenes . "/uy";
$dirimagenes_ch		= $dirimagenes . "/ch";
$dirimagenes_idx	= $dirimagenes . "/idx";
$dirimagenes_isb	= $dirimagenes . "/isb";
$dirimagenes_sho	= $dirimagenes . "/sho";
$dirimagenes_ush	= $dirimagenes . "/ush";										 
$ext_img		= "pdf";
$carpeta_ar		= "ar";
$carpeta_uk		= "uk";
$carpeta_uy		= "uy";
$carpeta_ch		= "ch";
$carpeta_idx	= "idx";
$carpeta_isb	= "isb";
$carpeta_sho	= "sho";
$carpeta_ush	= "ush";


#-----------------------------------------------------------------------------
# OTROS
#-----------------------------------------------------------------------------
$dirarchivosexcel			= $Std::Config::directorioraiz . "/excels/";

#-----------------------------------------------------------------------------
# Settings para carpeta de archivos excels
#-----------------------------------------------------------------------------
$dirarchivosexcel			= $Std::Config::directorioraiz . "/excels/";

#-----------------------------------------------------------------------------
# Definición de Template (Plantillas) de Pantallas
#-----------------------------------------------------------------------------
$tempscomprobantes			= $dircomprobantes . "/plantillas";

#-----------------------------------------------------------------------------
# Definición de Formularios
#-----------------------------------------------------------------------------
$formscomprobantes	 	= $dircomprobantes   . "/plantillas";
$formliscomprobantes 	= $formscomprobantes . "/liscomprobantes.html";
$formeditcomprobantes 	= $formscomprobantes . "/editcomprobantes.html";
$formdigitalizador 		= $formscomprobantes . "/abm_digitalizador.html";


#-----------------------------------------------------------------------------
# CONFIGURACION SISTEMA WEB PROVEEDORES ISA
#-----------------------------------------------------------------------------
$API_KEY = "123456789"; #### ESTA CADENA DEBE COINCIDIR CON LA APIKEY EN EL SERVER
$HOST_WS = 'https://proveedores-test.isa-agents.com.ar'; #### HOST WEB SERVICE

#-----------------------------------------------------------------------------
# CONFIGURACION SISTEMA WEB PROVEEDORES navijet
#-----------------------------------------------------------------------------
$API_KEY_NAVIJET = "123456789"; #### ESTA CADENA DEBE COINCIDIR CON LA APIKEY EN EL SERVER
$HOST_WS_NAVIJET = 'https://proveedores-test.navijetagents.com.ar'; #### HOST WEB SERVICE

#-----------------------------------------------------------------------------
# CONFIGURACION SISTEMA WEB PROVEEDORES CRUISING
#-----------------------------------------------------------------------------
$API_KEY_CRUISING = "123456789"; #### ESTA CADENA DEBE COINCIDIR CON LA APIKEY EN EL SERVER
$HOST_WS_CRUISING = 'https://proveedores-test.cusa.com.ar'; #### HOST WEB SERVICE


#-----------------------------------------------------------------------------
# MAS CONFIGURACION SISTEMA WEB
#-----------------------------------------------------------------------------
$ID_SUCURSAL_NAVIJET = 7; #### EL ID DE LA SUCURSAL NAVIJET EN LA BASE
$ID_SUCURSAL_CRUISING = 10; #### EL ID DE LA SUCURSAL NAVIJET EN LA BASE
##$dirimagenesweb		= "C:/Apache24/htdocs/comprobantes";
$urlimagenesweb		= "/imagenes";
$urlbotonesweb		= $urlcomprobantes . "/botones";
###$dirimagenesweb		= $Std::Config::directorioraiz . "/imagenes";
$dirimagenesweb		= "C:/Servidor/isa/public_html/imagenes";

$dirimagenesweb_ar	= $dirimagenesweb . "/ar";
$dirimagenesweb_uk	= $dirimagenesweb . "/uk";
$dirimagenesweb_uy	= $dirimagenesweb . "/uy";
$dirimagenesweb_ch	= $dirimagenesweb . "/ch";
$dirimagenesweb_idx	= $dirimagenesweb . "/idx";
$dirimagenesweb_isb	= $dirimagenesweb . "/isb";
$dirimagenesweb_sho	= $dirimagenesweb . "/sho";
$dirimagenesweb_ush	= $dirimagenesweb . "/ush";
$ext_img_web		= "pdf";
$prefijo_img_web 	= "W";
$prefijo_cruising	= "C";

$formliscomprobantesweb = $formscomprobantes . "/liscomprobantesweb.html";
$formabmcomprobantesweb = $formscomprobantes . "/abmcomprobantesweb.html";
$formdescartecompweb 	= $formscomprobantes . "/descartecompweb.html";
$formconcomprobantesweb = $formscomprobantes . "/concomprobantesweb.html";

$formlisusuariosweb 	= $formscomprobantes . "/lisusuariosweb.html";
$formabmusuariosweb 	= $formscomprobantes . "/abmusuariosweb.html";

$formseleccioneempresa = $formscomprobantes . "/seleccioneempresa.html";

$cgiliscomprobantesweb		= $cgicomprobantes . "/cmp_liscomprobantesweb.cgi";
$cgiabmcomprobantesweb		= $cgicomprobantes . "/cmp_abmcomprobantesweb.cgi";

$botonasociarocgde  		= $urlbotonesweb . "/botonasociarocgde.gif";
$botonasociarocgdeinhab		= $urlbotonesweb . "/botonasociarocgdeinhab.gif";

$botonrevisadogde  			= $urlbotonesweb . "/botonrevisadogde.gif";
$botonrevisadogdeinhab		= $urlbotonesweb . "/botonrevisadogdeinhab.gif";

#-----------------------------------------------------------------------------
# ID OPERACION ADMI22
#-----------------------------------------------------------------------------

$op_admi22	= '17878';
1;																			  

