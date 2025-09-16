#!/usr/bin/perl 
##############################################################################
# Nombre Clase: 	TipoCambio
# Ubicación:		Ope
# Descripción: 		Administra el Tipo de Cambio
#
# Version:				1.00
# Fecha de Release:		05/09/2007
# Autor:				Diego Arcusin
##############################################################################
package Ope::TipoCambio;
use strict;

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $fecha			= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );


	my $obj_fecha = Std::Fecha->new($fecha); #Incializo Objeto fecha con Fecha Parametrizada o Nulo (Fecha del Día)


	if (!($obj_fecha->esValida()))
	 	{$obj_fecha = Std::Fecha->new();}
	 		
    # Busco la última cotización a la fecha recibida

	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.= $obj_fecha->getSqlServerSelect('fecha', 'fecha') . ", ";
	$queryst.=" tipo_cambio ";
	$queryst.=" FROM isa_tipo_cambio ";
	$queryst.=" WHERE fecha = ( SELECT MAX(fecha) FROM isa_tipo_cambio ";
	$queryst.=" WHERE fecha <= '" . $obj_fecha->getFecha('DB') . "' ) ";

	$Std::Config::debugging_digikol->ShowOnDebug('Antes Query: ' . $queryst . '<br>');

	my $query		= Std::Query->new($object->{'CONEXION'});
	my $query_rec = $query->queryrecord($queryst);

	$Std::Config::debugging_digikol->ShowOnDebug('Despues Query: ' . $queryst . '<br>');

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('fecha',		   		$query_rec->{'fecha'} );
	$object->setProperty('tipo_cambio', 	  	$query_rec->{'tipo_cambio'} );
	$object->setProperty('fecha_pedida', 	  	$fecha );

	if ($object->getProperty('tipo_cambio') eq "")
		{$object->setProperty('tipo_cambio', 	  	3 );}
	
	return $object;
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
