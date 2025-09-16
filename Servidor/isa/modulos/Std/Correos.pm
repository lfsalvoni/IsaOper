#!C:\perl\bin\perl.exe -w 
##############################################################################
# Nombre de la Clase: 	Correos
# Ubicación:		DigikolStd
# Descripción: 		Devuelve los parámetros de entrada vía POST
# Version:		1.00
# Fecha de Release:	23 de Enero de 2006
# Autor:		Diego Arcusin
##############################################################################
package Std::Correos;

use strict;

sub new{
	my $class 	 = shift;

	my $object = {};
		
	bless $object, $class;
	
	return $object;
}

sub setremitente{
	my $object= shift;
	my $valor= shift;
	
	$object->{'REMITENTE'}=$valor;
	
	return $object->{'REMITENTE'};
}

sub getremitente{
	my $object= shift;
	my $valor= shift;
	
	return $object->{'REMITENTE'};
}

sub setasunto{
	my $object= shift;
	my $valor= shift;
	
	$object->{'ASUNTO'}=$valor;
	
	return $object->{'ASUNTO'};
}

sub getasunto{
	my $object= shift;
	my $valor= shift;
	
	return $object->{'ASUNTO'};
}

sub setcuerpo{
	my $object= shift;
	my $valor= shift;
	
	$object->{'CUERPO'}=$valor;
	
	return $object->{'CUERPO'};
}

sub getcuerpo{
	my $object= shift;
	my $valor= shift;
	
	return $object->{'CUERPO'};
}

sub setdestinatario{
	my $object= shift;
	my $valor= shift;
	
	$object->{'DESTINATARIO'}=$valor;
	
	return $object->{'DESTINATARIO'};
}

sub getdestinatario{
	my $object= shift;
	my $valor= shift;
	
	return $object->{'DESTINATARIO'};
}

sub setremitente{
	my $object= shift;
	my $valor= shift;
	
	$object->{'REMITENTE'}=$valor;
	
	return $object->{'REMITENTE'};
}

sub getremitente{
	my $object= shift;
	my $valor= shift;
	
	return $object->{'REMITENTE'};
}

sub enviar{
	my $object= shift;

	open(MAIL, "|$Std::Config::mailprog -t");
	print MAIL "To: " . $object->getdestinatario() . "\n";
	print MAIL "From: " . $object->getremitente() . "\n";
	print MAIL "Subject: " . $object->getasunto() . "\n";
	print MAIL $object->getcuerpo() . "\n";
	close(MAIL);

	return 1;
}

1;
