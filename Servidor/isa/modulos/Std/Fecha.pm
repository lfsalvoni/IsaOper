#!C:\perl\bin\perl.exe -w 
##############################################################################
# Nombre de la Clase: 	Fecha
# Ubicación:			DigikolStd
# Descripción: 			Valida el formato de la fecha
# Version:				1.00
# Fecha de Release:		23 de Enero de 2006
# Autor:				MMQT
##############################################################################
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
#
package Std::Fecha;

use strict;

use Date::Simple('date','today','ymd');

sub new{
	my $class 	 = shift;
	my $fecha        = shift;
	my $formato_base = shift;
	 
	my $object = {};
		
	bless $object, $class;
	
	if ($fecha) {
	
		$object->setFecha($fecha,$formato_base);
		$object->{'fecha_valida'}	= "Y";
		$object->{'error'}		= "";
		$object->valido();
	}		
	else	{
	    my $fechaSD = Date::Simple->new();
		$object->setAnio($fechaSD ->format("%Y"));
		$object->setMes($fechaSD ->format("%m"));
		$object->setDia($fechaSD ->format("%d"));
	    $object->{'fecha_valida'}	= "Y";
		$object->{'error'}	= "";
		$object->valido();		
	}		
		
	return $object;
}

sub getFecha{ 
	my $object  = shift; 
	my $formato = shift;
	
	my $fechaSD = Date::Simple::ymd($object->getAnio(),$object->getMes(),$object->getDia());	
	my $retorno = "";

	if (!($object->esValida()))
		{return "";}
		
	if (!$formato)
		{
			$formato = $Std::Config::date_fmt; 
			if (!($formato))
				{$formato="%d-%m-%Y";}
		}		
		
	if ($formato eq "DB")
		{
		 $formato = $Std::Config::date_fmt_db; 
		 if (!($formato))
				{$formato="%Y-%m-%d";}

		 $retorno = $fechaSD->strftime($formato);
		}						
	else
		{
		 $retorno = $fechaSD->strftime($formato);
		}
	
	return $retorno; 
} 

sub getAnio{ 
	my $object= shift; 

	return $object->{'anio'}; 
} 

sub getMes{ 
	my $object= shift; 

	return $object->{'mes'}; 
} 

sub getDia{ 
	my $object= shift; 

	return $object->{'dia'}; 
} 

sub setAnio{ 
	my $object= shift; 
	my $anio    = shift; 

	$object->{'anio'} = $anio;

	return $object->{'anio'}; 
} 

sub setMes{ 
	my $object= shift; 
	my $mes    = shift; 

	$object->{'mes'} = $mes;

	return $object->{'mes'}; 
} 

sub setDia{ 
	my $object = shift; 
	my $dia    = shift; 

	$object->{'dia'} = $dia;
	
	return $object->{'dia'}; 
} 
 
sub setFecha{ 
	my $object= shift; 
	my $fecha= shift; 
	my $formato_base = shift; 


	if (!($formato_base))
		{$formato_base = $Std::Config::date_fmt;}
		
	if (!($formato_base))
		{$formato_base="%d-%m-%Y";}
		
	if ($formato_base eq "DB")	{
		#$Std::Config::debugging_digikol->ShowOnDebug('FECHA.pm -- Se configura la fecha como  : '  . $Std::Config::date_fmt_db . '....<br>');
		 $formato_base = $Std::Config::date_fmt_db; 		
	 }

	#$Std::Config::debugging_digikol->ShowOnDebug('FECHA.pm -- En setFecha...formato:  ' . $formato_base . ' <br>');  
	#=== Separo considerando el Formato de Trabajo
	if ($formato_base eq "%d-%m-%Y")
		{
			##$Std::Config::debugging_digikol->ShowOnDebug('LENGHT:  ' . length( $fecha ) . ' <br>');
			if ( length( $fecha ) == 8 ) {
			    $object->setDia(substr($fecha, 0, 2));
			    $object->setMes(substr($fecha, 2, 2));
				$object->setAnio(substr($fecha, 4, 4));	
			} elsif ( length($fecha) == 10 ) {
			    $object->setDia(substr($fecha, 0, 2));
			    $object->setMes(substr($fecha, 3, 2));
				$object->setAnio(substr($fecha, 6, 4));
			
			} else {
			    $object->setDia('');
			    $object->setMes('');
			    $object->setAnio('');
			}
		}
	elsif ($formato_base eq "%m-%d-%Y")
		{
			if ( length( $fecha ) == 8 ) {
			    $object->setDia(substr($fecha, 2, 2));
			    $object->setMes(substr($fecha, 0, 2));
			    $object->setAnio(substr($fecha, 4, 4));	
			} elsif ( length($fecha) == 10 ) {
			    $object->setDia(substr($fecha, 3, 2));
			    $object->setMes(substr($fecha, 0, 2));
			    $object->setAnio(substr($fecha, 6, 4));
			
			} else {
			    $object->setDia('');
			    $object->setMes('');
			    $object->setAnio('');
			}
		}
	elsif (($formato_base eq "%Y-%m-%d") || ($formato_base eq "DB"))
		{
			
			if ( length( $fecha ) == 8 ) {
			    $object->setDia(substr($fecha, 6, 2));
			    $object->setMes(substr($fecha, 4, 2));
			    $object->setAnio(substr($fecha, 0, 4));	
			} elsif ( length($fecha) >= 10 ) {
			    $object->setDia(substr($fecha, 8, 2));
			    $object->setMes(substr($fecha, 5, 2));
			    $object->setAnio(substr($fecha, 0, 4));
				# $Std::Config::debugging_digikol->ShowOnDebug('FECHA.pm -- En setFecha dia : '. $object->getAnio() .'....<br>');
				# $Std::Config::debugging_digikol->ShowOnDebug('FECHA.pm -- En setFecha mes :' .$object->getMes() .' ....<br>');
				# $Std::Config::debugging_digikol->ShowOnDebug('FECHA.pm -- En setFecha anio : ' .$object->getDia() .'....<br>');
			
			} else {
			    $object->setDia('');
			    $object->setMes('');
			    $object->setAnio('');
			}
		}
	else
		{
		    $object->setDia('');
		    $object->setMes('');
		    $object->setAnio('');

		    $object->setFechaValida("N"); 
		    $object->setError("Formato de Fecha Inválido " . $formato_base . ".");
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

sub getFechaValida{ 
	my $object= shift; 

	return $object->{'fechaValida'}; 
} 

sub setFechaValida{ 
	my $object= shift; 
	my $fechaValida= shift;

	$object->{'fechaValida'} = $fechaValida;
	
	return $object->{'fechaValida'}; 
} 

sub valido{
	my $object= shift;

	my $anio = $object->getAnio();
	my $mes  = $object->getMes();
	my $dia  = $object->getDia();
	
	#=== Valido que contenga números
	if (!($dia =~ /^[0-9]+$/) or !($mes =~ /^[0-9]+$/) or !($anio =~ /^[0-9]+$/)) {
	    $object->setFechaValida("N"); 
	    $object->setError("La fecha recibida es invalida.");
	
	    return '';
	}
	
	#=== Valido que sea razonable Usando Simple Date
	my $fecha_valida = Date::Simple::ymd($anio, $mes, $dia);
	
	if (!($fecha_valida))
		{
		    $object->setFechaValida("N"); 
	        $object->setError("La fecha recibida es invalida.");

		}

	return 1;
}

sub esValida { 
	my $object	= shift; 

	if ($object->getFechaValida() eq "N")
		{return 0;}
	
	return 1;
} 

sub esLaborable { 
	my $object	= shift; 

	# Cae Domingo o Sábado?
	if (($object->getdiadelasemana() == 0) || ($object->getdiadelasemana() == 6))
		{return 0;}

	# Agregar el Tratamiento de Feriados	
	return 1;
} 

sub esFutura { 
	my $object	= shift; 

	my $fechaSD = Date::Simple::ymd($object->getAnio(),$object->getMes(),$object->getDia());	
    my $today = today();
    if (!($fechaSD > $today))
    	{return 0;}

	return 1;
} 

sub getdiasenelmes{
	my $object= shift;

	return Date::Simple::days_in_month($object->getAnio(), $object->getMes());
}

sub getdiadelasemana{
	my $object= shift;
	my $format= shift;

	my $retorno	= "";

	my $fechaSD = Date::Simple::ymd($object->getAnio(),$object->getMes(),$object->getDia());	
	my $p_curr_day_of_week	=	$fechaSD->day_of_week();

	if ($format eq "FULL")
		{	
			if ( $p_curr_day_of_week == 0 ) {
				$retorno = 'Domingo';
			} elsif ( $p_curr_day_of_week == 1 ) {
				$retorno = 'Lunes';
			} elsif ( $p_curr_day_of_week == 2 ) {
				$retorno = 'Martes';
			} elsif ( $p_curr_day_of_week == 3 ) {
				$retorno = 'Miércoles';
			} elsif ( $p_curr_day_of_week == 4 ) {
				$retorno = 'Jueves';
			} elsif ( $p_curr_day_of_week == 5 ) {
				$retorno = 'Viernes';
			} elsif ( $p_curr_day_of_week == 6 ) {
				$retorno = 'Saturday';
			} else {
				$retorno = '';
			}
		}
	elsif ($format eq "RESUMEN")
		{	
			if ( $p_curr_day_of_week == 0 ) {
				$retorno = 'Dom';
			} elsif ( $p_curr_day_of_week == 1 ) {
				$retorno = 'Lun';
			} elsif ( $p_curr_day_of_week == 2 ) {
				$retorno = 'Mar';
			} elsif ( $p_curr_day_of_week == 3 ) {
				$retorno = 'Mie';
			} elsif ( $p_curr_day_of_week == 4 ) {
				$retorno = 'Jue';
			} elsif ( $p_curr_day_of_week == 5 ) {
				$retorno = 'Vie';
			} elsif ( $p_curr_day_of_week == 6 ) {
				$retorno = 'Sab';
			} else {
				$retorno = '';
			}
		}
	elsif ($format eq "INICIAL")
		{	
			if ( $p_curr_day_of_week == 0 ) {
				$retorno = 'D';
			} elsif ( $p_curr_day_of_week == 1 ) {
				$retorno = 'L';
			} elsif ( $p_curr_day_of_week == 2 ) {
				$retorno = 'M';
			} elsif ( $p_curr_day_of_week == 3 ) {
				$retorno = 'M';
			} elsif ( $p_curr_day_of_week == 4 ) {
				$retorno = 'J';
			} elsif ( $p_curr_day_of_week == 5 ) {
				$retorno = 'V';
			} elsif ( $p_curr_day_of_week == 6 ) {
				$retorno = 'S';
			} else {
				$retorno = '';
			}
		}
	else
		{$retorno = $p_curr_day_of_week;}

	return $retorno;
}

sub getnombredelmes{
	my $object= shift;
	my $format= shift;

	my $retorno	= "";

	my $fechaSD = Date::Simple::ymd($object->getAnio(),$object->getMes(),$object->getDia());	
	my $p_curr_day_of_month	=	$fechaSD->month();

	if ($format eq "FULL")
		{	
			if ( $p_curr_day_of_month == 1 ) {
				$retorno = 'January';
			} elsif ( $p_curr_day_of_month == 2 ) {
				$retorno = 'February';
			} elsif ( $p_curr_day_of_month == 3 ) {
				$retorno = 'March';
			} elsif ( $p_curr_day_of_month == 4 ) {
				$retorno = 'April';
			} elsif ( $$p_curr_day_of_month == 5 ) {
				$retorno = 'May';
			} elsif ($p_curr_day_of_month == 6 ) {
				$retorno = 'June';
			} elsif ( $p_curr_day_of_month == 7 ) {
				$retorno = 'July';
			} elsif ( $p_curr_day_of_month== 8 ) {
				$retorno = 'August';
			} elsif ( $p_curr_day_of_month == 9 ) {
				$retorno = 'September';
			} elsif ( $p_curr_day_of_month == 10 ) {
				$retorno = 'October';
			} elsif ( $p_curr_day_of_month == 11 ) {
				$retorno = 'November';
			} elsif ( $p_curr_day_of_month == 12 ) {
				$retorno = 'December';
			} else {
				$retorno = '';
			}
		}
	elsif ($format eq "RESUMEN")
		{	
			if ( $p_curr_day_of_month == 1 ) {
				$retorno = 'Jan';
			} elsif ( $p_curr_day_of_month == 2 ) {
				$retorno = 'Feb';
			} elsif ( $p_curr_day_of_month == 3 ) {
				$retorno = 'Mar';
			} elsif ( $p_curr_day_of_month == 4 ) {
				$retorno = 'Apr';
			} elsif ( $p_curr_day_of_month == 5 ) {
				$retorno = 'May';
			} elsif ( $p_curr_day_of_month == 6 ) {
				$retorno = 'Jun';
			} elsif ( $p_curr_day_of_month == 7 ) {
				$retorno = 'Jul';
			} elsif ( $p_curr_day_of_month == 8 ) {
				$retorno = 'Aug';
			} elsif ( $p_curr_day_of_month == 9 ) {
				$retorno = 'Sep';
			} elsif ( $p_curr_day_of_month == 10 ) {
				$retorno = 'Oct';
			} elsif ( $p_curr_day_of_month == 11 ) {
				$retorno = 'Nov';
			} elsif ( $p_curr_day_of_month == 12 ) {
				$retorno = 'Dec';
			} else {
				$retorno = '';
			}
		}
	else
		{$retorno = $p_curr_day_of_month;}

	return $retorno;
}

sub sumodias{
	my $object= shift;
	my $dias= shift;

	my $retorno	= "";

	my $fechaSD = Date::Simple::ymd($object->getAnio(),$object->getMes(),$object->getDia());	

	my $maniana = $fechaSD + $dias;
	
	my $nuevafecha = Std::Fecha->new();
	$nuevafecha->setAnio($maniana->format("%Y"));
	$nuevafecha->setMes($maniana->format("%m"));
	$nuevafecha->setDia($maniana->format("%d"));
	$nuevafecha->{'fecha_valida'}	= "Y";
	$nuevafecha->{'error'}	= "";
	$nuevafecha->valido();		

	return $nuevafecha;
}

sub compara{
	my $object			= shift;
	my $fechacomparar	= shift;
	my $tipo			= shift; # Tipos Posibles ">" || ">=" || "==" || "=" || "<" || "<=";

	my $fechauno 	= Date::Simple::ymd($object->getAnio(),$object->getMes(),$object->getDia());	
	my $fechados	= Date::Simple::ymd($fechacomparar->getAnio(),$fechacomparar->getMes(),$fechacomparar->getDia());	
	#$Std::Config::debugging_digikol->ShowOnDebug('FECHA UNO : ' . $fechauno . '<br>');
	#$Std::Config::debugging_digikol->ShowOnDebug('FECHA DOS : ' . $fechados . '<br>');

	
 	my $diferencia = $fechauno - $fechados;

 	if ($tipo eq '<')	{
 		 if ($diferencia < 0)
 		 	{return 1;}
 		 else
 		 	{return 0;}
 	} elsif ($tipo eq '>') {
	 	if ($diferencia > 0)
 		 	{return 1;}
 		 else
 		 	{return 0;}
 	} elsif ($tipo eq '=' or $tipo eq '==' ) {
	 	if ($diferencia == 0)
 		 	{return 1;}
 		 else
 		 	{return 0;}
 	} elsif ($tipo eq '>=') {
	 	if ($diferencia >= 0)
 		 	{return 1;}
 		 else
 		 	{return 0;}
 	} elsif ($tipo eq '<=') {
	 	if ($diferencia <= 0)
 		 	{return 1;}
 		 else
 		 	{return 0;}
	}
 
	return -1;
}

sub restofecha{
	my $object			= shift;
	my $fecharestar		= shift;

	my $fechauno 	= Date::Simple::ymd($object->getAnio(),$object->getMes(),$object->getDia());	
	my $fechados	= Date::Simple::ymd($fecharestar->getAnio(),$fecharestar->getMes(),$fecharestar->getDia());	

 	my $diferencia = $fechauno - $fechados;

	return $diferencia;
}

sub getSqlServerSelect{ 
	my $object	= shift; 
	my $campo	= shift; 
	my $alias	= shift; 
	my $formato_base = shift; 

	
	if (!($formato_base))
		{$formato_base = $Std::Config::date_fmt;}
		
	if (!($formato_base))
		{$formato_base="%d-%m-%Y";}

	my $style='105';
	
	#=== Conformo el Style SqlServer
	if ($formato_base eq "%d-%m-%Y")
		{$style = '105';}
	elsif ($formato_base eq "%m-%d-%Y")
		{$style = '110';}
	elsif ($formato_base eq "%mon %d, %Y")
		{$style = '107';}	
	elsif (($formato_base eq "%Y-%m-%d") || ($formato_base eq "DB"))
		{$style = '111';}
	else
		{
		    $object->setFechaValida("N"); 
		    $object->setError("Formato de Fecha Inválido " . $formato_base . ".");
		}	

	my $tipo_char	= 'char(10)';
	if ( $style eq '107' )
		{ $tipo_char	= 'varchar';}
	my $resultado = "convert(" . $tipo_char . ", " . $campo . ", " . $style . ") ";
	
	if ($alias)
		{$resultado .= " as " . $alias}
				
	return $resultado;		
} 

1;
