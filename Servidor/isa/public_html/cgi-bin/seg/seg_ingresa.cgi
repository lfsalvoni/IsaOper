#!C:\perl\bin\perl.exe -w 

##############################################################################
# Nombre Programa: 	seg_ingresa.cgi
# Ubicación:		Seg
# Descripción: 		Procesa la autenticación del usuario y muestra la página
#					principal
# Version:			1.00
# Fecha de Release:	7 de Mayo de 2006
# Autor:			Diego Arcusin
##############################################################################

##############################################################################
# Comienzo el programa
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

##############################################################################
# Incluyo Clases
##############################################################################
use Std::Config;
use Std::BD;
use Std::Parametros;
use Std::Forms;
use Std::Template;
use Std::Encripto;
use CGI::Carp qw(fatalsToBrowser);

use Seg::Config;
use Seg::Usuario;
use Seg::Preferencias;
use Seg::Mensaje;
use Seg::Programa;

#print "Content-type: text/html\n\n";
#print "Testing:\n\n";

my $conexionbd = Std::BD->conecto(); 

my $autentico = Std::Forms->new();

if ($autentico->getfield("usuario") eq "")
	{
	 my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	 
	 $mensaje->settitulo('El Usuario es nulo');
	 $mensaje->setcuerpo("<br>No ha ingresado el usuario.");
	 $mensaje->mostrar();
	 exit;
	}

if ($autentico->getfield("password") eq "")
	{
	 my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	 
	 $mensaje->settitulo('El Password es nulo');
	 $mensaje->setcuerpo("<br>No ha ingresado el password.");
	 $mensaje->mostrar();
	 exit;
	}

#$tipoautenticacion="SINCOOKIE";
#if (($autentico->getfield("usuario") eq "") && ($autentico->getfield("password") eq ""))
#	{$tipoautenticacion="";}

my $usuario = Seg::Usuario->new($conexionbd->conexion(),$autentico->getfield("usuario"));

my $pwdencriptado= Std::Encripto->new($conexionbd->conexion(), $autentico->getfield("password"));

if ($usuario->getcampo('deleted'))
{
	 my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	 
	 $mensaje->settitulo('Usuario deshabilitado');
	 $mensaje->setcuerpo("<br>El usuario " . $usuario->getcampo('id_usuario') . " ha sido dado de baja<br>Por favor, comuniquese con la administracion.");
	 $mensaje->mostrar();
	 exit;

}

if (not($usuario->autentico($pwdencriptado->getencriptado())))
	{
	 my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	 
	 $mensaje->settitulo('Se ha producido un error durante la autenticación');
	 $mensaje->setcuerpo("<br>Los datos ingresados son incorrectos<br>Por favor, verifíquelos e intente nuevamente.");
	 $mensaje->mostrar();
	 exit;
	}

$usuario->grabosesion();

my $templateform = Std::Template->new();	
$templateform->setruta($Seg::Config::formhome);
$templateform->setheaderhtml(0);

my $pantallaform;
my $pantallahome ="";

$templateform->setcampos($pantallaform);

my $pantallabase = Seg::Mensaje->new($conexionbd->conexion());

my $preferencias = Seg::Preferencias->new($conexionbd->conexion(),$usuario->getcampo('id_usuario'));
if ($preferencias->getcampo('prog_startup') ne "")
	{
		my $programa = Seg::Programa->new($conexionbd->conexion(),$preferencias->getcampo('prog_startup'));
		if ($programa->getcampo('url') ne "")
			{
				$pantallahome.="<script language=\"javascript\">\n";
				$pantallahome.="	setTimeout(\"window.location =('" . $Std::Config::urlcgibin . $programa->getcampo('url') . "')\",0)\n";
				$pantallahome.="</script>\n";
				$pantallahome.="<p class=\"titulonormalnegro\">Redireccionando automáticamente a: " . $programa->getcampo('desc_programa') . "</p>\n";
			}
	}

$pantallahome.=$templateform->parsear();

$pantallabase->setusuario($usuario);
$pantallabase->settitulo('Bienvenidos al Sistema');
$pantallabase->setcuerpo($pantallahome);
$pantallabase->mostrar();

exit 0;
