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
package Std::PopUpHelpEntidad;

use strict;

use Std::PopUpHelpTabla;

sub new{
	my $class= shift;
	my $conexion = shift;
	my $id_entidad = shift;

	my $object = {};

	bless $object, $class;

	$object->setproperty('CONEXION', $conexion);

	my $query = Std::Query->new($conexion);
	$query->queryrecord("SELECT * FROM seg_cababm WHERE id='$id_entidad'");		

	my $valores = $query->getdatos();		

	if ($valores->{'id'} eq "")
		  {
		  	#No existe la entidad
			exit 0;
		  }

	$object->setproperty('id', $valores->{'id'});
	$object->setproperty('tabla', $valores->{'tabla'});
	$object->setproperty('desctabla', $valores->{'desctabla'});
	$object->setproperty('unidad', $valores->{'unidad'});
	$object->setproperty('tipo', $valores->{'tipo'});

	my $queryclave = Std::Query->new($conexion);
	$queryclave->queryrecord("SELECT * FROM seg_cababmcampos WHERE id = '$id_entidad' AND tipocampo = 'C'");
	my $valoresclave = $queryclave->getdatos();		
	
	$object->setproperty('campoclave', $valoresclave->{'campo'});
	$object->setproperty('desccampoclave', $valoresclave->{'desccampo'});

	my $querydesc = Std::Query->new($conexion);
	$querydesc->queryrecord("SELECT * FROM seg_cababmcampos WHERE id = '$id_entidad' AND tipocampo = 'D'");
	my $valoresdesc = $querydesc->getdatos();		
	
	$object->setproperty('campodesc', $valoresdesc->{'campo'});
	$object->setproperty('desccampodesc', $valoresdesc->{'desccampo'});

	my $helper = Std::PopUpHelpTabla->new($conexion, $object->getproperty('tabla'), $object->getproperty('desc_tabla'), $object->getproperty('campoclave'), $object->getproperty('desccampoclave'), $object->getproperty('campodesc'),$object->getproperty('desccampodesc'));
	$object->setproperty('objhelper', $helper);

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

sub gethtml{
	my $object= shift;

	my $helper=$object->getproperty('objhelper');
	
	return $helper->gethtml();
}

1;

