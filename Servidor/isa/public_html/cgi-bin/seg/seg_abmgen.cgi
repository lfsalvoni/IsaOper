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

use Seg::Config;
use Seg::Mensaje;
use Seg::Usuario;
use Seg::ABM;
use Seg::Permisos;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $param = Std::Parametros->new();
if ($param->getparam("entidad") eq "") 
{
	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Parametro inexistente');
	$mensaje->setcuerpo("El parámetro entidad está en blanco.");
	$mensaje->mostrar();

	exit 0;
}

#print "Content-type: text/html\n\n";

my $id_programa="abm-" . $param->getparam("entidad");
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

if ($param->getparam("action") eq "")
	{$param->setparam("action","default");}
	
my $abm = Seg::ABM->new($conexionbd->conexion(), $usuario, $permisos, $param->getparam("entidad"), $param->getparam("tipo"));
if ($abm->getproperty('id') eq "")
{
	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Entidad Inexistente');
	$mensaje->setcuerpo("La Entidad recibida: ". $param->getparam("entidad") . " no existe. Por favor, contáctese con el administrador del sistema.");
	$mensaje->mostrar();

	exit 0;
}

my $formulario = Std::Forms->new();

$abm->procesoaccion($param->getparam("action"), $formulario, $param->getparam("valorclave"), $param->getparam("tipo"));
