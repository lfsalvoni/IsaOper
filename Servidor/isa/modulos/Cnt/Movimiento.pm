 #!/usr/bin/perl
##############################################################################
# Nombre Clase: 	Operacion
# Ubicación:		Ope
# Descripción: 		Administra Operaciones
#
# Version:				1.00
# Fecha de Release:		29-12-2009
# Autor: Martha Quinteros
##############################################################################
package Cnt::Movimiento;
use strict;
use Std::Solapas;
use Cnt::Config;
use Cnt::Container;
use Std::Config;
use Std::Fecha;
use Std::Hora;
use Spreadsheet::WriteExcel;
use MIME::QuotedPrint;
use MIME::Base64;


sub new {
	my $class        = shift;
	my $conexion     = shift;
	my $nro_mov = shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $nro_mov ne "" ) {
		$object->getCabeceraMovimiento($nro_mov);
		# $object->getEstadoActualOperacion();
	 }
	else {
		$object->inicializoMovimiento();
	}

	return $object;
}

################################################
# Función : getCabeceraMovimiento
# Desc:  Cargo el objeto movimiento con los datos de la cabecera del mismo
################################################
sub getCabeceraMovimiento {
	my $object       = shift;
	my $nro_mov		 = shift;

	my $fechaaux	= Std::Fecha->new();
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	$query_stmt = "SELECT  ";
	$query_stmt .= "    mc.nro_mov, ";
	$query_stmt .= "    mc.id_linea, ";
	$query_stmt .= "    l.linea_name as linea_descrip, ";
	$query_stmt .= "    mc.tipo_mov, ";
	$query_stmt .= "    cmovs.tipo_mov_descrip, ";
	$query_stmt .= $fechaaux->getSqlServerSelect('mc.fecha_mov', 'fecha_mov') . ", ";
	$query_stmt .= "    mc.origen, ";
	$query_stmt .= "    mc.observaciones, ";
	$query_stmt .= "    mc.pod,	";
	$query_stmt .= "    mc.pol,	";
	$query_stmt .= "    mc.fnd,	";
	$query_stmt .= "    mc.id_viaje,	";
	$query_stmt .= "    mc.condition,	";
	$query_stmt .= "    mc.archivo,	";
	$query_stmt .= "    mc.usuario_carga,	";
	$query_stmt .= $fechaaux->getSqlServerSelect('mc.fecha_carga', 'fecha_carga') . " ";
	$query_stmt .= " FROM cnt_mov_containers_cab mc, cnt_cod_movimientos cmovs, cnt_lines l";
	$query_stmt .= " WHERE nro_mov = " . $nro_mov;
	$query_stmt .= " AND   mc.tipo_mov = cmovs.tipo_mov";
	$query_stmt .= " AND   mc.id_linea = cmovs.id_linea";
	$query_stmt .= " AND   mc.id_linea = l.id_line";

	my $query_rec = $query->queryrecord($query_stmt);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty( 'nro_mov',   			$query_rec->{'nro_mov'} );
	$object->setProperty( 'id_linea', 	  		$query_rec->{'id_linea'} );
	$object->setProperty( 'linea_descrip', 	  	$query_rec->{'linea_descrip'} );
	$object->setProperty( 'tipo_mov', 			$query_rec->{'tipo_mov'} );
	$object->setProperty( 'tipo_mov_descrip', 	$query_rec->{'tipo_mov_descrip'} );
	$object->setProperty( 'fecha_mov', 			$query_rec->{'fecha_mov'} );
	$object->setProperty( 'origen',				$query_rec->{'origen'} );
	$object->setProperty( 'observaciones',		$query_rec->{'observaciones'} );
	$object->setProperty( 'pod', 				$query_rec->{'pod'} );
	$object->setProperty( 'pol', 				$query_rec->{'pol'} );
	$object->setProperty( 'fnd', 				$query_rec->{'fnd'} );
	$object->setProperty( 'id_viaje', 			$query_rec->{'id_viaje'} );
	$object->setProperty( 'condition', 			$query_rec->{'condition'} );
	$object->setProperty( 'archivo',			$query_rec->{'archivo'} );
	$object->setProperty( 'fecha_carga',		$query_rec->{'fecha_carga'} );
	$object->setProperty( 'usuario_carga',		$query_rec->{'usuario_carga'} );
	
	return 1;
}

################################################
# Función : eliminoMovimiento
# Desc:  Borro la cabecera y el detalle del movimiento seleccionado
################################################

sub eliminoMovimiento {
	my $object 				= shift;
	
	my $result = "";
	$Std::Config::debugging_digikol->ShowOnDebug('Begin transaccion Eliminar Movimiento <br>');
	my $query	= Std::Query->new($object->{'CONEXION'});		
	$query->inittran(); 

	#===========================================
	# Cargo array con contenedores del movimiento
	#===========================================
	my $txtconsulta = "";
	$txtconsulta = "SELECT id_container FROM cnt_mov_containers_det";
	$txtconsulta .= " WHERE nro_mov 	= " . $object->getProperty('nro_mov');
	$query->querymultiple($txtconsulta);
	my $arreglocontainers	= $query->getfilas();
	my $cantcontainers   	= $query->getcantfilas();

		
	#===========================================
	# Elimino Detalle Movimientos
	#===========================================
	my $txtconsulta = "";
	$txtconsulta = "DELETE FROM cnt_mov_containers_det";
	$txtconsulta .= " WHERE nro_mov 	= " . $object->getProperty('nro_mov');
	$result = $query->ejecutatran($txtconsulta);
			
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo fallo borrar detalle.....<br>');
		$query->rollbacktran(); 
		return $result;
	}
		
	#===========================================
	# Elimino Cabecera
	#===========================================
	$txtconsulta = "DELETE FROM cnt_mov_containers_cab";
	$txtconsulta .= " WHERE nro_mov 	= " . $object->getProperty('nro_mov');
	$result = $query->ejecutatran($txtconsulta);
			
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo fallo borrar cabecera.....<br>');
		$query->rollbacktran(); 
		return $result;
	}
	
	#===========================================
	# Actualizo los contenedores del movimiento eliminado
	#===========================================
	for ( my $i=0; $i< $cantcontainers; $i++)
	{

		$Std::Config::debugging_digikol->ShowOnDebug('Contenedor: ' . $arreglocontainers->[$i]{'id_container'} . '<br>');
		my $containeraux = Cnt::Container->new($object->{'CONEXION'}, $arreglocontainers->[$i]{'id_container'});
		
		(my $ult_mov_gral, my $code_mov, my $r_cod_mov) = $containeraux->ObtengoUltimoMovGeneral();

		my $txtconsulta = "";
		$txtconsulta = "UPDATE cnt_containers";
		$txtconsulta .= " SET  act_mov = '" . $ult_mov_gral . "'"; 
		$txtconsulta .= " WHERE id_container 	= '" . $arreglocontainers->[$i]{'id_container'} . "'";

		$Std::Config::debugging_digikol->ShowOnDebug('Ejecuto consulta ' . $txtconsulta);

			$result = $query->ejecutatran($txtconsulta);
			
		if ($result) 
		{	
			$Std::Config::debugging_digikol->ShowOnDebug('No continuo fallo borrar detalle.....<br>');
			$query->rollbacktran(); 
			return $result;
		}

	}
	
	
	
	# Si llego hasta aca es por que pudo Borrar el movimiento
	$query->committran(); 
	return $result;
}

################################################
# Función : actualizoCabeceraMovimiento
# Desc:  Actualizo la tabla cabecera del movimiento
################################################

sub actualizoCabeceraMovimiento {
	
	my $object        		= shift;
	

	my $errores="";
	my $fecha_mov 		= Std::Fecha->new($object->getProperty('fecha_mov')); # Modificar cuando se pasa a ISA
	
	#===========================================
	# Actualizo datos de la cabecera
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE cnt_mov_containers_cab";
	$txtconsulta .= " SET fecha_mov 	=  '" . $fecha_mov->getFecha('DB')	 	. "', ";
	$txtconsulta .= "     origen		= '" . $object->getProperty('origen')	. "', ";
	$txtconsulta .= "     pod			= '" . $object->getProperty('pod')		. "',";
	$txtconsulta .= "     pol			= '" . $object->getProperty('pol')		 	. "',";
	$txtconsulta .= "     fnd			= '" . $object->getProperty('fnd'). "', ";
	$txtconsulta .= "     condition		= '" . $object->getProperty('condition'). "', ";
	$txtconsulta .= "     observaciones	= '" . $object->getProperty('observaciones'). "', ";
	$txtconsulta .= "     id_viaje		= '" . $object->getProperty('id_viaje'). "' ";
	$txtconsulta .= " WHERE nro_mov 	= " . $object->getProperty('nro_mov');

	$query->ejecuta($txtconsulta);

	return $errores;
}
################################################
# Función : ObtengoNroMovimiento
# Desc:  Grabo registro de cabecera del movimiento
################################################

sub ObtengoNroMovimiento {
	
	my $object 				= shift;
	
	my $query = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	my $result = "";
	$txtconsulta .= " SELECT max(nro_mov) + 1 as nro_mov ";
	$txtconsulta .= "   FROM cnt_mov_containers_cab ";
	my $id_rec       = $query->queryrecord($txtconsulta);
	my 	$nro_mov = $id_rec->{'nro_mov'};
	if ( !$nro_mov ) {
		$nro_mov = 1;
	}
	
	return $nro_mov;
}

################################################
# Función : graboMovimientoCabecera
# Desc:  Grabo registro de cabecera del movimiento
################################################

sub graboMovimientoCabecera {
	my $object 				= shift;
	my $nro_mov				= shift;
	

	my $fecha_mov = "";
	my $hora_mov = "";
	if ( $object->getProperty('fecha_mov'))
		{	
			my $dia = substr($object->getProperty('fecha_mov'), 0,10);
			my $hora = substr( $object->getProperty('fecha_mov'), 11,6);
			$Std::Config::debugging_digikol->ShowOnDebug('dia: ' .  $dia . " --- "  . '<br>');
			
			$fecha_mov 		= Std::Fecha->new($dia);
			if ( $hora ne "" )
			{
				$hora =~ s/^\s+//; #remove leading spaces
				$hora =~ s/\s+$//; #remove trailing spaces
				$hora_mov 		= Std::Hora->new($hora, $Std::Config::time_fmt);
			}	
			
		} # Modificar cuando se pasa a ISA
	
	my $result = "";			
	#===========================================
	# Grabo la Tabla de Items de la Operacion
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO cnt_mov_containers_cab ( ";
	$txtconsulta .= "  nro_mov, ";
	$txtconsulta .= "  id_linea, ";
	$txtconsulta .= "  tipo_mov, ";
	$txtconsulta .= "  fecha_mov, ";
	$txtconsulta .= "  origen, ";
	$txtconsulta .= "  observaciones	, ";
	$txtconsulta .= "  pod, ";
	$txtconsulta .= "  pol, ";
	$txtconsulta .= "  fnd, ";
	$txtconsulta .= "  id_viaje, ";
	$txtconsulta .= "  condition, ";
	$txtconsulta .= "  fecha_carga, ";
	$txtconsulta .= "  archivo, ";
	$txtconsulta .= "  usuario_carga ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    " . $nro_mov	. " ,";
	$txtconsulta .= "    " . $object->getProperty('id_linea')			. " ,";
	$txtconsulta .= "   '" . $object->getProperty('tipo_mov')			. "',";
	if ( !$fecha_mov )
		{$txtconsulta .= "   getdate(), ";}
	else	
		{ 	my $fecha_insert= $fecha_mov->getFecha('DB');
			if ( $hora_mov ) { 
				$fecha_insert .= " " .	$hora_mov->getHora('DB'); 
			} 
			$txtconsulta .= "   '" . $fecha_insert . "',";
		}
	$txtconsulta .= "   '" . $object->getProperty('origen')				. "',";
	$txtconsulta .= "   '" . $object->getProperty('observaciones') 		. "',";
	$txtconsulta .= "   '" . $object->getProperty('pod')				. "',";
	$txtconsulta .= "   '" . $object->getProperty('pol')				. "',";
	$txtconsulta .= "   '" . $object->getProperty('fnd')				. "',";
	$txtconsulta .= "   '"  . $object->getProperty('id_viaje')			. "' ,";
	$txtconsulta .= "   '" . $object->getProperty('condition')			. "', ";
	$txtconsulta .= "   getdate(), "; # Fecha de carga
	$txtconsulta .= "   '" . $object->getProperty('archivo')			. "', ";
	$txtconsulta .= "   '" . $object->getProperty('usuario_carga')			. "' ";
	$txtconsulta .= " ) ";

	$Std::Config::debugging_digikol->ShowOnDebug('gen cabecera movimiento: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	return ( $result)	;
}
################################################
# Función : graboMovimientoDetalle
# Desc:  Grabo detalle para ese movimiento
################################################

sub graboMovimientoDetalle {

	my $object 				= shift;
	my $nro_linea			= shift;
	my $id_container		= shift;
	my $fecha_ingreso		= shift;
	my $peso_bruto			= shift;
	my $peso_neto			= shift;
	my $id_cargo			= shift;
	my $booking				= shift;
	my $estado				= shift;
	
	my $result = "";
	my $fecha_ingr ;
	
	if ( $fecha_ingreso){
		$fecha_ingr 		= Std::Fecha->new($fecha_ingreso); # Modificar cuando se pasa a ISA
	}	
	#===========================================
	# Grabo la Tabla de Items de la Operacion
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO cnt_mov_containers_det ( ";
	$txtconsulta .= "   nro_mov, ";
	$txtconsulta .= "   nro_linea, ";
	$txtconsulta .= "   id_container, ";
	$txtconsulta .= "   id_estado_util, ";
	$txtconsulta .= "   fecha_ingreso, ";
	$txtconsulta .= "   peso_bruto, ";
	$txtconsulta .= "   peso_neto, ";
	$txtconsulta .= "   id_cargo, ";
	$txtconsulta .= "   booking, ";
	$txtconsulta .= "   id_depot, ";
	$txtconsulta .= "   value_real, ";
	$txtconsulta .= "   value_usd, ";
	$txtconsulta .= "   id_client, ";
	$txtconsulta .= "   id_transport, ";
	$txtconsulta .= "   dvry_auto, ";
	$txtconsulta .= "   id_destino, ";
	$txtconsulta .= "   remarks, ";
	$txtconsulta .= "   cod_autorizacion ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    " . $object->getProperty('nro_mov') . ",";
	$txtconsulta .= "    " . $nro_linea						. " ,";
	$txtconsulta .= "   '" . $id_container 				. "' ,";
	if ( $estado ){
		$txtconsulta .= "   " . $estado					. ","; # estado
	}else{
		$txtconsulta .= "   NULL,"; # estado
	}
	if ( $fecha_ingreso ){
		$txtconsulta .= "   '" . $fecha_ingr->getFecha('DB')					. "',"; # cambiar para la base de ISA
	}else{
		$txtconsulta .= "   NULL,"; # cambiar para la base de ISA
	}
	if ( $peso_bruto ){
		$txtconsulta .= "   " . $peso_bruto 	       			. ",";
	}else{	
		$txtconsulta .= "   NULL,"; # peso bruto
	}
	if ( $peso_neto ){
		$txtconsulta .= "   " . $peso_neto 	       			. ",";
	}else{	
		$txtconsulta .= "   NULL,"; # peso neto
	}	
	$txtconsulta .= "    '" . $id_cargo						. "' , ";
	$txtconsulta .= "    '" . $booking						. "' , ";
	$txtconsulta .= "    '" . $object->getProperty('id_depot')	. "' , ";
	
	if ( $object->getProperty('value_real') ){
		$txtconsulta .= "   " . $object->getProperty('value_real')	. ", ";
	}else{	
		$txtconsulta .= "   NULL,"; # $value_real
	}
	if ( $object->getProperty('value_usd') ){
		$txtconsulta .= "   " . $object->getProperty('value_usd')	. ", ";
	}else{	
		$txtconsulta .= "   NULL,"; # $value_usd
	}
	if ( $object->getProperty('id_client') ){
		$txtconsulta .= "   " . $object->getProperty('id_client')	. ", ";
	}else{	
		$txtconsulta .= "   NULL,"; # $id_client
	}
	if ( $object->getProperty('id_transport') ){
		$txtconsulta .= "   " . $object->getProperty('id_transport')	. ", ";
	}else{	
		$txtconsulta .= "   NULL,"; # $id_transport
	}
	$txtconsulta .= "    '" . $object->getProperty('dvry_auto')	. "', ";
	$txtconsulta .= "    '" . $object->getProperty('id_destino')	. "' , ";
	$txtconsulta .= "    '" . $object->getProperty('remarks')	. "', ";
	$txtconsulta .= "    '" . $object->getProperty('cod_autorizacion')	. "' ";
	$txtconsulta .= " ) ";

	$Std::Config::debugging_digikol->ShowOnDebug('gen detalle movimiento: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	return  $result ;	
	
}

################################################
# Función : inicializoMovimiento
# Desc:  Inicializo objeto Movimiento
################################################
sub inicializoMovimiento {
	my $object = shift;

	$object->setProperty( 'nro_mov',      '' );
	$object->setProperty( 'id_linea',          '' );
	$object->setProperty( 'tipo_mov',        '' );
	$object->setProperty( 'fecha_mov', '' );
	$object->setProperty( 'origen',  '' );
	$object->setProperty( 'observaciones',  	'' );
	$object->setProperty( 'pod',  	'' );
	$object->setProperty( 'pol',  	'' );
	$object->setProperty( 'fnd',  	'' );
	$object->setProperty( 'id_viaje',    '' );
	$object->setProperty( 'condition', '' );
	
	return 1;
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

################################################
# Función : getBotonera
# Desc:  Genero botonera del objeto Movimiento
################################################

sub getBotonera() {
	my $object 	= shift;
	my $tipo 	= shift;

	my $txt_botonera="";

	### Seteo imagen para el boton Editar cotización
	my $tagimgedit 	= Std::HTMLObject->new();
	$tagimgedit->setproperty('tipo','img');
	$tagimgedit->setproperty('name','img_edit');
	$tagimgedit->setproperty('alt','Editar Movimiento');

	### Seteo imagen para el boton Editar Inhabilitado
	my $tagimgeditinhab 	= Std::HTMLObject->new();
	$tagimgeditinhab->setproperty('tipo','img');
	$tagimgeditinhab->setproperty('name','img_edit');
	$tagimgeditinhab->setproperty('alt','No se puede editar el movimiento');

	### Seteo imagen para el boton Ver o Consultar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_view');
	if ($tipo eq "GRANDE")
		{$tagimgview->setproperty('alt','Consulta del movimiento');}
	else
		{$tagimgview->setproperty('alt','Ver movimiento');}

	### Seteo imagen para el boton Eliminar
	my $tagimgdelete	= Std::HTMLObject->new();
	$tagimgdelete->setproperty('tipo','img');
	$tagimgdelete->setproperty('name','img_delete');
	$tagimgdelete->setproperty('alt','Eliminar Movimiento');

	### Seteo imagen para el boton Eliminar Inhabilitado
	my $tagimgdeleteinhab	= Std::HTMLObject->new();
	$tagimgdeleteinhab->setproperty('tipo','img');
	$tagimgdeleteinhab->setproperty('name','img_delete');
	$tagimgdeleteinhab->setproperty('alt','No se puede eliminar el movimiento');

	### Seteo imagen para el boton Imprimir
	my $tagimgproformar	= Std::HTMLObject->new();
	$tagimgproformar->setproperty('tipo','img');
	$tagimgproformar->setproperty('name','img_proformar');
	$tagimgproformar->setproperty('alt','Generar excel del movimiento');

	### Seteo imagen para el boton Imprimir Inhabilitado
	my $tagimgproformarinhab	= Std::HTMLObject->new();
	$tagimgproformarinhab->setproperty('tipo','img');
	$tagimgproformarinhab->setproperty('name','img_proformarinahb');
	$tagimgproformarinhab->setproperty('alt','No se puede generar excel del movimiento');

	
	my $atributos=undef;
	if ($tipo eq "GRANDE")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgedit->setproperty('src',$Std::Theme::botoneditargde);
			$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditargdeinhab);
			$tagimgview->setproperty('src',$Std::Theme::botonconsultargde);
			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminargde);
			$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminargdeinhab);
			$tagimgproformar->setproperty('src',$Std::Theme::botonproformargde);
			$tagimgproformarinhab->setproperty('src',$Std::Theme::botonproformargdeinhab);
		
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgedit->setproperty('src',$Std::Theme::botoneditar);
			$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditarinhab);
			$tagimgview->setproperty('src',$Std::Theme::botonconsultar);
			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminar);
			$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminarinhab);
			$tagimgproformar->setproperty('src',$Std::Theme::botonproformar);
			$tagimgproformarinhab->setproperty('src',$Std::Theme::botonproformarinhab);
			
		}

	$tagimgedit->setproperty('atributos',$atributos);
	$tagimgeditinhab->setproperty('atributos',$atributos);
	$tagimgview->setproperty('atributos',$atributos);
	$tagimgdelete->setproperty('atributos',$atributos);
	$tagimgdeleteinhab->setproperty('atributos',$atributos);
	$tagimgproformar->setproperty('atributos',$atributos);
	$tagimgproformarinhab->setproperty('atributos',$atributos);
	
	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	# Armo celda de Visualizacion
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	if ($tipo eq "GRANDE")
		{$linktag->setproperty('href', $Cnt::Config::cgilismovimientos);}
	else
		{$linktag->setproperty('href', $Cnt::Config::cgicargamovimientos . "?action=view&id=" . $object->getProperty('nro_mov'));}
	$linktag->setproperty('content',$tagimgview->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','ver');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content',$linktag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	# Armo celda de Impresión de Proforma
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkprint');
	$linktag->setproperty('href', $Cnt::Config::cgigenerarexcels . "?id=" . $object->getProperty('nro_mov'));
	$linktag->setproperty('content',$tagimgproformar->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','Generar_ex');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content',$linktag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	
	# Armo celda de Edición (Solo si está en etapa de Cotización) y es la botonera grande
	if ($tipo eq "GRANDE")
		{
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkeditar');
			$linktag->setproperty('href', $Ope::Config::cgicotizar . "?action=edit&id=" . $object->getProperty('nro_mov'));
			$linktag->setproperty('content',$tagimgedit->gethtml());
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','editar');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$linktag->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$txt_botonera.=$tag->gethtml();
		}

	
	# Armo celda de Eliminación (Solo si está en etapa de Cotización)
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkdelete');
	$linktag->setproperty('href', "javascript:elimina('este Movimiento','" . $Cnt::Config::cgicargamovimientos . "?action=delete&id=" . $object->getProperty('nro_mov') . "');");
	$linktag->setproperty('content',$tagimgdelete->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','delete');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content',$linktag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

################################################
# Función : getBotoneraContainers
# Desc:  Genero Botonera para container del movimiento
################################################

sub getBotoneraContainers() {
	my $object 			= shift;
	my $mov				= shift;
	my $linea			= shift;
	my $permite_delete	= shift;
	my $tipo			= shift;
	
	my $txt_botonera="";

	
	my $tagimgedit 	= Std::HTMLObject->new();
	$tagimgedit->setproperty('tipo','img');
	$tagimgedit->setproperty('name','img_edit');
	$tagimgedit->setproperty('alt','Editar Detalle');

	my $tagimgeditinhab	= Std::HTMLObject->new();
	$tagimgeditinhab->setproperty('tipo','img');
	$tagimgeditinhab->setproperty('name','img_edit_inhab');
	$tagimgeditinhab->setproperty('alt','No se puede editar el Det. Mov');

	my $tagimgdelete	= Std::HTMLObject->new();
	$tagimgdelete->setproperty('tipo','img');
	$tagimgdelete->setproperty('name','img_delete');
	$tagimgdelete->setproperty('alt','Eliminar Item');

	my $tagimgdeleteinhab	= Std::HTMLObject->new();
	$tagimgdeleteinhab->setproperty('tipo','img');
	$tagimgdeleteinhab->setproperty('name','img_delete_inhab');
	$tagimgdeleteinhab->setproperty('alt','No se puede eliminar Item');

	
	my $atributos=undef;
	if ($tipo eq "GRANDE")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgedit->setproperty('src',$Std::Theme::botoneditargde);
			$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditargdeinhab);
			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminargde);
			$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminargdeinhab);
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgedit->setproperty('src',$Std::Theme::botoneditar);
			$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditarinhab);
			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminar);
			$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminarinhab);
		}

	$tagimgedit->setproperty('atributos',$atributos);
	$tagimgdelete->setproperty('atributos',$atributos);
	
	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\">\n";
	$txt_botonera.="	<tr>\n";

	
	# Armo celda de Edición
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkeditar');
	$linktag->setproperty('href', $Cnt::Config::cgicargamovimientos . "?action=edititem&id=" . $linea );
	$linktag->setproperty('content',$tagimgedit->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','editar');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	if  ( $object->SePuedeEditar() )
		{$tag->setproperty('content',$linktag->gethtml());}
	else
		{$tag->setproperty('content',$tagimgeditinhab->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	# Armo celda de Eliminacion
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkdelete');
	$linktag->setproperty('href', "javascript:elimina('este Contenedor','" . $Ope::Config::cgicargamovimientos . "?action=deleteitem&id=" . $linea . "');");
	$linktag->setproperty('content',$tagimgdelete->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','ver');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	if  ( $object->SePuedeEditar() || ( $permite_delete eq "S" ))
		{$tag->setproperty('content',$linktag->gethtml());}
	else
		{$tag->setproperty('content',$tagimgdeleteinhab->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();
	
	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}


sub getDatosContainersMovimiento() {
	my $object			= shift;
	my $id_container	= shift;
	

	my $retorno;
	my $txt_errores = "";

	my $fechaaux	= Std::Fecha->new();

	my $queryst="";
	$queryst =" SELECT ";
	$queryst.="		mc.nro_mov, ";
	$queryst.="		mc.tipo_mov,";
	$queryst.="		mc.id_linea,";
	$queryst.="		l.linea_name,";
	$queryst.="		mc.pol,";
	$queryst.="		mc.pod,";
	$queryst.="		mc.fnd,";
	$queryst.="		mc.id_viaje,";
	$queryst.="		mc.condition,";
	$queryst.= $fechaaux->getSqlServerSelect('mc.fecha_mov', 'fecha_mov') . ", ";
	$queryst.="		CONVERT(varchar(8), mc.fecha_mov, 108) as hora_mov, ";
	$queryst.="		md.nro_linea,";
	$queryst.="		md.id_container,";
	$queryst.="		c.id_type,";
	$queryst.="		tp.type_name as type_name,";
	$queryst.= $fechaaux->getSqlServerSelect('md.fecha_ingreso', 'fecha_ingreso') . ", ";
	$queryst.=" 	CONVERT(varchar(8), md.fecha_ingreso, 108) as hora_ingreso, ";
	$queryst.="		md.peso_bruto,";
	$queryst.="		md.peso_neto,";
	$queryst.="		md.id_cargo,";
	$queryst.="		cc.cargo_name,";
	$queryst.="		c.act_estado,";
	$queryst.="		md.booking, ";
	$queryst.="		md.id_depot, ";
	$queryst.="		md.value_real, ";
	$queryst.="		md.value_usd, ";
	$queryst.="		md.id_client,";
	$queryst.="		cl.descripcion as client_name,";
	$queryst.="		md.remarks,";
	$queryst.="		md.cod_autorizacion,";
	$queryst.="		md.id_transport,";
	$queryst.="		t.transport_name,";
	$queryst.="		md.dvry_auto,";
	$queryst.="		md.id_destino ";
	$queryst.=" FROM 	 cnt_mov_containers_cab mc LEFT JOIN cnt_lines l ON mc.id_linea = l.id_line , ";
	$queryst.="			cnt_containers c, cnt_containers_types tp, cnt_containers_cargo cc, ";
	$queryst.="			cnt_mov_containers_det md LEFT JOIN cnt_clients cl 		ON md.id_client = cl.id_client";
	$queryst.="			                          LEFT JOIN cnt_transports t 	ON md.id_transport = t.id_transport";
	$queryst.=" WHERE  md.nro_mov = mc.nro_mov";
	$queryst.="		AND  md.id_container = c.id_container";
	$queryst.="		AND c.id_type = tp.id_type";
	$queryst.="		AND md.id_cargo = cc.id_cargo";
	$queryst.="		AND md.nro_mov = " . $object->getProperty('nro_mov');
	if ( $id_container ) {
		$queryst.="		AND md.id_container = '" . $id_container . "' ";
	}	
	$queryst.=" ORDER BY md.nro_linea, md.id_container, md.fecha_ingreso  ";

	$Std::Config::debugging_digikol->ShowOnDebug('Containers del movimiento: ' . $queryst . '<br>');
	my $queryitems		= Std::Query->new($object->{'CONEXION'});
	$queryitems->querymultiple($queryst);
	my $arregloitems	= $queryitems->getfilas();
	my $cantitems   	= $queryitems->getcantfilas();

    if ( $cantitems != 0 ){
        return $arregloitems, $cantitems, $txt_errores;
    
	}else{
            $txt_errores = "No hay contenedores asociados a este movimiento. ";
	        return "","",$txt_errores;
	}        
}

sub GetTablaMovimientos() {
	my $object			= shift;
	
	my $queryst="";

	my $fechaaux	= Std::Fecha->new();
	
	$queryst =" SELECT ";
	$queryst.="		mc.nro_mov, ";
	$queryst.="		mc.tipo_mov,";
	$queryst.="		md.nro_linea,";
	$queryst.="		md.id_container,";
	$queryst.="		c.id_type,";
	$queryst.="		tp.type_name as type_name,";
	$queryst.= $fechaaux->getSqlServerSelect('md.fecha_ingreso', 'fecha_ingreso') . ", ";
	$queryst.="		md.peso_bruto,";
	$queryst.="		md.peso_neto,";
	$queryst.="		md.id_cargo,";
	$queryst.="		cc.cargo_name,";
	$queryst.="		md.id_estado_util,";
	$queryst.="		ce.desc_estado,";
	$queryst.="		md.booking,";
	$queryst.="		md.id_depot,";
	$queryst.="		md.value_real,";
	$queryst.="		md.value_usd,";
	$queryst.="		md.id_client,";
	$queryst.="		cl.descripcion as client_name,";
	$queryst.="		md.remarks,";
	$queryst.="		md.cod_autorizacion,";
	$queryst.="		md.id_transport,";
	$queryst.="		t.transport_name,";
	$queryst.="		md.dvry_auto,";
	$queryst.="		md.id_destino ";
	$queryst.=" FROM 	 cnt_mov_containers_cab mc, ";
	$queryst.="			cnt_containers c, cnt_containers_types tp, cnt_containers_cargo cc, ";
	$queryst.="			cnt_mov_containers_det md 
						LEFT JOIN cnt_clients cl 			ON md.id_client = cl.id_client 
						LEFT JOIN cnt_estados_containers ce ON md.id_estado_util = ce.id_estado
						LEFT JOIN cnt_transports t 			ON md.id_transport = t.id_transport ";
	$queryst.=" WHERE  md.nro_mov = mc.nro_mov";
	$queryst.="		AND  md.id_container = c.id_container";
	$queryst.="		AND c.id_type = tp.id_type";
	$queryst.="		AND md.id_cargo = cc.id_cargo";
	##$queryst.="		AND md.id_estado_util = ce.id_estado ";
	$queryst.="		AND md.nro_mov = " . $object->getProperty('nro_mov');
	$queryst.=" ORDER BY md.nro_linea, md.id_container, md.fecha_ingreso  ";

	$Std::Config::debugging_digikol->ShowOnDebug('Containers del movimiento: ' . $queryst . '<br>');
	my $queryitems		= Std::Query->new($object->{'CONEXION'});
	$queryitems->querymultiple($queryst);
	my $arregloitems	= $queryitems->getfilas();
	my $cantitems   	= $queryitems->getcantfilas();

    my $listado_html	="";
    my $validaciones	="";

	if ( ($object->getProperty('tipo_mov') eq 'DAM_PEDAUT') or ($object->getProperty('tipo_mov') eq 'DAM_AUTORIZ'))
	{
		$listado_html = $object->getTablaMov_DAMAGES($arregloitems, $cantitems);
	}else
	{
		$listado_html = $object->getTablaMovGral($arregloitems, $cantitems);
	}

	return $listado_html;
}

sub getTablaMov_DAMAGES{

	my $object			= shift;
	my $arregloitems	= shift;
	my $cantitems		= shift;
	
	my $listado_html = "";
	
    $listado_html .= "<table border=\"1\" cellpadding=\"1\" cellspacing=\"1\" width = \"99%\">\n";

    #==== Header de la Columna Nro Linea
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_linea');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Nro.');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Container
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_container');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Container');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Tipo
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_tipocont');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Tipo');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Proveedor
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_carga');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Carga');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Proveedor
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_estado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Estado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Proveedor
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_depot');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Depot');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Tipo
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_value_real');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Valor.Real');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Tipo
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_value_usd');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Valor.USD');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	if ( $object->getProperty('tipo_mov') eq 'DAM_PEDAUT'){
		#==== Header de la Columna Tipo
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_id_client');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Cliente');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}else{
		#==== Header de la Columna Tipo
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cod_autorizacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Cod. Autorización');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}	
	#==== Header de la Columna Tipo
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_remarks');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Remarks');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
    for (my $x_items=0; $x_items<$cantitems; $x_items++)
	 {
        $listado_html .= "<tr>\n";
	
		#==== Detalle de la Columna Nro. Linea
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arregloitems->[$x_items]{'nro_linea'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna container
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','container_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arregloitems->[$x_items]{'id_container'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna tipo contenedor
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tipo_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arregloitems->[$x_items]{'type_name'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna cargo name
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','carga_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arregloitems->[$x_items]{'cargo_name'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna estado
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','estado_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arregloitems->[$x_items]{'desc_estado'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna depot
		my $content = "";
		if ($arregloitems->[$x_items]{'id_depot'}){
			$content = $arregloitems->[$x_items]{'id_depot'};
		}else{
			$content = "&nbsp";	
		}	
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','id_depot_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna value_real
		if ($arregloitems->[$x_items]{'value_real'}){
			$content = $arregloitems->[$x_items]{'value_real'};
		}else{
			$content = "&nbsp";	
		}	
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','value_real_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna value_real
		if ($arregloitems->[$x_items]{'value_usd'}){
			$content = $arregloitems->[$x_items]{'value_usd'};
		}else{
			$content = "&nbsp";	
		}	
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','value_usd_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		if ( $object->getProperty('tipo_mov') eq 'DAM_PEDAUT'){
			#==== Detalle de la Columna id_client
			if ($arregloitems->[$x_items]{'id_client'}){
				$content = $arregloitems->[$x_items]{'client_name'};
			}else{
				$content = "&nbsp";	
			}	
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','id_client_' . $x_items);
		}else{
			#==== Detalle de la Columna id_client
			if ($arregloitems->[$x_items]{'cod_autorizacion'}){
				$content = $arregloitems->[$x_items]{'cod_autorizacion'};
			}else{
				$content = "&nbsp";	
			}	
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cod_autorizacion_' . $x_items);
		}	
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna remarks
		if ($arregloitems->[$x_items]{'remarks'}){
			$content = $arregloitems->[$x_items]{'remarks'};
		}else{
			$content = "&nbsp";	
		}	
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','remarks_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		# Acciones		
		my $containeraux	= Cnt::Container->new($object->{'CONEXION'},$arregloitems->[$x_items]{'id_container'});
		my $permite_delete = 'Y';
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$containeraux->getBotonera());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
	 }

   #==== Imprimo Fila Final
   if ($cantitems == 0)
   	{
		#==== Movimiento sin contenedores
	   $listado_html .= "<tr>\n";

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','no_hay_items');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Esta Movimiento aún no tiene contenedores.');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
   	}
   else
	{
        $listado_html .= "<tr>\n";

		#====  Pie de la Columna Nro
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_totales');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','Totales');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#====  Pie de la Columna Containers
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_cont');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#====  Pie de la Columna tipo
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_tipo');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#====  Pie de la Columna tipo
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_tipo');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#====  Pie de la Columna cargo
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_cargo');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#====  Pie de la Columna Booking
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_booking');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#====  Pie de la Columna fecha_ingreso
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_id_depot');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#====  Pie de la Columna Estado
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_estado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#====  Pie de la Columna Estado
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_valor_usd');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#====  Pie de la Columna Estado
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_id_cliente');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#====  Pie de la Columna Estado
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_remark');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Acciones
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_acciones');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
	}

   $listado_html .= "</table>\n";

   return $listado_html	;
}
sub getTablaMovGral{

	my $object			= shift;
	my $arregloitems	= shift;
	my $cantitems		= shift;
	
	my $listado_html = "";
	
    $listado_html .= "<table border=\"1\" cellpadding=\"1\" cellspacing=\"1\" width = \"99%\">\n";

    #==== Header de la Columna Nro Linea
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_linea');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Nro.');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Container
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_container');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Container');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Tipo
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_tipocont');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Tipo');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Proveedor
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_carga');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Carga');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Proveedor
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_estado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Estado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Proveedor
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_booking');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Booking');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Tipo
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha_ingreso');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha ');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
    for (my $x_items=0; $x_items<$cantitems; $x_items++)
	 {
        $listado_html .= "<tr>\n";
	
		#==== Detalle de la Columna Nro. Linea
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arregloitems->[$x_items]{'nro_linea'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna container
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','container_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arregloitems->[$x_items]{'id_container'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna tipo contenedor
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tipo_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arregloitems->[$x_items]{'type_name'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna cargo name
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','carga_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arregloitems->[$x_items]{'cargo_name'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna estado
		my $content = "";
		if ($arregloitems->[$x_items]{'desc_estado'}){
			$content = $arregloitems->[$x_items]{'desc_estado'};
		}else{
			$content = "&nbsp";	
		}
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','estado_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna booking
		my $content = "";
		if ($arregloitems->[$x_items]{'booking'}){
			$content = $arregloitems->[$x_items]{'booking'};
		}else{
			$content = "&nbsp";	
		}	
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','booking_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna item
		if ($arregloitems->[$x_items]{'fecha_ingreso'}){
			$content = $arregloitems->[$x_items]{'fecha_ingreso'};
		}else{
			$content = "&nbsp";	
		}	
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fechaingreso_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		# Acciones		
		my $containeraux	= Cnt::Container->new($object->{'CONEXION'},$arregloitems->[$x_items]{'id_container'});
		my $permite_delete = 'Y';
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$containeraux->getBotonera());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
	 }

   #==== Imprimo Fila Final
   if ($cantitems == 0)
   	{
		#==== Movimiento sin contenedores
	   $listado_html .= "<tr>\n";

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','no_hay_items');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Esta Movimiento aún no tiene contenedores.');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
   	}
   else
	{
        $listado_html .= "<tr>\n";

		#====  Pie de la Columna Nro
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_totales');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','Totales');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#====  Pie de la Columna Containers
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_cont');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#====  Pie de la Columna tipo
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_tipo');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#====  Pie de la Columna tipo
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_tipo');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#====  Pie de la Columna cargo
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_cargo');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#====  Pie de la Columna Booking
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_booking');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#====  Pie de la Columna fecha_ingreso
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_fechaingreso');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#====  Pie de la Columna Estado
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_estado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Acciones
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_acciones');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
	}

   $listado_html .= "</table>\n";

   return $listado_html;
}

sub getCantidadContainers {

	my $object 				= shift;
	
	my $query = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	
	$txtconsulta .= " SELECT count(*) cant_containers";
	$txtconsulta .= "   FROM cnt_mov_containers_det ";
	$txtconsulta .= "   WHERE nro_mov = " . $object->getProperty('nro_mov') ;
	my $id_rec       = $query->queryrecord($txtconsulta);
	return 	 $id_rec->{'cant_containers'};
	
}


sub SePuedeAjustar {
	my $object = shift;
	my $retorno=1;

	 #Si todavía se esta Cotizando o si está cerrada No se puede Ajustar
	if  (( $object->getProperty('id_estado_actual') eq 'BO' ) || ( $object->getProperty('id_estado_actual') eq 'CE' ))
		{$retorno=0;}

	return $retorno;
}

sub SePuedeAgregarComprobante {
	my $object = shift;
	my $retorno=1;

	 #Si todavía se esta Cotizando o si está cerrada No se puede Ajustar
	if  (( $object->getProperty('id_estado_actual') eq 'BO' ) || ( $object->getProperty('id_estado_actual') eq 'CE' ) ||
			( $object->getProperty('id_estado_actual') eq 'PR' ) || ( $object->getProperty('id_estado_actual') eq 'NO' ) )
		{$retorno=0;}

	return $retorno;
}

sub SePuedeEditar {
	my $object = shift;
	my $retorno = 1;

	 #Solo se puede editar en estado Borrador
	if  ( $object->getProperty('id_estado_actual') ne 'BO' )
		{$retorno=0;}

	return $retorno;
}

sub insert {

	my $object 				= shift;
	my $arreglocontainers 	= shift;
	my $cant_registros		= shift;
	my $tipo_mov			= shift;
	my $fecha_mov			= shift;
	
	my $nro_mov	= 0;
	my $result = "";
	my $se_grabadet	= "";
    my $se_actdetcarga = "";
	my $reg_grabados = 0;
	my $reg_nograbados = 0;
	my $mensajes = "";

	$mensajes  .= "============================================================<br>";
	$mensajes  .= "PROCESANDO MOVIMIENTO " . $tipo_mov . "<br>";
	$mensajes  .= "<br>";
	
	my $query	= Std::Query->new($object->{'CONEXION'});		
	$query->inittran(); 
	$Std::Config::debugging_digikol->ShowOnDebug('..............................................<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('GRABO MOV : ' . $tipo_mov . '  <br>');
	$Std::Config::debugging_digikol->ShowOnDebug('..............................................<br>');
	# Obtengo un nro. de movimiento, seteo armador ( id_linea)
	$nro_mov = $object->ObtengoNroMovimiento();
	$object->setProperty('nro_mov', $nro_mov);
	$object->setProperty('id_linea',  $Cnt::Config::linea);
	
	#  Primero inserto registros en la tabla de detalle en el caso de que el movimiento no haya sido cargado previamente.
	for ( my $i=0; $i< $cant_registros; $i++)
	{
		$se_grabadet = 'Y';
		$se_actdetcarga = 'N';
		$Std::Config::debugging_digikol->ShowOnDebug('Contenedor: ' . $arreglocontainers->[$i]{'id_container'} . '<br>');
		my $containeraux = Cnt::Container->new($object->{'CONEXION'}, $arreglocontainers->[$i]{'id_container'});
		my $existe_container = $containeraux->existeContainer();
		
		##############################################################################################
		# ANALIZO TIPO DE CARGA
		# Obtengo el código de carga del contenedor en el movimiento.
		##############################################################################################
		my $carga = "";
		if ( $arreglocontainers->[$i]{'carga'})
		{
				$carga = $containeraux->getCodCarga($arreglocontainers->[$i]{'carga'});
				# Verifico si la carga cambio en el caso del que el contenedor ya existiera. Lo informo
				if ( ($carga ne $containeraux->getProperty('act_cargo')) and ($existe_container eq 'Y'))
				{
					# Informo que cambio la carga para ese contenedor
					$mensajes .= " El contenedor " . $arreglocontainers->[$i]{'id_container'} . " cambió de tipo de carga: De " 
									. $containeraux->getProperty('act_cargo') . " --> " . $carga . " .<br>";
					$se_actdetcarga = 'Y';
				}	
		}else
		{
			# Si el movimiento no contiene info sobre la carga ...tomo la carga asociada al contenedor
			$carga = $containeraux->getProperty('act_cargo');
			if ( !$carga ){
				# Si el contenedor no tiene este dato...cargo código 0 ( No informa carga)
				$carga = 0;
			}	
			##$Std::Config::debugging_digikol->ShowOnDebug('Carga del contenedor: ' . $containeraux->getProperty('act_cargo') . '....<br>');
		}
		##############################################################################################
		# ANALIZO ESTADO
		# 
		##############################################################################################
		# Obtengo el código de estado del contenedor en el movimiento.
		my $estado = "";
		
		if ( $arreglocontainers->[$i]{'estado'})
		{
			$estado 	= $containeraux->getCodEstado( $arreglocontainers->[$i]{'estado'}, $arreglocontainers->[$i]{'desc_estado'});
			# Verifico hubo un cambio de estado
				if ( ($estado ne $containeraux->getProperty('act_estado')) and ($existe_container eq 'Y'))
				{
					# Se produjo un cambio de estado.
					## DEBO GRABAR OTRO MOVIMIENTO
					$mensajes .= " El contenedor " . $arreglocontainers->[$i]{'id_container'} . " necesito registrar otro movimiento .<br>";
				}	
		}else{
			# Si el movimiento no contiene info sobre la carga ...tomo la carga asociada al contenedor
			$estado = $containeraux->getProperty('act_estado');
			if ( !$estado ){
				# Si el contenedor no tiene este dato...cargo código 0 ( No informa carga)
				$estado = 0;
			}
		}

		$Std::Config::debugging_digikol->ShowOnDebug('Estado del contenedor: ' . $estado . '....<br>');
		if ( $existe_container eq 'Y') {
			
			my $ult_mov = $containeraux->ObtengoUltimoMov();
			$Std::Config::debugging_digikol->ShowOnDebug('ULT MOV: ' . $ult_mov . '....<br>');
			# Verifico que el último movimiento no sea el moviemiento a cargar.
			if (($ult_mov eq $tipo_mov)){
				### El último movimiento grabado es el mismo que se quiere grabar....
				#$mensajes .= " El contenedor " . $arreglocontainers->[$i]{'id_container'} . " ya tiene este movimiento. No se genera en mov.<br>";
				$se_grabadet = 'N';
			}
			
			# Se trata de informar con WARNING aquellos containers que se informaron como reparado yel ultimpo
			# movimiento no fue una solicitud de reparacion 
			
			if ($tipo_mov eq 'REPARADO' and $se_grabadet eq 'Y') {
				(my $ult_mov_gral, my $code_mov, my $r_cod_mov) = $containeraux->ObtengoUltimoMovGeneral();
				if ($tipo_mov ne $ult_mov_gral and $ult_mov_gral ne 'DAM_AUTORIZ') {
					$mensajes .= " WARNING: Para el contenedor " . $arreglocontainers->[$i]{'id_container'} 
							. " fue informado un movimiento tipo " . $tipo_mov 
							. " y el ultimo movimiento fue " . $ult_mov_gral . ".<br>";	
				}
			}
			
			# Verifico que no se cargue otro movimiento igual, a pesar de que no sean consecutivos....
			$Std::Config::debugging_digikol->ShowOnDebug('TIPO MOV: ' . $tipo_mov . '....<br>');
			my $fecha_mov_tipo = $containeraux->ObtengoFechaMovTipo($tipo_mov);
			
			$Std::Config::debugging_digikol->ShowOnDebug('FECHA: ' . $fecha_mov_tipo . '....<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('FECHA: ' . $arreglocontainers->[$i]{'fecha_ingreso'} . '....<br>');
			if ( $arreglocontainers->[$i]{'fecha_ingreso'})	{
				if ( $fecha_mov_tipo eq $arreglocontainers->[$i]{'fecha_ingreso'}) {
					#$mensajes .= " El contenedor " . $arreglocontainers->[$i]{'id_container'} . " ya tiene este movimiento. No se genera en mov.<br>";
					$se_grabadet = 'N';
				}
			}			
		}
			
		# Seteo valores en el objeto movimiento
		$containeraux->setProperty('act_cargo', $carga);
		$containeraux->setProperty('act_estado', $estado);
		$containeraux->setProperty('act_mov', $tipo_mov);
		
		# Modifico el contenedor o lo creo según el caso
		if ( $existe_container eq 'Y'  )
		{
			if ($se_grabadet eq 'Y' or $se_actdetcarga eq 'Y')
			{
				$result = $containeraux->update();
				if ($result) 
				{	
					$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló update contenedor.....<br>');
					$query->rollbacktran(); 
					return ( 0, $result );
				}	
			}
		}else {	
			my $tipo	= $containeraux->getCodTipo( $arreglocontainers->[$i]{'tipo'});
			$containeraux->setProperty('id_container', 	$arreglocontainers->[$i]{'id_container'});
			$containeraux->setProperty('id_type', 		$tipo);
			$containeraux->setProperty('id_owner', 		$object->getProperty('id_linea'));
			$containeraux->setProperty('tipo_owner', 'LINEA');
			# Creo el contenedor
			$result = $containeraux->graboContainer();
			if ($result) 
			{	
			$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló insert contenedor.....<br>');
			$query->rollbacktran(); 
			return ( 0, $result );
			}	
		
		}
		#Seteo renglon
		$object->setProperty('id_container', 	$arreglocontainers->[$i]{'id_container'});
		$object->setProperty('nro_linea', 		$i+1);
		$object->setProperty('id_estado_util', 	$estado);
		$object->setProperty('id_cargo', 		$carga);
		$object->setProperty('fecha_ingreso', 	$arreglocontainers->[$i]{'fecha_ingreso'});
		$object->setProperty('id_depot', 		$arreglocontainers->[$i]{'id_depot'});
		$object->setProperty('value_real', 		$arreglocontainers->[$i]{'value_real'});
		$object->setProperty('value_usd', 		$arreglocontainers->[$i]{'value_usd'});
		$object->setProperty('id_client', 		$arreglocontainers->[$i]{'id_client'});
		$object->setProperty('remarks', 		$arreglocontainers->[$i]{'remarks'});
		$object->setProperty('booking', 		$arreglocontainers->[$i]{'booking'});
		$object->setProperty('id_transport', 	$arreglocontainers->[$i]{'id_transport'});
		$object->setProperty('dvry_auto', 		$arreglocontainers->[$i]{'dvry_auto'});
		$object->setProperty('id_destino', 		$arreglocontainers->[$i]{'id_destino'});
		$object->setProperty('cod_autorizacion', $arreglocontainers->[$i]{'cod_autorizacion'});
		
	
		if ( $se_grabadet eq 'Y' or $se_actdetcarga eq 'Y' )
		{
			$result = $object->graboMovimientoDetalle($i+1, $arreglocontainers->[$i]{'id_container'}, $arreglocontainers->[$i]{'fecha_ingreso'},
							"", "", $carga, $arreglocontainers->[$i]{'booking'}, $estado);
			if ($result) 
			{	
				$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló insert renglones.....<br>');
				$query->rollbacktran(); 
				return ( 0, $result );
			}	
			$reg_grabados++;
		} else {
			$reg_nograbados++;
		} 
	
	} # For de detalle del movimmiento
	
	
	if ( $reg_grabados > 0 ){
		$Std::Config::debugging_digikol->ShowOnDebug('Sigo....inserto cabecera... .<br>');
		# El movimiento generó detalle ...grabo cabecera...
		$object->setProperty('tipo_mov', $tipo_mov);
		$object->setProperty('condition', 'E');
		if ( $fecha_mov )
			{$object->setProperty('fecha_mov', $fecha_mov);}
		$result = $object->graboMovimientoCabecera($nro_mov);
		$Std::Config::debugging_digikol->ShowOnDebug('Valor de Result: ..' . $result . '... .<br>');
		if ($result) 
		{	
			$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló insert movimiento cabecera.....<br>');
			$query->rollbacktran(); 
			return ( 0, $result );
		}	
		#comit
		#Si llego hasta aca es por que pudo grabar toda la informacion
		$query->committran(); 

		$mensajes  .= "------------------------------------------------------------<br>";
		$mensajes  .= "   Movimiento generado<br>";
	}else{
		
		$query->rollbacktran(); 
		$result = "No grabo movimiento " . $tipo_mov . " Ya existe. <br>";
		$mensajes  .= "------------------------------------------------------------<br>";
		$mensajes  .= "Movimiento NO generado<br>";
	}	

	if ($reg_grabados) {
		$mensajes  .= "       Registros Procesados con exito  " . $reg_grabados . " <br>";
	}
	if ($reg_nograbados) {
		$mensajes  .= "       Registros duplicados            " . $reg_nograbados . " <br>";
	}
	$mensajes  .= "============================================================<br>";

	return ($nro_mov ,$result, $mensajes);	
	
}
sub generarXlsDamages()
{
	my $object	= 	shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
   
    my $listado_html	="";		
    my $arregloitems	;
	my $cantitems	= 0;
	my $txt_errores = "";
	my $file_name = "";
	
	## Busco codigo de movimiento del armador
	my $codigo_situacion = $object->getCodigoSituation();
	$file_name = $codigo_situacion . "_movement.xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	($arregloitems, $cantitems, $txt_errores) = $object->getDatosContainersMovimiento();
	open F_LOG, "> ../../log/generarXlsDamages.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Cnt::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
	    		
		$worksheet->set_column(0, 3, 15);
		$worksheet->set_column(4, 4, 22);
	    $worksheet->set_column(5, 7, 15);
	    $worksheet->set_column(8, 11, 50);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
	    $worksheet->write($head_line, 0, 'OWNER', 		$header);
	    $worksheet->write($head_line, 1, 'SITUATION', 	$header);
		$worksheet->write($head_line, 2, 'DATE', 		$header);
		$worksheet->write($head_line, 3, 'TIME', 		$header);
		$worksheet->write($head_line, 4, 'CONTAINER', 	$header);
	    $worksheet->write($head_line, 5, 'PLACE'  ,		$header);
	    $worksheet->write($head_line, 6, 'VALUE_REAL',	$header);
		$worksheet->write($head_line, 7, 'VALUE_USD', 	$header);
		if ( $object->getProperty('tipo_mov') eq 'DAM_PEDAUT')
		{
			$worksheet->write($head_line, 8, 'CLIENT', 		$header);
			$worksheet->write($head_line, 9, 'CARGO', 		$header);
			$worksheet->write($head_line, 10, 'REMARKS', 	$header);
		}else{
			$worksheet->write($head_line, 8, 'AUTHORIZATION', $header);
			$worksheet->write($head_line, 9, 'REMARKS', 	  $header);
		}
		
	my $rec_line = $head_line + 1;	
	for (my $x_contenedores=0; $x_contenedores < $cantitems; $x_contenedores++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO recorro id_container ' 
											. $arregloitems->[$x_contenedores]{'id_container'}  . '<br>');
		print F_LOG "=================================================================================================\n";
		print F_LOG " Movimiento : " . $arregloitems->[$x_contenedores]{'tipo_mov'} . 
		            " Linea :   " . $arregloitems->[$x_contenedores]{'nro_linea'} . "\n"; 

		# Armo Linea
	    $worksheet->write($rec_line, 0, $arregloitems->[$x_contenedores]->{'id_linea'} ,   	$f_text);
		$worksheet->write($rec_line, 1, $codigo_situacion							   ,	$f_text);
		if ( $object->getProperty('tipo_mov') eq 'DAM_PEDAUT')
		{
			$worksheet->write($rec_line, 2, $arregloitems->[$x_contenedores]->{'fecha_ingreso'},    $f_date); 
			$worksheet->write($rec_line, 3, $arregloitems->[$x_contenedores]->{'hora_ingreso'},    $f_date); 
		}else{	
			$worksheet->write($rec_line, 2, $arregloitems->[$x_contenedores]->{'fecha_mov'},    $f_date); 
			$worksheet->write($rec_line, 3, $arregloitems->[$x_contenedores]->{'hora_mov'},    $f_date); 
		}	
		$worksheet->write($rec_line, 4, $arregloitems->[$x_contenedores]->{'id_container'}, $f_text);
		$worksheet->write($rec_line, 5, $arregloitems->[$x_contenedores]->{'id_depot'}, $f_text);
		$worksheet->write($rec_line, 6, $arregloitems->[$x_contenedores]->{'value_real'},   $f_text);
		$worksheet->write($rec_line, 7, $arregloitems->[$x_contenedores]->{'value_usd'},    $f_text); 				
		if ( $object->getProperty('tipo_mov') eq 'DAM_PEDAUT')
		{
			$worksheet->write($rec_line, 8, $arregloitems->[$x_contenedores]->{'client_name'},    $f_text); 				
			$worksheet->write($rec_line, 9, $arregloitems->[$x_contenedores]->{'cargo_name'},    $f_text); 
			$worksheet->write($rec_line, 10, $arregloitems->[$x_contenedores]->{'remarks'},		$f_text); 
		}else{
			$worksheet->write($rec_line, 8, $arregloitems->[$x_contenedores]->{'cod_autorizacion'},    $f_text); 				
			$worksheet->write($rec_line, 9, $arregloitems->[$x_contenedores]->{'remarks'},    $f_text); 
		}	
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	   
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución Xls Damages..... \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin Funcion  Movimientos

sub generarXlsLeasings()
{
	my $object = shift;
	
	# OFH y TOF
	  my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
   
    my $listado_html	="";		
    my $arregloitems	;
	my $cantitems	= 0;
	my $txt_errores = "";
	my $file_name = "";
	
	## Busco codigo de movimiento del armador
	my $codigo_situacion = $object->getCodigoSituation();
	$file_name = $codigo_situacion . "_movement.xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	($arregloitems, $cantitems, $txt_errores) = $object->getDatosContainersMovimiento();
	open F_LOG, "> ../../log/generarXlsLeasing.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Cnt::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
	    		
		$worksheet->set_column(0, 3, 15);
		$worksheet->set_column(4, 5, 22);
	    $worksheet->set_column(6, 12, 30);
	    ##$worksheet->set_column(8, 11, 50);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
	    $worksheet->write($head_line, 0, 'OWNER', 		$header);
	    $worksheet->write($head_line, 1, 'SITUATION', 	$header);
		$worksheet->write($head_line, 2, 'CONTAINER', 	$header);
		$worksheet->write($head_line, 3, 'TYPE', 	$header);
		$worksheet->write($head_line, 4, 'PLACE'  ,		$header);
		$worksheet->write($head_line, 5, 'DATE', 		$header);
		$worksheet->write($head_line, 6, 'TIME', 		$header);
		
	    
		if ( $object->getProperty('tipo_mov') eq 'RTN_LEAS')
		{
			$worksheet->write($head_line, 7, 'AUTHORIZATION', 		$header);
			$worksheet->write($head_line, 8, 'CONTRACT', 		$header);
			$worksheet->write($head_line, 9, 'CLIENT', 		$header);
			$worksheet->write($head_line, 10, 'REMARKS', 	  $header);
		} else {
			$worksheet->write($head_line, 6, 'TRANSPORT', 	  $header);
			$worksheet->write($head_line, 7, 'AUTHORIZATION', 	  $header);
			$worksheet->write($head_line, 8, 'DESTINATION', 	  $header);
			$worksheet->write($head_line, 9, 'REMARKS', 	  $header);
		}	
		
		
	my $rec_line = $head_line + 1;	
	for (my $x_contenedores=0; $x_contenedores < $cantitems; $x_contenedores++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO recorro id_container ' 
											. $arregloitems->[$x_contenedores]{'id_container'}  . '<br>');
		print F_LOG "=================================================================================================\n";
		print F_LOG " Movimiento : " . $arregloitems->[$x_contenedores]{'tipo_mov'} . 
		            " Linea :   " . $arregloitems->[$x_contenedores]{'nro_linea'} . "\n"; 

		# Armo Linea
	    $worksheet->write($rec_line, 0, $arregloitems->[$x_contenedores]->{'id_linea'} ,   	$f_text);
		$worksheet->write($rec_line, 1, $codigo_situacion							   ,	$f_text);
		$worksheet->write($rec_line, 2, $arregloitems->[$x_contenedores]->{'id_container'}, $f_text);
		$worksheet->write($rec_line, 3, $arregloitems->[$x_contenedores]->{'type_name'}, $f_text);
		$worksheet->write($rec_line, 4, $arregloitems->[$x_contenedores]->{'id_depot'}, $f_text);
		$worksheet->write($rec_line, 5, $arregloitems->[$x_contenedores]->{'fecha_mov'},    $f_date); 
		$worksheet->write($rec_line, 6, $arregloitems->[$x_contenedores]->{'hora_mov'},    $f_date); 
		
		
		if ( $object->getProperty('tipo_mov') eq 'RTN_LEAS')
		{
			$worksheet->write($rec_line, 7, "",    $f_text); # Authorization				 
			$worksheet->write($rec_line, 8, "",    $f_text); #Contract				
			$worksheet->write($rec_line, 9, $arregloitems->[$x_contenedores]->{'linea_name'},    $f_text); 				
			$worksheet->write($rec_line, 10, $arregloitems->[$x_contenedores]->{'remarks'},		$f_text); 
		}else{
			$worksheet->write($rec_line, 6, $arregloitems->[$x_contenedores]->{'transport_name'},		$f_text); 		
			$worksheet->write($rec_line, 7, $arregloitems->[$x_contenedores]->{'dvry_auto'},		$f_text); 		
			$worksheet->write($rec_line, 8, $arregloitems->[$x_contenedores]->{'id_destino'},		$f_text); 		
			$worksheet->write($rec_line, 9, $arregloitems->[$x_contenedores]->{'remarks'},		$f_text); 		
		}	
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	   
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución Xls Leasing.... \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
}

sub generarXlsReceivedyRpd()
{
	my $object	= 	shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
   
    my $listado_html	="";		
    my $arregloitems	;
	my $cantitems	= 0;
	my $txt_errores = "";
	my $file_name = "";
	
	## Busco codigo de movimiento del armador
	my $codigo_situacion = $object->getCodigoSituation();
	$file_name = $codigo_situacion . "_movement.xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	($arregloitems, $cantitems, $txt_errores) = $object->getDatosContainersMovimiento();
	open F_LOG, "> ../../log/generarXlsReceived.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Cnt::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
	    		
		$worksheet->set_column(0, 3, 15);
		$worksheet->set_column(4, 5, 22);
	    $worksheet->set_column(6, 12, 30);
	    ##$worksheet->set_column(8, 11, 50);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
	    $worksheet->write($head_line, 0, 'OWNER', 		$header);
	    $worksheet->write($head_line, 1, 'SITUATION', 	$header);
		$worksheet->write($head_line, 2, 'DATE', 		$header);
		$worksheet->write($head_line, 3, 'TIME', 		$header);
		$worksheet->write($head_line, 4, 'CONTAINER', 	$header);
	    $worksheet->write($head_line, 5, 'PLACE'  ,		$header);
		if ( $object->getProperty('tipo_mov') eq 'STK_MTY_VACIOS')
		{
			$worksheet->write($head_line, 6, 'CLIENT', 		$header);
			$worksheet->write($head_line, 7, 'CARGO', 		$header);
			$worksheet->write($head_line, 8, 'REMARKS', 	  $header);
		} else {
			$worksheet->write($head_line, 6, 'REMARKS', 	  $header);
		}	
		
		
	my $rec_line = $head_line + 1;	
	for (my $x_contenedores=0; $x_contenedores < $cantitems; $x_contenedores++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO recorro id_container ' 
											. $arregloitems->[$x_contenedores]{'id_container'}  . '<br>');
		print F_LOG "=================================================================================================\n";
		print F_LOG " Movimiento : " . $arregloitems->[$x_contenedores]{'tipo_mov'} . 
		            " Linea :   " . $arregloitems->[$x_contenedores]{'nro_linea'} . "\n"; 

		# Armo Linea
	    $worksheet->write($rec_line, 0, $arregloitems->[$x_contenedores]->{'id_linea'} ,   	$f_text);
		$worksheet->write($rec_line, 1, $codigo_situacion							   ,	$f_text);
		$worksheet->write($rec_line, 4, $arregloitems->[$x_contenedores]->{'id_container'}, $f_text);
		$worksheet->write($rec_line, 5, $arregloitems->[$x_contenedores]->{'id_depot'}, $f_text);
		if ( $object->getProperty('tipo_mov') eq 'STK_MTY_VACIOS')
		{
			$worksheet->write($rec_line, 2, $arregloitems->[$x_contenedores]->{'fecha_ingreso'},    $f_date); 
			$worksheet->write($rec_line, 3, $arregloitems->[$x_contenedores]->{'hora_ingreso'},    $f_date); 
			$worksheet->write($rec_line, 6, $arregloitems->[$x_contenedores]->{'client_name'},    $f_text); 				
			$worksheet->write($rec_line, 7, $arregloitems->[$x_contenedores]->{'cargo_name'},    $f_text); 
			$worksheet->write($rec_line, 8, $arregloitems->[$x_contenedores]->{'remarks'},		$f_text); 
		}else{
			$worksheet->write($rec_line, 2, $arregloitems->[$x_contenedores]->{'fecha_mov'},    $f_date); 
			$worksheet->write($rec_line, 3, $arregloitems->[$x_contenedores]->{'hora_mov'},    $f_date); 
			$worksheet->write($rec_line, 6, $arregloitems->[$x_contenedores]->{'cargo_name'},		$f_text); 		
		}	
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	   
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución Xls Received.... \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 }
 
sub getCodigoSituation()
{
	my $object	=	shift;
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $queryst="";
	$queryst =" SELECT ";
	$queryst.="		mov_code ";
	$queryst.="	FROM cnt_cod_movimientos ";
	$queryst.="	WHERE tipo_mov	= '" . $object->getProperty('tipo_mov') . "' " ;
	my $query_rec = $query->queryrecord($queryst);

	return $query_rec->{'mov_code'};
	
}
	
sub generarXlsDischarge()
{

	my $object	= 	shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $arregloitems	;
	my $cantitems	= 0;
	my $txt_errores = "";
	## Busco codigo de movimiento del armador
	my $codigo_situacion = $object->getCodigoSituation();
	my $file_name = $codigo_situacion . "_movement.xls";
	###my $file_name = "DISCHARGE.xls";
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	($arregloitems, $cantitems, $txt_errores) = $object->getDatosContainersMovimiento();
	open F_LOG, "> ../../log/generarXlsDischarge.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Cnt::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
	    $worksheet->set_column(0, 3, 20);
		$worksheet->set_column(4, 4, 20);
	    $worksheet->set_column(5, 11, 15);
	    $worksheet->set_column(12, 13, 50);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
	    $worksheet->write($head_line, 0, 'OWNER', 		$header);
	    $worksheet->write($head_line, 1, 'CONTAINER', 	$header);
	    $worksheet->write($head_line, 2, 'SITUATION', 	$header);
	    $worksheet->write($head_line, 3, 'POL'  , 		$header);
	    $worksheet->write($head_line, 4, 'POD', 		$header);
		$worksheet->write($head_line, 5, 'FND', 		$header);
		$worksheet->write($head_line, 6, 'VESSEL', 		$header);
		$worksheet->write($head_line, 7, 'VOYAGE', 		$header);
		$worksheet->write($head_line, 8, 'DATE', 		$header);
		$worksheet->write($head_line, 9, 'TIME', 		$header);
		$worksheet->write($head_line, 10, 'CONDITION', 	$header);
		$worksheet->write($head_line, 11, 'REMARKS', 	$header);		
		
	my $rec_line = $head_line + 1;	
	for (my $x_contenedores=0; $x_contenedores < $cantitems; $x_contenedores++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO recorro id_container ' 
											. $arregloitems->[$x_contenedores]{'id_container'}  . '<br>');
		print F_LOG "=================================================================================================\n";
		print F_LOG " Movimiento : " . $arregloitems->[$x_contenedores]{'tipo_mov'} . 
		            " Linea :   " . $arregloitems->[$x_contenedores]{'nro_linea'} . "\n"; 

		## Tengo que buscar código de buque
		(my $codigo_buque, my $codigo_viaje) = $object->getCodigoBuque();
		## Busco código de viaje
		
					
		# Armo Linea
	    $worksheet->write($rec_line, 0, $arregloitems->[$x_contenedores]->{'id_linea'} ,   	$f_text);
		$worksheet->write($rec_line, 1, $arregloitems->[$x_contenedores]->{'id_container'}, $f_text);
		$worksheet->write($rec_line, 2, $codigo_situacion, 		$f_text);
		$worksheet->write($rec_line, 3, $arregloitems->[$x_contenedores]->{'pol'},    		$f_text);
		$worksheet->write($rec_line, 4, $arregloitems->[$x_contenedores]->{'pod'},    		$f_text);
		$worksheet->write($rec_line, 5, $arregloitems->[$x_contenedores]->{'fnd'},    		$f_text); 				
		$worksheet->write($rec_line, 6, $codigo_buque,    	$f_text); 				
		$worksheet->write($rec_line, 7, $codigo_viaje,    	$f_text); 				
		$worksheet->write($rec_line, 8, $arregloitems->[$x_contenedores]->{'fecha_ingreso'},    $f_date); 
		$worksheet->write($rec_line, 9, $arregloitems->[$x_contenedores]->{'hora_ingreso'},    $f_date); 
		$worksheet->write($rec_line, 10, $arregloitems->[$x_contenedores]->{'condition'},    $f_text); 
		$worksheet->write($rec_line, 11, $arregloitems->[$x_contenedores]->{'observaciones'},$f_text); 
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lismovimientos.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin Funcion  Movimientos

sub generarXlsLoadCarga()
{

	my $object	= 	shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $arregloitems	;
	my $cantitems	= 0;
	my $txt_errores = "";
	## Busco codigo de movimiento del armador
	my $codigo_situacion = $object->getCodigoSituation();
	my $file_name = $codigo_situacion . "_movement.xls";
	###my $file_name = "DISCHARGE.xls";
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	($arregloitems, $cantitems, $txt_errores) = $object->getDatosContainersMovimiento();
	open F_LOG, "> ../../log/generarXlsLoadCarga.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Cnt::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
		#$worksheet->set_column(0, 3, 15);
		#$worksheet->set_column(4, 4, 22);
	    #$worksheet->set_column(5, 7, 15);
	    #$worksheet->set_column(8, 11, 50);
	    $worksheet->set_column(0, 3, 15);
		$worksheet->set_column(4, 12, 22);
	    #$worksheet->set_column(5, 7, 15);
	    #$worksheet->set_column(8, 11, 50);
	    
		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
	    $worksheet->write($head_line, 0, 'OWNER', 		$header);
		$worksheet->write($head_line, 1, 'SITUATION', 	$header);
		$worksheet->write($head_line, 2, 'DATE', 		$header);
		$worksheet->write($head_line, 3, 'TIME', 		$header);
		$worksheet->write($head_line, 4, 'CONTAINER', 	$header);
	    $worksheet->write($head_line, 5, 'VESSEL', 		$header);
		$worksheet->write($head_line, 6, 'VOYAGE', 		$header);
	    $worksheet->write($head_line, 7, 'POL'  , 		$header);
	    $worksheet->write($head_line, 8, 'POD', 		$header);
		$worksheet->write($head_line, 9, 'FND', 		$header);
		$worksheet->write($head_line, 10, 'BL', 		$header);
		$worksheet->write($head_line, 11, 'BOOKING', 	$header);
		$worksheet->write($head_line, 12, 'SHIPPER', 	$header);
		$worksheet->write($head_line, 13, 'CONSIGNEE', 	$header);
		$worksheet->write($head_line, 14, 'CONDITIONS', $header);
		$worksheet->write($head_line, 15, 'REMARKS', 	$header);		
		
	my $rec_line = $head_line + 1;	
	for (my $x_contenedores=0; $x_contenedores < $cantitems; $x_contenedores++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO recorro id_container ' 
											. $arregloitems->[$x_contenedores]{'id_container'}  . '<br>');
		print F_LOG "=================================================================================================\n";
		print F_LOG " Movimiento : " . $arregloitems->[$x_contenedores]{'tipo_mov'} . 
		            " Linea :   " . $arregloitems->[$x_contenedores]{'nro_linea'} . "\n"; 

		my $contenedor	= Cnt::Container->new($object->{'CONEXION'}, $arregloitems->[$x_contenedores]{'id_container'});
		my $v_booking	= $contenedor->ObtengoBooking();
		
		## Tengo que buscar código de buque
		(my $codigo_buque, my $codigo_viaje) = $object->getCodigoBuque();
		## Busco código de viaje
		
					
		# Armo Linea
	    $worksheet->write($rec_line, 0, $arregloitems->[$x_contenedores]->{'id_linea'} ,   	$f_text);
		$worksheet->write($rec_line, 1, $codigo_situacion, 		$f_text);
		$worksheet->write($rec_line, 2, $arregloitems->[$x_contenedores]->{'fecha_mov'},    $f_date); 
		$worksheet->write($rec_line, 3, $arregloitems->[$x_contenedores]->{'hora_mov'},    $f_date); 
		$worksheet->write($rec_line, 4, $arregloitems->[$x_contenedores]->{'id_container'}, $f_text);
		$worksheet->write($rec_line, 5, $codigo_buque,    	$f_text); 				
		$worksheet->write($rec_line, 6, $codigo_viaje,    	$f_text); 				
		$worksheet->write($rec_line, 7, $arregloitems->[$x_contenedores]->{'pol'},    		$f_text);
		$worksheet->write($rec_line, 8, $arregloitems->[$x_contenedores]->{'pod'},    		$f_text);
		$worksheet->write($rec_line, 9, $arregloitems->[$x_contenedores]->{'fnd'},    		$f_text); 				
		$worksheet->write($rec_line, 10, $arregloitems->[$x_contenedores]->{'bl'},    		$f_text); 				
		$worksheet->write($rec_line, 11, $v_booking,    		$f_text); 				
		$worksheet->write($rec_line, 12, $arregloitems->[$x_contenedores]->{'shipper'},    		$f_text); 				
		$worksheet->write($rec_line, 13, $arregloitems->[$x_contenedores]->{'consignee'},    		$f_text); 				
		$worksheet->write($rec_line, 14, $arregloitems->[$x_contenedores]->{'condition'},    $f_text); 
		$worksheet->write($rec_line, 15, $arregloitems->[$x_contenedores]->{'observaciones'},$f_text); 
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    $worksheet->write($rec_line, 0, 'Fin del Movimiento', $header  );
	   			

		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lismovimientos.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin Funcion  Movimientos

sub generarXlsDispatched()
{

	my $object	= 	shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $arregloitems	;
	my $cantitems	= 0;
	my $txt_errores = "";
	## Busco codigo de movimiento del armador
	my $codigo_situacion = $object->getCodigoSituation();
	my $file_name = $codigo_situacion . "_movement.xls";
	###my $file_name = "DISCHARGE.xls";
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	($arregloitems, $cantitems, $txt_errores) = $object->getDatosContainersMovimiento();
	open F_LOG, "> ../../log/generarXlsDispatched.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Cnt::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
	    # $worksheet->set_column(0, 5, 20);
	    # $worksheet->set_column(1, 1, 50);
	    # $worksheet->set_column(2, 2, 40);
		$worksheet->set_column(0, 3, 15);
		$worksheet->set_column(4, 12, 22);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
	    $worksheet->write($head_line, 0, 'OWNER', 		$header);
		$worksheet->write($head_line, 1, 'SITUATION', 	$header);
		$worksheet->write($head_line, 2, 'DATE', 		$header);
		$worksheet->write($head_line, 3, 'TIME', 		$header);
		$worksheet->write($head_line, 4, 'CONTAINER', 	$header);
		$worksheet->write($head_line, 5, 'PLACE', 		$header);
	    $worksheet->write($head_line, 6, 'VESSEL', 		$header);
		$worksheet->write($head_line, 7, 'VOYAGE', 		$header);
		$worksheet->write($head_line, 8, 'CLIENT', 		$header);
	    $worksheet->write($head_line, 9, 'POD'  , 		$header);
	    $worksheet->write($head_line, 10, 'FND', 		$header);
		$worksheet->write($head_line, 11, 'CONDITIONS', $header);
		$worksheet->write($head_line, 12, 'BOOKING', 	$header);
		$worksheet->write($head_line, 13, 'REMARKS', 	$header);		
				
		
	my $rec_line = $head_line + 1;	
	for (my $x_contenedores=0; $x_contenedores < $cantitems; $x_contenedores++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO recorro id_container ' 
											. $arregloitems->[$x_contenedores]{'id_container'}  . '<br>');
		print F_LOG "=================================================================================================\n";
		print F_LOG " Movimiento : " . $arregloitems->[$x_contenedores]{'tipo_mov'} . 
		            " Linea :   " . $arregloitems->[$x_contenedores]{'nro_linea'} . "\n"; 

		## Tengo que buscar código de buque
		(my $codigo_buque, my $codigo_viaje) = $object->getCodigoBuque($arregloitems->[$x_contenedores]->{'booking'});
		## Busco código de viaje
		
					
		# Armo Linea
	    $worksheet->write($rec_line, 0, $arregloitems->[$x_contenedores]->{'id_linea'} ,   	$f_text);
		$worksheet->write($rec_line, 1, $codigo_situacion, 		$f_text);
		$worksheet->write($rec_line, 2, $arregloitems->[$x_contenedores]->{'fecha_ingreso'},    $f_date); 
		$worksheet->write($rec_line, 3, $arregloitems->[$x_contenedores]->{'hora_ingreso'},    $f_date); 
		$worksheet->write($rec_line, 4, $arregloitems->[$x_contenedores]->{'id_container'}, $f_text);
		$worksheet->write($rec_line, 5, $arregloitems->[$x_contenedores]->{'id_depot'}, $f_text);
		$worksheet->write($rec_line, 6, $codigo_buque,    	$f_text); 				
		$worksheet->write($rec_line, 7, $codigo_viaje,    	$f_text); 				
		$worksheet->write($rec_line, 8, $arregloitems->[$x_contenedores]->{'id_client'}, $f_text);
		$worksheet->write($rec_line, 9, $arregloitems->[$x_contenedores]->{'pod'},    		$f_text);
		$worksheet->write($rec_line, 10, $arregloitems->[$x_contenedores]->{'fnd'},    		$f_text); 				
		$worksheet->write($rec_line, 11, $arregloitems->[$x_contenedores]->{'condition'},    $f_text); 
		$worksheet->write($rec_line, 12, " ",    $f_text); 
		$worksheet->write($rec_line, 13, $arregloitems->[$x_contenedores]->{'booking'},    		$f_text); 				
		
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    $worksheet->write($rec_line, 0, 'Fin del Movimiento', $header  );
	   			

		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lismovimientos.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin Funcion  Movimientos

 sub generarXlsMovDepositos()
{
	my $object	= 	shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
    
    my $listado_html	="";		
    my $arregloitems	;
	my $cantitems	= 0;
	my $txt_errores = "";
	## Busco codigo de movimiento del armador
	my $codigo_situacion = $object->getCodigoSituation();
	my $file_name = $codigo_situacion . "_movement.xls";
	###my $file_name = "DISCHARGE.xls";
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	($arregloitems, $cantitems, $txt_errores) = $object->getDatosContainersMovimiento();
	open F_LOG, "> ../../log/generarXlsMovDepositos.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Cnt::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
		$worksheet->set_column(0, 3, 15);
		$worksheet->set_column(4, 8, 22);
	    #$worksheet->set_column(5, 7, 15);
	    $worksheet->set_column(9, 13, 50);
		
	    #$worksheet->set_column(0, 5, 20);
	    #$worksheet->set_column(1, 1, 50);
	    #$worksheet->set_column(2, 2, 40);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
	    $worksheet->write($head_line, 0, 'OWNER', 		$header);
	    $worksheet->write($head_line, 1, 'SITUATION', 	$header);
		$worksheet->write($head_line, 2, 'DATE', 		$header);
		$worksheet->write($head_line, 3, 'TIME', 		$header);
		$worksheet->write($head_line, 4, 'CONTAINER', 	$header);
	    $worksheet->write($head_line, 5, 'PLACE'  , 		$header);
		$worksheet->write($head_line, 6, 'TRANSPORT', 		$header);
	    $worksheet->write($head_line, 7, 'AUTHORIZATION', 		$header);
		$worksheet->write($head_line, 8, 'DESTINATION', 		$header);
		$worksheet->write($head_line, 9, 'REMARKS', 	$header);		
		
	my $rec_line = $head_line + 1;	
	for (my $x_contenedores=0; $x_contenedores < $cantitems; $x_contenedores++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO recorro id_container ' 
											. $arregloitems->[$x_contenedores]{'id_container'}  . '<br>');
		print F_LOG "=================================================================================================\n";
		print F_LOG " Movimiento : " . $arregloitems->[$x_contenedores]{'tipo_mov'} . 
		            " Linea :   " . $arregloitems->[$x_contenedores]{'nro_linea'} . "\n"; 

		## Tengo que buscar código de buque
		(my $codigo_buque, my $codigo_viaje) = $object->getCodigoBuque();
		## Busco código de viaje
		
					
		# Armo Linea
	    $worksheet->write($rec_line, 0, $arregloitems->[$x_contenedores]->{'id_linea'} ,   	$f_text);
		$worksheet->write($rec_line, 1, $codigo_situacion, 		$f_text);
		$worksheet->write($rec_line, 2, $arregloitems->[$x_contenedores]->{'fecha_ingreso'},    $f_date); 
		$worksheet->write($rec_line, 3, $arregloitems->[$x_contenedores]->{'hora_ingreso'},    $f_date); 
		$worksheet->write($rec_line, 4, $arregloitems->[$x_contenedores]->{'id_container'}, $f_text);
		$worksheet->write($rec_line, 5, $arregloitems->[$x_contenedores]->{'pol'},    		$f_text);
		$worksheet->write($rec_line, 6, "TZ",    		$f_text);
		$worksheet->write($rec_line, 7, "",    		$f_text); 				
		$worksheet->write($rec_line, 8, $arregloitems->[$x_contenedores]->{'pod'},    $f_text); 
		$worksheet->write($rec_line, 9, $arregloitems->[$x_contenedores]->{'observaciones'},$f_text); 
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    

		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lismovimientos.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin Funcion  Movimientos

sub getCodigoBuque {

	my $object		= shift;
	my $booking 	= shift;
	
		
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $queryst="";
	
	if ( $booking ){
			$queryst =" SELECT ";
			$queryst.="		b.code as buque_code, ";
			$queryst.="		b.nombre as buque_name,";
			$queryst.="		v.codigo_viaje,";
			$queryst.="		v.id_viaje,";
			$queryst.="		b.id_buque ";
			$queryst.="	FROM cnt_buques b, cnt_viajes v ,cnt_bookings boo ";
			$queryst.="	WHERE v.id_buque	= b.id_buque ";
			$queryst.="	AND boo.id_viaje	= v.id_viaje ";
			$queryst.="	AND boo.booking	=  '" . $booking . "' ";
	}else{		
			$queryst =" SELECT ";
			$queryst.="		b.code as buque_code, ";
			$queryst.="		b.nombre as buque_name,";
			$queryst.="		v.codigo_viaje,";
			$queryst.="		v.id_viaje,";
			$queryst.="		b.id_buque ";
			$queryst.="	FROM cnt_buques b, cnt_viajes v ";
			$queryst.="	WHERE v.id_buque	= b.id_buque ";
			$queryst.="	AND v.id_viaje	= " . $object->getProperty('id_viaje') ;
	}		
	my $query_rec = $query->queryrecord($queryst);

		
	return ( $query_rec->{'buque_code'}, $query_rec->{'codigo_viaje'});
	

}


1;
