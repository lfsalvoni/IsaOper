#!C:\perl\bin\perl.exe -w 

##############################################################################
# Nombre Programa: 	seg_traigodescentidad.cgi
# Ubicación:		Seg
# Descripción: 		Devuelve descripciones para validaciones por Ajax
# Version:			1.00
# Fecha de Release:	31 de Julio de 2006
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
	$mensaje->settemplate($Std::Config::templateajax);
	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Error');
	$mensaje->setcuerpo("Faltan Parametros.");
	$mensaje->mostrar();

	exit 0;
}

print "Content-type: text/html\n\n";
print "<meta http-equiv=\"Content-Type\" content=\"text/html; charset=utf-8\">\n";

my $id_programa="abm-" . $param->getparam("entidad");
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $abm = Seg::ABM->new($conexionbd->conexion(), $usuario, $permisos, $param->getparam("entidad"), 'ajax');
if ($abm->getproperty('id') eq "")
{
	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	$mensaje->settemplate($Std::Config::templateajax);

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Entidad Inexistente');
	$mensaje->setcuerpo("Entidad inexistente: ". $param->getparam("entidad") . " .");
	$mensaje->mostrar();

	$mensaje->settemplate($Std::Config::templateajax);

	exit 0;
}

if ($param->getparam("valor") ne "")
	{
	 my $valor=$abm->traigodescripcion($param->getparam("valor"));
	 $valor=~ s/á/&#225/ig;
	 $valor=~ s/é/&#233/ig;
	 $valor=~ s/í/&#237/ig;
	 $valor=~ s/ó/&#243/ig;
	 $valor=~ s/ú/&#250/ig;

	 $valor=~ s/Á/&#193/ig;
	 $valor=~ s/É/&#201/ig;
	 $valor=~ s/Í/&#205/ig;
	 $valor=~ s/Ó/&#211/ig;
	 $valor=~ s/Ú/&#218/ig;

	 $valor=~ s/ñ/&#241/ig;
	 $valor=~ s/Ñ/&#209/ig;

	 $valor=~ s/ü/&#252/ig;
	 $valor=~ s/Ü/&#220/ig;
	 
	 print $valor;
	}
else
	{print '';}
