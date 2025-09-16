 #!/usr/bin/perl
##############################################################################
# Nombre Clase: 	Operacion
# Ubicación:		Ope
# Descripción: 		Administra Operaciones
#
# Version:				1.00
# Fecha de Release:		05/09/2007
# Autor:				Diego Arcusin
##############################################################################
package Ope::Operacion;
use strict;
use Std::Solapas;
use Ope::Prestador;
use Ope::Articulo;
use Ope::Config;
use Ope::Sucursal;
use Tango::Preliquidacion;
use Tango::PED;
use Tango::Adelanto;
use Tango::NC;
use Tango::Config;
use Std::Config;
use Std::Fecha;
use Number::Format;
use Cmp::Config;
use Ope::Documento;
use Mail::Sendmail;
use MIME::QuotedPrint;
use MIME::Base64;
use Excel::Writer::XLSX;
use Ope::PlanCuenta;	
					 
sub new {
	my $class        = shift;
	my $conexion     = shift;
	my $id_operacion = shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $id_operacion ne "" ) {
		$object->getCabeceraOperacion($id_operacion);
		$object->getEstadoActualOperacion();
	}
	else {
		$object->inicializoOperacion();
	}

	return $object;
}

sub getCabeceraOperacion {
	my $object       = shift;
	my $id_operacion = shift;
	
	my $fechaaux	= Std::Fecha->new();
	my $id_plancuentas	= 0;					 

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	$query_stmt = "SELECT  ";
	$query_stmt .= "    id_operacion, ";
	$query_stmt .= "    id_sucursal, ";
	$query_stmt .= "    id_buque, ";
	$query_stmt .= "    id_cliente, ";
	$query_stmt .= "    nro_ext_operacion, ";
	$query_stmt .= "    proforma_emitida, ";
	$query_stmt .= "    inicio, ";
	$query_stmt .= "    fin,	";
	$query_stmt .= "    observaciones,	";
	$query_stmt .= "    pendiente,	";
	$query_stmt .= "    tipo,	";
	$query_stmt .= "    id_tipo_serv,	";
	$query_stmt .= $fechaaux->getSqlServerSelect('fecha_da_sent', 'fecha_da_sent') . ", ";
	$query_stmt .= "    nro_courier,	";
	$query_stmt .= "    profit_estimado,	";
	$query_stmt .= "    cotizacion,	";
	$query_stmt .= "    gen_reclamo,	";
	$query_stmt .= "    cofco,	";
	$query_stmt .= "    prof_ajustado,	";
	$query_stmt .= "    balance,	";
	$query_stmt .= $fechaaux->getSqlServerSelect('fecha_ajustado', 'fecha_ajustado') . ", ";
	$query_stmt .= "    id_usuario_ope,  ";
	$query_stmt .= "    id_planCuentas  ";
	$query_stmt .= " FROM isa_operaciones_cab ";
	$query_stmt .= " WHERE id_operacion = " . $id_operacion;
	##$Std::Config::debugging_digikol->ShowOnDebug('OPERACION.PM : operacion..' . $query_stmt . '..<br>');
	
	my $query_rec = $query->queryrecord($query_stmt);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty( 'id_buque',   		$query_rec->{'id_buque'} );
	$object->setProperty( 'id_sucursal',   		$query_rec->{'id_sucursal'} );
	$object->setProperty( 'id_cliente', 	  	$query_rec->{'id_cliente'} );
	$object->setProperty( 'inicio', 		  	$query_rec->{'inicio'} );
	$object->setProperty( 'fin', 			  	$query_rec->{'fin'} );
	$object->setProperty( 'nro_ext_operacion',	$query_rec->{'nro_ext_operacion'} );
	$object->setProperty( 'proforma_emitida',	$query_rec->{'proforma_emitida'} );
	$object->setProperty( 'id_operacion', 		$query_rec->{'id_operacion'} );
	$object->setProperty( 'id_cotizacion', 		$query_rec->{'id_cotizacion'} );
	$object->setProperty( 'observaciones', 		$query_rec->{'observaciones'} );
	$object->setProperty( 'pendiente', 			$query_rec->{'pendiente'} );
	$object->setProperty( 'fecha_da_sent', 		$query_rec->{'fecha_da_sent'} );
	$object->setProperty( 'nro_courier', 		$query_rec->{'nro_courier'} );
	$object->setProperty( 'profit_estimado', 	$query_rec->{'profit_estimado'} );
	$object->setProperty( 'gen_reclamo', 		$query_rec->{'gen_reclamo'} );
	$object->setProperty( 'cofco', 				$query_rec->{'cofco'} );
	$object->setProperty( 'prof_ajustado', 		$query_rec->{'prof_ajustado'} );
	$object->setProperty( 'balance', 			$query_rec->{'balance'} );
	$object->setProperty( 'fecha_ajustado', 	$query_rec->{'fecha_ajustado'} );
	$object->setProperty( 'id_usuario_ope', 	$query_rec->{'id_usuario_ope'} );
	$object->setProperty( 'tipo', 				$query_rec->{'tipo'} );
	$object->setProperty( 'id_tipo_serv', 		$query_rec->{'id_tipo_serv'} );
	$object->setProperty( 'cotizacion', 		$query_rec->{'cotizacion'} );
	$object->setProperty( 'id_plancuentas', 	$query_rec->{'id_planCuentas'} );																	   
	return 1;
}

sub getEstadoActualOperacion {
	my $object       = shift;

	my $fechaaux	= Std::Fecha->new();

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	$query_stmt = "SELECT  ";
	$query_stmt .= "    id_operacion, ";
	$query_stmt .= "    id_estado, ";
	$query_stmt .= $fechaaux->getSqlServerSelect('isa_operaciones_evolucion.fecha', 'fecha') . " ";
	$query_stmt .= " FROM isa_operaciones_evolucion ";
	$query_stmt .= " WHERE id_operacion = " . $object->getProperty( 'id_operacion');
	$query_stmt .= " AND fecha = (SELECT MAX(fecha) ";
	$query_stmt .= " 					FROM isa_operaciones_evolucion ";
	$query_stmt .= " 					WHERE id_operacion = " . $object->getProperty( 'id_operacion') . ")";

	my $query_rec = $query->queryrecord($query_stmt);

	#=======================================
	# Asigno Datos
	#=======================================
	$object->setProperty( 'id_estado_actual',    $query_rec->{'id_estado'} );
	$object->setProperty( 'fecha_estado_actual', $query_rec->{'fecha'} );
	$object->setProperty( 'desc_estado_actual',	 $object->getDescEstadoOperacion( $query_rec->{'id_estado'} ) );

	return 1;
}

sub getDescEstadoOperacion {
	my $object    = shift;
	my $id_estado = shift;

	my $desc_estado = "Estado Desconocido";

	if    ( $id_estado eq 'BO' ) { $desc_estado = "Cotizando"; }
	elsif ( $id_estado eq 'PR' ) { $desc_estado = "Proformada"; }
	elsif ( $id_estado eq 'NO' ) { $desc_estado = "Nominada"; }
	elsif ( $id_estado eq 'OC' ) { $desc_estado = "OC Emitidas"; }
	elsif ( $id_estado eq 'DE' ) { $desc_estado = "Descartada"; }
	elsif ( $id_estado eq 'CU' ) { $desc_estado = "En Curso"; }
	elsif ( $id_estado eq 'CE' ) { $desc_estado = "Cerrada"; }
	elsif ( $id_estado eq 'SB' ) { $desc_estado = "Submitted"; }

	return $desc_estado;
}

sub graboPuertoCotizacion {
	my $object        	= shift;
	my $id_pais			= shift;
	my $id_puerto     	= shift;
	my $id_terminal		= shift;
	my $tipo_carga      = shift;
	my $tn_carga        = shift;
	my $fecha_entrada 	= shift;
	my $hora_entrada 	= shift;
	my $fecha_salida  	= shift;
	my $hora_salida  	= shift;
	my $arrival_draft 	= shift;
	my $sailing_draft 	= shift;
	my $fondeo			= shift;


	my $errores = "";

	#=======================================
	# Obtengo Ultimo Nro de Parada
	#=======================================
	my $query = Std::Query->new( $object->{'CONEXION'} );

	my $id_rec       = $query->queryrecord("SELECT max(parada) + 1 parada FROM isa_operaciones_puertos WHERE id_operacion = " . $object->getProperty('id_operacion') );
	my $parada = $id_rec->{'parada'};
	if ( !$parada ) {
		$parada = 1;
	}
	
	if ( !$fondeo )
	{
		$fondeo = 0.00;
	}

	my $obj_fecha_entrada = Std::Fecha->new($fecha_entrada);
	my $obj_fecha_salida  = Std::Fecha->new($fecha_salida);

	#===========================================
	# Grabo la Tabla de Puertos de la Operacion
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_operaciones_puertos ( ";
	$txtconsulta .= "   id_operacion, ";
	$txtconsulta .= "   parada, ";
	$txtconsulta .= "   id_pais, ";
	$txtconsulta .= "   id_puerto, ";
	$txtconsulta .= "   id_terminal, ";
	$txtconsulta .= "   tipo_carga, ";
	$txtconsulta .= "   tn_carga, ";
	$txtconsulta .= "   fecha_entrada_programada, ";
	$txtconsulta .= "   hora_entrada_programada, ";
	$txtconsulta .= "   fecha_salida_programada, ";
	$txtconsulta .= "   hora_salida_programada, ";
	$txtconsulta .= "   fecha_entrada_real, ";
	$txtconsulta .= "   hora_entrada_real, ";
	$txtconsulta .= "   fecha_salida_real, ";
	$txtconsulta .= "   hora_salida_real, ";
	$txtconsulta .= "   arrival_draft, ";
	$txtconsulta .= "   sailing_draft, ";
	$txtconsulta .= "   fondeo_rpl ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    " . $object->getProperty('id_operacion') 	. " ,";
	$txtconsulta .= "    " . $parada								. " ,";
	$txtconsulta .= "   '" . $id_pais 								. "',";
	$txtconsulta .= "   '" . $id_puerto 							. "',";
	$txtconsulta .= "    " . $id_terminal							. " ,";
	$txtconsulta .= "   '" . $tipo_carga							. "' ,";
	$txtconsulta .= "    " . $tn_carga							    . " ,";
	$txtconsulta .= "   '" . $obj_fecha_entrada->getFecha('DB') 	. "',";
	$txtconsulta .= "   '" . $hora_entrada 							. "',";
	$txtconsulta .= "   '" . $obj_fecha_salida->getFecha('DB') 		. "',";
	$txtconsulta .= "   '" . $hora_salida 							. "',";
    # SIEMPRE LOS DATOS REALES SON IGUALES A LOS PROGRAMADOS 
    # CUANDO DOY DE ALTA LA PARADA
	$txtconsulta .= "   '" . $obj_fecha_entrada->getFecha('DB') 	. "',";
	$txtconsulta .= "   '" . $hora_entrada 							. "',";
	$txtconsulta .= "   '" . $obj_fecha_salida->getFecha('DB') 		. "',";
	$txtconsulta .= "   '" . $hora_salida 							. "',";
	$txtconsulta .= "    " . $arrival_draft							. " ,";
	$txtconsulta .= "    " . $sailing_draft							. " ,";
	$txtconsulta .= "    " . $fondeo								. "  ";
	$txtconsulta .= " ) ";
	
	##$Std::Config::debugging_digikol->ShowOnDebug('OPERACION.PM --> graboPuertoCotizacion --> Insert puerto: --> ' .  $txtconsulta .  " <br>");

	$query->ejecuta($txtconsulta);

    my $errores_cabecera    = "";
    my $errores_puerto      = "";
	my $valido_costas		= 1;

	
	if  ( $object->getProperty('id_estado_actual') eq 'BO' )
	 {
		###$Std::Config::debugging_digikol->ShowOnDebug('OPERACION.PM --> graboPuertoCotizacion --> Calculo automatico ' .  $Std::Config::calculo_automatico .  " <br>");
		$valido_costas = $object->validoCostas($id_puerto);
		if ( $Std::Config::calculo_automatico eq 'Y'  
				&& $object->getProperty('id_tipo_serv') eq 1
				&& $object->getProperty('tipo') eq 'NORMAL'
				&& $valido_costas )
		{
			$errores_cabecera=$object->CreoItemsCabeceraDefault();
			$errores_puerto=$object->CreoItemsPuertoDefault($parada,$id_puerto,$id_terminal,$tipo_carga, $tn_carga,$obj_fecha_entrada,$hora_entrada,$obj_fecha_salida,$hora_salida, $fondeo);
		}	
     }
	
	return $errores_cabecera . $errores_puerto;
}

sub actualizoPuertoCotizacion {
	my $object        	= shift;
	my $parada			= shift;
	my $id_puerto     	= shift;
	my $id_terminal		= shift;
	my $tipo_carga      = shift;
	my $tn_carga        = shift;
	my $fecha_entrada 	= shift;
	my $hora_entrada 	= shift;
	my $fecha_salida  	= shift;
	my $hora_salida  	= shift;
	my $arrival_draft 	= shift;
	my $sailing_draft 	= shift;
	my $fondeo			= shift;
	
	if ( !$fondeo)
	{
		$fondeo = 0.00;
	} 

	#===========================================
	# Elimino items de la Parada
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "DELETE FROM isa_operaciones_items";
	$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');
	$txtconsulta .= " AND parada			= " . $parada;
	$query->ejecuta($txtconsulta);

	#===========================================
	# Elimino el Puerto de la Operación
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "DELETE FROM isa_operaciones_puertos";
	$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');
	$txtconsulta .= " AND parada			= " . $parada;
	$query->ejecuta($txtconsulta);

	my $obj_fecha_entrada = Std::Fecha->new($fecha_entrada);
	my $obj_fecha_salida  = Std::Fecha->new($fecha_salida);

	#===========================================
	# Grabo la Tabla de Puertos de la Operacion
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_operaciones_puertos ( ";
	$txtconsulta .= "   id_operacion, ";
	$txtconsulta .= "   parada, ";
	$txtconsulta .= "   id_puerto, ";
	$txtconsulta .= "   id_terminal, ";
	$txtconsulta .= "   tipo_carga, ";
	$txtconsulta .= "   tn_carga, ";
	$txtconsulta .= "   fecha_entrada_programada, ";
	$txtconsulta .= "   hora_entrada_programada, ";
	$txtconsulta .= "   fecha_salida_programada, ";
	$txtconsulta .= "   hora_salida_programada, ";
	$txtconsulta .= "   fecha_entrada_real, ";
	$txtconsulta .= "   hora_entrada_real, ";
	$txtconsulta .= "   fecha_salida_real, ";
	$txtconsulta .= "   hora_salida_real, ";
	$txtconsulta .= "   arrival_draft, ";
	$txtconsulta .= "   sailing_draft, ";
	$txtconsulta .= "   fondeo_rpl ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    " . $object->getProperty('id_operacion') 	. " ,";
	$txtconsulta .= "    " . $parada								. " ,";
	$txtconsulta .= "   '" . $id_puerto 							. "',";
	$txtconsulta .= "   '" . $id_terminal							. "',";
	$txtconsulta .= "   '" . $tipo_carga							. "',";
	$txtconsulta .= "   '" . $tn_carga   							. "',";
	$txtconsulta .= "   '" . $obj_fecha_entrada->getFecha('DB') 	. "',";
	$txtconsulta .= "   '" . $hora_entrada 							. "',";
	$txtconsulta .= "   '" . $obj_fecha_salida->getFecha('DB') 		. "',";
	$txtconsulta .= "   '" . $hora_salida 							. "',";
	$txtconsulta .= "   '" . $obj_fecha_entrada->getFecha('DB') 	. "',";
	$txtconsulta .= "   '" . $hora_entrada 							. "',";
	$txtconsulta .= "   '" . $obj_fecha_salida->getFecha('DB') 		. "',";
	$txtconsulta .= "   '" . $hora_salida 							. "',";
	$txtconsulta .= "    " . $arrival_draft							. " ,";
	$txtconsulta .= "    " . $sailing_draft							. " ,";
	$txtconsulta .= "    " . $fondeo								. "  ";
	$txtconsulta .= " ) ";

	$query->ejecuta($txtconsulta);
	
	my $errores_cabecera 	= "";
	my $errores_puerto		= "";

	if ( $object->getProperty('id_tipo_serv') eq 1 )
	{
		$errores_cabecera=$object->CreoItemsCabeceraDefault();
		$errores_puerto=$object->CreoItemsPuertoDefault($parada,$id_puerto,$id_terminal,$tipo_carga, $tn_carga,
														$obj_fecha_entrada,$hora_entrada,$obj_fecha_salida,$hora_salida, $fondeo);
	}													

	return $errores_cabecera . $errores_puerto;
	
	return 1;
}

sub actualizoPuertoRealCotizacion {
	my $object        	    = shift;
	my $parada			    = shift;
	my $fecha_entrada_real 	= shift;
	my $hora_entrada_real 	= shift;
	my $fecha_salida_real  	= shift;
	my $hora_salida_real  	= shift;

	#===========================================
	# Elimino items de la Parada
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";

	my $obj_fecha_entrada_real = Std::Fecha->new($fecha_entrada_real);
	my $obj_fecha_salida_real  = Std::Fecha->new($fecha_salida_real);

	#===========================================
	# Grabo la Tabla de Puertos de la Operacion
	#===========================================
	$txtconsulta .= "UPDATE isa_operaciones_puertos  ";
	$txtconsulta .= "   SET ";
	$txtconsulta .= "   fecha_entrada_real = '" . $obj_fecha_entrada_real->getFecha('DB') 	. "', " ;
	$txtconsulta .= "   hora_entrada_real  = '" . $hora_entrada_real    					. "', ";
	$txtconsulta .= "   fecha_salida_real  = '" . $obj_fecha_salida_real->getFecha('DB') 	. "', ";
	$txtconsulta .= "   hora_salida_real   = '" . $hora_salida_real							. "' ";
	$txtconsulta .= "WHERE id_operacion = " . $object->getProperty('id_operacion') . " "; 
	$txtconsulta .= "AND   parada       = " . $parada ; 

	$query->ejecuta($txtconsulta);

	my $errores_cabecera= "";
	my $errores_puerto="";

	return $errores_cabecera . $errores_puerto;
}

sub actualizoCabeceraCotizacion {
	my $object        		= shift;
	my $recalculo_generales	= shift;

	my $errores="";

	my $obj_fecha_ajustado = Std::Fecha->new($object->getProperty('fecha_ajustado'));
	
	if ( !$object->getProperty('id_tipo_serv'))
		{$object->setProperty('id_tipo_serv', 0);}
		
	if ( !$object->getProperty('balance'))
		{$object->setProperty('balance', 0.00);}
		
	#===========================================
	# Actualizo datos de la cabecera
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE isa_operaciones_cab";
	$txtconsulta .= " SET id_buque 			=  " . $object->getProperty('id_buque')	 	. ", ";
	$txtconsulta .= "     tipo				=  '" . $object->getProperty('tipo')	. "' , ";
	$txtconsulta .= "     id_tipo_serv		=  " . $object->getProperty('id_tipo_serv')	. " , ";
	$txtconsulta .= "     id_cliente		=  " . $object->getProperty('id_cliente')	. ", ";
	$txtconsulta .= "     inicio			= '" . $object->getProperty('inicio')		. "',";
	$txtconsulta .= "     fin				= '" . $object->getProperty('fin')		 	. "',";
	$txtconsulta .= "     observaciones		= '" . $object->getProperty('observaciones'). "', ";
	$txtconsulta .= "     pendiente			= '" . $object->getProperty('pendiente'). "', ";
	$txtconsulta .= "     gen_reclamo		= '" . $object->getProperty('gen_reclamo'). "', ";
	$txtconsulta .= "     cofco				= '" . $object->getProperty('cofco'). "', ";
	$txtconsulta .= "     prof_ajustado		= '" . $object->getProperty('prof_ajustado'). "', ";
	$txtconsulta .= "     balance			= "  . $object->getProperty('balance'). ", ";
	$txtconsulta .= "     fecha_ajustado	= '" . $obj_fecha_ajustado->getFecha('DB'). "', ";
	$txtconsulta .= "     id_usuario_ope	= '" . $object->getProperty('id_usuario_ope'). "' ";
	$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');

	$query->ejecuta($txtconsulta);

	if ($recalculo_generales eq "S" and $object->getProperty('id_tipo_serv') eq 1)
			{$errores=$object->CreoItemsCabeceraDefault();}

	return $errores;
}

sub actualizoCabeceraCotizacionNominacion {
	my $object        		= shift;
	my $recalculo_generales	= shift;

	my $errores="";

	#===========================================
	# Actualizo el buque al momento de nominar
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE isa_operaciones_cab";
	$txtconsulta .= " 		SET id_buque 			=  " . $object->getProperty('id_buque')	 	
							. ", id_cliente 		=  " . $object->getProperty('id_cliente')
							. ", cofco 				=  '" . $object->getProperty('cofco')."' ";
	$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');
		$Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm --> actualizoCabeceraCotizacionNominacion -->  ' . $txtconsulta . '<br>');
	$query->ejecuta($txtconsulta);

	if ($recalculo_generales eq "S" and $object->getProperty('id_tipo_serv') eq 1)
			{$errores=$object->CreoItemsCabeceraDefault();}

	return $errores;
}

sub validoCostas 
{
	my $object		= shift;
	my $id_puerto 	= shift;
	
	my $newPuertoaux = Ope::Puerto->new($object->{'CONEXION'} , $id_puerto);
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= " SELECT id_operacion, id_puerto
							FROM isa_operaciones_puertos p
							WHERE p.parada = (select max(parada ) - 1 from isa_operaciones_puertos p1 where p1.id_operacion = p.id_operacion) 
							AND p.id_operacion 	= " . $object->getProperty('id_operacion');
	$Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm -->validoCostas . traigo ultima parada  -->  ' . $txtconsulta . '<br>');
	my $query_rec = $query->queryrecord($txtconsulta);
	
	if ( $query_rec->{'id_puerto'} )
	{
		my $ultimopuertoaux = Ope::Puerto->new($object->{'CONEXION'} , $query_rec->{'id_puerto'});
		
		$Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm -->validoCostas .Costa anterior  -->  ' . $ultimopuertoaux->getProperty('costa') . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm -->validoCostas .Costa nueva  -->  ' .  $newPuertoaux->getProperty('costa'). '<br>');
		
		if ( (   $newPuertoaux->getProperty('costa') eq 'PAR'  && $ultimopuertoaux->getProperty('costa') eq 'URU' ) ||
				( $newPuertoaux->getProperty('costa') eq 'URU' && $ultimopuertoaux->getProperty('costa') eq 'PAR' ) ||
				( $newPuertoaux->getProperty('costa') eq 'URU' && $ultimopuertoaux->getProperty('costa') eq 'URU' ) 
			)
				{return 0;}
		else	
				{return 1;}
	}
	else
		{return 1;}	

}
sub eliminoItem {
	my $object        	= shift;
	my $parada	     	= shift;
	my $linea	     	= shift;

	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";

	#===========================================
	# Elimino item de una Parada
	#===========================================
	$txtconsulta .= "DELETE FROM isa_operaciones_items";
	$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');
	$txtconsulta .= " AND parada			= " . $parada;
	$txtconsulta .= " AND linea			= " . $linea;

	$query->ejecuta($txtconsulta);

	return 1;
}

sub validacionesPuerto {

	my $object        	= shift;
	my $parada	     	= shift;

	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	my $result 		= "";
	my $txt_errores = '';
	
	if ( $object->getProperty('id_estado_actual') eq 'OC' or $object->getProperty('id_estado_actual') eq 'SB' )
	{
	
		### En este caso los items deben eliminarse a mano.
		$txtconsulta  = " SELECT id_operacion, count(*)  as cant_puertos";
		$txtconsulta .= "  FROM isa_operaciones_puertos ";
		$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');
		$txtconsulta .= " GROUP BY id_operacion ";
	
	
		$Std::Config::debugging_digikol->ShowOnDebug('eliminoPuertoCotizacion: ' .  $object->getProperty('id_operacion') . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('eliminoPuertoCotizacion: query puertos ' .  $txtconsulta . '<br>');
		my $query_rec = $query->queryrecord($txtconsulta);
	
		if ( $query_rec->{'cant_puertos'} == 1 )
		{	
			$txt_errores .= " La operacion no puede quedarse sin puertos...";
			$result 	= "Error";
			
		}
		### En este caso los items deben eliminarse a mano.
		$txtconsulta  = " SELECT top 1  id_item FROM isa_operaciones_items";
			$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');
		$txtconsulta .= " AND parada			= " . $parada;
		$Std::Config::debugging_digikol->ShowOnDebug('eliminoPuertoCotizacion: ' .  $object->getProperty('id_operacion') . ' - Parada :' . $parada . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('eliminoPuertoCotizacion: query items ' .  $txtconsulta . '<br>');
		my $query_rec = $query->queryrecord($txtconsulta);

		if ( $query_rec->{'id_item'} )
		{
			$txt_errores .= "El puerto tienen items cargados, por favor eliminelos y vuelva a intentar...";
			$result 	= "Error";
		}
	}
	return $result, $txt_errores;
}

sub eliminoPuertoCotizacion {
	my $object        	= shift;
	my $parada	     	= shift;

	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	
	my $txt_errores = "";
	my $result = "";
	
	($result, $txt_errores) = $object->validacionesPuerto($parada);
	
		
	if ( !$txt_errores )
	{
		#===========================================
		# Elimino items de la Parada
		#===========================================
	
		
		$txtconsulta  = "DELETE FROM isa_operaciones_items";
		$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');
		$txtconsulta .= " AND parada			= " . $parada;
		$Std::Config::debugging_digikol->ShowOnDebug('eliminoPuertoCotizacion: ' .  $object->getProperty('id_operacion') . ' - Parada :' . $parada . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('eliminoPuertoCotizacion: query ' .  $txtconsulta . '<br>');
		$query->ejecuta($txtconsulta);

		#===========================================
		# Elimino el Puerto de la Operación
		#===========================================
		
		$txtconsulta  = "DELETE FROM isa_operaciones_puertos";
		$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');
		$txtconsulta .= " AND parada			= " . $parada;
		$query->ejecuta($txtconsulta);
		$Std::Config::debugging_digikol->ShowOnDebug('eliminoPuertoCotizacion: elimino puerto  ' .  $txtconsulta . '<br>');
		#===========================================
		# Recalculo Items generales
		#===========================================
		my $errores_cabecera = "";
		if ($object->getProperty('id_tipo_serv') eq 1)
		{
			$errores_cabecera=$object->CreoItemsCabeceraDefault();
		}	

		return $errores_cabecera;
	}
	
	return $txt_errores;
}

sub eliminoCotizacion {
	my $object        	= shift;

	#===========================================
	# Elimino items de las Paradas
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "DELETE FROM isa_operaciones_items";
	$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');
	
	$query->ejecuta($txtconsulta);
	

	#===========================================
	# Elimino las Paradas de la Operación
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "DELETE FROM isa_operaciones_puertos";
	$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');
	$query->ejecuta($txtconsulta);

	#===========================================
	# Elimino Estados
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "DELETE FROM isa_operaciones_evolucion";
	$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');
	$query->ejecuta($txtconsulta);

	#===========================================
	# Elimino el buque asociado
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "DELETE FROM isa_operaciones_buques";
	$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');
	
	$query->ejecuta($txtconsulta);
	#===========================================
	# Elimino Cabecera
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "DELETE FROM isa_operaciones_cab";
	$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');
	$query->ejecuta($txtconsulta);
	#===========================================
	# Elimino Trace
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "DELETE FROM isa_operaciones_cotizacion_log ";
	$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');
	$query->ejecuta($txtconsulta);

	return 1;
}

sub CreoItemsCabeceraDefault {
	my $object 				= shift;

	my $errores="";
	my $numero_format =  Number::Format->new();

	#===========================================
	# Elimino items anteriores
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= " DELETE FROM isa_operaciones_items ";
	$txtconsulta .= " WHERE id_operacion = " . $object->getProperty('id_operacion');
	$txtconsulta .= " AND parada = 0";
	$txtconsulta .= " AND origen = 'A'";
	$query->ejecuta($txtconsulta);

	#===========================================
	# Creo los Items por Default
	#===========================================
	#=== Cargo el Array de Puertos

	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" isa_items.id_item				 	as id_item, ";
	$queryst.=" isa_items.descripcion			 	as desc_item, ";
	$queryst.=" isa_items.forma_calculo, ";
	$queryst.=" isa_items.formula, ";
	$queryst.=" isa_items.cant_x_default, ";
	$queryst.=" isa_items.id_sucursal ";
	$queryst.="FROM isa_items ";
	$queryst.="WHERE calcula_x_default 	= 'S' ";
	$queryst.="  AND ( id_tipo = 'OP' OR id_tipo = 'IN') ";   # Sólo ítems que se calculan para la operación completa
	$queryst.="  AND id_estado			= 'OK' ";
	$queryst.="  AND id_sucursal		= '" . $object->getProperty('id_sucursal') . "' ";

	###$Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm --> CreoItemsCabeceraDefault --> items x puerto --> ' . $queryst . '<br>');
	
	my $queryitems		= Std::Query->new($object->{'CONEXION'});
	$queryitems->querymultiple($queryst);
	my $arregloitems	= $queryitems->getfilas();
	my $cantitems   	= $queryitems->getcantfilas();

    for (my $x_items=0; $x_items<$cantitems; $x_items++)
	 {
		### Traigo Prestador del Item
		my $prestador_aux = Ope::Prestador->new( $object->{'CONEXION'} );
		my $datos_prestador	= $prestador_aux->getPrestadorDefaultItemCabecera($arregloitems->[$x_items]{'id_sucursal'}, $arregloitems->[$x_items]{'id_item'});

		if (!$datos_prestador->{'id_proveedor'})
			{
			 $errores.="No hay prestador default cargado para el item: ".$arregloitems->[$x_items]{'id_item'} . " - " .$arregloitems->[$x_items]{'desc_item'}."<br>";
			 #return $errores;
			}
		else
			{
				### Inicio el Cálculo
				my $calculo_item = Ope::Calculos->new($object->{'CONEXION'});
				$calculo_item->setProperty('forma_calculo',	 	$arregloitems->[$x_items]{'forma_calculo'});
				$calculo_item->setProperty('formula',		 	$arregloitems->[$x_items]{'formula'});
				$calculo_item->setProperty('id_sucursal',		$arregloitems->[$x_items]{'id_sucursal'});

				$calculo_item->setProperty('id_buque',		 	$object->getProperty('id_buque'));
				$calculo_item->setProperty('id_operacion',	 	$object->getProperty('id_operacion'));
				$calculo_item->setProperty('id_cliente',	 	$object->getProperty('id_cliente'));

				$calculo_item->setProperty('id_item',		 	$arregloitems->[$x_items]{'id_item'});
				$calculo_item->setProperty('desc_item',		 	$arregloitems->[$x_items]{'desc_item'});
				$calculo_item->setProperty('cant_a_calcular',	$arregloitems->[$x_items]{'cant_x_default'});

				$calculo_item->setProperty('precio_unitario',	$datos_prestador->{'precio_unitario'});
				$calculo_item->setProperty('bonificacion_isa',	$datos_prestador->{'bonificacion_isa'});
				$calculo_item->setProperty('id_proveedor',		$datos_prestador->{'id_proveedor'});

				$Std::Config::debugging_digikol->ShowOnDebug('Voy a calcular Item: ' . $arregloitems->[$x_items]{'desc_item'} .  '<br>');
				$calculo_item->Calcular();

				

				# Si hay errores seteo el error
				if ($calculo_item->getProperty('errores'))
					{
						$errores.=$calculo_item->getProperty('txt_errores') . "<br>";
						 #return $errores;
					}
				else
					{
						if ($calculo_item->getProperty('cant') != 0)
							{$object->graboItemCotizacion(  $calculo_item->getProperty('id_sucursal'),
															'0',
															$x_items + 1,
															$calculo_item->getProperty('id_item'),
															$calculo_item->getProperty('id_proveedor'),
															$calculo_item->getProperty('cant'),
															$numero_format->round($calculo_item->getProperty('precio_unitario'),0),
															$numero_format->round($calculo_item->getProperty('precio_total'),0),
															$object->getProperty('id_cliente'),
															0, 		# Descuento Visible
															0,		# Descuento Invisible
															'A',	# Origen Automático
															'', 	#$obj_fecha_entrada,
															'', 	#$hora_entrada,
															'', 	#$obj_fecha_salida,
															'', 	#$hora_salida,
															'', # Comentario
															$numero_format->round($calculo_item->getProperty('descuento_ac'),0),
															$numero_format->round($calculo_item->getProperty('precio_bruto_total'),0),
															$calculo_item->getProperty('id_regla')
														 );
						 }
				   }
		}
	  }

	return $errores;
}

sub CreoItemsPuertoDefault {
	my $object 				= shift;
	my $parada				= shift;
	my $id_puerto			= shift;
	my $id_terminal			= shift;
	my $tipo_carga			= shift;
	my $tn_carga			= shift;
	my $obj_fecha_entrada	= shift;
	my $hora_entrada		= shift;
	my $obj_fecha_salida	= shift;
	my $hora_salida			= shift;
	my $fondeo				= shift;

	my $errores 		="";
	my $numero_format 	=  Number::Format->new();
	my $item_observ		="";

	#===========================================
	# Creo los Items por Default
	#===========================================
	#=== Cargo el Array de Puertos

	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" isa_items.id_item				 	as id_item, ";
	$queryst.=" isa_items.descripcion			 	as desc_item, ";
	$queryst.=" isa_items.cant_x_default, ";
	$queryst.=" isa_items.forma_calculo, ";
	$queryst.=" isa_items.formula, ";
	$queryst.=" isa_items.primer_puerto, ";
	$queryst.=" isa_items.ultimo_puerto, ";
	$queryst.=" isa_items.id_sucursal ";
	$queryst.="FROM isa_items ";
	$queryst.="WHERE calcula_x_default 	= 'S' ";
	$queryst.="  AND id_tipo			= 'PU' ";   # Sólo ítems que se calculan por puerto
	$queryst.="  AND id_estado			= 'OK' ";
	$queryst.="  AND id_item			<> 6265 "; ## No es el tax
    $queryst.="  AND id_sucursal		= '" . $object->getProperty('id_sucursal') . "' ";

	$Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm --> CreoItemsPuertoDefault --> Query Items Puerto: ' . $queryst . '<br>');

	my $queryitems		= Std::Query->new($object->{'CONEXION'});
	$queryitems->querymultiple($queryst);
	my $arregloitems	= $queryitems->getfilas();
	my $cantitems   	= $queryitems->getcantfilas();

    for (my $x_items=0; $x_items<$cantitems; $x_items++)
	 {
		### Traigo Prestador del Item
		my $prestador_aux = Ope::Prestador->new( $object->{'CONEXION'} );


		my $datos_prestador	= $prestador_aux->getPrestadorDefaultItemPuerto($id_puerto, 
									$arregloitems->[$x_items]{'id_sucursal'}, 
									$arregloitems->[$x_items]{'id_item'});

		$Std::Config::debugging_digikol->ShowOnDebug('Voy a buscar prestador: ' . $arregloitems->[$x_items]{'desc_item'} . 
												' - Sucursal:' . $arregloitems->[$x_items]{'id_sucursal'} . 
												' - Puerto:' . $id_puerto . 
												' - Prestador: ' . $datos_prestador->{'id_proveedor'} . 
												'<br>');

		if (!$datos_prestador->{'id_proveedor'})
			{
			    $errores.="No hay prestador default cargado para el item: ".$arregloitems->[$x_items]{'id_item'} . " - " .$arregloitems->[$x_items]{'desc_item'}." en el puerto: " . $id_puerto . "<br>";
			 	#return $errores;
			}
		else
			{
				### Inicio el Cálculo
				my $calculo_item = Ope::Calculos->new($object->{'CONEXION'});
				$calculo_item->setProperty('forma_calculo',	 	$arregloitems->[$x_items]{'forma_calculo'});
				$calculo_item->setProperty('formula',		 	$arregloitems->[$x_items]{'formula'});
				$calculo_item->setProperty('id_sucursal',		$arregloitems->[$x_items]{'id_sucursal'});
				$calculo_item->setProperty('primer_puerto',		$arregloitems->[$x_items]{'primer_puerto'});
				$calculo_item->setProperty('ultimo_puerto',		$arregloitems->[$x_items]{'ultimo_puerto'});

				$calculo_item->setProperty('id_buque',		 	$object->getProperty('id_buque'));
				$calculo_item->setProperty('id_operacion',	 	$object->getProperty('id_operacion'));
				$calculo_item->setProperty('id_cliente',	 	$object->getProperty('id_cliente'));
				$calculo_item->setProperty('id_puerto',	 	 	$id_puerto);
				$calculo_item->setProperty('parada',	 	 	$parada);
				$calculo_item->setProperty('id_terminal', 	 	$id_terminal);
				$calculo_item->setProperty('tipo_carga',	 	 $tipo_carga);
				$calculo_item->setProperty('tn_carga',	 	 	$tn_carga);
				$calculo_item->setProperty('fondeo',	 	 	$fondeo);

				$calculo_item->setProperty('id_item',		 	$arregloitems->[$x_items]{'id_item'});
				$calculo_item->setProperty('desc_item',		 	$arregloitems->[$x_items]{'desc_item'});
				$calculo_item->setProperty('cant_a_calcular',	$arregloitems->[$x_items]{'cant_x_default'});
				$calculo_item->setProperty('precio_unitario',	$datos_prestador->{'precio_unitario'});
				$calculo_item->setProperty('bonificacion_isa',	$datos_prestador->{'bonificacion_isa'});
				$calculo_item->setProperty('id_proveedor',		$datos_prestador->{'id_proveedor'});
				$calculo_item->setProperty('obj_fecha_desde',	$obj_fecha_entrada);
				$calculo_item->setProperty('hora_desde',		$hora_entrada);
				$calculo_item->setProperty('obj_fecha_hasta',	$obj_fecha_salida);
				$calculo_item->setProperty('hora_hasta',		$hora_salida);

				
				##$Std::Config::debugging_digikol->ShowOnDebug('Voy a calcular item puerto : ' . $arregloitems->[$x_items]{'desc_item'} . 
				##													' - Puerto:' . $id_puerto . '<br>');
				$Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm-->  : precio_unitario --> ' . $calculo_item->getProperty('precio_unitario') . '  <br>');
				$Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm-->  : cant --> ' . $calculo_item->getProperty('cant_a_calcular') . '  <br>');

				$calculo_item->Calcular();
				
				$Std::Config::debugging_digikol->ShowOnDebug('LA CANTIDAD-->  : ' . $calculo_item->getProperty('cant') . '  <br>');

				
				# Si hay errores seteo el error
				if ($calculo_item->getProperty('errores'))
					{
						$errores.=$calculo_item->getProperty('txt_errores') . "<br>";
						#return $errores;
					}
				else
				{
						if ($calculo_item->getProperty('cant') != 0)
						{
							$Std::Config::debugging_digikol->ShowOnDebug('precio total-->  : ' . $calculo_item->getProperty('precio_total') . '  <br>');
								if ( $calculo_item->getProperty('precio_total') <= 3)
								{
									$Std::Config::debugging_digikol->ShowOnDebug('precio total  2 -->  : ' . $calculo_item->getProperty('precio_total') . '  <br>');
									if ($calculo_item->getProperty('id_item') eq $Ope::Config::items_especiales->{'TOWAGE_UPRIVER'})
									{
										$item_observ = " Recordar cotizar item ";
									}	
								} 
								else {
									$item_observ = "";
								}
								$Std::Config::debugging_digikol->ShowOnDebug('aca esta la observacion ->> ' . $item_observ);

								if ( $calculo_item->getProperty('primer_puerto') eq 'S')
								{
									$Std::Config::debugging_digikol->ShowOnDebug('El item  : ' . $arregloitems->[$x_items]{'desc_item'} . 
																	' solo se carga en el primer puerto <br>');
									if ( $parada eq 1 )
									{
										$object->graboItemCotizacion(
															$calculo_item->getProperty('id_sucursal'),
															$parada,
															$x_items + 1,
															$calculo_item->getProperty('id_item'),
															$calculo_item->getProperty('id_proveedor'),
															$calculo_item->getProperty('cant'),
															$numero_format->round($calculo_item->getProperty('precio_unitario'), 0),
															$numero_format->round($calculo_item->getProperty('precio_total'), 0),
															$object->getProperty('id_cliente'),
															0, 		# Descuento Visible
															0,		# Descuento Invisible
															'A',	# Origen Automático
															$obj_fecha_entrada,
															$hora_entrada,
															$obj_fecha_salida,
															$hora_salida,
															$item_observ, # Comentario,
															$numero_format->round($calculo_item->getProperty('descuento_ac'), 0),
															$numero_format->round($calculo_item->getProperty('precio_bruto_total'), 0),
															$calculo_item->getProperty('id_regla')
														 );
									} else {
									
										## Aunque no sea la primer parada, si es GARBAGE INSPECCION SIEMPRE SE CARGA EN BB.
										if ( ($calculo_item->getProperty('id_puerto' ) eq $Ope::Config::puertos->{'BAHIA_BLANCA'}) and
											 ($calculo_item->getProperty('id_item' )   eq $Ope::Config::items_especiales->{'GARBAGE_INSPECTION'}))
											{
													$object->graboItemCotizacion(
															$calculo_item->getProperty('id_sucursal'),
															$parada,
															$x_items + 1,
															$calculo_item->getProperty('id_item'),
															$calculo_item->getProperty('id_proveedor'),
															$calculo_item->getProperty('cant'),
															$numero_format->round($calculo_item->getProperty('precio_unitario'),0),
															$numero_format->round($calculo_item->getProperty('precio_total'), 0),
															$object->getProperty('id_cliente'),
															0, 		# Descuento Visible
															0,		# Descuento Invisible
															'A',	# Origen Automático
															$obj_fecha_entrada,
															$hora_entrada,
															$obj_fecha_salida,
															$hora_salida,
															$item_observ, # Comentario,
															$numero_format->round($calculo_item->getProperty('descuento_ac'),0),
															$numero_format->round($calculo_item->getProperty('precio_bruto_total'), 0),
															$calculo_item->getProperty('id_regla')
														 );

											}											
									}
									
								}
								elsif ( $calculo_item->getProperty('ultimo_puerto') eq 'S')
								{
									$Std::Config::debugging_digikol->ShowOnDebug('El item  : ' . $arregloitems->[$x_items]{'desc_item'} . 
																	' solo se carga en el ultimo puerto <br>');
									
									## Verifico que sea la ultima parada
									my $txtconsulta = "";
									$txtconsulta .= " SELECT max(parada) parada_max ";
									$txtconsulta .= "   FROM isa_operaciones_puertos ";
									$txtconsulta .= "  WHERE id_operacion = " . $object->getProperty('id_operacion');
									##$Std::Config::debugging_digikol->ShowOnDebug('Max parada query : ' . $txtconsulta . ' <br>');
									my $query		= Std::Query->new($object->{'CONEXION'});
									my $id_rec       = $query->queryrecord($txtconsulta);
									
									##$Std::Config::debugging_digikol->ShowOnDebug('Parada  : ' . $parada . 
									##								' -- Parada maxima : ' .   $id_rec->{'parada_max'} . '<br>');
									if ( $parada eq $id_rec->{'parada_max'})
									{
										## Debo agregar el item en esta parada, pero primero me fijo que no se haya cargado en uno anterior.
										$txtconsulta  = " SELECT linea ";
										$txtconsulta .= "   FROM isa_operaciones_items ";
										$txtconsulta .= "  WHERE id_operacion 	= " . $object->getProperty('id_operacion');
										$txtconsulta .= "    AND id_item 		= " . $calculo_item->getProperty('id_item');
										$txtconsulta .= "    AND id_sucursal	= " . $calculo_item->getProperty('id_sucursal');
										$Std::Config::debugging_digikol->ShowOnDebug('Busco mismo item cargado anteriormente : ' . $txtconsulta . ' <br>');
										my $lin_rec       = $query->queryrecord($txtconsulta);
										
										###$Std::Config::debugging_digikol->ShowOnDebug('Existe linea ??  : ' . $lin_rec->{'linea'} . ' <br>');
										if ( $lin_rec->{'linea'})
										{
											$txtconsulta  = " DELETE ";
											$txtconsulta .= "   FROM isa_operaciones_items ";
											$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');
											$txtconsulta .= "    AND id_item 		= " . $calculo_item->getProperty('id_item');
											$txtconsulta .= "    AND id_sucursal	= " . $calculo_item->getProperty('id_sucursal');
											$txtconsulta .= "    AND linea 			= " . $lin_rec->{'linea'};
											##$Std::Config::debugging_digikol->ShowOnDebug('Borro item anterior  : ' . $txtconsulta . ' <br>');
											$query->ejecuta($txtconsulta);
										
										}
									
										$object->graboItemCotizacion(
															$calculo_item->getProperty('id_sucursal'),
															$parada,
															$x_items + 1,
															$calculo_item->getProperty('id_item'),
															$calculo_item->getProperty('id_proveedor'),
															$calculo_item->getProperty('cant'),
															$numero_format->round($calculo_item->getProperty('precio_unitario'),0),
															$numero_format->round($calculo_item->getProperty('precio_total'),0),
															$object->getProperty('id_cliente'),
															0, 		# Descuento Visible
															0,		# Descuento Invisible
															'A',	# Origen Automático
															$obj_fecha_entrada,
															$hora_entrada,
															$obj_fecha_salida,
															$hora_salida,
															$item_observ, # Comentario,
															$numero_format->round($calculo_item->getProperty('descuento_ac'),0),
															$numero_format->round($calculo_item->getProperty('precio_bruto_total'),0),
															$calculo_item->getProperty('id_regla')
														 );	
									}
									
								} 
								else{

									$Std::Config::debugging_digikol->ShowOnDebug('Voy x aca para grabar el item <br>');
									$object->graboItemCotizacion(
															$calculo_item->getProperty('id_sucursal'),
															$parada,
															$x_items + 1,
															$calculo_item->getProperty('id_item'),
															$calculo_item->getProperty('id_proveedor'),
															$calculo_item->getProperty('cant'),
															$numero_format->round($calculo_item->getProperty('precio_unitario'),0),
															$numero_format->round($calculo_item->getProperty('precio_total'),0),
															$object->getProperty('id_cliente'),
															0, 		# Descuento Visible
															0,		# Descuento Invisible
															'A',	# Origen Automático
															$obj_fecha_entrada,
															$hora_entrada,
															$obj_fecha_salida,
															$hora_salida,
															$item_observ, # Comentario,
															$numero_format->round($calculo_item->getProperty('descuento_ac'),0),
															$numero_format->round($calculo_item->getProperty('precio_bruto_total'),0),
															$calculo_item->getProperty('id_regla')
														 );
							
							}	
							
													
							if ($calculo_item->getProperty('trace_'.$calculo_item->getProperty('id_item'))){
							$object->graboTrace(
											$calculo_item->getProperty('id_sucursal'),
											$object->getProperty('id_operacion'),
											$calculo_item->getProperty('id_item'),
											$parada,
											$x_items + 1, ##linea
											$numero_format->round($calculo_item->getProperty('precio_bruto_total'), 0),
											$calculo_item->getProperty('trace_'.$calculo_item->getProperty('id_item'))
										);	
							}	
					}
				 }

			} ## fin if
	  }  ### fin for items puerto
	  
	  ### LLAMO A CALCULAR EL TAX D/Cs
	  
		my $queryst="";
		$queryst.="SELECT ";
		$queryst.=" isa_items.id_item				 	as id_item, ";
		$queryst.=" isa_items.descripcion			 	as desc_item, ";
		$queryst.=" isa_items.cant_x_default, ";
		$queryst.=" isa_items.forma_calculo, ";
		$queryst.=" isa_items.formula, ";
		$queryst.=" isa_items.primer_puerto, ";
		$queryst.=" isa_items.ultimo_puerto, ";
		$queryst.=" isa_items.id_sucursal ";
		$queryst.="FROM isa_items ";
		$queryst.="WHERE calcula_x_default 	= 'S' ";
		$queryst.="  AND id_estado			= 'OK' ";
		$queryst.="  AND id_item			= '6265' ";  ## Tax on Debits/Credits
		$queryst.="  AND id_sucursal		= '" . $object->getProperty('id_sucursal') . "' ";

		##$Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm --> CreoItemsPuertoDefault --> Query TAX on Debits/Credits: ' . $queryst . '<br>');
		my $query		= Std::Query->new($object->{'CONEXION'});
		my $tax_rec       = $query->queryrecord($queryst);
										
		##$Std::Config::debugging_digikol->ShowOnDebug('Existe linea ??  : ' . $tax_rec->{'id_item'} . ' <br>');
		
		if ( $tax_rec->{'id_item'})
		{
		
			### Traigo Prestador del Item
			my $prestador_aux = Ope::Prestador->new( $object->{'CONEXION'} );


			my $datos_prestador	= $prestador_aux->getPrestadorDefaultItemPuerto($id_puerto, $tax_rec->{'id_sucursal'}, 	$tax_rec->{'id_item'});

			if (!$datos_prestador->{'id_proveedor'})
			{ 
			    $errores.="No hay prestador default cargado para el item: "	. $tax_rec->{'id_item'} . " - " .$tax_rec->{'id_item'}
																			. " en el puerto: " . $id_puerto . "<br>";
			 	#return $errores;
			} else 
			{
				my $calculo_item = Ope::Calculos->new($object->{'CONEXION'});
				$calculo_item->setProperty('forma_calculo',	 	'SI');
				$calculo_item->setProperty('id_sucursal',		$tax_rec->{'id_sucursal'});
				$calculo_item->setProperty('id_buque',		 	$object->getProperty('id_buque'));
				$calculo_item->setProperty('id_operacion',	 	$object->getProperty('id_operacion'));
				$calculo_item->setProperty('id_puerto',	 	 	$id_puerto);
				$calculo_item->setProperty('parada',	 	 	$parada);
				$calculo_item->setProperty('id_terminal', 	 	$id_terminal);
				$calculo_item->setProperty('tipo_carga',	 	 $tipo_carga);
				$calculo_item->setProperty('tn_carga',	 	 	$tn_carga);
				$calculo_item->setProperty('id_cliente',		$object->getProperty('id_cliente'));

				$calculo_item->setProperty('id_item',		 	$tax_rec->{'id_item'});
				$calculo_item->setProperty('desc_item',		 	$tax_rec->{'desc_item'});
				$calculo_item->setProperty('cant_a_calcular',	$tax_rec->{'cant_x_default'});
				$calculo_item->setProperty('precio_unitario',	$datos_prestador->{'precio_unitario'});
				$calculo_item->setProperty('bonificacion_isa',	$datos_prestador->{'bonificacion_isa'});
				$calculo_item->setProperty('id_proveedor',		$datos_prestador->{'id_proveedor'});
				$calculo_item->setProperty('obj_fecha_desde',	$obj_fecha_entrada);
				$calculo_item->setProperty('hora_desde',		$hora_entrada);
				$calculo_item->setProperty('obj_fecha_hasta',	$obj_fecha_salida);
				$calculo_item->setProperty('hora_hasta',		$hora_salida);

				
				##$Std::Config::debugging_digikol->ShowOnDebug('Voy a calcular item puerto : ' . $tax_rec->{'desc_item'} . 
				##												' - Puerto:' . $id_puerto . '<br>');
				$calculo_item->Calcular();
		
				# Si hay errores seteo el error
				if ($calculo_item->getProperty('errores'))
				{
					$errores.=$calculo_item->getProperty('txt_errores') . "<br>";
					#return $errores;
				}
				else
					{
					if ($calculo_item->getProperty('cant') != 0)
					{$object->graboItemCotizacion(
										$calculo_item->getProperty('id_sucursal'),
										$parada,
										$cantitems + 1,
										$calculo_item->getProperty('id_item'),
										$calculo_item->getProperty('id_proveedor'),
										$calculo_item->getProperty('cant'),
										$numero_format->round($calculo_item->getProperty('precio_unitario'),0),
										$numero_format->round($calculo_item->getProperty('precio_total'),0),
										$object->getProperty('id_cliente'),
										0, 		# Descuento Visible
										0,		# Descuento Invisible
										'A',	# Origen Automático
										$obj_fecha_entrada,
										$hora_entrada,
										$obj_fecha_salida,
										$hora_salida,
										'', # Comentario,
										$numero_format->round($calculo_item->getProperty('descuento_ac'),0),
										$numero_format->round($calculo_item->getProperty('precio_bruto_total'),0),
										$calculo_item->getProperty('id_regla')
										
							 );
					}
				}
			}	
		}	
				
	  
	  

	return $errores;
}

sub actualizoItemCotizacion {
	my $object 				= shift;
	my $id_sucursal			= shift;
	my $parada				= shift;
	my $linea				= shift;
	my $id_item				= shift;
	my $id_proveedor		= shift;
	my $cant				= shift;
	my $precio_unitario		= shift;
	my $precio_total		= shift;
	my $id_cliente  		= shift;
	my $descuento_visible	= shift;
	my $descuento_invisible = shift;
	my $origen				= shift;
	my $obj_fecha_entrada	= shift;
	my $hora_entrada		= shift;
	my $obj_fecha_salida	= shift;
	my $hora_salida			= shift;
	my $observaciones		= shift;
	my $descuento_ac		= shift;
	my $precio_bruto_total	= shift;
	my $id_regla			= shift;
	
	
	###$object->eliminoItem($parada,$linea);
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
		
	$txtconsulta .= " UPDATE isa_operaciones_items  SET ";
	$txtconsulta .= "     		id_proveedor  		= " . $id_proveedor;
	$txtconsulta .= "   ,		cant_cotiz 			= " . $cant;
	$txtconsulta .= "   , 		precio_unitario_cotiz= " . $precio_unitario;
	$txtconsulta .= "   , 		precio_total_cotiz	= " . $precio_total;
	$txtconsulta .= "   , 		origen				= '" . $origen;
	$txtconsulta .= "   ' , 	cant_real			= " . $cant;
	$txtconsulta .= "   ,		precio_unitario_real= " . $precio_unitario;
	$txtconsulta .= "   , 		precio_total_real	= " . $precio_total;
	if ( !$observaciones )
	{
		$txtconsulta .= "   , 		observaciones		= NULL ";
	} else {	
		$txtconsulta .= "   , 		observaciones		= '" . $observaciones . "' ";
	}	
	$txtconsulta .= "   ,		id_cliente			= " . $id_cliente;
	$txtconsulta .= "  WHERE id_operacion 	= " . $object->getProperty('id_operacion');
	$txtconsulta .= "   AND parada 			=" . $parada;
	$txtconsulta .= "   AND linea  			=" . $linea;
	$txtconsulta .= "   AND id_item  		=" . $id_item;
	$Std::Config::debugging_digikol->ShowOnDebug(' actualizoItem  -> ' .
				$txtconsulta . ' <br>');
	$query->ejecuta($txtconsulta);


	return;
	
}

sub actualizoExtraCosto {
	my $object 				= shift;
	my $id_sucursal			= shift;
	my $parada				= shift;
	my $linea				= shift;
	my $id_proveedor		= shift;
	my $cant				= shift;
	my $precio_unitario		= shift;
	my $precio_total		= shift;
	my $id_cliente  		= shift;
	my $descuento_visible	= shift;
	my $descuento_invisible = shift;
	my $observaciones		= shift;
	my $tipo_actualizacion  = shift;

	#===========================================
	# Actualizo la Tabla de Items de la Operacion
	#===========================================

	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE isa_operaciones_items SET ";
	
	if ( $tipo_actualizacion eq 'solo_cliente'){
	
	        $txtconsulta .= "   id_cliente 			=  '" . $id_cliente 			. "',";
	        $txtconsulta .= "   observaciones 		=  '" . $observaciones			. "'  ";
	}else{    
		$txtconsulta .= "   id_proveedor 			=  '" . $id_proveedor 			. "',";
	    $txtconsulta .= "   cant_real				=   " . $cant 					. " , ";
	    $txtconsulta .= "   precio_unitario_real	=   " . $precio_unitario 		. " , ";
	    $txtconsulta .= "   precio_total_real		=   " . $precio_total			. " , ";
	    $txtconsulta .= "   id_cliente      		=   " . $id_cliente 			. " , ";
	    $txtconsulta .= "   descuento_visible_real	=   " . $descuento_visible		. " , ";
	    $txtconsulta .= "   descuento_invisible_real=   " . $descuento_invisible	. " , ";
	    $txtconsulta .= "   observaciones 			=  '" . $observaciones			. "'  ";
	}    
	$txtconsulta .= "  WHERE id_operacion	=   " . $object->getProperty('id_operacion');
	$txtconsulta .= "    AND parada			=   " . $parada;
	$txtconsulta .= "    AND linea			=   " . $linea;
	$txtconsulta .= "    AND id_sucursal	=   " . $id_sucursal;

	 $Std::Config::debugging_digikol->ShowOnDebug(' actualizoExtraCosto  -> ' .
				$txtconsulta . ' <br>');
	$query->ejecuta($txtconsulta);


	return;
}

sub graboItemCotizacion {
	my $object 				= shift;
	my $id_sucursal			= shift;
	my $parada				= shift;
	my $linea				= shift;
	my $id_item				= shift;
	my $id_proveedor		= shift;
	my $cant				= shift;
	my $precio_unitario		= shift;
	my $precio_total		= shift;
	my $id_cliente          = shift;
	my $descuento_visible	= shift;
	my $descuento_invisible = shift;
	my $origen				= shift;
	my $obj_fecha_entrada	= shift;
	my $hora_entrada		= shift;
	my $obj_fecha_salida	= shift;
	my $hora_salida			= shift;
	my $observaciones		= shift;
	my $descuento_ac		= shift;
	my $precio_bruto_total	= shift;
	my $id_regla			= shift;

	my $fecha_entrada="";
	if ($obj_fecha_entrada)
		{$fecha_entrada=$obj_fecha_entrada->getFecha('DB');}

	my $fecha_salida="";
	if ($obj_fecha_salida)
		{$fecha_salida=$obj_fecha_salida->getFecha('DB');}

	my $validaciones = "";
	
	if (!$linea)
		{
			my $query = Std::Query->new( $object->{'CONEXION'} );

			my $txtconsulta = "";
			$txtconsulta .= " SELECT max(linea) + 1 as linea ";
			$txtconsulta .= "   FROM isa_operaciones_items ";
			$txtconsulta .= "  WHERE id_operacion = " . $object->getProperty('id_operacion');
			$txtconsulta .= "    AND parada = " 	  . $parada;

			my $id_rec       = $query->queryrecord($txtconsulta);
			$linea = $id_rec->{'linea'};
			if ( !$linea ) {
				$linea = 1;
			}
		}

	if (! $cant ) {
		$validaciones .= " Se debe colocar una cantidad para el item . <br>";
	}
	if (! $precio_unitario ) {
		$validaciones .= " Se debe colocar un precio unitario para el item . <br>";
	}
	if (!$descuento_ac ) {
		$descuento_ac = 0.00;
	}
	if (!$id_regla ) 
		{ $id_regla = 0;}
		
	if (!$precio_bruto_total ) {
		$precio_bruto_total = $precio_total;
	}
	if ( $validaciones ) {
		return $linea, $validaciones;	
	}
	
	#===========================================
	# Grabo la Tabla de Items de la Operacion
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_operaciones_items ( ";
	$txtconsulta .= "   id_sucursal, ";
	$txtconsulta .= "   id_operacion, ";
	$txtconsulta .= "   parada, ";
	$txtconsulta .= "   linea, ";
	$txtconsulta .= "   id_item, ";
	$txtconsulta .= "   id_proveedor, ";
	$txtconsulta .= "   id_estado_item, ";
	$txtconsulta .= "   cant_cotiz, ";
	$txtconsulta .= "   precio_unitario_cotiz, ";
	$txtconsulta .= "   precio_total_cotiz, ";
	$txtconsulta .= "   id_cliente, ";
	$txtconsulta .= "   descuento_visible_cotiz, ";
	$txtconsulta .= "   descuento_invisible_cotiz, ";
	$txtconsulta .= "   origen, ";
	$txtconsulta .= "   cant_real, ";
	$txtconsulta .= "   precio_unitario_real, ";
	$txtconsulta .= "   precio_total_real, ";
	$txtconsulta .= "   descuento_visible_real, ";
	$txtconsulta .= "   descuento_invisible_real, ";
	$txtconsulta .= "   fecha_inicio_prestacion, ";
	$txtconsulta .= "   hora_inicio_prestacion, ";
	$txtconsulta .= "   fecha_fin_prestacion, ";
	$txtconsulta .= "   hora_fin_prestacion, ";
	$txtconsulta .= "   id_oc_tango, ";
	$txtconsulta .= "   id_linea_oc_tango, ";
	$txtconsulta .= "   observaciones, ";
	$txtconsulta .= "   descuento_ac, ";
	$txtconsulta .= "   precio_bruto_total, ";
	$txtconsulta .= "   id_regla ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    " . $id_sucursal							. " ,";
	$txtconsulta .= "    " . $object->getProperty('id_operacion')	. " ,";
	$txtconsulta .= "    " . $parada								. " ,";
	$txtconsulta .= "    " . $linea 								. " ,";
	$txtconsulta .= "   '" . $id_item					 			. "',";
	$txtconsulta .= "   '" . $id_proveedor							. "',";
	$txtconsulta .= "   '" . 'CO'						    		. "',";
	$txtconsulta .= "    " . $cant									. " ,";
	$txtconsulta .= "    " . $precio_unitario						. " ,";
	$txtconsulta .= "    " . $precio_total							. " ,";
	$txtconsulta .= "    " . $id_cliente							. " ,";
	$txtconsulta .= "    " . $descuento_visible						. " ,";
	$txtconsulta .= "    " . $descuento_invisible					. " ,";
	$txtconsulta .= "   '" . $origen								. "',";
	$txtconsulta .= "    " . $cant									. " ,";
	$txtconsulta .= "    " . $precio_unitario						. " ,";
	$txtconsulta .= "    " . $precio_total							. " ,";
	$txtconsulta .= "    " . $descuento_visible						. " ,";
	$txtconsulta .= "    " . $descuento_invisible					. " ,";
	$txtconsulta .= "   '" . $fecha_entrada							. "',";
	$txtconsulta .= "   '" . $hora_entrada							. "',";
	$txtconsulta .= "   '" . $fecha_salida					 		. "',";
	$txtconsulta .= "   '" . $hora_salida							. "',";
	$txtconsulta .= "   '' ,";
	$txtconsulta .= "   null,";
	$txtconsulta .= "   '" . $observaciones							. "', ";
	$txtconsulta .= "   " . $descuento_ac							. ", ";
	$txtconsulta .= "   " . $precio_bruto_total						. ", ";
	$txtconsulta .= "   " . $id_regla								. " ";
	$txtconsulta .= " ) ";
	$Std::Config::debugging_digikol->ShowOnDebug(' graboItemCotizacion  -> ' .	$txtconsulta . ' <br>');
	$query->ejecuta($txtconsulta);

	return $linea, $validaciones;
}

sub graboExtraCosto {
	my $object 				= shift;
	my $id_sucursal			= shift;
	my $parada				= shift;
	my $linea				= shift;
	my $id_item				= shift;
	my $id_proveedor		= shift;
	my $cant				= shift;
	my $precio_unitario		= shift;
	my $precio_total		= shift;
	my $id_cliente  		= shift;
	my $descuento_visible	= shift;
	my $descuento_invisible = shift;
	my $origen				= shift;
	my $obj_fecha_entrada	= shift;
	my $hora_entrada		= shift;
	my $obj_fecha_salida	= shift;
	my $hora_salida			= shift;
	my $observaciones		= shift;
	my $descuento_ac		= shift;
	my $precio_bruto_total	= shift;
	my $id_regla			= shift;

	my $fecha_entrada="";
	if ($obj_fecha_entrada)
		{$fecha_entrada=$obj_fecha_entrada->getFecha('DB');}

	my $fecha_salida="";
	if ($obj_fecha_salida)
		{$fecha_salida=$obj_fecha_salida->getFecha('DB');}
		
	if (!$descuento_ac)
		{$descuento_ac = 0.00;}	
		
	if (!$precio_bruto_total)
		{$precio_bruto_total = $precio_total;}		
		
	if (!$id_regla )
		{$id_regla = 0;}	
		
    $Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm --> graboExtraCosto : Prestador:....' . $id_proveedor . '<br>');    
    my $validaciones = "";
        
	if (!$linea)
		{
			my $query = Std::Query->new( $object->{'CONEXION'} );

			my $txtconsulta = "";
			$txtconsulta .= " SELECT max(linea) + 1 as linea ";
			$txtconsulta .= "   FROM isa_operaciones_items ";
			$txtconsulta .= "  WHERE id_operacion = " . $object->getProperty('id_operacion');
			$txtconsulta .= "    AND parada = " 	  . $parada;
			

			my $id_rec       = $query->queryrecord($txtconsulta);
			$linea = $id_rec->{'linea'};
			if ( !$linea ) {
				$linea = 1;
			}
		}
	
	if (! $cant ) {
		$validaciones .= " Se debe colocar una cantidad para el item . <br>";
	}
	if (! $precio_unitario ) {
		$validaciones .= " Se debe colocar un precio unitario para el item . <br>";
	}
	
	if ( $validaciones ) {
		return $linea, $validaciones;	
	}
	
			#===========================================
			# Grabo la Tabla de Items de la Operacion
			#===========================================
			my $query       = Std::Query->new( $object->{'CONEXION'} );
			my $txtconsulta = "";
			$txtconsulta .= "INSERT INTO isa_operaciones_items ( ";
			$txtconsulta .= "   id_sucursal, ";
			$txtconsulta .= "   id_operacion, ";
			$txtconsulta .= "   parada, ";
			$txtconsulta .= "   linea, ";
			$txtconsulta .= "   id_item, ";
			$txtconsulta .= "   id_proveedor, ";
			$txtconsulta .= "   id_estado_item, ";
			$txtconsulta .= "   cant_cotiz, ";
			$txtconsulta .= "   precio_unitario_cotiz, ";
			$txtconsulta .= "   precio_total_cotiz, ";
			$txtconsulta .= "   id_cliente, ";
			$txtconsulta .= "   descuento_visible_cotiz, ";
			$txtconsulta .= "   descuento_invisible_cotiz, ";
			$txtconsulta .= "   origen, ";
			$txtconsulta .= "   cant_real, ";
			$txtconsulta .= "   precio_unitario_real, ";
			$txtconsulta .= "   precio_total_real, ";
			$txtconsulta .= "   descuento_visible_real, ";
			$txtconsulta .= "   descuento_invisible_real, ";
			$txtconsulta .= "   fecha_inicio_prestacion, ";
			$txtconsulta .= "   hora_inicio_prestacion, ";
			$txtconsulta .= "   fecha_fin_prestacion, ";
			$txtconsulta .= "   hora_fin_prestacion, ";
			$txtconsulta .= "   id_oc_tango, ";
			$txtconsulta .= "   id_linea_oc_tango, ";
			$txtconsulta .= "   observaciones, ";
			$txtconsulta .= "   descuento_ac, ";
			$txtconsulta .= "   precio_bruto_total, ";
			$txtconsulta .= "   id_regla ";
			$txtconsulta .= ") VALUES ( ";
			$txtconsulta .= "    " . $id_sucursal	. " ,";
			$txtconsulta .= "    " . $object->getProperty('id_operacion')	. " ,";
			$txtconsulta .= "    " . $parada								. " ,";
			$txtconsulta .= "    " . $linea 								. " ,";
			$txtconsulta .= "   '" . $id_item					 			. "',";
			$txtconsulta .= "   '" . $id_proveedor							. "',";
			$txtconsulta .= "   '" . 'CO'        				    		. "',";
			$txtconsulta .= "    " . '0'									. " ,";
			$txtconsulta .= "    " . '0'									. " ,";
			$txtconsulta .= "    " . '0'									. " ,";
			$txtconsulta .= "    " . $id_cliente							. " ,";
			$txtconsulta .= "    " . '0'									. " ,";
			$txtconsulta .= "    " . '0'									. " ,";
			$txtconsulta .= "   '" . $origen								. "',";
			$txtconsulta .= "    " . $cant									. " ,";
			$txtconsulta .= "    " . $precio_unitario						. " ,";
			$txtconsulta .= "    " . $precio_total							. " ,";
			$txtconsulta .= "    " . $descuento_visible						. " ,";
			$txtconsulta .= "    " . $descuento_invisible					. " ,";
			$txtconsulta .= "   '" . $fecha_entrada							. "',";
			$txtconsulta .= "   '" . $hora_entrada							. "',";
			$txtconsulta .= "   '" . $fecha_salida					 		. "',";
			$txtconsulta .= "   '" . $hora_salida							. "',";
			# $txtconsulta .= "   '" . '' 									. "',";
			# $txtconsulta .= "   '" . '' 									. "',";
			$txtconsulta .= "   	NULL, ";
			$txtconsulta .= "  		NULL, ";
			$txtconsulta .= "   '" . $observaciones							. "',";
			$txtconsulta .= "    " . $descuento_ac							. ", ";
			$txtconsulta .= "    " . $precio_bruto_total					. ", ";
			$txtconsulta .= "    " . $id_regla								. " ";
			$txtconsulta .= " ) ";

			$Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm --> graboExtraCosto : Insert de extracosto:....' . $txtconsulta . '<br>');    
			
			$query->ejecuta($txtconsulta);

	return $linea, $validaciones;
}

sub graboCabeceraCotizacion {
	my $object = shift;

	#=======================================
	# Obtengo Ultimo Nro de Operacion
	#=======================================
	my $query = Std::Query->new( $object->{'CONEXION'} );

	my $id_rec       = $query->queryrecord("SELECT max(id_operacion) + 1 id_operacion FROM isa_operaciones_cab");
	my $id_operacion = $id_rec->{'id_operacion'};
	if ( !$id_operacion ) {
		$id_operacion = 1;
	}
	$Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm --> graboCabeceraCotizacion : *** buque ' . $object->getProperty('id_buque') . '<br>');  
	$object->setProperty( 'id_operacion', $id_operacion );
	
	if ( !$object->getProperty('id_buque'))
		{ $object->setProperty('id_buque',0);}
	
	if ( !$object->getProperty('id_tipo_serv'))
		{ $object->setProperty('id_tipo_serv',0);}	
		
	if ( !$object->getProperty('balance'))
		{ $object->setProperty('balance',0.00);}		
	if ( !$object->getProperty('id_plancuentas') )
		{ $object->setProperty('id_plancuentas', 0);}														
		
	#=======================================
	# Grabo la Cabecera de la Operacion
	#=======================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_operaciones_cab ( ";
	$txtconsulta .= "   id_operacion, ";
	$txtconsulta .= "   id_sucursal, ";
	$txtconsulta .= "   id_buque, ";
	$txtconsulta .= "   id_cliente, ";
	$txtconsulta .= "   tipo, ";
	$txtconsulta .= "   id_tipo_serv, ";
	$txtconsulta .= "   inicio, ";
	$txtconsulta .= "   fin, ";
	$txtconsulta .= "   nro_ext_operacion, ";
	$txtconsulta .= "   proforma_emitida, ";
	$txtconsulta .= "   observaciones, ";
	$txtconsulta .= "   pendiente, ";
	$txtconsulta .= "   gen_reclamo, ";
	$txtconsulta .= "   cofco, ";
	$txtconsulta .= "   prof_ajustado, ";
	$txtconsulta .= "   balance, ";
	$txtconsulta .= "   id_usuario_ope, ";
	$txtconsulta .= "   id_planCuentas ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    " . $object->getProperty('id_operacion') 	. " ,";
	$txtconsulta .= "    " . $object->getProperty('id_sucursal') 	. " ,";
	$txtconsulta .= "    " . $object->getProperty('id_buque') 		. " ,";
	$txtconsulta .= "    " . $object->getProperty('id_cliente') 	. " ,";
	$txtconsulta .= "   '" . $object->getProperty('tipo')			. "' ,";
	$txtconsulta .= "    " . $object->getProperty('id_tipo_serv')	. " ,";
	$txtconsulta .= "   '" .  $object->getProperty('inicio')		. "' ,";
	$txtconsulta .= "   '" .  $object->getProperty('fin') 			. "',";
	$txtconsulta .= "   '" . '' 									. "',";
	$txtconsulta .= "   '" . 'N' 									. "',";
	$txtconsulta .= "   '" . $object->getProperty('observaciones') 	. "', ";
	$txtconsulta .= "   '" . $object->getProperty('pendiente') 		. "', ";
	$txtconsulta .= "   'Y', ";
	$txtconsulta .= "   '" . $object->getProperty('cofco') 		. "', ";
	$txtconsulta .= "   'N', ";
	$txtconsulta .= "    " . $object->getProperty('balance') 		. ", ";
	$txtconsulta .= "   '" . $object->getProperty('id_usuario_ope') . "', ";
	$txtconsulta .= "   '" . $object->getProperty('id_plancuentas') . "' ";										
	$txtconsulta .= " ) ";

	$Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm --> graboCabeceraCotizacion : *** ' . $txtconsulta . '<br>');  
	$query->ejecuta($txtconsulta);
	
	#===========================================================
	# Inserto los datos del buque que generó la cotización
	#===========================================================
	
	$txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_operaciones_buques ( ";
	$txtconsulta .= "   id_operacion, ";
	$txtconsulta .= "   nombre_buque, ";
	$txtconsulta .= "   dwt, ";
	$txtconsulta .= "   eslora, ";
	$txtconsulta .= "   manga, ";
	$txtconsulta .= "   puntal, ";
	$txtconsulta .= "   calado, ";
	$txtconsulta .= "   tonel, ";
	$txtconsulta .= "   tonel_bruto, ";
	$txtconsulta .= "   tipo_buque ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    " . $object->getProperty('id_operacion') 	. " ,";
	$txtconsulta .= "   '" . $object->getProperty('b_nombre_buque') 	. "',";
	$txtconsulta .= "   '" . $object->getProperty('b_dwt') 			. "',";
	$txtconsulta .= "   "  . $object->getProperty('b_eslora') 			. " ,";
	$txtconsulta .= "   "  . $object->getProperty('b_manga')			. " ,";
	$txtconsulta .= "   "  . $object->getProperty('b_puntal')			. " ,";
	$txtconsulta .= "   "  . $object->getProperty('b_calado') 			. " ,";
	$txtconsulta .= "   "  . $object->getProperty('b_tonel') 			. " ,";
	$txtconsulta .= "   "  . $object->getProperty('b_tonel_bruto') 	. " ,";
	$txtconsulta .= "   '" . $object->getProperty('b_tipo_buque') 	. "' ";
	$txtconsulta .= " ) ";

	
	$Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm --> graboCabeceraCotizacion : *** isa_operaciones_buques -->' 
														. $txtconsulta . '<br>');  
	$query->ejecuta($txtconsulta);
	
	#=======================================
	# Grabo el nuevo Estado de la Operación
	#=======================================
	$object->GraboEstadoOperacion('BO');
}

sub GraboEstadoOperacion {
	my $object    = shift;
	my $id_estado = shift;

	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_operaciones_evolucion ( ";
	$txtconsulta .= "   id_operacion, ";
	$txtconsulta .= "   fecha, ";
	$txtconsulta .= "   id_estado, ";
	$txtconsulta .= "   usuario_alta ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    " . $object->getProperty('id_operacion') . " ,";
	$txtconsulta .= "    " . 'getdate()' . " ,";
	$txtconsulta .= "   '" . $id_estado . "', ";
	$txtconsulta .= "   '" . $object->getProperty('usuario_isa') . "' ";
	$txtconsulta .= " ) ";
	###$Std::Config::debugging_digikol->ShowOnDebug('GraboEstadoOperacion : ' . $txtconsulta . '  <br>'); 
	
	$query->ejecuta($txtconsulta);
}

sub graboTrace {
	my $object    		= shift;
	my $id_sucursal 	= shift;
	my $id_operacion    = shift;
	my $id_item 	    = shift;
	my $parada  	    = shift;
	my $linea   	    = shift;
	my $importe		    = shift;
	my $trace  		    = shift;

	$trace =~ s/'/''/g; ##si el campo del excell tiene una comilla simple, la reemplazo por dos comillas simples para que escape en la query																												

	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_operaciones_cotizacion_log ( ";
	$txtconsulta .= "   id_sucursal,  	";
	$txtconsulta .= "   id_operacion,	";
	$txtconsulta .= "   id_item, ";
	$txtconsulta .= "   parada,  ";
	$txtconsulta .= "   linea,   ";
	$txtconsulta .= "   importe, ";
	$txtconsulta .= "   trace  	 ";
	$txtconsulta .= "   ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "   '" . $id_sucursal  . "', ";
	$txtconsulta .= "   '" . $id_operacion . "', ";
	$txtconsulta .= "   '" . $id_item 	 . "', ";
	$txtconsulta .= "   '" . $parada  	 . "', ";
	$txtconsulta .= "   '" . $linea   	 . "', ";
	$txtconsulta .= "   '" . $importe		 . "', ";
	$txtconsulta .= "   '" . $trace  		 . "' ";
	$txtconsulta .= " ) ";
	###$Std::Config::debugging_digikol->ShowOnDebug('GraboEstadoOperacion : ' . $txtconsulta . '  <br>'); 
	
	$query->ejecuta($txtconsulta);
}

sub UpdateTrace {
	my $object   		= shift;
	my $id_operacion    = shift;
	my $id_item 	    = shift;
	my $parada  	    = shift;
	my $importe		    = shift;
	my $trace  		    = shift;

	$trace =~ s/'/''/g; ##si el campo del excell tiene una comilla simple, la reemplazo por dos comillas simples para que escape en la query																												

	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	
	
	
	$txtconsulta .= "
		UPDATE isa_operaciones_cotizacion_log
		SET 	importe 			= '" . $importe		. "'
				,trace 				= trace + '<br> ' + '" . $trace  	. "'
		WHERE   id = (select max(id) from isa_operaciones_cotizacion_log 
				where id_operacion  = '" . $id_operacion 	. "'
				AND id_item 		= '" . $id_item 		. "'
				AND parada 			= '" . $parada  		. "' ) ";
				
	
	$query->ejecuta($txtconsulta);
}
sub inicializoOperacion {
	my $object = shift;

	$object->setProperty( 'id_operacion',      '' );
	$object->setProperty( 'id_sucursal',      '' );
	$object->setProperty( 'id_buque',          '' );
	$object->setProperty( 'id_cliente',        '' );
	$object->setProperty( 'nro_ext_operacion', '' );
	$object->setProperty( 'cod_clasif_ope'	, '' );
	$object->setProperty( 'proforma_emitida',  '' );
	$object->setProperty( 'observaciones',  	'' );
	$object->setProperty( 'pendiente',  	'' );
	$object->setProperty( 'gen_reclamo',  	'' );
	$object->setProperty( 'cofco',  	'' );
	$object->setProperty( 'prof_ajustado',  	'' );
	$object->setProperty( 'balance',  	0.00 );
	$object->setProperty( 'id_usuario_ope',  	'' );
	
	$object->setProperty( 'id_estado_actual',    'BO' );
	$object->setProperty( 'fecha_estado_actual', '' );
	$object->setProperty( 'desc_estado_actual',
	$object->getDescEstadoOperacion('BO') );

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

sub getBotoneraLiquidacion(){

	my $object 	            = shift;
	my $tipo 	            = shift;
	my $id_preliquidacion   = shift;

	my $txt_botonera="";


    ### Seteo imagen para el boton Ver o Consultar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_view');
	my $atributos=undef;
	
	if ($tipo eq "GRANDE")
		{$tagimgview->setproperty('alt','Ver Liquidacion');}
	else{
	
	     $atributos->{'height'}='25';
 		 $atributos->{'border'}='0';
   
		 $tagimgview->setproperty('alt','Ver Liquidacion');
		 $tagimgview->setproperty('src',$Std::Theme::botonconsultar);
	}
    
    $tagimgview->setproperty('atributos',$atributos);

    my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	$linktag->setproperty('href', $Ope::Config::cgicotizar . "?action=view&id=" . $object->getProperty('id_operacion'));
	$linktag->setproperty('content',$tagimgview->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);
		    
	
    $txt_botonera.=$linktag->gethtml();
	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\">\n";
	$txt_botonera.="	<tr>\n";

	
	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;

}

sub getBotonera() {
	my $object 	= shift;
	my $tipo 	= shift;

	my $txt_botonera="";

	### Seteo imagen para el boton Editar cotización
	my $tagimgedit 	= Std::HTMLObject->new();
	$tagimgedit->setproperty('tipo','img');
	$tagimgedit->setproperty('name','img_edit');
	$tagimgedit->setproperty('alt','Editar cotización');

	### Seteo imagen para el boton Editar Inhabilitado
	my $tagimgeditinhab 	= Std::HTMLObject->new();
	$tagimgeditinhab->setproperty('tipo','img');
	$tagimgeditinhab->setproperty('name','img_edit');
	$tagimgeditinhab->setproperty('alt','No se puede editar la cotización');

	### Seteo imagen para el boton Ver o Consultar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_view');
	if ($tipo eq "GRANDE")
		{$tagimgview->setproperty('alt','Consulta de Cotizaciones');}
	else
		{$tagimgview->setproperty('alt','Ver cotización');}

	### Seteo imagen para el boton Eliminar
	my $tagimgdelete	= Std::HTMLObject->new();
	$tagimgdelete->setproperty('tipo','img');
	$tagimgdelete->setproperty('name','img_delete');
	$tagimgdelete->setproperty('alt','Eliminar cotización');

	### Seteo imagen para el boton Eliminar Inhabilitado
	my $tagimgdeleteinhab	= Std::HTMLObject->new();
	$tagimgdeleteinhab->setproperty('tipo','img');
	$tagimgdeleteinhab->setproperty('name','img_delete');
	$tagimgdeleteinhab->setproperty('alt','No se puede eliminar la cotización');

	###  Adjuntos
	my $tagimgadjunto	= Std::HTMLObject->new();
	$tagimgadjunto->setproperty('tipo','img');
	$tagimgadjunto->setproperty('name','img_adjuntos');
	$tagimgadjunto->setproperty('alt','Cargar Documento');

	my $tagimgadjuntoinhab	= Std::HTMLObject->new();
	$tagimgadjuntoinhab->setproperty('tipo','img');
	$tagimgadjuntoinhab->setproperty('name','img_adjuntos_inhab');
	$tagimgadjuntoinhab->setproperty('alt','No se puede cargar Documento a la operación');
	
	### Seteo imagen para el boton Proformar
	my $tagimgproformar	= Std::HTMLObject->new();
	$tagimgproformar->setproperty('tipo','img');
	$tagimgproformar->setproperty('name','img_proformar');
	$tagimgproformar->setproperty('alt','Proformar esta Operación');

	### Seteo imagen para el boton Proformar Inhabilitado
	my $tagimgproformarinhab	= Std::HTMLObject->new();
	$tagimgproformarinhab->setproperty('tipo','img');
	$tagimgproformarinhab->setproperty('name','img_proformarinahb');
	$tagimgproformarinhab->setproperty('alt','No se puede proformar esta Operación');

	### Seteo imagen para el boton Imprimir Proforma
	my $tagimgimprimirproforma	= Std::HTMLObject->new();
	$tagimgimprimirproforma->setproperty('tipo','img');
	$tagimgimprimirproforma->setproperty('name','img_imprimirproforma');
	$tagimgimprimirproforma->setproperty('alt','Imprimir la proforma de esta Operación');

	### Seteo imagen para el boton Imprimir Proforma Inhabilitado
	my $tagimgimprimirproformainhab	= Std::HTMLObject->new();
	$tagimgimprimirproformainhab->setproperty('tipo','img');
	$tagimgimprimirproformainhab->setproperty('name','img_imprimirproformainahb');
	$tagimgimprimirproformainhab->setproperty('alt','No se puede imprimir la proforma de esta Operación');

	### Seteo imagen para el boton Submitir operacion
	my $tagimgsubmitir	= Std::HTMLObject->new();
	$tagimgsubmitir->setproperty('tipo','img');
	$tagimgsubmitir->setproperty('name','img_submitiroperacion');
	$tagimgsubmitir->setproperty('alt','Submitir esta Operación');

	### Seteo imagen para el boton  Submitir operacion Inhabilitado
	my $tagimgsubmitirinhab	= Std::HTMLObject->new();
	$tagimgsubmitirinhab->setproperty('tipo','img');
	$tagimgsubmitirinhab->setproperty('name','img_submitiroperacioninahb');
	$tagimgsubmitirinhab->setproperty('alt','No se puede submitir esta Operación');

	### Seteo imagen para el boton Generar OC
	my $tagimggeneraroc	= Std::HTMLObject->new();
	$tagimggeneraroc->setproperty('tipo','img');
	$tagimggeneraroc->setproperty('name','img_generaroc');
	$tagimggeneraroc->setproperty('alt','Generar Ordenes de Compra de esta Operación');

	### Seteo imagen para el boton GenerarOC Inhabilitado
	my $tagimggenerarocinhab	= Std::HTMLObject->new();
	$tagimggenerarocinhab->setproperty('tipo','img');
	$tagimggenerarocinhab->setproperty('name','img_generarocinhab');
	$tagimggenerarocinhab->setproperty('alt','No se pueden Generar Ordenes de Compra para esta Operación');

	### Seteo imagen para el boton Nominar
	my $tagimgnominar	= Std::HTMLObject->new();
	$tagimgnominar->setproperty('tipo','img');
	$tagimgnominar->setproperty('name','img_nominar');
	$tagimgnominar->setproperty('alt','Nominar esta Operación');

	### Seteo imagen para el boton Nominar Inhabilitado
	my $tagimgnominarinhab	= Std::HTMLObject->new();
	$tagimgnominarinhab->setproperty('tipo','img');
	$tagimgnominarinhab->setproperty('name','img_nominarinhab');
	$tagimgnominarinhab->setproperty('alt','No se puede nominar esta Operación');

	### Seteo imagen para el boton Cerrar
	my $tagimgcerrar	= Std::HTMLObject->new();
	$tagimgcerrar->setproperty('tipo','img');
	$tagimgcerrar->setproperty('name','img_cerrar');
	$tagimgcerrar->setproperty('alt','Cerrar esta Operación');

	### Seteo imagen para el boton Cerrar Inhabilitado
	my $tagimgcerrarinhab	= Std::HTMLObject->new();
	$tagimgcerrarinhab->setproperty('tipo','img');
	$tagimgcerrarinhab->setproperty('name','img_cerrarinhab');
	$tagimgcerrarinhab->setproperty('alt','No se puede cerrar esta Operación');

	### Seteo imagen para el boton descartar
	my $tagimgdescartar	= Std::HTMLObject->new();
	$tagimgdescartar->setproperty('tipo','img');
	$tagimgdescartar->setproperty('name','img_descartar');
	$tagimgdescartar->setproperty('alt','descartar esta Operación');

	### Seteo imagen para el boton descartar Inhabilitado
	my $tagimgdescartarinhab	= Std::HTMLObject->new();
	$tagimgdescartarinhab->setproperty('tipo','img');
	$tagimgdescartarinhab->setproperty('name','img_descartarinhab');
	$tagimgdescartarinhab->setproperty('alt','No se puede descartar esta Operación');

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
			$tagimggeneraroc->setproperty('src',$Std::Theme::botongenerarocgde);
			$tagimggenerarocinhab->setproperty('src',$Std::Theme::botongenerarocgdeinhab);
			$tagimgnominar->setproperty('src',$Std::Theme::botonnominargde);
			$tagimgnominarinhab->setproperty('src',$Std::Theme::botonnominargdeinhab);
			$tagimgcerrar->setproperty('src',$Std::Theme::botoncerrargde);
			$tagimgcerrarinhab->setproperty('src',$Std::Theme::botoncerrargdeinhab);
			$tagimgdescartar->setproperty('src',$Std::Theme::botondescartargde);
			$tagimgdescartarinhab->setproperty('src',$Std::Theme::botondescartargdeinhab);
			$tagimgproformar->setproperty('src',$Std::Theme::botonproformargde);
			$tagimgproformarinhab->setproperty('src',$Std::Theme::botonproformargdeinhab);
			$tagimgsubmitir->setproperty('src',$Std::Theme::botonsubmitirgde);
			$tagimgsubmitirinhab->setproperty('src',$Std::Theme::botonsubmitirgdeinhab);
			$tagimgimprimirproforma->setproperty('src',$Std::Theme::botonimprimirproformagde);
			$tagimgimprimirproformainhab->setproperty('src',$Std::Theme::botonimprimirproformagdeinhab);
			$tagimgadjunto->setproperty('src',$Std::Theme::botonadjuntogde);
			$tagimgadjuntoinhab->setproperty('src',$Std::Theme::botonadjuntogdeinhab);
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
			$tagimgnominar->setproperty('src',$Std::Theme::botonnominar);
			$tagimgnominarinhab->setproperty('src',$Std::Theme::botonnominarinhab);
			$tagimgcerrar->setproperty('src',$Std::Theme::botoncerrar);
			$tagimgcerrarinhab->setproperty('src',$Std::Theme::botoncerrarinhab);
			$tagimggeneraroc->setproperty('src',$Std::Theme::botongeneraroc);
			$tagimggenerarocinhab->setproperty('src',$Std::Theme::botongenerarocinhab);
			$tagimgdescartar->setproperty('src',$Std::Theme::botondescartar);
			$tagimgdescartarinhab->setproperty('src',$Std::Theme::botondescartarinhab);
			$tagimgproformar->setproperty('src',$Std::Theme::botonproformar);
			$tagimgproformarinhab->setproperty('src',$Std::Theme::botonproformarinhab);
			$tagimgsubmitir->setproperty('src',$Std::Theme::botonsubmitir);
			$tagimgsubmitirinhab->setproperty('src',$Std::Theme::botonsubmitirinhab);
			$tagimgimprimirproforma->setproperty('src',$Std::Theme::botonimprimirproforma);
			$tagimgimprimirproformainhab->setproperty('src',$Std::Theme::botonimprimirproformainhab);
			$tagimgadjunto->setproperty('src',$Std::Theme::botonadjunto);
			$tagimgadjuntoinhab->setproperty('src',$Std::Theme::botonadjuntoinhab);
			
		}

	$tagimgedit->setproperty('atributos',$atributos);
	$tagimgeditinhab->setproperty('atributos',$atributos);
	$tagimgview->setproperty('atributos',$atributos);
	$tagimgdelete->setproperty('atributos',$atributos);
	$tagimgdeleteinhab->setproperty('atributos',$atributos);
	$tagimggeneraroc->setproperty('atributos',$atributos);
	$tagimggenerarocinhab->setproperty('atributos',$atributos);
	$tagimgnominar->setproperty('atributos',$atributos);
	$tagimgnominarinhab->setproperty('atributos',$atributos);
	$tagimgcerrar->setproperty('atributos',$atributos);
	$tagimgcerrarinhab->setproperty('atributos',$atributos);
	$tagimgdescartar->setproperty('atributos',$atributos);
	$tagimgdescartarinhab->setproperty('atributos',$atributos);
	$tagimgproformar->setproperty('atributos',$atributos);
	$tagimgproformarinhab->setproperty('atributos',$atributos);
	$tagimgsubmitir->setproperty('atributos',$atributos);
	$tagimgsubmitirinhab->setproperty('atributos',$atributos);
	$tagimgimprimirproforma->setproperty('atributos',$atributos);
	$tagimgimprimirproformainhab->setproperty('atributos',$atributos);
	$tagimgadjunto->setproperty('atributos',$atributos);
	$tagimgadjuntoinhab->setproperty('atributos',$atributos);

	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	# Armo celda de Visualizacion
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	if ($tipo eq "GRANDE")
		{$linktag->setproperty('href', $Ope::Config::cgilisoperaciones);}
	else
		{$linktag->setproperty('href', $Ope::Config::cgicotizar . "?action=view&id=" . $object->getProperty('id_operacion'));}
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
	$linktag->setproperty('href', $Ope::Config::cgiimprimirproforma . "?id=" . $object->getProperty('id_operacion'));
	$linktag->setproperty('content',$tagimgimprimirproforma->gethtml());
	my $atributos=undef;
	$atributos->{'target'}='_blank';
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','ver');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content',$linktag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	if ( $tipo eq 'GRANDE')
	{
		# Armo celda de Descarte (Solo si ya fue proformada.)
		my $linktag = Std::HTMLObject->new();
		$linktag->setproperty('tipo', 'link');
		$linktag->setproperty('name', 'linkdescartar');
		$linktag->setproperty('href', "javascript:confirmaurl('¿Confirma el descarte de la operación " . $object->getProperty('id_operacion') . "?' ,'" . $Ope::Config::cgicambiarestado . "?action=descartar&id=" . $object->getProperty('id_operacion') . "');");
		$linktag->setproperty('content',$tagimgdescartar->gethtml());
		my $atributos=undef;
		$linktag->setproperty('atributos',$atributos);

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','descartar');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		if  ( $object->getProperty('id_estado_actual') eq 'PR' )
			{$tag->setproperty('content',$linktag->gethtml());}
		else
			{$tag->setproperty('content',$tagimgdescartarinhab->gethtml());}
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$txt_botonera.=$tag->gethtml();

		# Armo celda de Nominación (Solo si ya fue proformada.)
		my $linktag = Std::HTMLObject->new();
		$linktag->setproperty('tipo', 'link');
		$linktag->setproperty('name', 'linknominar');
		$linktag->setproperty('href', $Ope::Config::cgicambiarestado . "?action=prenominar&id=" . $object->getProperty('id_operacion'));
		$linktag->setproperty('content',$tagimgnominar->gethtml());
		my $atributos=undef;
		$linktag->setproperty('atributos',$atributos);

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nominar');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		if  ( $object->getProperty('id_estado_actual') eq 'PR' )
			{$tag->setproperty('content',$linktag->gethtml());}
		else
			{$tag->setproperty('content',$tagimgnominarinhab->gethtml());}
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$txt_botonera.=$tag->gethtml();

		# Armo celda para Generar Ordenes de Compra (Solo si ya fue nominada.)
		my $linktag = Std::HTMLObject->new();
		$linktag->setproperty('tipo', 'link');
		$linktag->setproperty('name', 'linkgeneraroc');
		$linktag->setproperty('href', "javascript:confirmaurl('¿Confirma la Generación de la Ordenes de Compra\\nde la operación " . $object->getProperty('id_operacion') . "?' ,'" . $Ope::Config::cgicambiarestado . "?action=generaroc&id=" . $object->getProperty('id_operacion') . "');");
		$linktag->setproperty('content',$tagimggeneraroc->gethtml());
		my $atributos=undef;
		$linktag->setproperty('atributos',$atributos);

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','generaroc');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		if  ( $object->getProperty('id_estado_actual') eq 'NO' )
			{$tag->setproperty('content',$linktag->gethtml());}
		else
			{$tag->setproperty('content',$tagimggenerarocinhab->gethtml());}
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$txt_botonera.=$tag->gethtml();

		# Armo celda de Proformado (Solo si está en etapa de cotización).
		my $linktag = Std::HTMLObject->new();
		$linktag->setproperty('tipo', 'link');
		$linktag->setproperty('name', 'linknominar');
		$linktag->setproperty('href', "javascript:confirmaurl('¿Confirma la Proforma de la operación" . $object->getProperty('id_operacion') . "?' ,'" . $Ope::Config::cgicambiarestado . "?action=proformar&id=" . $object->getProperty('id_operacion') . "');");
		$linktag->setproperty('content',$tagimgproformar->gethtml());
		my $atributos=undef;
		$linktag->setproperty('atributos',$atributos);

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','proformar');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		if  ( $object->getProperty('id_estado_actual') eq 'BO' )
			{$tag->setproperty('content',$linktag->gethtml());}
		else
			{$tag->setproperty('content',$tagimgproformarinhab->gethtml());}
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$txt_botonera.=$tag->gethtml();
		
		# Armo celda de Cerrada (Solo si ya fue submitted.)
		my $linktag = Std::HTMLObject->new();
		$linktag->setproperty('tipo', 'link');
		$linktag->setproperty('name', 'linkcerrada');
		$linktag->setproperty('href', $Ope::Config::cgicambiarestado . "?action=precerrar&id=" . $object->getProperty('id_operacion'));
		$linktag->setproperty('content',$tagimgcerrar->gethtml());
		my $atributos=undef;
		$linktag->setproperty('atributos',$atributos);

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','Cerrar');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		if  ( $object->getProperty('id_estado_actual') eq 'SB')
			{$tag->setproperty('content',$linktag->gethtml());}
		else
			{$tag->setproperty('content',$tagimgcerrarinhab->gethtml());}
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$txt_botonera.=$tag->gethtml();
		

		# Armo celda de Edición (Solo si está en etapa de Cotización) y es la botonera grande
		##if ($tipo eq "GRANDE")
		##{
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkeditar');
			$linktag->setproperty('href', $Ope::Config::cgicotizar . "?action=edit&id=" . $object->getProperty('id_operacion'));
			$linktag->setproperty('content',$tagimgedit->gethtml());
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','editar');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			## -- Siempre se puede editar la cabecera de las operaciones!. -- MMQ 28102011
			#if  ( $object->getProperty('id_estado_actual') eq 'BO' )
			#	{
				$tag->setproperty('content',$linktag->gethtml());
			#	}
			#else
			#	{$tag->setproperty('content',$tagimgeditinhab->gethtml());}
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$txt_botonera.=$tag->gethtml();
		##}
	}
	
	# Armo celda de Submitted (Solo si ya tiene estado OC y preliquidaciones hechas.)
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linksubmitir');
	#	$linktag->setproperty('href', $Ope::Config::cgicambiarestado . "?action=presubmitted&id=" . $object->getProperty('id_operacion'));
	$linktag->setproperty('href',"javascript:confirmaurl('¿Confirma Submitir la operación " . $object->getProperty('nro_ext_operacion') . "?' ,'" . $Ope::Config::cgicambiarestado . "?action=presubmitted&id=" . $object->getProperty('id_operacion') . "');");
	$linktag->setproperty('content',$tagimgsubmitir->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);
	
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','Submitted');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	
	## Verifico la existencia de preliquidaciones.....
	my $query		= Std::Query->new( $object->{'CONEXION'});
	my $op_tiene_preliquidaciones = $query->queryrecord( " SELECT distinct 'Y' as tiene FROM isa_preliquidaciones_cab " 
														." WHERE id_operacion = " . $object->getProperty('id_operacion') );
	$Std::Config::debugging_digikol->ShowOnDebug('Tiene Preliquidacion : ' . $op_tiene_preliquidaciones->{'tiene'} . '  <br>');    
	 
	if  ( $object->getProperty('id_estado_actual') eq 'OC' and $op_tiene_preliquidaciones->{'tiene'} eq 'Y' )
		{$tag->setproperty('content',$linktag->gethtml());}
	else
		{$tag->setproperty('content',$tagimgsubmitirinhab->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();
		
	# Armo celda de Adjuntos
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkadjuntar');
	$linktag->setproperty('href', $Ope::Config::cgicargarcomprobantes . "?action=view&id=" . $object->getProperty('id_operacion') .  
											"&id_sucursal=" . $object->getProperty('id_sucursal') . "&timg=OPERACION");
	$linktag->setproperty('content',$tagimgadjunto->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','adjuntar');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	if ($object->getProperty('id_estado_actual') eq 'BO')
		{$tag->setproperty('content',$tagimgadjuntoinhab->gethtml());}
	else
		{$tag->setproperty('content',$linktag->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();
	
	# Armo celda de Eliminación (Solo si está en etapa de Cotización)
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkdelete');
	$linktag->setproperty('href', "javascript:elimina('esta Operación','" . $Ope::Config::cgicotizar . "?action=delete&id=" . $object->getProperty('id_operacion') . "');");
	$linktag->setproperty('content',$tagimgdelete->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','delete');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	if  ( $object->getProperty('id_estado_actual') eq 'BO' )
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

sub getBotoneraPuerto() {
	my $object 			= shift;
	my $parada			= shift;
	my $tipo 			= shift;
	my $vista_selected	= shift;

	my $txt_botonera="";

	###  Edicion
	my $tagimgedit 	= Std::HTMLObject->new();
	$tagimgedit->setproperty('tipo','img');
	$tagimgedit->setproperty('name','img_edit');
	$tagimgedit->setproperty('alt','Editar Puerto');

	my $tagimgeditinhab 	= Std::HTMLObject->new();
	$tagimgeditinhab->setproperty('tipo','img');
	$tagimgeditinhab->setproperty('name','img_edit_inhab');
	$tagimgeditinhab->setproperty('alt','No se puede editar el Puerto');

	###  Borrado
	my $tagimgdelete	= Std::HTMLObject->new();
	$tagimgdelete->setproperty('tipo','img');
	$tagimgdelete->setproperty('name','img_delete');
	$tagimgdelete->setproperty('alt','Eliminar Puerto');

	my $tagimgdeleteinhab	= Std::HTMLObject->new();
	$tagimgdeleteinhab->setproperty('tipo','img');
	$tagimgdeleteinhab->setproperty('name','img_delete_inhab');
	$tagimgdeleteinhab->setproperty('alt','No se puede eliminar Puerto');

	###  Agregar
	my $tagimgadd	= Std::HTMLObject->new();
	$tagimgadd->setproperty('tipo','img');
	$tagimgadd->setproperty('name','img_add');
	$tagimgadd->setproperty('alt','Agregar Puerto');

	my $tagimgaddinhab	= Std::HTMLObject->new();
	$tagimgaddinhab->setproperty('tipo','img');
	$tagimgaddinhab->setproperty('name','img_add_inhab');
	$tagimgaddinhab->setproperty('alt','No se puede agregar Puerto');

	###  Adjuntos
	my $tagimgadjunto	= Std::HTMLObject->new();
	$tagimgadjunto->setproperty('tipo','img');
	$tagimgadjunto->setproperty('name','img_adjuntos');
	$tagimgadjunto->setproperty('alt','Cargar Documento');

	my $tagimgadjuntoinhab	= Std::HTMLObject->new();
	$tagimgadjuntoinhab->setproperty('tipo','img');
	$tagimgadjuntoinhab->setproperty('name','img_adjuntos_inhab');
	$tagimgadjuntoinhab->setproperty('alt','No se puede cargar Documento al puerto');

	###  Vistas
	my $tagimgvistaitems	= Std::HTMLObject->new();
	$tagimgvistaitems->setproperty('tipo','img');
	$tagimgvistaitems->setproperty('name','img_vistaitems');
	$tagimgvistaitems->setproperty('alt','Vista de Items');

	my $tagimgvistaeco	= Std::HTMLObject->new();
	$tagimgvistaeco->setproperty('tipo','img');
	$tagimgvistaeco->setproperty('name','img_vistaeco');
	$tagimgvistaeco->setproperty('alt','Vista Económica');


	my $tagimgtransparente	= Std::HTMLObject->new();
	$tagimgtransparente->setproperty('tipo','img');
	$tagimgtransparente->setproperty('name','img_transp');
	$tagimgtransparente->setproperty('alt','');
	$tagimgtransparente->setproperty('src',$Std::Theme::imgtransparente);
	my $atributos=undef;
	$atributos->{'height'}='25';
	$atributos->{'width'}='100';
	$atributos->{'border'}='0';
	$tagimgtransparente->setproperty('atributos',$atributos);

	my $atributos=undef;

	if ($tipo eq "GRANDE")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgedit->setproperty('src',$Std::Theme::botoneditarpuertogde);
			$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditarpuertogdeinhab);
			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminarpuertogde);
			$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminarpuertogdeinhab);
			$tagimgadd->setproperty('src',$Std::Theme::botonagregarpuertogde);
			$tagimgaddinhab->setproperty('src',$Std::Theme::botonagregarpuertogdeinhab);
			$tagimgadjunto->setproperty('src',$Std::Theme::botonadjuntogde);
			$tagimgadjuntoinhab->setproperty('src',$Std::Theme::botonadjuntogdeinhab);
			$tagimgvistaitems->setproperty('src',$Std::Theme::botonvistaitemsgde);
			$tagimgvistaeco->setproperty('src',$Std::Theme::botonvistaecogde);
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgedit->setproperty('src',$Std::Theme::botoneditarpuerto);
			$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditarpuertogdeinhab);
			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminarpuerto);
			$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminarpuertoinhab);
			$tagimgadd->setproperty('src',$Std::Theme::botonagregarpuerto);
			$tagimgaddinhab->setproperty('src',$Std::Theme::botonagregarpuertoinhab);
			$tagimgvistaitems->setproperty('src',$Std::Theme::botonvistaitems);
			$tagimgvistaeco->setproperty('src',$Std::Theme::botonvistaeco);
			$tagimgadjunto->setproperty('src',$Std::Theme::botonadjunto);
			$tagimgadjuntoinhab->setproperty('src',$Std::Theme::botonadjuntoinhab);
		}

	$tagimgedit->setproperty('atributos',$atributos);
	$tagimgeditinhab->setproperty('atributos',$atributos);
	$tagimgdelete->setproperty('atributos',$atributos);
	$tagimgdeleteinhab->setproperty('atributos',$atributos);
	$tagimgadd->setproperty('atributos',$atributos);
	$tagimgaddinhab->setproperty('atributos',$atributos);
	$tagimgadjunto->setproperty('atributos',$atributos);
	$tagimgadjuntoinhab->setproperty('atributos',$atributos);
	$tagimgvistaitems->setproperty('atributos',$atributos);
	$tagimgvistaeco->setproperty('atributos',$atributos);

	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	# Armo celda de Agregar
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkagregar');
	$linktag->setproperty('href', $Ope::Config::cgicotizar . "?action=altaparada&id=" . $object->getProperty('id_operacion'));
	$linktag->setproperty('content',$tagimgadd->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','agregar');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	if  ( $object->getProperty('id_estado_actual') ne 'SB' && $object->getProperty('id_estado_actual') ne 'CE')
		{
		    $tag->setproperty('content',$linktag->gethtml());
		 }
	else
		{$tag->setproperty('content',$tagimgaddinhab->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	# Armo celda de Edición
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkeditar');
    # MMQT 27-JUN
    # si es igual a BO - Cotizando se acutalizan todos los datos
    # sino solo los datso reales de fecha y hora
    if  ( $object->getProperty('id_estado_actual') eq 'BO' ) {
	   $linktag->setproperty('href', $Ope::Config::cgicotizar . "?action=editparada&id=" . $object->getProperty('id_operacion') . "&parada=" . $parada);
    } else { 
	   $linktag->setproperty('href', $Ope::Config::cgicotizar . "?action=editparadareal&id=" . $object->getProperty('id_operacion') . "&parada=" . $parada);
	}
	$linktag->setproperty('content',$tagimgedit->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','editar');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	if (($parada ne "RESUMEN") && ($parada ne "0") 	&& ($parada ne "") 
													&&  ( $object->getProperty('id_estado_actual') ne 'SB' )
													&&  ( $object->getProperty('id_estado_actual') ne 'CE' ))
		{$tag->setproperty('content',$linktag->gethtml());}
	else
		{$tag->setproperty('content',$tagimgeditinhab->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	# Armo celda de Baja
	my $result    = "";
	my $messages = "";
	
	if (($parada ne "RESUMEN") && ($parada ne "0") && ($parada ne "")){
		($result, $messages) = $object->validacionesPuerto($parada);
	}	
	
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkdelete');
	$linktag->setproperty('href', "javascript:elimina('esta Parada','" . $Ope::Config::cgicotizar . "?action=deleteparada&id=" . $object->getProperty('id_operacion') . "&parada=" . $parada . "');");
	$linktag->setproperty('content',$tagimgdelete->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','eliminar');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	if (($parada ne "RESUMEN") && ($parada ne "0") && ($parada ne "") &&  ( $object->getProperty('id_estado_actual') ne 'CE' ) && !$result)
		{$tag->setproperty('content',$linktag->gethtml());}
	else
		{$tag->setproperty('content',$tagimgdeleteinhab->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	# Armo celda de Adjuntos
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkadjuntar');
	$linktag->setproperty('href', $Ope::Config::cgicargarcomprobantes . "?action=view&id=" . $object->getProperty('id_operacion') . "&parada=" . $parada . "&timg=PUERTO");
	$linktag->setproperty('content',$tagimgadjunto->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','adjuntar');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	if (($parada eq "RESUMEN") || ($parada eq "0") || ($parada eq "") ||  ( $object->getProperty('id_estado_actual') eq 'BO' ))
		{$tag->setproperty('content',$tagimgadjuntoinhab->gethtml());}
	else
		{$tag->setproperty('content',$linktag->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();
	
	# Armo celda de Visualización - Sólo si ya se emitieron las ordenes de compra
	if  (( $object->getProperty('id_estado_actual') eq 'OC' ) 
					|| ( $object->getProperty('id_estado_actual') eq 'CU' ) 
					|| ( $object->getProperty('id_estado_actual') eq 'CE' ))
		{
			# Armo celda con Espacio Vacio
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','eliminar');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$tagimgtransparente->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$txt_botonera.=$tag->gethtml();

			# Armo celda con Alternativa de Vista
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkverctacte');
			if ($vista_selected eq "ctacte")
				{
					$linktag->setproperty('href', $Ope::Config::cgicotizar . "?action=view&id=" . $object->getProperty('id_operacion') . "&parada=" . $parada . "&vista=items");
					$linktag->setproperty('content',$tagimgvistaitems->gethtml());
				}
			else
				{
					$linktag->setproperty('href', $Ope::Config::cgicotizar . "?action=view&id=" . $object->getProperty('id_operacion') . "&parada=" . $parada . "&info=ctacte");
					$linktag->setproperty('content',$tagimgvistaeco->gethtml());
				}

			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','vista');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$linktag->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$txt_botonera.=$tag->gethtml();
		}

	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

sub getBotoneraItem() {
	my $object 			= shift;
	my $id_sucursal		= shift;
	my $parada			= shift;
	my $linea			= shift;
	my $permite_delete	= shift;
	my $permite_ajustes	= shift;
	my $tipo			= shift;
	my $cambio_cliente  = shift;

	my $txt_botonera="";

	if ($parada eq "")
		{return $txt_botonera;}

	my $tagimgedit 	= Std::HTMLObject->new();
	$tagimgedit->setproperty('tipo','img');
	$tagimgedit->setproperty('name','img_edit');
	$tagimgedit->setproperty('alt','Editar Item');

	my $tagimgeditinhab	= Std::HTMLObject->new();
	$tagimgeditinhab->setproperty('tipo','img');
	$tagimgeditinhab->setproperty('name','img_edit_inhab');
	$tagimgeditinhab->setproperty('alt','No se puede editar el Item');

	my $tagimgdelete	= Std::HTMLObject->new();
	$tagimgdelete->setproperty('tipo','img');
	$tagimgdelete->setproperty('name','img_delete');
	$tagimgdelete->setproperty('alt','Eliminar Item');

	my $tagimgdeleteinhab	= Std::HTMLObject->new();
	$tagimgdeleteinhab->setproperty('tipo','img');
	$tagimgdeleteinhab->setproperty('name','img_delete_inhab');
	$tagimgdeleteinhab->setproperty('alt','No se puede eliminar Item');

	my $tagimgajustar 	= Std::HTMLObject->new();
	$tagimgajustar->setproperty('tipo','img');
	$tagimgajustar->setproperty('name','img_ajustar');
	$tagimgajustar->setproperty('alt','Ajustar el Item');

	my $tagimgajustarinhab	= Std::HTMLObject->new();
	$tagimgajustarinhab->setproperty('tipo','img');
	$tagimgajustarinhab->setproperty('name','img_ajustar_inhab');
	$tagimgajustarinhab->setproperty('alt','No se puede ajustar el Item');
	
	my $tagimgaddfact 	= Std::HTMLObject->new();
	$tagimgaddfact->setproperty('tipo','img');
	$tagimgaddfact->setproperty('name','img_addfactura');
	$tagimgaddfact->setproperty('alt','Agregar Factura');

	my $tagimgaddfactinhab	= Std::HTMLObject->new();
	$tagimgaddfactinhab->setproperty('tipo','img');
	$tagimgaddfactinhab->setproperty('name','img_addfactura_inhab');
	$tagimgaddfactinhab->setproperty('alt','No se puede agregar una factura');
	
	my $tagimgaddnc 	= Std::HTMLObject->new();
	$tagimgaddnc->setproperty('tipo','img');
	$tagimgaddnc->setproperty('name','img_addnc');
	$tagimgaddnc->setproperty('alt','Agregar N/C');

	my $tagimgaddncinhab	= Std::HTMLObject->new();
	$tagimgaddncinhab->setproperty('tipo','img');
	$tagimgaddncinhab->setproperty('name','img_addnc_inhab');
	$tagimgaddncinhab->setproperty('alt','No se puede agregar una N/C');

	my $atributos=undef;
	if ($tipo eq "GRANDE")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgedit->setproperty('src',$Std::Theme::botoneditargde);
			$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditargdeinhab);
			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminargde);
			$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminargdeinhab);
			$tagimgajustar->setproperty('src',$Std::Theme::botonajustargde);
			$tagimgajustarinhab->setproperty('src',$Std::Theme::botonajustargdeinhab);
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgedit->setproperty('src',$Std::Theme::botoneditar);
			$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditarinhab);
			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminar);
			$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminarinhab);
			$tagimgajustar->setproperty('src',$Std::Theme::botonajustar);
			$tagimgajustarinhab->setproperty('src',$Std::Theme::botonajustarinhab);
			$tagimgaddfact->setproperty('src',$Std::Theme::botonaddfactura);
			$tagimgaddfactinhab->setproperty('src',$Std::Theme::botonaddfacturainhab);
			$tagimgaddnc->setproperty('src',$Std::Theme::botonaddnc);
			$tagimgaddncinhab->setproperty('src',$Std::Theme::botonaddncinhab);
		}

	$tagimgedit->setproperty('atributos',$atributos);
	$tagimgajustar->setproperty('atributos',$atributos);
	$tagimgdelete->setproperty('atributos',$atributos);
	$tagimgaddfact->setproperty('atributos',$atributos);
	$tagimgaddnc->setproperty('atributos',$atributos);

	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\">\n";
	$txt_botonera.="	<tr>\n";

	# Armo celda de Ajuste
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkajustar');
	if ( $cambio_cliente ) {
	    $linktag->setproperty('href', $Ope::Config::cgicotizar . "?action=editajuste&id=" . $object->getProperty('id_operacion') . "&parada=" . $parada . "&linea=" . $linea . "&cambio_cliente=Y" );
	}else{    
	    $linktag->setproperty('href', $Ope::Config::cgicotizar . "?action=editajuste&id=" . $object->getProperty('id_operacion') . "&parada=" . $parada . "&linea=" . $linea);
	}    
	$linktag->setproperty('content',$tagimgajustar->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','ajustar');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	if  ( $object->SePuedeAjustar()  && ( $permite_ajustes eq "S" ))
		{$tag->setproperty('content',$linktag->gethtml());}
	else
		{$tag->setproperty('content',$tagimgajustarinhab->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	# Armo celda de Edición
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkeditar');
	$linktag->setproperty('href', $Ope::Config::cgicotizar . "?action=edititem&id=" . $object->getProperty('id_operacion') . "&parada=" . $parada . "&linea=" . $linea);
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
	$linktag->setproperty('href', "javascript:elimina('este Item','"
									. $Ope::Config::cgicotizar . "?action=deleteitem&id=" 
									. $object->getProperty('id_operacion') 
									. "&parada=" . $parada . "&linea=" . $linea . "');");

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

	# Armo celda de Agregar Factura
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkaddfact');
	$linktag->setproperty('href', $Ope::Config::cgicargarcomprobantes . "?action=add&id=" . 
									$object->getProperty('id_operacion') . "&parada=" . 
									$parada . "&linea=" . $linea . "&tcomp=FAC" . 
									"&id_sucursal=" . $id_sucursal );
	$linktag->setproperty('content',$tagimgaddfact->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','Agregar Factura');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	if  ( $object->SePuedeAgregarComprobante() )
		{$tag->setproperty('content',$linktag->gethtml());}
	else
		{$tag->setproperty('content',$tagimgaddfactinhab->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	# Armo celda de Agregar Factura
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkaddnc');
	$linktag->setproperty('href', $Ope::Config::cgicargarcomprobantes . "?action=add&id=" . 
											$object->getProperty('id_operacion') . "&parada=" . 
											$parada . "&linea=" . $linea . "&tcomp=NC" . 
											"&id_sucursal=" . $id_sucursal);
	$linktag->setproperty('content',$tagimgaddnc->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','Agregar N/C');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	if  ( $object->SePuedeAgregarComprobante() )
		{$tag->setproperty('content',$linktag->gethtml());}
	else
		{$tag->setproperty('content',$tagimgaddncinhab->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();
	
	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

sub getListaPuertos () 
{

	my $object					= shift;


	#=== Cargo el Array de Puertos
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" 	isa_puertos.id_puerto, ";
	$queryst.=" 	isa_puertos.descripcion, ";
	$queryst.=" 	op.parada ";
	$queryst.=" FROM isa_puertos
					INNER JOIN  isa_operaciones_puertos op ON  ( op.id_operacion = " . $object->getProperty('id_operacion') . "  AND op.id_puerto = isa_puertos.id_puerto )" ;
	$queryst.="  ORDER BY op.parada ASC ; ";

	my $querypuertos= Std::Query->new($object->{'CONEXION'});
	$querypuertos->querymultiple($queryst);
	my $arreglopuertos	= $querypuertos->getfilas();
	my $cantpuertos   	= $querypuertos->getcantfilas();

    $Std::Config::debugging_digikol->ShowOnDebug('Traigo puertos : ---> ' .  $queryst . '............. <br>');
	my $listPuertos = "";
    for (my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
	{
		$listPuertos .= $arreglopuertos->[$x_puertos]{'descripcion'} . "  ";
	
	}
	return $listPuertos;
}

sub GetSolapasPuertos () {
	my $object					= shift;
	my $action					= shift;
	my $parada_selected			= shift;
	my $vista_selected			= shift;

    my $listado_html	="";
    my $validaciones	="";

	my $solapas = Std::Solapas->new();


	#=== Cargo Solapa de Resumen
 	my $link_resumen	= $Ope::Config::cgicotizar . "?action=view&id=" . $object->getProperty('id_operacion') . "&parada=RESUMEN&vista=" . $vista_selected;
	if (($parada_selected eq "") || ($parada_selected eq 'RESUMEN'))
		{$solapas->agregosolapa('RESUMEN',$link_resumen,'SELECTED');}
	else
		{$solapas->agregosolapa('RESUMEN',$link_resumen);}

	#=== Cargo Solapa de la Operación
 	my $link_operacion	= $Ope::Config::cgicotizar . "?action=view&id=" . $object->getProperty('id_operacion') . "&parada=0&vista=" . $vista_selected;
	if ($parada_selected eq '0')
		{$solapas->agregosolapa('Generales',$link_operacion,'SELECTED');}
	else
		{$solapas->agregosolapa('Generales',$link_operacion);}

	my $fechaaux	= Std::Fecha->new();

	#=== Cargo el Array de Puertos
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" 	isa_puertos.id_puerto, ";
	$queryst.=" 	CASE WHEN isa_terminales.descripcion IS NOT NULL
						THEN 
							isa_puertos.descripcion + ' (' + isa_terminales.descripcion + ')' 
						ELSE
							isa_puertos.descripcion + ' (' + isa_paises.nombre + ')' 
						END	as descripcion, ";
	$queryst.=" 	isa_operaciones_puertos.parada, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_puertos.fecha_entrada_programada', 'entrada') . ", ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_puertos.fecha_salida_real', 'salida') . " ";
	$queryst.=" FROM isa_puertos,  isa_paises , isa_operaciones_puertos 
							LEFT JOIN isa_terminales ON ( isa_operaciones_puertos.id_terminal = isa_terminales.id_terminal) ";
	$queryst.=" WHERE isa_operaciones_puertos.id_puerto	= isa_puertos.id_puerto ";
	$queryst.="  AND id_operacion = " . $object->getProperty('id_operacion');
	$queryst.="  AND isa_puertos.id_pais = isa_paises.id_pais ";
	###$queryst.="  AND id_estado			= 'OK' ";
	###$queryst.="  ORDER BY descripcion; ";
	$queryst.="  ORDER BY isa_operaciones_puertos.fecha_entrada_programada ASC ; ";

	my $querypuertos= Std::Query->new($object->{'CONEXION'});
	$querypuertos->querymultiple($queryst);
	my $arreglopuertos	= $querypuertos->getfilas();
	my $cantpuertos   	= $querypuertos->getcantfilas();

  $Std::Config::debugging_digikol->ShowOnDebug('Traigo puertos : ---> ' .  $queryst . '............. <br>');

    for (my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
	 {
	 	my $id_puerto			=$arreglopuertos->[$x_puertos]{'id_puerto'};
	 	my $desc_puerto			=$arreglopuertos->[$x_puertos]{'descripcion'};
	 	my $parada				=$arreglopuertos->[$x_puertos]{'parada'};
	 	my $entrada				=$arreglopuertos->[$x_puertos]{'entrada'};
		my $salida				=$arreglopuertos->[$x_puertos]{'salida'};

	 	my $link_parada			= $Ope::Config::cgicotizar . "?action=" . $action . "&id=" . $object->getProperty('id_operacion') . "&parada=" . $parada  . "&vista=" . $vista_selected;

		if ($parada eq $parada_selected)
			{$solapas->agregosolapa($desc_puerto . " " . $salida,$link_parada,'SELECTED');}
		else
			{$solapas->agregosolapa($desc_puerto . " " . $salida,$link_parada);}
	 }

   return $solapas->gethtml();
}

sub GetDatosParada() {
	my $object			= shift;
	my $action			= shift;
	my $parada			= shift;


	my $retorno;

	if ($parada ne "0")
		{
			my $fechaaux	= Std::Fecha->new();

			#=== Cargo el Puerto
			my $queryst="";
			$queryst.=" SELECT ";
			$queryst.=" 	iop.id_pais, ";
			$queryst.=" 	isa_puertos.descripcion as desc_puerto, ";
			$queryst.=" 	isa_puertos.descrip_general as desc_puerto_gral, ";
			$queryst.=" 	isa_puertos.cod_tango as cod_puerto_tango, ";
			$queryst.=" 	iop.id_puerto, ";
			$queryst.=" 	iop.id_terminal, ";
			$queryst.=" 	it.descripcion as terminal, ";
			$queryst.=" 	iop.tipo_carga, ";
			$queryst.=" 	iop.tn_carga, ";
			$queryst.=" 	iop.parada, ";
			$queryst.= $fechaaux->getSqlServerSelect('iop.fecha_entrada_programada', 'entrada') . ", ";
			$queryst.=" 	iop.hora_entrada_programada as hora_entrada, ";
			$queryst.=" 	iop.arrival_draft, ";
			$queryst.= $fechaaux->getSqlServerSelect('iop.fecha_salida_programada', 'salida') . ", ";
			$queryst.=" 	iop.hora_salida_programada	as hora_salida, ";
			$queryst.=" 	iop.sailing_draft, ";
			## Agregado para modificar las fechas de entrada y salida del puerto reales
			$queryst.= $fechaaux->getSqlServerSelect('iop.fecha_entrada_real', 'entrada_real') . ", ";
			$queryst.=" 	iop.hora_entrada_real as hora_entrada_real, ";
			$queryst.= $fechaaux->getSqlServerSelect('iop.fecha_salida_real', 'salida_real') . ", ";
			$queryst.=" 	iop.hora_salida_real	as hora_salida_real, ";
			$queryst.=" 	iop.fondeo_rpl	as fondeo_rpl ";
			$queryst.=" FROM isa_operaciones_puertos iop ";
			$queryst.=" LEFT JOIN isa_puertos on  iop.id_puerto	    = isa_puertos.id_puerto";
			$queryst.=" LEFT JOIN isa_terminales it on it.id_terminal = iop.id_terminal ";

			$queryst.=" WHERE iop.id_operacion 	= " . $object->getProperty('id_operacion');
			$queryst.="  AND  iop.parada        = " . $parada;
																																						


			my $query		= Std::Query->new($object->{'CONEXION'});
			$retorno		= $query->queryrecord($queryst);
		}
	else
		{
		    $retorno->{'desc_puerto'} = "Item Genérico";
			$retorno->{'id_puerto'} = "GEN";
			$retorno->{'parada'} 	= "0";
		}

	return $retorno
}
#--------------------------------------------------------------------------------------------------------------------
# Function: GetDatosPuertosOperacion
# Parámetros: 
#		Object: 	Objeto tipo operacion
#		action:	Acción - solo view por ahora
#		tipo_orden:	Ordenamiento con opciones: entrada_real al puerto (FECHA)y por id de parada.
# Descripción: Devuelve una array con la información de todos los puertos visitados por esta Operación 
# Llamada desde: 
# Comentario realizado por MMQ.
#--------------------------------------------------------------------------------------------------------------------
sub GetDatosPuertosOperacion() {
	my $object			= shift;
	my $action			= shift;
	my $tipo_orden		= shift;
	

	my $retorno;
	my $txt_errores = "";

	my $fechaaux	= Std::Fecha->new();

	#=== Cargo el Puerto
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" 	isa_operaciones_puertos.id_puerto, ";
	$queryst.=" 	isa_puertos.descripcion as puerto , ";
	$queryst.=" 	isa_puertos.descrip_general as puerto_gral , ";
	$queryst.=" 	isa_puertos.cod_tango as puerto_tango , ";
	$queryst.=" 	isa_operaciones_puertos.id_terminal, ";
	$queryst.=" 	it.descripcion terminal, ";
	$queryst.=" 	isa_operaciones_puertos.tipo_carga, ";
	$queryst.=" 	isa_operaciones_puertos.tn_carga, ";
	$queryst.=" 	isa_operaciones_puertos.parada, ";
	$queryst.=" 	ip.provincia, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_puertos.fecha_entrada_programada', 'entrada') . ", ";
	$queryst.=" 	isa_operaciones_puertos.hora_entrada_programada as hora_entrada, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_puertos.fecha_entrada_real', 'entrada_real') . ", ";
	$queryst.=" 	isa_operaciones_puertos.hora_entrada_real as hora_entrada_real, ";
	$queryst.=" 	isa_operaciones_puertos.arrival_draft, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_puertos.fecha_salida_programada', 'salida') . ", ";
	$queryst.=" 	isa_operaciones_puertos.hora_salida_programada	as hora_salida, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_puertos.fecha_salida_real', 'salida_real') . ", ";
	$queryst.=" 	isa_operaciones_puertos.hora_salida_real as hora_salida_real, ";
	$queryst.=" 	isa_operaciones_puertos.sailing_draft ";
	$queryst.=" FROM isa_operaciones_puertos ";
	$queryst.=" 	LEFT JOIN isa_puertos_provincias ipp on ipp.id_puerto = isa_operaciones_puertos.id_puerto ";
	$queryst.=" 	LEFT JOIN isa_provincias ip on ipp.id_provincia = ip.id_provincia ";
	$queryst.=" 	LEFT JOIN isa_terminales it on ( it.id_puerto = isa_operaciones_puertos.id_puerto AND 
														it.id_terminal = isa_operaciones_puertos.id_terminal ), isa_puertos "; 

					
	$queryst.=" WHERE id_operacion 	= " . $object->getProperty('id_operacion');
	$queryst.=" AND   isa_puertos.id_puerto 	= isa_operaciones_puertos.id_puerto ";
	if ( $tipo_orden eq 'FECHA'){
		$queryst.=" ORDER BY entrada_real asc" ;
	} else {	
		$queryst.=" ORDER BY parada " ;
	}
	$Std::Config::debugging_digikol->ShowOnDebug('SQLPUERTOS:  ' . $queryst . '<br>'); 
	my $queryitems		= Std::Query->new($object->{'CONEXION'});
	$queryitems->querymultiple($queryst);
	my $arregloitems	= $queryitems->getfilas();
	my $cantitems   	= $queryitems->getcantfilas();

    if ( $cantitems != 0 ){
        return $arregloitems, $cantitems, $txt_errores;
    
	}else{
            $txt_errores = "No hay puertos asociados a esta operacion. ";
	        return "","",$txt_errores;
	}        
}

sub GetDatosLinea() {
	my $object			= shift;
	my $action			= shift;
	my $parada			= shift;
	my $linea			= shift;

    
	my $fechaaux	= Std::Fecha->new();

    
	#=== Cargo el Item de Puerto
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" 	isa_operaciones_items.id_item, ";
	$queryst.=" 	isa_operaciones_items.id_proveedor, ";
	$queryst.=" 	isa_operaciones_items.cant_cotiz, ";
	$queryst.=" 	isa_operaciones_items.precio_unitario_cotiz, ";
	$queryst.=" 	isa_operaciones_items.precio_total_cotiz, ";
	$queryst.=" 	isa_operaciones_items.descuento_visible_cotiz, ";
	$queryst.=" 	isa_operaciones_items.descuento_invisible_cotiz, ";
	$queryst.=" 	isa_operaciones_items.origen, ";
	$queryst.=" 	isa_operaciones_items.cant_real, ";
	$queryst.=" 	isa_operaciones_items.precio_unitario_real, ";
	$queryst.=" 	isa_operaciones_items.precio_total_real, ";
	$queryst.=" 	isa_operaciones_items.descuento_visible_real, ";
	$queryst.=" 	isa_operaciones_items.descuento_invisible_real, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_items.fecha_inicio_prestacion', 'fecha_inicio_prestacion') . ", ";
	$queryst.=" 	isa_operaciones_items.hora_inicio_prestacion, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_items.fecha_fin_prestacion', 'fecha_fin_prestacion') . ", ";
	$queryst.=" 	isa_operaciones_items.hora_fin_prestacion, ";
	$queryst.=" 	isa_operaciones_items.id_oc_tango, ";
	$queryst.=" 	isa_operaciones_items.id_linea_oc_tango, ";
	$queryst.=" 	isa_operaciones_items.observaciones, ";
	$queryst.=" 	isa_operaciones_items.id_cliente, ";
	$queryst.=" 	isa_operaciones_items.descuento_ac, ";
	$queryst.=" 	isa_operaciones_items.precio_bruto_total, ";
	$queryst.=" 	isa_operaciones_items.id_sucursal ";
	$queryst.=" FROM isa_operaciones_items ";
	$queryst.=" WHERE id_operacion 	= " . $object->getProperty('id_operacion');
	$queryst.="  AND parada			= " . $parada;
	$queryst.="  AND linea			= " . $linea;
	$Std::Config::debugging_digikol->ShowOnDebug('GetDatosLinea:  ' . $queryst . '<br>'); 
	my $query		= Std::Query->new($object->{'CONEXION'});

	return $query->queryrecord($queryst);
}

sub ShowDatosParada() {
	my $object			= shift;
	my $action			= shift;
	my $parada			= shift;

    my $listado_html	="";
    my $validaciones	="";

	if (($parada) && ($parada ne "RESUMEN"))
		{
			my $query_rec = $object->GetDatosParada($action, $parada);

    		$listado_html .= "<table border=0 cellpadding=2 cellspacing=2>\n";
    		$listado_html .= "<tr>\n";

            #==== Titulo Tipo de Carga
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_tit_tipo_carga');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Type of Cargo:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Tipo Carga
			my $content = $query_rec->{'tipo_carga'};
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_tipo_carga');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

              $listado_html .= "<td></td>";
			#==== Titulo Tonelaje Carga
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_tit_tn_carga');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Quantity(tn.):');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Tonelaje Carga
			my $content = $query_rec->{'tn_carga'};
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_tn_carga');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Titulo Fondeo
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_tit_fondeo');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Anchorage:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Fondeo
			my $content = $query_rec->{'fondeo_rpl'};
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_fondep_rpl');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
            $listado_html .= "</tr><tr>\n";
            
			#==== Titulo Entrada al Puerto
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_tit_entrada');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Scheduled Arrival:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Fecha de Entrada al Puerto
			my $content = $query_rec->{'entrada'};
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_fecha_entrada');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Hora de Entrada al Puerto
			my $content = $query_rec->{'hora_entrada'};
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_hora_entrada');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Titulo Arrival Draft
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_tit_arrival_draft');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Arrival Draft:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Arrival Draft
			my $numero = Std::Numero->new($query_rec->{'arrival_draft'});
			my $content=$numero->FormatoNumero('DECIMAL');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_arrival_draft');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

            #==== Titulo Entrada al Puerto real
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_tit_entrada_real');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Real Arrival:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Fecha de Entrada al Puerto real
			my $content = $query_rec->{'entrada_real'};
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_fecha_entrada_real');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Hora de Entrada al Puerto real
			my $content = $query_rec->{'hora_entrada_real'};
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_hora_entrada_real');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		   $listado_html .= "</tr><tr>\n";

			#==== Titulo Salida del Puerto
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_tit_salida');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Scheduled Departure:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Fecha de Salida del Puerto
			my $content = $query_rec->{'salida'};
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_fecha_salida');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Hora de Salida del Puerto
			my $content = $query_rec->{'hora_salida'};
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_hora_salida');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Titulo Sailing draft
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_tit_sailing_draft');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Sailing Draft:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Sailing Draft
			my $numero = Std::Numero->new($query_rec->{'sailing_draft'});
			my $content=$numero->FormatoNumero('DECIMAL');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_sailing_draft');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

            #==== Titulo Salida del Puerto real
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_tit_salida_real');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Real Departure:');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Fecha de Salida del Puerto real
			my $content = $query_rec->{'salida_real'};
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_fecha_salida_real');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Hora de Salida al Puerto real
			my $content = $query_rec->{'hora_salida_real'};
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_hora_salida_real');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		   $listado_html .= "</tr>\n";
		   $listado_html .= "</table>\n";
		}

   return $listado_html, $validaciones;
}

            
sub GetMontoProformadoxItem()
{
	my $object		= shift;
	my $id_sucursal	= shift;
	my $item		= shift;
	my $parada 		= shift;

		my $querytxt="";
    	$querytxt.=" SELECT sum(precio_total_real) total_proformado_item";
	    $querytxt.=" FROM  isa_operaciones_items ";
    	$querytxt.="	WHERE id_operacion 	= " . $object->getProperty('id_operacion');
    	$querytxt.="	AND   id_item 		= " .   $item;
		$querytxt.="	AND   id_sucursal 	= " .   $id_sucursal;
		if ( $parada){
			$querytxt.="	AND   parada = " .   $parada;
		}	
    	$querytxt.="	AND   id_oc_tango <> ' ' " ;
		$querytxt.=" GROUP BY id_operacion, id_item " ;
		$Std::Config::debugging_digikol->ShowOnDebug('query de PROFORMADO ' . $querytxt . " --- "  . '<br>');
		my $query		= Std::Query->new($object->{'CONEXION'});
		my $importe_proformado     =$query->queryrecord($querytxt);
		
		return  $importe_proformado->{'total_proformado_item'};
}
##Metodo que obtiene el precio/costo inicial y final por operacion y por parada, sumando todos los items. lfs
sub getPreciosTotales()
{
	my $object		= shift;
	my $parada		= shift;

		my $querytxt="";
    	$querytxt.=" SELECT sum(precio_total_cotiz) as precio_cotiz, sum(precio_total_real) as precio_real";
	    $querytxt.=" FROM  isa_operaciones_items ";
    	$querytxt.="	WHERE id_operacion 	= " . $object->getProperty('id_operacion');
    	$querytxt.="	AND   parada 		= " . $parada;
		$querytxt.=" GROUP BY id_operacion,parada " ;
		
		$Std::Config::debugging_digikol->ShowOnDebug('query de precios ' . $querytxt . " --- "  . '<br>');
		my $query		= Std::Query->new($object->{'CONEXION'});
		my $precios     =$query->queryrecord($querytxt);
		
		return  ($precios->{'precio_cotiz'},$precios->{'precio_real'});
}
# Function : GetAllItemsSum
# Llamada desde ope_liquidaroperaciones 
sub GetAllItemsSum(){
    my $object         = shift;
   # Es la solapa de datos generales de la operación
    my $queryst        = "";
    $queryst.="SELECT ";
		
    if ( $object->getProperty ('id_sucursal') eq 7 and $object->getProperty('id_plancuentas'))
	{
		$queryst.=" isa_operaciones_items.id_sucursal				as id_sucursal, ";
		$queryst.=" isa_sucursales.nombre_sucursal				as nombre_sucursal, ";
		$queryst.=" isa_operaciones_items.id_cliente				as id_cliente, ";
		$queryst.=" 'Proformado'				                    as tipo_item, ";
		$queryst.=" npci.id_depto				 				as id_depto , ";
		$queryst.=" isa_items.id_item				 				as id_item, ";
		$queryst.=" npci.nombre_item			 				as desc_item, ";
		$queryst.=" npci.order_list		 						as orden_impresion, ";
		$queryst.=" sum(isa_operaciones_items.precio_total_real)    as precio_total_real ";
		$queryst.="FROM isa_items, nav_PlanCuentasItems npci , ";
		$queryst.="		isa_operaciones_items, ";
		$queryst.="		isa_sucursales ";
		$queryst.="WHERE 1=1 ";
		$queryst.="  AND isa_items.id_item							= isa_operaciones_items.id_item ";
		$queryst.="  AND isa_items.id_sucursal						= isa_operaciones_items.id_sucursal ";
		$queryst.="  AND isa_items.id_item							= npci.id_item ";
		$queryst.="  AND isa_items.id_sucursal						= npci.id_sucursal ";
		$queryst.="  AND npci.id_planCuentas						=  " . $object->getProperty('id_plancuentas') ;
		$queryst.="  AND isa_operaciones_items.id_operacion 		= " . $object->getProperty('id_operacion');
		$queryst.="  AND isa_operaciones_items.id_sucursal 		    = isa_sucursales.id_sucursal " ;
        $queryst.=" GROUP BY isa_operaciones_items.id_sucursal,isa_sucursales.nombre_sucursal, 
									isa_operaciones_items.id_cliente, npci.id_depto, npci.nombre_item,
									isa_items.id_item, npci.order_list ";
        $queryst.=" UNION ";
		$queryst.="SELECT ";
		$queryst.=" ipa.id_sucursal									as id_sucursal, ";
		$queryst.=" isa_sucursales.nombre_sucursal				    as nombre_sucursal, ";
		$queryst.=" ipa.id_cliente									as id_cliente, ";
		$queryst.=" 'Ajustes'				                        as tipo_item, ";
		$queryst.=" npci.id_depto				 				as id_depto , ";
		$queryst.=" isa_items.id_item				 				as id_item, ";
		$queryst.=" npci.nombre_item			 				as desc_item, ";
		$queryst.=" npci.order_list		 						as orden_impresion, ";
		$queryst.=" sum(ipa.importe)    as precio_total_real ";
		$queryst.="FROM isa_preliquidaciones_aju ipa, nav_PlanCuentasItems npci , ";
		$queryst.="		isa_items      , ";
		$queryst.="		isa_sucursales ";
		$queryst.=" WHERE 1=1 "; 
		$queryst.="  AND isa_items.id_sucursal		= ipa.id_sucursal ";
		$queryst.="  AND isa_items.id_item		    = ipa.id_item ";
		$queryst.="  AND isa_items.id_item			= npci.id_item ";
		$queryst.="  AND isa_items.id_sucursal		= npci.id_sucursal ";
		$queryst.="  AND npci.id_planCuentas		=  " . $object->getProperty('id_plancuentas') ;
		$queryst.="  AND ipa.id_operacion 		    = " . $object->getProperty('id_operacion');
		$queryst.="  AND ipa.id_sucursal 		    = isa_sucursales.id_sucursal " ;
        $queryst.=" GROUP BY  ipa.id_sucursal,isa_sucursales.nombre_sucursal, ipa.id_cliente,
									npci.id_depto, npci.nombre_item, isa_items.id_item, npci.order_list";
        $queryst.=" ORDER BY isa_sucursales.nombre_sucursal, id_cliente, npci.id_depto, npci.order_list ";

	
	}
    else 
	{		
		# $queryst.=" isa_clientes_tango." . $Tango::Config::campo_desc_cliente . " as desc_cliente, ";
		$queryst.=" isa_operaciones_items.id_sucursal				as id_sucursal, ";
 		$queryst.=" isa_sucursales.nombre_sucursal				as nombre_sucursal, ";
		$queryst.=" isa_operaciones_items.id_cliente				as id_cliente, ";
		$queryst.=" 'Proformado'				                    as tipo_item, ";
		$queryst.=" isa_items.id_item				 				as id_item, ";
		$queryst.=" isa_items.descripcion			 				as desc_item, ";
		$queryst.=" isa_items.orden_impresion		 				as orden_impresion, ";
		$queryst.=" sum(isa_operaciones_items.precio_total_real)    as precio_total_real ";
		$queryst.="FROM isa_items, ";
		$queryst.="		isa_operaciones_items, ";
		$queryst.="		isa_sucursales ";
		$queryst.="WHERE 1=1 ";
		#$queryst.="  AND isa_operaciones_items.id_cliente           = isa_clientes_tango." . $Tango::Config::campo_id_cliente;
		$queryst.="  AND isa_items.id_item							= isa_operaciones_items.id_item ";
		$queryst.="  AND isa_items.id_sucursal						= isa_operaciones_items.id_sucursal ";
		$queryst.="  AND isa_operaciones_items.id_operacion 		= " . $object->getProperty('id_operacion');
		$queryst.="  AND isa_operaciones_items.id_sucursal 		    = isa_sucursales.id_sucursal " ;
        $queryst.=" GROUP BY isa_operaciones_items.id_sucursal,isa_sucursales.nombre_sucursal, 
									isa_operaciones_items.id_cliente, isa_items.descripcion,
									isa_items.id_item, isa_items.orden_impresion ";
        $queryst.=" UNION ";
		$queryst.="SELECT ";
			# $queryst.=" isa_clientes_tango." . $Tango::Config::campo_desc_cliente . " as desc_cliente, ";
		$queryst.=" ipa.id_sucursal									as id_sucursal, ";
		$queryst.=" isa_sucursales.nombre_sucursal				    as nombre_sucursal, ";
		$queryst.=" ipa.id_cliente									as id_cliente, ";
		$queryst.=" 'Ajustes'				                        as tipo_item, ";
		$queryst.=" isa_items.id_item				 				as id_item, ";
		$queryst.=" isa_items.descripcion			 				as desc_item, ";
		$queryst.=" isa_items.orden_impresion		 				as orden_impresion, ";
		$queryst.=" sum(ipa.importe)    as precio_total_real ";
		$queryst.="FROM isa_preliquidaciones_aju ipa, ";
		$queryst.="		isa_items      , ";
		$queryst.="		isa_sucursales ";
		$queryst.=" WHERE 1=1 "; 
		#$queryst.="ipa.id_cliente          = isa_clientes_tango." . $Tango::Config::campo_id_cliente;
		$queryst.="  AND isa_items.id_sucursal		 = ipa.id_sucursal ";
		$queryst.="  AND isa_items.id_item		     = ipa.id_item ";
		$queryst.="  AND ipa.id_operacion 		     = " . $object->getProperty('id_operacion');
		$queryst.="  AND ipa.id_sucursal 		     = isa_sucursales.id_sucursal " ;
           # $queryst.=" GROUP BY isa_clientes_tango." . $Tango::Config::campo_desc_cliente . ",isa_items.descripcion,isa_items.id_item, ipa.id_cliente ";
           # $queryst.=" ORDER BY isa_clientes_tango." . $Tango::Config::campo_desc_cliente . ", isa_items.descripcion";
        $queryst.=" GROUP BY  ipa.id_sucursal,isa_sucursales.nombre_sucursal, ipa.id_cliente,
									isa_items.descripcion,isa_items.id_item, isa_items.orden_impresion";
        $queryst.=" ORDER BY isa_sucursales.nombre_sucursal, id_cliente, isa_items.orden_impresion";
	}
    $Std::Config::debugging_digikol->ShowOnDebug('Query Sum Items a preliquidar: ' . $queryst . '<br>');  	
    my $queryitems		= Std::Query->new($object->{'CONEXION'});
	$queryitems->querymultiple($queryst);
	my $arregloitems	= $queryitems->getfilas();
	my $cantitems   	= $queryitems->getcantfilas();

    return $arregloitems, $cantitems;
    
}              



# Function : GetAllItemsProformaCliente
# Llamada ope_imprimirproforma.cgi
sub GetAllItemsProformaCliente   
{
    my $object         = shift;
   

    my $queryst        = "";


	$queryst = " SELECT 
					ip.descripcion as puerto, ip.id_puerto, CASE WHEN  p.parada is NULL THEN 1 ELSE p.parada END as parada, 
					isa_items.id_item	as id_item, isa_items.descripcion	as desc_item, isa_items.orden_impresion,
					sum (isa_operaciones_items.descuento_visible_cotiz * isa_operaciones_items.precio_total_cotiz / 100)	as descuento_visible_cotiz,
					sum (isa_operaciones_items.precio_total_cotiz)	as precio_total_cotiz, 
					sum (isa_operaciones_items.precio_total_cotiz - (isa_operaciones_items.descuento_visible_cotiz * isa_operaciones_items.precio_total_cotiz / 100)) as precio_neto_cotiz, 
					sum (isa_operaciones_items.precio_bruto_total) as precio_bruto_total,
					sum (isa_operaciones_items.descuento_ac) as descuento_ac
				FROM isa_items, isa_operaciones_items
						LEFT JOIN  isa_operaciones_puertos p ON 
									(  isa_operaciones_items.parada = p.parada AND
															isa_operaciones_items.id_operacion = p.id_operacion)
						LEFT JOIN isa_puertos ip ON ( p.id_puerto = ip.id_puerto ) 
				WHERE isa_items.id_item	= isa_operaciones_items.id_item  
					AND isa_items.id_sucursal	= isa_operaciones_items.id_sucursal 
					AND isa_operaciones_items.id_operacion = " . $object->getProperty('id_operacion') . " 
				GROUP BY ip.descripcion,  ip.id_puerto,p.parada, isa_items.id_item, isa_items.descripcion, isa_items.orden_impresion
				HAVING  sum (isa_operaciones_items.precio_bruto_total) > 0 
				ORDER BY orden_impresion,id_item, p.parada " ;
	$Std::Config::debugging_digikol->ShowOnDebug('OPERACION.PM --> Query GetAllItemsProformaCliente: ' . $queryst . '<br>');  
    my $queryitems		= Std::Query->new($object->{'CONEXION'});
	$queryitems->querymultiple($queryst);
	my $arregloitems	= $queryitems->getfilas();
	my $cantitems   	= $queryitems->getcantfilas();

    return $arregloitems, $cantitems;
}          			
				
### Proforma nuevo 30-03-2015
sub GetAllItemsProforma   
{
      my $object         = shift;
    my $order          = shift; 

    my $queryst        = "";
    
 
    # Es la solapa de datos generales de la operación
    
	$queryst.="SELECT ";
	$queryst.=" ip.descripcion as puerto, ip.descrip_general as puerto_gral, isa_items.id_item	as id_item, isa_items.descripcion	as desc_item, "; 
	$queryst.=" isa_operaciones_items.id_proveedor	as id_proveedor, ";
	$queryst.=" sum (isa_operaciones_items.descuento_visible_real * 
				isa_operaciones_items.precio_total_real / 100)	as descuento_visible_real,";
    $queryst.=" sum (isa_operaciones_items.precio_total_real)	as precio_total_real, ";
    $queryst.=" sum (isa_operaciones_items.precio_total_real - 
					(isa_operaciones_items.descuento_visible_real * 
							isa_operaciones_items.precio_total_real / 100)) as precio_neto_total ";
	$queryst.=" FROM isa_items, isa_operaciones_items
						LEFT JOIN  isa_operaciones_puertos p ON 
									(  isa_operaciones_items.parada = p.parada AND
															isa_operaciones_items.id_operacion = p.id_operacion)
						LEFT JOIN isa_puertos ip ON ( p.id_puerto = ip.id_puerto ) ";
	$queryst.="  WHERE isa_items.id_estado	= 'OK' AND isa_items.id_item	= isa_operaciones_items.id_item "; 
	$queryst.="  AND isa_items.id_sucursal	= isa_operaciones_items.id_sucursal "; 
	$queryst.="   AND isa_operaciones_items.id_operacion = ". $object->getProperty('id_operacion');
	$queryst.="   GROUP BY ip.descripcion,   ip.descrip_general, isa_items.id_item, isa_items.descripcion,  
							isa_operaciones_items.id_proveedor ";
	$queryst.="  HAVING  sum (isa_operaciones_items.precio_total_real) > 0 ";
   $queryst.=" ORDER BY ip.descripcion,  isa_items.descripcion ";
   
	$Std::Config::debugging_digikol->ShowOnDebug('Query Sum Items a proformar: ' . $queryst . '<br>');  
    my $queryitems		= Std::Query->new($object->{'CONEXION'});
	$queryitems->querymultiple($queryst);
	my $arregloitems	= $queryitems->getfilas();
	my $cantitems   	= $queryitems->getcantfilas();

    return $arregloitems, $cantitems;
}          

#### No modificado - 27/06/2015
sub GetImportePagadoPorOperacion() {
	my $object			= shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );

	my $queryst="";
	$queryst.=" SELECT distinct ft.cod_provee, ft.n_comp, ft.t_comp ";
	$queryst.=" FROM  isa_operaciones_items ioi ";
	$queryst.=" 	, isa_fact_prov_tango    ft ";
	$queryst.=" WHERE ft.n_orden_co    = ioi.id_oc_tango collate latin1_general_bin ";
	$queryst.=" AND   ft.n_rengl_oc    = ioi.id_linea_oc_tango  ";
    $queryst.=" AND   ioi.id_operacion = " . $object->getProperty('id_operacion');
    
    $Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . '<br>');

	$query->querymultiple($queryst);
	my $arreglo     = $query->getfilas();
	my $cantidad   	= $query->getcantfilas();

    my $cod_provee = "";
    my $n_comp = "";
    my $t_comp = "";
    my $importe = 0; 
    my $query_rec ; 
    
    for (my $x_cant=0; $x_cant<$cantidad; $x_cant++) {

		$cod_provee = $arreglo->[$x_cant]{'cod_provee'};
		$n_comp     = $arreglo->[$x_cant]{'n_comp'};
		$t_comp     = $arreglo->[$x_cant]{'t_comp'};

        $queryst="";
	    $queryst.=" SELECT (op.import_can/cpa.cotizacion) as importe ";
	    $queryst.=" FROM  isa_imputaciones_comp_cp_tango op ";
	    $queryst.="     , isa_comprobantes_cpa_tango     cpa  ";
	    $queryst.=" WHERE op.COD_PROVEE =  " . $cod_provee;
	    $queryst.="   AND op.T_COMP_FAC =  '" . $t_comp . "' ";
	    $queryst.="   AND op.N_COMP_FAC =  '" . $n_comp . "' " ;
	    $queryst.="   AND op.T_COMP_CAN = '" . $Tango::Config::tipo_comp_pagos . "' ";
	    $queryst.="   AND op.T_COMP_CAN = cpa.T_COMP ";
	    $queryst.="   AND op.N_COMP_CAN = cpa.N_COMP ";

        $Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . '<br>');
	    $query_rec = $query->queryrecord($queryst);

	    $importe += $query_rec->{'importe'};
    }

    $Std::Config::debugging_digikol->ShowOnDebug('Importe: ' . $importe . '<br>');
	return $importe
}

#--------------------------------------------------------------------------------------------------------------------
# Function: GetImporteNCs
# Parámetros: 
#		Object: 	Objeto tipo operacion
# Descripción:  Devuelve el importe total de NCs imputadas a la operación.
# Llamada desde: getTablaResumenEco
# Comentario realizado por MMQ.
#--------------------------------------------------------------------------------------------------------------------
sub GetImporteNCs{
    my $object			= shift;

	my $query      	= Std::Query->new( $object->{'CONEXION'} );
	my $queryst 	= " SELECT dbo.FGetImporteNCSxOperacion(" . $object->getProperty('id_operacion') . ") as importe " ;
	my $query_rec 	= $query->queryrecord($queryst);
	my $importe 	= $query_rec->{'importe'};
		
   	return $importe;

}

#--------------------------------------------------------------------------------------------------------------------
# Function: GetImporteNCsSinImputar
# Parámetros: 
#		Object: 	Objeto tipo operacion
# Descripción:  Devuelve el importe total de NCs sin imputar a un pago de la operación.
# Llamada desde: getTablaResumenEco
# Comentario realizado por MMQ.
#--------------------------------------------------------------------------------------------------------------------
sub GetImporteNCsVinculadas{
    my $object			= shift;

	my $query      	= Std::Query->new( $object->{'CONEXION'} );
	# my $queryst 	= " SELECT dbo.FGetImporteNCxOperacionVinculadas(" . 
							# $object->getProperty('id_operacion') . ") as importe " ;
	
	 my $queryst 	 = " SELECT sum(tot_ncsinimp)  as importe";
	 $queryst 		.= " FROM isa_creditos_proveedor ";
	 $queryst 		.= " WHERE COD_CLASIF = '" . $object->getProperty('nro_ext_operacion') . "' ";
	 
	 $Std::Config::debugging_digikol->ShowOnDebug('OPERACION.PM : Consulta de créditos  -->' . 
													$queryst . '............. <br>');
							
	my $query_rec 	= $query->queryrecord($queryst);
	my $importe 	= $query_rec->{'importe'};
		
   	return $importe;

}
#--------------------------------------------------------------------------------------------------------------------
# Function: GetTablaItems
# Parámetros: 
#		Object: 	Objeto tipo operacion
#		action:	Acción - solo view por ahora
#		parada:	Nro. de parada del buque
#		vista:		Items/económica
# Descripción: Genera una tabla html con la información de todos los items asociados a una parada determinada. La parada 0 contendrá todos los items generales. 
# Llamada desde: ope_cotizar.cgi
# Comentario realizado por MMQ.
#--------------------------------------------------------------------------------------------------------------------
sub GetTablaItems() {
	my $object			= shift;
	my $action			= shift;
	my $parada			= shift;
	my $vista			= shift;

	my $queryst="";

	my $tot_cotizado = 0;
	my $tot_real	 = 0;
	my $tot_bruto	 = 0;
	my $tot_ajustado = 0;
	my $tot_facts	 = 0;
	my $tot_oc		 = 0;
	my $tot_facturado= 0;
	my $tot_desc_ac	 = 0;
	my $tot_op = 0;
	my $tot_ncs = 0;
	my $importe_dif		= 0;
	
	if (($parada eq "") || ($parada eq "RESUMEN"))
	{
			
		if ( ($object->getProperty('id_sucursal') eq 7 or $object->getProperty('id_sucursal') eq 8 or $object->getProperty('id_sucursal') eq 10) 
						and $object->getProperty('id_plancuentas'))										  
		{
				$queryst.=" SELECT 	ope.id_item, ";
				$queryst.="   pci.nombre_item as desc_item, parada, id_puerto, ope.id_sucursal, nombre_sucursal, pci.id_depto, pci.order_list as orden_impresion, total_cotiz, total_real ";
				$queryst.=" FROM dbo.ResumenItemsxOpe(" . $object->getProperty('id_operacion') . ") ope	
								left join nav_PlanCuentasItems pci ON ( ope.id_item = pci.id_item AND 
											ope.id_sucursal = pci.id_sucursal AND 
											pci.id_planCuentas = " . $object->getProperty('id_plancuentas') . ") ";
				$queryst.="  ORDER BY  parada, pci.id_depto, orden_impresion";							
		} else { 
				$queryst.=" SELECT 	id_item, ";
				$queryst.="   desc_item, parada, id_puerto, id_sucursal, nombre_sucursal, orden_impresion, total_cotiz, total_real ";
				$queryst.=" FROM dbo.ResumenItemsxOpe(" . $object->getProperty('id_operacion') . ") ";
				$queryst.="  ORDER BY  parada, orden_impresion";
		}
			
	}
	elsif ($parada eq "0")
	{
			# Es la solapa de datos generales de la operación

			$queryst.="SELECT ";
			$queryst.=" isa_rubros_items.id_rubro 		 				as id_rubro, ";
			$queryst.=" isa_rubros_items.descripcion 	 				as desc_rubro, ";
			$queryst.=" isa_sub_rubros_items.id_sub_rubro			 	as id_sub_rubro, ";
			$queryst.=" isa_sub_rubros_items.descripcion				as desc_sub_rubro, ";
			$queryst.=" isa_items.id_item				 				as id_item, ";
			$queryst.=" isa_items.descripcion			 				as desc_item, ";
			$queryst.=" isa_items.orden_impresion		 				as orden_impresion, ";
			$queryst.=" isa_operaciones_items.parada					as parada, ";
			$queryst.=" isa_operaciones_items.cant_cotiz				as cant_cotiz, ";
			$queryst.=" isa_operaciones_items.precio_total_cotiz		as precio_total_cotiz, ";
			$queryst.=" isa_operaciones_items.descuento_visible_cotiz	as descuento_visible_cotiz, ";
			$queryst.=" isa_operaciones_items.descuento_invisible_cotiz	as descuento_invisible_cotiz, ";
			$queryst.=" isa_operaciones_items.precio_unitario_real		as precio_unitario_real, ";
			$queryst.=" isa_operaciones_items.cant_real					as cant_real, ";
			$queryst.=" isa_operaciones_items.precio_total_real			as precio_total_real, ";
			$queryst.=" isa_operaciones_items.descuento_visible_real	as descuento_visible_real, ";
			$queryst.=" isa_operaciones_items.descuento_invisible_real	as descuento_invisible_real, ";
			$queryst.=" 'GEN'											as id_puerto, ";
			$queryst.=" isa_operaciones_items.id_proveedor				as id_proveedor, ";
			$queryst.=" isa_operaciones_items.linea						as linea, ";
			$queryst.=" isa_operaciones_items.id_oc_tango				as id_oc_tango, ";
			$queryst.=" isa_operaciones_items.id_linea_oc_tango			as id_linea_oc_tango, ";
			$queryst.=" isa_operaciones_items.observaciones				as observaciones, ";
			$queryst.=" isa_operaciones_items.id_sucursal				as id_sucursal, ";
			$queryst.=" isa_operaciones_items.descuento_ac				as descuento_ac, ";
			$queryst.=" isa_operaciones_items.precio_bruto_total		as precio_bruto_total, ";
			$queryst.=" isa_sucursales.nombre_sucursal					as nombre_sucursal ";
			$queryst.="FROM isa_items, ";
			$queryst.="		isa_sucursales, ";
			$queryst.="		isa_rubros_items, ";
			$queryst.="		isa_sub_rubros_items, ";
			$queryst.="		isa_operaciones_items ";
			$queryst.="WHERE isa_items.id_sub_rubro 					= isa_sub_rubros_items.id_sub_rubro ";
			$queryst.="  AND isa_rubros_items.id_rubro 					= isa_sub_rubros_items.id_rubro ";
			###$queryst.="  AND isa_items.id_estado						= 'OK' ";
			$queryst.="  AND isa_items.id_item							= isa_operaciones_items.id_item ";
			$queryst.="  AND isa_items.id_sucursal						= isa_operaciones_items.id_sucursal ";
			$queryst.="  AND isa_items.id_sucursal						= isa_sucursales.id_sucursal ";
			$queryst.="  AND isa_operaciones_items.id_operacion 		= " . $object->getProperty('id_operacion');
			$queryst.="  AND isa_operaciones_items.parada				= " . $parada. " ";
		}
	else
		{
				# Es una parada normal en un puerto
			if ( ($object->getProperty('id_sucursal') eq 7 or $object->getProperty('id_sucursal') eq 8 or $object->getProperty('id_sucursal') eq 10) 
							and  $object->getProperty('id_plancuentas') )
			{
				
			$queryst.="SELECT ";
			$queryst.=" isa_items.id_item				 				as id_item, ";
			$queryst.=" pci.nombre_item			 						as desc_item, ";
			$queryst.=" pci.order_list					 				as orden_impresion, ";
			$queryst.=" pci.id_depto			 						as id_depto, ";
			$queryst.=" isa_operaciones_items.parada					as parada, ";
			$queryst.=" isa_operaciones_items.cant_cotiz				as cant_cotiz, ";
			$queryst.=" isa_operaciones_items.precio_total_cotiz		as precio_total_cotiz, ";
			$queryst.=" isa_operaciones_items.descuento_visible_cotiz	as descuento_visible_cotiz, ";
			$queryst.=" isa_operaciones_items.descuento_invisible_cotiz	as descuento_invisible_cotiz, ";
			$queryst.=" isa_operaciones_items.precio_unitario_real		as precio_unitario_real, ";
			$queryst.=" isa_operaciones_items.cant_real					as cant_real, ";
			$queryst.=" isa_operaciones_items.precio_total_real			as precio_total_real, ";
			$queryst.=" isa_operaciones_items.descuento_visible_real	as descuento_visible_real, ";
			$queryst.=" isa_operaciones_items.descuento_invisible_real	as descuento_invisible_real, ";
			$queryst.=" isa_operaciones_puertos.id_puerto				as id_puerto, ";
			$queryst.=" isa_operaciones_items.id_proveedor				as id_proveedor, ";
			$queryst.=" isa_operaciones_items.linea						as linea, ";
			$queryst.=" isa_operaciones_items.id_oc_tango				as id_oc_tango, ";
			$queryst.=" isa_operaciones_items.id_linea_oc_tango			as id_linea_oc_tango, ";
			$queryst.=" isa_operaciones_items.observaciones				as observaciones,";
			$queryst.=" isa_operaciones_items.id_sucursal				as id_sucursal, ";
			$queryst.=" isa_operaciones_items.descuento_ac				as descuento_ac, ";
			$queryst.=" isa_operaciones_items.precio_bruto_total		as precio_bruto_total, ";
			$queryst.=" isa_sucursales.nombre_sucursal					as nombre_sucursal ";
			$queryst.="FROM isa_items   left join nav_PlanCuentasItems pci ON ( 
								isa_items.id_item = pci.id_item AND isa_items.id_sucursal = pci.id_sucursal AND
								pci.id_planCuentas = " . $object->getProperty('id_plancuentas') . " ) , ";
			$queryst.="		isa_sucursales , ";
			$queryst.=" 	isa_operaciones_puertos, ";
			$queryst.="		isa_operaciones_items  ";
			$queryst.=" WHERE 1=1 ";
			$queryst.="  AND isa_items.id_item							= isa_operaciones_items.id_item ";
			$queryst.="  AND isa_items.id_sucursal						= isa_operaciones_items.id_sucursal ";
			$queryst.="  AND isa_items.id_sucursal						= isa_sucursales.id_sucursal ";
			$queryst.="  AND isa_operaciones_items.id_operacion 		= " . $object->getProperty('id_operacion');
			$queryst.="  AND isa_operaciones_items.parada				= " . $parada. " ";
			$queryst.="  AND isa_operaciones_items.id_operacion = isa_operaciones_puertos.id_operacion";
			$queryst.="  AND isa_operaciones_items.parada 		= isa_operaciones_puertos.parada";
			$queryst.="  ORDER BY  parada,  id_depto, order_list ";

			} else 
			{
			$queryst.="SELECT ";
			$queryst.=" isa_rubros_items.id_rubro 		 				as id_rubro, ";
			$queryst.=" isa_rubros_items.descripcion 	 				as desc_rubro, ";
			$queryst.=" isa_sub_rubros_items.id_sub_rubro			 	as id_sub_rubro, ";
			$queryst.=" isa_sub_rubros_items.descripcion				as desc_sub_rubro, ";
			$queryst.=" isa_items.id_item				 				as id_item, ";
			$queryst.=" isa_items.descripcion			 				as desc_item, ";
			$queryst.=" isa_items.orden_impresion		 				as orden_impresion, ";
			$queryst.=" isa_operaciones_items.parada					as parada, ";
			$queryst.=" isa_operaciones_items.cant_cotiz				as cant_cotiz, ";
			$queryst.=" isa_operaciones_items.precio_total_cotiz		as precio_total_cotiz, ";
			$queryst.=" isa_operaciones_items.descuento_visible_cotiz	as descuento_visible_cotiz, ";
			$queryst.=" isa_operaciones_items.descuento_invisible_cotiz	as descuento_invisible_cotiz, ";
			$queryst.=" isa_operaciones_items.precio_unitario_real		as precio_unitario_real, ";
			$queryst.=" isa_operaciones_items.cant_real					as cant_real, ";
			$queryst.=" isa_operaciones_items.precio_total_real			as precio_total_real, ";
			$queryst.=" isa_operaciones_items.descuento_visible_real	as descuento_visible_real, ";
			$queryst.=" isa_operaciones_items.descuento_invisible_real	as descuento_invisible_real, ";
			$queryst.=" isa_operaciones_puertos.id_puerto				as id_puerto, ";
			$queryst.=" isa_operaciones_items.id_proveedor				as id_proveedor, ";
			$queryst.=" isa_operaciones_items.linea						as linea, ";
			$queryst.=" isa_operaciones_items.id_oc_tango				as id_oc_tango, ";
			$queryst.=" isa_operaciones_items.id_linea_oc_tango			as id_linea_oc_tango, ";
			$queryst.=" isa_operaciones_items.observaciones				as observaciones,";
			$queryst.=" isa_operaciones_items.id_sucursal				as id_sucursal, ";
			$queryst.=" isa_operaciones_items.descuento_ac				as descuento_ac, ";
			$queryst.=" isa_operaciones_items.precio_bruto_total		as precio_bruto_total, ";
			$queryst.=" isa_sucursales.nombre_sucursal					as nombre_sucursal ";
			$queryst.="FROM isa_items, ";
			$queryst.="		isa_sucursales, ";
			$queryst.="		isa_rubros_items, ";
			$queryst.="		isa_sub_rubros_items, ";
			$queryst.=" 	isa_operaciones_puertos, ";
			$queryst.="		isa_operaciones_items ";
			$queryst.="WHERE isa_items.id_sub_rubro 					= isa_sub_rubros_items.id_sub_rubro ";
			$queryst.="  AND isa_rubros_items.id_rubro 					= isa_sub_rubros_items.id_rubro ";
			##$queryst.="  AND isa_items.id_estado						= 'OK' ";
			$queryst.="  AND isa_items.id_item							= isa_operaciones_items.id_item ";
			$queryst.="  AND isa_items.id_sucursal						= isa_operaciones_items.id_sucursal ";
			$queryst.="  AND isa_items.id_sucursal						= isa_sucursales.id_sucursal ";
			$queryst.="  AND isa_operaciones_items.id_operacion 		= " . $object->getProperty('id_operacion');
			$queryst.="  AND isa_operaciones_items.parada				= " . $parada. " ";
			$queryst.="  AND isa_operaciones_items.id_operacion = isa_operaciones_puertos.id_operacion";
			$queryst.="  AND isa_operaciones_items.parada 		= isa_operaciones_puertos.parada";
			$queryst.="  ORDER BY  parada, orden_impresion";									   
		}

	}
	
	$Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm: consulta --> ' .$queryst . '<br>');  

	my $queryitems		= Std::Query->new($object->{'CONEXION'});
	$queryitems->querymultiple($queryst);
	my $arregloitems	= $queryitems->getfilas();
	my $cantitems   	= $queryitems->getcantfilas();

    my $listado_html	="";
    my $validaciones	="";

    $listado_html .= "<table border=1 cellpadding=1 cellspacing=1 width = \"99%\">\n";

   
	#==== Header de la Columna Desc Item
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_item');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Item');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	

	
	if (($parada ne "") && ($parada ne "RESUMEN"))
	{
	
		#==== Header de la Columna Sucursal
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_sucursal');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Sucursal');
		my $atributos=undef;
		$atributos->{'style'}='text-align:center';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		if ($vista eq "ctacte")
		{
			#==== Header de la Columna Cotizado
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_cotizado');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content','Inicial');
			my $atributos=undef;
			$atributos->{'style'}='text-align:center';
			
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Header de la Columna O.C.
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_oc');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content','Ajustada');
			my $atributos=undef;
			$atributos->{'style'}='text-align:center';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Header de la Columna Facturado
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_facturado');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content','Real');
			my $atributos=undef;
			$atributos->{'style'}='text-align:center';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	
		}
		else
			{
#
			#==== Header de la Columna Precio Total
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_precio_bruto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content','Precio Bruto');
			my $atributos=undef;
			$atributos->{'style'}='text-align:center';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Header de la Columna Precio Total
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_precio_total');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content','Precio Neto');
			my $atributos=undef;
			$atributos->{'style'}='text-align:center';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','Descuento');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content','Desc.');
			my $atributos=undef;
			$atributos->{'style'}='text-align:center';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		}
		#==== Header de la Columna Proveedor
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_proveedor');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Proveedor');
		my $atributos=undef;
		$atributos->{'style'}='text-align:center';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Acciones
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_acciones');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Acciones');
		my $atributos=undef;
		$atributos->{'style'}='text-align:center';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		

	} 
	else 
	{
		## es la solapa Resumen casi con seguridad.
		#==== Header de la Columna Proveedor
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','Cotizado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Inicial');
		my $atributos=undef;
		$atributos->{'style'}='text-align:center';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Proveedor
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_Ajustado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Ajustada');
		my $atributos=undef;
		$atributos->{'style'}='text-align:center';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		## Muestro una columna x el total de facturas x item
		#==== Header de la Columna Proveedor
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_Facturado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Real');
		my $atributos=undef;
		$atributos->{'style'}='text-align:center';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Ajust&Real
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_Diferencia');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Diferencia');
		my $atributos=undef;
		$atributos->{'style'}='text-align:center';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
	}
	
	my %resultados;
	my @sucursales = $object->getSucursalesOpe($object->getProperty('id_operacion'));

	# Construir las condiciones para (id_item, parada)
	my @condiciones;
	if ($cantitems > 0){
		foreach my $item (@$arregloitems) {
			push @condiciones, "(id_item = $item->{'id_item'} AND parada = $item->{'parada'})";
		}
		my $condicion_sql = join(' OR ', @condiciones);

		foreach my $sucursal (@sucursales) {
		my $queryst = "SELECT id_item, parada, total_factura
		FROM dbo.ResumenFactsItemsxOpe" . $sucursal . "(" . $object->getProperty('id_operacion') . ")
		WHERE " . $condicion_sql . ";";


			# Ejecutar la consulta y procesar los resultados
			my $queryitems = Std::Query->new($object->{'CONEXION'});
			$queryitems->querymultiple($queryst);
			my $result_rows = $queryitems->getfilas();
			
			# Mostrar la consulta para depuración
			$Std::Config::debugging_digikol->ShowOnDebug('Query Facturas x item -> ' . $queryst . "<br>");
			
			# Almacenar los resultados en el hash
			foreach my $row (@$result_rows) {
				$resultados{$row->{'id_item'}}{$row->{'parada'}} += $row->{'total_factura'};
			}
		}
	}

    for (my $x_items=0; $x_items<$cantitems; $x_items++)
	 {
		my $id_item_query = $arregloitems->[$x_items]{'id_item'};
		my $parada_query  = $arregloitems->[$x_items]{'parada'};
		my $total_factura_suma = $resultados{$id_item_query}{$parada_query} || 0;
        $listado_html .= "<tr>\n";

		my $content=$arregloitems->[$x_items]{'desc_item'};
		if (($parada eq "") || ($parada eq "RESUMEN"))
		 {
			$content.=" (" .  $arregloitems->[$x_items]{'id_puerto'} . ")";
		 }
			
			
		if (($parada ne "") && ($parada ne "RESUMEN"))
		{
			
			if ($arregloitems->[$x_items]{'observaciones'})
				{
					my $observaciones=$arregloitems->[$x_items]{'observaciones'};
					$observaciones =~ s/<br>/\n/ig;

					### Seteo imagen para el Comentario
					my $tagimgcoment 	= Std::HTMLObject->new();
					$tagimgcoment->setproperty('tipo','img');
					$tagimgcoment->setproperty('name','img_coment' . $x_items);
					$tagimgcoment->setproperty('src',$Std::Theme::botoncomentario);
					$tagimgcoment->setproperty('alt',$observaciones);
					my $atributos=undef;
					$atributos->{'height'}='15';
					$atributos->{'border'}='0';
					$tagimgcoment->setproperty('atributos',$atributos);
					$content.=' ' . $tagimgcoment->gethtml();
				}
		}		

		#==== Detalle de la Columna item
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','item_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		if (($parada ne "") && ($parada ne "RESUMEN"))
		{
			#==== Detalle de la Columna Sucursal
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','sucursal_' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
			$tag->setproperty('content',$arregloitems->[$x_items]{'nombre_sucursal'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		}
		#Inicializo Objeto Orden de Compra
		my $obj_oc				='';
		my $importe_linea_oc	= 0;
		my $importe_facturas 	= 0;
		my $importe_pagado		= 0;
		my $importe_ncs	    	= 0;
		
		
		if (($parada ne "") && ($parada ne "RESUMEN"))
		{
		
			if (($arregloitems->[$x_items]{'id_oc_tango'} ) && ($arregloitems->[$x_items]{'id_linea_oc_tango'}))
				{
					$Std::Config::debugging_digikol->ShowOnDebug('ID OC TANGO: ' .$arregloitems->[$x_items]{'id_oc_tango'} . '<br>');
					$obj_oc				= Tango::OC->new( $object->{'CONEXION'}, $arregloitems->[$x_items]{'id_sucursal'}, $arregloitems->[$x_items]{'id_oc_tango'} );
					$obj_oc->setProperty('id_sucursal', $arregloitems->[$x_items]{'id_sucursal'});
					$importe_linea_oc	= $obj_oc->GetImporteLineaOC($arregloitems->[$x_items]{'id_linea_oc_tango'});
					$importe_facturas	= $obj_oc->GetImporteFacturasLineaOC($arregloitems->[$x_items]{'id_linea_oc_tango'});
					
						
				}

			$tot_cotizado   += $arregloitems->[$x_items]{'precio_total_cotiz'};
			$tot_ajustado   += $arregloitems->[$x_items]{'precio_total_real'};
			$tot_bruto		+= $arregloitems->[$x_items]{'precio_bruto_total'};
			if ( $arregloitems->[$x_items]{'precio_bruto_total'})
			{
				$tot_desc_ac	+= $arregloitems->[$x_items]{'precio_bruto_total'} -  $arregloitems->[$x_items]{'precio_total_real'} ;
			}	
			$tot_oc		    += $importe_linea_oc;
			$tot_facturado  += $importe_facturas;
			#$tot_ncs 		+= $importe_ncs;
		
			if ($vista eq "ctacte")
				{
					
					
					#==== Detalle de la Columna Precio Bruto total
					my $content="";
					my $numero = Std::Numero->new($arregloitems->[$x_items]{'precio_total_cotiz'});
					$content=$numero->FormatoNumero('MONEDA');
					my $trace;
					
					my $datos_trace = $object->getTrace($object->getProperty('id_operacion'), $arregloitems->[$x_items]{'id_item'},$parada );
					
					if ($datos_trace->{'id'}){
						my $tagimghelp	= Std::HTMLObject->new();	
						$tagimghelp->setproperty('tipo','img');
						$tagimghelp->setproperty('name','img_help_facs');
						$tagimghelp->setproperty('alt','Ver cálculo');
						my $atributos=undef;
						$atributos->{'height'}='16';
						$atributos->{'border'}='0';
						$tagimghelp->setproperty('src',$Std::Theme::botonhelp);
						$tagimghelp->setproperty('atributos',$atributos);
						
						my $linktag = Std::HTMLObject->new();	
						$linktag->setproperty('tipo', 'link');
						$linktag->setproperty('name', 'linkfacs');
						my $linkprograma = $Ope::Config::cgicotizar . "?action=verTrace&tipo=popup&id_sucursal=" .$arregloitems->[$x_items]{'id_sucursal'} .
																		"&id=" .$object->getProperty('id_operacion') .
																		"&id_item=" . $arregloitems->[$x_items]{'id_item'} . 
																		"&parada=" . $parada . "&importe=".$content."";
						$linktag->setproperty('href', "javascript:abroventana('" . $linkprograma . "');");
						$linktag->setproperty('content',$tagimghelp->gethtml());
						my $atributos=undef;
						$linktag->setproperty('atributos',$atributos);
						
						$trace = $linktag->gethtml();
					}else{
						$trace = '';
					}
					#==== Detalle de la Columna Cotizado
					# my $content="";
					# my $numero = Std::Numero->new($arregloitems->[$x_items]{'precio_total_cotiz'});
					# $content=$numero->FormatoNumero('MONEDA');

					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','precio_total' . $x_items);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content',$content . ' ' . $trace);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();


					#==== Detalle de la Columna O.C.

					### Seteo imagen para el boton de Ayuda de OC
					my $tagimghelp	= Std::HTMLObject->new();	
					$tagimghelp->setproperty('tipo','img');
					$tagimghelp->setproperty('name','img_help_oc' . $x_items);
					$tagimghelp->setproperty('alt','Ver más información de la Orden de Compra');
					my $atributos=undef;
					$atributos->{'height'}='16';
					$atributos->{'border'}='0';
					$tagimghelp->setproperty('src',$Std::Theme::botonhelp);
					$tagimghelp->setproperty('atributos',$atributos);
		
					my $linktag = Std::HTMLObject->new();	
					$linktag->setproperty('tipo', 'link');
					$linktag->setproperty('name', 'linkinfooc' . $x_items);
					$linktag->setproperty('href', "javascript:abroventana('" . $Ope::Config::cgiliscomprobantes . 
																			"?action=view&tipo=popup&id_sucursal=" . 
																			$arregloitems->[$x_items]{'id_sucursal'} . 
																			"&tipocomp=OC&nro=" . 
																			$arregloitems->[$x_items]{'id_oc_tango'} . 
																			"&linea=" . $arregloitems->[$x_items]{'id_linea_oc_tango'} . "');");
					$linktag->setproperty('content',$tagimghelp->gethtml());
					my $atributos=undef;
					$linktag->setproperty('atributos',$atributos);

					my $content="";
					my $numero = Std::Numero->new($importe_linea_oc);
					$content=$numero->FormatoNumero('MONEDA') . " " . $linktag->gethtml();

					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','precio_total_oc' . $x_items);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content',$content);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();

					#==== Detalle de la Columna Facturado

					### Seteo imagen para el boton de Ayuda de OC
					my $tagimghelp	= Std::HTMLObject->new();	
					$tagimghelp->setproperty('tipo','img');
					$tagimghelp->setproperty('name','img_help_fact' . $x_items);
					$tagimghelp->setproperty('alt','Ver más información de las Facturas');
					my $atributos=undef;
					$atributos->{'height'}='16';
					$atributos->{'border'}='0';
					$tagimghelp->setproperty('src',$Std::Theme::botonhelp);
					$tagimghelp->setproperty('atributos',$atributos);
		
					my $linktag = Std::HTMLObject->new();	
					$linktag->setproperty('tipo', 'link');
					$linktag->setproperty('name', 'linkinfooc' . $x_items);
					$linktag->setproperty('href', "javascript:abroventana('" . $Ope::Config::cgiliscomprobantes .
																	"?action=viewlinea&tipo=popup&id_sucursal=" . 
																	$arregloitems->[$x_items]{'id_sucursal'} . "
																	&tipocomp=OC&nro=" . $arregloitems->[$x_items]{'id_oc_tango'} .
																	"&linea=" . $arregloitems->[$x_items]{'id_linea_oc_tango'} . "');");
					$linktag->setproperty('content',$tagimghelp->gethtml());
					my $atributos=undef;
					$linktag->setproperty('atributos',$atributos);

					my $content="";
					my $numero = Std::Numero->new($importe_facturas);
					$content=$numero->FormatoNumero('MONEDA') . " " . $linktag->gethtml();

					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','precio_total' . $x_items);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content',$content);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();

					
		
				}
			else
				{


					#==== Detalle de la Columna Precio Bruto total
					my $content="";
					my $numero = Std::Numero->new($arregloitems->[$x_items]{'precio_bruto_total'});
					$content=$numero->FormatoNumero('MONEDA');

					my $trace;
					
					my $datos_trace = $object->getTrace($object->getProperty('id_operacion'), $arregloitems->[$x_items]{'id_item'},$parada);
					
					if ($datos_trace->{'id'}){
						my $tagimghelp	= Std::HTMLObject->new();	
						$tagimghelp->setproperty('tipo','img');
						$tagimghelp->setproperty('name','img_help_facs');
						$tagimghelp->setproperty('alt','Ver cálculo');
						my $atributos=undef;
						$atributos->{'height'}='16';
						$atributos->{'border'}='0';
						$tagimghelp->setproperty('src',$Std::Theme::botonhelp);
						$tagimghelp->setproperty('atributos',$atributos);
						
						my $linktag = Std::HTMLObject->new();	
						$linktag->setproperty('tipo', 'link');
						$linktag->setproperty('name', 'linkfacs');
						my $linkprograma = $Ope::Config::cgicotizar . "?action=verTrace&tipo=popup&id_sucursal=" . $arregloitems->[$x_items]{'id_sucursal'} . 
																				"&id=" .$object->getProperty('id_operacion') .
																				"&id_item=" . $arregloitems->[$x_items]{'id_item'} . 
																				"&parada=" . $parada . "&importe=".$content."";
						$linktag->setproperty('href', "javascript:abroventana('" . $linkprograma . "');");
						$linktag->setproperty('content',$tagimghelp->gethtml());
						my $atributos=undef;
						$linktag->setproperty('atributos',$atributos);
						
						$trace = $linktag->gethtml();
					}else{
						$trace = '';
					}
					
								   
					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','precio_bruto_total_' . $x_items);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content',$content . ' ' . $trace);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Precio Total
					my $content="";
					my $numero = Std::Numero->new($arregloitems->[$x_items]{'precio_total_real'});
					$content=$numero->FormatoNumero('MONEDA');
									
					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','precio_total' . $x_items);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content',$content);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					my $content="";
					my $dif = 0;
					if ( $arregloitems->[$x_items]{'precio_bruto_total'} )
						{ $dif = $arregloitems->[$x_items]{'precio_bruto_total'} - $arregloitems->[$x_items]{'precio_total_real'};}
						
					my $numero = Std::Numero->new($dif);
					
					$content=$numero->FormatoNumero('MONEDA');
					###$Std::Config::debugging_digikol->ShowOnDebug('Monto: ' . $arregloitems->[$x_items]{'precio_total_real'} . '<br>');  

					
					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','descuento_ac' . $x_items);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content',$content);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();

			
				}
		
			#==== Detalle de la Columna Proveedor
			my $content="";
			if ($action eq "view")
				{
				  ###$Std::Config::debugging_digikol->ShowOnDebug('Proveedor: ' . 
				 ###$arregloitems->[$x_items]{'id_proveedor'} . '<br>');  
				  my $proveedor_aux	= Ope::Prestador->new($object->{'CONEXION'},
											$arregloitems->[$x_items]{'id_sucursal'}, 
											$arregloitems->[$x_items]{'id_proveedor'});
				  $content=$proveedor_aux->getProperty('descripcion');
				}
			else
				{
					my $proveedor_aux	= Ope::Prestador->new($object->{'CONEXION'});
					my $v_combo_proveedores	= $proveedor_aux->GetComboPrestadores(
													$arregloitems->[$x_items]{'id_sucursal'}, 
													$arregloitems->[$x_items]{'id_puerto'},
													$arregloitems->[$x_items]{'id_item'},
													$arregloitems->[$x_items]{'id_proveedor'});
					$content=$v_combo_proveedores->gethtml();
				}

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','prov_' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChico);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna Acciones
			my $permite_delete="S";
			###$Std::Config::debugging_digikol->ShowOnDebug('ID OC TANGO : x' . $arregloitems->[$x_items]{'id_oc_tango'} . 'x<br>');  
			##$Std::Config::debugging_digikol->ShowOnDebug('CANT COTIZ : x' . $arregloitems->[$x_items]{'cant_cotiz'} . 'x<br>');  
			if ($arregloitems->[$x_items]{'id_oc_tango'} || ($arregloitems->[$x_items]{'cant_cotiz'} ne 0.00))
				{
					$permite_delete="N";			
				}
			my $permite_ajustes="S";
			# Permito poder modificar los items con facturas para agregar más valor a la orden de compra no para sacar.
			#		if ($importe_facturas != 0)
			#			{
			#				$permite_ajustes="N";			
			#			}

			###$Std::Config::debugging_digikol->ShowOnDebug('Permite Delte: ' . $permite_delete . " --- " . $arregloitems->[$x_items]{'id_oc_tango'} . ' - ' . $arregloitems->[$x_items]{'cant_cotiz'}  . '<br>');
				
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','acciones_' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$object->getBotoneraItem(	$arregloitems->[$x_items]{'id_sucursal'}, 
																	$arregloitems->[$x_items]{'parada'}, 
																	$arregloitems->[$x_items]{'linea'},
																	$permite_delete,$permite_ajustes));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		} else {

			## Resumen
			
			#==== Detalle de la Columna Cotizado
			my $content="";
			my $numero = Std::Numero->new($arregloitems->[$x_items]{'total_cotiz'});
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','precio_total' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Real
			my $content="";
			my $numero = Std::Numero->new($arregloitems->[$x_items]{'total_real'});
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','precio_real' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			# Formatear la suma de todos los total_factura

			my  $estiloComp = $Std::Theme::EstiloCeldaNumero;

			my $numero = Std::Numero->new($total_factura_suma);
			my $content = $numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','facts_provee' . $x_items);
			$tag->setproperty('clasecss', $estiloComp);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			if ( $arregloitems->[$x_items]{'total_real'} > $total_factura_suma)
			{
				## EN ROJO
				 $estiloComp = $Std::Theme::EstiloCeldaNumeroRojo1;
			}
			#==== Detalle de la Columna Diferencia
			my $content="";
			my $dif_ar = $arregloitems->[$x_items]{'total_real'} - $total_factura_suma;
			$importe_dif = $importe_dif + $dif_ar;
			my $numero = Std::Numero->new($dif_ar);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','dif_aju_real' . $x_items);
			$tag->setproperty('clasecss', $estiloComp);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			$tot_cotizado   += $arregloitems->[$x_items]{'total_cotiz'};
			$tot_real  		+= $arregloitems->[$x_items]{'total_real'};
			$tot_facts  	+= $total_factura_suma;



		}
	   $listado_html .= "</tr>\n";
	 }

   #==== Imprimo Fila Final
   if ($cantitems == 0)
   	{
		#==== Operación sin ítems
	   $listado_html .= "<tr>\n";

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','no_hay_items');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Esta Operación aún no tiene items.');
		my $atributos=undef;
		if ($vista eq "ctacte")
			{$atributos->{'colspan'}='10';}
		else
			{$atributos->{'colspan'}='7';}
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
   	}
   else
	{
        $listado_html .= "<tr>\n";

		#====  Pie de la Columna Rubro
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_totales');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','Totales');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

			
		
		
		if (($parada ne "") && ($parada ne "RESUMEN"))
		{

			#====  Pie de la Columna Sucursal
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_sucursal');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		
			if ($vista eq "ctacte")
			{
				#====  Pie de la Columna Cotizado
				my $content="";
				my $numero = Std::Numero->new($tot_cotizado);
				$content=$numero->FormatoNumero('MONEDA');

				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fin_precio_total');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

		
				#====  Pie de la Columna O.C.
				my $content="";
				my $numero = Std::Numero->new($tot_oc);
				$content=$numero->FormatoNumero('MONEDA');

				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fin_precio_total_oc');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#====  Pie de la Columna Facturado
				my $content="";
				my $numero = Std::Numero->new($tot_facturado);
				$content=$numero->FormatoNumero('MONEDA');

				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fin_facturado');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

		

			}
			else
			{
#			

				#====  Pie de la Columna Precio Total
				my $content="";
				my $numero = Std::Numero->new($tot_bruto);
				$content=$numero->FormatoNumero('MONEDA');

				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fin_precio_bruto_total');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				
				#====  Pie de la Columna Precio Total
				my $content="";
				my $numero = Std::Numero->new($tot_cotizado);
				$content=$numero->FormatoNumero('MONEDA');

				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fin_precio_total');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#====  Pie de la Columna Descuento comercial
				my $content="";
				my $numero = Std::Numero->new($tot_desc_ac);
				$content=$numero->FormatoNumero('MONEDA');
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fin_descuento_ac');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				
			}
		
			#==== Pie de la Columna Proveedor
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_prov');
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
		}
		else 
		{
			#====  Pie de la Columna Cotizado
			my $content="";
			my $numero = Std::Numero->new($tot_cotizado);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_precio_total');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		
			#====  Pie de la Columna O.C.
			my $content="";
			my $numero = Std::Numero->new($tot_real);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_precio_total_real');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#====  Pie de la Columna O.C.
			my $content="";
			my $numero = Std::Numero->new($tot_facts);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_precio_total_facturado');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#====  Pie de la Columna Diferencia
			my $content="";
			my $numero = Std::Numero->new($importe_dif);
			$content=$numero->FormatoNumero('MONEDA');
			
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_dif');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		}
		
	   $listado_html .= "</tr>\n";
	}

   $listado_html .= "</table>\n";

   return $listado_html, $validaciones;
}

sub getImporteAdelProveeOperacion(){
    
    my $object  = shift;
    
    my $queryst="";

	$Std::Config::debugging_digikol->ShowOnDebug('operacion pos: (' . $object->getProperty('nro_ext_operacion')  . ')<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('cpa_int pos: (' . $Tango::Config::comprobante_cpa_int_pos . ')<br>');

    ### Saco el cruce con la tabla de items para traer todos los prcs-pros existentes.
    # $queryst.="SELECT ";
	# $queryst.=" sum(cpa.UNIDADES) as positivo ";
	# $queryst.=" FROM ";
	# $queryst.="  isa_proveedores_tango p , ";
	# $queryst.="  isa_comprobantes_cpa_tango cpa ";
	# $queryst.=" WHERE  1 = 1  " ;
	# $queryst.="   AND  p.COD_PROVEE	     = cpa.COD_PROVEE ";
	# $queryst.="   AND cpa.COD_SECTOR	 = '" . $object->getProperty('nro_ext_operacion') . "'";
	# $queryst.="   AND cpa.T_COMP         = '" . $Tango::Config::comprobante_cpa_int_pos . "' " ;
	# $queryst.="  GROUP BY cpa.COD_SECTOR ";
	# $Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . '<br>');
	# my $queryadelpos		= Std::Query->new($object->{'CONEXION'});
	# my $unidades_rec = $queryadelpos->queryrecord($queryst);
	# my $importeadelpos	=  $unidades_rec->{'positivo'};
	
	# $Std::Config::debugging_digikol->ShowOnDebug('Importe pos: ' . $importeadelpos . '<br>');
	
	# $queryst ="SELECT ";
	# $queryst.=" sum(cpa.UNIDADES) as negativo ";
	# $queryst.=" FROM ";
	# $queryst.="  isa_proveedores_tango p , ";
	# $queryst.="  isa_comprobantes_cpa_tango cpa ";
	# $queryst.=" WHERE  1 = 1 ";
	# $queryst.="   AND  p.COD_PROVEE	     = cpa.COD_PROVEE ";
	# $queryst.="   AND cpa.COD_SECTOR	 = '" . $object->getProperty('nro_ext_operacion') . "'";
	# $queryst.="   AND cpa.T_COMP         = '" . $Tango::Config::comprobante_cpa_int_neg . "' " ;
	# $queryst.="  GROUP BY cpa.COD_SECTOR ";
	
	$queryst.="SELECT ";
	$queryst.=" sum(iap.importe) as positivo ";
	$queryst.=" FROM ";
	$queryst.="  isa_adelantos_proveedor iap ";
	$queryst.=" WHERE  1 = 1 ";
	$queryst.="   AND iap.COD_CLASIF	 = '" . $object->getProperty('nro_ext_operacion') . "'";
	$queryst.="   AND iap.T_COMP         = '" . $Tango::Config::comprobante_cpa_int_pos . "' " ;
	$queryst.="  GROUP BY iap.COD_CLASIF ";
	$Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . '<br>');
	my $queryadelpos		= Std::Query->new($object->{'CONEXION'});
	my $unidades_rec = $queryadelpos->queryrecord($queryst);
	my $importeadelpos	=  $unidades_rec->{'positivo'};
	
	$Std::Config::debugging_digikol->ShowOnDebug('Importe pos: ' . $importeadelpos . '<br>');
	
	$queryst ="SELECT ";
	$queryst.=" sum(iap.importe) as negativo ";
	$queryst.=" FROM ";
	$queryst.="  isa_adelantos_proveedor iap ";
	$queryst.=" WHERE  1 = 1 ";
	$queryst.="   AND iap.COD_CLASIF	 = '" . $object->getProperty('nro_ext_operacion') . "'";
	$queryst.="   AND iap.T_COMP         = '" . $Tango::Config::comprobante_cpa_int_neg . "' " ;
	$queryst.="  GROUP BY iap.COD_CLASIF ";
	
    $Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . '<br>');
	my $queryadelneg		= Std::Query->new($object->{'CONEXION'});
	my $unidadesneg_rec     =$queryadelneg->queryrecord($queryst);
	my $importeadelneg	    =  $unidadesneg_rec->{'negativo'};
#	
	$Std::Config::debugging_digikol->ShowOnDebug('Importe neg: ' . $importeadelneg . '<br>');
	return $importeadelpos - $importeadelneg;

    
}    

sub getTotalImportesOperacion(){
    my $object         = shift;
    
    
    my $queryst = "";
    
    $queryst.="SELECT ";
	$queryst.=" sum (isa_operaciones_items.precio_total_cotiz)- sum (isa_operaciones_items.descuento_visible_cotiz) as total_cotiz, ";
	$queryst.=" sum (isa_operaciones_items.precio_total_real) - sum (isa_operaciones_items.descuento_visible_real)   as total_real ";
	$queryst.=" FROM isa_items, ";
	$queryst.="		isa_operaciones_items ";
	$queryst.="  WHERE 1 = 1 ";
	##$queryst.="  AND isa_items.id_estado						= 'OK' ";
	$queryst.="  AND isa_items.id_item							= isa_operaciones_items.id_item ";
	$queryst.="  AND isa_operaciones_items.id_sucursal			= isa_items.id_sucursal ";
	$queryst.="  AND isa_operaciones_items.id_operacion 		= " . $object->getProperty('id_operacion');
	$queryst.=" GROUP BY isa_operaciones_items.id_operacion ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Query Total Importes Operacion: ' . $queryst . '<br>');
	my $query = Std::Query->new( $object->{'CONEXION'} );
    my $totales_rec  = $query->queryrecord($queryst);
    
    return $totales_rec;
}    

sub getFechaPartida(){
    
    my $object      = shift;
    
    my $fechaaux = Std::Fecha->new();
    my $queryst = "";
    
    $queryst.=" SELECT ";
	$queryst.=$fechaaux->getSqlServerSelect('max(fecha_salida_real)', 'fecha_partida') ;
	$queryst.=" FROM isa_operaciones_puertos ";
	$queryst.=" WHERE isa_operaciones_puertos.id_operacion = " . $object->getProperty('id_operacion');
	
	$Std::Config::debugging_digikol->ShowOnDebug('Query Fecha Partida: ' . $queryst . '<br>');
	my $query = Std::Query->new( $object->{'CONEXION'} );
    my $partida_rec  = $query->queryrecord($queryst);
    my $fecha_partida = $partida_rec->{'fecha_partida'};
    
    return $fecha_partida;
}    

sub getTrace(){
    
    my $object       = shift;
    my $id_operacion = shift;
    my $id_item      = shift;
	my $parada	     = shift;						
    
    my $fechaaux = Std::Fecha->new();
    my $queryst = "";
    
    $queryst.=" SELECT id, trace, ".$fechaaux->getSqlServerSelect('fecha_cotizacion', 'fecha_cotizacion') . "  ";
	$queryst.=" FROM isa_operaciones_cotizacion_log ";
	$queryst.=" WHERE id_item = '".$id_item."' and id_operacion = '". $id_operacion."' and parada = '".$parada.
			"' order by id desc  "; 
	
	$Std::Config::debugging_digikol->ShowOnDebug('Query get trace: ' . $queryst . '<br>');
	my $query = Std::Query->new( $object->{'CONEXION'} );
    my $trace_rec  = $query->queryrecord($queryst);
    
    return $trace_rec;
}
sub getTablaAdelantosProvee(){
    my $object			= shift;
	my $action			= shift;
	my $parada			= shift;
	my $vista			= shift;

    my $listado_html	="";
    my $queryst="";
    
    if ($vista ne "ctacte" || ($parada ne "") && ($parada ne "RESUMEN"))
		{return $listado_html;}
	
	$queryst.=" SELECT * ";
	$queryst.=" FROM isa_adelantos_proveedor";
	$queryst.=" WHERE 1=1 " ;
	$queryst.="   AND COD_CLASIF	 = '" . $object->getProperty('nro_ext_operacion') . "'";
	$queryst.=" ORDER BY id_sucursal, COD_PROVEE ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('EN OPERACION.PM --> getTablaAdelantosProvee: ' . $queryst . '<br>');
	my $queryadelprovee		= Std::Query->new($object->{'CONEXION'});
	$queryadelprovee->querymultiple($queryst);
	my $arregloadelprovee	= $queryadelprovee->getfilas();
	my $cantadelprovee   	= $queryadelprovee->getcantfilas();

    #==== Acumulo Totalizadores
		
    my $tot_importe		= 0;
    my $tot_proveedores = 0;
	my $tot_sucursales 	= 0;

    $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width =  \"95%\">\n";

    #==== Titulo de Tabla de Adelanto a proveedores
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_adelprovee');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Adelantos a Proveedores');
	my $atributos=undef;
    $atributos->{'colspan'}='5';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

    my $suc_ant	= "";
	my $desc_sucursal = "";
    my $proveant = "";
    my $desc_provee = "";
	
	for (my $x_compcpa=0; $x_compcpa<$cantadelprovee; $x_compcpa++)
	 { 
	    

			if ( $arregloadelprovee->[$x_compcpa]{'COD_PROVEE'} ne $proveant and $proveant ne "")
			{
					$listado_html .= "<tr>\n";	

					# Imprimo los subtotales
					#==== Pie de la Columna Comprobante
					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','finprovee_comprobante');
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
					$tag->setproperty('content','Total por proveedor');
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
							
					#==== Pie de la Columna Nro.
					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','finprovee_nro_comp');
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
					$tag->setproperty('content','');
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Pie de la Columna cotizacion
					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','finprovee_cotizacion');
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
					$tag->setproperty('content','');
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
						 
					#==== Detalle de la Columna Importe
					my $content="";
					my $numero = Std::Numero->new($tot_importe);
					$content=$numero->FormatoNumero('MONEDA');
							
					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','finprovee_importe_cpa');
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
					$tag->setproperty('content',$content);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Header de la Columna Acciones
					### Agregado MMQ - 20032014
					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','finacciones');
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
					$tag->setproperty('content','');
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
											
					$listado_html .= "</tr>\n";	       
					$tot_importe = 0; 
							
			}    

			if (  $arregloadelprovee->[$x_compcpa]{'id_sucursal'} ne $suc_ant  and $suc_ant ne "" ) 
			{
					$listado_html .= "<tr>\n";	
			        # Imprimo los subtotales
		            #==== Pie de la Columna Comprobante
            		my $tag = Std::HTMLObject->new();
            		$tag->setproperty('tipo','celda');
            		$tag->setproperty('name','finprovee_sucursal');
            		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
            		$tag->setproperty('content','Total por Sucursal');
            		my $atributos=undef;
            		$tag->setproperty('atributos',$atributos);
            		$listado_html.=$tag->gethtml();
            
                    #==== Pie de la Columna Nro.
            		my $tag = Std::HTMLObject->new();
            		$tag->setproperty('tipo','celda');
            		$tag->setproperty('name','finsuc_nro_comp');
            		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
            		$tag->setproperty('content','');
            		my $atributos=undef;
            		$tag->setproperty('atributos',$atributos);
            		$listado_html.=$tag->gethtml();
            
                    #==== Pie de la Columna cotizacion
            		my $tag = Std::HTMLObject->new();
            		$tag->setproperty('tipo','celda');
            		$tag->setproperty('name','finsuc_cotizacion');
            		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
            		$tag->setproperty('content','');
            		my $atributos=undef;
            		$tag->setproperty('atributos',$atributos);
            		$listado_html.=$tag->gethtml();
         
            		#==== Detalle de la Columna Importe
            		my $content="";
            		my $numero = Std::Numero->new($tot_importe);
            		$content=$numero->FormatoNumero('MONEDA');
            
            		my $tag = Std::HTMLObject->new();
            		$tag->setproperty('tipo','celda');
            		$tag->setproperty('name','finsuc_importe_cpa');
            		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
            		$tag->setproperty('content',$content);
            		my $atributos=undef;
            		$tag->setproperty('atributos',$atributos);
            		$listado_html.=$tag->gethtml();
					
					#==== Header de la Columna Acciones
					### Agregado MMQ - 20032014
					my $tag = Std::HTMLObject->new();
            		$tag->setproperty('tipo','celda');
            		$tag->setproperty('name','finacciones_sucursal');
            		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
            		$tag->setproperty('content','');
            		my $atributos=undef;
            		$tag->setproperty('atributos',$atributos);
            		$listado_html.=$tag->gethtml();
							
            	   $listado_html 	.= "</tr>\n";	       
            	   $tot_proveedores = 0; 
				   $tot_importe 	= 0; 
			        
			} 
				
			if  ( $arregloadelprovee->[$x_compcpa]{'id_sucursal'} ne $suc_ant ) 
			{
				$suc_ant = $arregloadelprovee->[$x_compcpa]{'id_sucursal'};				
				my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $arregloadelprovee->[$x_compcpa]{'id_sucursal'});
				$desc_sucursal  = $sucursal_aux->getProperty('nombre_sucursal');
				
				$listado_html .= "<tr>\n";	
  		    
				#==== Header de la Columna Proveedor
            	my $tag = Std::HTMLObject->new();
            	$tag->setproperty('tipo','celda');
            	$tag->setproperty('name','tit_Sucursal_cpa');
            	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
            	$tag->setproperty('content','Sucursal: ');
            	my $atributos=undef;
            	$tag->setproperty('atributos',$atributos);
            	$listado_html.=$tag->gethtml();
        
                #==== Detalle de la Columna Provee
        		my $tag = Std::HTMLObject->new();
		        $tag->setproperty('tipo','celda');
		        $tag->setproperty('name','Sucursal_cpa_' . $x_compcpa);
		        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		        $tag->setproperty('content',$desc_sucursal);
		        my $atributos=undef;
		        $atributos->{'colspan'}='4';
		        $tag->setproperty('atributos',$atributos);
		        $listado_html.=$tag->gethtml();
    	
            	$listado_html .= "</tr>\n";
			}			
			
			if ($arregloadelprovee->[$x_compcpa]{'COD_PROVEE'} ne $proveant)
					{
					
					$proveant    = $arregloadelprovee->[$x_compcpa]{'COD_PROVEE'};
					$desc_provee  = $arregloadelprovee->[$x_compcpa]{'desc_proveedor'};

					$listado_html .= "<tr>\n";	
            	
					#==== Header de la Columna Proveedor
					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','tit_proveedor_cpa');
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
					$tag->setproperty('content','Proveedor: ');
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
			
					#==== Detalle de la Columna Provee
					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','proveecpa_' . $x_compcpa);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
					$tag->setproperty('content',$desc_provee);
					my $atributos=undef;
					$atributos->{'colspan'}='4';
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
			
					$listado_html .= "</tr>\n";

					$listado_html .= "<tr>\n";	
					#==== Header de la Columna comprobante
					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','tit_comprobante');
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
					$tag->setproperty('content','Comprobante');
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
				
					#==== Header de la Columna Nro de comprobante
					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','tit_comp_cpa');
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
					$tag->setproperty('content','Número');
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Header de la Columna Cotizacion
					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','tit_cotizacion_cpa');
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
					$tag->setproperty('content','Cotización');
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
				
					#==== Header de la Columna Importe
					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','tit_importe_cpa');
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
					$tag->setproperty('content','Importe');
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Header de la Columna Acciones
					### Agregado MMQ - 20032014
					my $tag = Std::HTMLObject->new();
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','tit_acciones');
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
					$tag->setproperty('content','Acciones');
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					$listado_html .= "</tr>\n";
				}	
 	
				#==== Acumulo Totalizadores
				if ( $arregloadelprovee->[$x_compcpa]{'T_COMP'} eq 'PRC' ){
					$tot_importe 	 -= $arregloadelprovee->[$x_compcpa]{'importe'};
					$tot_proveedores -= $arregloadelprovee->[$x_compcpa]{'importe'};
					$tot_sucursales  -= $arregloadelprovee->[$x_compcpa]{'importe'};
		    
				}else{    
					$tot_importe 	 += $arregloadelprovee->[$x_compcpa]{'importe'};
					$tot_proveedores += $arregloadelprovee->[$x_compcpa]{'importe'};
					$tot_sucursales  += $arregloadelprovee->[$x_compcpa]{'importe'};
				}    
				$Std::Config::debugging_digikol->ShowOnDebug('tot_importe: ' . $tot_importe . '<br>');
				$Std::Config::debugging_digikol->ShowOnDebug('tot_proveedores: ' . $tot_proveedores . '<br>');
				$Std::Config::debugging_digikol->ShowOnDebug('tot_sucursales: ' . $tot_sucursales . '<br>');
		 
				$listado_html .= "<tr>\n";	
				#==== Detalle de la Columna Comprobante
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','tipoprovecpa_' . $x_compcpa);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arregloadelprovee->[$x_compcpa]{'T_COMP'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Nro Comprobante
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','nrocompprovecpa_' . $x_compcpa);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$arregloadelprovee->[$x_compcpa]{'N_COMP'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Cotizacion
				my $content="";
				my $numero = Std::Numero->new($arregloadelprovee->[$x_compcpa]{'cotizacion'});
				$content=$numero->FormatoNumero('MONEDA',3);

				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cotizacion_cpa' . $x_compcpa);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Importe
				my $content="";
				my $numero = Std::Numero->new($arregloadelprovee->[$x_compcpa]{'importe'});
				$content=$numero->FormatoNumero('MONEDA');

				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','unidades_cpa' . $x_compcpa);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				$listado_html.= "<td> \n";
				
				#==== Detalle de la columna Acciones
				$listado_html.=" <table width=\"50\" border=\"0\" cellspacing=\"0\" 
									cellpadding=\"0\" align=\"center\">\n";
				$listado_html.= "	<tr>\n";
				### Seteo imagen para el boton Ver o Consultar
				my $tagimgview	= Std::HTMLObject->new();
				$tagimgview->setproperty('tipo','img');
				$tagimgview->setproperty('name','img_view');
				$tagimgview->setproperty('alt','Ver Imagen');
				
				### Seteo imagen para el boton Ver Inhabilitado
				my $tagimgviewinhab 	= Std::HTMLObject->new();
				$tagimgviewinhab->setproperty('tipo','img');
				$tagimgviewinhab->setproperty('name','img_view');
				$tagimgviewinhab->setproperty('alt','No hay imagen cargada');
				
				$atributos->{'height'}='25';
				$atributos->{'border'}='0';

				$tagimgview->setproperty('src',		$Std::Theme::botonfacturaasociadaOC);
				$tagimgviewinhab->setproperty('src',$Std::Theme::botonfacturaasociadaOCinhab);
				$tagimgview->setproperty('atributos',$atributos);
				$tagimgviewinhab->setproperty('atributos',$atributos);
				
				my $linktag = Std::HTMLObject->new();
				$linktag->setproperty('tipo', 'link');
				$linktag->setproperty('name', 'linkview');
				my $archivo = "";
				my $link_href;
				my $path;
				if ( $object->getProperty('id_sucursal') eq 1  || $object->getProperty('id_sucursal') eq 7 )
				{
					my $new_path = Ope::Documento->getImgRouteView($arregloadelprovee->[$x_compcpa]{'imagen'});
					$archivo = $new_path ;
				}elsif 	( $object->getProperty('id_sucursal') eq 2)
				{
					$link_href = $Ope::Config::dirimagenes_uk . "/" . $arregloadelprovee->[$x_compcpa]{'imagen'} . "." . $Ope::Config::ext_img;
					if (-e $link_href) {
						$path = $link_href;
					} else {
						$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_uk . '/' .  $arregloadelprovee->[$x_compcpa]{'imagen'} . "." . $Ope::Config::ext_img;
					}
					$archivo = $path;
				}elsif 	( $object->getProperty('id_sucursal') eq 3)
				{
					$link_href = $Ope::Config::dirimagenes_uy . "/" . $arregloadelprovee->[$x_compcpa]{'imagen'} . "." . $Ope::Config::ext_img;
					if (-e $link_href) {
						$path = $link_href;
					} else {
						$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_uy . '/' .  $arregloadelprovee->[$x_compcpa]{'imagen'} . "." . $Ope::Config::ext_img;
					}
					$archivo = $path;
				}
				##my $archivo = $Ope::Config::dirimagenes . "/" . $arregloadelprovee->[$x_compcpa]{'imagen'} . "." . $Ope::Config::ext_img;
				my $activo = 1;
				$linktag->setproperty('href',  $archivo ) ;
				#$linktag->setproperty('href', $Ope::Config::cgiviewimagenes . "?action=view&id=" . $id_imagen);
				$linktag->setproperty('content',$tagimgview->gethtml());
				my $atributos=undef;
				$atributos->{'target'}='_blank';
				$linktag->setproperty('atributos',$atributos);
				
				##unless (-e $archivo) {
				##	$activo = 0
				##}	 

				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','view');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				if  ( $arregloadelprovee->[$x_compcpa]{'imagen'} && $activo)
					{$tag->setproperty('content',$linktag->gethtml());}
				else
					{$tag->setproperty('content',$tagimgviewinhab->gethtml());}
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				### Seteo imagen para el boton para reversar el comprobante
				my $tagimgrev	= Std::HTMLObject->new();
				$tagimgrev->setproperty('tipo','img');
				$tagimgrev->setproperty('name','img_reverso');
				$tagimgrev->setproperty('alt','Reversar Comprobante');
				
				### Seteo imagen para el boton Reversar Inhabilitado
				my $tagimgrevinhab 	= Std::HTMLObject->new();
				$tagimgrevinhab->setproperty('tipo','img');
				$tagimgrevinhab->setproperty('name','img_reverso');
				$tagimgrevinhab->setproperty('alt','No se puede reversar');
				
				$atributos->{'height'}='25';
				$atributos->{'border'}='0';

				$tagimgrev->setproperty('src',				$Std::Theme::botondescartar);
				$tagimgrev->setproperty('atributos',		$atributos);
				$tagimgrevinhab->setproperty('src',			$Std::Theme::botondescartarinhab);
				$tagimgrevinhab->setproperty('atributos',	$atributos);
				
				my $linktag = Std::HTMLObject->new();
				$linktag->setproperty('tipo', 'link');
				$linktag->setproperty('name', 'linkdescartar');
				$linktag->setproperty('href', "javascript:confirmaurl('¿Confirma Reversar el comprobante " . 
									$arregloadelprovee->[$x_compcpa]{'T_COMP'} . 
									"." . $arregloadelprovee->[$x_compcpa]{'N_COMP'} . "?' ,'" . 
									$Ope::Config::cgiaddadelantos . "?action=reversar&id_sucursal=" . 
									$arregloadelprovee->[$x_compcpa]{'id_sucursal'} . "&t_comp=" .
									$arregloadelprovee->[$x_compcpa]{'T_COMP'} . "&nro_comp=" .
									$arregloadelprovee->[$x_compcpa]{'N_COMP'} . "&cod_provee=" . 
									$arregloadelprovee->[$x_compcpa]{'COD_PROVEE'} ."');");
				$linktag->setproperty('content',$tagimgrev->gethtml());
				my $atributos=undef;
				$linktag->setproperty('atributos',$atributos);
		
				my $existe = "";
				my $proaux = Tango::Adelanto->new($object->{'CONEXION'}, $arregloadelprovee->[$x_compcpa]{'id_sucursal'},
											$arregloadelprovee->[$x_compcpa]{'T_COMP'},
											$arregloadelprovee->[$x_compcpa]{'N_COMP'}, 
											$arregloadelprovee->[$x_compcpa]{'COD_PROVEE'} );
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','Reversar');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				if  ( $arregloadelprovee->[$x_compcpa]{'T_COMP'} eq 'PRO' )
					{
						$existe=$proaux->existePrc();
						if ( !$existe)
						{
							$tag->setproperty('content',$linktag->gethtml());
						} else {
							$tag->setproperty('content',$tagimgrevinhab->gethtml());
						}	
					}
				else
					{
											
						$tag->setproperty('content',$tagimgrevinhab->gethtml());
					}
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
								
				#- nuevo
			   $listado_html .= "</tr>\n";
			   $listado_html.="</table>\n";
			   $listado_html.="</td> \n";
	 }

   #==== Verifico si no hay adelantos
   if ($cantadelprovee == 0)
   	{
		#==== OPeración sin adelantos
	   $listado_html .= "<tr>\n";

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','no_hay_compcpa');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Esta Operación aún no tiene adelanto a proveedores.');
		my $atributos=undef;
		$atributos->{'colspan'}='5';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
   	}
   else
	 { 	
	    	   $listado_html .= "<tr>\n";
                    #==== Pie de la Columna Comprobante
            		my $tag = Std::HTMLObject->new();
            		$tag->setproperty('tipo','celda');
            		$tag->setproperty('name','finprovee_comprobante');
            		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
            		$tag->setproperty('content','Total por proveedor');
            		my $atributos=undef;
            		$tag->setproperty('atributos',$atributos);
            		$listado_html.=$tag->gethtml();
            
                    #==== Pie de la Columna Nro.
            		my $tag = Std::HTMLObject->new();
            		$tag->setproperty('tipo','celda');
            		$tag->setproperty('name','finprovee_nro_comp');
            		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
            		$tag->setproperty('content','');
            		my $atributos=undef;
            		$tag->setproperty('atributos',$atributos);
            		$listado_html.=$tag->gethtml();
            
				#==== Pie de la Columna Cotizacion.
            		my $tag = Std::HTMLObject->new();
            		$tag->setproperty('tipo','celda');
            		$tag->setproperty('name','finprovee_cotizacion');
            		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
            		$tag->setproperty('content','');
            		my $atributos=undef;
            		$tag->setproperty('atributos',$atributos);
            		$listado_html.=$tag->gethtml();
                    
            		#==== Detalle de la Columna Importe
            		my $content="";
            		my $numero = Std::Numero->new($tot_importe);
            		$content=$numero->FormatoNumero('MONEDA');
            
            		my $tag = Std::HTMLObject->new();
            		$tag->setproperty('tipo','celda');
            		$tag->setproperty('name','finprovee_importe_cpa');
            		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
            		$tag->setproperty('content',$content);
            		my $atributos=undef;
            		$tag->setproperty('atributos',$atributos);
            		$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Acciones
            		my $content="";
            		
            		my $tag = Std::HTMLObject->new();
            		$tag->setproperty('tipo','celda');
            		$tag->setproperty('name','finprovee_acciones_cpa');
            		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
            		$tag->setproperty('content',$content);
            		my $atributos=undef;
            		$tag->setproperty('atributos',$atributos);
            		$listado_html.=$tag->gethtml();
        	   $listado_html .= "</tr>\n";

        $listado_html .= "<tr>\n";

		#==== Pie de la Columna Comprobante
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_comprobante');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','Total por Sucursal');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

        #==== Pie de la Columna Nro.
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_nro_comp');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Cotizacion
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_cotizacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
        
		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($tot_proveedores);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_importe_cpa');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Acciones
        my $content="";
            		
        my $tag = Std::HTMLObject->new();
        $tag->setproperty('tipo','celda');
        $tag->setproperty('name','finprovee_acciones_cpa');
        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
        $tag->setproperty('content',$content);
        my $atributos=undef;
        $tag->setproperty('atributos',$atributos);
        $listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
	   
	   $listado_html .= "<tr>\n";
	   #==== Pie de la Columna Comprobante
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_Sucursal');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','Total General Adelantos');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

        #==== Pie de la Columna Nro.
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_nro_comp');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Cotizacion
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_cotizacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
        
		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($tot_sucursales);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_importe_cpa');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Acciones
        my $content="";
            		
        my $tag = Std::HTMLObject->new();
        $tag->setproperty('tipo','celda');
        $tag->setproperty('name','finsucursales_acciones_cpa');
        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
        $tag->setproperty('content',$content);
        my $atributos=undef;
        $tag->setproperty('atributos',$atributos);
        $listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
	 }
   
   $listado_html .= "</table>\n";

    
    return $listado_html;
}
sub getTablaResumenEco() {
	my $object			= shift;
	my $action			= shift;
	my $parada          = shift;
	my $vista			= shift;

    my $listado_html	="";

	my $queryst="";

	if ($vista ne "ctacte" || ($parada ne "") && ($parada ne "RESUMEN"))
		{return $listado_html;}
	
    $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width =  \"95%\">\n";

	#==== Header de la Columna Total Proformado
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_Proformado_ope');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Ajustado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Total Adelanto de Clientes
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_recibos_ope');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Pagos Recibidos');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Total Facturas
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_facturas_tot');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Real');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Total PRO - PRC
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_pro-prc');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','PRO-PRC');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Total Ncs
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_ncs');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','NC');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Total Saldo
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_saldo_ope');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Ajust. - Pagos');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();    
	
	$listado_html .= "</tr>\n";
	
	my $totales_ope = $object->getTotalImportesOperacion();
	   
	my $total_proformado = $totales_ope->{'total_real'};
	   
	#==== Detalle de la Columna Proformado
	my $content="";
	my $numero = Std::Numero->new($total_proformado);
	$content=$numero->FormatoNumero('MONEDA');

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','importe_total_proformado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content',$content);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	  
	#==== Detalle de la Columna Recibos Recibidos
	
	my $obj_re= Tango::Recibo->new($object->{'CONEXION'});
	my $importe_en_recibos = $obj_re->getImporteRecibosAplicados($object->getProperty('id_operacion'));
	my $content="";
	my $numero = Std::Numero->new($importe_en_recibos);
	$content=$numero->FormatoNumero('MONEDA');

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','importe_total_rec_recibidos');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content',$content);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	#==== Detalle de la Columna Facturas Recibidas
# Seteo imagen para el boton de Ayuda de FACs
	my $tagimghelp	= Std::HTMLObject->new();	
	$tagimghelp->setproperty('tipo','img');
	$tagimghelp->setproperty('name','img_help_facs');
	$tagimghelp->setproperty('alt','Ver más información de las FACs');
	my $atributos=undef;
	$atributos->{'height'}='16';
	$atributos->{'border'}='0';
	$tagimghelp->setproperty('src',$Std::Theme::botonhelp);
	$tagimghelp->setproperty('atributos',$atributos);
	
	my $linktag = Std::HTMLObject->new();	
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkfacs');
	my $linkprograma = $Ope::Config::cgiverfactsprovee . "?id=" . $object->getProperty('id_operacion');
	$Std::Config::debugging_digikol->ShowOnDebug('linkprograma: ' . $linkprograma . '<br>');  	
	$linktag->setproperty('href', "javascript:abroventana('" . $linkprograma . "');");
	$linktag->setproperty('content',$tagimghelp->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);
	
	my $content="";
	my $tot_factura = $object->getTotalFacturasxOperacion();
	my $numero = Std::Numero->new($tot_factura);
	$content=$numero->FormatoNumero('MONEDA') . " " . $linktag->gethtml();

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','importe_total_fact_recibidos');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content',$content);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Detalle de la Columna PRO-PRC
	my $importe_adelantado = $object->getImporteAdelProveeOperacion();
	my $content="";
	my $numero = Std::Numero->new($importe_adelantado);
	$content=$numero->FormatoNumero('MONEDA');

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','importe_total_pro-prc');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content',$content);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Detalle de la Columna NCS
	#==== Detalle de la Columna NCs

	# Seteo imagen para el boton de Ayuda de NCs
	my $tagimghelp	= Std::HTMLObject->new();	
	$tagimghelp->setproperty('tipo','img');
	$tagimghelp->setproperty('name','img_help_ncs');
	$tagimghelp->setproperty('alt','Ver más información de las N/Cs');
	my $atributos=undef;
	$atributos->{'height'}='16';
	$atributos->{'border'}='0';
	$tagimghelp->setproperty('src',$Std::Theme::botonhelp);
	$tagimghelp->setproperty('atributos',$atributos);
	
	my $linktag = Std::HTMLObject->new();	
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkncs');
	my $linkprograma = $Ope::Config::cgiverncs . "?id=" .
									$object->getProperty('id_operacion') .
									"&tipo=full";
	$Std::Config::debugging_digikol->ShowOnDebug('linkprograma: ' . $linkprograma . '<br>');  	
	$linktag->setproperty('href', "javascript:abroventana('" . $linkprograma . "');");
	$linktag->setproperty('content',$tagimghelp->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $importe_ncs = $object->GetImporteNCsVinculadas();
	my $content="";
	my $numero = Std::Numero->new($importe_ncs);
	$content=$numero->FormatoNumero('MONEDA') . " " . $linktag->gethtml();

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','importe_total_ncs');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content',$content);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Detalle de la Columna Saldo
	###my $importe_saldo = $total_proformado - $importe_en_recibos - $importe_adelantado;
	###my $importe_saldo = $importe_en_recibos - $importe_adelantado - $tot_factura;
	my $importe_saldo = $total_proformado - $importe_en_recibos;
	my $content="";
	my $numero = Std::Numero->new($importe_saldo);
	$content=$numero->FormatoNumero('MONEDA');
	my $estiloComp = $Std::Theme::EstiloCeldaNumero;
	
	if ( $importe_saldo >= 0.0 )
	{	## Los clientes nos deben plata.
		$estiloComp = $Std::Theme::EstiloCeldaNumeroRojo1;
	}

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','importe_saldo');
	$tag->setproperty('clasecss', $estiloComp);
	$tag->setproperty('content',$content);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
    $listado_html .= "</tr>\n";
    $listado_html .= "</table>\n";
   
   return $listado_html; 		
}
    
sub getTablaRecibos() {
	my $object			= shift;
	my $action			= shift;
	my $parada			= shift;
	my $vista			= shift;

	 my $fechaaux = Std::Fecha->new();

	my $listado_html	="";

	my $queryst="";

	if ($vista ne "ctacte" || ($parada ne "") && ($parada ne "RESUMEN"))
		{return $listado_html;}
		
	# Es la solapa de datos generales de la operación

	# $queryst.="SELECT ";
	# $queryst.=" isa_comprobantes_aplicados.t_comp, ";
	# $queryst.=" isa_comprobantes_aplicados.nro_comp, ";
	# $queryst.=" isa_comprobantes_aplicados.usuario_alta, ";
	# $queryst.=" isa_recibos_tango.COD_CLIENT, ";
	# $queryst.=" isa_clientes_tango.desc_cliente, ";
	# $queryst.=" isa_recibos_tango.UNIDADES	as importe, ";
	# $queryst.=  $fechaaux->getSqlServerSelect('isa_recibos_tango.FECHA_EMIS', 'fecha_emision');
	# $queryst.=" FROM ";
	# $queryst.="  isa_recibos_tango, ";
	# $queryst.="  isa_clientes_tango, ";
	# $queryst.="  isa_comprobantes_aplicados ";
	# $queryst.=" WHERE isa_recibos_tango.TCOMP_IN_V	 = isa_comprobantes_aplicados.tcomp_in_v COLLATE Latin1_General_BIN ";
	# $queryst.="   AND isa_recibos_tango.T_COMP		 = isa_comprobantes_aplicados.t_comp COLLATE Latin1_General_BIN ";
	# $queryst.="   AND isa_recibos_tango.N_COMP		 = isa_comprobantes_aplicados.nro_comp ";
	# $queryst.="   AND isa_recibos_tango.COD_CLIENT   = isa_clientes_tango.COD_CLIENT ";
	# $queryst.="   AND isa_comprobantes_aplicados.id_operacion = " . $object->getProperty('id_operacion');
	# $queryst.="  ORDER BY t_comp, nro_comp ";
	
	$queryst.="SELECT ";
	$queryst.=" isa_comprobantes_aplicados.t_comp, ";
	$queryst.=" isa_comprobantes_aplicados.nro_comp, ";
	$queryst.=" isa_comprobantes_aplicados.id_sucursal, ";
	$queryst.=" isa_comprobantes_aplicados.usuario_alta ";
	$queryst.=" FROM ";
	$queryst.="  isa_comprobantes_aplicados ";
	$queryst.=" WHERE isa_comprobantes_aplicados.id_operacion = " . $object->getProperty('id_operacion');
	$queryst.="  ORDER BY t_comp, nro_comp ";

	$Std::Config::debugging_digikol->ShowOnDebug('Consulta comprobantes aplicados' .  $queryst . '............. <br>');
	my $queryrecibos		= Std::Query->new($object->{'CONEXION'});
	$queryrecibos->querymultiple($queryst);
	my $arreglorecibos	= $queryrecibos->getfilas();
	my $cantrecibos   	= $queryrecibos->getcantfilas();

    #==== Acumulo Totalizadores
		
    my $tot_importe	= 0;

    my $listado_html	="";

    $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width =  \"95%\">\n";

	#==== Header de la Columna Sucursal
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_sucursal');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Sucursal');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Recibo
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_recibo');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Comprobante');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Cotizado
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_importe');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Cliente
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cliente');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Cliente');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();


	#==== Header de la Columna Fecha Emision
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha_emision_recibo');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha.emisión');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Desc Estado
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_desc_estado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Estado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Usuario
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_usuario');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Usuario');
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

    for (my $x_recibos=0; $x_recibos<$cantrecibos; $x_recibos++)
	 { 	
		my $obj_recibo	= Tango::Recibo->new($object->{'CONEXION'},	$arreglorecibos->[$x_recibos]{'id_sucursal'},
																	$arreglorecibos->[$x_recibos]{'t_comp'}, 
																	$arreglorecibos->[$x_recibos]{'nro_comp'} );
			 	
        $listado_html .= "<tr>\n";

		#==== Acumulo Totalizadores
		$tot_importe += $obj_recibo->getProperty('UNIDADES');
		
		my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $arreglorecibos->[$x_recibos]{'id_sucursal'});
		my $cliente_aux  = Ope::Cliente->new($object->{'CONEXION'});
		$cliente_aux->setProperty('id_sucursal',  $arreglorecibos->[$x_recibos]{'id_sucursal'});
		$cliente_aux->getDatosFromCod($obj_recibo->getProperty('COD_CLIENT'));
																	
																	
		#==== Detalle de la Columna Sucursal
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','suc_' . $x_recibos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$sucursal_aux->getProperty('nombre_sucursal'));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Comprobante
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_' . $x_recibos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglorecibos->[$x_recibos]{'t_comp'} . "." .  $arreglorecibos->[$x_recibos]{'nro_comp'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($obj_recibo->getProperty('UNIDADES'));
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe' . $x_recibos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();


		#==== Detalle de la Columna Cliente
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','prov_' . $x_recibos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$cliente_aux->getProperty('descripcion'));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Fecha Emision
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','femision_' . $x_recibos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$obj_recibo->getProperty('FECHA_EMIS'));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();


		#==== Detalle de la Columna Desc Estado
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','desc_estado_' . $x_recibos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$obj_recibo->getProperty('desc_estado'));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Usuario
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','usuario_' . $x_recibos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglorecibos->[$x_recibos]{'usuario_alta'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Acciones
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_recibos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$obj_recibo->getBotonera());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
	 }

   #==== Verifico si no hay recibo
   if ($cantrecibos == 0)
   	{
		#==== OPeración sin recibos
	   $listado_html .= "<tr>\n";

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','no_hay_recibos');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Esta Operación aún no tiene comprobantes aplicados.');
		my $atributos=undef;
		$atributos->{'colspan'}='5';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
   	}
   else
	 { 	
        $listado_html .= "<tr>\n";

		#==== Pie de la Columna Sucursal
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_sucursal');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Pie de la Columna Nro
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_nro');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($tot_importe);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_importe');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();


		#==== Detalle de la Columna Cliente
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_prov');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();


		#==== Pie de la Columna Fecha Emision
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_femision');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Desc Estado
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_desc_estado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Usuario
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_usuario');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Acciones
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

sub getTablaLiquidaciones() {
	my $object			= shift;
	my $action			= shift;
	my $parada			= shift;
	my $vista			= shift;

    my $listado_html	="";

	my $queryst="";

	if ($vista ne "ctacte" || ($parada ne "") && ($parada ne "RESUMEN"))
		{return $listado_html;}
		
	# Es la solapa de datos generales de la operación

    my $fechaaux = Std::Fecha->new();
        
	$queryst.="SELECT ";
	$queryst.=" id_preliquidacion, ";
	$queryst.=" id_sucursal, ";
	$queryst.=" isa_preliquidaciones_cab.id_cliente, ";
	$queryst.= $fechaaux->getSqlServerSelect('fecha_preliquidacion', 'fecha_preliquidacion');
	$queryst.=" FROM ";
	$queryst.="  isa_preliquidaciones_cab ";
	$queryst.=" WHERE isa_preliquidaciones_cab.id_operacion = " . $object->getProperty('id_operacion');
	$queryst.="  ORDER BY id_preliquidacion ";

    $Std::Config::debugging_digikol->ShowOnDebug('LIQUIDACIONES CAB: ' . $queryst . '<br>');
	my $querypreliquidaciones		= Std::Query->new($object->{'CONEXION'});
	$querypreliquidaciones->querymultiple($queryst);
	my $arreglopreliquidaciones	= $querypreliquidaciones->getfilas();
	my $cantpreliquidaciones   	= $querypreliquidaciones->getcantfilas();

    my $tot_importe	        = 0;
    my $tot_bonificacion	= 0;
	my $tot_facturado		= 0;
	my $tot_pedido			= 0;
	
    my $listado_html		="";

    $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width =  \"95%\">\n";

	#==== Header de la Columna Sucursal
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_sucursal');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Sucursal');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Liquidacion
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_liquidacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Liquidación');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Importe
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_importe');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Desc Fecha
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha.Preliq');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Pedido de Venta
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_pedido');

	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','PED');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	#==== Header de la Columna Facturado

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_facturado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);


	$tag->setproperty('content','FACTs');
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

    for (my $x_preliquidaciones=0; $x_preliquidaciones<$cantpreliquidaciones; $x_preliquidaciones++)
	 { 	
		
        $listado_html .= "<tr>\n";

		$Std::Config::debugging_digikol->ShowOnDebug('------------------------------------------------------------------------------------------------<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('LIQUIDACION NRO : ' . $arreglopreliquidaciones->[$x_preliquidaciones]{'id_preliquidacion'} . '<br>');
		#Inicializo Objeto PED
		my $obj_ped				='';
		my $total_pedido		= 0;
		my $total_facturado		= 0;
		my $nro_pedido		 	= 0;
		my $help				= "";
		my $helpFACT				= "";
		my $importe_ncs	    	= 0;
		my $nombre_depto 		= "";						

		my $preliqaux = Tango::Preliquidacion->new($object->{'CONEXION'}, 
							$arreglopreliquidaciones->[$x_preliquidaciones]{'id_preliquidacion'});
		my ($total_preliquidacion, $total_bonificacion) = $preliqaux->ImporteTotalPreLiquidacion();

		my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, 
							$arreglopreliquidaciones->[$x_preliquidaciones]{'id_sucursal'});
		my $cliente_aux = Ope::Cliente->new($object->{'CONEXION'},
									$arreglopreliquidaciones->[$x_preliquidaciones]{'id_sucursal'},
									 $arreglopreliquidaciones->[$x_preliquidaciones]{'id_cliente'});
		#==== Detalle de la Columna Sucursal
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','suc_' . $x_preliquidaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$sucursal_aux->getProperty('nombre_sucursal'));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $content = $cliente_aux->getProperty('descripcion'); 
		#### Armo detalle liquidacioón para navi
		$Std::Config::debugging_digikol->ShowOnDebug('getTablaLiquidaciones --> Plan de cuentas de la operacion  : --> ' . $object->getProperty('id_plancuentas'). '<br>');
		if ( ($preliqaux->getProperty('id_sucursal') eq 7 
			or $preliqaux->getProperty('id_sucursal') eq 8 
			or $preliqaux->getProperty('id_sucursal') eq 10 ) and $object->getProperty('id_plancuentas'))																					
		{
			my $plancuentauax = Ope::PlanCuenta->new($object->{'CONEXION'});
			$plancuentauax->setProperty('id_plancuentas', $preliqaux->getProperty('id_plancuentas'));
			$nombre_depto = $plancuentauax->getNombreDeptoPlanCuentas( $preliqaux->getProperty('id_depto_cli'));
			$content .= " - " . $nombre_depto;
		}
		$Std::Config::debugging_digikol->ShowOnDebug('getTablaLiquidaciones --> Cliente + depto  : --> ' . $content); 							  
		#==== Detalle de la Columna Cliente
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_' . $x_preliquidaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($total_preliquidacion);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe' . $x_preliquidaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Fecha
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fecha_' . $x_preliquidaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglopreliquidaciones->[$x_preliquidaciones]{'fecha_preliquidacion'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $existen_facts;
		$nro_pedido = $preliqaux->getNroPedido();

		if ($nro_pedido)
	    ##if ($preliqaux->existePED() eq 'Y') la funcion existePED ya adentro llamaba a getNroPedido, que se llamaba de nuevo mas abajo, por lo que se ejecutaba 2 veces
	    	{
				
				$Std::Config::debugging_digikol->ShowOnDebug('SUCURSAL  : ' . $arreglopreliquidaciones->[$x_preliquidaciones]{'id_sucursal'} . '<br>');
				##$nro_pedido				= $preliqaux->getNroPedido();
				$Std::Config::debugging_digikol->ShowOnDebug('PEDIDO  : ' . $nro_pedido . '<br>');
				$obj_ped				= Tango::PED->new( $object->{'CONEXION'},
											$arreglopreliquidaciones->[$x_preliquidaciones]{'id_sucursal'},
											$nro_pedido);
				$Std::Config::debugging_digikol->ShowOnDebug('TOTAL PEDIDO  : ' . $obj_ped->getProperty('TOTAL_PEDI') . '<br>');
				$total_pedido			= $obj_ped->getTotalPedido();
				### Seteo imagen para el boton de Visualizacion del pedido Tango.
				my $tagimghelp	= Std::HTMLObject->new();	
				$tagimghelp->setproperty('tipo','img');
				$tagimghelp->setproperty('name','img_help_ped' . $x_preliquidaciones);
				$tagimghelp->setproperty('alt','Ver más información del Pedido de Venta');
				my $atributos=undef;
				$atributos->{'height'}='16';
				$atributos->{'border'}='0';
				$tagimghelp->setproperty('src',$Std::Theme::botonhelp);
				$tagimghelp->setproperty('atributos',$atributos);
	
				my $linktag = Std::HTMLObject->new();	
				$linktag->setproperty('tipo', 'link');
				$linktag->setproperty('name', 'linkinfooc' . $x_preliquidaciones);
				$linktag->setproperty('href', "javascript:abroventana('" . $Ope::Config::cgiliscomprobantes .
												"?action=view&tipo=popup&id_sucursal=" . $obj_ped->getProperty('id_sucursal') .
												"&tipocomp=PED&nro=" . $nro_pedido  . "');");
				$linktag->setproperty('content',$tagimghelp->gethtml());
				my $atributos=undef;
				$linktag->setproperty('atributos',$atributos);
				$help = $linktag->gethtml();
				
				$existen_facts = $obj_ped->existenFACTs();
				if ($existen_facts eq 'Y')
					{
						$total_facturado		= $obj_ped->getTotalFacturas();
				
						### Seteo imagen para el boton de Visualizacion de las facturas asociadas al pedido.
						my $tagimghelp	= Std::HTMLObject->new();	
						$tagimghelp->setproperty('tipo','img');
						$tagimghelp->setproperty('name','img_help_ped' . $x_preliquidaciones);
						$tagimghelp->setproperty('alt','Ver más información de las facturas asociadas');
						my $atributos=undef;
						$atributos->{'height'}='16';
						$atributos->{'border'}='0';
						$tagimghelp->setproperty('src',$Std::Theme::botonhelp);
						$tagimghelp->setproperty('atributos',$atributos);
	
						my $linktag = Std::HTMLObject->new();	
						$linktag->setproperty('tipo', 'link');
						$linktag->setproperty('name', 'linkinfooc' . $x_preliquidaciones);
						$linktag->setproperty('href', "javascript:abroventana('" . $Ope::Config::cgiliscomprobantes . 
														"?action=view&tipo=popup&id_sucursal=" . 
														$obj_ped->getProperty('id_sucursal') . 
														"&tipocomp=PED&nro=" . $nro_pedido  . "&fac=si');");
						$linktag->setproperty('content',$tagimghelp->gethtml());
						my $atributos=undef;
						$linktag->setproperty('atributos',$atributos);
						$helpFACT = $linktag->gethtml();
				}else{
					$existen_facts = 'N';##si no tienen facturas seteo esta var en N para que tenga un valor para pasar mas adelante
				}
				
	    	}

		#==== Detalle de la Columna Pedido

		my $content="";
		my $numero = Std::Numero->new($total_pedido);

		$content=$numero->FormatoNumero('MONEDA');
		$content .= " " . $help; 

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','pedido_' . $x_preliquidaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Facturas
		my $content="";
		my $numero = Std::Numero->new($total_facturado);
		$content=$numero->FormatoNumero('MONEDA');
		$content .= " " . $helpFACT; 


		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','pedido_' . $x_preliquidaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);



		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Acciones
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_preliquidaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content', $preliqaux->getBotoneraPreLiquidacion('',$arreglopreliquidaciones->[$x_preliquidaciones]{'id_preliquidacion'},$existen_facts, $nro_pedido) );
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		#==== Acumulo Totalizadores

		#my $total_facturado	= $preliqaux->getImporteComprobantesAplicados($object->getProperty('id_operacion'), $arreglopreliquidaciones->[$x_preliquidaciones]{'id_preliquidacion'});

		$tot_importe        += $total_preliquidacion;
		$tot_pedido			+= $total_pedido;
		$tot_facturado		+= $total_facturado;
		
		$Std::Config::debugging_digikol->ShowOnDebug('-------------------------Fin Ciclo -----------------------------------------------------------------<br>');
		
	   $listado_html .= "</tr>\n";
	 } ## Fin del ciclo de preliquidaciones.

   #==== Verifico si no hay liquidaciones
   if ($cantpreliquidaciones == 0)
   	{
		#==== Operación sin liquidaciones
	   $listado_html .= "<tr>\n";

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','no_hay_liquidaciones');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Esta Operación aún no tiene liquidaciones.');
		my $atributos=undef;
		$atributos->{'colspan'}='5';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
   	}
   else
	 { 	
        $listado_html .= "<tr>\n";

		
		#==== Pie de la Columna Sucursal
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_sucursal_liq');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Pie de la Columna Nro
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_nro');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($tot_importe);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_importe');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		#==== Detalle de la Columna fecha
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_fecha');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
        #==== Detalle de la Columna Facturado
		my $content="";
		my $numero = Std::Numero->new($tot_pedido);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_pedido');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Facturado
		my $content="";
		my $numero = Std::Numero->new($tot_facturado);
		$content=$numero->FormatoNumero('MONEDA');



		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_facturado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);



		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		#==== Detalle de la Columna Acciones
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

sub getTotalFacturasxOperacion() {
					   
											   
	 my $object = shift;
						   
	
	my $queryst="";
	my $funcion = "";
	my $totalFacturasxOperacion = 0.00;
	my @sucursales = $object->getSucursalesOpe($object->getProperty('id_operacion'));

	foreach my $sucursal (@sucursales) {
		
		if    ($sucursal eq 1 )
		{	$funcion = 'dbo.FGetImporteFactPRoveexOperacionAR';}
		elsif ($sucursal eq 2 )
		{	$funcion = 'dbo.FGetImporteFactPRoveexOperacionUK';}
		elsif ($sucursal eq 3 )
		{	$funcion = 'dbo.FGetImporteFactPRoveexOperacionUY';}
		elsif ($sucursal eq 7 )
		{	$funcion = 'dbo.FGetImporteFactPRoveexOperacionNJ';}
		elsif ($sucursal eq 8 )
		{	$funcion = 'dbo.FGetImporteFactPRoveexOperacionNJURU';}
		elsif ($sucursal eq 10 )
		{	$funcion = 'dbo.FGetImporteFactPRoveexOperacionCUSA';}
		
		if ($funcion){
			
			$queryst=" SELECT " . $funcion . "(" .$object->getProperty('id_operacion') . ") as importe_factProvee ";
			my $queryFact			= Std::Query->new($object->{'CONEXION'});
			my $rec_importe_fact 	= $queryFact->queryrecord($queryst);
			$Std::Config::debugging_digikol->ShowOnDebug('Total Facturado: ' . 	$rec_importe_fact->{'importe_factProvee'} . '<br>');
			$totalFacturasxOperacion = $totalFacturasxOperacion + $rec_importe_fact->{'importe_factProvee'};
		}
	}
		
	return $totalFacturasxOperacion;
}	
  

sub GetTablaProforma() {
	my $object			= shift;

    #my $solapas;
	my $fechaaux	= Std::Fecha->new();

	my $queryst="";
    $queryst.="SELECT ";
	$queryst.=" isa_rubros_items.id_rubro 		 				as id_rubro, ";
	$queryst.=" isa_rubros_items.descripcion 	 				as desc_rubro, ";
	$queryst.=" isa_sub_rubros_items.id_sub_rubro 				as id_sub_rubro, ";
	$queryst.=" isa_sub_rubros_items.descripcion				as desc_sub_rubro, ";
	$queryst.=" isa_items.id_item							 	as id_item, ";
	$queryst.=" isa_items.descripcion						 	as desc_item, ";
	$queryst.=" isa_operaciones_items.precio_total_real		as precio_total, ";
	$queryst.=" isa_operaciones_items.descuento_invisible_real as descuento_invisible, ";
	$queryst.=" isa_operaciones_items.descuento_visible_real as descuento_visible ";
	$queryst.="FROM isa_items, isa_rubros_items, isa_sub_rubros_items, isa_operaciones_items ";
	$queryst.="WHERE isa_items.id_sub_rubro 					= isa_sub_rubros_items.id_sub_rubro ";
	$queryst.="  AND isa_rubros_items.id_rubro 					= isa_sub_rubros_items.id_rubro ";
	##$queryst.="  AND isa_items.id_estado						= 'OK' ";
	$queryst.="  AND isa_items.id_item							= isa_operaciones_items.id_item ";
	$queryst.="  AND isa_items.id_sucursal						= isa_operaciones_items.id_sucursal ";
	$queryst.="  AND isa_operaciones_items.id_operacion = " . $object->getProperty('id_operacion');
	$queryst.="  ORDER BY desc_rubro, id_rubro, desc_sub_rubro, id_sub_rubro, desc_item, id_item ";
 	
	my $queryitems		= Std::Query->new($object->{'CONEXION'});
	$queryitems->querymultiple($queryst);
	my $arregloitems	= $queryitems->getfilas();		   
	my $cantitems   	= $queryitems->getcantfilas();

	my $listado_html = "";
	$listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width =  \"95%\">\n";

    my $rubroant="";
    my $subrubroant="";

   	#==== Header de la Columna Rubro
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_rubro');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Rubro');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna SubRubro
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_subrubro');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','SubRubro');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Item
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_item');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Item');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

   	#==== Header de la Columna Precio Total
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_precio_total');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Precio Total');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
    for (my $x_items=0; $x_items<$cantitems; $x_items++)
	 {	 	
        $listado_html .= "<tr>\n";    	 	
        
	 	my $content_rubro="";
		my $content_sub_rubro="";

		if ($arregloitems->[$x_items]{'id_rubro'} ne $rubroant)
		{
				$rubroant = $arregloitems->[$x_items]{'id_rubro'};
				$content_rubro  = $arregloitems->[$x_items]{'desc_rubro'};
		}

		if ($arregloitems->[$x_items]{'id_sub_rubro'} ne $subrubroant)
		{
				$subrubroant = $arregloitems->[$x_items]{'id_sub_rubro'};
				$content_sub_rubro  = $arregloitems->[$x_items]{'desc_sub_rubro'};
		}

        #==== Detalle de la Columna Rubro
    	my $tag = Std::HTMLObject->new();
    	$tag->setproperty('tipo','celda');
    	$tag->setproperty('name','rubro_' . $x_items);
    	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
    	$tag->setproperty('content',$content_rubro);
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna SubRubro
    	my $tag = Std::HTMLObject->new();
    	$tag->setproperty('tipo','celda');
    	$tag->setproperty('name','subrubro_' . $x_items);
    	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
    	$tag->setproperty('content',$content_sub_rubro);
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html.=$tag->gethtml();

    	#==== Detalle de la Columna item
    	my $tag = Std::HTMLObject->new();
    	$tag->setproperty('tipo','celda');
    	$tag->setproperty('name','item_' . $x_items);
    	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
    	$tag->setproperty('content',$arregloitems->[$x_items]{'desc_item'});
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html.=$tag->gethtml();

			
		#==== Detalle de la Columna Precio Total
		my $content="";
		my $numero = Std::Numero->new($arregloitems->[$x_items]{'precio_total'});
		$content=$numero->FormatoNumero('MONEDA');
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','precio_total' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
	   $listado_html .= "</tr>\n";
	 }


   #==== Imprimo Fila Final

   $listado_html .= "</table>\n";

   return $listado_html;
}
	 	
sub getTablaEvolucion ()
{

	my $object	= shift;
	
	#my $solapas;
	my $fechaaux	= Std::Fecha->new();
	
	my $fechaaux	= Std::Fecha->new();

	my $query      = Std::Query->new( $object->{'CONEXION'} );

	my $queryst="";
    $queryst.=" SELECT ";
	$queryst.=	" fecha , " . $fechaaux->getSqlServerSelect('fecha', 'fecha_fmt') . ",  ";
	$queryst.=" 	id_estado,	 ";
	$queryst.=" 	 usuario_alta	 ";
	$queryst.=" FROM isa_operaciones_evolucion ";
	$queryst.=" WHERE  id_operacion = " . $object->getProperty('id_operacion');
	$queryst.="  ORDER BY fecha DESC ";
 	
	my $queryreg		= Std::Query->new($object->{'CONEXION'});
	
	$Std::Config::debugging_digikol->ShowOnDebug('En Operacion.pm Consulta evolucion =>>>>' .  $queryst . ' <br>');
	$queryreg->querymultiple($queryst);
	my $arregloreg	= $queryreg->getfilas();		   
	my $cantreg   	= $queryreg->getcantfilas();

	my $listado_html = "";
	$listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width =  \"95%\">\n";

    #==== Header de la Columna Fecha
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Estado
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_estado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Estado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Usuario
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_usuario');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Usuario');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	for (my $x_items=0; $x_items<$cantreg; $x_items++)
	 {	 	
        $listado_html .= "<tr>\n";    	 	
        
	 	
        #==== Detalle de la Columna Fecha
    	my $tag = Std::HTMLObject->new();
    	$tag->setproperty('tipo','celda');
    	$tag->setproperty('name','fecha_' . $x_items);
    	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
    	$tag->setproperty('content',$arregloreg->[$x_items]{'fecha_fmt'});
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Estado
    	my $tag = Std::HTMLObject->new();
    	$tag->setproperty('tipo','celda');
    	$tag->setproperty('name','estado_' . $x_items);
    	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
    	$tag->setproperty('content',$object->getDescEstadoOperacion($arregloreg->[$x_items]{'id_estado'}));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Usuario
    	my $tag = Std::HTMLObject->new();
    	$tag->setproperty('tipo','celda');
    	$tag->setproperty('name','usuario_alta_' . $x_items);
    	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
    	$tag->setproperty('content',$arregloreg->[$x_items]{'usuario_alta'});
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html.=$tag->gethtml();

    	$listado_html .= "</tr>\n";
	 }


   #==== Imprimo Fila Final

   $listado_html .= "</table>\n";

   return $listado_html;
	
	
}
	  	
#

#
#sub hashValueAscending  {$hashvalores->{$a} cmp $hashvalores->{$b} }
#	
#sub hashValueDescending {$hashvalores->{$b} cmp $hashvalores->{$a} } 
#	
#sub hashKeyAscending    { $a cmp $b }
#
#sub hashKeyDescending   { $b cmp $a }
#	$object->{'VALORES'}
#
#	# Analizo forma de ordenamiento
#	my $sort_function = "";
#	if (!$sort_by or $sort_by eq 'key') {
#		if (!$sort_order or $sort_order eq 'asc' ){
#			$sort_function = 'hashKeyAscending';
#		} else {
#			$sort_function = 'hashKeyDescending';
#		}
#	} else {		
#		if (!$sort_order or $sort_order eq 'asc' ){
#			$sort_function = 'hashValueAscending';
#		} else {
#			$sort_function = 'hashValueDescending';
#		}
#	}
#	
#	foreach my $cod (sort $sort_function (keys %$hashvalores)){
#
#		 if ($object->gettipoconsulta())
#		 	{$descripcion=$hashvalores->{$cod} . " (" . $cod . ")";}
#		 else
#		 	{$descripcion=$hashvalores->{$cod};}
#		 	
#		 if ($cod eq $object->getcodselected()){
#		 	$listado.="	<option value=\"$cod\" SELECTED>$descripcion</option>\n";
#			if ($display_type eq 'consulta' ) {
#				# si l_consulta tiene valor le agrego un separador
#				if ($l_consulta) { 
#					$l_consulta .= ', ' . $descripcion; 
#				} else {
#					$l_consulta .= $descripcion;
#				}
#			}
#		 } else	{
#		 	$listado.="	<option value=\"$cod\">$descripcion</option>\n";
#		 }
#	}
#
#
#
#
#
#
#        $listado_html .= "<tr>\n";
#
#		my $content_rubro="";
#		my $content_sub_rubro="";
#		
#		if ($arregloitems->[$x_items]{'id_rubro'} ne $rubroant)
#			{
#				$rubroant = $arregloitems->[$x_items]{'id_rubro'};
#				$content_rubro  = $arregloitems->[$x_items]{'desc_rubro'};
#			}
#
#
#
#
#
#
#
#    my $listado_html	="";
#    my $validaciones	="";
#
#
#
#
#
#    $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width =  \"95%\">\n";
#
#    my $rubroant="";
#    my $subrubroant="";
#    
#	#==== Header de la Columna Rubro
#	my $tag = Std::HTMLObject->new();	
#	$tag->setproperty('tipo','celda');
#	$tag->setproperty('name','tit_rubro');
#	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
#	$tag->setproperty('content','Rubro');
#	my $atributos=undef;
#	$tag->setproperty('atributos',$atributos);
#	$listado_html.=$tag->gethtml();
#
#	#==== Header de la Columna SubRubro
#	my $tag = Std::HTMLObject->new();	
#	$tag->setproperty('tipo','celda');
#	$tag->setproperty('name','tit_subrubro');
#	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
#	$tag->setproperty('content','SubRubro');
#	my $atributos=undef;
#	$tag->setproperty('atributos',$atributos);
#	$listado_html.=$tag->gethtml();
#
#	#==== Header de la Columna SubRubro
#	my $tag = Std::HTMLObject->new();	
#	$tag->setproperty('tipo','celda');
#	$tag->setproperty('name','tit_item');
#	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
#	$tag->setproperty('content','Item');
#	my $atributos=undef;
#	$tag->setproperty('atributos',$atributos);
#	$listado_html.=$tag->gethtml();
#
#	if ($vista eq "ctacte")
#		{
#			#==== Header de la Columna Cotizado
#			my $tag = Std::HTMLObject->new();	
#			$tag->setproperty('tipo','celda');
#			$tag->setproperty('name','tit_cotizado');
#			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
#			$tag->setproperty('content','Cotizado');
#			my $atributos=undef;
#			$tag->setproperty('atributos',$atributos);
#			$listado_html.=$tag->gethtml();
#		
#			#==== Header de la Columna O.C.
#			my $tag = Std::HTMLObject->new();	
#			$tag->setproperty('tipo','celda');
#			$tag->setproperty('name','tit_cotizado');
#			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
#			$tag->setproperty('content','O.C.');
#			my $atributos=undef;
#			$tag->setproperty('atributos',$atributos);
#			$listado_html.=$tag->gethtml();
#		
#			#==== Header de la Columna Facturado
#			my $tag = Std::HTMLObject->new();	
#			$tag->setproperty('tipo','celda');
#			$tag->setproperty('name','tit_cotizado');
#			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
#			$tag->setproperty('content','Deuda');
#			my $atributos=undef;
#			$tag->setproperty('atributos',$atributos);
#			$listado_html.=$tag->gethtml();
#		
#			#==== Header de la Columna Pagado
#			my $tag = Std::HTMLObject->new();	
#			$tag->setproperty('tipo','celda');
#			$tag->setproperty('name','tit_cotizado');
#			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
#			$tag->setproperty('content','Pagado');
#			my $atributos=undef;
#			$tag->setproperty('atributos',$atributos);
#			$listado_html.=$tag->gethtml();
#
#		}
#	else
#		{
#			#==== Header de la Columna Precio Unitario
#			my $tag = Std::HTMLObject->new();	
#			$tag->setproperty('tipo','celda');
#			$tag->setproperty('name','tit_precio_unitario');
#			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
#			$tag->setproperty('content','Precio Unitario');
#			my $atributos=undef;
#			$tag->setproperty('atributos',$atributos);
#			$listado_html.=$tag->gethtml();
#
#			#==== Header de la Columna Unidades
#			my $tag = Std::HTMLObject->new();	
#			$tag->setproperty('tipo','celda');
#			$tag->setproperty('name','tit_unidades');
#			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
#			$tag->setproperty('content','Unidades');
#			my $atributos=undef;
#			$tag->setproperty('atributos',$atributos);
#			$listado_html.=$tag->gethtml();
#
#			#==== Header de la Columna Precio Total
#			my $tag = Std::HTMLObject->new();	
#			$tag->setproperty('tipo','celda');
#			$tag->setproperty('name','tit_precio_total');
#			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
#			$tag->setproperty('content','Precio Total');
#			my $atributos=undef;
#			$tag->setproperty('atributos',$atributos);
#			$listado_html.=$tag->gethtml();
#		
#			#==== Header de la Columna Descuento Visible
#			my $tag = Std::HTMLObject->new();	
#			$tag->setproperty('tipo','celda');
#			$tag->setproperty('name','dto_visible');
#			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
#			$tag->setproperty('content','Dto Visible');
#			my $atributos=undef;
#			$tag->setproperty('atributos',$atributos);
#			$listado_html.=$tag->gethtml();
#		
#			#==== Header de la Columna Descuento Invisible
#			my $tag = Std::HTMLObject->new();	
#			$tag->setproperty('tipo','celda');
#			$tag->setproperty('name','dto_invisible');
#			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
#			$tag->setproperty('content','Dto Invisible');
#			my $atributos=undef;
#			$tag->setproperty('atributos',$atributos);
#			$listado_html.=$tag->gethtml();
#		}
#
#	#==== Header de la Columna Proveedor
#	my $tag = Std::HTMLObject->new();	
#	$tag->setproperty('tipo','celda');
#	$tag->setproperty('name','tit_proveedor');
#	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
#	$tag->setproperty('content','Proveedor');
#	my $atributos=undef;
#	$tag->setproperty('atributos',$atributos);
#	$listado_html.=$tag->gethtml();
#
#	#==== Header de la Columna Acciones
#	my $tag = Std::HTMLObject->new();	
#	$tag->setproperty('tipo','celda');
#	$tag->setproperty('name','tit_acciones');
#	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
#	$tag->setproperty('content','Acciones');
#	my $atributos=undef;
#	$tag->setproperty('atributos',$atributos);
#	$listado_html.=$tag->gethtml();
#		
#    for (my $x_items=0; $x_items<$cantitems; $x_items++)
#	 {	 	
#        $listado_html .= "<tr>\n";
#
#		my $content_rubro="";
#		my $content_sub_rubro="";
#		
#		if ($arregloitems->[$x_items]{'id_rubro'} ne $rubroant)
#			{
#				$rubroant = $arregloitems->[$x_items]{'id_rubro'};
#				$content_rubro  = $arregloitems->[$x_items]{'desc_rubro'};
#			}
#
#		if ($arregloitems->[$x_items]{'id_sub_rubro'} ne $subrubroant)
#			{
#				$subrubroant = $arregloitems->[$x_items]{'id_sub_rubro'};
#				$content_sub_rubro  = $arregloitems->[$x_items]{'desc_sub_rubro'};
#			}
#			
#		#==== Detalle de la Columna Rubro
#		my $tag = Std::HTMLObject->new();	
#		$tag->setproperty('tipo','celda');
#		$tag->setproperty('name','rubro_' . $x_items);
#		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
#		$tag->setproperty('content',$content_rubro);
#		my $atributos=undef;
#		$tag->setproperty('atributos',$atributos);
#		$listado_html.=$tag->gethtml();
#
#		#==== Detalle de la Columna SubRubro
#		my $tag = Std::HTMLObject->new();	
#		$tag->setproperty('tipo','celda');
#		$tag->setproperty('name','subrubro_' . $x_items);
#		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
#		$tag->setproperty('content',$content_sub_rubro);
#		my $atributos=undef;
#		$tag->setproperty('atributos',$atributos);
#		$listado_html.=$tag->gethtml();
#			
#		my $content=$arregloitems->[$x_items]{'desc_item'};
#		if (($parada eq "") || ($parada eq "RESUMEN"))
#			{$content.=" (" .  $arregloitems->[$x_items]{'id_puerto'} . ")";}
#
#		if ($arregloitems->[$x_items]{'observaciones'})
#			{
#				my $observaciones=$arregloitems->[$x_items]{'observaciones'};			
#				$observaciones =~ s/<br>/\n/ig;
#				
#				### Seteo imagen para el Comentario
#				my $tagimgcoment 	= Std::HTMLObject->new();	
#				$tagimgcoment->setproperty('tipo','img');
#				$tagimgcoment->setproperty('name','img_coment' . $x_items);
#				$tagimgcoment->setproperty('src',$Std::Theme::botoncomentario);
#				$tagimgcoment->setproperty('alt',$observaciones);			
#				my $atributos=undef;
#				$atributos->{'height'}='15';
#				$atributos->{'border'}='0';
#				$tagimgcoment->setproperty('atributos',$atributos);
#				$content.=' ' . $tagimgcoment->gethtml();
#			}
#
#		#==== Detalle de la Columna item
#		my $tag = Std::HTMLObject->new();	
#		$tag->setproperty('tipo','celda');
#		$tag->setproperty('name','item_' . $x_items);
#		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
#		$tag->setproperty('content',$content);
#		my $atributos=undef;
#		$tag->setproperty('atributos',$atributos);
#		$listado_html.=$tag->gethtml();
#
#		if ($vista eq "ctacte")
#			{
#								
#				#Inicializo Objeto Orden de Compra
#				my $obj_oc				= Tango::OC->new( $object->{'CONEXION'},$arregloitems->[$x_items]{'id_oc_tango'} );
#				my $importe_linea_oc	= $obj_oc->GetImporteLineaOC($arregloitems->[$x_items]{'id_linea_oc_tango'});
#				#my $importe_facturas	= $obj_oc->GetImporteFacturasOC($action, $arregloitems->[$x_items]{'id_linea_oc_tango'});
#				my $importe_facturas	= 100;
#				my $importe_pagado		= 0;
#				
#				#==== Detalle de la Columna Cotizado
#				my $content="";
#				my $numero = Std::Numero->new($arregloitems->[$x_items]{'precio_total'});
#				$content=$numero->FormatoNumero('MONEDA');
#					
#				my $tag = Std::HTMLObject->new();	
#				$tag->setproperty('tipo','celda');
#				$tag->setproperty('name','precio_total' . $x_items);
#				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
#				$tag->setproperty('content',$content);
#				my $atributos=undef;
#				$tag->setproperty('atributos',$atributos);
#				$listado_html.=$tag->gethtml();
#		
#				#==== Detalle de la Columna O.C.
#				my $content="";
#				my $numero = Std::Numero->new($importe_linea_oc);
#				$content=$numero->FormatoNumero('MONEDA');
#					
#				my $tag = Std::HTMLObject->new();	
#				$tag->setproperty('tipo','celda');
#				$tag->setproperty('name','precio_total' . $x_items);
#				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
#				$tag->setproperty('content',$content);
#				my $atributos=undef;
#				$tag->setproperty('atributos',$atributos);
#				$listado_html.=$tag->gethtml();
#
#				#==== Detalle de la Columna Facturado
#				my $content="";
#				my $numero = Std::Numero->new($importe_facturas);
#				$content=$numero->FormatoNumero('MONEDA');
#					
#				my $tag = Std::HTMLObject->new();	
#				$tag->setproperty('tipo','celda');
#				$tag->setproperty('name','precio_total' . $x_items);
#				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
#				$tag->setproperty('content',$content);
#				my $atributos=undef;
#				$tag->setproperty('atributos',$atributos);
#				$listado_html.=$tag->gethtml();
#
#				#==== Detalle de la Columna Pagado
#				my $content="";
#				my $numero = Std::Numero->new($importe_pagado);
#				$content=$numero->FormatoNumero('MONEDA');
#					
#				my $tag = Std::HTMLObject->new();	
#				$tag->setproperty('tipo','celda');
#				$tag->setproperty('name','precio_total' . $x_items);
#				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
#				$tag->setproperty('content',$content);
#				my $atributos=undef;
#				$tag->setproperty('atributos',$atributos);
#				$listado_html.=$tag->gethtml();
#
#			}
#		else
#			{
#				#==== Detalle de la Columna Precio Unitario
#				my $content="";
#				my $numero = Std::Numero->new($arregloitems->[$x_items]{'precio_unitario'});				
#				$content=$numero->FormatoNumero('MONEDA');
#				my $tag = Std::HTMLObject->new();	
#				$tag->setproperty('tipo','celda');
#				$tag->setproperty('name','precio_unitario' . $x_items);
#				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
#				$tag->setproperty('content',$content);
#				my $atributos=undef;
#				$tag->setproperty('atributos',$atributos);
#				$listado_html.=$tag->gethtml();
#		
#				#==== Detalle de la Columna Unidades
#				my $content="";
#				my $numero = Std::Numero->new($arregloitems->[$x_items]{'cant'});
#				$content=$numero->FormatoNumero();
#					
#				my $tag = Std::HTMLObject->new();	
#				$tag->setproperty('tipo','celda');
#				$tag->setproperty('name','unidades_' . $x_items);
#				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
#				$tag->setproperty('content',$content);
#				my $atributos=undef;
#				$tag->setproperty('atributos',$atributos);
#				$listado_html.=$tag->gethtml();
#		
#				#==== Detalle de la Columna Precio Total
#				my $content="";
#				my $numero = Std::Numero->new($arregloitems->[$x_items]{'precio_total'});
#				$content=$numero->FormatoNumero('MONEDA');
#					
#				my $tag = Std::HTMLObject->new();	
#				$tag->setproperty('tipo','celda');
#				$tag->setproperty('name','precio_total' . $x_items);
#				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
#				$tag->setproperty('content',$content);
#				my $atributos=undef;
#				$tag->setproperty('atributos',$atributos);
#				$listado_html.=$tag->gethtml();
#		
#				#==== Detalle de la Columna Descuento Visible
#				my $content="";
#				my $numero = Std::Numero->new($arregloitems->[$x_items]{'descuento_visible'} / 100);
#				$content=$numero->FormatoNumero('PORCENTAJE');
#					
#				my $tag = Std::HTMLObject->new();	
#				$tag->setproperty('tipo','celda');
#				$tag->setproperty('name','dto_visible' . $x_items);
#				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
#				$tag->setproperty('content',$content);
#				my $atributos=undef;
#				$tag->setproperty('atributos',$atributos);
#				$listado_html.=$tag->gethtml();
#		
#				#==== Detalle de la Columna Descuento Invisible
#				my $content="";
#				my $numero = Std::Numero->new($arregloitems->[$x_items]{'descuento_invisible'} / 100);
#				$content=$numero->FormatoNumero('PORCENTAJE');
#					
#				my $tag = Std::HTMLObject->new();	
#				$tag->setproperty('tipo','celda');
#				$tag->setproperty('name','dto_invisible' . $x_items);
#				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
#				$tag->setproperty('content',$content);
#				my $atributos=undef;
#				$tag->setproperty('atributos',$atributos);
#				$listado_html.=$tag->gethtml();
#			}
#				
#		#==== Detalle de la Columna Proveedor
#		my $content="";
#		if ($action eq "view")
#			{
#			  my $proveedor_aux	= Ope::Prestador->new($object->{'CONEXION'},$arregloitems->[$x_items]{'id_proveedor'});	
#			  $content=$proveedor_aux->getProperty('descripcion');
#			}
#		else
#			{
#	 		    my $proveedor_aux	= Ope::Prestador->new($object->{'CONEXION'});	
#				my $v_combo_proveedores	= $proveedor_aux->GetComboPrestadores($arregloitems->[$x_items]{'id_puerto'},$arregloitems->[$x_items]{'id_item'},$arregloitems->[$x_items]{'id_proveedor'});
#				$content=$v_combo_proveedores->gethtml();
#			}
#			
#		my $tag = Std::HTMLObject->new();	
#		$tag->setproperty('tipo','celda');
#		$tag->setproperty('name','prov_' . $x_items);
#		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
#		$tag->setproperty('content',$content);
#		my $atributos=undef;
#		$tag->setproperty('atributos',$atributos);
#		$listado_html.=$tag->gethtml();
#
#		#==== Detalle de la Columna Acciones
#		my $tag = Std::HTMLObject->new();	
#		$tag->setproperty('tipo','celda');
#		$tag->setproperty('name','acciones_' . $x_items);
#		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
#		$tag->setproperty('content',$object->getBotoneraItem($arregloitems->[$x_items]{'parada'}, $arregloitems->[$x_items]{'linea'}));
#		my $atributos=undef;

#		$tag->setproperty('atributos',$atributos);
#		$listado_html.=$tag->gethtml();			 	
#			
#	   $listado_html .= "</tr>\n";   
#	 }
#
#   #==== Imprimo Fila Final
#   
#   $listado_html .= "</table>\n";
#   
#   return $listado_html, $validaciones;
#}

### GetTablaItemsResumen : No se usa 29/06/2015
# sub GetTablaItemsResumen() {
	# my $object			= shift;
	# my $action			= shift;

	# my $queryst="";
	# $queryst.="SELECT ";
	# $queryst.=" isa_rubros_items.id_rubro 		 				as id_rubro, ";
	# $queryst.=" isa_rubros_items.descripcion 	 				as desc_rubro, ";
	# $queryst.=" isa_sub_rubros_items.id_sub_rubro 				as id_sub_rubro, ";
	# $queryst.=" isa_sub_rubros_items.descripcion				as desc_sub_rubro, ";
	# $queryst.=" isa_items.id_item							 	as id_item, ";
	# $queryst.=" isa_items.descripcion						 	as desc_item, ";
	# $queryst.=" isa_operaciones_items.precio_unitario	as precio_unitario, ";
	# $queryst.=" isa_operaciones_items.cant				as cant, ";
	# $queryst.=" isa_operaciones_items.precio_total		as precio_total, ";
	# $queryst.=" isa_operaciones_items.descuento_invisible as descuento_invisible, ";
	# $queryst.=" isa_operaciones_items.descuento_visible as descuento_visible ";
	# $queryst.="FROM isa_items, isa_rubros_items, isa_sub_rubros_items, isa_operaciones_items ";
	# $queryst.="WHERE isa_items.id_sub_rubro 					= isa_sub_rubros_items.id_sub_rubro ";
	# $queryst.="  AND isa_rubros_items.id_rubro 					= isa_sub_rubros_items.id_rubro ";
	# $queryst.="  AND isa_items.id_estado						= 'OK' ";
	# $queryst.="  AND isa_items.id_item							= isa_operaciones_items.id_item ";
	# $queryst.="  AND isa_operaciones_items.id_operacion = " . $object->getProperty('id_operacion');

	# $queryst.="  ORDER BY desc_rubro, id_rubro, desc_sub_rubro, id_sub_rubro, desc_item, id_item ";

	# my $queryitems		= Std::Query->new($object->{'CONEXION'});
	# $queryitems->querymultiple($queryst);
	# my $arregloitems	= $queryitems->getfilas();
	# my $cantitems   	= $queryitems->getcantfilas();

    # my $listado_html	="";
    # my $validaciones	="";

    # $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width =  \"95%\">\n";

    # my $rubroant="";
    # my $subrubroant="";

	# #==== Header de la Columna Rubro
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_rubro');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	# $tag->setproperty('content','Rubro');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	# #==== Header de la Columna SubRubro
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_subrubro');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	# $tag->setproperty('content','SubRubro');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	# #==== Header de la Columna SubRubro
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_item');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	# $tag->setproperty('content','Item');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	# #==== Header de la Columna Precio Unitario
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_precio_unitario');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	# $tag->setproperty('content','Precio Unitario');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	# #==== Header de la Columna Unidades
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_unidades');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	# $tag->setproperty('content','Unidades');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	# #==== Header de la Columna Precio Total
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_precio_total');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	# $tag->setproperty('content','Precio Total');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	# #==== Header de la Columna Proveedor
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_proveedor');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	# $tag->setproperty('content','Proveedor');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# #$listado_html.=$tag->gethtml();

    # for (my $x_items=0; $x_items<$cantitems; $x_items++)
	 # {
        # $listado_html .= "<tr>\n";

		# my $content_rubro="";
		# my $content_sub_rubro="";

		# if ($arregloitems->[$x_items]{'id_rubro'} ne $rubroant)
			# {
				# $rubroant = $arregloitems->[$x_items]{'id_rubro'};
				# $content_rubro  = $arregloitems->[$x_items]{'desc_rubro'};
			# }

		# if ($arregloitems->[$x_items]{'id_sub_rubro'} ne $subrubroant)
			# {
				# $subrubroant = $arregloitems->[$x_items]{'id_sub_rubro'};
				# $content_sub_rubro  = $arregloitems->[$x_items]{'desc_sub_rubro'};
			# }

		# #==== Detalle de la Columna Rubro
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','rubro_' . $x_items);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		# $tag->setproperty('content',$content_rubro);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		# #==== Detalle de la Columna SubRubro
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','subrubro_' . $x_items);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		# $tag->setproperty('content',$content_sub_rubro);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		# #==== Detalle de la Columna item
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','item_' . $x_items);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		# $tag->setproperty('content',$arregloitems->[$x_items]{'desc_item'});
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		# #==== Detalle de la Columna Precio Unitario
		# my $content="";
		# if ($action eq "view")
			# {
				# my $numero = Std::Numero->new($arregloitems->[$x_items]{'precio_unitario'});
				# $content=$numero->FormatoNumero('MONEDA');
			# }
		# else
			# {
				# my $campoaux = Std::HTMLObject->new();
				# $campoaux->setproperty('tipo','text');
				# $campoaux->setproperty('name','precio_uni_' . $arregloitems->[$x_items]{'id_item'});
				# $campoaux->setproperty('value',$arregloitems->[$x_items]{'precio_unitario'});
				# my $atributos=undef;
				# $atributos->{'size'}='5';
				# $atributos->{'maxlength'}='10';
				# $campoaux->setproperty('atributos',$atributos);
				# $campoaux->setproperty('validacion','decimal');
				# $campoaux->setproperty('nulos','S');
				# $validaciones.= $campoaux->getvalidacionsubmit();
				# $content=$campoaux->gethtml();
			# }
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','precio_unitario' . $x_items);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		# $tag->setproperty('content',$content);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		# #==== Detalle de la Columna Unidades
		# my $content="";
		# if ($action eq "view")
			# {
				# my $numero = Std::Numero->new($arregloitems->[$x_items]{'cant'});
				# $content=$numero->FormatoNumero();
			# }
		# else
			# {
				# my $campoaux = Std::HTMLObject->new();
				# $campoaux->setproperty('tipo','text');
				# $campoaux->setproperty('name','unidades_' . $arregloitems->[$x_items]{'id_item'});
				# $campoaux->setproperty('value',$arregloitems->[$x_items]{'cant'});
				# my $atributos=undef;
				# $atributos->{'size'}='5';
				# $atributos->{'maxlength'}='10';
				# $campoaux->setproperty('atributos',$atributos);
				# $campoaux->setproperty('validacion','decimal');
				# $campoaux->setproperty('nulos','S');
				# $validaciones.= $campoaux->getvalidacionsubmit();
				# $content=$campoaux->gethtml();
			# }

		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','unidades_' . $x_items);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		# $tag->setproperty('content',$content);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		# #==== Detalle de la Columna Precio Total
		# my $content="";
		# if ($action eq "view")
			# {
				# my $numero = Std::Numero->new($arregloitems->[$x_items]{'precio_total'});
				# $content=$numero->FormatoNumero('MONEDA');
			# }
		# else
			# {
				# my $campoaux = Std::HTMLObject->new();
				# $campoaux->setproperty('tipo','text');
				# $campoaux->setproperty('name','precio_total_' . $arregloitems->[$x_items]{'id_item'});
				# $campoaux->setproperty('value',$arregloitems->[$x_items]{'precio_total'});
				# my $atributos=undef;
				# $atributos->{'size'}='5';
				# $atributos->{'maxlength'}='10';
				# $campoaux->setproperty('atributos',$atributos);
				# $campoaux->setproperty('validacion','decimal');
				# $campoaux->setproperty('nulos','S');
				# $validaciones.= $campoaux->getvalidacionsubmit();
				# $content=$campoaux->gethtml();
			# }

		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','precio_total' . $x_items);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		# $tag->setproperty('content',$content);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		# my $content="";
		# if ($action eq "view")
			# {
			  # #my $proveedor_aux	= Ope::Prestador->new($object->{'CONEXION'},$rec_item_operacion->{'id_proveedor'});
			  # #$content=$proveedor_aux->getProperty('descripcion');
			# }
		# else
			# {
				# #==== Detalle de la Columna Proveedor
	 		    # my $proveedor_aux	= Ope::Prestador->new($object->{'CONEXION'});
				# #my $v_combo_proveedores	= $proveedor_aux->GetComboPrestadores($rec_item_operacion->{'id_puerto'},$arregloitems->[$x_items]{'id_item'},$rec_item_operacion->{'id_proveedor'});
				# #$content=$v_combo_proveedores->gethtml();
			# }

		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','prov_' . $x_items);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		# $tag->setproperty('content',$content);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# #$listado_html.=$tag->gethtml();

	   # $listado_html .= "</tr>\n";
	 # }


   # #==== Imprimo Fila Final

   # $listado_html .= "</table>\n";

   # return $listado_html, $validaciones;
# }

sub Proformar {
	my $object = shift;
	my $errores="";

	if ( $object->getProperty('id_estado_actual') ne "BO" )
		{
			$errores.="La operación " . $object->getProperty('id_operacion') . " no se puede proformar.<br>";
			return $errores;
		}

	#=======================================
	# Grabo el nuevo Estado de la Operación
	#=======================================
	$object->GraboEstadoOperacion('PR');

	return;
}

sub Nominar {
	my $object 				= shift;
	my $nro_ext_operacion 	= shift;
	my $errores="";

	$Std::Config::debugging_digikol->ShowOnDebug( 'NOMINAR : Estado actual' . $object->getProperty('id_estado_actual') . ' ....');
	if ( $object->getProperty('id_estado_actual') ne "PR" )
		{
			$errores.="La operación " . $object->getProperty('id_operacion') . " no se puede nominar.<br>";
			return $errores;
		}
	
	if ( length($nro_ext_operacion) != 6 )
		{
			$errores.="La operación " . $object->getProperty('id_operacion') . " debe tener 6 caracteres.<br>";
			return $errores;
		}		
	
	#===========================================
	#  Valido que el nro externo no esté asignado ya.
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= " SELECT 'Y' existe_nro ";
	$txtconsulta .= " FROM isa_operaciones_cab ";
	###$txtconsulta .= " WHERE nro_ext_operacion 	=  '" . $nro_ext_operacion . "' and id_sucursal = " . $object->getProperty('id_sucursal');
	$txtconsulta .= " WHERE nro_ext_operacion 	=  '" . $nro_ext_operacion . "'";

	my $nro_ext_rec  = $query->queryrecord($txtconsulta);
    my $nro_ext_duplicado = $nro_ext_rec->{'existe_nro'};
	if ( $nro_ext_duplicado eq "Y" )
		{
			$errores.="La operación " . $nro_ext_operacion . " ya existe. No se puede nominar.<br>";
			return $errores;
		}	
		
		#===========================================
	#  Valido que el codigo de clasificación esté dado de alta en Tango
	#===========================================
	my $sucursal_aux = Ope::Sucursal->new(  $object->{'CONEXION'} , $object->getProperty('id_sucursal'));
	
	$txtconsulta 	= " SELECT 'Y' existe_nro ";
	$txtconsulta .= " FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaoperaciones ;
	$txtconsulta .= " WHERE COD_CLASIF 	=  '" . $nro_ext_operacion . "' ";

	my $nro_ext_rec  = $query->queryrecord($txtconsulta);
    my $codgva81 = $nro_ext_rec->{'existe_nro'};
	if ( !$codgva81)
	{
		$errores.="La operación " . $nro_ext_operacion . " No existe en Tango. No se puede nominar.<br>";
		return $errores;
	}		
										 
	#===========================================
	# Asigno el Número de Operación
	#===========================================
	$txtconsulta  = "UPDATE isa_operaciones_cab";
	$txtconsulta .= " SET nro_ext_operacion	= '" . $nro_ext_operacion . "' ";
	$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');

	$query->ejecuta($txtconsulta);

	$object->setProperty('nro_ext_operacion', $nro_ext_operacion );
	
	#=======================================
	# Grabo el nuevo Estado de la Operación
	#=======================================
	$object->GraboEstadoOperacion('NO');

	return;
}

sub Submitted {
	my $object 				= shift;
	my $fecha_da		 	= shift;
	my $nro_courier			= shift;
	my $errores="";

	my $mando_mail = 'Y';
	$Std::Config::debugging_digikol->ShowOnDebug('Submitted: Estado -> ' .$object->getProperty('id_estado_actual') . ' - <br> ');
	
	if ( $object->getProperty('id_estado_actual') ne "OC"  and $object->getProperty('id_estado_actual') ne "CE" )
		{
			$errores.="La operación " . $object->getProperty('id_operacion') . " no se puede Submitir.<br>";
			return $errores;
		}
		
	if ( $object->getProperty('id_estado_actual') eq "CE" )
		{ $mando_mail = 'N'; }
			
	#===========================================
	# Asigno campos del cierre.
	#===========================================
	my $obj_fecha_da_sent = Std::Fecha->new($fecha_da);
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE isa_operaciones_cab";
	$txtconsulta .= " SET fecha_da_sent	= '" . $obj_fecha_da_sent->getFecha('DB') . "' ";
	$txtconsulta .= " , nro_courier	= '" . $nro_courier . "' ";
	$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');

	$query->ejecuta($txtconsulta);
	
	$object->setProperty('nro_courier', $nro_courier);

	#=======================================
	# Grabo el nuevo Estado de la Operación
	#=======================================
	$Std::Config::debugging_digikol->ShowOnDebug('Submitted: Valor Mando Mail -> ' . $mando_mail . ' - <br> ');
	$object->GraboEstadoOperacion('SB');
	if ( $mando_mail eq 'Y')
		 { $object->mandoMailSubmitted();}

	return;
}
sub mandoMailSubmitted()
{
	my $object				= shift;
	
	
	my $buqueaux 		= Ope::Buque->new($object->{'CONEXION'}, $object->getProperty('id_buque'));
	my $documentosaux  	= Ope::Documento->new($object->{'CONEXION'});
	$Std::Config::debugging_digikol->ShowOnDebug('OpeListado.pm - mandoMailSubmitted  => ' . 
									 $object->getProperty('id_operacion') . ' <br>');
	$documentosaux->setProperty('id_operacion', $object->getProperty('id_operacion'));
	
	(my $arregloImagenes, my $cantimagenes) = $documentosaux->getDatosDocumentos('OPERACION');
	
	my $mail = 'receivable@isa-agents.com.ar';									   
	if ($object->{'id_sucursal'} eq '7' || $object->{'id_sucursal'} eq '10'){
		$mail = 'receivable@navijetagents.com.ar';
	}
	
	my %mail = (
         from => 'disbursements@isa-agents.com.ar',
         to => $mail,
		 subject => 'Vessel Submitted :  ' . $buqueaux->getProperty('nombre'),
    );
	
	my $usuario = Seg::Usuario->new($object->{'CONEXION'});
	$usuario->getsesion();

	my $fecha_salida = $object->getFechaPartida(); 

	my $fecha_inicial = Std::Fecha->new($fecha_salida, '%d-%m-%Y');

	# Obtener la fecha actual
	my $fecha_actual = Std::Fecha->new();

	# Calcular la diferencia en días
	my $diferencia_dias = $fecha_actual->restofecha($fecha_inicial);

	my $message = "\nDear Sir\/Madam, \n\n\Operation: " 
					.  $object->getProperty('nro_ext_operacion') 	. "\n"
					.  "DHL " . $object->getProperty('nro_courier') . "\n"
					.  "User:  ".$usuario->getProperty('id_usuario')."  \n" 
					.  "Days:  ".$diferencia_dias."  \n" 
					.  "\nFiles:  \n" ;
	my $url_archivo = $Std::Config::url_isa . "imagenes/ar";				
	if ( $cantimagenes )
	{
		for (my $x_items=0; $x_items<$cantimagenes; $x_items++)
		{
			my $new_path = Ope::Documento->getImgRoute($arregloImagenes->[$x_items]{'id_imagen'});
			
			##print "---".$new_path;
			my $archivo= $Cmp::Config::dirimagenes_ar . "/" . $new_path . "/" . $arregloImagenes->[$x_items]{'id_imagen'} . "." . $Ope::Config::ext_img;
			my $path;
			my $url;

			if (-e $archivo) {
				$url = $url_archivo .  "/" . $new_path . $arregloImagenes->[$x_items]{'id_imagen'} . "." . $Ope::Config::ext_img;
			} else {
				$url = $Cmp::Config::url_img_isauyapps . "/" . $new_path .  $arregloImagenes->[$x_items]{'id_imagen'} . "." . $Ope::Config::ext_img;
			}
			

			$message .= "\n" . $arregloImagenes->[$x_items]{'observaciones'} . "(" . 
						$arregloImagenes->[$x_items]{'id_imagen'}  . ") "  .   $url . "\n " ;
					
		}
	}				
	

$mail{body} = <<END_OF_BODY;
$message
$mail{body}
END_OF_BODY


$mail{Smtp} = '10.32.2.4';
sendmail(%mail) || print "Error: $Mail::Sendmail::error\n";

} 

sub mandoMailOc()
{
	my $object				= shift;
	
	
	my $buqueaux 		= Ope::Buque->new($object->{'CONEXION'}, $object->getProperty('id_buque'));
	my $obj_cliente 	= Ope::Cliente->new($object->{'CONEXION'},$object->{'id_sucursal'} , $object->{'id_cliente'});
	
	$Std::Config::debugging_digikol->ShowOnDebug('OpeListado.pm - mandoMailOc  => ' . 
									 $object->getProperty('id_operacion') . ' <br>');
	
	my $mail = 'receivable@isa-agents.com.ar';
	
 
	if ($object->{'id_sucursal'} eq '7' || $object->{'id_sucursal'} eq '10'){
		$mail = 'receivable@navijetagents.com.ar';
	}
	
	my %mail = (
         from => 'disbursements@isa-agents.com.ar',
         to => $mail,
		 ###cc => 'mdimenna@isa-agents.com.ar',
		 subject => 'OC emitidas: '.$object->getProperty('nro_ext_operacion').' - ' . $buqueaux->getProperty('nombre') . ' - '.  $obj_cliente->getProperty('descripcion'),
    );
	
	(my $arregloitems, my $cantitems )= $object->GetAllItemsProformaCliente();

	my $resultado = $object->listoProformaClienteExcel($arregloitems, $cantitems, '1', '');		
	
	my $file = $Ope::Config::dirarchivosexcel  . $resultado;
	
	(my $arreglopuertos, my $cantpuertos, my $txt_errores)	= $object->GetDatosPuertosOperacion();

	my $mensaje;
	
	my $operador;
	
	if ($object->getProperty('id_usuario_ope')){
		$operador = $object->getProperty('id_usuario_ope');
	}else{
		$operador = "No asignado";

	}
	
	my $usuario = Seg::Usuario->new($object->{'CONEXION'});
	$usuario->getsesion();

	$mensaje .= "\nUsuario OC emitidas: ".$usuario->getProperty('id_usuario')." ";
	$mensaje .= "\nOperador: ".$operador." ";
	
	for (my $x=0; $x<$cantpuertos; $x++){
		
		my $total = 0;
		my $numero;
		if ($cantpuertos > 1){
			$numero = Std::Numero->new($object->getProperty('total_proforma_'.$arreglopuertos->[$x]{'id_puerto'}));
		}else{
			$numero = Std::Numero->new($object->getProperty('total_proforma_mail'));
		}
		my $content= $numero->FormatoNumero('MONEDA');
		
		$mensaje .= "\n\nPuerto: ".$arreglopuertos->[$x]{'puerto'}."";
		$mensaje .= "\nFecha Entrada: ".$arreglopuertos->[$x]{'entrada_real'}."";
		$mensaje .= "\nFecha Salida: ".$arreglopuertos->[$x]{'salida_real'}."";
		$mensaje .= "\nTotal Puerto: ".$content." ";

	} 
	
	my $boundary = "====" . time() . "====";
	$mail{'content-type'} = "multipart/mixed; boundary=\"$boundary\"";

	my $message = $mensaje;

	
	my $p_file_name = 'Proforma_ope_'.$object->getProperty('nro_ext_operacion').'.xlsx';
	$Std::Config::debugging_digikol->ShowOnDebug('FILE: ' . $file . '<br>');
	open (F, $file) or die "Cannot read $file: $!";
	binmode F; undef $/;
	$mail{body} = encode_base64(<F>);
	close F;

	$boundary = '--'.$boundary;
$mail{body} = <<END_OF_BODY;
$boundary
Content-Type: text/plain; charset="iso-8859-1"
Content-Transfer-Encoding: quoted-printable
$message
$boundary
Content-Type: application/vnd.ms-excel; name="p_file_name"
Content-Disposition: attachment; filename="$p_file_name"
Content-Transfer-Encoding: base64

$mail{body};
$boundary--
END_OF_BODY


$mail{Smtp} = '10.32.2.4';
sendmail(%mail) || print "Error: $Mail::Sendmail::error\n";
}  

sub CambioEstadoOc {

	my $object 				= shift;
	my $errores="";

	
	$Std::Config::debugging_digikol->ShowOnDebug('Submitted: Estado -> ' .$object->getProperty('id_estado_actual') . ' - <br> ');
	
	if ( $object->getProperty('id_estado_actual') ne "SB" )
		{
			$errores.="La operación " . $object->getProperty('id_operacion') . " no se puede volver a OC emitidas.<br>";
			return $errores;
		}
		
	#=======================================
	# Grabo el nuevo Estado de la Operación
	#=======================================
	$object->GraboEstadoOperacion('OC');

	return;

}

sub listoProformaClienteExcel{

	my $object			= shift;
	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	my $tipo_proforma	= shift;
	my $cb_banco		= shift;
	my $cb_encabezado	= shift;					   
	
	my $file_name = "ProformaCliente_" . $$ . ".xlsx";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/generarProformaCliente_.log ";
		
	# Creo el Archivo Excel  
	# Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	my $workbook  = Excel::Writer::XLSX->new($archivo);
	my $worksheet = $workbook->add_worksheet();

	# Set the column width for columns 1, 2, 3 and 4
	$worksheet->set_column(0, 0,40);
	$worksheet->set_column(1, 1, 22);
	$worksheet->set_column(2, 2, 22);
	$worksheet->set_column(3, 3, 22);
	$worksheet->set_column(4, 4, 22);
	

	# Agrego el Encabezado
	# Create a format for the column headings
	my $header = $workbook->add_format();
	$header->set_bold();
	$header->set_size(10);
	$header->set_border(2);
	$header->set_align('center');
	$header->set_border_color('black');
	$header->set_color('white');
	$header->set_bg_color('#2F75B5');

	# Agrego el Encabezado
	# Creo formato blanco sobre blanco para el id_cotizacion - lfs
	my $formato_id_operacion = $workbook->add_format();
	$formato_id_operacion->set_size(8);
	$formato_id_operacion->set_align('center');
	$formato_id_operacion->set_color('white');
	
	# Agrego el Encabezado
	# Create a format for the column headings
	my $headerLeft = $workbook->add_format();
	$headerLeft->set_bold();
	$headerLeft->set_size(10);
	$headerLeft->set_border(2);
	$headerLeft->set_align('left');
	$headerLeft->set_border_color('black');
	$headerLeft->set_color('white');
	$headerLeft->set_bg_color('#2F75B5');
	
	# Agrego el Encabezado
	# Create a format for the column headings
	my $headerRight = $workbook->add_format();
	$headerRight->set_bold();
	$headerRight->set_size(10);
	$headerRight->set_border(2);
	$headerRight->set_align('right');
	$headerRight->set_border_color('black');
	$headerRight->set_color('white');
	$headerRight->set_bg_color('#2F75B5');
	
	# Agrego el Encabezado
	# Create a format for the column headings
	my $headerLeftDark = $workbook->add_format();
	$headerLeftDark->set_bold();
	$headerLeftDark->set_size(10);
	$headerLeftDark->set_border(2);
	$headerLeftDark->set_align('left');
	$headerLeftDark->set_border_color('black');
	$headerLeftDark->set_color('white');
	$headerLeftDark->set_bg_color('#1f4e78');
	
	# Agrego el Encabezado
	# Create a format for the column headings
	my $headerRightDark = $workbook->add_format();
	$headerRightDark->set_bold();
	$headerRightDark->set_size(10);
	$headerRightDark->set_border(2);
	$headerRightDark->set_align('right');
	$headerRightDark->set_border_color('black');
	$headerRightDark->set_color('white');
	$headerRightDark->set_bg_color('#1f4e78');

    # Create a format for the stock price
    my $f_text = $workbook->add_format();
    $f_text->set_size(10);
    $f_text->set_align('left');
	$f_text->set_border(1);
	$f_text->set_border_color('black');

	# Create a format for the stock price
    my $formato_texto = $workbook->add_format();
	$formato_texto->set_bold();
    $formato_texto->set_size(10);
    $formato_texto->set_align('left');
	$formato_texto->set_border(1);
	$formato_texto->set_border_color('black');
	
	# Create a format for info puerto
    my $fmt_txtCeleste = $workbook->add_format();
	$fmt_txtCeleste->set_bold();
    $fmt_txtCeleste->set_size(10);
    $fmt_txtCeleste->set_align('center');
	$fmt_txtCeleste->set_border(1);
	$fmt_txtCeleste->set_border_color('black');
	$fmt_txtCeleste->set_bg_color('#DDEBF7');
	
	# Create a format for the stock price
	my $f_priceCeleste = $workbook->add_format();
	$f_priceCeleste->set_bold();
	$f_priceCeleste->set_size(10);
	$f_priceCeleste->set_align('center');
	##$f_price->set_num_format('0.00');
	$f_priceCeleste->set_num_format('#,##0');
	$f_priceCeleste->set_border(1);
	$f_priceCeleste->set_border_color('black');
	$f_priceCeleste->set_bg_color('#DDEBF7');
	
	my $headerRedLeft = $workbook->add_format();
	$headerRedLeft->set_bold();
	$headerRedLeft->set_size(10);
	$headerRedLeft->set_border(2);
	$headerRedLeft->set_align('top');
	$headerRedLeft->set_align('left');
	$headerRedLeft->set_text_wrap();
	$headerRedLeft->set_border_color('black');
	$headerRedLeft->set_color('white');
	##$headerBlueLeft->set_bg_color('#2F75B5');
	$headerRedLeft->set_bg_color('red');
	
	
	# Create a format for the stock price
    my $formato_disclaimer = $workbook->add_format();
	$formato_disclaimer->set_size(7);
    $formato_disclaimer->set_align('justify');
	$formato_disclaimer->set_border(0);
	$formato_disclaimer->set_text_wrap();
	
	# Create a format for the stock price
    my $formato_vacio = $workbook->add_format();
	$formato_vacio->set_bold();
    $formato_vacio->set_size(10);
    $formato_vacio->set_align('left');
	$formato_vacio->set_border(0);


    # Create a format for the stock volume
    my $f_date = $workbook->add_format();
    $f_date->set_size(10);
    $f_date->set_align('left');
    $f_date->set_num_format('dd.mm.yyyy');
	$f_date->set_border(1);
	$f_date->set_border_color('black');
	
	# Create a format for the stock price
	my $f_price = $workbook->add_format();
	$f_price->set_size(10);
	$f_price->set_align('center');
	##$f_price->set_num_format('0.00');
	$f_price->set_num_format('#,##0');
	$f_price->set_border(1);
	$f_price->set_border_color('black');
	
	# Create a format for the stock price
    my $fmt_NroCeleste = $workbook->add_format();
	$fmt_NroCeleste->set_bold();
    $fmt_NroCeleste->set_size(10);
    $fmt_NroCeleste->set_align('center');
	$fmt_NroCeleste->set_num_format('#,##0');
	$fmt_NroCeleste->set_border(1);
	$fmt_NroCeleste->set_border_color('black');
	$fmt_NroCeleste->set_bg_color('#DDEBF7');

	# Create a format for the stock price
	my $f_price_bold = $workbook->add_format();
	$f_price_bold->set_bold();
	$f_price_bold->set_size(10);
	$f_price_bold->set_align('center');
	##$f_price->set_num_format('0.00');
	$f_price_bold->set_num_format('#,##0');
	$f_price_bold->set_border(1);
	$f_price_bold->set_border_color('black');
		
	# Create a format for the stock price
    my $f_date_head = $workbook->add_format();
    $f_date_head->set_bold();
    $f_date_head->set_size(10);
    $f_date_head->set_align('left');
    $f_date_head->set_num_format('dd.mm.yyyy');
	$f_date_head->set_border(2);
	$f_date_head->set_border_color('black');
	$f_date_head->set_bg_color('silver');
	

	my $dias_puerto = 0;
	my $arreglo_puerto;
	my $puerto = "";
	my $terminal = "";
	
	$worksheet->set_paper(9);
	##$worksheet->set_margin_right(0.18);
	##$worksheet->set_margin_right(0.18);
	$worksheet->set_margin_left(1);
	$worksheet->print_area( 'A5:D75' );
	$worksheet->fit_to_pages(1,1);
	
	(my $arreglopuertos, my $cantpuertos, my $errores) = $object->GetDatosPuertosOperacion('','');
	
	my $letra;
	my $footer_size;
	
	if ($cantpuertos eq 1){
		$letra = 'B';
		$footer_size = '0.103';
	}elsif ($cantpuertos eq 2){
		$letra = 'C';
		$footer_size = '0.140';
	}elsif ($cantpuertos eq 3){
		$letra = 'D';
		$footer_size = '0.175';
	}elsif ($cantpuertos eq 4){
		$letra = 'E';
		$footer_size = '0.210';
	}elsif ($cantpuertos eq 5){
		$letra = 'F';
		$footer_size = '0.245';
	}elsif ($cantpuertos eq 6){
		$letra = 'G';
		$footer_size = '0.280';
	}elsif ($cantpuertos eq 7){
		$letra = 'H';
		$footer_size = '0.315';
	}else{
		$letra = 'A';
		$footer_size = '0.103';
	}
	
	
	##.$cantpuertos
	## Inserto logo de ISA
	if ( $cb_encabezado ) { 	
		$worksheet->insert_image($letra.'3', $Std::Config::unidad_disco.'/Servidor/isa/public_html/share/grafs/logo_isa_1020x1020.png',0,0,0.5,0.5);
	}else {  
		$worksheet->set_header(
			'&L&[Picture]',
			undef, # If you don't want to change the margin.
			{
				image_left   => '/Servidor/isa/public_html/share/grafs/membreteISA_new.png'
			
			}
		);
	}
 
 	
	$worksheet->hide_gridlines(2);
	##$worksheet->insert_image('A1', $Std::Config::unidad_disco . '/Servidor/isa/public_html/share/grafs/logoisa.jpg',30,0);
	##seteo la linea donde va el id_operacion y corri una linea para abajo la linea de vessell
	my $id_operacion_line = 10;
	my $head_line = 11;
	
	my $conexionbd = Std::BD->conecto(); 
		
	my $buque	= Ope::Buque->new($conexionbd->conexion(), $object->getProperty('id_buque'));
	if ( !$buque->getProperty('id_buque'))
		{$buque->getDatosBuqueCotizacion($object->getProperty('id_operacion'));}
			

	
	## Agrego el id de operación para luego mostrarlo en blanco sobre blanco
	my $id_operacion = $object->getProperty('id_operacion');
	
	for ( my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
	{
		
		 $Std::Config::debugging_digikol->ShowOnDebug('ArregloPuerto -- Puerto' . $arreglopuertos->[$x_puertos]{'puerto'} . '<br>'); 
		 # Calculo Cantidad de Dias en el puerto
         $arreglo_puerto->[$x_puertos]{'fecha_ingreso'} = 	Std::Fecha->new($arreglopuertos->[$x_puertos]->{'entrada_real'}); 
         $arreglo_puerto->[$x_puertos]{'fecha_salida'}  = 	Std::Fecha->new($arreglopuertos->[$x_puertos]->{'salida_real'}); 
						
		 $dias_puerto = $arreglo_puerto->[$x_puertos]{'fecha_salida'}->restofecha($arreglo_puerto->[$x_puertos]{'fecha_ingreso'});
		 if ( !$dias_puerto )
		 {
			 $arreglo_puerto->[$x_puertos]{'dias_puerto'}   =  1 . ' day';
		 } else {	
			$arreglo_puerto->[$x_puertos]{'dias_puerto'}   =  $dias_puerto + 1  . ' days';
		 };
		 ### Puerto
		 $puerto = $arreglopuertos->[$x_puertos]{'puerto'};
		 if ( !$puerto )
			{
				$puerto = " ";
			}	
		 $arreglo_puerto->[$x_puertos]{'puerto'}	  	  = $puerto;
		 ### Terminal
		 $terminal = $arreglopuertos->[$x_puertos]{'terminal'};
		 if ( !$terminal )
		 {
			$terminal = " ";
		 }	
		 $arreglo_puerto->[$x_puertos]{'terminal'}	 = $terminal;
		 $arreglo_puerto->[$x_puertos]{'currency'}	 = 'USD';
	}
	
	
	# ### Pongo el id_operacion en blanco sobre blanco	
	
	$worksheet->write($id_operacion_line, 0,$id_operacion, $formato_id_operacion);
	
	# ### Imprimo Vessel	

	$worksheet->write($head_line, 0,'VESSEL', $header);
	 for ( my $i= 0; $i<$cantpuertos;$i++)
		 {$worksheet->write($head_line, $i + 1, $buque->getProperty('nombre'), $fmt_txtCeleste);}
	 $head_line ++;
	# ### Imprimo Port
	 $worksheet->write($head_line, 0,'PORT', $formato_texto);
	 for ( my $i= 0; $i<$cantpuertos;$i++)
		 {$worksheet->write($head_line, $i + 1 , $arreglo_puerto->[$i]{'puerto'}, $fmt_txtCeleste);}	
	 $head_line ++;	
	# ### Imprimo Berth
	 $worksheet->write($head_line, 0,'BERTH', $formato_texto);
	 for ( my $i= 0; $i<$cantpuertos;$i++)
		 {$worksheet->write($head_line, $i + 1, $arreglo_puerto->[$i]{'terminal'}, $fmt_txtCeleste);}	
	 $head_line ++;	
	# ### Imprimo Permanence
	 $worksheet->write($head_line, 0,'PERMANENCY', $formato_texto);
	 for ( my $i= 0; $i<$cantpuertos;$i++)
		 {$worksheet->write($head_line, $i + 1, $arreglo_puerto->[$i]{'dias_puerto'}, $fmt_txtCeleste);}	
	 $head_line ++;	
	 ### Imprimo Currency
	 $worksheet->write($head_line, 0,'CURRENCY', $formato_texto);
	 for ( my $i= 0; $i<$cantpuertos;$i++)
		 {$worksheet->write($head_line, $i + 1, $arreglo_puerto->[$i]{'currency'}, $fmt_txtCeleste);}		


	$head_line = $head_line + 1;	
	
	$worksheet->write($head_line, 0, 'ITEM ',	$header);
	for ( my $i= 0; $i<$cantpuertos;$i++)
		{$worksheet->write($head_line, $i + 1,  'AMOUNT',	$header);}		
	$head_line ++;	
	
	my $linea= 0;
	my $col	 = 0;
	my $item_ant 	= 1;
	my $flag 		= 0;
	my $arreglo_prof;
	my $arreglo_tot_puerto;
	my $arreglo_desc_puerto;
	my $total_proforma 		= 0.00;
	my $total_descuentos 	= 0.00;
	my $importe_linea		= 0.00;
	
	for (my $x_operaciones=0; $x_operaciones <= $cantoperaciones; $x_operaciones++)
	{
	
		if (!$flag)
		{
			$flag = 1;
			$item_ant = $arreglo_listado->[$x_operaciones]{'id_item'};
			$arreglo_listado->[$x_operaciones]{'desc_item'} =~ tr/A-Z/a-z/;
			$arreglo_prof->[$linea]{'item'}  		=  ucfirst($arreglo_listado->[$x_operaciones]{'desc_item'});
			$arreglo_prof->[$linea]{'id_item'}  	= $arreglo_listado->[$x_operaciones]{'id_item'};
			
		}
		
		if ( $arreglo_listado->[$x_operaciones]{'id_item'} ne $item_ant)
		{
			$Std::Config::debugging_digikol->ShowOnDebug('  ITEM ANT EN IF :  ' . $item_ant  . '<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('  ITEM NUEVO :  ' . $arreglo_listado->[$x_operaciones]{'id_item'}  . '<br>');
			### Completo las otras columnas con 0s
			if ( $col < $cantpuertos )
			{
				for ( my $i = $col; $i < $cantpuertos; $i++)
				{
					$arreglo_prof->[$linea]{'' . $arreglo_puerto->[$i]{'parada'} . ''} 	=  0;
				}
			}		
			$linea ++;
			$col = 0;
			$item_ant						 		=  $arreglo_listado->[$x_operaciones]{'id_item'};
			$arreglo_listado->[$x_operaciones]{'desc_item'} =~ tr/A-Z/a-z/;
			$arreglo_prof->[$linea]{'item'}  		=  ucfirst($arreglo_listado->[$x_operaciones]{'desc_item'});
			$arreglo_prof->[$linea]{'id_item'}  	= $arreglo_listado->[$x_operaciones]{'id_item'};
			
			$Std::Config::debugging_digikol->ShowOnDebug('  ITEM NUEVO :  ' . 
							ucfirst($arreglo_listado->[$x_operaciones]{'desc_item'})  . '<br>')
		}
		
		$importe_linea = $arreglo_listado->[$x_operaciones]{'precio_neto_cotiz'};
		if ( !$tipo_proforma)
		{
			## Proforma Bruta - Con línea de descuentos.
			if ( $arreglo_listado->[$x_operaciones]{'precio_bruto_total'})
				{$importe_linea = $arreglo_listado->[$x_operaciones]{'precio_bruto_total'};}
		}
		$Std::Config::debugging_digikol->ShowOnDebug('  EN TABLA PARADA  -->  :  ' .	
									$arreglo_listado->[$x_operaciones]{'parada'}  . '<br>');
		$arreglo_prof->[$linea]{'' . $arreglo_listado->[$x_operaciones]{'parada'} . ''} 	=  	
									$arreglo_prof->[$linea]{'' . $arreglo_listado->[$x_operaciones]{'parada'} . ''}  + $importe_linea;
		$arreglo_tot_puerto->{'' . 	$arreglo_listado->[$x_operaciones]{'parada'} . ''} 		= 
												$arreglo_tot_puerto->{'' . 	$arreglo_listado->[$x_operaciones]{'parada'} . ''}	
												+ $importe_linea;
		$arreglo_desc_puerto->{'' . 	$arreglo_listado->[$x_operaciones]{'parada'} . ''} 		= 
										$arreglo_desc_puerto->{'' . 	$arreglo_listado->[$x_operaciones]{'parada'} . ''}	+ 
																					$arreglo_listado->[$x_operaciones]{'descuento_ac'};
		if ( !$tipo_proforma)
		{	
			$total_proforma		= $total_proforma 	+ 	$importe_linea - $arreglo_listado->[$x_operaciones]{'descuento_ac'};	
		} else {
			$total_proforma		= $total_proforma 	+ 	$importe_linea ;	
		}	
		$Std::Config::debugging_digikol->ShowOnDebug('  Importe Parada :  ' . 
											$arreglo_prof->[$linea]{'' . $arreglo_listado->[$x_operaciones]{'parada'} . ''}   . '<br>');
		$col = $col + 1;
	}
	

	my $cotiz = '';
	$Std::Config::debugging_digikol->ShowOnDebug('  --------------------------------------------------------------- <br>  '); 
	$Std::Config::debugging_digikol->ShowOnDebug('  CANT. PUERTOS -->  ' . $cantpuertos . '<br>'); 										 
	
	for (my $x_lin=0; $x_lin < $linea; $x_lin++)
	{
		
		$worksheet->write($head_line, 0,$arreglo_prof->[$x_lin]{'item'}		, $formato_texto);
		for ( my $col = 1; $col<=$cantpuertos; $col++ )
		{
			$Std::Config::debugging_digikol->ShowOnDebug('ITEM:  ' . $arreglo_prof->[$x_lin]{'item'} . '<br>  ');
			$Std::Config::debugging_digikol->ShowOnDebug('VALOR:  ' . 
								$arreglo_prof->[$x_lin]{'' . $arreglopuertos->[$col-1]{'parada'} . ''} . ' *** <br>  ');
			if ( !$arreglo_prof->[$x_lin]{'' . $arreglopuertos->[$col-1]{'parada'} . ''} or 
						$arreglo_prof->[$x_lin]{'' . $arreglopuertos->[$col-1]{'parada'} . ''} eq '.00000000')
				{
					$Std::Config::debugging_digikol->ShowOnDebug('ID_ITEM :  ' . $arreglo_prof->[$x_lin]{'id_item'}   .  '<br>  ');
					
					if ($arreglo_prof->[$x_lin]{'id_item'} eq $Ope::Config::items_especiales->{'TOWAGE_UPRIVER'} and
							($arreglopuertos->[$col-1]{'id_puerto'} eq $Ope::Config::puertos->{'SAN_LORENZO'} or	
								$arreglopuertos->[$col-1]{'id_puerto'} eq $Ope::Config::puertos->{'SAN_LORENZO_TIMBUES'}))
					{	
						$cotiz = 'sub terminal';
					} else {				
						$cotiz = '--';
					}	
				} else {
					$cotiz = $arreglo_prof->[$x_lin]{'' . $arreglopuertos->[$col-1]{'parada'} . ''};
				} 
			$Std::Config::debugging_digikol->ShowOnDebug('Valor columna :' . $cotiz .  '<br>  ');	
			$worksheet->write($head_line, $col, $cotiz , 	$f_price);
		}	
		 ## fin for columnas
		$head_line += 1;
	}
	
	## Línea de descuento
	if ( !$tipo_proforma )
	{
		$worksheet->write($head_line, 0,'SPECIAL DISCOUNT IF APPOINTED AS FULL AGENTS', $headerLeft);
		for ( my $col=1; $col<=$cantpuertos; $col++ )
		{
			##$Std::Config::debugging_digikol->ShowOnDebug('  EN DESCUENTO PARADA  -->  :  ' .	 $arreglo_listado->[$col-1]{'parada'}  . '<br>');
			my $cel = $col-1;
			$worksheet->write($head_line, $col, $arreglo_desc_puerto->{'' . $arreglopuertos->[$col-1]{'parada'} . ''} * -1  , 	$f_priceCeleste);
		}	
	}	
	## Subtotal
	if ($cantpuertos > 1)
	{
		$head_line += 1;
		$worksheet->write($head_line, 0,'SUBTOTAL', $headerRight);
		for ( my $col=1; $col<=$cantpuertos; $col++ )
		{
			if ( !$tipo_proforma ){
				$worksheet->write($head_line, $col, $arreglo_tot_puerto->{'' . 	$arreglopuertos->[$col-1]{'parada'} . ''} - $arreglo_desc_puerto->{'' . 	$col . ''} , 
																				$f_price_bold);
			} else {
				$worksheet->write($head_line, $col, $arreglo_tot_puerto->{'' . 	$arreglopuertos->[$col-1]{'parada'} . ''},	$f_price_bold);
				$object->setProperty('total_proforma_'.$arreglopuertos->[$col-1]{'id_puerto'}, $arreglo_tot_puerto->{'' . 	$arreglopuertos->[$col-1]{'parada'} . ''});
			}	
		}
	}	
	$head_line += 1;	
	##$head_line += 1;
	$worksheet->write($head_line, 0, 'TOTAL'			, $headerRightDark);
	if ( $cantpuertos > 1 )
	{
		$worksheet->merge_range($head_line, 1 , $head_line, $cantpuertos, $total_proforma	, $f_price_bold);
	} else {
		$worksheet->write($head_line, 1,  $total_proforma	, $f_price_bold);
		$object->setProperty('total_proforma_mail', $total_proforma);
		
	}	
	
	if ( $cb_banco )
	{ 
		my $texto_final = "In order to avoid double income taxation on gross freight, which is equivalent to aproximate 3.5 pct, ";
		$texto_final .= "you must provide us with a tax affidavit. Please let us know if you need assitance on this.";
	
		my $queryst ="";
		$queryst.=" SELECT *";
		$queryst.=" FROM isa_sucursales_bancos ";
		$queryst.=" WHERE id_sucursal = " . $object->getProperty('id_sucursal') ;
		$queryst.="   AND xdefault = 'S' ";
		$Std::Config::debugging_digikol->ShowOnDebug('Consulta banco :  -> ' . $queryst . "<br> ");
		my $queryb	= Std::Query->new($conexionbd->conexion());
		my $query_rec     = $queryb->queryrecord($queryst);
		
		
		#$head_line += 1;
		# $worksheet->merge_range( $head_line, 0, $head_line, $cantpuertos, 'Savings if appointing ISA', $headerLeft );
		$head_line += 2;
		$worksheet->merge_range( $head_line, 0, $head_line, $cantpuertos, 'Our bank account', $formato_texto );
		$head_line += 1;
		$worksheet->merge_range( $head_line, 0, $head_line, $cantpuertos, 	$query_rec->{'banco'} .	' ' . 
																			$query_rec->{'bk_direccion'} .	' / ' .
																			$query_rec->{'bk_estado'} .	', ' .
																			$query_rec->{'bk_cp'} , $formato_texto );
		$head_line += 1;
		$worksheet->merge_range( $head_line, 0, $head_line, $cantpuertos, 	'ABA: ' . $query_rec->{'ABA'} .	' / SWIFT: ' .
																			$query_rec->{'swift'} .	' / ACCOUNT NO:' .
																			$query_rec->{'nro_cuenta'} , $formato_texto );
		$head_line += 1;
		$worksheet->merge_range( $head_line, 0, $head_line, $cantpuertos, 	'BENEFICIARY: ' . $query_rec->{'beneficiario'}  , $formato_texto );
		$head_line += 1;
		$worksheet->merge_range( $head_line, 0, $head_line + 4, $cantpuertos, 	$texto_final  , $headerRedLeft );
	}	
	$head_line += 5;
	$worksheet->merge_range( $head_line,  0 , $head_line + 4, $cantpuertos, $Ope::Config::txt_disclaimer1 . $Ope::Config::txt_disclaimer2, $formato_disclaimer );
	
	
	if ( $cb_encabezado ) { 	
		$head_line += 10;
		$worksheet->insert_image('A'.$head_line, $Std::Config::unidad_disco.'/Servidor/isa/public_html/share/grafs/footerISA_new.png',0,0,$footer_size,$footer_size);
	}else {      
		$worksheet->set_footer(
			'&L&[Picture]',
			undef, # If you don't want to change the margin.
			{
				image_left   => '/Servidor/isa/public_html/share/grafs/footerISA_xls_new.png'
			
			}
		);	
	}
	# Cierro el Archivo Excel 
	$workbook->close();	
		
	print F_LOG "============================================================================================\n"; 
	print F_LOG " listoProformaClienteExcel \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
} # Fin 



sub Cerrar {
	my $object 				= shift;
	my $profit				= shift;
	my $errores="";

	if ( $object->getProperty('id_estado_actual') ne "SB" )
		{
			$errores.="La operación " . $object->getProperty('id_operacion') . " no se puede cerrar.<br>";
			return $errores;
		}

	#===========================================
	# Asigno campos del cierre.
	#===========================================
		
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE isa_operaciones_cab";
	$txtconsulta .= " SET profit_estimado	= '" . $profit . "' ";
	$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');

	$query->ejecuta($txtconsulta);

	#=======================================
	# Grabo el nuevo Estado de la Operación
	#=======================================
	$object->GraboEstadoOperacion('CE');

	return;
}

sub Descartar {
	my $object = shift;
	my $errores="";

	if ( $object->getProperty('id_estado_actual') ne "PR" )
		{
			$errores.="La operación " . $object->getProperty('id_operacion') . " no se puede descartar.<br>";
			return $errores;
		}

	#=======================================
	# Grabo el nuevo Estado de la Operación
	#=======================================
	$object->GraboEstadoOperacion('DE');

	return;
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

sub GenerarOCporextracosto {
    my $object      = shift;
	my $id_sucursal	= shift;
    my $parada      = shift;
    my $linea       = shift;
    my $id_item     = shift;
    my $id_provee   = shift;
    
	$Std::Config::debugging_digikol->ShowOnDebug('GenerarOCporextracosto: Sucursal -> ' . $id_sucursal . ' - <br> ');
    $Std::Config::debugging_digikol->ShowOnDebug('GenerarOCporextracosto: Ope -> ' . $object->getProperty('id_operacion') . ' - <br> ');
    $Std::Config::debugging_digikol->ShowOnDebug('GenerarOCporextracosto: Linea -> ' . $linea . '<br>');
    $Std::Config::debugging_digikol->ShowOnDebug('GenerarOCporextracosto: Item -> ' . $id_item . '<br>');
    $Std::Config::debugging_digikol->ShowOnDebug('GenerarOCporextracosto: Parada -> ' . $parada . '<br>');
    $Std::Config::debugging_digikol->ShowOnDebug('GenerarOCporextracosto: Proveedor -> ' . $id_provee . '<br>');
    
    my $errores     = "";

    # Valido datos
            # Que el proveedor sea != vacio
            
    # Obtengo el item
    my $obj_oc      = "";
    my $rec_item	= $object->GetDatosLinea('', $parada, $linea);            
    
    $Std::Config::debugging_digikol->ShowOnDebug('rec_item 1 ...> ' . $rec_item->{'id_item'} . ' <br>');

    # VALIDO Se el Articulo tiene que generar OC 
    # si no genera salgo de la funcion
    my $obj_item = Ope::Articulo->new($object->{'CONEXION'},$id_sucursal, $rec_item->{'id_item'});
    if (! $obj_item->getGeneraOC()) {
        $errores = '';
        return $errores;

}

    # Obtengo id de OC si ese proveedor ya tiene algo para esta operacion y parada
    my $query = Std::Query->new( $object->{'CONEXION'} );

    my $smt = "";
    $smt    = " SELECT max(id_oc_tango) as id_oc_tango " ;
    $smt   .= " FROM isa_operaciones_items " ;
    $smt   .= " WHERE id_operacion  =  " . $object->getProperty('id_operacion') ;
    # MMQT No debe tomarse en cuenta la parada
    # $smt   .= " AND   parada        =  " . $parada ;
    $smt   .= " AND   id_proveedor 	 =  " . $id_provee;
	$smt   .= " AND   id_sucursal 	 =  " . $id_sucursal;
    
    $Std::Config::debugging_digikol->ShowOnDebug('Stmt: ' . $smt . '<br>');
     
	my $oc_rec  = $query->queryrecord($smt);
	my $id_oc = $oc_rec->{'id_oc_tango'};
	$Std::Config::debugging_digikol->ShowOnDebug('OC: ' . $id_oc . " --- " .  '<br>');
	if ( !$id_oc ) {

	        # Genero OC nueva	
	        $Std::Config::debugging_digikol->ShowOnDebug('Genero OC NUEVA--- <br>');
	        #Inicializo Objeto Orden de Compra
				$obj_oc	= Tango::OC->new( $object->{'CONEXION'} );

				$obj_oc->setProperty('obj_operacion', $object);
				$obj_oc->setProperty('id_sucursal', $id_sucursal);
				$obj_oc->setProperty('id_proveedor', $id_provee);
			
	            $Std::Config::debugging_digikol->ShowOnDebug('rec_item...> ' . $rec_item->{'id_item'} . ' <br>');
		        $errores.=$obj_oc->addItem (
					 				  $parada,
					 				  $linea,
					 				  $rec_item->{'id_item'},
					 				  $rec_item->{'precio_total_real'},
					 				  $rec_item->{'cant_real'},
				            );
				
                $errores.=$obj_oc->generarOCenTango();	        
	}else{
	        # Tengo que generar una linea unicamente.
	        $obj_oc	= Tango::OC->new( $object->{'CONEXION'}, $id_sucursal, $id_oc );
	        
	        #================================================
	        # Traigo Datos de la Operación (Si no me viene)
	        #================================================
	        if (!$obj_oc->getProperty('obj_operacion'))
		    {
			    my $operacion	= Ope::Operacion->new($object->{'CONEXION'},$object->getProperty('id_operacion'));
			    if (!$operacion->getProperty('id_operacion'))
				{
					 $errores.="No se puede cargar los datos de la operación " . $object->getProperty('id_operacion') . "<br>";
					 return $errores;
				}

			$obj_oc->setProperty('obj_operacion',$operacion);
		}
		
	        $Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm --> GenerarOCporextracosto : Voy a generar una linea nueva ...<br>');
	        $Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm --> GenerarOCporextracosto : rec_item...> ' . $rec_item->{'id_item'} . ' <br>');
	        $errores.=$obj_oc->addItem (
					 				  $parada,
					 				  $linea,
					 				  $rec_item->{'id_item'},
					 				  $rec_item->{'precio_total_real'},
					 				  $rec_item->{'cant_real'},
				            );
				            
			# Traigo el siguiente nro. de renglon.
			my $smt= "";
			$smt  .= "SELECT max(id_linea_oc_tango) + 1 nro_renglon ";
			$smt  .= "FROM  isa_operaciones_items " ;
			$smt  .= "WHERE id_oc_tango = '" . $id_oc . "' ";
			my $oc_renglon  = $query->queryrecord($smt);
	        my $nro_renglon = $oc_renglon->{'nro_renglon'};
	
	        $Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm --> GenerarOCporextracosto : Obtuve el renglon    ...' . $nro_renglon . '<br>');
	        $Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm --> GenerarOCporextracosto : CantItems    ...' . $obj_oc->getProperty('CANTITEMS') . '<br>');
			
			#=======================================
			# Inicio Update 
			#=======================================
			$Std::Config::debugging_digikol->ShowOnDebug('===================================================================================<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('OC.PM -- > BEGIN TRANSACCION ... <br>');
			$Std::Config::debugging_digikol->ShowOnDebug('===================================================================================<br>');
			my $query	= Std::Query->new($object->{'CONEXION'});		
			$query->inittran(); 
			my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'} , $id_sucursal); 
	        
			for (my $x_item=1; $x_item <= $obj_oc->getProperty('CANTITEMS'); $x_item++)
        	{
        	    $Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm --> GenerarOCporextracosto : Dentro del for    ...' . $x_item . '<br>');
		         $errores.=$obj_oc->graboItemOC($x_item, $nro_renglon, $query, $obj_oc->getProperty('ID_CPA35'), $sucursal_aux->getProperty('dblink'));
		         $errores.=$obj_oc->actualizoItemOperacion($x_item, $nro_renglon, $query);
	        }
			if ( !$errores)
			{ 
				### Tengo que actualizar el importe total de la OC.
				$errores.=$obj_oc->GetImporteTotalOC();
				$errores.=$obj_oc->actualizoImporteCabOC($query, $sucursal_aux->getProperty('dblink'));
			
			}
			 
			if (!$errores)
			{
				$query->committran();
			} else {
				$Std::Config::debugging_digikol->ShowOnDebug(' Operacion.pm --> GenerarOCporextracosto :  Fallo agregar renglon a OC!.  No continuo .....<br>');
				$query->rollbacktran(); 
				return ( $errores );
	
			}	
	    
    }
    
return $errores;
}


sub GenerarOC {
	my $object = shift;
	my $errores="";


    $Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm --> GENERAROC  -->   ENTRO A GENERAR OC AUTOMATICAS......<br>');
	if ( $object->getProperty('id_estado_actual') ne "NO" )
		{
			$errores.="No se pueden generar las Ordenes de Compra para la operación " . $object->getProperty('id_operacion') . ". La misma debe estar nominada.<br>";
			return $errores;
		}

	#=== CREO EL OBJETO ORDEN DE COMPRA
	my $obj_oc	= Tango::OC->new( $object->{'CONEXION'} );

	#=== Consulta para Recorrer los ítems
	my $fechaaux	= Std::Fecha->new();

	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" 	isa_operaciones_items.id_proveedor, ";
	$queryst.=" 	isa_operaciones_items.parada, ";
	$queryst.=" 	isa_operaciones_items.linea, ";
	$queryst.=" 	isa_operaciones_items.id_item, ";
	$queryst.=" 	isa_operaciones_items.cant_real, ";
	$queryst.=" 	isa_operaciones_items.precio_unitario_real, ";
	$queryst.=" 	isa_operaciones_items.precio_total_real, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_items.fecha_inicio_prestacion', 'fecha_inicio_prestacion') . ", ";
	$queryst.=" 	isa_operaciones_items.hora_inicio_prestacion, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_items.fecha_fin_prestacion', 'fecha_fin_prestacion') . ", ";
	$queryst.=" 	isa_operaciones_items.hora_fin_prestacion, ";
	$queryst.=" 	isa_operaciones_items.id_sucursal ";
	$queryst.=" FROM isa_operaciones_items ";
	$queryst.=" WHERE id_operacion 	= " . $object->getProperty('id_operacion');
	$queryst.="  ORDER BY id_sucursal, id_proveedor, parada, linea ";

	$Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm --> GENERAROC  -->  Query de items   ' . $queryst . '  .....<br>');
	my $queryocs		= Std::Query->new($object->{'CONEXION'});
	$queryocs->querymultiple($queryst);
	my $arregloitems	= $queryocs->getfilas();
	my $cantitems   	= $queryocs->getcantfilas();


	### Inicializo Variables para corte de control de proveedores
	my $eslaprimeravez	= "S";
	my $proveedorant	= "";

    my $obj_item = "";

    for (my $x_item=0; $x_item<$cantitems; $x_item++)
	{
        # VALIDO Se el Articulo tiene que generar OC 
        $obj_item = Ope::Articulo->new($object->{'CONEXION'}, $arregloitems->[$x_item]{'id_sucursal'}, $arregloitems->[$x_item]{'id_item'});
        if ( $obj_item->getGeneraOC()) {
        
            if ($arregloitems->[$x_item]{'id_proveedor'} ne $proveedorant)
			{
			   ### Cambio de Proveedor

			    if ($eslaprimeravez eq "S")
				   	{$eslaprimeravez="N";}
				else
					{
						# No es la primera Vez --> Tengo una OC esperando generarse
						$errores.=$obj_oc->generarOCenTango();
					}

				#Actualizo variables para el corte de control por proveedor
				$proveedorant = $arregloitems->[$x_item]{'id_proveedor'};

				#Inicializo Objeto Orden de Compra
				$obj_oc	= Tango::OC->new( $object->{'CONEXION'} );
				$obj_oc->setProperty('obj_operacion', $object);
				$obj_oc->setProperty('id_proveedor', $arregloitems->[$x_item]{'id_proveedor'});
				### Utilizo la sucursal del item y no de la operación porque puedo tener items de distintas sucursales.
				$obj_oc->setProperty('id_sucursal', $arregloitems->[$x_item]{'id_sucursal'});
			}

		    $errores.=$obj_oc->addItem (
					 				  $arregloitems->[$x_item]{'parada'},
					 				  $arregloitems->[$x_item]{'linea'},
					 				  $arregloitems->[$x_item]{'id_item'},
					 				  $arregloitems->[$x_item]{'precio_total_real'},
					 				  ##$arregloitems->[$x_item]{'precio_unitario_real'},
					 				  $arregloitems->[$x_item]{'cant_real'}
					 				);
	    } # Fin getGeneraOC
	 } # Fin FOR items

    if ($eslaprimeravez eq "S")
	   	{
			$errores.="No hay ítems en la Operación pra generar Orden de Compra<br>";
	   	}
	else
		{
			# Genero la última Orden de Compra
			$errores.=$obj_oc->generarOCenTango();

			# Grabo el nuevo Estado de la Operación
			if ( !$errores)
			{
				
				$object->GraboEstadoOperacion('OC');
				$object->mandoMailOc();
				
			}	
		}


	return $errores;
}

sub getNextNumeroExterno {
	my $object        	= shift;

	my $errores = "";

	#=======================================
	# Obtengo Ultimo Nro de Parada
	#=======================================
	my $query = Std::Query->new( $object->{'CONEXION'} );

	my $id_rec       = $query->queryrecord("SELECT max(nro_ext_operacion) + 1 nro_ext FROM isa_operaciones_cab ");
	my $nro_ext = $id_rec->{'nro_ext'};
	if ( !$nro_ext ) {
		$nro_ext = 1;
	}

	return $nro_ext;
}

#--------------------------------------------------------------------------------------------------------------------
# Function: VerNCS
# Parámetros: 
#		Object: 	Objeto tipo operacion
#		id_operacion_input	id de operacion
# Descripción:  Devuelve una tabla html con el comprobante, proveedor e importe del mismo.
# Llamada desde: getTablaResumenEco y desde el listado gerencial de ganancias.
# Comentario realizado por MMQ.
#--------------------------------------------------------------------------------------------------------------------
sub VerNCS(){

	my $object				= shift;
	my $tipo			 	= shift;
	my $permisos			= shift;
	my $programa			= shift;	
		
	## Esta consulta trae los datos de las NCs de la tabla CPA04 para esta operación.
	my $queryst = "";
	$queryst.=" SELECT  id_sucursal, T_COMP, N_COMP, COD_PROVEE , NOM_PROVEE, importe, FECHA_EMIS";
	$queryst.=" FROM ComprobantesNCSxOpeVinculadas( '" . $object->getProperty('nro_ext_operacion') . "') ";
	$queryst.=" ORDER BY id_sucursal, T_COMP, N_COMP, COD_PROVEE, FECHA_EMIS DESC";
	
	$Std::Config::debugging_digikol->ShowOnDebug('query ncs vinculados.' . $queryst . '...<br>');

	my $queryoperaciones	= Std::Query->new($object->{'CONEXION'});
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones	= $queryoperaciones->getcantfilas();
	
	my $id_operacion_ant    = -1;
	
	my $tot_importe	= 0;

    my $listado_html	="";

    $listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width = \"100%\">\n";
	$listado_html .= "<tr>\n";
	
	#==== Header de la Columna Sucursal
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_sucursal');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Sucursal');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

    #==== Header de la Columna Tipo Comp Fact
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_comp_provee');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Comprobante');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

    #==== Header de la Columna Proveedor
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_proveedor');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Descripción.Proveedor');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Importe
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cant');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	if ( $tipo eq 'full')
	{
		#==== Header de la Columna Acciones
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_acciones');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Acciones');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}	
	
	$listado_html .= "</tr>\n";
	$Std::Config::debugging_digikol->ShowOnDebug('En ver...antes del detalle <br>');
 
	my $n_compant = "xx";
	my $conexionbdRemCRM ;
	
	for (my $x_ops=0; $x_ops<$cantoperaciones; $x_ops++)
	{
      
		$listado_html .= "<tr>\n";
		my $ncaux		= Tango::NC->new( $object->{'CONEXION'}, $arreglooperaciones->[$x_ops]{'id_sucursal'}, $arreglooperaciones->[$x_ops]{'T_COMP'}, $arreglooperaciones->[$x_ops]{'N_COMP'}, $arreglooperaciones->[$x_ops]{'COD_PROVEE'} );

		###$conexionbdRemCRM = Std::BD->conectoRemotoCRM();
	
		my $reclamoaux= Crm::Reclamo->new(  $object->{'CONEXION'});
		$reclamoaux->setProperty('id_sucursal', 	$arreglooperaciones->[$x_ops]{'id_sucursal'});
		$reclamoaux->setProperty('t_comp', 			$arreglooperaciones->[$x_ops]{'T_COMP'});
		$reclamoaux->setProperty('n_comp', 			$arreglooperaciones->[$x_ops]{'N_COMP'});
		$reclamoaux->setProperty('cod_provee',		$arreglooperaciones->[$x_ops]{'COD_PROVEE'});
		
		my $estiloComp = "";
															   
		
														   
  

		my $motivo;
		##if ($arreglooperaciones->[$x_ops]{'id_sucursal'} eq '7'){
			if ($ncaux->getProperty('ESTADO_AUT') eq 'R' )
				{ 
					$estiloComp = $Std::Theme::EstiloCeldaTextoResaltadoRojo;
				
					my $datos_reclamo = $reclamoaux->getDatosReclamo();
					if ($datos_reclamo){
						$motivo = "Reclamo generado por ".$datos_reclamo->{'id_usuario'}."\nMotivo: ".$datos_reclamo->{'motivo'}." \nComentarios: ".$datos_reclamo->{'descripcion'}." ";
					}
				}
				
			else 	
				{ $estiloComp = $Std::Theme::EstiloCeldaTextoResaltado;}
		##}else{
		##
		##	( my $v_reclamo, my $v_procesado ) = $reclamoaux->existeReclamo(); 	
		##	if ( $v_procesado )
		##		{ $estiloComp = $Std::Theme::EstiloCeldaTextoResaltadoRojo;}
		##	else 	
		##		{ $estiloComp = $Std::Theme::EstiloCeldaTextoResaltado;}
		##}

		$Std::Config::debugging_digikol->ShowOnDebug('N_COMPANT --> ' . $n_compant . ' <br>');
		 		 $Std::Config::debugging_digikol->ShowOnDebug('N_COMP --> ' . $arreglooperaciones->[$x_ops]{'N_COMP'} . ' <br>');
		if ( $n_compant ne $arreglooperaciones->[$x_ops]{'N_COMP'})
		{
			#==== Acumulo Totalizadores
			$tot_importe+= $arreglooperaciones->[$x_ops]{'importe'};

			my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, 
									$arreglooperaciones->[$x_ops]{'id_sucursal'});
			
			#==== Detalle de la Columna Sucursal
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','sucursal_' . $x_ops);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content', $sucursal_aux->getProperty('nombre_sucursal'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna FACTURA PROVEEDOR
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tipoprov_' . $x_ops);
			$tag->setproperty('clasecss',$estiloComp);
			$tag->setproperty('content',$arreglooperaciones->[$x_ops]{'T_COMP'} . "." . $arreglooperaciones->[$x_ops]{'N_COMP'});
			my $atributos=undef;
			$atributos->{'title'}= $motivo;		
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna Proveedor
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','proveedor_' . $x_ops);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglooperaciones->[$x_ops]{'NOM_PROVEE'});
			my $atributos=undef;
			
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();


			#==== Detalle de la Columna Importe
			my $content="";
			my $numero = Std::Numero->new($arreglooperaciones->[$x_ops]{'importe'});
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','importe' . $x_ops);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		
			if ( $tipo eq 'full')
			{
				my $ncaux		= Tango::NC->new( $object->{'CONEXION'}, $arreglooperaciones->[$x_ops]{'id_sucursal'}, $arreglooperaciones->[$x_ops]{'T_COMP'}, $arreglooperaciones->[$x_ops]{'N_COMP'}, $arreglooperaciones->[$x_ops]{'COD_PROVEE'});
				$ncaux->setProperty('T_COMP'		, $arreglooperaciones->[$x_ops]{'T_COMP'});
				$ncaux->setProperty('N_COMP'		, $arreglooperaciones->[$x_ops]{'N_COMP'});
				$ncaux->setProperty('COD_PROVEE'	, $arreglooperaciones->[$x_ops]{'COD_PROVEE'});
				$ncaux->setProperty('id_sucursal'	, $arreglooperaciones->[$x_ops]{'id_sucursal'});
			
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','acciones_' . $x_ops);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$ncaux->getBotonera('', $permisos, $programa));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			}	
			$n_compant = $arreglooperaciones->[$x_ops]{'N_COMP'};
		}	
		$listado_html .= "</tr>\n";
		
	} # fin for comprobantes imputados
	 
	#==== Verifico si no hay comprobantes
   if ( $cantoperaciones == 0)
   	{
		#==== OPeración sin ops
	   $listado_html .= "<tr>\n";

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','no_hay_comprobantes');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Esta Operación no tiene N/Cs asociadas.');
		my $atributos=undef;
		$atributos->{'colspan'}='5';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
   	}else{
	
        $listado_html .= "<tr>\n";

		#==== Detalle de la Columna Sucursal
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','sucursal_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

   		#==== Detalle de la Columna Tipo FAC proveedor
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tipo_fac_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','Total');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	
   		#==== Pie de la Columna Proveedor
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','proveedor_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	
		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($tot_importe);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		if ( $tipo eq 'full')
		{
			#==== Detalle de la Columna Acciones
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','acciones_fin');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		}	

	   $listado_html .= "</tr>\n";
	}

   $listado_html .= "</table>\n";
   return $listado_html;
				
 # Fin $id_operacion_ant
}

sub GetImporteFeeLiquidado(){

	my $object				= shift;
	my $id_operacion_input 	= shift;
	
	my $queryst = "";

	$queryst .= " SELECT "; 
	$queryst .= " ipd.id_sucursal_item as id_sucursal , sum(ipd.importe_liq)importe_fee_liquidado ";
	$queryst .= " FROM isa_preliquidaciones_det ipd , isa_preliquidaciones_cab ipc ";
	$queryst .= " WHERE 1=1 ";
	$queryst .= " AND ipc.id_operacion 		= " . $object->getProperty('id_operacion');
	$queryst .= " AND ipc.id_preliquidacion = ipd.id_preliquidacion " ;
	$queryst .= " AND ipd.id_item 			= " . $Ope::Config::items_especiales->{'AGENCY_FEE'} ;
	$queryst .= " AND ipd.id_sucursal_item	=  1 " ; 
	$queryst .= " GROUP BY ipd.id_sucursal_item " ;
	$queryst .= " UNION ALL " ;
	$queryst .= " SELECT "; 
	$queryst .= " ipd.id_sucursal_item as id_sucursal, sum(ipd.importe_liq)importe_fee_liquidado ";
	$queryst .= " FROM isa_preliquidaciones_det ipd , isa_preliquidaciones_cab ipc ";
	$queryst .= " WHERE 1=1 ";
	$queryst .= " AND ipc.id_operacion 		= " . $object->getProperty('id_operacion');
	$queryst .= " AND ipc.id_preliquidacion = ipd.id_preliquidacion " ;
	$queryst .= " AND ipd.id_item 			= " . $Ope::Config::items_especiales->{'AGENCY_FEE_UK'} ;
	$queryst .= " AND ipd.id_sucursal_item	=  2 " ; 
	$queryst .= " GROUP BY ipd.id_sucursal_item " ;
	$queryst .= " UNION ALL " ;
	$queryst .= " SELECT "; 
	$queryst .= " ipd.id_sucursal_item as id_sucursal, sum(ipd.importe_liq)importe_fee_liquidado ";
	$queryst .= " FROM isa_preliquidaciones_det ipd , isa_preliquidaciones_cab ipc ";
	$queryst .= " WHERE 1=1 ";
	$queryst .= " AND ipc.id_operacion 		= " . $object->getProperty('id_operacion');
	$queryst .= " AND ipc.id_preliquidacion = ipd.id_preliquidacion " ;
	$queryst .= " AND ipd.id_item 			= " . $Ope::Config::items_especiales->{'AGENCY_FEE_UY'} ;
	$queryst .= " AND ipd.id_sucursal_item	=  3 " ; 
	$queryst .= " GROUP BY ipd.id_sucursal_item " ;
	$queryst .= " UNION ALL " ;
	$queryst .= " SELECT " ; 
	$queryst .= " ipa.id_sucursal, sum(ipa.importe) importe_fee_liquidado ";
	$queryst .= " FROM isa_preliquidaciones_aju ipa , isa_preliquidaciones_cab ipc " ;
	$queryst .= " WHERE 1=1 ";
	$queryst .= " AND ipc.id_operacion 		= " . $object->getProperty('id_operacion');
	$queryst .= " AND ipc.id_preliquidacion = ipa.id_preliquidacion ";
	$queryst .= " AND ipa.id_item 			= " . $Ope::Config::items_especiales->{'AGENCY_FEE'} ;
	$queryst .= " AND ipa.id_sucursal 		= 1 ";
	$queryst .= " GROUP BY ipa.id_sucursal " ;
	$queryst .= " UNION ALL " ;
	$queryst .= " SELECT " ; 
	$queryst .= " ipa.id_sucursal, sum(ipa.importe) importe_fee_liquidado ";
	$queryst .= " FROM isa_preliquidaciones_aju ipa , isa_preliquidaciones_cab ipc " ;
	$queryst .= " WHERE 1=1 ";
	$queryst .= " AND ipc.id_operacion 		= " .$object->getProperty('id_operacion');
	$queryst .= " AND ipc.id_preliquidacion = ipa.id_preliquidacion ";
	$queryst .= " AND ipa.id_item 			= " . $Ope::Config::items_especiales->{'AGENCY_FEE_UK'} ;
	$queryst .= " AND ipa.id_sucursal 		= 2 ";
	$queryst .= " GROUP BY ipa.id_sucursal " ;
	$queryst .= " UNION ALL " ;
	$queryst .= " SELECT " ; 
	$queryst .= " ipa.id_sucursal, sum(ipa.importe) importe_fee_liquidado ";
	$queryst .= " FROM isa_preliquidaciones_aju ipa , isa_preliquidaciones_cab ipc " ;
	$queryst .= " WHERE 1=1 ";
	$queryst .= " AND ipc.id_operacion 		= " .$object->getProperty('id_operacion');
	$queryst .= " AND ipc.id_preliquidacion = ipa.id_preliquidacion ";
	$queryst .= " AND ipa.id_item 			= " . $Ope::Config::items_especiales->{'AGENCY_FEE_UY'} ;
	$queryst .= " AND ipa.id_sucursal 		= 3 ";
	$queryst .= " GROUP BY ipa.id_sucursal " ;

	
	$Std::Config::debugging_digikol->ShowOnDebug('Fee liquidado -->  ' . $queryst . '  <br>');
	my $queryimportes	= Std::Query->new($object->{'CONEXION'});
	$queryimportes->querymultiple($queryst);
	my $arregloimportes	= $queryimportes->getfilas();		   
	my $cantimportes	= $queryimportes->getcantfilas();
	
	my $importe_fee_liquidado	= 0;

    for (my $x_ops=0; $x_ops<$cantimportes; $x_ops++)
	{
       	#==== Acumulo Totalizadores
		$importe_fee_liquidado+= $arregloimportes->[$x_ops]{'importe_fee_liquidado'};
	}

return $importe_fee_liquidado;

}

sub GetImporteMiscLiquidado(){

	my $object				= shift;
	my $id_operacion_input 	= shift;
	
	my $queryst = "";

	$queryst .= " SELECT "; 
	$queryst .= "  ipd.id_sucursal_item as id_sucursal , sum(ipd.importe_liq)importe_misc_liquidado ";
	$queryst .= " FROM isa_preliquidaciones_det ipd , isa_preliquidaciones_cab ipc ";
	$queryst .= " WHERE 1=1 ";
	$queryst .= " AND ipc.id_operacion 		= " . $object->getProperty('id_operacion');
	$queryst .= " AND ipc.id_preliquidacion = ipd.id_preliquidacion " ;
	$queryst .= " AND ipd.id_item 			= " . $Ope::Config::items_especiales->{'MISCELANEOUS'} ;
	$queryst .= " AND ipd.id_sucursal_item	=  1 " ; 
	$queryst .= " GROUP BY ipd.id_sucursal_item " ;
	$queryst .= " UNION ALL " ;
	$queryst .= " SELECT "; 
	$queryst .= "  ipd.id_sucursal_item as id_sucursal , sum(ipd.importe_liq)importe_misc_liquidado ";
	$queryst .= " FROM isa_preliquidaciones_det ipd , isa_preliquidaciones_cab ipc ";
	$queryst .= " WHERE 1=1 ";
	$queryst .= " AND ipc.id_operacion 		= " . $object->getProperty('id_operacion');
	$queryst .= " AND ipc.id_preliquidacion = ipd.id_preliquidacion " ;
	$queryst .= " AND ipd.id_item 			= " . $Ope::Config::items_especiales->{'MISCELANEOUS_UK'} ;
	$queryst .= " AND ipd.id_sucursal_item	=  2 " ; 
	$queryst .= " GROUP BY ipd.id_sucursal_item " ;
	$queryst .= " UNION ALL " ;
	$queryst .= " SELECT "; 
	$queryst .= "  ipd.id_sucursal_item as id_sucursal , sum(ipd.importe_liq)importe_misc_liquidado ";
	$queryst .= " FROM isa_preliquidaciones_det ipd , isa_preliquidaciones_cab ipc ";
	$queryst .= " WHERE 1=1 ";
	$queryst .= " AND ipc.id_operacion 		= " . $object->getProperty('id_operacion');
	$queryst .= " AND ipc.id_preliquidacion = ipd.id_preliquidacion " ;
	$queryst .= " AND ipd.id_item 			= " . $Ope::Config::items_especiales->{'MISCELANEOUS_UY'} ;
	$queryst .= " AND ipd.id_sucursal_item	=  3 " ; 
	$queryst .= " GROUP BY ipd.id_sucursal_item " ;
	$queryst .= " UNION ALL " ;
	$queryst .= " SELECT " ; 
	$queryst .= " ipa.id_sucursal, sum(ipa.importe) importe_misc_liquidado ";
	$queryst .= " FROM isa_preliquidaciones_aju ipa , isa_preliquidaciones_cab ipc " ;
	$queryst .= " WHERE 1=1 ";
	$queryst .= " AND ipc.id_operacion 		= " . $object->getProperty('id_operacion');
	$queryst .= " AND ipc.id_preliquidacion = ipa.id_preliquidacion ";
	$queryst .= " AND ipa.id_item 			= " . $Ope::Config::items_especiales->{'MISCELANEOUS'} ;
	$queryst .= " AND ipa.id_sucursal		=  1 " ; 
	$queryst .= " GROUP BY ipa.id_sucursal " ;
	$queryst .= " UNION ALL " ;
	$queryst .= " SELECT " ; 
	$queryst .= " ipa.id_sucursal , sum(ipa.importe) importe_misc_liquidado ";
	$queryst .= " FROM isa_preliquidaciones_aju ipa , isa_preliquidaciones_cab ipc " ;
	$queryst .= " WHERE 1=1 ";
	$queryst .= " AND ipc.id_operacion 		= " . $object->getProperty('id_operacion');
	$queryst .= " AND ipc.id_preliquidacion = ipa.id_preliquidacion ";
	$queryst .= " AND ipa.id_item 			= " . $Ope::Config::items_especiales->{'MISCELANEOUS_UK'} ;
	$queryst .= " AND ipa.id_sucursal		=  2 " ; 
	$queryst .= " GROUP BY ipa.id_sucursal " ;
	$queryst .= " UNION ALL " ;
	$queryst .= " SELECT " ; 
	$queryst .= " ipa.id_sucursal , sum(ipa.importe) importe_misc_liquidado ";
	$queryst .= " FROM isa_preliquidaciones_aju ipa , isa_preliquidaciones_cab ipc " ;
	$queryst .= " WHERE 1=1 ";
	$queryst .= " AND ipc.id_operacion 		= " . $object->getProperty('id_operacion');
	$queryst .= " AND ipc.id_preliquidacion = ipa.id_preliquidacion ";
	$queryst .= " AND ipa.id_item 			= " . $Ope::Config::items_especiales->{'MISCELANEOUS_UY'} ;
	$queryst .= " AND ipa.id_sucursal		=  3 " ; 
	$queryst .= " GROUP BY ipa.id_sucursal " ;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Miscelaneous liquidado -->  ' . $queryst . '  <br>');
	my $queryimportes	= Std::Query->new($object->{'CONEXION'});
	$queryimportes->querymultiple($queryst);
	my $arregloimportes	= $queryimportes->getfilas();		   
	my $cantimportes	= $queryimportes->getcantfilas();
	
	my $importe_misc_liquidado	= 0;

    for (my $x_ops=0; $x_ops<$cantimportes; $x_ops++)
	{
       	#==== Acumulo Totalizadores
		$importe_misc_liquidado+= $arregloimportes->[$x_ops]{'importe_misc_liquidado'};
	}

return $importe_misc_liquidado;

}

sub GetImporteNCClientes(){

	my $object				= shift;

	my $queryst = "";

	$queryst.=" SELECT  sum(unidades * ( -1 )) as total_ncs_cliente  " ;
	$queryst.=" FROM ComprobantesEmitidosxOpe('". $object->getProperty('nro_ext_operacion') ."') ";
	$queryst.=" WHERE T_COMP = 'N/C' "; 
	
	$Std::Config::debugging_digikol->ShowOnDebug('Ver query credito clientes ' . $queryst . '  <br>');
	my $query				= Std::Query->new($object->{'CONEXION'});
	my $importes       		= $query->queryrecord($queryst);
	my $total_ncs_cliente 	= $importes->{'total_ncs_cliente'};
	
	return $total_ncs_cliente;

}

sub VerNCClientes(){

	my $object				= shift;
	
	
	my $fechaaux = Std::Fecha->new();
	
	## La consulta revuelve todos los comprobantes de ISA, del tipo NC, a los clientes de la operación en 
	## cuestión.
	my $queryst = "";
	$queryst.=" SELECT  id_sucursal, T_COMP, N_COMP, desc_cliente,  unidades * ( -1 ) as unidades , " . 
				$fechaaux->getSqlServerSelect('fecha_emis', 'fecha_emis');
	$queryst.=" FROM ComprobantesEmitidosxOpe('". $object->getProperty('nro_ext_operacion') ."') ";
	$queryst.=" WHERE T_COMP = 'N/C' "; 
	
	$Std::Config::debugging_digikol->ShowOnDebug('Ver query credito clientes ' . $queryst . '  <br>');

	my $queryoperaciones	= Std::Query->new($object->{'CONEXION'});
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones	= $queryoperaciones->getcantfilas();
	
	my $id_operacion_ant    = -1;
	
	my $tot_importe	= 0;

    my $listado_html	="";

    $listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width = \"100%\">\n";
	$listado_html .= "<tr>\n";
	
	#==== Header de la Columna Sucursal
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_sucursal');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Sucursal');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
    #==== Header de la Columna Tipo Comp Fact
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_comp_cliente');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Comprobante');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

    #==== Header de la Columna cliente
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cliente');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Descripción.Cliente');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Fecha del comprobante
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha_comp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha.Comprob');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();


	#==== Header de la Columna Importe
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cant_cliente');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	$listado_html .= "</tr>\n";
 
	
	for (my $x_ops=0; $x_ops<$cantoperaciones; $x_ops++)
	{
      
	  $listado_html .= "<tr>\n";
	  
		my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $arreglooperaciones->[$x_ops]{'id_sucursal'}); 

		#==== Acumulo Totalizadores
		$tot_importe+= $arreglooperaciones->[$x_ops]{'unidades'};
		
		#==== Detalle de la Columna Sucursal
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','sucursal_' . $x_ops);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content', $sucursal_aux->getProperty('nombre_sucursal'));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

   		#==== Detalle de la Columna comprobante ISA
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','compisa_' . $x_ops);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglooperaciones->[$x_ops]{'T_COMP'} . "." . $arreglooperaciones->[$x_ops]{'N_COMP'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna cliente
	   	my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','cliente_' . $x_ops);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglooperaciones->[$x_ops]{'desc_cliente'});
		my $atributos=undef;
		
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();


		#==== Detalle de la Columna Fecha
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fechacomp_' . $x_ops);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglooperaciones->[$x_ops]{'fecha_emis'} );
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($arreglooperaciones->[$x_ops]{'unidades'});
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe_cli' . $x_ops);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
	 }

	
   #==== Verifico si no hay comprobantes
   if ( $cantoperaciones == 0)
   	{
		#==== OPeración sin ops
	   $listado_html .= "<tr>\n";

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','no_hay_comprobantes');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Esta Operación no tiene N/Cs a clientes asociadas.');
		my $atributos=undef;
		$atributos->{'colspan'}='4';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
   	}
   else
	 {
        $listado_html .= "<tr>\n";

		#==== Detalle de la Columna Sucursal
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','sucursal_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
   		#==== Detalle de la Columna Tipo FAC proveedor
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tipo_comp_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','Total');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	
   		#==== Pie de la Columna Proveedor
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','cliente_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Tipo Comprobante
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fecha_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($tot_importe);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe_fin_cli');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
	 }

   $listado_html .= "</table>\n";
   return $listado_html;
				
 # Fin $id_operacion_ant
			
	
}

#--------------------------------------------------------------------------------------------------------------------
# Function: getIdfromNroExterno
# Parámetros: 
#		Object: 	Objeto tipo operacion
#		action:		Carga el objeto Operacion desde su nro externo.
#		
# Descripción: Carga la cabecera de la operación utilizando su nro externo ( COD_CLASIF de Tango)
# Comentario realizado por MMQ.
#--------------------------------------------------------------------------------------------------------------------
sub getIdfromNroExterno(){

	my $object				= shift;
	my $nro_ext_ope			= shift;
	
	##my $ope = "";
	
	##my $left_car = substr($nro_ext_ope, 0,1);
	##if ( $left_car eq 0)
	##{
		## corto el string
	##	$ope = substr($nro_ext_ope, -5);
		
	##}else {
		## lo dejo igual
	##	$ope = $nro_ext_ope;
	##}
	
	### $Std::Config::debugging_digikol->ShowOnDebug('OPE --> ' . $ope . '  <br>');
	my $queryst= "";
	$queryst.=" SELECT  id_operacion  " ;
	$queryst.=" FROM isa_operaciones_cab ";
	$queryst.=" WHERE nro_ext_operacion = '" . $nro_ext_ope . "' "; 
	
	$Std::Config::debugging_digikol->ShowOnDebug('Ver query obtener idoperacion ' . $queryst . '  <br>');
	my $query				= Std::Query->new($object->{'CONEXION'});
	my $importes       		= $query->queryrecord($queryst);
	my $id_operacion 	= $importes->{'id_operacion'};
	$Std::Config::debugging_digikol->ShowOnDebug('Ver query obtener idoperacion ' . $id_operacion . '  <br>');
	if ($id_operacion){
		$object->getCabeceraOperacion($id_operacion);
		return 1;
	}else{	
		return 0 ;
	}
}	

sub getUsuarioAltaCotizacion(){

	my $object				= shift;
	
	my $queryst= "";
	$queryst.=" SELECT  usuario_alta  " ;
	$queryst.=" FROM isa_operaciones_evolucion ";
	$queryst.=" WHERE id_operacion = " . $object->getProperty('id_operacion') . " "; 
	
	$Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm --> getUsuarioAltaCotizacion :  ' . $queryst . '  <br>');
	my $query				= Std::Query->new($object->{'CONEXION'});
	my $usuario_rec       	= $query->queryrecord($queryst);
	my $usuario_alta 		= $usuario_rec->{'usuario_alta'};
	
	return $usuario_alta
}	

sub ArmoComboOperaciones 
{
	my $object		= shift;
	my $in_estado	= shift;

	#====================================================================================
	# Traigo Operaciones que estén Nominadas, Con Ordenes de Compra Emitidas o Abiertas.
	#====================================================================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" isa_operaciones_evolucion.id_estado as estado, ";
	$queryst.=" isa_buques.id_buque 	as codigo_buque, ";
	$queryst.=" isa_buques.nombre 		as nombre_buque, ";
	$queryst.=" isa_operaciones_cab.id_operacion,  ";
	$queryst.=" isa_operaciones_cab.id_sucursal,  ";
	$queryst.=" isa_operaciones_cab.id_cliente,  ";
	$queryst.=" isa_operaciones_cab.nro_ext_operacion ";
	$queryst.="FROM isa_operaciones_cab, ";
	$queryst.="		isa_buques, ";
	$queryst.=" 	isa_operaciones_evolucion ";
	$queryst.="WHERE isa_operaciones_cab.id_buque			= isa_buques.id_buque ";
	$queryst.="  AND isa_operaciones_cab.id_operacion		= isa_operaciones_evolucion.id_operacion ";
	$queryst.="  AND isa_operaciones_evolucion.fecha 		= (SELECT MAX(fecha) ";
	$queryst.="  										  		FROM isa_operaciones_evolucion evo ";
	$queryst.="  										  		WHERE isa_operaciones_cab.id_operacion = evo.id_operacion) ";
	if ( $in_estado )
	{
		$queryst.="  AND isa_operaciones_evolucion.id_estado IN (" . $in_estado . ") " ;
	
	}
     ##$Std::Config::debugging_digikol->ShowOnDebug('Combo Operaciones -> ' . $queryst . "<br> ");            
	my $queryoperacion	= Std::Query->new($object->{'CONEXION'});
	$queryoperacion->querymultiple($queryst);
	my $arreglooperacion	= $queryoperacion->getfilas();
	my $cantoperacion   	= $queryoperacion->getcantfilas();

	my $combotipo= Std::ComboOpciones->new('id_operacion');

    for (my $x_operacion=0; $x_operacion<$cantoperacion; $x_operacion++)
	 {
		my $obj_cliente 	= Ope::Cliente->new($object->{'CONEXION'},$arreglooperacion->[$x_operacion]{'id_sucursal'} , $arreglooperacion->[$x_operacion]{'id_cliente'});
		$combotipo->addopcion($arreglooperacion->[$x_operacion]{'id_operacion'},$arreglooperacion->[$x_operacion]{'nombre_buque'}  . " - " .
							  $arreglooperacion->[$x_operacion]{'nro_ext_operacion'} . " - " . 
							  $obj_cliente->getProperty('descripcion') );
	 }

	return $combotipo;
}

### no estaba en desarrollo 15-09-2024
sub ArmoComboOperacionesUlt 
{
	my $object		= shift;
	my $in_estado	= shift;

	#====================================================================================
	# Traigo Operaciones que estén Nominadas, Con Ordenes de Compra Emitidas o Abiertas.
	#====================================================================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" isa_operaciones_evolucion.id_estado as estado, ";
	$queryst.=" isa_buques.id_buque 	as codigo_buque, ";
	$queryst.=" isa_buques.nombre 		as nombre_buque, ";
	$queryst.=" isa_operaciones_cab.id_operacion,  ";
	$queryst.=" isa_operaciones_cab.id_sucursal,  ";
	$queryst.=" isa_operaciones_cab.id_cliente,  ";
	$queryst.=" isa_operaciones_cab.nro_ext_operacion ";
	$queryst.="FROM isa_operaciones_cab, ";
	$queryst.="		isa_buques, ";
	$queryst.=" 	isa_operaciones_evolucion ";
	$queryst.="WHERE isa_operaciones_cab.id_buque			= isa_buques.id_buque ";
	$queryst.="  AND isa_operaciones_cab.id_operacion		= isa_operaciones_evolucion.id_operacion ";
	$queryst.="  AND isa_operaciones_evolucion.fecha 		= (SELECT MAX(fecha) ";
	$queryst.="  										  		FROM isa_operaciones_evolucion evo ";
	$queryst.="  										  		WHERE isa_operaciones_cab.id_operacion = evo.id_operacion)
				 AND isa_operaciones_evolucion.fecha >= '2022-01-01'
	";
	if ( $in_estado )
	{
		$queryst.="  AND isa_operaciones_evolucion.id_estado IN (" . $in_estado . ") " ;
	
	}
     ##$Std::Config::debugging_digikol->ShowOnDebug('Combo Operaciones -> ' . $queryst . "<br> ");            
	my $queryoperacion	= Std::Query->new($object->{'CONEXION'});
	$queryoperacion->querymultiple($queryst);
	my $arreglooperacion	= $queryoperacion->getfilas();
	my $cantoperacion   	= $queryoperacion->getcantfilas();

	my $combotipo= Std::ComboOpciones->new('id_operacion');

    for (my $x_operacion=0; $x_operacion<$cantoperacion; $x_operacion++)
	 {
		my $obj_cliente 	= Ope::Cliente->new($object->{'CONEXION'},$arreglooperacion->[$x_operacion]{'id_sucursal'} , $arreglooperacion->[$x_operacion]{'id_cliente'});
		$combotipo->addopcion($arreglooperacion->[$x_operacion]{'id_operacion'},$arreglooperacion->[$x_operacion]{'nombre_buque'}  . " - " .
							  $arreglooperacion->[$x_operacion]{'nro_ext_operacion'} . " - " . 
							  $obj_cliente->getProperty('descripcion') );
	 }

	return $combotipo;
}							
sub ArmoComboCodClasif {

	my $object				= shift;
	my $orden_operacion 	= shift;
	my $schema				= shift;
	
	
	my $queryst ="";
	$queryst.=" SELECT ";
	$queryst.="     " . $Tango::Config::campo_id_operacion . " id_operacion,  " . $Tango::Config::campo_desc_operacion . " nombre_operacion ";
	$queryst.=" FROM " . $schema . $Tango::Config::tablaoperaciones ;
	if ( $orden_operacion eq "operacion")
	{ 
		$queryst.=" ORDER BY id_operacion DESC ";
	}else{
		$queryst.=" ORDER BY nombre_operacion ASC ";
	}

	$Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm --> ArmoComboCodClasif:  -> ' . $queryst . "<br> ");

	my $queryoperacion	= Std::Query->new($object->{'CONEXION'});
	$queryoperacion->querymultiple($queryst);
	my $arreglooperacion	= $queryoperacion->getfilas();
	my $cantoperacion   	= $queryoperacion->getcantfilas();


	my $combotipo= Std::ComboOpciones->new('cod_clasif', '', '', '');

	##$combotipo->addopcion('','');
    for (my $x_operacion=0; $x_operacion<$cantoperacion; $x_operacion++)

	 {
		if ( $orden_operacion eq "operacion")
		{
				$combotipo->addopcion($arreglooperacion->[$x_operacion]{'id_operacion'}, $arreglooperacion->[$x_operacion]{'id_operacion'} . " - " .
																				 $arreglooperacion->[$x_operacion]{'nombre_operacion'} );
		}else{
				$combotipo->addopcion($arreglooperacion->[$x_operacion]{'id_operacion'},  $arreglooperacion->[$x_operacion]{'nombre_operacion'} . " - " .
																				$arreglooperacion->[$x_operacion]{'id_operacion'} );
		}																		
	 }

	return $combotipo;
}

sub getLinkComprobantesAsoc
{
	my $object	= shift;
	
	my $link = " <a href=\"javascript:abroventana('" . 
					$Cmp::Config::cgiliscomprobantesweb 
					. "?action=listar&id_operacion=" 
					. $object->getProperty('id_operacion')  
					. "&id_sucursal=" 
					. $object->getProperty('id_sucursal')
					. "&estado=PR" 
					. "&tipo_listado=I" 
					. "' );"
					.  "\">Comprobantes Asociados </a>";;
	return $link;

}

sub getSucursalesOpe(){
    my $object			= shift;
	my $id_operacion	= shift;

    my $queryst="";
    
	$queryst.= " select distinct id_sucursal from isa_operaciones_items where id_operacion = '".$id_operacion."' ";
	




	
	my $query	= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);
    my $arreglo   = $query->getfilas();

    my @sucursales;
    for my $fila (@$arreglo) {
        push @sucursales, $fila->{'id_sucursal'};
    }

    return @sucursales; 
}

1;
