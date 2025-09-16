#!C:\perl\bin\perl.exe -w 
#-----------------------------------------------------------------------------
# Nombre de la Clase: 	Encripto
# Ubicación:			Std
# Descripción: 			Encripta una cadena
# Version:				1.00
# Fecha de Release:		02 de Marzo de 2006
# Autor:				Diego Arcusin
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
#	new: 		Descripción: Método Constructor
#				Parámetros:	Objeto de Conexión a la Base de Datos
#							Cadena a encriptar
#				Retorna:	Cadena Encriptada
#
package Std::Encripto;

use strict;

use CGI;
use DBI;
use Std::Config;
use Std::Query;
use CGI::Carp qw(fatalsToBrowser);
use Crypt::Lite;

sub new{
	my $class= shift;
	my $object = {};
	my $conexion = shift;
	my $cadena = shift;

	bless $object, $class;

	my $cipher = Crypt::Lite->new( debug => 0 );

	$object->{'cipher'} = $cipher;
	$object->{'LLAVE'} = "llavededigikol";
	
	if ($cadena ne "")
		{$object->setoriginal($cadena);}
	else
		{$object->setoriginal("");}

	return $object;	
}

sub setoriginal{
	my $object= shift;
	my $cadena= shift;
	my $cipher = $object->{'cipher'};
	
	$object->{'original'} = $cadena;
	$object->{'encriptado'} = $cipher->encrypt($cadena, $object->{'LLAVE'});

	return $object->{'encriptado'};
}

sub setencriptado{
	my $object= shift;
	my $cadena= shift;
	my $cipher = $object->{'cipher'};
	
	$object->{'encriptado'} = $cadena;
	$object->{'original'} = $cipher->decrypt($cadena, $object->{'LLAVE'});

	return $object->{'original'};
}

sub getoriginal{
	my $object= shift;
	
	return $object->{'original'};
}

sub getencriptado{
	my $object= shift;
	
	return $object->{'encriptado'};
}

sub encripto{
	my $object= shift;
	my $cadena= shift;

	return $object->{'encriptado'};
}

1;