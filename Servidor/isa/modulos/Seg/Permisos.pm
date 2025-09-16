#!C:\perl\bin\perl.exe -w 
##############################################################################
# Nombre Clase: 	Permisos
# Ubicación:		Seg
# Descripción: 		Administra Permisos del Sistema
# Version:			1.00
# Fecha de Release:	18 de Mayo de 2006
# Autor:			Diego Arcusin
##############################################################################
package Seg::Permisos;

use strict;

use Seg::Config;

sub new{
	my $class		= shift;
	my $object 		= {};
	my $conexion	= shift;
	my $usuario	= shift;
	my $id_programa	= shift;
	
	bless $object, $class;

	$object->setproperty('CONEXION', $conexion);
	$object->setproperty('USUARIO', $usuario);
	$object->setproperty('PROGRAMA', $id_programa);
	
	my $cod_usuario=$usuario->getcampo('id_usuario');
	
	if (($cod_usuario ne "") && ($id_programa ne ""))
	  {
	    my $queryaux  = "SELECT seg_permisos.* ";
	    $queryaux .= " FROM seg_gruposusuarios, seg_permisos ";
	    $queryaux .= " WHERE cod_usuario = '$cod_usuario' ";
	    $queryaux .= "   AND seg_permisos.cod_programa = '$id_programa' ";
	    $queryaux .= "   AND seg_gruposusuarios.cod_grupo =  seg_permisos.cod_grupo ";
	  	 
		my $querypermisos = Std::Query->new($conexion);
		$querypermisos->querymultiple($queryaux);		

  		my $arreglopermisos = $querypermisos->getfilas();

  		if ($querypermisos->getcantfilas() eq 0)
  			{
				my $mensaje = Seg::Mensaje->new($object->getproperty('CONEXION'));
		
				$mensaje->setusuario($object->getproperty('USUARIO'));
				$mensaje->settitulo('Error de Validación de Programa.');
				$mensaje->setcuerpo("Usted no tiene permisos para ejecutar este programa.");
				$mensaje->mostrar();
			}

		$object->setproperty('alta', 0);
		$object->setproperty('baja', 0);
		$object->setproperty('modificacion', 0);
		$object->setproperty('consulta', 0);
		$object->setproperty('especial1', 0);
		$object->setproperty('especial2', 0);
		$object->setproperty('especial3', 0);
		$object->setproperty('especial4', 0);
		$object->setproperty('especial5', 0);
			
   		for (my $tindice=0; $tindice<$querypermisos->getcantfilas(); $tindice++)
		{
		  if ($arreglopermisos->[$tindice]{'alta'} eq "S")
		  	{$object->setproperty('alta', 1);}
		  if ($arreglopermisos->[$tindice]{'baja'} eq "S")
		  	{$object->setproperty('baja', 1);}
		  if ($arreglopermisos->[$tindice]{'modificacion'} eq "S")
		  	{$object->setproperty('modificacion', 1);}
		  if ($arreglopermisos->[$tindice]{'consulta'} eq "S")
		  	{$object->setproperty('consulta', 1);}
		  if ($arreglopermisos->[$tindice]{'especial1'} eq "S")
		  	{$object->setproperty('especial1', 1);}
		  if ($arreglopermisos->[$tindice]{'especial2'} eq "S")
		  	{$object->setproperty('especial2', 1);}
		  if ($arreglopermisos->[$tindice]{'especial3'} eq "S")
		  	{$object->setproperty('especial3', 1);}
		  if ($arreglopermisos->[$tindice]{'especial4'} eq "S")
		  	{$object->setproperty('especial4', 1);}
		  if ($arreglopermisos->[$tindice]{'especial5'} eq "S")
		  	{$object->setproperty('especial5', 1);}
		}
	
		####
		#### Actualizo históricos de acceso a programas
		####
		
		my $queryhistorial = Std::Query->new($conexion);
		$queryhistorial->queryrecord("SELECT sse_ult_acceso FROM seg_historial WHERE id_usuario='$cod_usuario' AND cod_programa= '$id_programa'");				
		my $valoreshistorial = $queryhistorial->getdatos();		

		if ($valoreshistorial->{'sse_ult_acceso'} ne "")
			{
			 my $queryupdate="UPDATE seg_historial SET sse_ult_acceso = " . time . " WHERE id_usuario='$cod_usuario' AND cod_programa= '$id_programa'";
			 
			 my $query = Std::Query->new($conexion); 
			 $query->ejecuta($queryupdate); 
			}
       	else
       		{
			 my $queryinsert="INSERT INTO seg_historial (id_usuario, cod_programa, sse_ult_acceso) VALUES ('" . $cod_usuario . "','" . $id_programa . "'," . time . ")";
			 
			 my $query = Std::Query->new($conexion); 
			 $query->ejecuta($queryinsert); 
			}	
			
		 my $queryhistoricos = Std::Query->new($conexion);
		 $queryhistoricos->querymultiple("SELECT * FROM seg_historial WHERE id_usuario='$cod_usuario' ORDER BY sse_ult_acceso DESC");		
	
  		 if ($queryhistoricos->getcantfilas() > $Std::Config::cantaccesoshistoricos)
  			{

  			 my $arreglohistoricos = $queryhistoricos->getfilas();
  			 my $indiceaux = $Std::Config::cantaccesoshistoricos-1;

			 my $querydelete="DELETE FROM seg_historial WHERE id_usuario='$cod_usuario' AND sse_ult_acceso < " . $arreglohistoricos->[$indiceaux]{'sse_ult_acceso'};

		 
			 my $query = Std::Query->new($conexion); 
			 $query->ejecuta($querydelete); 
			}				

	  }
	else
	  {
		my $mensaje = Seg::Mensaje->new($object->getproperty('CONEXION'));

		$mensaje->setusuario($object->getproperty('USUARIO'));
		$mensaje->settitulo('Usuario o Programa Nulos');
		$mensaje->setcuerpo("El usuario o el programa son nulos. No se puede realizar la validación de permisos.");
		$mensaje->mostrar();
	  }					
	  	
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

sub tienepermiso{
	my $object= shift;
	my $permiso = shift;
	
	if ($object->getproperty($permiso))
		{return 1;}
	else
		{return 0;}
}

1;
