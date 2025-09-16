#!C:\perl\bin\perl.exe -w 
##############################################################################
# Nombre de la Clase: 	Número
# Ubicación:			DigikolStd
# Descripción: 			Funciones varias para Números
# Version:				1.00
# Fecha de Release:		20 de Agosto de 2007
# Autor:				MMQT
##############################################################################
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
#
package Std::Numero;
use strict;
use POSIX qw(ceil floor);

sub new{
	my $class 	 	 = shift;
	my $numero		= shift;
	
	my $object = {};
		
	bless $object, $class;
	
	if ($numero) 
		{$object->{'valor'}	= $numero;}	
	else
		{$object->{'valor'}	= 0;}	
		
	return $object;
}

sub FormatoNumero{ 
	my $object	= shift; 
	my $tipo	= shift;
	my $decimales	= shift;
	
	if (!($decimales))
		{$decimales = $Std::Config::cantdecimales;}
	
	my $retorno = "";

	if ($tipo eq 'ENTERO')
		{$retorno=$object->getParteEntera()}
	elsif ($tipo eq 'DECIMALES')
		{$retorno=int ($object->getParteDecimal() * (10 ** $decimales)) / (10 ** $decimales)}
	elsif ($tipo eq 'MONEDA')
		#{$retorno='$ ' . (int ($object->{'valor'} * (10 ** $decimales)) / (10 ** $decimales));}
		{$retorno = sprintf("\$%." . $decimales . "f", $object->{'valor'});}
	elsif ($tipo eq 'PORCENTAJE')
		{$retorno=(int($object->{'valor'} * 100 * (10 ** $decimales)) / (10 ** $decimales)) . " %";}
	else
		{$retorno = sprintf("\%." . $decimales . "f", $object->{'valor'});}
			
	return $retorno; 
} 

sub CerosIzquierda{ 
	my $object			= shift; 
	my $total_digitos	= shift;
	
	if (!($total_digitos))
		{$total_digitos = 8;}

	my $cadena_formato='%0' . $total_digitos . 'd';
	
	my $retorno = sprintf($cadena_formato, $object->{'valor'});
			
	return $retorno; 
} 

sub ceiling{ 
	my $object	= shift; 

	return ceil($object->getNumero());
} 

sub getNumero{ 
	my $object= shift; 
	
	return $object->{'valor'};
} 

sub getParteEntera{ 
	my $object= shift; 
	
	return int($object->{'valor'});
} 

sub getParteDecimal{ 
	my $object= shift; 
	
	return $object->{'valor'} - int($object->{'valor'});
} 

sub esEntero{ 
	my $object	= shift; 

	if ($object->getNumero() == $object->getParteEntera())
		{return 1;}
	
	return 0;
} 

sub esNatural{ 
	my $object	= shift; 

	if (($object->getNumero() > 0) && $object->esEntero())
		{return 1;}
	
	return 0;
} 

sub esNaturalCero{ 
	my $object	= shift; 

	if (($object->getNumero() >= 0) && $object->esEntero())
		{return 1;}
	
	return 0;
} 

1;
