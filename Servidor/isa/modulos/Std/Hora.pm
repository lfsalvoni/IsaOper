#!C:\perl\bin\perl.exe -w 
##############################################################################
# Nombre de la Clase: 	Hora
# Ubicación:			DigikolStd
# Descripción: 			Valida el formato de la Hora
# Version:				1.00
# Fecha de Release:		23 de Enero de 2006
# Autor:				MMQT
##############################################################################
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
#
package Std::Hora;

use strict;

use CGI;
use CGI::Carp qw(fatalsToBrowser);
use Time::Simple ;
use Std::Config; 


sub new{
	my $class 	 = shift;
	my $hora     = shift;
	my $formato_base = shift;
	
	my $object = {};
		
	bless $object, $class;
	
	if ($hora) {
		$object->setHorario($hora,$formato_base);
		$object->{'hora_valida'}	= "Y";
		$object->{'error'}			= "";
		$object->valido();
	}		
	else	{
	    my $horaST = Time::Simple->new();
		$object->setHoras($horaST->hours);
		$object->setMinutos($horaST->minutes);
		$object->setSegundos($horaST->seconds);
	    $object->{'hora_valida'}	= "Y";
		$object->{'error'}	= "";
		$object->valido();		
	}		

	return $object;
}

sub getHora{ 
	my $object  = shift; 
	my $formato = shift;
	
	my $horaSD = Time::Simple->new($object->getHoras(),$object->getMinutos(),$object->getSegundos());	
	my $retorno = "";

	if (!($object->esValida()))
		{return "";}
		
	if (!$formato)
		{
			$formato = $Std::Config::time_fmt; 
			if (!($formato))
				{$formato="%H:%M:%S";}
		}		
		
	if ($formato eq "DB")
		{
		 $formato = $Std::Config::time_fmt_db; 
		 if (!($formato))
				{$formato="%H:%M:%S";}

		 $retorno = $horaSD->format($formato);
		}						
	else
		{
		 $retorno = $horaSD->format($formato);
		}
	
	return $retorno; 
} 

sub getHoras{ 
	my $object= shift; 

	return $object->{'horas'}; 
} 

sub getMinutos{ 
	my $object= shift; 

	return $object->{'minutos'}; 
} 

sub getSegundos{ 
	my $object= shift; 

	return $object->{'segundos'}; 
} 

sub setHoras{ 
	my $object	= shift; 
	my $horas  	= shift; 

	$object->{'horas'} = $horas;

	return $object->{'horas'}; 
} 

sub setMinutos{ 
	my $object= shift; 
	my $minutos= shift; 

	$object->{'minutos'} = $minutos;

	return $object->{'minutos'}; 
} 

sub setSegundos{ 
	my $object = shift; 
	my $dia    = shift; 

	$object->{'segundos'} = $dia;
	
	return $object->{'segundos'}; 
} 
 
sub setHorario{ 
	my $object			= shift; 
	my $hora			= shift; 
	my $formato_base	= shift; 


	if (!($formato_base))
		{$formato_base = $Std::Config::time_fmt;}
		
	if (!($formato_base))
		{$formato_base="%H:%M";}

	#=== Separo considerando el Formato de Trabajo
	if ($formato_base eq "%H:%M")
		{
		 	$object->setHoras(substr($hora, 0, 2));
			$object->setMinutos(substr($hora, 3, 2));
			$object->setSegundos('00');	
		}
	elsif ($formato_base eq "%H:%M:%S")
		{
		 	$object->setHoras(substr($hora, 0, 2));
			$object->setMinutos(substr($hora, 3, 2));
			$object->setSegundos(substr($hora, 6, 2));
		}
	elsif ($formato_base eq "%H%M")
		{
		 	$object->setHoras(substr($hora, 0, 2));
			$object->setMinutos(substr($hora, 2, 2));
			$object->setSegundos('00');	
		}
	elsif ($formato_base eq "%H%M%S")
		{
		 	$object->setHoras(substr($hora, 0, 2));
			$object->setMinutos(substr($hora, 2, 2));
			$object->setSegundos(substr($hora, 4, 2));
		}
	else
		{
		 	$object->setHoras('');
			$object->setMinutos('');
			$object->setSegundos('');

		    $object->setHoraValida("N"); 
		    $object->setError("Formato de Hora Inválido " . $formato_base . ".");
		}	
	
	return 1;		
} 

sub getError{ 
	my $object= shift; 

	return $object->{'error'}; 
} 
 
sub setError{ 
	my $object= shift; 
	my $error= shift;

	$object->{'error'} = $error;
	
	return $object->{'error'}; 
} 

sub getHoraValida{ 
	my $object= shift; 

	return $object->{'horaValida'}; 
} 

sub setHoraValida{ 
	my $object= shift; 
	my $horaValida= shift;

	$object->{'horaValida'} = $horaValida;
	
	return $object->{'horaValida'}; 
} 

sub valido{
	my $object= shift;

	my $hora 		= $object->getHoras();
	my $minutos 	= $object->getMinutos();
	my $segundos	= $object->getSegundos();

		
	#=== Valido que contenga números
	if (!($hora=~ /^[0-2]?[0-9]$/) or !($minutos =~ /^[0-5]?[0-9]$/) or !($segundos=~ /^[0-5]?[0-9]$/)) {
	    $object->setHoraValida("N"); 
	    $object->setError("La hora recibida es invalida.");
	
	    return '';
	}
	
	#=== Valido que sea razonable Usando Simple Time
	my $hora_valida = Time::Simple->new($hora, $minutos, $segundos);
	
	if (!($hora_valida))
		{
		    $object->setHoraValida("N"); 
	        $object->setError("La hora recibida es invalida.");

		}

	return 1;
}

sub esValida { 
	my $object	= shift; 

	if ($object->getHoraValida() eq "N")
		{return 0;}
	
	return 1;
} 

1;
