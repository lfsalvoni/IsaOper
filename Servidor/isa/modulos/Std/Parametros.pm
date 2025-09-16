#!C:\perl\bin\perl.exe -w 
##############################################################################
# Nombre de la Clase: 	Parametros
# Ubicación:		DigikolStd
# Descripción: 		Devuelve los parámetros de entrada vía GET
# Version:		1.00
# Fecha de Release:	23 de Enero de 2006
# Autor:		Diego Arcusin
##############################################################################
package Std::Parametros;

use strict;

sub new{
	my $class = shift;

	my $object = {};
		
	bless $object, $class;

	my @querystring = split(/&/,$ENV{'QUERY_STRING'});
	foreach my $query(@querystring){

		(my $name,my $value) = split(/=/,$query);
		$value =~ tr/+/ /;
		$value =~ s/%([a-fA-F0-9][a-fA-F0-9])/pack("C", hex($1))/eg;
		$value =~ s/<!--(.|\n)*-->//g;
		$object->{$name}=$value;		
	}
	
	return $object;
}

sub getparam{
	my $object= shift;
	my $clave= shift;
	
	return $object->{$clave};
}


sub setparam{
	my $object= shift;
	my $clave= shift;
	my $valor= shift;
	$object->{$clave}=$valor;
	
	return $object->{$clave};
}

1;
