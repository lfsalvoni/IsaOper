#!C:\perl\bin\perl.exe
##############################################################################
# Nombre Programa: 	seg_logout.cgi
# Ubicación:		Seg
# Descripción: 		Cierra la sesión del usuario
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
use Std::Template;
use CGI::Carp qw(fatalsToBrowser);

use Seg::Config;
use Seg::Usuario;
use Seg::Mensaje;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());

$usuario->setcampo('usuario','');
$usuario->setcampo('password','');

$usuario->grabosesion();

my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
 
$mensaje->settemplate($Seg::Config::templatebase);
$mensaje->settitulo('Usted ya fue desconectado del Sistema');
$mensaje->setcuerpo("Usted ya fue desconectado del sistema.");
$mensaje->mostrar();
exit;
