#!C:\perl\bin\perl.exe 
#-----------------------------------------------------------------------------
# Nombre del módulo: Config
# Ubicación:		 Crew
# Descripción: 		 Archivo de configuración del módulo de Crew Expenses para Navijet
# Version:			 1.00
# Fecha de Release:	 04/10/2020
# Autor:			 Martha Quinteros
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
package Crw::Config;

#-----------------------------------------------------------------------------
# Definición de CGIS
#-----------------------------------------------------------------------------
$cgicrw				= $Std::Config::urlcgibin . "/crw";
$cgiabmtarifVta		= $cgicrw . "/crw_abmTarifarioVta.cgi";
$crw_importar_xlsx 	= $cgicrw . "/crw_importar_xlsx.cgi";
$crw_expenses	 	= $cgicrw . "/crw_expenses.cgi";
$crw_valorisation	= $cgicrw . "/crw_valorisation.cgi";


#-----------------------------------------------------------------------------
# Definición de URLS
#-----------------------------------------------------------------------------
$urlcomprobantes		= '/crw';

#-----------------------------------------------------------------------------
# Definición de Directorios
#-----------------------------------------------------------------------------
$dircomprobantes		= $Std::Config::directorioraiz . "/crw";
#-----------------------------------------------------------------------------
# Definición de Formularios
#-----------------------------------------------------------------------------
$formscomprobantes	 		= $dircomprobantes   . "/plantillas";
$formTarifario 				= $formscomprobantes . "/additemTalonario.html";
$formTarifario2 			= $formscomprobantes . "/additemTalonario2.html";
$formTarifario3				= $formscomprobantes . "/additemTalonario3.html";
$formconstarifavta			= $formscomprobantes . "/constarifavta.html";
$formexpenses				= $formscomprobantes . "/formexpenses.html";
$formtarifainicio			= $formscomprobantes . "/abmtarifa.html";
$formcotizar				= $formscomprobantes . "/formcotizar.html";
$formclone					= $formscomprobantes . "/formclone.html";
$formtarifaVtaView			= $formscomprobantes . "/tarifaview.html";
$formxlsx					= $formscomprobantes . "/formxlsx.html";
$formope					= $formscomprobantes . "/formope.html";
$formope_exp				= $formscomprobantes . "/formope_exp.html";
$formvalorisation			= $formscomprobantes . "/formvalorisation.html";

$dirarchivos		= $Std::Config::directorioraiz . "/imagenes_nav/crw/";
$dirarchivosexcel	= $Std::Config::directorioraiz . "/excels/";


$ext_xlsx		= "xlsx";

#-----------------------------------------------------------------------------
# Ids tarifas
#-----------------------------------------------------------------------------

$imm_remark      = 311;
$imm_non_restric = 308;
$transportation	 = 301;
$visa			 = 299;
$imm_ctt		 = 307;
$imm_errand		 = 310;
$room			 = 296;
$meal			 = 305;
$crw_fee		 = 95;
$trf_delay		 = 312;


#-----------------------------------------------------------------------------
# Ids categorias
#-----------------------------------------------------------------------------

$cat_imm_off    = 1;
$cat_imm_on 	= 2;
$cat_visa_on	= 3;
$cat_trf_on		= 4;
$cat_trf_off	= 5;
$cat_hotel_on	= 6;
$cat_hotel_off	= 7;
$cat_bkp_visas	= 8;
$cat_bkp_all	= 9;

#-----------------------------------------------------------------------------
# Ids clientes
#-----------------------------------------------------------------------------

$rccl = 4; ##Royal
$nclh = 6; ##Norwegian
$ssea = 5; ##silver sea ltd

#-----------------------------------------------------------------------------
# Ids routes
#-----------------------------------------------------------------------------

$trf_xtr_pax	= 32;				  
1;																			  

