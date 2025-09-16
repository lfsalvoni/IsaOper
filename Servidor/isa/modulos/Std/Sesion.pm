#!C:\perl\bin\perl.exe -w 
##############################################################################
# Nombre de la Clase: 	Sesion
# Ubicación:			DigikolStd
# Descripción: 			Administra sesiones de usuarios
# Version:				1.00
# Fecha de Release:		31 de Enero de 2006
# Autor:				Diego Arcusin
##############################################################################
package Std::Sesion;

use strict;

use Std::Cookie;

sub new{
	my $class = shift;
	my $duracion = shift;

	my $object = {};

	bless $object, $class;
	
	$object->{'DURACION'}=$duracion;	

	return $object;
}

sub set{
	my $object 	= shift;
	my $valores	=  shift;

	my $cookies= Std::Cookie->new(); 

	my $sseahora=time;
	$object->{'vtocookie'}=$sseahora+$object->{'DURACION'}*60;

	$cookies->set('VTOCOOKIE',$object->{'vtocookie'});

	foreach my $clave (keys %$valores)
	  	{$cookies->set($clave,$valores->{$clave});}

	return $object;
}


sub get{
	my $object 	= shift;

	my $cookies= Std::Cookie->new(); 

	my $sseahora=time;
	
	my $valores=$cookies->get();

	if ($valores->{'VTOCOOKIE'} ge $sseahora)
		{
		 $object->{'vtocookie'}=$sseahora+$object->{'DURACION'}*60;
		 $cookies->set('VTOCOOKIE',$object->{'vtocookie'});
		}
	else
		{
		 $valores->{'usuario'}="";
		 $valores->{'password'}="";		 
		}
		
	return $valores;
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
