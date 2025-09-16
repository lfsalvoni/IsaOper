#!C:\perl\bin\perl.exe -w 
##############################################################################
# Nombre Clase: 	Preferencias
# Ubicación:		Seg
# Descripción: 		Administra las preferencias de los Usuarios del Sistema
# Version:			1.00
# Fecha de Release:	20 de Agosto de 2006
# Autor:			Diego Arcusin
##############################################################################
package Seg::Preferencias;

use strict;

use Seg::Config;

sub new{
	my $class		= shift;
	my $object 		= {};
	my $conexion	= shift;
	my $id_usuario	= shift;
	
	bless $object, $class;
	
	
	$object->setcampo('CONEXION', $conexion);

	if ($id_usuario ne "") 
	  {
		my $query = Std::Query->new($conexion);

		$query->queryrecord("SELECT * FROM seg_preferencias WHERE id_usuario = '$id_usuario'");		

		$object->asignocampos($query->getdatos());
	  }

	return $object;
}

sub getcampo{
	my $object= shift;
	my $campo= shift;
	
	return $object->{$campo};
}


sub setcampo{
	my $object= shift;
	my $campo= shift;
	my $valor= shift;

	$object->{$campo}=$valor;
	
	return $object->{$campo};
}

sub update_db{
	my $object= shift;

	my $query = Std::Query->new($object->{'CONEXION'});
	$query->queryrecord("SELECT * FROM seg_preferencias WHERE id_usuario = '" . $object->getcampo('id_usuario') . "'");		

	my $valoresaux = $query->getdatos();

	if ($valoresaux->{'id_usuario'} eq "")
		{$object->insert_db();}
	else
		{
			my $query = Std::Query->new($object->{'CONEXION'});
			
			my $txtconsulta="";
			$txtconsulta.="UPDATE seg_preferencias ";
			$txtconsulta.="SET ";
			$txtconsulta.="prog_startup = '" . $object->getcampo('prog_startup') . "', ";
			$txtconsulta.="directo1 = '" . $object->getcampo('directo1') . "', ";
			$txtconsulta.="directo2 = '" . $object->getcampo('directo2') . "', ";
			$txtconsulta.="directo3 = '" . $object->getcampo('directo3') . "', ";
			$txtconsulta.="directo4 = '" . $object->getcampo('directo4') . "', ";
			$txtconsulta.="directo5 = '" . $object->getcampo('directo5') . "' ";
			$txtconsulta.="WHERE id_usuario = '$object->{'id_usuario'}'";

			$query->ejecuta($txtconsulta);	
		}
}

sub delete_db{
	my $object= shift;

	my $query = Std::Query->new($object->{'CONEXION'});
	
	#=======================================	
	# Borro tabla mt_fiestas
	#=======================================		
	$query->ejecuta("DELETE FROM seg_preferencias WHERE id_usuario = '$object->{'id_ori'}'");
	
}

sub insert_db{
	my $object= shift;

	my $query = Std::Query->new($object->{'CONEXION'});
		
	#=======================================	
	# Inserto en tabla mt_usuario
	#=======================================		
	my $txtconsulta="";
	$txtconsulta.="INSERT INTO seg_preferencias (";
	$txtconsulta.="id_usuario, ";
	$txtconsulta.="prog_startup, ";
	$txtconsulta.="directo1, ";
	$txtconsulta.="directo2, ";
	$txtconsulta.="directo3, ";
	$txtconsulta.="directo4, ";
	$txtconsulta.="directo5) ";

	$txtconsulta.="	VALUES (";

	$txtconsulta.="'" . $object->getcampo('id_usuario') . "', ";
	$txtconsulta.="'" . $object->getcampo('prog_startup') . "', ";
	$txtconsulta.="'" . $object->getcampo('directo1') . "', ";
	$txtconsulta.="'" . $object->getcampo('directo2') . "', ";
	$txtconsulta.="'" . $object->getcampo('directo3') . "', ";
	$txtconsulta.="'" . $object->getcampo('directo4') . "', ";
	$txtconsulta.="'" . $object->getcampo('directo5') . "' ";
	$txtconsulta.=");";
	
	$query->ejecuta($txtconsulta);
}

sub asignocampos{
	my $object		= shift;
	my $datosusuario= shift;

	#=======================================	
	# Asigno Datos auxiliares para uso interno
	#=======================================	
	$object->setcampo('id_ori', $datosusuario->{'id_usuario'});

	$object->setcampo('id_usuario', $datosusuario->{'id_usuario'});
	$object->setcampo('prog_startup', $datosusuario->{'prog_startup'});
	$object->setcampo('directo1', $datosusuario->{'directo1'});
	$object->setcampo('directo2', $datosusuario->{'directo2'});
	$object->setcampo('directo3', $datosusuario->{'directo3'});
	$object->setcampo('directo4', $datosusuario->{'directo4'});
	$object->setcampo('directo5', $datosusuario->{'directo5'});

	return;
}

1;
