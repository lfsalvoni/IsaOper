#!/usr/bin/perl
##############################################################################
# Nombre Clase: 	OC
# Ubicación:		Tango
# Descripción: 		Administra Ordenes de Compra en Tango
#
# Version:				1.00
# Fecha de Release:		05/09/2007
# Autor:				Diego Arcusin
##############################################################################
package Tango::OC;
use strict;

use Sys::Hostname;
use Ope::TipoCambio;
use Ope::Articulo;
use Tango::Factura;
use Tango::ND;

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_sucursal		= shift;
	my $id_oc			= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $id_oc	ne "" && $id_sucursal ne "" ) {
		$object->getDatosOC($id_sucursal, $id_oc);
	}
	else {
		$object->inicializoOC();
	}

	return $object;
}
#----------------------------------------------------------------------------
#  getDatosOC
#
# Carga la información de la cabecera de la OC en el objeto OC
#
#----------------------------------------------------------------------------
sub getDatosOC {
	my $object      = shift;
	my $id_sucursal = shift;
	my $id_oc 		= shift;

	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal); 
	
	my $fechaaux = Std::Fecha->new();

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" 	ID_CPA35, ";
	$queryst.= $fechaaux->getSqlServerSelect('FEC_EMISIO', 'FEC_EMISIO') . ", ";
	$queryst.=" 	N_ORDEN_CO, ";
	$queryst.=" 	COD_PROVEE, ";
	$queryst.=" 	ESTADO, ";
	$queryst.=" 	TALONARIO, ";
	$queryst.=" 	COD_CLASIF, ";
	$queryst.=" 	ioc.id_operacion ";
	$queryst.=" FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacab_oc
					. " LEFT JOIN isa_operaciones_cab ioc ON ( ioc.nro_ext_operacion = COD_CLASIF  COLLATE Modern_Spanish_CI_AI ) " ;
	$queryst.=" WHERE N_ORDEN_CO = '" . $id_oc . "' ";

	$Std::Config::debugging_digikol->ShowOnDebug('getDatosOC: ' . $queryst . '<br>');
	my $query_rec = $query->queryrecord($queryst);

	$object->setProperty('ID_CPA35',		$query_rec->{'ID_CPA35'} );
	$object->setProperty('N_ORDEN_CO',		$query_rec->{'N_ORDEN_CO'} );
	$object->setProperty('FEC_EMISIO',		$query_rec->{'FEC_EMISIO'} );
	$object->setProperty('COD_PROVEE',		$query_rec->{'COD_PROVEE'} );
	$object->setProperty('ESTADO',			$query_rec->{'ESTADO'} );
	$object->setProperty('TALONARIO',		$query_rec->{'TALONARIO'} );
	$object->setProperty('COD_CLASIF',		$query_rec->{'COD_CLASIF'} );
	$object->setProperty('id_sucursal',		$id_sucursal );
	$object->setProperty('id_operacion',	$query_rec->{'id_operacion'} );

	return 1;
}


#----------------------------------------------------------------------------
#  inicializoOC
#
# Inicializa el objeto OC
#
#----------------------------------------------------------------------------
sub inicializoOC{
	my $object = shift;
	
	$Std::Config::debugging_digikol->ShowOnDebug('OC.pm: Inicializo OC <br> ');

	my $obj_fecha = Std::Fecha->new(); #Incializo Objeto fecha con Fecha de Hoy
	my $obj_hora  = Std::Hora->new();  #Incializo Objeto fecha con Hora Actual

	my $hostlocal = hostname;

	my $obj_tipo_cambio = Ope::TipoCambio->new($object->{'CONEXION'}); #Busco el Tipo de Cambio

	### USO INTERNO
	$object->setProperty('id_proveedor',	'');
	$object->setProperty('obj_operacion',	'');
	$object->setProperty('id_sucursal',		'');
	### USO INTERNO
	$object->setProperty('id_oc',	   		'');
	$object->setProperty('CANTITEMS',	  	'');
	### CAMPOS TANGO
	$object->setProperty('ID_CPA35',	'NULL'); 		# ID ¿Secuencial?
	$object->setProperty('FILLER',	  	'');			#
	$object->setProperty('AUTORIZO',	'ISA');			#
	$object->setProperty('COD_COMPRA',	'GCH'); 		# Codigo de Gonzalo
	$object->setProperty('COD_LISTA',	'0'); 			# Confirmar
	$object->setProperty('COD_PROVEE',	''); 			# Se setea en la clase al asignar el ID de proveedor
	$object->setProperty('COND_COMPR',	'3'); 			# Condición de Compra default: '3' = 15 días
	$object->setProperty('CONGELA',		'0'); 			#
	$object->setProperty('COTIZ',		$obj_tipo_cambio->getProperty('tipo_cambio')); 	# Traigo la cotización
	$object->setProperty('ESTADO',		'3'); 			# ESTADO DEFAULT: 3 -> EMITIDA
	$object->setProperty('EXPORTADO',	'0'); 			#
	$object->setProperty('FEC_AUTORIZ',	$obj_fecha->getFecha('DB')); 	# 
	$object->setProperty('FEC_EMISIO',	$obj_fecha->getFecha('DB')); 	# FECHA DE HOY - CONFIRMAR
	$object->setProperty('FEC_GENER',	$obj_fecha->getFecha('DB')); 	# FECHA DE HOY - CONFIRMAR
	$object->setProperty('FEC_VIGENC',	'1800/01/01'); 	# DEFINIR - PENDIENTE!!!!!!!!!!
	$object->setProperty('HORA_AUTOR',	$obj_hora->getHora('%H%M')); 	#
	$object->setProperty('INC_II',		'N'); 			#
	$object->setProperty('INC_IVA',		'N'); 			#
	$object->setProperty('LEYENDA_1',	''); 			#
	$object->setProperty('LEYENDA_2',	''); 			#
	$object->setProperty('LEYENDA_3',	''); 			#
	$object->setProperty('LEYENDA_4',	''); 			#
	$object->setProperty('LEYENDA_5',	''); 			#
	$object->setProperty('MON_CTE',		'0'); 			# CONFIRMAR
	$object->setProperty('N_ORDEN_CO',	''); 			# SE SETEA A POSTERIORI AL MOMENTO DE GRABAR
	$object->setProperty('NRO_SUCURS',	'0'); 			# CONFIRMAR
	$object->setProperty('OBSERVACIO',	''); 			#
	$object->setProperty('PORC_BONIF',	'0'); 			#
	$object->setProperty('TALONARIO',	'1'); 			# Talonario 1
	$object->setProperty('TOTAL_BONI',	'0'); 			#
	$object->setProperty('TOTAL_II',	'0'); 			#
	$object->setProperty('TOTAL_IVA',	'0'); 			#
	$object->setProperty('COD_CLASIF',	''); 			#
	$object->setProperty('FECHA_INGRESO',		$obj_fecha->getFecha('DB')); 
	$object->setProperty('HORA_INGRESO', 		$obj_hora->getHora('%H%M%S'));
	$object->setProperty('USUARIO_INGRESO', 	'ISA');
	$object->setProperty('TERMINAL_INGRESO', 	 $hostlocal);
	$object->setProperty('METODO_EXPORTACION_OC', 	 'NO_CONTROLA');
	
	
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

#===============================================================
# Función : 		GetDatosLineaOC
# Parámetros: 	nro_linea (numérico)
# Descripcion: 	Retorna una arreglo con la línea o todas las líneas de una OC.
#===============================================================
sub GetDatosLineaOC() {
	my $object			= shift;
	my $nro_linea		= shift;

	my $sucursal_aux = Ope::Sucursal->new( $object->{'CONEXION'}, $object->getProperty('id_sucursal'));
    $Std::Config::debugging_digikol->ShowOnDebug('GETIMPORTELINEAOC Sucursal : ' .   $object->getProperty('id_sucursal') . ' <br>');
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_rec	= "";
	my $queryst  = " SELECT * ";
	$queryst	.="  FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaitems_oc;
	$queryst	.= " WHERE N_ORDEN_CO = '" . $object->getProperty('N_ORDEN_CO') . "' ";
	if ( $nro_linea ) 
	{ 		
		$queryst.="   AND N_RENGL_OC =  " . $nro_linea . " "; 
		 $Std::Config::debugging_digikol->ShowOnDebug('GETIMPORTELINEAOC consulta con linea: ' .   $queryst . ' <br>');
		$query_rec = $query->queryrecord($queryst);
		return $query_rec;
	}else{
		$Std::Config::debugging_digikol->ShowOnDebug('GETIMPORTELINEAOC consulta sin linea: ' .   $queryst . ' <br>');
		$query->querymultiple($queryst);
		return ( $query->getfilas(), $query->getcantfilas() );
	}
	
}

#===============================================================
# Función : 		GetDatosLineaOC_confact
# Parámetros: 	nro_linea (numérico)
# Descripcion: 	Retorna un valor char si hay una factura de proveedor asociada a la línea de la OC
#===============================================================
sub GetDatosLineaOC_confact() {
	my $object			= shift;
	my $nro_linea		= shift;

	my $sucursal_aux = Ope::Sucursal->new( $object->{'CONEXION'}, $object->getProperty('id_sucursal'));
	$sucursal_aux->getTablaOCFacturas();
	
	my $query      	= Std::Query->new( $object->{'CONEXION'} );
	my $queryst      = " SELECT  distinct 'Y' as factura ";
	$queryst  		.= " FROM    " . $sucursal_aux->getProperty('tabla_relacion_OC_FAC') . " ifpt ";
	$queryst  		.= " WHERE  ifpt.n_orden_co		= '" . $object->getProperty('N_ORDEN_CO') . "' ";  
	$queryst  		.= " AND    ifpt.n_rengl_oc		= "  . $nro_linea ." ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('existe factura???? : ' . $queryst  . ' <br>');	
		
	my $query_rec 		= $query->queryrecord($queryst);
	my $existe          = $query_rec->{'factura'} ; 
	$Std::Config::debugging_digikol->ShowOnDebug('existe factura???? : ' . $existe  . ' <br>');	
	return $existe;
}

#===============================================================
# Función : 		GetImporteLineaOC
# Parámetros: 	nro_linea (numérico)
# Descripcion: 	Retorna importe de cada línea de la OC
#===============================================================

sub GetImporteLineaOC() {
	my $object			= shift;
	my $nro_linea		= shift;

	my $sucursal_aux = Ope::Sucursal->new( $object->{'CONEXION'}, $object->getProperty('id_sucursal'));
    $Std::Config::debugging_digikol->ShowOnDebug('GETIMPORTELINEAOC Sucursal : ' .   $object->getProperty('id_sucursal') . ' <br>');	
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" 	CAN_PEDIDA, ";
	$queryst.=" 	PRECIO ";
	$queryst.=" FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaitems_oc;
	$queryst.=" WHERE N_ORDEN_CO = '" . $object->getProperty('N_ORDEN_CO') . "' ";
	$queryst.="   AND N_RENGL_OC =  " . $nro_linea . " ";

	$Std::Config::debugging_digikol->ShowOnDebug('GETIMPORTELINEAOC : ' . $queryst  . ' <br>');
	my $query_rec = $query->queryrecord($queryst);

	my $importe = $query_rec->{'CAN_PEDIDA'} * $query_rec->{'PRECIO'};

	return $importe
}

#===============================================================
# Función : 		GetImporteTotalOC
# Parámetros: 	
# Descripcion: 	Graba en el objeto el importe total
#===============================================================

sub GetImporteTotalOC() {
	my $object			= shift;
	

	my $sucursal_aux = Ope::Sucursal->new( $object->{'CONEXION'}, $object->getProperty('id_sucursal'));
    $Std::Config::debugging_digikol->ShowOnDebug('GETIMPORTELINEAOC Sucursal : ' .   $object->getProperty('id_sucursal') . ' <br>');	
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT sum(CAN_PEDIDA  * PRECIO) TotalOC ";
	$queryst.=" FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaitems_oc;
	$queryst.=" WHERE N_ORDEN_CO = '" . $object->getProperty('N_ORDEN_CO') . "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('GetImporteTotalOC : ' . $queryst  . ' <br>');
	my $query_rec = $query->queryrecord($queryst);

	$object->setProperty('totalOC', $query_rec->{'TotalOC'});

	return ;
}

sub GetCantRecibidaLineaOC() {
	my $object			= shift;
	my $nro_linea		= shift;

	my $sucursal_aux = Ope::Sucursal->new( $object->{'CONEXION'}, $object->getProperty('id_sucursal'));

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" 	CAN_RECIBI ";
	$queryst.=" FROM " . $sucursal_aux->getProperty('dblink') .  $Tango::Config::tablaitems_oc;
	###$queryst.=" WHERE ltrim(N_ORDEN_CO) = ltrim('" . $object->getProperty('N_ORDEN_CO') . "') ";
	$queryst.=" WHERE N_ORDEN_CO = '" . $object->getProperty('N_ORDEN_CO') . "' ";
	$queryst.="   AND N_RENGL_OC =  " . $nro_linea . " ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('GetCantRecibidaLineaOC : ' . $queryst  . ' <br>');
	my $query_rec = $query->queryrecord($queryst);

	return $query_rec->{'CAN_RECIBI'}
}

sub GetImporteFacturasLineaOC() {
	my $object		= shift;
	my $nro_linea		= shift;
	
	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'},  $object->getProperty('id_sucursal'));
	$sucursal_aux->getTablaOCFacturas();
	
	my $queryst="";
	$queryst.=" SELECT  round(sum(imp_neto_p) ,2) as total_factura ";
	$queryst.=" FROM   " . $sucursal_aux->getProperty('tabla_relacion_OC_FAC');
    $queryst.=" WHERE   N_ORDEN_CO = '" . $object->getProperty('N_ORDEN_CO') . "' ";
	$queryst.=" AND     N_RENGL_OC =  " . $nro_linea . " ";
	$queryst.=" AND    mon_cte	  = 0 ";
	$queryst.=" UNION ALL ";
	$queryst.=" SELECT  round(sum(imp_neto_p/cotizacion) ,2) as total_factura ";
	$queryst.=" FROM    " . $sucursal_aux->getProperty('tabla_relacion_OC_FAC');
	$queryst.=" WHERE  N_ORDEN_CO = '" . $object->getProperty('N_ORDEN_CO') . "' ";
	$queryst.=" AND     N_RENGL_OC =  " . $nro_linea . " ";
	$queryst.=" AND    mon_cte	  = 1 ";


	$Std::Config::debugging_digikol->ShowOnDebug('OC PM -- > TRAIGO IMPORTE FACTURAS: ' . $queryst . '<br>');
	my $tot_oc	= 0;
	my $queryFact	= Std::Query->new($object->{'CONEXION'});

	$queryFact->querymultiple($queryst);
	my $arregloimportesfac	= $queryFact->getfilas();
	my $canttiposimporte   	= $queryFact->getcantfilas();

	for (my $x_imps=0; $x_imps<$canttiposimporte; $x_imps++)
	 { 	
		
		#==== Acumulo Totalizadores
		$tot_oc += $arregloimportesfac->[$x_imps]{'total_factura'};
	}

    return $tot_oc;
}


sub ActualizarLineaOC () {
    my $object = shift;
    my $nro_linea = shift;
    my $precio_unitario = shift;
    my $cantidad = shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $object->getProperty('id_sucursal'));

	## ACTUALIZO RENGLON
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaitems_oc .  "  SET ";
	$txtconsulta .= "   precio	    		=   " . $precio_unitario 		. " , ";
	$txtconsulta .= "   precio_pan			=   " . $precio_unitario 		. " , ";
	$txtconsulta .= "   can_pedida			=   " . $cantidad 		. " , ";
	$txtconsulta .= "   can_pendie			=   " . $cantidad 		. " , ";
	$txtconsulta .= "   can_pedida_pantalla	=   " . $cantidad 		. " , ";
	$txtconsulta .= "   importe_exento		=   " . $cantidad * $precio_unitario . ",  ";
	$txtconsulta .= "   total				=   " . $cantidad * $precio_unitario . "  ";
	##$txtconsulta .= "WHERE ltrim(N_ORDEN_CO) = ltrim('" . $object->getProperty('N_ORDEN_CO') . "') ";
	$txtconsulta .=" WHERE  N_ORDEN_CO = '" . $object->getProperty('N_ORDEN_CO') . "' ";
	$txtconsulta .= "  AND N_RENGL_OC =  " . $nro_linea . " ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('OC.pm --> Actualizo RENGLON OC : ' 	. $txtconsulta . '<br>');

	$query->ejecuta($txtconsulta);
	
	## SUMO NUEVO IMPORTE RENGLONES
	$txtconsulta  = " SELECT  SUM (CAN_PENDIE * PRECIO) as  suma_pendiente " ;
	$txtconsulta .= " FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaitems_oc  ;
	$txtconsulta .= " WHERE N_ORDEN_CO = '" . $object->getProperty('N_ORDEN_CO') . "' ";
	$Std::Config::debugging_digikol->ShowOnDebug('OC.pm --> Obtengo Nueva suma total renglones : ' 	. $txtconsulta . '<br>');

	my $query_rec = $query->queryrecord($txtconsulta);

	## ACTUALIZO ESTADO Y SALDO OC CABECERA.
	$txtconsulta  = "UPDATE " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacab_oc .  "  SET ";
	$txtconsulta .= "   ESTADO	   		=   3 , 
						IMPORTE_EXENTO 	= " .  	$query_rec->{'suma_pendiente'} . " , 
						TOTAL_EXT		= " .   $query_rec->{'suma_pendiente'} . " , 
						SUBTOTAL_EXT	= " .   $query_rec->{'suma_pendiente'} . " , 
						TOTAL_CTE		= " .   $query_rec->{'suma_pendiente'} . " * COTIZ ,
						SUBTOTAL_CTE	= " .   $query_rec->{'suma_pendiente'} . " * COTIZ " ; 
	###$txtconsulta .= "WHERE ltrim(N_ORDEN_CO) = ltrim('" . $object->getProperty('N_ORDEN_CO') . "') ";
	$txtconsulta .= "WHERE N_ORDEN_CO = '" . $object->getProperty('N_ORDEN_CO') . "' ";
	$Std::Config::debugging_digikol->ShowOnDebug('OC.pm --> Actualizo cabecera OC : ' 	. $txtconsulta . '<br>');
	$query->ejecuta($txtconsulta);

    return;
}

sub GetOperacionLineaOC() {
	my $object			= shift;
	my $nro_linea		= shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT id_operacion ";
	$queryst.=" FROM isa_operaciones_items ";
	$queryst.=" WHERE id_oc_tango 		= '" . $object->getProperty('N_ORDEN_CO') . "' ";
	$queryst.="   AND id_linea_oc_tango =  " . $nro_linea . " ";
	$queryst.="   AND id_sucursal 		=  " .  $object->getProperty('id_sucursal');
	
	$Std::Config::debugging_digikol->ShowOnDebug('GetOperacionLineaOC: ' 	. $queryst . '<br>');

	my $query_rec = $query->queryrecord($queryst);

	$Std::Config::debugging_digikol->ShowOnDebug('GetOperacionLineaOC: ID operacion ' 	. $query_rec->{'id_operacion'}. '<br>');
	return $query_rec->{'id_operacion'};
}

sub GetPuertoLineaOC() {
	my $object			= shift;
	my $nro_linea		= shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT ip.id_puerto, ii.parada ";
	$queryst.=" FROM isa_operaciones_items ii, isa_operaciones_puertos ip ";
	$queryst.=" WHERE ii.id_oc_tango 		= '" . $object->getProperty('N_ORDEN_CO') . "' ";
	$queryst.="   AND ii.id_linea_oc_tango  =  " . $nro_linea . " ";
	$queryst.="   AND ii.id_sucursal 		=  " . $object->getProperty('id_sucursal') . " ";
	$queryst.="   AND ii.id_operacion 		=  ip.id_operacion ";
	$queryst.="   AND ii.parada 			=  ip.parada ";

	my $query_rec = $query->queryrecord($queryst);
	my $v_puerto = $query_rec->{'id_puerto'};
	if ( !$v_puerto){
		$v_puerto = 'GEN';
	}	

	return $v_puerto;
}



sub GetOperacion() {
	my $object			= shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT * ";
	$queryst.=" FROM isa_operaciones_items ";
	$queryst.=" WHERE id_oc_tango 		= '" . $object->getProperty('N_ORDEN_CO') . "' ";
	$queryst.="  AND id_sucursal 		=  " . $object->getProperty('id_sucursal') . " ";
	$Std::Config::debugging_digikol->ShowOnDebug('GetOperacion: ' 
	. $queryst . '<br>');
	my $query_rec = $query->queryrecord($queryst);

	$Std::Config::debugging_digikol->ShowOnDebug('Operacion de la OC: ' 
	. $query_rec->{'id_operacion'} . '<br>');
	return $query_rec->{'id_operacion'};
}

sub addItem{
	my $object		= shift;
	my $parada		= shift;
	my $linea		= shift;
	my $id_item		= shift;
	my $precio		= shift;
	my $cant		= shift;

	my $errores = "";

	my $obj_articulo = Ope::Articulo->new($object->{'CONEXION'} , $object->getProperty('id_sucursal'), $id_item);
	$obj_articulo->getCodTango();

	if (!$obj_articulo->getProperty('cod_tango'))
		{
			 $errores.="No se encontró el Código de Tango para el Item: " . $id_item . "<br>";
			 return $errores;
		}

	$object->{'CANTITEMS'}++;
	my $indice=$object->{'CANTITEMS'};

    $Std::Config::debugging_digikol->ShowOnDebug('OC.pm --> addItem : Cantidad de items: ' . $indice . " --- "  . 
											$obj_articulo->getProperty('cod_tango') . '<br>');

	$object->{'LIST_ITEMS'}->{$indice}		= $obj_articulo->getProperty('cod_tango');
	$object->{'LIST_PRECIOS'}->{$indice}	= $precio;
	$object->{'LIST_CANTIDADES'}->{$indice}	= $cant;
	$object->{'LIST_PARADAS'}->{$indice}	= $parada;
	$object->{'LIST_LINEAS'}->{$indice}		= $linea;

	return $errores;
}



### sub insert de la OC
sub generarOCenTango {
	my $object   	    = shift;

	my $errores = "";

	#=======================================
	# Asigno el Código de Proveedor
	#=======================================
	if (!$object->getProperty('id_proveedor'))
		{
			 $errores.="No se recibió el ID del proveedor.<br>";
			 return $errores;
		}

	my $prestador 		= Ope::Prestador->new( $object->{'CONEXION'},$object->getProperty('id_sucursal'), $object->getProperty('id_proveedor'));
	if (!$prestador->getProperty('cod_ext_proveedor'))
		{
			 $errores.="No se encontró el Código de Proveedor para: " . $object->getProperty('id_proveedor') . "<br>";
			 return $errores;
		}

	$object->setProperty('COD_PROVEE',$prestador->getProperty('cod_ext_proveedor'));

	if ($errores)
		{return $errores;}

	#================================================
	# Traigo Datos de la Operación (Si no me viene)
	#================================================
	if (!$object->getProperty('obj_operacion'))
		{
			my $operacion	= Ope::Operacion->new($object->{'CONEXION'},$object->getProperty('id_operacion'));
			if (!$operacion->getProperty('id_operacion'))
				{
					 $errores.="No se puede cargar los datos de la operación " . $object->getProperty('id_operacion') . "<br>";
					 return $errores;
				}

			$object->setProperty('obj_operacion',$operacion);
		}
	
	my $operacion=$object->getProperty('obj_operacion');
	$object->setProperty('COD_CLASIF', $operacion->getProperty('nro_ext_operacion'));
	$object->setProperty('id_buque', $operacion->getProperty('id_buque'));
	
	#=======================================
	# Inicio insert 
	#=======================================
	$Std::Config::debugging_digikol->ShowOnDebug('===================================================================================<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('OC.PM -- > BEGIN TRANSACCION ... <br>');
	$Std::Config::debugging_digikol->ShowOnDebug('===================================================================================<br>');
	my $query	= Std::Query->new($object->{'CONEXION'});		
	$query->inittran(); 
	
	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'} , $object->getProperty('id_sucursal')); 
	
	$errores.=$object->generoNroOC($query, $sucursal_aux->getProperty('dblink'));
	if ($errores)
	{	
		$Std::Config::debugging_digikol->ShowOnDebug(' Fallo obtener nro de OC de la tabla de talonarios. No continuo .....<br>');
		$query->rollbacktran(); 
		return ( $errores );
	}
		
	
	##($id_cpa35, $errores )=$object->generoIDtablasOC($query, , '35');
	my $queryst 		= " SELECT NEXT VALUE FOR " . $sucursal_aux->getProperty('dblink') . "SEQUENCE_CPA35 AS id_cpa35_next " ;
	my $idcpa35_rec     = $query->queryrecord($queryst);
			
	my $id_cpa35 = $idcpa35_rec->{'id_cpa35_next'};
	if (!$id_cpa35)
	{	
		$Std::Config::debugging_digikol->ShowOnDebug(' Fallo obtener ID Tabla CPA35.<br>' . $errores . ' No continuo .....<br>');
		$query->rollbacktran(); 
		return ( $errores );
	}
	
	my $total_importe_oc = 0.0;
	
	$Std::Config::debugging_digikol->ShowOnDebug('OC.PM -- > CantItems en GenerarOCentango: ' . $object->getProperty('CANTITEMS') . '<br>');

	for (my $x_item=1; $x_item<=$object->getProperty('CANTITEMS'); $x_item++)
	 {
	    $Std::Config::debugging_digikol->ShowOnDebug('OC.PM -- > En el for......' . $object->{'LIST_PRECIOS'}->{$x_item});
		$total_importe_oc = $total_importe_oc + $object->{'LIST_PRECIOS'}->{$x_item};
		$errores .= $object->graboItemOC($x_item, '', $query, $id_cpa35, $sucursal_aux->getProperty('dblink'));
		if ( $errores )
		{
			$Std::Config::debugging_digikol->ShowOnDebug(' Fallo Grabar renglon. No continuo .....<br>');
			$query->rollbacktran(); 
			return ( $errores )
		}
		$errores .= $object->actualizoItemOperacion($x_item, '', $query);
		if ( $errores )
		{
			$Std::Config::debugging_digikol->ShowOnDebug(' Fallo Actualizar tabla de ISA operacion ITEMS. No continuo .....<br>');
			$query->rollbacktran(); 
			return ( $errores )
		}
	 }	
	
	#=======================================
	# Grabo la Cabecera de la Operacion
	#=======================================
	$errores .= $object->graboCabeceraOC($query, $sucursal_aux->getProperty('dblink'), $total_importe_oc, $id_cpa35);

   
    if (!$errores)
	{
		$query->committran();
	} else {
		$Std::Config::debugging_digikol->ShowOnDebug(' Fallo Grabar Cabecera. No continuo .....<br>');
		$query->rollbacktran(); 
		return ( $errores );
	
	}	
	

	return $errores;
}

sub generoIDtablasOC {

	my $object		= shift;
	my $query		= shift;
	my $db_link		= shift;
	my $id_tabla	= shift;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Busco dblink : ' . $db_link . " --- "  . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('Busco nro ID de la tabla : ' . $id_tabla . " --- "  . '<br>');
	
	
	my $campo		= "";
	my $tabla		= "";
	my $txt_errores	= "";
	
	if($id_tabla eq '35')
	{ 	$campo = 'ID_CPA35';
		$tabla = $Tango::Config::tablacab_oc;
	} elsif ($id_tabla eq '36')
	{ 	$campo = 'ID_CPA36';
		$tabla = $Tango::Config::tablaitems_oc;
		
	} elsif ($id_tabla eq '37')
	{ 	$campo = 'ID_CPA37';
		$tabla = $Tango::Config::tablaitems_ent_oc;
	}
	
	 my $queryst  = ' ';
    $queryst .= 'DECLARE @vnint table ( '; 
    $queryst .= '     ultimoid nvarchar(max)); '; 
    $queryst .= ' UPDATE ' . $db_link . $Tango::Config::tablaproviderid;
    $queryst .= ' SET ultimoid = ultimoid + 1';
    $queryst .= ' OUTPUT inserted.ultimoid INTO @vnint '; 
    $queryst .= ' WHERE tabla = \'' . $tabla . '\'; ';
    $queryst .= ' SELECT ultimoid as ' .  $campo . ' FROM @vnint; ';
	

    # Obtengo el ultimo numero utilizado 
    my $ncomp_rec 	= $query->queryrecord($queryst); 

    $Std::Config::debugging_digikol->ShowOnDebug('generoIDtablasOC --> ID_CPA: ' .  $ncomp_rec->{'' . $campo . ''} . " --- "  . '<br>');  
	
	if (!$ncomp_rec->{'' . $campo . ''})
	{
			$txt_errores = " No hay registros en la tabla PROVIDERID " ;
	}		
    return ($ncomp_rec->{'' . $campo . ''}, $txt_errores);
	
	# my $txtconsulta = " SELECT max(" . $campo . ") + 1 as prox_id FROM  " . $db_link .  $tabla ;
		
	# $Std::Config::debugging_digikol->ShowOnDebug('Busco nro ID de la tabla : ' . $txtconsulta . " --- "  . '<br>');
	# my $id_rec       	= $query->queryrecord($txtconsulta);
	# my $id_cpa		 	= $id_rec->{'prox_id'};
	
	# return $id_cpa;
	
	
}
	
sub graboCabeceraOC {
	my $object       	= shift;
	my $query			= shift;
	my $dblink			= shift;
	my $total_oc		= shift;
	my $id_cpa35		= shift;
	
	my $result = "";

	
	my $buque = Ope::Buque->new($object->{'CONEXION'},$object->getProperty('id_buque'));
	my $observaciones=$object->getProperty('COD_CLASIF') . " - " . $buque->getProperty('nombre');
	my $txtconsulta = "";
	
	
	my $cotiz	= "";
	my $id_gva81 = "";			   
	
	if (  $object->getProperty('id_sucursal')!= 1  && $object->getProperty('id_sucursal')!= 7 && $object->getProperty('id_sucursal')!= 10)
	{
		$cotiz = 1;
	} else
	{	
		### Obtengo cotización de la tabla de parametros de compra - CPA10
		
		
		$txtconsulta = "  SELECT COTIZACION " ;
		$txtconsulta .= "  FROM " . $dblink . $Tango::Config::tablaparametroscpa;
		
		$Std::Config::debugging_digikol->ShowOnDebug('OP.pm --> graboCabeceraOC  -- Traigo cotizacion CPA10 : ' . $txtconsulta . " --- "  . '<br>');
		my $id_rec       = $query->queryrecord($txtconsulta);
		
		if ( !$id_rec->{'COTIZACION'} )
		{
			$cotiz = 1;
		} else {
			$cotiz = $id_rec->{'COTIZACION'};
		}
	}		
		### Obtengo el ID del código de clasificacion asociado a la OC - GVA81
		
	$txtconsulta  = "  SELECT ID_GVA81 " ;
	$txtconsulta .= "  FROM " . $dblink . $Tango::Config::tablaoperaciones;
	$txtconsulta .= "  WHERE COD_CLASIF = '" . $object->getProperty('COD_CLASIF') . "' " ;
		
	$Std::Config::debugging_digikol->ShowOnDebug('OP.pm --> graboCabeceraOC  -- Traigo ID de GVA81 : ' . $txtconsulta . " --- "  . '<br>');
	my $id_rec       = $query->queryrecord($txtconsulta);
	$id_gva81 = $id_rec->{'ID_GVA81'};
	
	if ( !$id_gva81) 
	{	
		$result = "Debe cargarse el COD de CLASIFICACION en la base destino!. " ;
		return $result;
	}	

	#=======================================
	# Grabo la Cabecera de la Orden de Compra
	#=======================================
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO " . $dblink . $Tango::Config::tablacab_oc . " ( ";
	$txtconsulta .= "   ID_CPA35, ";
	$txtconsulta .= "   FILLER, ";
	$txtconsulta .= "   AUTORIZO, ";
	$txtconsulta .= "   COD_COMPRA, ";
	$txtconsulta .= "   COD_LISTA, ";
	$txtconsulta .= "   COD_PROVEE, ";
	$txtconsulta .= "   COND_COMPR, ";
	$txtconsulta .= "   CONGELA, ";
	$txtconsulta .= "   COTIZ, ";
	$txtconsulta .= "   ESTADO, ";
	$txtconsulta .= "   EXPORTADO, ";
	$txtconsulta .= "   FEC_AUTORI, ";
	$txtconsulta .= "   FEC_EMISIO, ";
	$txtconsulta .= "   FEC_GENER, ";
	$txtconsulta .= "   FEC_VIGENC, ";
	$txtconsulta .= "   HORA_AUTOR, ";
	$txtconsulta .= "   INC_II, ";
	$txtconsulta .= "   INC_IVA, ";
	$txtconsulta .= "   LEYENDA_1, ";
	$txtconsulta .= "   LEYENDA_2, ";
	$txtconsulta .= "   LEYENDA_3, ";
	$txtconsulta .= "   LEYENDA_4, ";
	$txtconsulta .= "   LEYENDA_5, ";
	$txtconsulta .= "   MON_CTE, ";
	$txtconsulta .= "   N_ORDEN_CO, ";
	$txtconsulta .= "   NRO_SUCURS, ";
	$txtconsulta .= "   OBSERVACIO, ";
	$txtconsulta .= "   PORC_BONIF, ";
	$txtconsulta .= "   TALONARIO, ";
	$txtconsulta .= "   TOTAL_BONI, ";
	$txtconsulta .= "   TOTAL_II, ";
	$txtconsulta .= "   TOTAL_IVA, ";
	$txtconsulta .= "   COD_CLASIF, ";
	$txtconsulta .= "   FECHA_INGRESO, ";
	$txtconsulta .= "   HORA_INGRESO, ";
	$txtconsulta .= "   USUARIO_INGRESO, ";
	$txtconsulta .= "   TERMINAL_INGRESO, ";
	$txtconsulta .= "   TERM_AUTORIZACION, ";
	$txtconsulta .= "   IMPORTE_EXENTO, ";
	$txtconsulta .= "   TOTAL_CTE, ";
	$txtconsulta .= "   TOTAL_EXT, ";
	$txtconsulta .= "   SUBTOTAL_CTE, ";
	$txtconsulta .= "   SUBTOTAL_EXT, ";
	$txtconsulta .= "   ID_GVA81, ";							 
	$txtconsulta .= "   COD_CPA01, ";
	$txtconsulta .= "   METODO_EXPORTACION_OC ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "   '" . $id_cpa35 . "' ,";
	$txtconsulta .= "   '" . $object->getProperty('FILLER')		. "',";
	$txtconsulta .= "   '" . $object->getProperty('AUTORIZO')	. "',";
	$txtconsulta .= "   '" . $object->getProperty('COD_COMPRA') . "',";
	$txtconsulta .= "    " . $object->getProperty('COD_LISTA') 	. " ,";
	$txtconsulta .= "   '" . $object->getProperty('COD_PROVEE')	. "',";
	$txtconsulta .= "    " . $object->getProperty('COND_COMPR') . " ,";
	$txtconsulta .= "   '" . $object->getProperty('CONGELA')	. "',";
	$txtconsulta .= "    " . $cotiz								. " ,";
	$txtconsulta .= "    " . $object->getProperty('ESTADO')		. " ,";
	$txtconsulta .= "   '" . $object->getProperty('EXPORTADO')	. "',";
	$txtconsulta .= "   '" . $object->getProperty('FEC_EMISIO')	. "',";
	$txtconsulta .= "   '" . $object->getProperty('FEC_EMISIO')	. "',";
	$txtconsulta .= "   '" . $object->getProperty('FEC_GENER')	. "',";
	$txtconsulta .= "   '" . $object->getProperty('FEC_VIGENC')	. "',";
	$txtconsulta .= "   '" . $object->getProperty('HORA_AUTOR')	. "',";
	$txtconsulta .= "   '" . $object->getProperty('INC_II')		. "',";
	$txtconsulta .= "   '" . $object->getProperty('INC_IVA')	. "',";
	$txtconsulta .= "   '" . $object->getProperty('LEYENDA_1')	. "',";
	$txtconsulta .= "   '" . $object->getProperty('LEYENDA_2')	. "',";
	$txtconsulta .= "   '" . $object->getProperty('LEYENDA_3')	. "',";
	$txtconsulta .= "   '" . $object->getProperty('LEYENDA_4')	. "',";
	$txtconsulta .= "   '" . $object->getProperty('LEYENDA_5')	. "',";
	$txtconsulta .= "   '" . $object->getProperty('MON_CTE')	. "',";
	$txtconsulta .= "   '" . $object->getProperty('N_ORDEN_CO')	. "',";
	$txtconsulta .= "    " . $object->getProperty('NRO_SUCURS')	. " ,";
	$txtconsulta .= "   '" 	. substr($observaciones, 0, 30) 	. "',";
	$txtconsulta .= "    " . $object->getProperty('PORC_BONIF')	. " ,";
	$txtconsulta .= "    " . $object->getProperty('TALONARIO')	. " ,";
	$txtconsulta .= "    " . $object->getProperty('TOTAL_BONI')	. " ,";
	$txtconsulta .= "    " . $object->getProperty('TOTAL_II')	. " ,";
	$txtconsulta .= "    " . $object->getProperty('TOTAL_IVA')	. " ,";
	$txtconsulta .= "   '" . $object->getProperty('COD_CLASIF')	. "',  ";
	$txtconsulta .= "   '" . $object->getProperty('FECHA_INGRESO')	. "',  ";
	$txtconsulta .= "   '" . $object->getProperty('HORA_INGRESO')	. "',  ";
	$txtconsulta .= "   '" . $object->getProperty('USUARIO_INGRESO')	. "',  ";
	$txtconsulta .= "   '" . $object->getProperty('TERMINAL_INGRESO')	. "',  ";
	$txtconsulta .= "   '" . $object->getProperty('TERMINAL_INGRESO')	. "',  "; ### TERM AUTORIZACION
	$txtconsulta .= "   " . $total_oc .  ", ";
	$txtconsulta .= "   " . $total_oc * $cotiz . ", ";
	$txtconsulta .= "   " . $total_oc .  ", " ;
	$txtconsulta .= "   " . $total_oc * $cotiz . ", ";
	$txtconsulta .= "   " . $total_oc . ", " ;
	$txtconsulta .= "   " . $id_gva81 . ", " ;									   
	$txtconsulta .= "   '" . $object->getProperty('COD_PROVEE')	. "', " ;
	$txtconsulta .= "   '" . $object->getProperty('METODO_EXPORTACION_OC')	. "' " ;
	$txtconsulta .= " ) ";

	$Std::Config::debugging_digikol->ShowOnDebug('OC.pm --> : graboCabeceraOC : ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	return $result;
}

sub graboItemOC {
	my $object          = shift;
	my $x_item	    	= shift;
	my $x_extracosto    = shift;
	my $query			= shift;
	my $id_cpa35		= shift;
	my $dblink			= shift;

    $Std::Config::debugging_digikol->ShowOnDebug('OC.pm --> : graboItemOC : Renglon extracosto -- > ' . $x_extracosto .  '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('OC.pm --> : graboItemOC : Renglon xitem -- > ' . $x_item .  '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('OC.pm --> : graboItemOC : Renglon cpa35 -- > ' . $id_cpa35 .  '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('OC.pm --> : graboItemOC : Renglon dblink -- > ' . $dblink .  '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('OC.pm --> : graboItemOC : Cod Clasificación -- > ' . $object->getProperty('COD_CLASIF') .  '<br>');
	
	my $result = "";
	my $filler		= "";
	#my $cantidad 	= $object->{'LIST_CANTIDADES'}->{$x_item};
	# Se graba una cantidad fija para poder cargar varias facturas en tango.
	my $cantidad 	= $Tango::Config::cantidad_oc;
	my $can_recibi 	= "0";
	my $cierre		= "0";
	my $cod_articu	= $object->{'LIST_ITEMS'}->{$x_item};
	my $cod_deposi	= "00";
	my $talonario	= 1;
	## Tango ------------------------------------------------
	##my $cod_pre_co	= "US";
	my $id_medida_stock = 4;
	my $unidad_medida_seleccionada="C";
	#---------------------------------------
	my $impint		= "0";
	my $n_orden_co	= $object->getProperty('N_ORDEN_CO');
	my $n_rengl_oc  = "";
	
	my $articulo_aux = Ope::Articulo->new( $object->{'CONEXION'});
	$articulo_aux->getDatosArticuloFromTango( $object->getProperty('id_sucursal'), $cod_articu);
	my $unidad_medida_compra = $articulo_aux->getUnidadMedidaCompra();
	
	if ( !$unidad_medida_compra)
	{
		$result .= " El artículo " . substr($articulo_aux->getProperty('descripcion'), 0,30) . " NO tiene cargada unidad de medida de compra en TANGO. <br>";
		return $result;
	}
	
	$Std::Config::debugging_digikol->ShowOnDebug('OC.pm --> : graboItemOC : Orden de Compra -- > ' . $n_orden_co .  '<br>');
	if ( $x_extracosto ) {
	    $n_rengl_oc	= $x_extracosto;
	}else{
	    $n_rengl_oc	= $x_item;
	}
	my $porc_dto	= "0";
	$Std::Config::debugging_digikol->ShowOnDebug('OC.pm --> : graboItemOC : PRECIO OC: ' . $object->{'LIST_PRECIOS'}->{$x_item} . " --- "  . '<br>');
	my $precio		= $object->{'LIST_PRECIOS'}->{$x_item}/$cantidad;
	$Std::Config::debugging_digikol->ShowOnDebug('OC.pm --> : graboItemOC : PRECIO OC: ' . $precio . " --- "  . '<br>');
	my $fec_recep	= $object->getProperty('FEC_EMISIO');
	
	
	#=== llamo para buscar ID de la tabla CPA36
	# my $id_cpa36 = "";
	# (my $id_cpa36, $result )=  $object->generoIDtablasOC($query, $dblink, '36');
	my $queryst 		= " SELECT NEXT VALUE FOR " . $dblink . "SEQUENCE_CPA36 AS id_cpa36_next " ;
	my $idcpa36_rec     = $query->queryrecord($queryst);
			
	my $id_cpa36 = $idcpa36_rec->{'id_cpa36_next'};
	if (!$id_cpa36 ) 
		{ return " No se pudo conseguir ID para la tabla CPA36 - renglones de OC";}
	
	#=======================================
	# Grabo los Items de la Orden de Compra
	#=======================================
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO " . $dblink. $Tango::Config::tablaitems_oc . " ( ";
	$txtconsulta .= "   ID_CPA36, ";
	$txtconsulta .= "   FILLER, ";
	$txtconsulta .= "   CAN_EQUIVA, ";
	$txtconsulta .= "   CAN_PEDIDA, ";
	$txtconsulta .= "   CAN_PENDIE, ";
	$txtconsulta .= "   CAN_RECIBI, ";
	$txtconsulta .= "   CIERRE, ";
	$txtconsulta .= "   COD_ARTICU, ";
	$txtconsulta .= "   COD_DEPOSI, ";
	$txtconsulta .= "   ID_MEDIDA_STOCK, ";
	$txtconsulta .= "   UNIDAD_MEDIDA_SELECCIONADA, ";
	$txtconsulta .= "   ID_MEDIDA_COMPRA, ";
	$txtconsulta .= "   ESTADO, ";
	$txtconsulta .= "   IMPINT, ";
	$txtconsulta .= "   N_ORDEN_CO, ";
	$txtconsulta .= "   N_RENGL_OC, ";
	$txtconsulta .= "   PORC_DCTO, ";
	$txtconsulta .= "   PRECIO, ";
	$txtconsulta .= "   PRECIO_PAN, ";
	$txtconsulta .= "   COD_CLASIF, ";
	$txtconsulta .= "   IMPORTE_EXENTO,	";
	$txtconsulta .= "   PORC_IVA,	";
	$txtconsulta .= "   TOTAL,	";
	$txtconsulta .= "   TALONARIO,	";
	$txtconsulta .= "   DESCRIPCION_ARTICULO,	";
	$txtconsulta .= "   CAN_PEDIDA_PANTALLA,	";
	$txtconsulta .= "   PENDIENTE_FACTURAR,	";
	$txtconsulta .= "   ID_CPA35	";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    " . $id_cpa36		. " ,";  # Asumo ID Automático
	$txtconsulta .= "   '" . $filler		. "',";
	$txtconsulta .= "    " . "1"			. " ,";
	$txtconsulta .= "    " . $cantidad 		. " ,";
	$txtconsulta .= "    " . $cantidad		. " ,";
	$txtconsulta .= "    " . "0"			. " ,";
	$txtconsulta .= "   '" . $cierre		. "',";
	$txtconsulta .= "   '" . $cod_articu	. "',";
	$txtconsulta .= "   '" . $cod_deposi	. "',";
	$txtconsulta .= "    " . $id_medida_stock		. " ,";
	$txtconsulta .= "   '" . $unidad_medida_seleccionada	. "',";
	$txtconsulta .= "   '" . $unidad_medida_compra	. "',";
	$txtconsulta .= "   '" . $object->getProperty('ESTADO')	. "',";
	$txtconsulta .= "    " . $impint		. " ,";
	$txtconsulta .= "   '" . $n_orden_co	. "',";
	$txtconsulta .= "    " . $n_rengl_oc	. " ,";
	$txtconsulta .= "    " . $porc_dto		. " ,";
	$txtconsulta .= "    " . $precio		. " ,";
	$txtconsulta .= "    " . $precio		. " ,";
	$txtconsulta .= "   '" . $object->getProperty('COD_CLASIF')		. "',  ";
	$txtconsulta .= "    " . $object->{'LIST_PRECIOS'}->{$x_item}		. " ,";
	$txtconsulta .= "    " . $Tango::Config::porc_iva 	. ",  ";
	$txtconsulta .= "    " . $object->{'LIST_PRECIOS'}->{$x_item}		. ", ";
	$txtconsulta .= "    '" . $talonario		. "', ";
	$txtconsulta .= "    '" . substr($articulo_aux->getProperty('descripcion'), 0,30) . "', ";
	$txtconsulta .= "    " . $cantidad 		. " ,";
	$txtconsulta .= "    " . $cantidad 		. " ,";
	$txtconsulta .= "    " . $id_cpa35 		. " ";
	$txtconsulta .= " ) ";
	$Std::Config::debugging_digikol->ShowOnDebug('OC.pm --> : graboItemOC : Grabo linea OC: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	if ( $result )
		{ return $result;}
	
	
	#=======================================
	# Grabo el Plan de Entrega
	#=======================================
	
	#=== llamo para buscar ID de la tabla CPA37
	# (my $id_cpa37, $result) =  $object->generoIDtablasOC($query, $dblink, '37');
	
	# if ( $result )
		# { return $result;}
	

	my $obj_fecha_recep = Std::Fecha->new($fec_recep);
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO " .  $dblink . $Tango::Config::tablaitems_ent_oc . " ( ";
	$txtconsulta .= "   ID_CPA37, ";
	$txtconsulta .= "   FILLER, ";
	$txtconsulta .= "   CANTIDAD, ";
	$txtconsulta .= "   FEC_RECEPC, ";
	$txtconsulta .= "   N_ORDEN_CO, ";
	$txtconsulta .= "   N_RENGL_OC, ";
	$txtconsulta .= "   TALONARIO, ";
	$txtconsulta .= "   CANTIDAD_PANTALLA, ";
	$txtconsulta .= "   N_PLANE_OC, ";
	$txtconsulta .= "   ID_CPA35, ";
	$txtconsulta .= "   ID_CPA36 ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    NEXT VALUE FOR " .  $dblink . "SEQUENCE_CPA37 ,";  # Asumo ID Automático
	$txtconsulta .= "   '" . $filler		. "',";
	$txtconsulta .= "    " . $cantidad		. " ,";
	$txtconsulta .= "   '" . $obj_fecha_recep->getFecha('DB') . "',";
	$txtconsulta .= "   '" . $n_orden_co	. "',";
	$txtconsulta .= "    " . $n_rengl_oc	. ",  ";
	$txtconsulta .= "    " . $talonario	. ",  ";
	$txtconsulta .= "    " . $cantidad	. ",  ";
	$txtconsulta .= "     1,  ";
	$txtconsulta .= "    " . $id_cpa35	. ",  ";
	$txtconsulta .= "    " . $id_cpa36	. "  ";
	$txtconsulta .= " ) ";

	$Std::Config::debugging_digikol->ShowOnDebug('OC.pm --> : graboItemOC : Grabo plan de entrega: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	return $result;

}

sub generoNroOC {

	my $object       	= shift;
	my $query			= shift;
	my $db_link			= shift;

	#=======================================
	# Obtengo Ultimo Nro de Orden de Compra - CPA56
	#=======================================
	
	my $result = "";
		
	my $txtconsulta = "";
	$txtconsulta .= "SELECT " . $Tango::Config::nro_talonario . 
							", " . $Tango::Config::camproximonro_oc .
							", " . $Tango::Config::sucursal_oc ;
	$txtconsulta .= "  FROM " . $db_link . $Tango::Config::tablatalonarios_oc;
	$txtconsulta .= "   WHERE TIPO_COMP = '" . $Tango::Config::tipo_comp_oc . "' ";

	$Std::Config::debugging_digikol->ShowOnDebug('Busco talonario query : ' . $txtconsulta . " --- "  . '<br>');
	my $id_rec       = $query->queryrecord($txtconsulta);
	my $id_oc		 = $id_rec->{$Tango::Config::camproximonro_oc};
	my $sucursal_oc	 = $id_rec->{$Tango::Config::sucursal_oc};
	my $nro_talonario= $id_rec->{$Tango::Config::nro_talonario};

	if ( !$id_oc) {
		$id_oc=1;
	}
	
	$object->setProperty('id_oc', $id_oc);
	$object->setProperty('TALONARIO', $nro_talonario);

	my $numero_actual = Std::Numero->new($sucursal_oc . $id_oc);
	$object->setProperty('N_ORDEN_CO', " " . $numero_actual->CerosIzquierda(13));

	my $proximo_numero = Std::Numero->new($id_oc + 1);

	#=======================================
	# Grabo la Cabecera de la Operacion
	#=======================================
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE " . $db_link . $Tango::Config::tablatalonarios_oc;
	$txtconsulta .= "  SET " . $Tango::Config::camproximonro_oc . " = '"  . $proximo_numero->CerosIzquierda(8) . "' ";
	$txtconsulta .= "   WHERE TIPO_COMP = '" . $Tango::Config::tipo_comp_oc . "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Update talonario : ' . $txtconsulta . " --- "  . '<br>');

	$result = $query->ejecutatran($txtconsulta);
	
	return $result;
}

sub actualizoItemOperacion {
	my $object          = shift;
	my $x_item		    = shift;
	my $x_extra_costo   = shift;
	my $query			= shift;
	

	my $parada		= $object->{'LIST_PARADAS'}->{$x_item};
	my $linea		= $object->{'LIST_LINEAS'}->{$x_item};
	my $n_orden_co	= $object->getProperty('N_ORDEN_CO');
	my $n_rengl_oc = "";

	$Std::Config::debugging_digikol->ShowOnDebug('OC.pm --> actualizoItemOperacion : Renglon extracosto -- > ' . $x_extra_costo .  '<br>');
    if ( $x_extra_costo ) {
	    $n_rengl_oc	= $x_extra_costo;
	}else{
	    $n_rengl_oc	= $x_item;
	}

	my $operacion	= $object->getProperty('obj_operacion');
	my $id_operacion= $operacion->getProperty('id_operacion');

	#========================================================
	# Actualizo la línea en la tabla de Items de Operaciones
	#========================================================
	if (!$query)
	{
	
		$query       = Std::Query->new( $object->{'CONEXION'} );
	}
	
	my $txtconsulta = "";
	$txtconsulta .= " UPDATE isa_operaciones_items SET ";
	$txtconsulta .= "   id_oc_tango 		= '" . $n_orden_co 	. "', ";
	$txtconsulta .= "   id_linea_oc_tango   =  " . $n_rengl_oc 	. " ";
	$txtconsulta .= " WHERE id_operacion = " . $id_operacion	. "  ";
	$txtconsulta .= "   AND parada       = " . $parada			. "  ";
	$txtconsulta .= "   AND linea	 	 = " . $linea			. "  ";
	$Std::Config::debugging_digikol->ShowOnDebug('Actualizo tabla items con OC -- > ' . $txtconsulta .  '<br>');
	$query->ejecutatran($txtconsulta);
}

sub actualizoImporteCabOC {
	my $object          = shift;
	my $query			= shift;
	my $dblink			= shift;
	

	my $n_orden_co	= $object->getProperty('N_ORDEN_CO');
	my $total_oc 	= $object->getProperty('totalOC');
	my $txt_errores	= "";

	$Std::Config::debugging_digikol->ShowOnDebug('OC.pm --> actualizoImporteCabOC :  TOTAL OC  -- > ' . $total_oc .  '<br>');
    if ( !$total_oc ) {
	    return "No puedo modificar el importe de la OC. Verificar los importes!. ";
	}

	#========================================================
	# Actualizo Cabecera CPA35
	#========================================================
	if (!$query)
	{
	
		$query       = Std::Query->new( $object->{'CONEXION'} );
	}
	

	my $txtconsulta = "";
	$txtconsulta .= " UPDATE " .  $dblink . $Tango::Config::tablacab_oc;
	$txtconsulta .= "   SET IMPORTE_EXENTO	= " . $total_oc 	. ", ";
	$txtconsulta .= "   	TOTAL_EXT   	= " . $total_oc 	. ", ";
	$txtconsulta .= "   	SUBTOTAL_EXT   	= " . $total_oc 	. ", ";
	$txtconsulta .= "   	TOTAL_CTE   	= " . $total_oc 	. " * COTIZ , ";
	$txtconsulta .= "   	SUBTOTAL_CTE   	= " . $total_oc 	. " * COTIZ ";
	$txtconsulta .= " WHERE N_ORDEN_CO = '" . $n_orden_co . "' "; 
	$Std::Config::debugging_digikol->ShowOnDebug('OC.pm --> Actualizo Importe Cabecera  OC -- > ' . $txtconsulta .  '<br>');
	$query->ejecutatran($txtconsulta);
}

sub getBotonera() {
	my $object 			= shift;
	my $tipo 	= shift;

	my $txt_botonera="";


	### Seteo imagen para el boton Ver o Consultar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_view');
	if ($tipo eq "GRANDE")
		{$tagimgview->setproperty('alt','Consulta de Ordenes de Compra');}
	else
		{$tagimgview->setproperty('alt','Ver Orden de Compra');}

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

			$tagimgview->setproperty('src',$Std::Theme::botonconsultar);
		}

	$tagimgview->setproperty('atributos',$atributos);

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

			$tagimgview->setproperty('src',$Std::Theme::botonconsultar);
		}

	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	# Armo celda de Visualizacion
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	if ($tipo eq "GRANDE")
		{$linktag->setproperty('href', $Ope::Config::cgiliscomprobantes);}
	else
		{$linktag->setproperty('href', $Ope::Config::cgiliscomprobantes. 
												"?action=view&tipocomp=OC" . 
												"&id_sucursal=" . $object->getProperty('id_sucursal') . 
												"&nro=" . $object->getProperty('N_ORDEN_CO'));}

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

	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

#===============================================================
# Función : 		getTablaItems
# Parámetros: 	tipo (string)  - Define si la pantalla es standard o popup
# Descripcion: 	Devuelve en código html, una tabla con todos los renglones de la OC, Acciones: Ver operacion, Consultar facturas asociadas al renglón.
#===============================================================
sub getTablaItems() {
	my $object			= shift;
	my $tipo			= shift;	
	
	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $object->getProperty('id_sucursal'));
	
    my $listado_html	="";
	my $queryst="";
	# Consulta de la OC
	$queryst.="SELECT ";
	$queryst.=" CAN_PEDIDA, ";
	$queryst.=" CAN_PENDIE, ";
	$queryst.=" CAN_RECIBI, ";
	$queryst.=" COD_ARTICU, ";
	$queryst.=" N_RENGL_OC, ";
	$queryst.=" PRECIO ";	# importe renglon = precio * can_pedida
	$queryst.=" FROM ";
	$queryst.= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaitems_oc . "  isa_oc_items_tango ";
	$queryst.=" WHERE isa_oc_items_tango.N_ORDEN_CO	 = '" . $object->getProperty('N_ORDEN_CO') . "' ";
	$queryst.="  ORDER BY N_RENGL_OC ";
	
	 $Std::Config::debugging_digikol->ShowOnDebug(' getTablaItems -->  consulta : ' .   $queryst . ' <br>');
	 $Std::Config::debugging_digikol->ShowOnDebug(' getTablaItems -->  operacion : ' .  $object->getProperty('id_operacion'));

	my $queryocs		= Std::Query->new($object->{'CONEXION'});
	$queryocs->querymultiple($queryst);
	my $arregloocs	= $queryocs->getfilas();
	my $cantocs   	= $queryocs->getcantfilas();

    my $tot_importe_pedido	= 0;
	my $tot_cant_pedida 	= 0;
	my $tot_cant_pendiente	= 0;

    my $listado_html	="";

    $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width =  \"95%\">\n";

	#==== Header de la Columna oc
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_renglon');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Renglon');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Artículo
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_articulo');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Artículo');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Total
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_precio');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Total');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Operacion
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Operación');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	#==== Header de la Columna Acciones
	if ($tipo ne "popup")
		{
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_acciones');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Acciones');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		}

	# Detalle		
    for (my $x_ocs=0; $x_ocs<$cantocs; $x_ocs++)
	 {

        $listado_html .= "<tr>\n";
		my $content="";
		my $txt_botonera=""; # Para armar el campo acciones

		my $importe_pedido = $arregloocs->[$x_ocs]{'CAN_PEDIDA'} * $arregloocs->[$x_ocs]{'PRECIO'};
		#==== Acumulo Totalizadores
		$tot_importe_pedido += $importe_pedido;
					
		#==== Detalle de la Columna NRO RENGLON
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_' . $x_ocs);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arregloocs->[$x_ocs]{'N_RENGL_OC'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Nro Articulo
		my $obj_articulo = Ope::Articulo->new($object->{'CONEXION'});
		$obj_articulo->getDatosArticuloFromTango($object->getProperty('id_sucursal'), $arregloocs->[$x_ocs]{'COD_ARTICU'});
		my $content_articu = $obj_articulo->getProperty('descripcion');
		if ( $object->getProperty('id_operacion') )
		{
			my $ope_aux = Ope::Operacion->new($object->{'CONEXION'}, $object->getProperty('id_operacion'));
			if ( $ope_aux->getProperty('id_plancuentas'))
			{
				my $plancuentas_aux = Ope::PlanCuenta->new($object->{'CONEXION'},$ope_aux->getProperty('id_plancuentas'));
				$content_articu		= $plancuentas_aux->getNombreItemPlanCuentas( $obj_articulo->getProperty('id_item'), $obj_articulo->getProperty('id_sucursal'));
			}
		}
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_' . $x_ocs);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',  $content_articu);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	
		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($importe_pedido);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe' . $x_ocs);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		$txt_botonera ="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
		$txt_botonera.="	<tr>\n";

		#==== Detalle de la Columna Operacion
		my $id_operacion=$object->GetOperacionLineaOC($arregloocs->[$x_ocs]{'N_RENGL_OC'});

		if ($id_operacion)
			{
				my $operacion = Ope::Operacion->new($object->{'CONEXION'},$id_operacion);
				$content = $operacion->getProperty('nro_ext_operacion');

				### Seteo imagen para el boton Ver o Consultar
				my $tagimgview	= Std::HTMLObject->new();
				$tagimgview->setproperty('tipo','img');
				$tagimgview->setproperty('name','img_view');
				$tagimgview->setproperty('alt','Ver Operacion');
				my $atributos=undef;
				$atributos->{'height'}='25';
				$atributos->{'border'}='0';
				$tagimgview->setproperty('src',$Std::Theme::botonconsultar);
				$tagimgview->setproperty('atributos',$atributos);

				my $linktag = Std::HTMLObject->new();
				$linktag->setproperty('tipo', 'link');
				$linktag->setproperty('name', 'linkview');
				$linktag->setproperty('href', $Ope::Config::cgicotizar . "?action=view&id=" . $id_operacion);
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
		}
		
		### Seteo imagen para el boton Ver Linea
		my $tagimgfact	= Std::HTMLObject->new();
		$tagimgfact->setproperty('tipo','img');
		$tagimgfact->setproperty('name','img_facturas');
		$tagimgfact->setproperty('alt','Ver Facturas');
		my $atributos=undef;
		$atributos->{'height'}='25';
		$atributos->{'border'}='0';
		$tagimgfact->setproperty('src',$Std::Theme::botonfacturaasociadaOC);
		$tagimgfact->setproperty('atributos',$atributos);

		my $linktag = Std::HTMLObject->new();
		$linktag->setproperty('tipo', 'link');
		$linktag->setproperty('name', 'linkfact');
		$linktag->setproperty('href', $Ope::Config::cgiliscomprobantes . "?action=viewlinea&tipocomp=OC" . 
												"&id_sucursal=" . $object->getProperty('id_sucursal') . 
												"&nro=" 		. $object->getProperty('N_ORDEN_CO') . 
												"&linea=" 		. $arregloocs->[$x_ocs]{'N_RENGL_OC'});
		$linktag->setproperty('content',$tagimgfact->gethtml());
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
			
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','operacion' . $x_ocs);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		$txt_botonera.="	</tr>\n";
		$txt_botonera.="</table>\n";
		
		#==== Detalle de la Columna Acciones
		if ($tipo ne "popup")
			{
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','acciones_' . $x_ocs);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$txt_botonera);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			}

	   $listado_html .= "</tr>\n";
	 }

	#Pie de tabla 
   #==== Verifico si no hay recibo
   if ($cantocs == 0)
   	{
		#==== OPeración sin recibos
	   $listado_html .= "<tr>\n";

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','no_hay_items');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Esta Orden de compra no tiene líneas.');
		my $atributos=undef;
		$atributos->{'colspan'}='7';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
   	}
   else
	 {
        $listado_html .= "<tr>\n";

		#==== Pie de la Columna Nro
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_nro');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$atributos->{'colspan'}='';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Nro Articulo
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_nro');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','Totales');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	
		#==== Pie de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($tot_importe_pedido);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tot_importe');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Operacion
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Acciones
		if ($tipo ne "popup")
			{
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fin_acciones');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
				$tag->setproperty('content','');
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			}

	   $listado_html .= "</tr>\n";
	 }

   $listado_html .= "</table>\n";

   return $listado_html;
}

sub getTablaFacturas() {
	my $object			= shift;
	my $nro_linea		= shift;
	my $tipo			= shift;
	my $permisos		= shift;
	my $id_programa 	= shift;					  

    my $listado_html	="";


	my $queryst="";

	my $fechaaux = Std::Fecha->new();
	
	my $sucursal_aux = Ope::Sucursal->new( $object->{'CONEXION'}, 
						$object->getProperty('id_sucursal'));
	$sucursal_aux->getTablaOCFacturas();
    $Std::Config::debugging_digikol->ShowOnDebug('getTablaFacuras -->  Sucursal : ' .   $object->getProperty('id_sucursal') . ' <br>');

	my $query      = Std::Query->new( $object->{'CONEXION'} );

	$queryst.="SELECT ";
	$queryst.=" N_ORDEN_CO, ";
	$queryst.=" N_RENGL_OC, ";
	$queryst.=" COD_PROVEE, ";
	$queryst.= $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.=" T_COMP, ";
	$queryst.=" N_COMP, ";
##	$queryst.=" UNIDADES ";
	$queryst.=" imp_neto_p as importe_total_linea, ";
	$queryst.=" cotizacion ,";
	$queryst.=" mon_cte, ";
	$queryst.=" " . $sucursal_aux->getProperty('id_sucursal') . " id_sucursal ";
	$queryst.=" FROM ";
	$queryst  .= $sucursal_aux->getProperty('tabla_relacion_OC_FAC') . " isa_fact_prov_tango ";
	$queryst.=" WHERE isa_fact_prov_tango.N_ORDEN_CO	 = '" . $object->getProperty('N_ORDEN_CO') . "' ";
	if ( $nro_linea ) {
		$queryst.="   AND N_RENGL_OC =  " . $nro_linea . " ";
	}	
	$queryst.="  ORDER BY FECHA_EMIS ";
	$Std::Config::debugging_digikol->ShowOnDebug('Facturas asociadas: ' . $queryst . " --- "  . '<br>');
	my $queryocs		= Std::Query->new($object->{'CONEXION'});
	$queryocs->querymultiple($queryst);
	my $arregloocs	= $queryocs->getfilas();
	my $cantocs   	= $queryocs->getcantfilas();

    my $tot_unidades	= 0;

    my $listado_html	="";

    $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width =  \"95%\">\n";

	#==== Header de la Columna Tipo Comprobante
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_comprobante');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Comprobante');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Nro Comprobante
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_comp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nro.');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna OC/renglón
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_oc_rengl');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','OC.Renglon');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Usuario
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_usuario_isa');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Usuario');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Emisión
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_emision');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Emisión');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna cotizacion
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cotizacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Cotización');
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

	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

#	#==== Header de la Columna Acciones
#	if ($tipo ne "popup")
#		{
#			my $tag = Std::HTMLObject->new();
#			$tag->setproperty('tipo','celda');
#			$tag->setproperty('name','tit_acciones');
#			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
#			$tag->setproperty('content','Acciones');
#			my $atributos=undef;
#			$tag->setproperty('atributos',$atributos);
#			$listado_html.=$tag->gethtml();
#		}

    for (my $x_ocs=0; $x_ocs<$cantocs; $x_ocs++)
	 {

        $listado_html .= "<tr>\n";

		#==== Acumulo Totalizadores
##		$tot_unidades+= $arregloocs->[$x_ocs]{'UNIDADES'};
		my $importe_linea_fact = 0;
		if ( $arregloocs->[$x_ocs]{'mon_cte'} eq 1 ) # Estoy en pesos
		{
			$importe_linea_fact = $arregloocs->[$x_ocs]{'importe_total_linea'}/$arregloocs->[$x_ocs]{'cotizacion'};
		}else{
			$importe_linea_fact = $arregloocs->[$x_ocs]{'importe_total_linea'};
		}
		$tot_unidades+= $importe_linea_fact;
		
		my $facturaaux;


		if ($arregloocs->[$x_ocs]{'T_COMP'} eq 'N/D'){

			$facturaaux		= Tango::ND->new( $object->{'CONEXION'}, $arregloocs->[$x_ocs]{'id_sucursal'}, 
			$arregloocs->[$x_ocs]{'T_COMP'}, $arregloocs->[$x_ocs]{'N_COMP'}, $arregloocs->[$x_ocs]{'COD_PROVEE'}  );
			# $facturaaux->setProperty('T_COMP'		, $arregloocs->[$x_ocs]{'T_COMP'});
			# $facturaaux->setProperty('N_COMP'		, $arregloocs->[$x_ocs]{'N_COMP'});
			# $facturaaux->setProperty('COD_PROVEE'	, $arregloocs->[$x_ocs]{'COD_PROVEE'});
			# $facturaaux->setProperty('id_sucursal'	, $arregloocs->[$x_ocs]{'id_sucursal'});
		}else{
			$facturaaux		= Tango::Factura->new( $object->{'CONEXION'}, $arregloocs->[$x_ocs]{'id_sucursal'}, 
			$arregloocs->[$x_ocs]{'T_COMP'}, $arregloocs->[$x_ocs]{'N_COMP'}, $arregloocs->[$x_ocs]{'COD_PROVEE'}  );
			# $facturaaux->setProperty('T_COMP'		, $arregloocs->[$x_ocs]{'T_COMP'});
			# $facturaaux->setProperty('N_COMP'		, $arregloocs->[$x_ocs]{'N_COMP'});
			# $facturaaux->setProperty('COD_PROVEE'	, $arregloocs->[$x_ocs]{'COD_PROVEE'});
			# $facturaaux->setProperty('id_sucursal'	, $arregloocs->[$x_ocs]{'id_sucursal'});

		}
		
		##my $conexionbdRemCRM = Std::BD->conectoRemotoCRM();
	
		my $reclamoaux= Crm::Reclamo->new( $object->{'CONEXION'});
		$reclamoaux->setProperty('id_sucursal', 	$arregloocs->[$x_ocs]{'id_sucursal'});
		$reclamoaux->setProperty('t_comp', 			$arregloocs->[$x_ocs]{'T_COMP'});
		$reclamoaux->setProperty('n_comp', 			$arregloocs->[$x_ocs]{'N_COMP'});
		$reclamoaux->setProperty('cod_provee',		$arregloocs->[$x_ocs]{'COD_PROVEE'});
		
		my $estiloComp = "";
		my $motivo;
		##if ($arregloocs->[$x_ocs]{'id_sucursal'} eq '7'){
			if ($facturaaux->getProperty('ESTADO_AUT') eq 'R' )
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
				
		#==== Detalle de la Columna Tipo Comprobante
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tipocomp_' . $x_ocs);
		$tag->setproperty('clasecss',$estiloComp);
		$tag->setproperty('content',$arregloocs->[$x_ocs]{'T_COMP'});
		my $atributos=undef;
		$atributos->{'title'}= $motivo;		
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Nro Comprobante
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nrocomp_' . $x_ocs);
		$tag->setproperty('clasecss',$estiloComp);
		$tag->setproperty('content',$arregloocs->[$x_ocs]{'N_COMP'});
		my $atributos=undef;
		$atributos->{'title'}= $motivo;		
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna OC/renglon
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nroocrenglon_' . $x_ocs);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arregloocs->[$x_ocs]{'N_ORDEN_CO'} . '.' . $arregloocs->[$x_ocs]{'N_RENGL_OC'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Proveedor
		my $usuario_alta 	= $object->getUsuarioLog( 	$arregloocs->[$x_ocs]{'T_COMP'}, 
														$arregloocs->[$x_ocs]{'N_COMP'}, 
														$arregloocs->[$x_ocs]{'COD_PROVEE'},
														$arregloocs->[$x_ocs]{'id_sucursal'});
		
	    my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','usuario_' . $x_ocs);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$usuario_alta);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Emisión
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','emision_' . $x_ocs);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arregloocs->[$x_ocs]{'FECHA_EMIS'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();


		#==== Detalle de la Columna cotizacion
		my $content="";
		###my $numero = Std::Numero->new($arregloocs->[$x_ocs]{'UNIDADES'});
		my $numero = Std::Numero->new($arregloocs->[$x_ocs]{'cotizacion'});
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe' . $x_ocs);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Importe
		my $content="";
		###my $numero = Std::Numero->new($arregloocs->[$x_ocs]{'UNIDADES'});
		my $numero = Std::Numero->new($importe_linea_fact);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe' . $x_ocs);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Acciones
		
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_ocs);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$facturaaux->getBotonera('', $permisos, $id_programa));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();


	   $listado_html .= "</tr>\n";
	}

   #==== Verifico si no hay comprobantes
   if ($cantocs == 0)
   	{
		#==== OPeración sin recibos
	   $listado_html .= "<tr>\n";

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','no_hay_comprobantes');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Esta Línea de la Orden de compra no tiene facturas asociadas.');
		my $atributos=undef;
		$atributos->{'colspan'}='5';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
   	}
   else
	 {
        $listado_html .= "<tr>\n";

		#==== Pie de la Columna Tipo Comprobante
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tipocomp_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Nro Comprobante
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tipocomp_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','Totales:');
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

		#==== Pie de la Columna Emisión
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','emision_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Vto
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','vto_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Emisión
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','cotizacion_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($tot_unidades);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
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

sub getUsuarioLog () {
	
	my $object		= shift;
	my $t_comp		= shift;
	my $n_comp		= shift;
	my $cod_provee	= shift;
	my $id_sucursal	= shift;
	
	my $queryst="";

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	
	$queryst.="SELECT usuario ";
	$queryst.=" FROM isa_log_comprobantes_tango ";
	$queryst.=" WHERE t_comp 	= '" . $t_comp . "' ";
	$queryst.=" AND n_comp COLLATE Latin1_General_BIN = '" . $n_comp . "' COLLATE Latin1_General_BIN ";
	$queryst.=" AND cod_provee 	= '" . $cod_provee . "'"; 
	$queryst.=" AND id_sucursal	= "  . $id_sucursal . " ";
	$queryst.=" AND estado 		= 'ACTIVO' ";
	
	my $query_rec = $query->queryrecord($queryst);

	return $query_rec->{'usuario'}
}	

########################################
# getTablaOPs : No se usa : 30/06/2015
########################################
# sub getTablaOPs() {
	# my $object			= shift;
	# my $nro_linea		= shift;
	# my $tipo			= shift;

    # my $listado_html	="";


	# my $queryst="";

	# my $query      = Std::Query->new( $object->{'CONEXION'} );

	# $queryst.="SELECT ";
	# $queryst.=" ft.COD_PROVEE, ";
	# $queryst.=" ft.T_COMP, ";
	# $queryst.=" ft.N_COMP, ";
	# $queryst.=" ft.UNIDADES, ";
	# $queryst.=" op.T_COMP_CAN, ";
	# $queryst.=" op.N_COMP_CAN, ";
	# $queryst.=" op.IMPORT_CAN/cpa.cotizacion as IMPORT_CAN";
	# $queryst.=" FROM ";
	# $queryst.="  isa_fact_prov_tango ft, isa_imputaciones_comp_cp_tango op , isa_comprobantes_cpa_tango cpa";
	# $queryst.=" WHERE ft.N_ORDEN_CO	 = '" . $object->getProperty('N_ORDEN_CO') . "' ";
	# $queryst.="   AND ft.N_RENGL_OC  =  " . $nro_linea . " ";
	# $queryst.="   AND ft.COD_PROVEE  = op.COD_PROVEE ";
	# $queryst.="   AND ft.T_COMP      = op.T_COMP_FAC ";
	# $queryst.="   AND ft.N_COMP      = op.N_COMP_FAC ";
	# $queryst.="   AND op.T_COMP_CAN  = '" . $Tango::Config::tipo_comp_pagos . "' ";
	# $queryst.="   AND op.T_COMP_CAN  = cpa.T_COMP ";
	# $queryst.="   AND op.N_COMP_CAN  = cpa.N_COMP ";  
	
    # $Std::Config::debugging_digikol->ShowOnDebug('query OPs----> ' . $queryst);
	# my $queryops		= Std::Query->new($object->{'CONEXION'});
	# $queryops->querymultiple($queryst);
	# my $arregloops	= $queryops->getfilas();
	# my $cantops   	= $queryops->getcantfilas();

    # my $tot_importe	= 0;

    # my $listado_html	="";

    # $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width =  \"95%\">\n";

    ##==== Header de la Columna Tipo Comp Fact
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_comp_provee');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	# $tag->setproperty('content','Comprobante');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	##==== Header de la Columna Nro Comp Fact
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_nro_comp_provee');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	# $tag->setproperty('content','Nro.');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

    ##==== Header de la Columna Proveedor
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_proveedor');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	# $tag->setproperty('content','Proveedor');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	##==== Header de la Columna Tipo Comprobante
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_comprobante');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	# $tag->setproperty('content','Comprobante');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	##==== Header de la Columna Nro Comprobante
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_nro_comp');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	# $tag->setproperty('content','Nro.');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	##==== Header de la Columna Importe
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_cant');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	# $tag->setproperty('content','Importe');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();


    # for (my $x_ops=0; $x_ops<$cantops; $x_ops++)
	 # {

        # $listado_html .= "<tr>\n";

		##==== Acumulo Totalizadores
		# $tot_importe+= $arregloops->[$x_ops]{'IMPORT_CAN'};

   		##==== Detalle de la Columna FACTURA PROVEEDOR
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','tipoprov_' . $x_ops);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		# $tag->setproperty('content',$arregloops->[$x_ops]{'T_COMP'});
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		##==== Detalle de la Columna Nro FACTURA PROVEEDOR
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','nroprov_' . $x_ops);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		# $tag->setproperty('content',$arregloops->[$x_ops]{'N_COMP'});
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

   		##==== Detalle de la Columna Proveedor
	    # my $proveedor_aux	= Ope::Prestador->new($object->{'CONEXION'});
		# $proveedor_aux->getDatosFromCod($arregloops->[$x_ops]{'COD_PROVEE'});

		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','proveedor_' . $x_ops);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		# $tag->setproperty('content',$proveedor_aux->getProperty('descripcion'));
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();


		##==== Detalle de la Columna Tipo Comprobante
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','tipocomp_' . $x_ops);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		# $tag->setproperty('content',$arregloops->[$x_ops]{'T_COMP_CAN'});
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		##==== Detalle de la Columna Nro Comprobante
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','nrocomp_' . $x_ops);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		# $tag->setproperty('content',$arregloops->[$x_ops]{'N_COMP_CAN'});
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		##==== Detalle de la Columna Importe
		# my $content="";
		# my $numero = Std::Numero->new($arregloops->[$x_ops]{'IMPORT_CAN'});
		# $content=$numero->FormatoNumero('MONEDA');

		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','importe' . $x_ops);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		# $tag->setproperty('content',$content);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

	   # $listado_html .= "</tr>\n";
	 # }

   ##==== Verifico si no hay comprobantes
   # if ($cantops == 0)
   	# {
		##==== OPeración sin ops
	   # $listado_html .= "<tr>\n";

		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','no_hay_comprobantes');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		# $tag->setproperty('content','Esta item no tiene O/Ps asociadas.');
		# my $atributos=undef;
		# $atributos->{'colspan'}='5';
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

	   # $listado_html .= "</tr>\n";
   	# }
   # else
	 # {
        # $listado_html .= "<tr>\n";

   		##==== Detalle de la Columna Tipo FAC proveedor
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','tipo_fac_fin');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		# $tag->setproperty('content','');
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		##==== Detalle de la Columna Nro fac proveedor
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','nro_fact_fin');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		# $tag->setproperty('content','');
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();


   		##==== Pie de la Columna Proveedor
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','proveedor_fin');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		# $tag->setproperty('content','');
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		##==== Pie de la Columna Tipo Comprobante
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','tipocomp_fin');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		# $tag->setproperty('content','');
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		##==== Pie de la Columna Nro Comprobante
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','tipocomp_fin');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		# $tag->setproperty('content','Totales:');
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		##==== Detalle de la Columna Importe
		# my $content="";
		# my $numero = Std::Numero->new($tot_importe);
		# $content=$numero->FormatoNumero('MONEDA');

		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','importe_fin');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		# $tag->setproperty('content',$content);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

	   # $listado_html .= "</tr>\n";
	 # }

   # $listado_html .= "</table>\n";

   # return $listado_html;
# }

########################################
# getTablaNCs : No se usa : 30/06/2015
########################################
# sub getTablaNCs() {
	# my $object			= shift;
	# my $nro_linea		= shift;
	# my $tipo			= shift;

    # my $listado_html	="";


	# my $queryst="";

	# my $query      = Std::Query->new( $object->{'CONEXION'} );

	# $queryst.="SELECT ";
	# $queryst.=" ft.COD_PROVEE, ";
	# $queryst.=" ft.T_COMP, ";
	# $queryst.=" ft.N_COMP, ";
	# $queryst.=" ft.UNIDADES, ";
	# $queryst.=" op.T_COMP_CAN, ";
	# $queryst.=" op.N_COMP_CAN, ";
	# $queryst.=" op.IMPORT_CAN/cpa.cotizacion as IMPORT_CAN";
	# $queryst.=" FROM ";
	# $queryst.="  isa_fact_prov_tango ft, isa_imputaciones_comp_cp_tango op , isa_comprobantes_cpa_tango cpa";
	# $queryst.=" WHERE ft.N_ORDEN_CO	 = '" . $object->getProperty('N_ORDEN_CO') . "' ";
	# $queryst.="   AND ft.N_RENGL_OC  =  " . $nro_linea . " ";
	# $queryst.="   AND ft.COD_PROVEE  = op.COD_PROVEE ";
	# $queryst.="   AND ft.T_COMP      = op.T_COMP_FAC ";
	# $queryst.="   AND ft.N_COMP      = op.N_COMP_FAC ";
	# $queryst.="   AND (op.T_COMP_CAN  = '" . $Tango::Config::tipo_comp_nc . "' OR op.T_COMP_CAN  = '" . $Tango::Config::tipo_comp_nci . "'";
	# $queryst.="         OR op.T_COMP_CAN  = '" . $Tango::Config::tipo_comp_nd . "' OR op.T_COMP_CAN  = '" . $Tango::Config::tipo_comp_ndi . "')";
	# $queryst.="   AND op.T_COMP_CAN  = cpa.T_COMP ";
	# $queryst.="   AND op.N_COMP_CAN  = cpa.N_COMP "; 
	# $queryst.="   AND op.COD_PROVEE  = cpa.COD_PROVEE ";   

	
    # $Std::Config::debugging_digikol->ShowOnDebug('query NCs----> ' . $queryst);
	# my $queryops		= Std::Query->new($object->{'CONEXION'});
	# $queryops->querymultiple($queryst);
	# my $arregloops	= $queryops->getfilas();
	# my $cantops   	= $queryops->getcantfilas();

    # my $tot_importe	= 0;

    # my $listado_html	="";

    # $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width =  \"95%\">\n";

    #==== Header de la Columna Tipo Comp Fact
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_comp_provee');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	# $tag->setproperty('content','Comprobante');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	#==== Header de la Columna Nro Comp Fact
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_nro_comp_provee');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	# $tag->setproperty('content','Nro.');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

    #==== Header de la Columna Proveedor
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_proveedor');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	# $tag->setproperty('content','Proveedor');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	#==== Header de la Columna Tipo Comprobante
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_comprobante');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	# $tag->setproperty('content','Comprobante');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	#==== Header de la Columna Nro Comprobante
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_nro_comp');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	# $tag->setproperty('content','Nro.');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();

	#==== Header de la Columna Importe
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_cant');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	# $tag->setproperty('content','Importe');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();


    # for (my $x_ops=0; $x_ops<$cantops; $x_ops++)
	 # {

        # $listado_html .= "<tr>\n";

		#==== Acumulo Totalizadores
		# $tot_importe+= $arregloops->[$x_ops]{'IMPORT_CAN'};

   		#==== Detalle de la Columna FACTURA PROVEEDOR
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','tipoprov_' . $x_ops);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		# $tag->setproperty('content',$arregloops->[$x_ops]{'T_COMP'});
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Nro FACTURA PROVEEDOR
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','nroprov_' . $x_ops);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		# $tag->setproperty('content',$arregloops->[$x_ops]{'N_COMP'});
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

   		#==== Detalle de la Columna Proveedor
	    # my $proveedor_aux	= Ope::Prestador->new($object->{'CONEXION'});
		# $proveedor_aux->getDatosFromCod($arregloops->[$x_ops]{'COD_PROVEE'});

		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','proveedor_' . $x_ops);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		# $tag->setproperty('content',$proveedor_aux->getProperty('descripcion'));
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();


		#==== Detalle de la Columna Tipo Comprobante
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','tipocomp_' . $x_ops);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		# $tag->setproperty('content',$arregloops->[$x_ops]{'T_COMP_CAN'});
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Nro Comprobante
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','nrocomp_' . $x_ops);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		# $tag->setproperty('content',$arregloops->[$x_ops]{'N_COMP_CAN'});
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Importe
		# my $content="";
		# my $numero = Std::Numero->new($arregloops->[$x_ops]{'IMPORT_CAN'});
		# $content=$numero->FormatoNumero('MONEDA');

		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','importe' . $x_ops);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		# $tag->setproperty('content',$content);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

	   # $listado_html .= "</tr>\n";
	 # }

   #==== Verifico si no hay comprobantes
   ##if ($cantops == 0)
   	# {
		#==== OPeración sin ops
	   # $listado_html .= "<tr>\n";

		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','no_hay_comprobantes');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		# $tag->setproperty('content','Esta item no tiene N/Cs asociadas.');
		# my $atributos=undef;
		# $atributos->{'colspan'}='5';
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

	   # $listado_html .= "</tr>\n";
   	# }
   # else
	 # {
        # $listado_html .= "<tr>\n";

   		##==== Detalle de la Columna Tipo FAC proveedor
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','tipo_fac_fin');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		# $tag->setproperty('content','');
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		##==== Detalle de la Columna Nro fac proveedor
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','nro_fact_fin');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		# $tag->setproperty('content','');
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();


   		##==== Pie de la Columna Proveedor
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','proveedor_fin');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		# $tag->setproperty('content','');
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		##==== Pie de la Columna Tipo Comprobante
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','tipocomp_fin');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		# $tag->setproperty('content','');
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		##==== Pie de la Columna Nro Comprobante
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','tipocomp_fin');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		# $tag->setproperty('content','');
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		##==== Detalle de la Columna Importe
		# my $content="";
		# my $numero = Std::Numero->new($tot_importe);
		# $content=$numero->FormatoNumero('MONEDA');

		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','importe_fin');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		# $tag->setproperty('content','');
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

	   # $listado_html .= "</tr>\n";
	 # }

   # $listado_html .= "</table>\n";

   # return $listado_html;
# }
1;
