#!/usr/bin/perl 
##############################################################################
# Nombre Clase: 	Articulo
# Ubicación:		Ope
# Descripción: 		Administra Articulos
#
# Version:				1.00
# Fecha de Release:		05/09/2007
# Autor:				Diego Arcusin
##############################################################################
package Ope::Articulo;
use strict;

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_articulo		= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $id_articulo ne "" ) {
		$object->getDatosArticulo($id_articulo);
	}
	else {
		$object->inicializoArticulo();
	}

	return $object;
}

sub getDatosArticulo {
	my $object       = shift;
	my $id_articulo = shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT * ";
	$queryst.=" FROM isa_items ";
	$queryst.=" WHERE id_item = " . $id_articulo . " ";

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_item',		   		$query_rec->{'id_item'} );
	$object->setProperty('descripcion', 	  	$query_rec->{'descripcion'} );
	$object->setProperty('id_sub_rubro', 	  	$query_rec->{'id_sub_rubro'} );
	$object->setProperty('id_tipo', 	  		$query_rec->{'id_tipo'} );
	$object->setProperty('id_tipo_facturacion', $query_rec->{'id_tipo_facturacion'} );
	$object->setProperty('id_unidad', 	  		$query_rec->{'id_unidad'} );
	$object->setProperty('forma_calculo',  		$query_rec->{'forma_calculo'} );
	$object->setProperty('formula',  			$query_rec->{'formula'} );
	$object->setProperty('calcula_x_default',  	$query_rec->{'calcula_x_default'} );
	$object->setProperty('cant_x_default',  	$query_rec->{'cant_x_default'} );
	$object->setProperty('id_estado', 		  	$query_rec->{'id_estado'} );

	return 1;
}

sub getDatosArticuloFromTango {
	my $object       = shift;
	my $cod_articulo = shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT isa_items.* ";
	$queryst.=" FROM isa_items, ";
	$queryst.="  " . $Tango::Config::tablaarticulos;	
	$queryst.=" WHERE " . $Tango::Config::campo_cod_articulo . " = '" . $cod_articulo . "' ";
	$queryst.="   AND isa_items.id_item = " . $Tango::Config::tablaarticulos . "." . $Tango::Config::campo_id_articulo;

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_item',		   		$query_rec->{'id_item'} );
	$object->setProperty('descripcion', 	  	$query_rec->{'descripcion'} );
	$object->setProperty('id_sub_rubro', 	  	$query_rec->{'id_sub_rubro'} );
	$object->setProperty('id_tipo', 	  		$query_rec->{'id_tipo'} );
	$object->setProperty('id_tipo_facturacion', $query_rec->{'id_tipo_facturacion'} );
	$object->setProperty('id_unidad', 	  		$query_rec->{'id_unidad'} );
	$object->setProperty('forma_calculo',  		$query_rec->{'forma_calculo'} );
	$object->setProperty('formula',  			$query_rec->{'formula'} );
	$object->setProperty('calcula_x_default',  	$query_rec->{'calcula_x_default'} );
	$object->setProperty('cant_x_default',  	$query_rec->{'cant_x_default'} );
	$object->setProperty('id_estado', 		  	$query_rec->{'id_estado'} );
	$object->setProperty('cod_tango',	   		$cod_articulo );

	return 1;
}

sub getCodTango {
	my $object       = shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT " . $Tango::Config::campo_cod_articulo;
	$queryst.=" FROM " . $Tango::Config::tablaarticulos;
	$queryst.=" WHERE " . $Tango::Config::campo_id_articulo . " = " . $object->getProperty('id_item') . " ";

	my $query_rec = $query->queryrecord($queryst);

	$object->setProperty('cod_tango',	   		$query_rec->{$Tango::Config::campo_cod_articulo} );

	return 1;
}




sub getCodTango {
	my $object       = shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT " . $Tango::Config::campo_cod_articulo;
	$queryst.=" FROM " . $Tango::Config::tablaarticulos;
	$queryst.=" WHERE " . $Tango::Config::campo_id_articulo . " = " . $object->getProperty('id_item') . " ";

	my $query_rec = $query->queryrecord($queryst);

	$object->setProperty('cod_tango',	   		$query_rec->{$Tango::Config::campo_cod_articulo} );

	return 1;
}

sub inicializoArticulo{
	my $object = shift;

	$object->setProperty('id_item',		   		'');
	$object->setProperty('id_sub_rubro', 	  	'');
	$object->setProperty('id_tipo', 	  		'');
	$object->setProperty('id_tipo_facturacion', '');
	$object->setProperty('id_unidad', 	  		'');
	$object->setProperty('descripcion', 	  	'');
	$object->setProperty('calcula_x_default',  	'');
	$object->setProperty('id_estado', 		  	'');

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

sub getGeneraOC {
	my $object = shift;
	my $retorno=0;
	
	if ($object->getProperty('id_tipo_facturacion') eq "OCR"
	   or $object->getProperty('id_tipo_facturacion') eq "OCM" )
		{$retorno=1;}

	return $retorno;
}

sub getModificaPrecioOC {
	my $object = shift;
	my $retorno=0;
	
	if ($object->getProperty('id_tipo_facturacion') eq "OCM" )
		{$retorno=1;}

	return $retorno;
}
sub dependeDeLaOperacion {
	my $object = shift;
	my $retorno=0;
	
	if ($object->getProperty('id_tipo') eq "OP")
		{$retorno=1;}

	return $retorno;
}

sub dependeDelPuerto {
	my $object = shift;
	my $retorno=0;
	
	if ($object->getProperty('id_tipo') eq "PU")
		{$retorno=1;}

	return $retorno;
}

sub precioPorSistema {
	my $object = shift;
	my $retorno=0;
	
	if ($object->getProperty('forma_calculo') eq "SI")
		{$retorno=1;}

	return $retorno;
}

sub getDescUnidad {
	my $object       = shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT * ";
	$queryst.=" FROM isa_unidades ";
	$queryst.=" WHERE id_unidad = '" . $object->getProperty('id_unidad') . "' ";

	my $query_rec = $query->queryrecord($queryst);

	return $query_rec->{'descripcion'};
}

1;
