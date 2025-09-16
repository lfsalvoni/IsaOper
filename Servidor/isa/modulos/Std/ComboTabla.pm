#!C:\perl\bin\perl.exe -w 
#-----------------------------------------------------------------------------
# Nombre de la Clase: 	ComboTabla
# Ubicación:		Std
# Descripción: 		Muestra un Combo con información de una Tabla (Menú Desplegable)
# Version:		1.00
# Fecha de Release:	26 de Diciembre de 2005
# Autor:		Diego Arcusin
#-----------------------------------------------------------------------------
# Métodos Disponibles
#-----------------------------------------------------------------------------
#	new: 		Descripción: Método Constructor
#				Parámetros:	Objeto de Conexión a la Base de Datos
#							Nombre del Combo en el HTML
#							Tabla de la Base de Datos
#							Nombre del Campo a utilizar como clave
#							Nombre del Campo a utilizar como Descripcion
#							Valor de la Clave a mostrar como SELECTED
#				Retorna:	Referencia al Objeto.
#
#	gethtml:	Descripción: Retorna el HTML del Combo armado.
#
package Std::ComboTabla;

use strict;

sub new{
	my $class= shift;
	my $object = {};
	my $conexion = shift;
	my $nombre = shift;
	my $tabla = shift;
	my $campo_clave = shift;
	my $campo_desc = shift;
	my $cod_selected = shift;
	my $multiple = shift;
	my $lines = shift;
	my $tipoconsulta = shift;
	my $estilo = shift;
	my $onchange	= shift;

	bless $object, $class;

	$object->{'NOMBRE'}			=$nombre;
	$object->{'TABLA'}			=$tabla;
	$object->{'CODIGO'}			=$campo_clave;
	$object->{'DESCRIPCION'}	=$campo_desc;
	$object->{'COD_SELECTED'}	=$cod_selected;
	$object->{'ESTILO'}			=$estilo;
	$object->{'TIPOCONSULTA'}	=$tipoconsulta;
	$object->{'ONCHANGE'}		=$onchange;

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

	my $query = Std::Query->new($conexion);

	$Std::Config::debugging_digikol->ShowOnDebug('COMBO TABLA -> ' . " SELECT $campo_clave , $campo_desc  FROM " . 
											$Std::Config::db_schema . "$tabla ORDER BY $campo_desc	" . "<br> ");
	$Std::Config::debugging_digikol->ShowOnDebug('COMBO TABLA TIPOCONSULTA -> ' . $tipoconsulta . "<br> ");
	$Std::Config::debugging_digikol->ShowOnDebug('COMBO TABLA COD_SELECTED -> ' . $object->{'COD_SELECTED'} . "<br> ");

	if ($tipoconsulta)
		{$query->querymultiple("SELECT $campo_clave , $campo_desc  FROM " . $Std::Config::db_schema . "$tabla ORDER BY $campo_clave");}
	else
		{$query->querymultiple("SELECT $campo_clave , $campo_desc  FROM " . $Std::Config::db_schema . "$tabla ORDER BY $campo_desc");}


	$object->{'REGISTROS'}=$query->getfilas();
	$object->{'CANTREGISTROS'}=$query->getcantfilas();
	
	return $object;
}

sub getcodigo{
	my $object= shift;
	my $indice= shift;
	
	
	return $object->{'REGISTROS'}[$indice]{$object->{'CODIGO'}};
}


sub getdescripcion{
	my $object= shift;
	my $indice= shift;
	
	return $object->{'REGISTROS'}[$indice]{$object->{'DESCRIPCION'}};
	
}

sub getestilo{
	my $object= shift;
	
	return $object->{'ESTILO'};
}

sub gettipoconsulta{
	my $object= shift;
	
	return $object->{'TIPOCONSULTA'};
}

sub getnombre{
	my $object= shift;
	
	return $object->{'NOMBRE'};
}

sub getcodselected{
	my $object= shift;
	
	return $object->{'COD_SELECTED'};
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

sub getonchange{
	my $object= shift;
	
	return $object->{'ONCHANGE'};
}

#
# display type
# 	- hidden
#	- consulta
#	- input
sub gethtml{
	my $object= shift;
	my $blank_option = shift;
	my $display_type = shift;
	
	
	my $l_opcion_multiple=$object->getmultiple();
	my $l_lines=$object->getlines();
	my $listado="";
	my $line_aux = "";
	my $line_consulta = "";
	my $cod = "";
	my $descrip = "";
	my @selected = "";
	my $i = 0;
	
	my $nombre=$object->getnombre();

	$Std::Config::debugging_digikol->ShowOnDebug('Codigo Selected --> ' . $object->getcodselected()  . '<br>');	
	# Valido si se quiere mostrar en un campo hidden de un 
	# registro en cuyo caso no es necesario armar el combo
	# solo devuelvo la descripcion
	if ($display_type eq 'hidden') {
		return "<input name=\"" . $object->getnombre() . "\" type=\"hidden\" value=\"" . $object->getcodselected() . "\"> \n";
	}

	# Si el tipo de display es Input armo el Combo...

	if ( !$object->getonchange())
	{
		$listado.="<select  id=\"$nombre\" name=\"$nombre\" size=\"$l_lines\" $l_opcion_multiple class=\"" . $object->getestilo() . "\">\n";
	}else{
		$listado.="<select  id=\"$nombre\" name=\"$nombre\" size=\"$l_lines\" $l_opcion_multiple class=\"" . $object->getestilo() .
							"\" onchange=\"" . $object->getonchange() . "\">\n";
	}

	if ($blank_option eq 'Y' ) {
		$listado.="	<option value=\"\"></option>\n";
	}
	
$Std::Config::debugging_digikol->ShowOnDebug('Cantidad --> ' . $object->getcantidad()  . '<br>');
	for (my $indice=0; $indice < $object->getcantidad(); $indice++) {
		$cod = $object->getcodigo($indice);
		
		##$Std::Config::debugging_digikol->ShowOnDebug('Codigo --> ' . $cod . '<br>');
		
		my $descrip;
			
		if ($object->gettipoconsulta())
		 	{$descrip = $object->getdescripcion($indice) . " (" . $cod . ")";}
		else
		 	{$descrip = $object->getdescripcion($indice);}
			
		### Agregado para sacar de la descripción las comillas dobles 15/12/2014
		$descrip =~ s/\"//ig;		
	    
		if ( $object->getcodselected())
		{
			@selected = split(/,/,$object->getcodselected());
		}	
		$line_aux ="	<option value=\"$cod\">$descrip</option>\n";
		
		 for ($i=0; $i < @selected; $i++) {

			 if ($cod eq $selected[$i]) {
				##Si el tipo de display es consulta solo 
				##me interesan las descripciones
				 if ($display_type eq 'consulta') {
					 if ($line_consulta) {
						 $line_consulta .= ', ';
					}
					 $line_consulta .= $descrip;
					
				 }
			
				 $line_aux = "	<option value=\"$cod\" SELECTED>$descrip</option>\n";
			 }
		}
		$listado .= $line_aux;
	}
	
	$listado.="</select>\n";

	if ($display_type eq 'consulta') {
		return $line_consulta;
	}
		
	return $listado;
}

1;

