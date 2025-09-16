#!C:\perl\bin\perl.exe -w 
#-----------------------------------------------------------------------------
# Nombre de la Clase: 	PopUpHelpEntidad
# Ubicación:		Std
# Descripción: 		Genera una ventana con un lista por código y 
#			descripción de una entidad para seleccionar y 
#			devolver el código
# Version:		1.00
# Fecha de Release:	2 de Junio de 2006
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
package Std::PopUpHelpTabla;

use strict;

sub new{
	my $class= shift;
	my $conexion = shift;
	my $tabla = shift;
	my $desc_tabla = shift;
	my $campo_clave = shift;
	my $desc_campo_clave = shift;
	my $campo_descripcion = shift;
	my $desc_campo_descripcion = shift;
	my $pagina = shift;
	
	if (($pagina eq "") || ($pagina eq 0))
		{$pagina=1;}
		
	my $object = {};

	bless $object, $class;

	$object->setproperty('TABLA',$tabla);
	$object->setproperty('DESC_TABLA',$desc_tabla);
	$object->setproperty('CAMPO_CODIGO',$campo_clave);
	$object->setproperty('DESC_CAMPO_CLAVE',$desc_campo_clave);
	$object->setproperty('CAMPO_DESCRIPCION',$campo_descripcion);
	$object->setproperty('DESC_CAMPO_DESCRIPCION',$desc_campo_descripcion);
	$object->setproperty('PAGINA',$pagina);

	my $query = Std::Query->new($conexion);
	
	$query->querymultiple("SELECT $campo_clave , $campo_descripcion  FROM $tabla ORDER BY $campo_descripcion");
	
	$object->setproperty('REGISTROS',$query->getfilas());
	$object->setproperty('CANTREGISTROS',$query->getcantfilas());
	
	return $object;
}


sub getproperty{
	my $object= shift;
	my $property= shift;
	
	return $object->{$property};
}

sub setproperty{
	my $object= shift;
	my $property= shift;
	my $valor= shift;

	$object->{$property}=$valor;

	return $object->{$property};
}

sub getcodigo{
	my $object= shift;
	my $indice= shift;
	
	
	return $object->{'REGISTROS'}[$indice]{$object->getproperty('CAMPO_CODIGO')};
}

sub getdescripcion{
	my $object= shift;
	my $indice= shift;
	
	return $object->{'REGISTROS'}[$indice]{$object->getproperty('CAMPO_DESCRIPCION')};
	
}

sub gethtml{
	my $object= shift;
	
	my $listado="";

	my $paginicio=1;
	my $pagfin=int($object->getproperty('CAMPO_DESCRIPCION') / $Std::Config::cantregxpaginahelp) + 1;
	
	my $paganterior;
	my $linkanterior;

	my $pagsiguiente;
	my $linksiguiente;
	
	if ($object->getproperty('PAGINA') != 1)
		{
		 $paganterior=$object->getproperty('PAGINA') - 1;
		 $linkanterior="<a href=\"" . $Std::Config::cgihelppopupentidad . "?pag=" . $paganterior . "\">Inicio</a>\n";
		}
	else
		{
		 my $paganterior="";
		}

	if ($object->getproperty('PAGINA') != $pagfin)
		{my $pagsiguiente=$object->getproperty('PAGINA') + 1;}
	else
		{my $pagsiguiente="";}
		
	my $paganterior=int($object->getproperty('CAMPO_DESCRIPCION') / $Std::Config::cantregxpaginahelp) + 1;
	
	my $limitesup = $object->getproperty('PAGINA') * $Std::Config::cantregxpaginahelp - 1;
	my $limiteinf = $limitesup - $Std::Config::cantregxpaginahelp + 1;

    $listado.="<table width=\"100%\"  border=\"0\" cellspacing=\"0\" cellpadding=\"0\">\n";
    $listado.="<tr><td class=\"celdatitulocodhelp\">" . $object->getproperty('DESC_CAMPO_CLAVE') . "</td><td class=\"celdatitulodeschelp\">" . $object->getproperty('DESC_CAMPO_DESCRIPCION') . "</td></tr>\n";
    $listado.="<tr><td>\n";

	for (my $indice=$limiteinf; $indice<=$limitesup; $indice++) {
		my $cod = $object->getcodigo($indice);
				 
		my $descripcion = $object->getdescripcion($indice);

		if ($cod ne "")
			{
			 $listado.="<tr><td class=\"celdatextocodhelp\">$cod</td><td class=\"celdatextodeschelp\">$descripcion</td></tr>\n";
			}

	}

	$listado.="</table>";

	return $listado;
}

1;

