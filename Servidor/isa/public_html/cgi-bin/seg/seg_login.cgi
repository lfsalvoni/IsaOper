#!c:/Perl/bin/perl.exe

##############################################################################
# Nombre Programa: 	seg_login.cgi
# Ubicación:		Seg
# Descripción: 		Muestro pantalla de Login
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

use Seg::Config;
use Seg::Mensaje;

my $conexionbd = Std::BD->conecto(); 

my $templateform = Std::Template->new();	
$templateform->setruta($Seg::Config::formlogin);
$templateform->setheaderhtml(0);

my $pantallaform;

$pantallaform->{'action_form'} 	= $Seg::Config::cgiingresa;
$templateform->setcampos($pantallaform);


my $pantallabase = Seg::Mensaje->new($conexionbd->conexion());

$pantallabase->settitulo('Ingreso al Sistema');
$pantallabase->setcuerpo($templateform->parsear());
$pantallabase->mostrar();
