#!/usr/bin/perl

##############################################################################
# Nombre Programa: 	std_popuphelp.cgi
# Ubicación:		std
# Descripción: 		Genera un listado con los código y descripciones
#					Devuelve el código del elemento seleccionado
# Version:			1.00
# Fecha de Release:	2 de Junio de 2006
# Autor:			Diego Arcusin
##############################################################################

##############################################################################
# Comienzo el programa
##############################################################################
use strict;

##############################################################################
# Incluyo Clases
##############################################################################
use Std::Config;
use Std::BD;
use Std::Parametros;
use Std::Forms;
use Std::Template;
use Std::Encripto;
use Std::PopUpHelpEntidad;

use Seg::Config;
use Seg::Usuario;
use Seg::ABM;
use Seg::Permisos;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion('1');

my $param = Std::Parametros->new();

my $ventana = Std::PopUpHelpEntidad->new($conexionbd->conexion(),$param->getparam("entidad"));

my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

$mensaje->setusuario($usuario);
$mensaje->settemplate($Std::Config::templatehelppopup);
$mensaje->settitulo('');
$mensaje->setcuerpo($ventana->gethtml());
$mensaje->mostrar();

