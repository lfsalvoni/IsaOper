#!C:\perl\bin\perl.exe
#-----------------------------------------------------------------------------
# Nombre del módulo: Config
# Ubicación:		 Finanzas
# Descripción: 		 Archivo de configuración del módulo de finanzas de ISA
# Version:			 1.00
# Fecha de Release:	 06/2020
# Autor:			 Luciano Salvoni
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
package Fin::Config;

#-----------------------------------------------------------------------------
# Definición de CGIS
#-----------------------------------------------------------------------------
$cgifinanzas			 = $Std::Config::urlcgibin . "/fin";

#-----------------------------------------------------------------------------
# Definición de URLS
#-----------------------------------------------------------------------------
$urlfinanzas	= '/fin';

#-----------------------------------------------------------------------------
# Definición de Directorios
#-----------------------------------------------------------------------------
$dirfinanzas		= $Std::Config::directorioraiz . "/fin";


$ext_img		= "pdf";

#-----------------------------------------------------------------------------
# Datos de proveedor de independet ship agents
#-----------------------------------------------------------------------------
$cod_provee_isa        = "111200"; ## Proveedor Independent Ship Agents SA.
$provee_nombre_isa    = "INDEPENDENT SHIP AGENTS SA"; ## Proveedor Independent Ship Agents SA.
$cuit_isa            = "30-70813875-0"; ## Proveedor Independent Ship Agents SA.

#-----------------------------------------------------------------------------
# Datos de proveedor de Navijet
#-----------------------------------------------------------------------------
$cod_provee_navi    = "111200"; ## Proveedor Independent Ship Agents SA.
$provee_nombre_navi = "TSOLIS SHIPING AGENCY"; ## Proveedor Independent Ship Agents SA.
$cuit_navi			= "30-70813875-0"; ## Proveedor Independent Ship Agents SA.

#-----------------------------------------------------------------------------
# Datos de proveedor de Cruising
#-----------------------------------------------------------------------------
$cod_provee_cusa    = "111200"; ## Proveedor Independent Ship Agents SA.
$provee_nombre_cusa = "CRUISING USHUAIA"; ## Proveedor Independent Ship Agents SA.
$cuit_cusa			= "33-71857768-9"; ## Proveedor Independent Ship Agents SA.

#-----------------------------------------------------------------------------
# directorios para guardar pdf recibos tango
#-----------------------------------------------------------------------------
$dirtangopdf		= "F:/Tango/recibos/";
$dirmovbcopdf		= "F:/Tango/info_adjunta/";
$dir_rec_tes		= "F:/Tango/tesoreria/recibos/";
$dir_plantillas		= "F:/Tango/tesoreria/plantillas/";
$dir_procesados		= "F:/Tango/tesoreria/procesados/";
$dirisa				= "isa_ar/";
$dirnavi			= "navi/";
$dircusa			= "cusa/";

#-----------------------------------------------------------------------------
# Usuario interfaz
#-----------------------------------------------------------------------------

$user_interfaz = "interfaz";

1;
