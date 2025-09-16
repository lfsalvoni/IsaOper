#!/usr/bin/perl
##############################################################################
# Nombre Clase: 	Reclamo
# Ubicación:	crm
# Descripción: 	Administra Reclamos en el CRM
#
# Version:				1.00
# Fecha de Release:		28/07/2017
# Autor:				Martha Quinteros
##############################################################################
package Crm::Reclamo;
use strict;

use Sys::Hostname;
use Ope::TipoCambio;
use Ope::Articulo;
use Ope::Sucursal;
use Std::Fecha;
use Std::Hora;
use Tango::Config;
use Crm::Config;


# Creación del objeto
sub new {
	my $class        		= shift;
	my $conexion   		  	= shift;
	my $id_sucursal			= shift;
	my $t_comp				= shift;
	my $n_comp				= shift;
	my $cod_provee			= shift;
	

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $id_sucursal && $t_comp && $n_comp && $cod_provee)
	{
		$object->getDatosReclamo( $id_sucursal, $t_comp, $n_comp, $cod_provee );
	} else {	
		$object->inicializoReclamo();
	}	
	
	return $object;
}

# sub getDatosReclamo() {
	# my $object			= shift;
	# my $id_sucursal		= shift;
	# my $t_comp			= shift;
	# my $n_comp			= shift;
	# my $cod_provee		= shift;
	
	
	# my $fechaaux = Std::Fecha->new();
	# my $queryst="";
	# my $query      = Std::Query->new( $object->{'CONEXION'} );
	
	# my $sucursal_aux	= Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal);
	# $queryst.="SELECT id_compReclamado, id_sucursal, nro_ext_operacion, t_comp, n_comp, ";
	# $queryst.= $fechaaux->getSqlServerSelect('fecha_emision', 'fecha_emision') . ", ";
	# $queryst.=" cod_provee, importe_usd, moneda_comp, id_motivo_descrip_motivo,  ";
	# $queryst.= $fechaaux->getSqlServerSelect('fecha_alta', 'fecha_alta') . ", ";
	# $queryst.=" id_usuario, procesado  ";
	# $queryst.=" FROM comp_ComprobantesReclamados ";
	# $queryst.=" WHERE t_comp		= '" 	. $t_comp 		. "' ";
	# $queryst.="   AND n_comp 	 	=  '" 	. $n_comp 		. "' ";
	# $queryst.="   AND cod_provee 	= '" 	. $cod_provee 	. "' ";
	# $queryst.="   AND id_sucursal 	= " 	. $id_sucursal 	. " ";
	# $Std::Config::debugging_digikol->ShowOnDebug('Reclamo.pm --> getDatosReclamo : ' . $queryst . " --- "  . '<br>');
	# my $comprec 			= $query->queryrecord($queryst);
	
	# $object->setProperty('id_compReclamado'		, $comprec->{'id_compReclamado'});
	# $object->setProperty('id_sucursal'			, $comprec->{'id_sucursal'} );
	# $object->setProperty('nombre_sucursal'		, $sucursal_aux->getProperty('nombre_sucursal') );
	# $object->setProperty('cod_provee'			, $comprec->{'cod_provee'});
	# $object->setProperty('t_comp'				, $comprec->{'t_comp'});
	# $object->setProperty('n_comp'				, $comprec->{'n_comp'});
	# $object->setProperty('fecha_emision'		, $comprec->{'fecha_emision'});
	# $object->setProperty('nro_ext_operacion'	, $comprec->{'nro_ext_operacion'});
	# $object->setProperty('importe_usd'			, $comprec->{'importe_usd'});
	# $object->setProperty('moneda_comp'			, $comprec->{'moneda_comp'});
	# $object->setProperty('id_motivo'			, $comprec->{'id_motivo'});
	# $object->setProperty('descrip_motivo'		, $comprec->{'descrip_motivo'});
	# $object->setProperty('fecha_alta'			, $comprec->{'fecha_alta'});
	# $object->setProperty('id_usuario'			, $comprec->{'id_usuario'});
	# $object->setProperty('procesado'			, $comprec->{'procesado'});
	# $object->setProperty('deleted'				, $comprec->{'deleted'});
	
	
# }
# Se inicializa el objeto
sub inicializoReclamo{
	my $object = shift;

	my $obj_fecha = Std::Fecha->new(); #Incializo Objeto fecha con Fecha de Hoy
	my $obj_hora  = Std::Hora->new();  #Incializo Objeto fecha con Hora Actual

    $Std::Config::debugging_digikol->ShowOnDebug('inicializo RECLAMO <br>');
	my $obj_fecha_null = Std::Fecha->new('1800-01-01', '%Y-%m-%d');
	
	my $hostlocal = hostname;
	
	## Campos internos
	## Por ahora solo se crean N/Cs para Argentina. Seteo Sucursal.
	###$object->setProperty('id_sucursal',	1); 
	### CAMPOS TANGO
	$object->setProperty('ID_compReclamado',	'NULL'); 	  
	$object->setProperty('id_sucursal',	  		'');		
	$object->setProperty('nro_ext_operacion',	'');		
	$object->setProperty('t_comp',	  			'');		 
	$object->setProperty('n_comp',	  			'');		 
	$object->setProperty('FECHA_EMIS',	  		'');		
	$object->setProperty('cod_provee',	  		'');		  
	$object->setProperty('UNIDADES',	  		'');		
	$object->setProperty('moneda_comp',	  		'');		
	$object->setProperty('id_motivo',	  		'');		
	$object->setProperty('descrip_motivo',		'');		
	$object->setProperty('id_usuario',	  		'');		
	$object->setProperty('fecha_alta',	  		'');		
	$object->setProperty('procesado',	  	    '0');
	$object->setProperty('deleted',	  	    	'0');	
	
	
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

sub getLineProperty {
	my $object = shift;
	my $campo  = shift;
	my $linea   = shift; 

	return $object->{$campo}->{$linea};
}

sub setLineProperty {
	my $object 	= shift;
	my $campo  	= shift;
	my $linea   = shift; 
	my $valor  	= shift;

	$Std::Config::debugging_digikol->ShowOnDebug('En CAMPO : ' . $campo . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('En LINEA : ' . $linea . ' <br>');
	$Std::Config::debugging_digikol->ShowOnDebug('En VALOR : xx' . $valor . 'xx <br>');
	$object->{$campo}->{$linea} = $valor;
	$Std::Config::debugging_digikol->ShowOnDebug('Conf  : ' . $object->{$campo}->{$linea} . ' <br>');
	return $object->{$campo}->{$linea};
}

sub getNextLine {
    my $object = shift; 
	$object->{'CANTLINES'}++;
	return $object->{'CANTLINES'};
}
sub getMaxLine {
    my $object = shift; 
	return $object->{'CANTLINES'};
}

sub addLine{
	my $object		= shift;
	my $cod_articu	= shift;
	my $importe		= shift;
	my $oc_nro		= shift;
	my $oc_rengl	= shift;
	my $talonario	= shift;
	
	my $errores = "";

	my $indice=$object->getNextLine();
	
	$Std::Config::debugging_digikol->ShowOnDebug('En addLine 0 <br>');
	$Std::Config::debugging_digikol->ShowOnDebug('En addLine Talonario : ' . $talonario . '<br>');
	my $articulo_aux = Ope::Articulo->new( $object->{'CONEXION'});
	$articulo_aux->getDatosArticuloFromTango( 1, $cod_articu);
	my $umc = $articulo_aux->getUnidadMedidaCompra();
	$Std::Config::debugging_digikol->ShowOnDebug('En addLine Unidad de Medida: xx' . $umc . 'xx  <br>');

	# INICIALIZO VALORES DEFAULT PARA LINEAS DE FACTURAS
	$object->setLineProperty('COD_ARTICU',   $indice, $cod_articu);
	$object->setLineProperty('L_IMP_NETO_P', $indice, $importe);
	$object->setLineProperty('L_PRECIO_NET', $indice, $importe);
	$object->setLineProperty('L_PRECIO_PAN', $indice, $importe);
	$object->setLineProperty('L_IMPORTE_EXENTO', $indice, $importe);
	$object->setLineProperty('L_N_ORDEN_CO'	, $indice, $oc_nro);
	$object->setLineProperty('L_N_RENGL_OC'	, $indice, $oc_rengl);
	##$object->setLineProperty('L_TALONARIOC'	, $indice, $talonario);
	##object->setLineProperty('L_UMC'	, $indice, '10');
		
	$Std::Config::debugging_digikol->ShowOnDebug('En addLine 1 <br>');
	#### Acá grabo el importe gravado en 0 porque al comienzo ingreso facturas que no van gravadas.

	if ( $object->getProperty('id_sucursal') == 1)
	{
		$object->setLineProperty('L_IMPORTE_EXENTO', $indice, '' );
	}else {
		$Std::Config::debugging_digikol->ShowOnDebug('En addLine 3 <br>');
		$object->setLineProperty('L_IMPORTE_EXENTO', $indice, $importe);
			$Std::Config::debugging_digikol->ShowOnDebug('En addLine 4 <br>');
	}
	$Std::Config::debugging_digikol->ShowOnDebug(' Antes de salir de En addLine<br>');
	return $errores;
}

sub insert {
	
	my $object = shift; 
		
	my $v_ncomp_in_c	= 0;
	my $result 			= "";
	my $error 			= 'N'	;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Begin transaccion <br>');
	my $query	= Std::Query->new($object->{'CONEXION'});		
	$query->inittran(); 
	
	#($v_ncomp_in_c)	= $object->getNextIdComprobante();
	
	#$Std::Config::debugging_digikol->ShowOnDebug('Sigo...inserto registro ....<br>' . $v_ncomp_in_c);
	
	#$object->setProperty('id_compReclamado', $v_ncomp_in_c);
	
	$result = $object->graboReclamo();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló creación reclamo.....<br>');
		$query->rollbacktran(); 
		return ( $result );
	}
	
	$result = $object->actualizoCompTango();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló actualizacion reclamo Tango.....<br>');
		$query->rollbacktran(); 
		return ( $result );
	}
	
	$result = $object->generarLogReclamo();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló generación log en ISA.....<br>');
		$query->rollbacktran(); 
		return ( $result );
	}
	
	# Si llego hasta aca es por que pudo grabar toda la informacion
	###$query->rollbacktran(); 

	$query->committran(); 

	return ($result);	
	
}


sub graboReclamo {
	my $object       = shift;

	#=======================================
	# Grabo Reclamo
	#=======================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $result		= "";
	my $txtconsulta = "";
	
	(my $v_reclamo, my $v_procesado) = $object->existeReclamo();
	
	if ($v_reclamo && !$v_procesado)
	{
		$result = " Existe un reclamo generado para este comprobante ";
	} else {	
	
		$txtconsulta  = "  INSERT INTO comp_ComprobantesReclamados " ;
		$txtconsulta .= " ( ";
		$txtconsulta .= "	id_sucursal ";
		$txtconsulta .= "	, nro_ext_operacion, t_comp, n_comp ";
		$txtconsulta .= "	, fecha_emision, cod_provee, importe_usd ";
		$txtconsulta .= "	, moneda_comp, id_motivo, descrip_motivo ";
		$txtconsulta .= "	, fecha_alta, id_usuario, procesado, deleted ";
		$txtconsulta .= " ) VALUES";
		$txtconsulta .= "	( ";
		$txtconsulta .= "   " 	. 	$object->getProperty('id_sucursal') ;	
		$txtconsulta .= ", '" 	. 	$object->getProperty('nro_ext_operacion') . "'";	
		$txtconsulta .= ", '" 	. 	$object->getProperty('t_comp') 		. "'";	
		$txtconsulta .= ", '" 	. 	$object->getProperty('n_comp') 		. "'";	
		$txtconsulta .= ", '" 	. 	$object->getProperty('fecha_emis') 	. "'";	
		$txtconsulta .= ", '" 	. 	$object->getProperty('cod_provee') 	. "'";	
		$txtconsulta .= ", '" 	. 	$object->getProperty('importe') 	. "'";	
		$txtconsulta .= ", '" 	. 	$object->getProperty('moneda_comp') . "'";	
		$txtconsulta .= ", '" 	.	$object->getProperty('id_motivo') 	. "'";	
		$txtconsulta .= ", '" 	. 	$object->getProperty('descrip_motivo'). "'" ;	
		$txtconsulta .= ", GETDATE() "  ;	
		$txtconsulta .= ", '" 	. 	$object->getProperty('id_usuario')	. "'" ;	
		$txtconsulta .= ", " 	. 	$object->getProperty('procesado');
		$txtconsulta .= ", " 	. 	$object->getProperty('deleted')		. " ) " ;	
		
		$Std::Config::debugging_digikol->ShowOnDebug('Reclamo.pm-->graboReclamo : ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
	}
	
	return $result;

}


sub existeReclamo() 
{
	my $object			= shift;
	my $tipo			= shift;
	
    
	##my $conexionbd = Std::BD->conecto(); 
	my $queryst="";
	my $query      = Std::Query->new($object->{'CONEXION'});
	my $result = "";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Reclamo.pm --> Existe Reclamo br>');
	###my $sucursalaux = Ope::Sucursal->new($conexionbd->conexion(), $object->getProperty('id_sucursal'));

	$queryst.="SELECT 'Y' existe, procesado ";
	$queryst.=" FROM comp_ComprobantesReclamados ";
	$queryst.=" WHERE t_comp	 	= '" . 	$object->getProperty('t_comp') . "' ";
	$queryst.="   AND n_comp 	 	=  '" . $object->getProperty('n_comp') . "' ";
	$queryst.="   AND cod_provee 	= '" . 	$object->getProperty('cod_provee') . "' ";
	$queryst.="   AND id_sucursal 	= '" . 	$object->getProperty('id_sucursal') . "' ";
	$queryst.="   AND deleted = 0 ";
	$queryst.=" ORDER BY fecha_alta DESC ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Reclamo.pm --> Existe Reclamo ??? : ' . $queryst . " --- "  . '<br>');
	my $existe_rec 			= $query->queryrecord($queryst);
	
	my $v_reclamo = $existe_rec->{'existe'};
	my $v_procesado = $existe_rec->{'procesado'};
	$Std::Config::debugging_digikol->ShowOnDebug('Reclamo.pm -->Procesado : ' . $v_procesado . " --- "  . '<br>');
	if ( $v_reclamo ) 
	{ 
				
		if ( $v_procesado )
		{
			###$sucursalaux->getSucursalCRM();
		
			$queryst =" SELECT c.StatusCode as Estado ";
			$queryst.=" FROM " . $Crm::Config::base_reclamo . ".dbo.axx_comprobantes c,  " . $Crm::Config::base_reclamo . ".dbo.AccountBase a ";
			$queryst.=" WHERE c.axx_TipodeComprobanteName 	= '" . $object->getProperty('t_comp') . "' ";
			$queryst.="   AND c.Subject 	 				= '" . $object->getProperty('n_comp') . "' ";
			$queryst.="   AND a.axx_CodigodeProveedor 		= '" . $object->getProperty('cod_provee') . "' ";
			$queryst.="   AND c.axx_procedencia 			= " .   282270000 ;
			$queryst.="   AND c.axx_Empresa 				= a.AccountId ";
			$queryst.=" ORDER BY c.ModifiedOn DESC ";
			
			$Std::Config::debugging_digikol->ShowOnDebug('Reclamo.pm --> Estado del Comprobante en CRM ??? : ' . $queryst . " --- "  . '<br>');
			my $status_rec 			= $query->queryrecord($queryst);
			
			$Std::Config::debugging_digikol->ShowOnDebug('Reclamo.pm --> Status CRM ??? : ' . $status_rec->{'Estado'} . " --- "  . '<br>');
			if ($status_rec->{'Estado'} eq 2 or $status_rec->{'Estado'} eq 3 or !$status_rec->{'Estado'})  ## 2 cerrado , 3 cancelado
			{
				## El comprobante fue cerrado
				$v_reclamo 		= 0;
				$v_procesado 	= 0;
				$Std::Config::debugging_digikol->ShowOnDebug('Reclamo.pm --> En if estado ??? reclamo = : ' . $v_reclamo . " --- "  . '<br>');
			
				## Inactivo el comprobante
				$queryst =" UPDATE comp_ComprobantesReclamados ";
				$queryst.="  SET deleted = 1  ";
				$queryst.=" WHERE t_comp	 	= '" . 	$object->getProperty('t_comp') . "' ";
				$queryst.="   AND n_comp 	 	=  '" . $object->getProperty('n_comp') . "' ";
				$queryst.="   AND cod_provee 	= '" . 	$object->getProperty('cod_provee') . "' ";
				$queryst.="   AND id_sucursal 	= '" . 	$object->getProperty('id_sucursal') . "' ";
				$Std::Config::debugging_digikol->ShowOnDebug('Reclamo.pm --> Actualización de la tabla comp_ComprobantesReclamados : ' . $queryst . " --- "  . '<br>');
				$query->ejecutatran($queryst);
		
					
				## Modifico Tango para que se sepa que ya fue solucionado el reclamo o levantado
				my $conexionbd = Std::BD->conecto();																	
				my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $object->getProperty('id_sucursal'));
	
				my $queryst 	 = " UPDATE " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacomprobantescpa;
				$queryst 		.=	" SET Estado_Aut = '' "  .
									" WHERE COD_PROVEE ='" . $object->getProperty('cod_provee') . "' " . 
									"   AND T_COMP = '" .  $object->getProperty('t_comp') . "' " .
									"   AND N_COMP = '" .  $object->getProperty('n_comp') . "' ";						  
						  
				$Std::Config::debugging_digikol->ShowOnDebug('update comprobante de Tango : ' . $queryst . " --- "  . '<br>');
				my $queryncomp		= Std::Query->new($conexionbd->conexion());
			
				$queryncomp->ejecutatran($queryst);
				
			}
		}	
	}

			
	return $v_reclamo, $v_procesado ;

}

sub checkReclamo {
	my $object 		= shift;
	my $t_comp 		= shift;
	my $n_comp 		= shift;
	my $cod_provee	= shift;
	my $id_sucursal = shift;
	###$sucursalaux->getSucursalCRM();
	my $query	= Std::Query->new($object->{'CONEXION'});

	
	my $queryst;
	$queryst =" SELECT c.StatusCode as Estado ";
	$queryst.=" FROM " . $Crm::Config::base_reclamo . ".dbo.axx_comprobantes c,  " . $Crm::Config::base_reclamo . ".dbo.AccountBase a ";
	$queryst.=" WHERE c.axx_TipodeComprobanteName 	= '" . $t_comp . "' ";
	$queryst.="   AND c.Subject 	 				= '" . $n_comp . "' ";
	$queryst.="   AND a.axx_CodigodeProveedor 		= '" . $cod_provee . "' ";
	$queryst.="   AND c.axx_procedencia 			= " .   282270000 ;
	$queryst.="   AND c.axx_Empresa 				= a.AccountId ";
	$queryst.=" ORDER BY c.ModifiedOn DESC ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Reclamo.pm --> Estado del Comprobante en CRM ??? : ' . $queryst . " --- "  . '<br>');
	my $status_rec 	= $query->queryrecord($queryst);
	
	$Std::Config::debugging_digikol->ShowOnDebug('Reclamo.pm --> Status CRM ??? : ' . $status_rec->{'Estado'} . " --- "  . '<br>');
	if ($status_rec->{'Estado'} eq 2 or $status_rec->{'Estado'} eq 3 or !$status_rec->{'Estado'})  ## 2 cerrado , 3 cancelado
	{
			
		## Inactivo el comprobante
		$queryst =" UPDATE comp_ComprobantesReclamados ";
		$queryst.="  SET deleted = 1  ";
		$queryst.=" WHERE t_comp	 	= '" . 	$t_comp . "' ";
		$queryst.="   AND n_comp 	 	=  '" . $n_comp . "' ";
		$queryst.="   AND cod_provee 	= '" . 	$cod_provee . "' ";
		$queryst.="   AND id_sucursal 	= '" . 	$id_sucursal . "' ";
		$Std::Config::debugging_digikol->ShowOnDebug('Reclamo.pm --> Actualización de la tabla comp_ComprobantesReclamados : ' . $queryst . " --- "  . '<br>');
		$query->ejecutatran($queryst);
	
			
		## Modifico Tango para que se sepa que ya fue solucionado el reclamo o levantado
		my $conexionbd = Std::BD->conecto();																	
		my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal);
	
		my $queryst 	 = " UPDATE " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacomprobantescpa;
		$queryst 		.=	" SET Estado_Aut = '' "  .
							" WHERE COD_PROVEE ='" . $cod_provee . "' " . 
							"   AND T_COMP = '" .  $t_comp . "' " .
							"   AND N_COMP = '" .  $n_comp . "' ";						  
				  
		$Std::Config::debugging_digikol->ShowOnDebug('update comprobante de Tango : ' . $queryst . " --- "  . '<br>');
		my $queryncomp		= Std::Query->new($conexionbd->conexion());
	
		$queryncomp->ejecutatran($queryst);
		
	}	

}

sub generarLogReclamo {
	
	my $object	= shift;
	my $accion	= shift;
	
	#=======================================
	# Grabo Log 
	#=======================================
	my $conexionbd = Std::BD->conecto();
	
	my $query       = Std::Query->new( $conexionbd->conexion() );
	my $result		= "";
	my $descrip_mov = "RECLAMADO";
		
	
    my $txtconsulta  = "" ;
    $txtconsulta  .= "INSERT INTO isa_log_comp_modificaciones "; 
    $txtconsulta  .= "(id_sucursal, t_comp,n_comp,cod_provee,usuario, fecha_modificacion, movimiento)"; 
    $txtconsulta  .= " VALUES ("; 
	$txtconsulta  .= "'"	.	$object->getProperty('id_sucursal') . "'";
	$txtconsulta  .= ", '"	.	$object->getProperty('t_comp') . "'";
    $txtconsulta  .= ", '"	.	$object->getProperty('n_comp') . "'";
	$txtconsulta  .= ", '"	.	$object->getProperty('cod_provee') . "'";
    $txtconsulta  .= ", '"	.	$object->getProperty('id_usuario') . "'";
	$txtconsulta .= " ,  " 	. 'getdate()'					 	. "  ";
    $txtconsulta  .= ", '"  .   $descrip_mov . "')";  	#
	
	$Std::Config::debugging_digikol->ShowOnDebug('Grabo Log Movimiento: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	return $result;

}

sub getNextIdComprobante {
	my $object	= shift;
		
   
    my $queryncomp	= Std::Query->new($object->{'CONEXION'});
    my $queryst = " SELECT  max(id_compReclamado) + 1 as id_compReclamado
				 FROM    comp_ComprobantesReclamados ";
						 
	$Std::Config::debugging_digikol->ShowOnDebug('Reclamo.pm --> getNextIdComprobante --> Consulta prox. nro .....<br>' . $queryst );						
	my $queryncomp		= Std::Query->new($object->{'CONEXION'});
	my $ncomp_rec 		= $queryncomp->queryrecord($queryst);
	$Std::Config::debugging_digikol->ShowOnDebug('Reclamo.pm --> getNextIdComprobante --> Nro ....<br>' . $ncomp_rec->{'id_compReclamado'});
		
	if ( !$ncomp_rec->{'id_compReclamado'})
	{
		$ncomp_rec->{'id_compReclamado'} = 1 ;
	}
	
	return ($ncomp_rec->{'id_compReclamado'} );
       		
}



sub actualizoCompTango {
	my $object	= shift;
	
	$Std::Config::debugging_digikol->ShowOnDebug('COMP TANGO A ACTUALIZAR : ' . $object->getProperty('t_comp') 
																		. '-' . $object->getProperty('n_comp') 
																		. '-' . $object->getProperty('cod_provee') 
																		. " --- "  . '<br>');
	my $conexionbd = Std::BD->conecto();																	
	my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $object->getProperty('id_sucursal'));
	
	my $queryst 	 = " UPDATE " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacomprobantescpa;
	$queryst 		.=	" SET Estado_Aut = 'R' "  .
						  " WHERE COD_PROVEE ='" . $object->getProperty('cod_provee') . "' " . 
						  "   AND T_COMP = '" .  $object->getProperty('t_comp') . "' " .
						  "   AND N_COMP = '" .  $object->getProperty('n_comp') . "' ";						  
						  
	$Std::Config::debugging_digikol->ShowOnDebug('update comprobante: ' . $queryst . " --- "  . '<br>');
	my $queryncomp		= Std::Query->new($conexionbd->conexion());
			
	return $queryncomp->ejecutatran($queryst);
}




sub graboCodBarras {
	my $object			= shift;
	my $cod_barras		= shift;
	my $operacionaux	= shift;
	my $id_usuario		= shift;
	
	my $query       		= Std::Query->new( $object->{'CONEXION'} );
	my $fecha_attached 		= Std::Fecha->new();
	my $result				= "";
	my $txtconsulta 		= "";
	
	$txtconsulta = " INSERT INTO isa_operaciones_imagenes ";
	$txtconsulta .= "( ";
	$txtconsulta .= " [id_operacion] ,[t_comp], [n_comp], [cod_provee]";
    $txtconsulta .= " ,[id_imagen] , [fecha_attached], [usuario_attached]) ";
    $txtconsulta .= " VALUES ( " ;
	$txtconsulta .= " " 	. $operacionaux->getProperty('id_operacion') . " ";	
	$txtconsulta .= " , '" 	. $object->getProperty('T_COMP') . "'";	
	$txtconsulta .= " , '" 	. $object->getProperty('N_COMP') . "'";	    
    $txtconsulta .= " , '" 	. $object->getProperty('COD_PROVEE') . "'";	    
	$txtconsulta .= " , '" 	. $cod_barras . "'";	    
	$txtconsulta .= " , '" 	. $fecha_attached->getFecha() . "'"; 
	$txtconsulta .= " , '" 	. $id_usuario . "'";	    
	$txtconsulta .= " ) ";

	$Std::Config::debugging_digikol->ShowOnDebug('gen asoc imagen: ' . $txtconsulta . " --- "  . '<br>');
	$query->ejecuta($txtconsulta);
	
}

sub getImagen {
	my $object			= shift;
	
    
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $result = "";

	$queryst.="SELECT id_imagen ";
	$queryst.=" FROM ";
	$queryst.="  isa_operaciones_imagenes ";
	$queryst.=" WHERE T_COMP		= '" 	. 	$object->getProperty('T_COMP') . "' ";
	$queryst.="   AND N_COMP 	 	=  '" 	. 	$object->getProperty('N_COMP') . "' ";
	$queryst.="   AND COD_PROVEE 	= '"	. 	$object->getProperty('COD_PROVEE') . "' ";
	$queryst.="   AND id_sucursal 	= '" 	. 	$object->getProperty('id_sucursal') . "' ";
	
	
	$Std::Config::debugging_digikol->ShowOnDebug('Existe imagen ??? : ' . $queryst . " --- "  . '<br>');
	my $existe_rec 			= $query->queryrecord($queryst);
	
	return $existe_rec->{'id_imagen'} ;
}

sub getBotonera() {
	my $object 			= shift;
	my $tipo			= shift;
	

	my $txt_botonera	= "";
	my $id_imagen 		= "";
	
	$id_imagen = $object->getImagen();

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

	my $atributos=undef;
	if ($tipo eq "GRANDE")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';
			$tagimgview->setproperty('src',$Std::Theme::botonconsultargde);
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';
			$tagimgview->setproperty('src',		$Std::Theme::botonfacturaasociadaOC);
			$tagimgviewinhab->setproperty('src',$Std::Theme::botonfacturaasociadaOCinhab);
		}

	$tagimgview->setproperty('atributos',$atributos);
	$tagimgviewinhab->setproperty('atributos',$atributos);

	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	# Armo celda de Visualizacion
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	my $link_href;
	my $path;
	if ( $object->getProperty('id_sucursal') eq 1 )
	{
		my $new_path = Ope::Documento->getImgRouteView($id_imagen);
		$linktag->setproperty('href',  $new_path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 2)
	{
		$link_href = $Ope::Config::dirimagenes_uk . "/" . $id_imagen . "." . $Ope::Config::ext_img;
		if (-e $link_href) {
			$path = $link_href;
		} else {
			$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_uk . '/' . $id_imagen . '.' . $Cmp::Config::ext_img_web;
		}
		$linktag->setproperty('href',  $path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 3)
	{
		$link_href = $Ope::Config::dirimagenes_uy . "/" . $id_imagen . "." . $Ope::Config::ext_img;
		if (-e $link_href) {
			$path = $link_href;
		} else {
			$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_uy . '/' . $id_imagen . '.' . $Cmp::Config::ext_img_web;
		}
		$linktag->setproperty('href',  $path ) ;
	}
	#$linktag->setproperty('href', $Ope::Config::cgiviewimagenes . "?action=view&id=" . $id_imagen);
	$linktag->setproperty('content',$tagimgview->gethtml());
	my $atributos=undef;
	$atributos->{'target'}='_blank';
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','view');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	if  ( $id_imagen  )
		{$tag->setproperty('content',$linktag->gethtml());}
	else
		{$tag->setproperty('content',$tagimgviewinhab->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();
	

	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

sub equal {
    my ($A, $B, $dp) = @_;

    return sprintf("%.${dp}g", $A) eq sprintf("%.${dp}g", $B);
}
sub quitarReclamo {

	my $object 			= shift;
	my $sucursal_aux	= shift;
	my $tipo			= shift;
	
	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $object->getProperty('id_sucursal'));
	
	my $query		= Std::Query->new($object->{'CONEXION'});

	my $txtconsulta 		= "";
	
	$txtconsulta = " INSERT INTO isa_reclamos ";
	$txtconsulta .= "( ";
	$txtconsulta .= " [id_sucursal] ,[nro_operacion], [t_comp], [n_comp], [cod_provee]";
    $txtconsulta .= " ,[id_motivo] , [descripcion], [id_usuario], [reclamado]) ";
    $txtconsulta .= " VALUES ( " ;
	$txtconsulta .= " " 	. $object->getProperty('id_sucursal') . " ";	
	$txtconsulta .= " , '" 	. $object->getProperty('nro_operacion') . "'";	
	$txtconsulta .= " , '" 	. $object->getProperty('t_comp') . "'";	    
    $txtconsulta .= " , '" 	. $object->getProperty('n_comp') . "'";	    
    $txtconsulta .= " , '" 	. $object->getProperty('cod_provee') . "'";	    
    $txtconsulta .= " , '" 	. $object->getProperty('id_motivo') . "'";	    
    $txtconsulta .= " , '" 	. $object->getProperty('descripcion') . "'";	    
	$txtconsulta .= " , '" 	. $object->getProperty('id_usuario') . "'";	    
	$txtconsulta .= " , '0'";	    
	$txtconsulta .= " ) ";
	
	$query->ejecutatran($txtconsulta);

	
		
	my $queryst 	 = " UPDATE " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacomprobantescpa;
	$queryst 		.=	" SET Estado_Aut = '' " .
						  " WHERE COD_PROVEE ='" . $object->getProperty('cod_provee') . "' " . 
						  "   AND T_COMP = '" .  $object->getProperty('t_comp') . "' " .
						  "   AND N_COMP = '" .  $object->getProperty('n_comp') . "' ";						  
						  
	$Std::Config::debugging_digikol->ShowOnDebug('Factura.pm --> update comprobante: ' . $queryst . " --- "  . '<br>');
			
	return $query->ejecutatran($queryst);
}
sub insertReclamo {
	my $object			= shift;

	
	my $query       		= Std::Query->new( $object->{'CONEXION'} );
	my $fecha_attached 		= Std::Fecha->new();
	my $result				= "";
	my $txtconsulta 		= "";
	
	$txtconsulta = " INSERT INTO isa_reclamos ";
	$txtconsulta .= "( ";
	$txtconsulta .= " [id_sucursal] ,[nro_operacion], [t_comp], [n_comp], [cod_provee]";
    $txtconsulta .= " ,[id_motivo] , [descripcion], [id_usuario], [reclamado]) ";
    $txtconsulta .= " VALUES ( " ;
	$txtconsulta .= " " 	. $object->getProperty('id_sucursal') . " ";	
	$txtconsulta .= " , '" 	. $object->getProperty('nro_operacion') . "'";	
	$txtconsulta .= " , '" 	. $object->getProperty('t_comp') . "'";	    
    $txtconsulta .= " , '" 	. $object->getProperty('n_comp') . "'";	    
    $txtconsulta .= " , '" 	. $object->getProperty('cod_provee') . "'";	    
    $txtconsulta .= " , '" 	. $object->getProperty('id_motivo') . "'";	    
    $txtconsulta .= " , '" 	. $object->getProperty('descripcion') . "'";	    
	$txtconsulta .= " , '" 	. $object->getProperty('id_usuario') . "'";	    
	$txtconsulta .= " , '1'";	    
	$txtconsulta .= " ) ";

	$query->inittran(); 


	$Std::Config::debugging_digikol->ShowOnDebug('gen asoc imagen: ' . $txtconsulta . " --- "  . '<br>');
	$query->ejecutatran($txtconsulta);
	
	$result = $object->actualizoCompTango();

	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló actualizacion reclamo Tango.....<br>');
		$query->rollbacktran(); 
		return ( $result );
	}
	
	$query->committran(); 

	return ($result);	
	
}

sub getDatosReclamo {
	
	my $object	= shift;
	
	my $fechaaux 	= Std::Fecha->new();
	my $query       		= Std::Query->new( $object->{'CONEXION'} );
	my $queryst="";
	$queryst.=" SELECT ".$fechaaux->getSqlServerSelect('r.fecha_reclamado', 'fecha_reclamado')." ,r.id_usuario, m.motivo, r.descripcion
				FROM isa_reclamos r
				INNER JOIN isa_motivos_reclamo m on r.id_motivo = m.id_motivo
				WHERE r.t_comp 	= '" 	. $object->getProperty('t_comp') . "' 
				AND r.n_comp 		= '" 	. $object->getProperty('n_comp') . "'
				AND r.cod_provee 	= '" 	. $object->getProperty('cod_provee') . "'
				AND r.id_sucursal	= " 	. $object->getProperty('id_sucursal') . "
				AND r.reclamado 	= 1
				AND r.fecha_reclamado = ( SELECT MAX(r2.fecha_reclamado)
											FROM isa_reclamos r2
											WHERE r2.T_COMP = r.T_COMP
											AND r2.N_COMP = r.N_COMP
											AND r2.COD_PROVEE = r.COD_PROVEE
											AND r2.id_sucursal = r.id_sucursal)
				";
	

	
	
	my $q_rec 			= $query->queryrecord($queryst);
	##my $id_usuario 		= $q_rec->{'id_usuario'};
	
	return $q_rec;

}
1;
