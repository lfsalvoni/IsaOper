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
package Cnt::Config;

#-----------------------------------------------------------------------------
# Definición de CGIS
#-----------------------------------------------------------------------------
$cgicontenedores		= $Std::Config::urlcgibin . "/cnt";
$cgiabmcontenedores		= $cgicontenedores . "/cnt_abmcontenedores.cgi";
$cgiliscontenedores		= $cgicontenedores . "/cnt_liscontenedores.cgi";
$cgilismovimientos		= $cgicontenedores . "/cnt_lismovimientos.cgi";
$cgicargamovimientos	= $cgicontenedores . "/cnt_cargamovimientos.cgi";
$cgigenerarexcels		= $cgicontenedores . "/cnt_generaexcels.cgi";
$cgiimportador			= $cgicontenedores . "/cnt_importador.cgi";
$cgilisbookings			= $cgicontenedores . "/cnt_lisbookings.cgi";
$cgibookings			= $cgicontenedores . "/cnt_bookings.cgi";
$cgiliscontgerenciales  = $cgicontenedores . "/cnt_liscontgerenciales.cgi";
#-----------------------------------------------------------------------------
# Definición de URLS
#-----------------------------------------------------------------------------
$urlcontenedores		= '/cnt';

#-----------------------------------------------------------------------------
# Definición de Directorios
#-----------------------------------------------------------------------------
$dircontenedores		= $Std::Config::directorioraiz . "/cnt";

#-----------------------------------------------------------------------------
# Settings para carpeta de archivos excels
#-----------------------------------------------------------------------------
$dirarchivosexcel			= $Std::Config::directorioraiz . "/excels/";
$dirarchivoscontenedores	= $Std::Config::directorioraiz . "/archivos_containers/mov_automaticos/";
#-----------------------------------------------------------------------------
# Definición de Template (Plantillas) de Pantallas
#-----------------------------------------------------------------------------
$tempscontenedores			= $dircontenedores . "/plantillas";

#-----------------------------------------------------------------------------
# Definición de Formularios
#-----------------------------------------------------------------------------
$formscontenedores	 = $dircontenedores   . "/plantillas";
$formabmcontenedor	 = $formscontenedores . "/abmcontenedores.html";
$formliscontenedores = $formscontenedores . "/liscontenedores.html";
$formcargamov 		= $formscontenedores . "/formcargamov.html";
$formcargamovcont	= $formscontenedores . "/formcargamovcont.html";
$formabmbookings	= $formscontenedores . "/formabmbookings.html";
$formlisbookings	= $formscontenedores . "/lisbookings.html";
$formlismovimientos	= $formscontenedores . "/lismovimientos.html";
$formcargaarchivos	= $formscontenedores . "/cargararchivomov.html";
$formliscontgerenciales	= $formscontenedores . "/liscontgerenciales.html";
$linea = 1;
$id_cargo_generico	= 0;
$id_type_generico	= 0;
$id_estado_generico	= 4;
1;
