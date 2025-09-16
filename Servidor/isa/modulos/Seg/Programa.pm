#!C:\perl\bin\perl.exe -w 
##############################################################################
# Nombre Clase: 	Programa
# Ubicación:		Seg
# Descripción: 		Administra los Programas del Sistema
# Version:			1.00
# Fecha de Release:	20 de Agosto de 2006
# Autor:			Diego Arcusin
##############################################################################
package Seg::Programa;


use strict;

use Seg::Config;

sub new{
	my $class		= shift;
	my $object 		= {};
	my $conexion	= shift;
	my $cod_programa	= shift;
	
	bless $object, $class;
	
	
	$object->setcampo('CONEXION', $conexion);

	if ($cod_programa ne "") 
	  {
		my $query = Std::Query->new($conexion);

		$query->queryrecord("SELECT * FROM seg_programas WHERE cod_programa = '$cod_programa'");		

		$object->asignocampos($query->getdatos());
	  }

	return $object;
}

sub getcampo{
	my $object= shift;
	my $campo= shift;
	
	return $object->{$campo};
}

sub setcampo{
	my $object= shift;
	my $campo= shift;
	my $valor= shift;

	$object->{$campo}=$valor;
	
	return $object->{$campo};
}

sub asignocampos{
	my $object		= shift;
	my $datosprograma= shift;

	#=======================================	
	# Asigno Datos auxiliares para uso interno
	#=======================================	
	$object->setcampo('id_ori', $datosprograma->{'cod_programa'});

	$object->setcampo('cod_programa', $datosprograma->{'cod_programa'});
	$object->setcampo('cod_modulo', $datosprograma->{'cod_modulo'});
	$object->setcampo('cod_tipo_programa', $datosprograma->{'cod_tipo_programa'});
	$object->setcampo('desc_programa', $datosprograma->{'desc_programa'});
	$object->setcampo('url', $datosprograma->{'url'});

	return;
}

1;
