#!C:\perl\bin\perl.exe -w 
##############################################################################
# Nombre de la Clase: 	Forms
# Ubicación:			DigikolStd
# Descripción: 			Devuelve los parámetros de entrada vía POST
# Version:				1.00
# Fecha de Release:		23 de Enero de 2006
# Autor:				Diego Arcusin
##############################################################################
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
#	new: 		Descripción: Método Constructor
#				Parámetros:	1 Opcional) No html (acepta código HTML)
#										1) Permite el código
#										0) No permite (Valor Default)
#				Retorna:	Referencia al Objeto.
#
#	getfield: 	Descripción: Trae el valor de un campo
#				Parámetros:	1) Nombre del campo a devolver
#				Retorna:	Devuelve el valor para ese campo.
#
#	setfield: 	Descripción: Setea el valor de un campo
#				Parámetros:	1) Nombre del campo a setear
#							2) Valor del campo a setear
#				Retorna:	Devuelve el valor para ese campo ya seteado.
#
package Std::Forms;

use strict;

use CGI;
use CGI::Carp qw(fatalsToBrowser);

sub new{
	my $class 	 = shift;
	my $nohtml	 = shift;

	my $object = {};
		
	bless $object, $class;
	
	read(STDIN, my $buffer, $ENV{'CONTENT_LENGTH'});
	my @pairs = split(/&/, $buffer);
	my $aux = "";
	        
	foreach my $pair (@pairs) {
	        (my $name, my $value) = split(/=/, $pair);
	        $value =~ tr/+/ /;
	        $value =~ s/'/´/;
	        $value =~ s/%([a-fA-F0-9][a-fA-F0-9])/pack("C", hex($1))/eg;
	        $value =~ s/<br>/\n/ig;
	        if ($nohtml eq 1) {
	                $value =~ s/<([^>]|\n)*>//g;
	                $value =~ s/<//g;
	                $value =~ s/>//g;
	        }
	        $value =~ s/\n/<br>/ig;
	        $value =~ s/'/´/ig;
	        $value =~ s/"//ig;
	        
	        # Se agrega para campos de seleccion multiple
	        
	        $object->setfield($name,$value);						
	}
	
	return $object;
}

sub getfield{
	my $object= shift;
	my $clave= shift;

	return $object->{$clave};
}

sub setfield{
	my $object= shift;
	my $clave= shift;
	my $valor= shift;
	
	my $aux = "";
	
    # Se agrega para campos de seleccion multiple
    if ( exists $object->{$clave}) 
    	{
         $aux = $object->{$clave} . "," . $valor;
		 $object->{$clave} = $aux;
		} 
	else 
		{$object->{$clave} = $valor;}
	
	return $object->{$clave};
}

1;
