#!C:\perl\bin\perl.exe -w 
#-----------------------------------------------------------------------------
# Nombre del módulo: CONFIG
# Ubicación:		 Seg
# Descripción: 		 Archivo de configuración del módulo de Seguridad
# Version:			 1.00
# Fecha de Release:	 22 de abril de 2006
# Autor:			 Diego Arcusin
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
package Seg::Config;

#-----------------------------------------------------------------------------
# Definición de CGIS
#-----------------------------------------------------------------------------
$cgiseguridad		= $Std::Config::urlcgibin . "/seg";
$cgilogin			= $cgiseguridad . "/seg_login.cgi";
$cgiingresa			= $cgiseguridad . "/seg_ingresa.cgi";
$cgiabmgen			= $cgiseguridad . "/seg_abmgen.cgi";
$cgipreferencias	= $cgiseguridad . "/seg_preferencias.cgi";
$cgiusuariosucursal	= $cgiseguridad . "/seg_usuariosucursal.cgi";

#-----------------------------------------------------------------------------
# Definición de URLS
#-----------------------------------------------------------------------------
$urlseguridad	= '/seg';
$urlgrafs 		= $urlseguridad . '/grafs';
$urlbotones		= $urlgrafs . '/botones';

#-----------------------------------------------------------------------------
# Definición de Directorios
#-----------------------------------------------------------------------------
$dirseguridad			= $Std::Config::directorioraiz . "/seg";
$dirscripts				= $dirseguridad . "/scripts/";

#-----------------------------------------------------------------------------
# Definición de Template (Plantillas) de Pantallas
#-----------------------------------------------------------------------------
$tempsseguridad			= $dirseguridad . "/plantillas";
$templatebase			= $tempsseguridad . "/base.html";
$templatehelppopup		= $tempsseguridad . "/basehelppopup.html";

#-----------------------------------------------------------------------------
# Definición de Formularios
#-----------------------------------------------------------------------------
$formsseguridad			= $dirseguridad . "/plantillas";
$formlogin				= $formsseguridad . "/login.html";
$formhome				= $formsseguridad . "/home.html";
$formabmgenerico		= $formsseguridad . "/abmgenerico.html";
$baseabmgenerico		= $formsseguridad . "/baseabmgenerico.html";
$formpreferencias		= $formsseguridad . "/preferencias.html";
$formusuariosucursal	= $formsseguridad . "/usuariosucursal.html";

#-----------------------------------------------------------------------------
# Definición de Templates (Plantillas) de Emails
#-----------------------------------------------------------------------------
$tempsmailseguridad		= $Std::Config::directorioraiz . "/tempmails";
$tempemailaltafiesta	= $tempsmailseguridad . "/nuevafiesta.txt";


#-----------------------------------------------------------------------------
# BOTONES
#-----------------------------------------------------------------------------
$botonagregargde  		= $urlbotones . "/botagregargde.gif";
$botonagregargdeinhab	= $urlbotones . "/agregarnohabilit.gif";
$botoneditargde  		= $urlbotones . "/boteditargde.gif";
$botoneditargdeinhab	= $urlbotones . "/editarnohabilit.gif";
$botoneditarinhab		= $urlbotones . "/iconoeditarnohabilit.gif";
$botoneliminargdeinhab	= $urlbotones . "/borrarnohabilit.gif";
$botoneliminargde  		= $urlbotones . "/boteliminargde.gif";
$botoneliminarinhab		= $urlbotones . "/boteliminarinhab.gif";
$botonconsultargde		= $urlbotones . "/botconsultargde.gif";
$botonimprimirgde 		= $urlbotones . "/botimprimirgde.gif";
$botoneliminar 			= $urlbotones . "/borrar.gif";
$botonconsultar  		= $urlbotones . "/consultar.gif";
$botoneditar  			= $urlbotones . "/editar.gif";
$botondevolver			= $urlbotones . "/devolver.gif";
$botondevolvergde  		= $urlbotones . "/botondevolvergde.gif";
$botondevolvergdeinhab	= $urlbotones . "/botondevolvergdenohabilit.gif";


#-----------------------------------------------------------------------------
# OTROS
#-----------------------------------------------------------------------------
$headermenu			= $dirscripts . "/headermenu.txt";
$headermenudefault	= $dirscripts . "/headermenudefault.txt";
$grupomenu			= $dirscripts . "/grupomenu.txt";
$itemmenu			= $dirscripts . "/itemmenu.txt";
$footermenu			= $dirscripts . "/footermenu.txt";

1;
