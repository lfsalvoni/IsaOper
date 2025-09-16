#!C:\perl\bin\perl.exe -w 
##############################################################################
# Nombre Clase: 	Usuario
# Ubicación:		Sef
# Descripción: 		Administra Usuarios del Sistema
# Version:			1.00
# Fecha de Release:	6 de Mayo de 2006
# Autor:			Diego Arcusin
##############################################################################
package Seg::Usuario;

use strict;

use Seg::Config;

sub new{
	my $class		= shift;
	my $object 		= {};
	my $conexion	= shift;
	my $id_usuario	= shift;
	my $password	= shift;
	my $tipoautenticacion	= shift;
	
	bless $object, $class;
	
	
	$object->setcampo('CONEXION', $conexion);

	if ($id_usuario ne "") 
	  {
		my $query = Std::Query->new($conexion);

		$query->queryrecord("SELECT * FROM seg_usuarios WHERE id_usuario = '$id_usuario'");		

				
		$object->asignocampos($query->getdatos());
	  }

	return $object;
}

sub buscoxemail{
	my $object	= shift;
	my $email	= shift;
	
	my $query = Std::Query->new($object->getcampo('CONEXION'));
	$query->queryrecord("SELECT * FROM seg_usuarios WHERE email = '$email'");		
	$object->asignocampos($query->getdatos());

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


sub getProperty {
	my $object = shift;
	my $campo  = shift;

	return $object->{$campo};
}

sub setProperty {
	my $object = shift;
	my $campo  = shift;
	my $valor  = shift;
	$object->{$campo} = $valor;
	return $object->{$campo};
}

sub update_db{
	my $object= shift;

	my $query = Std::Query->new($object->{'CONEXION'});
	
	#=======================================	
	# Actualizo tabla mt_fiestas
	#=======================================		
	my $txtconsulta="";
	$txtconsulta.="UPDATE seg_usuarios ";
	$txtconsulta.="SET id_usuario = '" . $object->getcampo('id_usuario') . "', ";
	$txtconsulta.="nombre = '" . $object->getcampo('nombre') . "', ";
	$txtconsulta.="email = '" . $object->getcampo('email') . "', ";
	$txtconsulta.="password = '" . $object->getcampo('password') . "', ";
	$txtconsulta.="estado = '" . $object->getcampo('estado') . "' ";
	$txtconsulta.="WHERE id_usuario = '$object->{'id_usuario'}'";
	$query->ejecuta($txtconsulta);	
}

sub delete_db{
	my $object= shift;

	my $query = Std::Query->new($object->{'CONEXION'});
	
	#=======================================	
	# Borro tabla mt_fiestas
	#=======================================		
	$query->ejecuta("DELETE FROM mt_usuarios WHERE id_usuario = '$object->{'id_ori'}'");
	
}

sub insert_db{
	my $object= shift;

	my $query = Std::Query->new($object->{'CONEXION'});
	
	#==== CREO EL CODIGO DE FIESTA ========
	my $proc=$$; 
	my$newnum=time; 
	$newnum=substr($newnum,4,5);
	(my $sec,my $min,my $hour,my $mday,my $mon,my $year,my $wday,my $yday,my $isdst) = localtime(time);
	my $mnum = $mon + 1;
	my $id_usuario="$mnum$mday-$newnum$proc";
		
	#=======================================	
	# Inserto en tabla mt_usuario
	#=======================================		
	my $txtconsulta="";
	$txtconsulta.="INSERT INTO mt_usuarios VALUES (";
	$txtconsulta.="'" . $id_usuario . "', ";
	$txtconsulta.="'" . $object->getcampo('nombre') . "', ";
	$txtconsulta.="'" . $object->getcampo('email') . "', ";
	$txtconsulta.="'" . $object->getcampo('password') . "', ";
	$txtconsulta.="'IN');";
	
	$query->ejecuta($txtconsulta);
}

sub autentico{
	my $object				= shift;
	my $passwordencriptado	= shift;
	my $resultado;
	
	my $pwdencriptado= Std::Encripto->new($object->getcampo('CONEXION'));	
	my $passwordenclaro = $pwdencriptado->setencriptado($passwordencriptado);

	if ($object->getcampo('password') eq $passwordenclaro)
		{$resultado = 1;}
	else
		{$resultado = 0;}
			
	return $resultado;
}

sub grabosesion{
	my $object	= shift;

	my $valores;
	
	$valores->{'usuario'} 	= $object->getcampo('id_usuario');
	$valores->{'password'} 	= $object->getcampo('encriptado');
	
	my $nuevasesion = Std::Sesion->new(90);
	$nuevasesion->set($valores);
}

sub getsesion{
	my $object	= shift;
	my $html	= shift;


	my $nuevasesion = Std::Sesion->new(90);
	my $VALORESCOOKIE =	$nuevasesion->get();

	if ($VALORESCOOKIE->{'usuario'} eq "")
		{
			my $mensaje = Seg::Mensaje->new($object->getcampo('CONEXION'));
			 
			if ($html)
				{$mensaje->settemplate('HTML');}
			else
				{$mensaje->settemplate($Seg::Config::templatebase);}
				
			$mensaje->settitulo('Su sesión ha expirado');
			$mensaje->setcuerpo("<br>¡Su sesión ha expirado!<br>Usted deberá loguearse nuevamente.");
			$mensaje->mostrar();
		}
		
	my $query = Std::Query->new($object->getcampo('CONEXION'));
	$query->queryrecord("SELECT * FROM seg_usuarios WHERE id_usuario = '$VALORESCOOKIE->{'usuario'}'");		
	my $datosusuario=$query->getdatos();

	my $pwdencriptado= Std::Encripto->new($object->getcampo('CONEXION'));	
	my $passwordenclarobd = $pwdencriptado->setencriptado($datosusuario->{'password'});
	my $passwordenclarocookie = $pwdencriptado->setencriptado($VALORESCOOKIE->{'password'});

	if ($passwordenclarobd eq $passwordenclarocookie)
		{$object->asignocampos($datosusuario);}
	else
		{
		 my $mensaje = Seg::Mensaje->new($object->getcampo('CONEXION'));
		 
		 $mensaje->settemplate($Seg::Config::templatebase);
		 $mensaje->settitulo('Su sesión ha expirado');
		 $mensaje->setcuerpo("<br>¡Su sesión ha expirado!<br>Usted deberá loguearse nuevamente.");
		 $mensaje->mostrar();
		}
	
	return $object;
}

sub getGrupoUsuario{
	my $object	= shift;
	
	my $queryst="";
	$queryst.=" SELECT cod_grupo ";
	$queryst.=" FROM seg_gruposusuarios ";
	$queryst.=" WHERE cod_usuario = '" . $object->getProperty('id_usuario') . "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Query Grupo del usuario: ' . $queryst . '<br>');

	my $query      	= Std::Query->new( $object->{'CONEXION'} );
	my $query_rec   = $query->queryrecord($queryst);
	my $grupo		= $query_rec->{'cod_grupo'};
			

    return $grupo;
	
}

sub getSucursalUsuario{
	my $object	= shift;
	
	my $queryst="";
	$queryst.=" SELECT suc_x_default ";
	$queryst.=" FROM seg_usuarios ";
	$queryst.=" WHERE id_usuario = '" . $object->getProperty('id_usuario') . "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Query de la sucursal x default: ' . $queryst . '<br>');

	my $query      	= Std::Query->new( $object->{'CONEXION'} );
	my $query_rec   = $query->queryrecord($queryst);
	my $suc_default		= $query_rec->{'suc_x_default'};
			

    return $suc_default;
	
}		

sub asignocampos{
	my $object		= shift;
	my $datosusuario= shift;

	#=======================================	
	# Asigno Datos auxiliares para uso interno
	#=======================================	
	$object->setcampo('id_ori', $datosusuario->{'id_usuario'});

	$object->setcampo('id_usuario', $datosusuario->{'id_usuario'});
	$object->setcampo('nombre', $datosusuario->{'nombre'});
	$object->setcampo('encriptado', $datosusuario->{'password'});
	$object->setcampo('email', $datosusuario->{'email'});
	$object->setcampo('telefono_particular', $datosusuario->{'telefono_particular'});
	$object->setcampo('telefono_laboral', $datosusuario->{'telefono_laboral'});
	$object->setcampo('celular', $datosusuario->{'celular'});
	$object->setcampo('deleted', $datosusuario->{'deleted'});

	my $pwdencriptado= Std::Encripto->new($object->getcampo('CONEXION'));

	$object->setcampo('password', $pwdencriptado->setencriptado($datosusuario->{'password'}));

	return;
}

sub armocomboprogramas{
	my $object			= shift;
	my $programa_default= shift;
	my $nombre_combo	= shift;
	my $soloprogramas	= shift;

	my $p_combo_programas = Std::ComboOpciones->new($nombre_combo,$programa_default); 
	
	my $queryaux="";	
	my $usuarioaux=$object->getcampo('id_usuario');
		
	#### Comienzo proceso ... Armo menú de Módulos en el Perfil

	$queryaux  = "SELECT DISTINCT seg_modulos.cod_modulo, seg_modulos.desc_modulo, seg_tiposprogramas.cod_tipo_programa, seg_tiposprogramas.desc_tipo_programa, seg_programas.* ";
	$queryaux .= " FROM seg_gruposusuarios, seg_programas, seg_permisos, seg_modulos, seg_tiposprogramas";
	$queryaux .= " WHERE cod_usuario = '$usuarioaux' ";
	$queryaux .= "   AND seg_gruposusuarios.cod_grupo =  seg_permisos.cod_grupo ";
	$queryaux .= "   AND seg_permisos.cod_programa = seg_programas.cod_programa ";
	$queryaux .= "   AND seg_programas.cod_modulo = seg_modulos.cod_modulo";
	$queryaux .= "   AND seg_programas.cod_tipo_programa = seg_tiposprogramas.cod_tipo_programa";
	
	if ($soloprogramas)
		{$queryaux .= "   AND seg_programas.cod_tipo_programa != 'htm'";}
		
	$queryaux .= " ORDER BY desc_modulo, desc_tipo_programa, desc_programa";
	
	$Std::Config::debugging_digikol->ShowOnDebug("Usuario.pm: armocomboprogramas ->> " . $queryaux . " <br>");

	my $queryprogramas = Std::Query->new($object->{'CONEXION'});
	$queryprogramas->querymultiple($queryaux);
	my $lista_programas=$queryprogramas->getfilas();

	$p_combo_programas->addopcion('','Sin seleccionar');

	for (my $tindice=0; $tindice<=$queryprogramas->getcantfilas() - 1; $tindice++) {

		my $programa_aux=$lista_programas->[$tindice]->{'cod_programa'};
		my $desc_aux=$lista_programas->[$tindice]->{'desc_modulo'} . ' > ' . $lista_programas->[$tindice]->{'desc_tipo_programa'} . ' > ' . $lista_programas->[$tindice]->{'desc_programa'};

		$p_combo_programas->addopcion($programa_aux,$desc_aux);
	}
				
	return $p_combo_programas->gethtml('N', 'input', 'value');
}


sub getBotonera {
	my $object 			= shift;
	my $permisos		= shift;
	my $botoneraparam 	= shift;

	my $txtbotonera="";

   	

	my $cgiaux=$Seg::Config::cgiabmgen;
	
	$Std::Config::debugging_digikol->ShowOnDebug("En botonera <br>");
	
	if ($botoneraparam eq "FULL")
	    {
		$txtbotonera.="<table width=\"0\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
		$txtbotonera.=" <tr> \n";
		
	 	
		
		# Acción alta
		if (!$permisos->tienepermiso('alta'))
			{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botonagregarnohabilit . "\" width=\"100\" border=\"0\" alt=\"No se puede agregar\"></td>\n";}
		else
			{$txtbotonera.="  <td><a href=\"" . $Seg::Config::cgiusuariosucursal . "?action=alta\"><img src=\"" . $Seg::Config::botonagregargde . "\" width=\"100\" border=\"0\" alt=\"Agregar\"></a></td>\n";}
		# Acción modificación
		if (!$permisos->tienepermiso('modificacion'))
			{$txtbotonera.="  <td><img src=\"" . $Seg::Configbotoneditargdeinhab. "\" width=\"100\" border=\"0\" alt=\"No se puede modificar\"></td>\n";}
		else
			{$txtbotonera.="  <td><a href=\"" .$Seg::Config::cgiusuariosucursal . "?action=edit&id_usuario=" . $object->getProperty('id_usuario') . " \"><img src=\"" . $Seg::Config::botoneditargde . "\" width=\"100\" border=\"0\" alt=\"Editar\"></a></td>\n";}
		# Acción baja
		if (!$permisos->tienepermiso('baja'))
			{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" width=\"100\" border=\"0\" alt=\"No se puede eliminar\"></td>\n";}
		else
			{$txtbotonera.="  <td><a href=\"javascript:eliminaentidad('" . $object->getProperty('id_usuario') . "','" . $object->getProperty('nombre') . "','" . 
												$Seg::Config::cgiusuariosucursal . "?action=delete&id_sucursal=" . $object->getProperty('id_sucursal')  . 
												"&id_usuario=" . $object->getProperty('id_usuario') . "');\"><img src=\"" . $Seg::Config::botoneliminargde . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></a></td>\n";}
		# Acción consulta
		$txtbotonera.="  <td><a href=\"" . $Seg::Config::cgiusuariosucursal . "?action=consulta\"><img src=\"" . $Seg::Config::botonconsultargde . "\" width=\"100\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		$txtbotonera.="  <td><a href=\"javascript:window.print();\"><img src=\"" . $Seg::Config::botonimprimirgde . "\" width=\"100\" border=\"0\"></a></td>\n";
		$txtbotonera.=" </tr>\n";
		$txtbotonera.="</table>\n";
	    }
	elsif ($botoneraparam eq "INICIAL")
	    {	    	
		
		$Std::Config::debugging_digikol->ShowOnDebug("voy por la botonera inicial <br>");
		$txtbotonera.="<table width=\"0\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
		$txtbotonera.=" <tr> \n";

	 	 
		$txtbotonera.="  <td><a href=\"" .  $Seg::Config::cgiusuariosucursal . "?action=alta\"\"><img src=\"" . $Seg::Config::botonagregargde . "\" width=\"100\" border=\"0\" alt=\"Agregar\"></a></td>\n";
		$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneditargdeinhab . "\" width=\"100\" border=\"0\" alt=\"Editar\"></td>\n";
		$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></td>\n";
		$txtbotonera.="  <td><a href=\"" .   $Seg::Config::cgiusuariosucursal . "?action=consulta\"><img src=\"" . $Seg::Config::botonconsultargde . "\" width=\"100\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		$txtbotonera.="  <td><a href=\"javascript:window.print();\"><img src=\"" . $Seg::Config::botonimprimirgde . "\" width=\"100\" border=\"0\"></a></td>\n";
		$txtbotonera.=" </tr>\n";
		$txtbotonera.="</table>\n";
	    }

	return $txtbotonera;
}
sub graboSucursalesUsuarios{
	my $object	 = shift;
	

	my $query = Std::Query->new($object->{'CONEXION'});
	
	if(	!$object->getProperty('id_sucursal') ) {
		return "La Sucursal no puede ser nulo";
	}
	if(	!$object->getProperty('id_usuario') ) {
		return "el Usuario no puede ser nulo";
	}
		
	#=======================================
	# Inserto en tabla seg_sucursalesusuarios
	#=======================================		
	my $txtconsulta="";
	$txtconsulta.="INSERT INTO seg_sucursalesusuarios (id_sucursal, id_usuario) VALUES (";
	$txtconsulta.="'" . $object->getProperty('id_sucursal') . "', ";
	$txtconsulta.="'" . $object->getProperty('id_usuario') . "' ";
	$txtconsulta.=");";
	
	$query->ejecuta($txtconsulta);
}

sub borroSucursalUsuario{
	my $object	 	= shift;
	my $id_sucursal	= shift;
	

	my $query = Std::Query->new($object->{'CONEXION'});
	
	#=======================================	
	# Inserto en tabla seg_sucursalesusuarios
	#=======================================		
	my $txtconsulta="";
	$txtconsulta.="DELETE seg_sucursalesusuarios ";
	$txtconsulta.="WHERE id_usuario = '" . $object->getProperty('id_usuario') . "' ";
	if ( $id_sucursal )
	{
		$txtconsulta.=" AND id_sucursal = '" . $id_sucursal . "'";
	}
	$txtconsulta.=" ; ";
		
	$query->ejecuta($txtconsulta);
}

sub getDatosUsuarioSucursales{
	my $object      	= shift;
		
	
	my $queryst="";
	$queryst.=" SELECT usuc.*, isuc.nombre_sucursal ";
	$queryst.=" FROM seg_sucursalesusuarios usuc, isa_sucursales isuc";
	$queryst.=" WHERE usuc.id_usuario = '" . $object->getProperty('id_usuario') . "' ";
	$queryst.="  AND  usuc.id_sucursal = isuc.id_sucursal ";

	$Std::Config::debugging_digikol->ShowOnDebug('Query Sucursales usuarios: ' . $queryst . '<br>');

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	$query->querymultiple($queryst);
	my $arreglosucursales	= $query->getfilas();
	my $cantsucursales  	= $query->getcantfilas();

    return $arreglosucursales, $cantsucursales;

}

sub getTablaSucursales{
	my $object		= shift;
	my $permisos	= shift;
	
	(my $arreglosucursales, my $cantsucursales) = $object->getDatosUsuarioSucursales();
	
	my $fondo 			= "";
	my $listado_html 	= "";
		
	for (my $x_suc=0; $x_suc<$cantsucursales; $x_suc++)
	 { 	
				 
		if ($fondo eq "#DDDDDD")
              {$fondo = "#EEEEEE";}
        else
              {$fondo = "#DDDDDD";}

		 $listado_html.="<table width=\"100%\" border=\"0\" cellspacing=\"4\" cellpadding=\"0\" bgcolor=\"". $fondo . "\">\n";
		 $listado_html.="  <tr> \n";
		 $listado_html.="         <td class=\"textonormalnegrobold\" width=\"30%\" height=\"29\" align=\"left\">" . 
												$arreglosucursales->[$x_suc]{'nombre_sucursal'} . " </td>\n";
		 $listado_html.="          <td width=\"14%\" height=\"29\"><div align=\"right\">\n";
		 $listado_html.="          <table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\">\n";
		 $listado_html.="            <tr>\n";		 
	 	 $listado_html.="              <td><a href=\"" . $Seg::Config::cgiusuariosucursal   . "?action=edit&id_usuario=" .
											$object->getProperty('id_usuario') . "\"><img src=\"" . 
											$Seg::Config::botoneditar . "\" height=\"25\" border=\"0\" alt=\"Editar\"></a></td>\n";
		if (!$permisos->tienepermiso('baja'))
		   {$listado_html.=" <td><img src=\"" . $Seg::Config::botoneliminarinhab . "\" height=\"25\" border=\"0\" alt=\"No se puede eliminar\"></td>\n";}
		 else	
			{$listado_html.="              <td><a href=\"javascript:eliminaentidad('" . $arreglosucursales->[$x_suc]{'id_sucursal'} . "','" . $arreglosucursales->[$x_suc]{'nombre_sucursal'} . 
												"','" . $Seg::Config::cgiusuariosucursal . "?action=delete&id_sucursal=" . 
												$arreglosucursales->[$x_suc]{'id_sucursal'} . "&id_usuario=" .
												$object->getProperty('id_usuario')	  .  "');\"><img src=\"" . 
												$Seg::Config::botoneliminar . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></a></td>\n";
			}
		 $listado_html.="            </tr>\n";
		 $listado_html.="          	</table>\n";		 
		 
		 $listado_html.="        </div></td>\n";
		 $listado_html.="        </tr>\n";
		 $listado_html.=" </table>\n";		
	   
	}
		
	return $listado_html;	
}
1;
