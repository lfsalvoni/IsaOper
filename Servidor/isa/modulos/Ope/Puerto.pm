#!/usr/bin/perl 
##############################################################################
# Nombre Clase: 	Puerto
# Ubicación:		Ope
# Descripción: 		Administra Puertos
#
# Version:				1.00
# Fecha de Release:		05/09/2007
# Autor:				Diego Arcusin
##############################################################################
package Ope::Puerto;
use strict;
use Std::Numero;

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_puerto		= shift;	

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ($id_puerto ne "") {
		$object->getDatospuerto($id_puerto);
	}
	else {
		$object->inicializopuerto();
	}

	return $object;
}

sub getDatospuerto {
	my $object       = shift;
	my $id_puerto = shift;
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT * ";
	$queryst.=" FROM isa_puertos ";
	$queryst.=" WHERE id_puerto = '" . $id_puerto . "' ";

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_puerto',		$query_rec->{'id_puerto'} );
	$object->setProperty('categoria', 	  	$query_rec->{'categoria'} );
	$object->setProperty('descripcion', 	$query_rec->{'descripcion'} );
	$object->setProperty('costa', 	  		$query_rec->{'costa'} );
	$object->setProperty('toll_section', 	$query_rec->{'toll_section'} );
	$object->setProperty('remolques_in', 	$query_rec->{'remolques_in'} );
	$object->setProperty('remolques_out', 	$query_rec->{'remolques_out'} );
	$object->setProperty('id_estado', 		$query_rec->{'id_estado'} );
	$object->setProperty('tipo_calculo', 	$query_rec->{'tipo_calculo'} );
	$object->setProperty('id_pais', 		$query_rec->{'id_pais'} );
	$object->setProperty('cod_tango', 		$query_rec->{'cod_tango'} );
	$object->setProperty('id_grupo', 		$query_rec->{'id_grupo'} );
	$object->setProperty('descrip_general',	$query_rec->{'descrip_general'} );

	return 1;
}

sub inicializopuerto{
	my $object = shift;

	$object->setProperty('id_puerto',		"" );
	$object->setProperty('categoria', 	  	"" );
	$object->setProperty('descripcion', 	"" );
	$object->setProperty('costa', 	  		"" );
	$object->setProperty('toll_section', 	"" );
	$object->setProperty('remolques_in', 	"" );
	$object->setProperty('remolques_out', 	"" );
	$object->setProperty('id_estado', 		"" );
	$object->setProperty('tipo_calculo', 	"" );
	$object->setProperty('id_pais', 		"" );
	$object->setProperty('cod_tango', 		"" );
	$object->setProperty('id_grupo', 		"" );
	$object->setProperty('descrip_general', "" );

	return 1;
}

sub getProperty {
	my $object = shift;
	my $campo  = shift;

	return $object->{$campo};
}

sub setProperty {
	my $object = shift;
	my $campo  = shift;
	my $valor  = shift;
	$object->{$campo} = $valor;
	return $object->{$campo};
}

1;
