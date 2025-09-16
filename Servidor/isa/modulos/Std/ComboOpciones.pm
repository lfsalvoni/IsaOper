#!C:\perl\bin\perl.exe -w 
#-----------------------------------------------------------------------------
# Nombre de la Clase: 	ComboOpciones
# Ubicación:		Std
# Descripción: 		Muestra un Combo con información de un Hash (Menú Desplegable)
# Version:		1.00
# Fecha de Release:	26 de Diciembre de 2005
# Autor:		Diego Arcusin
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
#	new: 		Descripción Método Constructor
#				Parámetros:	1) Nombre del objeto tipo select
#							2) Valor del elemento seleccionado
#				Retorna:	Referencia al Objeto.
#
#	addopcion:	Descripción: Agrega items al Combo
#				Parámetros:	1) Clave del elemento a agregar
#							2) Valor del elemento a agregar
#				Retorna:	Referencia al objeto
#
#	gethtml:	Descripción: Devuelve el combo armado
#				Parámetros:	No
#				Retorna:	Escalar (texto) con el combo armado
#
package Std::ComboOpciones;

use strict;

# Agregado para manejo de Ordenamiento del Combo
# Tanto por Valor como por claves
my $hashvalores="";


sub new{
	my $class= shift;
	my $object = {};
	my $nombre = shift;
	my $cod_selected = shift;
	my $estilo = shift;
	my $multiple = shift;
	my $lines = shift;
	my $tipoconsulta = shift;
	my $onblur		= shift;

	bless $object, $class;
	
	# $Std::Config::debugging_digikol->ShowOnDebug('ComboOpciones	--> ONBLUR : ' 			. $onblur);
	# $Std::Config::debugging_digikol->ShowOnDebug('ComboOpciones	--> TIPOCINSULTA : ' 	. $tipoconsulta);
	# $Std::Config::debugging_digikol->ShowOnDebug('ComboOpciones	--> multiple : ' 		. $multiple);
	# $Std::Config::debugging_digikol->ShowOnDebug('ComboOpciones	--> lines : ' 			. $lines);
	##$Std::Config::debugging_digikol->ShowOnDebug('ComboOpciones	--> ONBLUR : ' . $onblur);
	##$Std::Config::debugging_digikol->ShowOnDebug('ComboOpciones	--> ONBLUR : ' . $onblur);
	###$Std::Config::debugging_digikol->ShowOnDebug('ComboOpciones	--> ONBLUR : ' . $onblur);

	$object->{'NOMBRE'}			=$nombre;
	$object->{'CANTREGISTROS'}	=0;
	$object->{'COD_SELECTED'}	=$cod_selected;
	$object->{'ESTILO'}			=$estilo;
	$object->{'TIPOCONSULTA'}	=$tipoconsulta;
	$object->{'ONBLUR'}			=$onblur;

	# Seteo opcion multiple
	if (! $multiple || $multiple eq 'N') {
		$multiple = '';
	} else {
		$multiple = 'multiple';
	}
	$object->{'MULTIPLE'}=$multiple;
	
	# Seteo lineas
	if (!$lines) {
		$lines = 1;
	} 
	$object->{'LINES'}=$lines;
	$object->{'VALORES'}={};

	return $object;
}

sub addopcion{
	my $object= shift;
	my $clave = shift;
	my $valor = shift;

	$object->{'VALORES'}->{$clave}=$valor;
	$object->{'CANTREGISTROS'}++;

	return $object;
}

sub addopcion2{
	my $object= shift;
	my $clave = shift;
	my $valor = shift;
use strict;
use warnings;
use Encode;

	$object->{'VALORES'}->{'0'}= $valor;
	$object->{'CANTREGISTROS'}++;

	return $object;
}

sub getdescripcion{
	my $object= shift;
	my $clave= shift;
	
	return $object->{'VALORES'}{$clave};
}

sub getnombre{
	my $object= shift;
	
	return $object->{'NOMBRE'};
}

sub getvalores{
	my $object= shift;
	
	return $object->{'VALORES'};
}

sub getcodselected{
	my $object= shift;
	
	return $object->{'COD_SELECTED'};
}

sub getestilo{
	my $object= shift;
	
	return $object->{'ESTILO'};
}

sub gettipoconsulta{
	my $object= shift;
	
	return $object->{'TIPOCONSULTA'};
}

sub getmultiple{
	my $object= shift;
	
	return $object->{'MULTIPLE'};
}

sub getlines{
	my $object= shift;
	
	return $object->{'LINES'};
}

sub getcantidad{
	my $object= shift;
	
	return $object->{'CANTREGISTROS'};
}

sub getonblur{
	my $object= shift;
	
	return $object->{'ONBLUR'};
}


# Funciones para Ordenamiento del Combo.
# Se definio una variable Global al Objeto hashvalores , para que pueda ser utilizada por estas funciones
# estas funciones son pasadas al sort para que sean utilizadas como metodo de ordenamiento

sub hashValueAscending  {$hashvalores->{$a} cmp $hashvalores->{$b} }
	
sub hashValueDescending {$hashvalores->{$b} cmp $hashvalores->{$a} } 
	
sub hashKeyAscending    { $a cmp $b }

sub hashKeyDescending   { $b cmp $a }

sub hashKeyNumberAscending { $a <=> $b }

sub gethtml{
	my $object       = shift;
	my $blank_option = shift;
	# display type puede recibir 
	#   input    (Devuelve la lista de valores)
	#   consulta (Devuelve las descripciones seleccionadas)
	#   hidden   (devuelve los codigos seleccionados)
	my $display_type = shift;
	
	# sort_by  valores posibles
	#   key      ordena por claves
	#   value    ordena por valores
	my $sort_by      = shift;
	# sort_order  valores posibles
	#   asc      ordena ascendente
	#   desc     ordena descendente
	my $sort_order   = shift;
	# sort_type  valores posibles
	#   alpha     string
	#   numeric   numeros
	my $sort_type	 = shift; 
	
	

	my $listado    ="";
	my $l_consulta ="";
	my $descripcion;

	my $l_opcion_multiple=$object->getmultiple();
	my $l_lines=$object->getlines();
	my $estilo=$object->getestilo();
	my $onblur= $object->getonblur();
	
	$hashvalores=$object->getvalores();
	
	# Valido si se quiere mostrar en una consulta de un 
	# registro en cuyo caso no es necesario armar el combo
	# solo devuelvo la descripcion
	if ($display_type eq 'hidden') {
		return "<input name=\"" . $object->getnombre() . "\" type=\"hidden\" value=\"" . $object->getcodselected() . "\"> \n";
	} 
			
	if ($estilo ne "")
		{$listado.="<select id=\"" . $object->getnombre() . "\" name=\"" . $object->getnombre() . "\" class=\"$estilo\""  . 
														    "\" onblur=\"$onblur\""  .  " size=\"" . $l_lines. "\"" . $l_opcion_multiple . ">\n";}
	else
		{$listado.="<select id=\"" . $object->getnombre() . "\" name=\"" . $object->getnombre() . "\"" . 
														    "\" onblur=\"$onblur\""  ." size=\"" . $l_lines. "\"" . $l_opcion_multiple . ">\n";}

	if ($object->gettipoconsulta()) {
		$listado.="	<option value=\"\"></option>\n";
	}

	# Si el tipo de display es Input armo el Combo...
	if ($blank_option eq 'Y' ) {
		$listado.="	<option value=\"\"></option>\n";
	}
	
	# Analizo forma de ordenamiento
	my $sort_function = "";
	if (!$sort_by or $sort_by eq 'key') {
	
		if ( $sort_type eq 'numeric')
		{
			$sort_function = 'hashKeyNumberAscending';
		}
		else 
		{
			if (!$sort_order or $sort_order eq 'asc' ){
				$sort_function = 'hashKeyAscending';
			} else {
				$sort_function = 'hashKeyDescending';
			}
		}	
	} else {		
		if (!$sort_order or $sort_order eq 'asc' ){
			$sort_function = 'hashValueAscending';
		} else {
			$sort_function = 'hashValueDescending';
		}
	}
	
	foreach my $cod (sort $sort_function (keys %$hashvalores)){

		 if ($object->gettipoconsulta())
		 	{$descripcion=$hashvalores->{$cod} . " (" . $cod . ")";}
		 else
		 	{$descripcion=$hashvalores->{$cod};}
		 	
		 if ($cod eq $object->getcodselected()){
		 	$listado.="	<option value=\"$cod\" SELECTED>$descripcion</option>\n";
			if ($display_type eq 'consulta' ) {
				# si l_consulta tiene valor le agrego un separador
				if ($l_consulta) { 
					$l_consulta .= ', ' . $descripcion; 
				} else {
					$l_consulta .= $descripcion;
				}
			}
		 } else	{
		 	$listado.="	<option value=\"$cod\">$descripcion</option>\n";
		 }
	}

	$listado.="</select>\n";

	if ($display_type eq 'consulta' ) {
		
		return $l_consulta;
	} else {
		return $listado;
	}
}

1;
