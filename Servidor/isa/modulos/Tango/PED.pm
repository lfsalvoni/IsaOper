#!/usr/bin/perl
##############################################################################
# Nombre Clase: 	PED
# Ubicación:	Tango
# Descripción: 	Administra Pedidos de Venta en Tango
#
# Version:				1.00
# Fecha de Release:		10/05/2011
# Autor:				Martha Quinteros
##############################################################################
package Tango::PED;
use strict;

use Date::Simple('date','today','ymd');
use Ope::TipoCambio;
use Ope::Articulo;
use Std::Fecha;
use Std::Hora;
use Date::Simple;
use PDF::API2;
use PDF::TextBlock;
use Number::Format;
use Sys::Hostname;
use File::Basename;
use File::Copy;
use Tango::Config;
use REST::Client;
use JSON;
use constant mm => 25.4 / 72;
use constant pt => 1;

### Agregado para API rest TAngo
my $client = REST::Client->new();
$client->setHost($Tango::Config::TANGO_HOST);
$client->addHeader('ApiAuthorization'	, $Tango::Config::API_KEY_TANGO); 
$client->addHeader('Content-Type'		, 'application/json');


# Creación del objeto
sub new {
	my $class        		= shift;
	my $conexion   		  	= shift;
	my $id_sucursal			= shift;
	my $nro_pedido			= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $nro_pedido	ne "" && $id_sucursal ne "") {
		$object->getDatosPED($id_sucursal, $nro_pedido);
	}
	else {
		$object->inicializoPED();
	}

	return $object;
}

# Se inicializa el objeto
sub inicializoPED{
	my $object = shift;

	my $obj_fecha = Std::Fecha->new(); #Incializo Objeto fecha con Fecha de Hoy
	my $obj_hora  = Std::Hora->new();  #Incializo Objeto fecha con Hora Actual

    $Std::Config::debugging_digikol->ShowOnDebug('inicializoPED <br>');
	
	my $hostlocal = hostname;
	
	### CAMPOS TANGO PEDIDO CABECERA
	
	$object->setProperty('ID_GVA21',		'NULL'); 			#  Identidad de la tabla de tango
	$object->setProperty('FILLER',	  			'');			#
	$object->setProperty('APRUEBA', 			'');			#
	$object->setProperty('CIRCUITO',			1);			#
	$object->setProperty('COD_CLIENT',	  		'');			# Lo seteo cuando cargo el objeto.
	$object->setProperty('COD_SUCURS',	  		'00');			#  De donde se saca ???
	$object->setProperty('COD_TRANSP',	  		'01');			#  De donde se saca ???
	$object->setProperty('COD_VENDED',	  		'03');			#  Cual es el vendedor 01? dejo este?.
	$object->setProperty('COMENTARIO',	  		'');			#  Comentario, . nada por ahora
	$object->setProperty('COMP_STK',	  		'0');		#  Esto hace que no se relacione con stock??.
	$object->setProperty('COND_VTA',	  		'1');			#  cond vta? Consultar
	$object->setProperty('COTIZ',	  			'1');			#  ??
	$object->setProperty('ESTADO',	  			'2');			#  Estado: APROBADO
	$object->setProperty('EXPORTADO',	  		'0');		#  
	$object->setProperty('FECHA_APRU',	  		'1800-01-01');			#  Supongo que la fecha en la que se crea el pedido.
	$object->setProperty('FECHA_ENTR',	  		'1800-01-01');			#  ??
	$object->setProperty('FECHA_PEDI',	  		'');			#  En este caso idem fecha_apru
	$object->setProperty('HORA_APRUE',	  		'');			#  
	$object->setProperty('ID_EXTERNO',	  		'');			#  No se que es esto
	$object->setProperty('LEYENDA_1',	  		'');			#  Vamos a colocar el nro. de operación
	$object->setProperty('LEYENDA_2',	  		'');			#  Puerto
	$object->setProperty('LEYENDA_3',	  		'');			#  
	$object->setProperty('LEYENDA_4',	  		'');			#  
	$object->setProperty('LEYENDA_5',	  		'');			#  
	$object->setProperty('MON_CTE',	  			'0');		#  Dolares??
	$object->setProperty('N_LISTA',	  			'1');			#  Siempre eligo la lista 1?
	$object->setProperty('N_REMITO',	  		' 000000000000');			#  No manejo remitos.
	$object->setProperty('NRO_O_COMP',	  		'');			# #    Para navijet le vamos a asigna el código de depto del cliente
	$object->setProperty('NRO_PEDIDO',	  		'');			#  ???.
	$object->setProperty('NRO_SUCURS',	  		0);				# 
	$object->setProperty('ORIGEN',	  			'E');			#  E o T ???.
	$object->setProperty('PORC_DESC',	  		0.0);				# 
	$object->setProperty('REVISO_FAC',	  		'A');			#  ???.
	$object->setProperty('REVISO_PRE',	  		'A');			#  ???.
	$object->setProperty('REVISO_STK',	  		'A');			#  ???.
	$object->setProperty('TALONARIO',	  		'');			#  1 o 13 ??
	$object->setProperty('TALON_PED',	  		'13');			# Originalmente decía 41 por qué??
	$object->setProperty('TOTAL_PEDI',	  		0.0);			# Importe total pedido ( suma de los items)
	$object->setProperty('TIPO_ASIEN',	  		'01');			#  Asiento 01?
	$object->setProperty('MOTIVO',	  			'');			#  
	$object->setProperty('HORA',	  			'');			# 
	$object->setProperty('ID_ASIENTO_MODELO_GV', '');			#  No se completa el asiento modelo?
	$object->setProperty('TAL_PE_ORI',	  		0);			#  ???.
	$object->setProperty('NRO_PE_ORI',	  		'');			#  ???.
	$object->setProperty('HORA_INGRESO', 		$obj_hora->getHora('%H%M%S'));
	$object->setProperty('USUARIO_INGRESO', 		'ISA');
	$object->setProperty('TERMINAL_INGRESO', 		 $hostlocal);
	$object->setProperty('FECHA_INGRESO',	  	'');			#  Fecha de la creación del pedido
	$object->setProperty('FECHA_ULTIMA_MODIFICACION',	'');	#  ???.
	$object->setProperty('HORA_ULTIMA_MODIFICACION',	'');	#  ???.
	$object->setProperty('USUA_ULTIMA_MODIFICACION',	'');	#  ???.
	$object->setProperty('TERM_ULTIMA_MODIFICACION',	'');	#  ???.
	$object->setProperty('METODO_EXPORTACION',	'NO_CONTROLA');	#  Campo nuevo T21
	
	$object->setProperty('HORA',	  	$obj_hora->getHora('%H%M%S'));  # hora real
	
	### CAMPOS TANGO PEDIDO DETALLE
	
	$object->setProperty('D_ID_GVA03', 		''); 
	$object->setProperty('D_FILLER', 		'');	
	$object->setProperty('D_CAN_EQUI_V', 	1.0);
	$object->setProperty('D_CANT_A_DES', 	0.0);	
	$object->setProperty('D_CANT_A_FAC', 	1.0);	
	$object->setProperty('D_CANT_PEDID', 	1.0);	
	$object->setProperty('D_CANT_PEN_D', 	0.0);	
	$object->setProperty('D_CANT_PEN_F', 	1.0);	
	$object->setProperty('D_COD_ARTICU', 	'');	
	$object->setProperty('D_DESCUENTO',  	0.0);	
	$object->setProperty('D_N_RENGLON', 	0);		
	$object->setProperty('D_NRO_ORDEN', 	0);
	$object->setProperty('D_NRO_PEDIDO', 	'');	
	$object->setProperty('D_PEN_REM_FC',  	0.0);	
	$object->setProperty('D_PEN_FAC_RE',  	0.0);	
	$object->setProperty('D_PRECIO',  		0.0);	
	$object->setProperty('D_TALON_PED', 	'13');	
	#$object->setProperty('D_COD_CLASIF', 	'');	
	$object->setProperty('D_CANT_A_DES_2',  0.0);	
	$object->setProperty('D_CANT_A_FAC_2',  1.0);	
	$object->setProperty('D_CANT_PEDID_2',  1.0);	
	$object->setProperty('D_CANT_PEN_D_2',  1.0);	
	$object->setProperty('D_CANT_PEN_F_2',  1.0);	
	$object->setProperty('D_PEN_REM_FC_2',  1.0);	
	$object->setProperty('D_PEN_FAC_RE_2',  1.0);	
	$object->setProperty('D_ID_MEDIDA_VENTAS', 	4);	
	$object->setProperty('D_ID_MEDIDA_STOCK_2', 0);	
	$object->setProperty('D_ID_MEDIDA_STOCK', 	4);	
	$object->setProperty('D_UNIDAD_MEDIDA_SELECCIONADA', 'V');

### CAMPOS DETALLE PEDIDO DESC RENGLON	
	$object->setProperty('R_ID_GVA45', 		''); 
	$object->setProperty('R_FILLER', 		'');	
	$object->setProperty('R_COD_MODELO', 	'');
	$object->setProperty('R_DESC', 			'');	
	$object->setProperty('R_DESC_ADIC', 	'');	
	$object->setProperty('R_N_COMP', 		'');	
	$object->setProperty('R_N_RENGLON', 	0);	
	$object->setProperty('R_TALONARIO', 	13);	
	$object->setProperty('R_T_COMP', 		'PED');	
	
	$object->setProperty('CANTLINES',   0 ); 
		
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
	my $object				= shift;
	my $item				= shift;
	my $desc_item_liq		= shift;
	my $id_sucursal_item	= shift;
	my $monto				= shift;
	
	my $errores = "";

	my $indice=$object->getNextLine();
	
	$Std::Config::debugging_digikol->ShowOnDebug('PED.pm En addLine <br>' . $id_sucursal_item . 
	'item: -> ' . $item);
	my $obj_artDest	= Ope::Articulo->new($object->{'CONEXION'});
	my $obj_artOri= Ope::Articulo->new($object->{'CONEXION'}, $id_sucursal_item, $item );
	$obj_artOri->getCodTango();
	
	if ( !$obj_artOri->getProperty('cod_tango') )
		{ $errores = " No hay artículo cargado en la base de TANGO de origen"; }
		
	if (!$errores)
	{	
		$obj_artDest->getDatosArticuloFromTango($object->getProperty('id_sucursal'),
											$obj_artOri->getProperty('cod_tango') );
		if ( !$obj_artDest->getProperty('id_item') )	
		{ $errores = "  El artículo " . $obj_artOri->getProperty('cod_tango') . 
						" cargado en la base de Tango Destino o no está cargado en la 
						base de los items de ISA!!.<br>";}
	}					
	
	if (!$errores)
	{
		$object->setLineProperty('L_COD_ARTICU', 		$indice, $obj_artDest->getProperty('cod_tango'));
		$object->setLineProperty('L_PRECIO', 			$indice, $monto);
		$object->setLineProperty('L_R_DESC', 			$indice, $desc_item_liq);
		$object->setLineProperty('L_ID_ITEM', 			$indice, $item);
		$object->setLineProperty('L_ID_SUCURSAL_ITEM', 	$indice, $id_sucursal_item);
	}
	$Std::Config::debugging_digikol->ShowOnDebug('PED.pm Errores: ' . $errores . ' <br>');	
	return $errores;
}
#--------------------------------------------------------------------------------------------------------------------
# Function: getDatosPED
# Parámetros: 
#		Object: 	Objeto pedido
#		nro_pedido:	Número de pedido
#		
# Descripción: Carga la información de la cabecera del PED en el objeto PED
# Devuelve: Objeto populado.
#  Creada por  MMQ.
#--------------------------------------------------------------------------------------------------------------------
sub getDatosPED {
	my $object    	= shift;
	my $id_sucursal	= shift;
	my $nro_pedido 	= shift;
	
	my $fechaaux = Std::Fecha->new();
	
	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal );

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" 	ID_GVA21, ";
	$queryst.= $fechaaux->getSqlServerSelect('FECHA_PEDI', 'FECHA_PEDI') . ", ";
	$queryst.=" 	NRO_PEDIDO, ";
	$queryst.=" 	TOTAL_PEDI, ";
	$queryst.=" 	COD_CLIENT, ";
	$queryst.=" 	TALON_PED, ";
	$queryst.=" 	LEYENDA_1, ";
	$queryst.=" 	LEYENDA_2, ";
	$queryst.=" 	LEYENDA_3, ";
	$queryst.=" 	LEYENDA_4, ";
	$queryst.=" 	LEYENDA_5, ";
	$queryst.=" 	COTIZ ";
	$queryst.=" FROM " . $sucursal_aux->getProperty('dblink') .  $Tango::Config::tablapedidoscab;
	$queryst.=" WHERE NRO_PEDIDO = '" . $nro_pedido . "' ";

	$Std::Config::debugging_digikol->ShowOnDebug('GetDatosPED - Consulta GVA21 : ' . $queryst . '  <br>');  
	my $query_rec = $query->queryrecord($queryst);

	$object->setProperty('ID_GVA21',		$query_rec->{'ID_GVA21'} );
	$object->setProperty('NRO_PEDIDO',		$query_rec->{'NRO_PEDIDO'} );
	$object->setProperty('FECHA_PEDI',		$query_rec->{'FECHA_PEDI'} );
	$object->setProperty('COD_CLIENT',		$query_rec->{'COD_CLIENT'} );
	$object->setProperty('TOTAL_PEDI',		$query_rec->{'TOTAL_PEDI'} );
	$object->setProperty('PUERTO',			$query_rec->{'LEYENDA_2'} );
	$object->setProperty('FECHAS',			$query_rec->{'LEYENDA_3'} );
	$object->setProperty('OPERACION',		$query_rec->{'LEYENDA_1'} );
	$object->setProperty('BUQUE',			$query_rec->{'LEYENDA_5'} );
	$object->setProperty('TALON_PED',		$query_rec->{'TALON_PED'} );
	$object->setProperty('LEYENDA_4',		$query_rec->{'LEYENDA_4'} );
	$object->setProperty('COTIZ',			$query_rec->{'COTIZ'} );
	$object->setProperty('id_sucursal',		$id_sucursal );
	$object->setProperty('sucursal_dblink', $sucursal_aux->getProperty('dblink'));
	$object->setProperty('id_company',		$sucursal_aux->getProperty('id_company'));
	return 1;
}

sub getPedidoApi(){

	my $object	= shift;
	
	$client->addHeader('Company'			, $object->getProperty('id_company'));	
			
	$client->GET('/Api/GetById?process=19845&id=' . $object->getProperty('ID_GVA21'));
	my $response = from_json($client->responseContent());
	my $pedaux = $response->{'value'};

	
	### Cargo Cabecera
	$object->setProperty('NRO_PEDIDO',		$pedaux->{'NRO_PEDIDO'} );
	$object->setProperty('FECHA_PEDI',		$pedaux->{'FECHA_PEDI'} );
	$object->setProperty('ID_GVA14',		$pedaux->{'ID_GVA14'} );
	$object->setProperty('PUERTO',			$pedaux->{'LEYENDA_2'} );
	$object->setProperty('FECHAS',			$pedaux->{'LEYENDA_3'} );
	$object->setProperty('OPERACION',		$pedaux->{'LEYENDA_1'} );
	$object->setProperty('BUQUE',			$pedaux->{'LEYENDA_5'} );
	$object->setProperty('TALON_PED',		$pedaux->{'TALON_PED'} );
	$object->setProperty('COTIZ',			$pedaux->{'COTIZACION'} );
	$object->setProperty('ID_GVA81',		$pedaux->{'ID_GVA81'} );
	
	my $renglones = $pedaux->{'RENGLON_DTO'};
	### Cargo Renglon
	$object->{'CANTLINES'} 	= @$renglones;
	my $totalPed 			= 0.00;
	my $indice 				= 1;
	
	foreach my $renglon (@$renglones) {
				
	  $object->setLineProperty('L_RENGLON',	$indice, $indice);
	  $object->setLineProperty('L_PRECIO', 			$indice, $renglon->{'PRECIO'});
	  $Std::Config::debugging_digikol->ShowOnDebug('Precio en getApi : ' . $object->getLineProperty('L_PRECIO', $indice) . ' <br>');
	  $object->setLineProperty('L_R_DESC', 			$indice, $renglon->{'DESCRIPCION_ARTICULO'} . $renglon->{'DESCRIPCION_ADICIONAL_ARTICULO'});
	  $object->setLineProperty('L_ID_ITEM', 		$indice, $renglon->{'ID_STA11'});
	  $totalPed += $renglon->{'PRECIO'} * $renglon->{'CANTIDAD_A_FACTURAR'};
	  $indice++;				
    }
		
	$object->setProperty('TOTAL_PEDI',	$totalPed	 );
	
	
	return 1;
}	

#--------------------------------------------------------------------------------------------------------------------
# Function: GetDatosLineaPED
# Parámetros: 
#		Object: 	Objeto pedido
#		nro_linea:	Número de línea pedido
#		
# Descripción: Obtiene la información de los renglones del pedido. Si se le pasa nro de línea devuelve solo esa.
# Devuelve: Arreglo con él o los renglones obtenidos del pedido.
#  Creada por  MMQ.
#--------------------------------------------------------------------------------------------------------------------
#Agregue a la consulta el detalle_voucher que sale de la tabla isa_items. LFS
sub GetDatosLineaPED() {
	my $object			= shift;
	my $nro_linea		= shift;

	my $sucursal_aux = Ope::Sucursal->new( $object->{'CONEXION'}, $object->getProperty('id_sucursal') );
	$Std::Config::debugging_digikol->ShowOnDebug('Sucursal PED : ' . $object->getProperty('id_sucursal') . ' <br>');
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_rec	= "";
	my $queryst  = " SELECT r.*, d.*, i.detalle_voucher, i.id_item, p.id_puerto ";
	$queryst	.= " FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablapedidosdet . " r , " 
							. $sucursal_aux->getProperty('dblink') . $Tango::Config::tablapedidosdetDescripciones . " d, " 
							. $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaarticulos . " s, " 
							. " isa_items i, 
								isa_puertos p ";
	$queryst	.= " WHERE r. nro_pedido 	= '" . $object->getProperty('NRO_PEDIDO') . "' ";
	$queryst	.= " AND   r. nro_pedido 	= d.n_comp ";
	$queryst	.= " AND   r. N_RENGLON 	= d.n_renglon ";
	$queryst	.= " AND   s. COD_ARTICU 	= r.COD_ARTICU ";
	$queryst	.= " AND   i. id_item 		= s.".$Tango::Config::campo_id_articulo." ";
	$queryst	.= " AND   p. descripcion	like '".$object->getProperty('PUERTO')."' ";
	$queryst	.= " AND   i. id_sucursal 		= ".$object->getProperty('id_sucursal')." ";
	$queryst	.= " AND   d.TALONARIO		= " . $object->getProperty('TALON_PED');
	$queryst	.= " AND   d.T_COMP			= 'PED' ";
	if ( $nro_linea ) 
	{ 		
		$queryst.="   AND r.N_RENGLON =  " . $nro_linea . " "; 
		$Std::Config::debugging_digikol->ShowOnDebug('query linea PED : ' . $queryst . ' <br>');	
		$query_rec = $query->queryrecord($queryst);
		return $query_rec;
	}else{
		$queryst.=" ORDER BY r.N_RENGLON ";
		$Std::Config::debugging_digikol->ShowOnDebug('query linea PED : ' . $queryst . ' <br>');	
		$query->querymultiple($queryst);
		return ( $query->getfilas(), $query->getcantfilas() );
	}
	
}

sub setIdPuerto()
{
	my $object			= shift;
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_rec	= "";
	my $queryst  = " SELECT  p.id_puerto ";
	$queryst	.= " FROM 	isa_puertos p ";
	$queryst	.= " WHERE  p. descripcion	like '". $object->getProperty('PUERTO')."' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('query linea PED : ' . $queryst . ' <br>');	
	$query_rec = $query->queryrecord($queryst);
	$object->setProperty('id_puerto', $query_rec->{'id_puerto'});
}

#--------------------------------------------------------------------------------------------------------------------
# Function: GetFactAsociadasPED
# Parámetros: 
#		Object: 	Objeto pedido
#		
# Descripción: Ejecuta el sp ComprobantesFACxPed que devuelve los comprobantes de venta asociados al pedido. 
# Devuelve: Arreglo con él o los comprobantes asociados a este pedido de venta.
#  Creada por  MMQ.
#--------------------------------------------------------------------------------------------------------------------
sub GetFactAsociadasPED() {
	my $object			= shift;
	

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	
	$Std::Config::debugging_digikol->ShowOnDebug('PED.pm --> GetFactAsociadasPED SUCURSAL: ' . $object->getProperty('id_sucursal')  . ' <br>');	
	##my $sucursal_aux = Ope::Sucursal->new( $object->{'CONEXION'}, $object->getProperty('id_sucursal') );
	
	my $functionPed = 'ComprobantesFACsxPed';
	if ( $object->getProperty('id_sucursal') eq 2)
		{ $functionPed = 'ComprobantesFACsxPedUK'; }
	if ( $object->getProperty('id_sucursal') eq 3)
		{ $functionPed = 'ComprobantesFACsxPedUY'; }
	if ( $object->getProperty('id_sucursal') eq 4)
		{ $functionPed = 'ComprobantesFACsxPedCH'; }
	if ( $object->getProperty('id_sucursal') eq 6)
		{ $functionPed = 'ComprobantesFACsxPedINDEP_UY'; }	
	if ( $object->getProperty('id_sucursal') eq 7)
		{ $functionPed = 'ComprobantesFACsxPedNJ'; }		
	if ( $object->getProperty('id_sucursal') eq 8)
		{ $functionPed = 'ComprobantesFACsxPedNJ_URU'; }			
	if ( $object->getProperty('id_sucursal') eq 10)
		{ $functionPed = 'ComprobantesFACsxPedCruising'; }												
	
	$Std::Config::debugging_digikol->ShowOnDebug('PED.pm --> GetFactAsociadasPED Funcion de pedidos: ' . $functionPed  . ' <br>');		
	my $query_rec	= "";
	my $queryst  = " SELECT T_COMP, N_COMP, UNIDADES ";
	$queryst	.= " FROM " . $functionPed . "( '" . $object->getProperty('NRO_PEDIDO') . "', " .  
													$object->getProperty('TALON_PED') 	. ", '" .
													$object->getProperty('COD_CLIENT')	. "' ) "	;
	$Std::Config::debugging_digikol->ShowOnDebug('GetFactAsociadasPED : ' . $queryst );												
	$query->querymultiple($queryst);
	return ( $query->getfilas(), $query->getcantfilas() );
}
sub getPEDfromFac() {
	my $object		= shift;
	my $id_sucursal = shift;
	my $nro_fac		= shift;
	
	$Std::Config::debugging_digikol->ShowOnDebug('getPEDfromFac - Sucursal : ' . $id_sucursal  . ' <br>');	
	
	my $query      	= Std::Query->new( $object->{'CONEXION'} );
	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal);
	
	my $queryst      = " SELECT  NRO_PEDIDO ";
	$queryst		.= " FROM " .  $sucursal_aux->getProperty('dblink') . $Tango::Config::tablapedidosfacturas . " ipft ";
	$queryst		.= " WHERE  1 = 1 ";
	$queryst		.= " AND ipft.N_COMP = '" . $nro_fac . "' ";
	$queryst		.= " AND ipft.T_COMP = 'FAC' ";
	
			
	$Std::Config::debugging_digikol->ShowOnDebug('CONSULTA NRO_PEDIDO : ' . $queryst  . ' <br>');		
	my $query_rec 		= $query->queryrecord($queryst);
	my $nro_pedido      = $query_rec->{'NRO_PEDIDO'} ;
	
	$Std::Config::debugging_digikol->ShowOnDebug('PEDIDO? : ' . $nro_pedido  . ' <br>');
	
	return $nro_pedido;


}
sub existenFACTs () {
	my $object	= shift;
	
	# my $query      	= Std::Query->new( $object->{'CONEXION'} );
	# my $queryst      = " SELECT  distinct 'Y' as facturas ";
	# $queryst		.= " FROM ComprobantesFACsxPed( '" . $object->getProperty('NRO_PEDIDO') . "', " . 
														# $object->getProperty('TALON_PED') 	. ", '" .
														# $object->getProperty('COD_CLIENT')	. "' ) "	;
	$Std::Config::debugging_digikol->ShowOnDebug('SUCURSAL DEL PEDIDO : ' . $object->getProperty('id_sucursal')  . ' <br>');	
	##my $sucursal_aux = Ope::Sucursal->new( $object->{'CONEXION'}, $object->getProperty('id_sucursal') );

	my $query      	= Std::Query->new( $object->{'CONEXION'} );
	my $queryst      = " SELECT  distinct 'Y' as facturas ";
	$queryst		.= " FROM " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablarecibos;
	$queryst		.= " irt, " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablapedidosfacturas . " ipft ";
	$queryst		.= " WHERE  1 = 1 ";
	$queryst		.= " AND ipft.nro_pedido = '" . $object->getProperty('NRO_PEDIDO') . "' ";
	$queryst		.= " AND ipft.cod_client = '" . $object->getProperty('COD_CLIENT') . "' ";
	$queryst		.= " AND ipft.talon_ped = "   . $object->getProperty('TALON_PED') ; 
	$queryst		.= " AND ipft.t_comp = irt.T_COMP ";
	$queryst		.= " AND ipft.n_comp = irt.N_COMP ";
			
	$Std::Config::debugging_digikol->ShowOnDebug('CONSULTA DE FACTURAS : ' . $queryst  . ' <br>');		
	my $query_rec 		= $query->queryrecord($queryst);
	my $existe          = $query_rec->{'facturas'} ;
	
	$Std::Config::debugging_digikol->ShowOnDebug('FACTURAS? : ' . $existe  . ' <br>');
	
	return $existe;
}

sub existeOperacion () {
	my $object	= shift;
	
	my $query      	 = Std::Query->new( $object->{'CONEXION'} );
	my $queryst      = " SELECT  ID_GVA81 ";
	$queryst		.= " FROM " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaoperaciones;
	$queryst		.= " WHERE  1 = 1 ";
	$queryst		.= " AND  COD_CLASIF= '" . $object->getProperty('COD_CLASIF') . "' ";
	
			
	$Std::Config::debugging_digikol->ShowOnDebug('PED.pm --> existeOperacion : ' . $queryst  . ' <br>');		
	my $query_rec 		= $query->queryrecord($queryst);
	my $cod_gva81          = $query_rec->{'ID_GVA81'} ;
	
	$Std::Config::debugging_digikol->ShowOnDebug('COD_CLASIF? : ' . $cod_gva81  . ' <br>');
	
	return $cod_gva81;
}

sub getTotalFacturas {
	my $object    	= shift;
	

	my $fechaaux = Std::Fecha->new();

	# my $query      = Std::Query->new( $object->{'CONEXION'} );
	# my $query_stmt = "";
	# my $queryst="";
	# $queryst.=" SELECT SUM(UNIDADES) importe_facturas_ped";
	# $queryst.=" FROM ComprobantesFACsxPed( '" . $object->getProperty('NRO_PEDIDO') . "', " . 
										# $object->getProperty('TALON_PED') 	. ", '" .
										# $object->getProperty('COD_CLIENT')	. "' ) " ;
	# $queryst.=" GROUP BY NRO_PEDIDO ";
	
	my $sucursal_aux = Ope::Sucursal->new( $object->{'CONEXION'}, $object->getProperty('id_sucursal') );
	my $query      	= Std::Query->new( $object->{'CONEXION'} );
	my $queryst      = " SELECT  SUM(UNIDADES) importe_facturas_ped ";
	$queryst		.= " FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablarecibos;
	$queryst		.= " irt, " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablapedidosfacturas . " ipft ";
	$queryst		.= " WHERE  1 = 1 ";
	$queryst		.= " AND ipft.nro_pedido = '" . $object->getProperty('NRO_PEDIDO') . "' ";
	$queryst		.= " AND ipft.cod_client = '" . $object->getProperty('COD_CLIENT') . "' ";
	$queryst		.= " AND ipft.talon_ped = "   . $object->getProperty('TALON_PED') ; 
	$queryst		.= " AND ipft.t_comp = irt.T_COMP ";
	$queryst		.= " AND ipft.n_comp = irt.N_COMP ";
	$queryst		.=" GROUP BY NRO_PEDIDO ";
	$Std::Config::debugging_digikol->ShowOnDebug('TOTAL FACTS POR PEDIDO: ' . $queryst . ' ....<br>');
	my $query_rec = $query->queryrecord($queryst);

	if ( $query_rec->{'importe_facturas_ped'} )
	{
		return	$query_rec->{'importe_facturas_ped'};
	}else{
		return 0;
	}	
}

sub cancelarPedido {
	my $object 			= shift;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Begin transaccion <br>');
	my $query	= Std::Query->new($object->{'CONEXION'});		
	my $result = "";
	$query->inittran(); 
	
	$result= $object->cancelarPED();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló cancelar pedido.....<br>');
		$query->rollbacktran(); 
		return 0;
	}
	### Borrar isa_liquidaciones  asociados a este pedido cancelado
	$result= $object->cancelarIsaLiqPED();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló borrar registros en isa_liquidaciones.....<br>');
		$query->rollbacktran(); 
		return 0;
	}
	
	# Si llego hasta aca es por que pudo grabar toda la informacion
	$query->committran(); 

	return ($result);	
}
# /*sub insert {
	
	# my $object 				= shift;
	# my $id_preliquidacion	= shift;
	# my $parada_preliq		= shift;
	# ##my $arregloitems 	= shift;
	# ##my $cantitems		= shift;
		
	# my $result 			= "";
	# my $error 			= 'N'	;
	
	# $Std::Config::debugging_digikol->ShowOnDebug('Begin transaccion INSERT PEDIDO de VENTA <br>');
	# my $query	= Std::Query->new($object->{'CONEXION'});	

	# my $query_check = " select nro_pedido from isa_liquidaciones where id_preliquidacion = '".$id_preliquidacion."' order by nro_pedido desc ";
	# my $query_rec = $query->queryrecord($query_check);
	# my $nro_pedido = $query_rec->{'nro_pedido'};	
	# if ($nro_pedido){	
		# $result = "existe";
		# return ($nro_pedido ,$result);	
	# }else{
		
		# $query->inittran(); 
		
		# ($nro_pedido, $result)	= $object->getNextNroPedido();
		# if ($result) 
		# {	
			# $Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló obtener nro de pedido.....<br>');
			# $query->rollbacktran(); 
			# return (0,$result);
		# }	
		
		
		# #  INSERT renglones
		# my $totalPedido = 0.0;
		# # Seteo el Campo NRO_PEDIDO con el numero
		# $object->setProperty('NRO_PEDIDO', $nro_pedido);
		
		# for ( my $i = 1; $i <= $object->getMaxLine(); $i++) 
			# {	$totalPedido = $totalPedido + $object->getLineProperty('L_PRECIO', $i);	}
			
			
		# #  INSERT de la Cabecera
		# $Std::Config::debugging_digikol->ShowOnDebug('Sigo...inserto cabecera ....<br>' . $nro_pedido);
		
		# my $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . "SEQUENCE_GVA21 AS id_gva21_next " ;
		# my $idgva21_rec     = $query->queryrecord($queryst);
		# my $id_gva21		= $idgva21_rec->{'id_gva21_next'};
		
		# $object->setProperty('ID_GVA21', $id_gva21);
		
		# if ( $object->getProperty('MON_CTE') eq 0 ) 
		# {
			# $totalPedido = $totalPedido * $object->getProperty('COTIZ'); 
		# }										 
		# #Realizo Insert Cabecera 
		# $object->setProperty('TOTAL_PEDI', $totalPedido);
		# $result = $object->graboCabeceraPED();
		# if ($result) 
		# {	
			# $Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló insert cabecera pedido.....<br>');
			# $Std::Config::debugging_digikol->ShowOnDebug('Salgo x rollback....<br>');
			# $query->rollbacktran(); 
			# return (0,$result);
		# }
		
		# $Std::Config::debugging_digikol->ShowOnDebug('Sigo...inserto renglones ....<br>' .
													# $object->getProperty('NRO_PEDIDO') . ' -- ID_GVA21 : ' . $object->getProperty('ID_GVA21'));
		# ($result, $totalPedido) = $object->graboRenglonPED($id_preliquidacion, $parada_preliq);
		# $Std::Config::debugging_digikol->ShowOnDebug('Result ....<br>' . $result);
		# if ($result) 
		# {	
			# $Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló insert renglones pedido.....<br>');
			# $query->rollbacktran(); 
			# return (0,$result);
		# }	
		
		
		
		
		
		# # Si llego hasta aca es por que pudo grabar toda la informacion
		# $query->committran(); 
	# }
	# return ($nro_pedido ,$result);	
	
# } */

sub insert {
	
	my $object 				= shift;
	my $id_preliquidacion	= shift;
	my $parada_preliq		= shift;
	
	my $result	= "";
	my $query	= Std::Query->new($object->{'CONEXION'});	

	### Se vuelve a chequear que la preliquidacion no tenga un pedido generado ya.	
	my $query_check = " select nro_pedido from isa_liquidaciones where id_preliquidacion = '".$id_preliquidacion."' order by nro_pedido desc ";
	my $query_rec = $query->queryrecord($query_check);
	my $nro_pedido = $query_rec->{'nro_pedido'};	
	if ($nro_pedido){	
		$result = "existe";
		return ($nro_pedido ,$result);	
	}
	### -- Fin pedido generado
	
	my $data;
		
	## Genero el registro
	(my $errores, $data) = $object->generoTxtCabPED($data);
	$data = $object->generoTxtRenglonPED($data);
	
	if ($errores) 	{	return (0, $errores); }
  $Std::Config::debugging_digikol->ShowOnDebug('PED.pm --> Llamada : ' . $data. " --- "  . '<br>');
	
	
	### PREPARO EL LLAMADO AL WEB SERVICE
	my $json = JSON->new->allow_nonref;
	# my $client = REST::Client->new();
	# $client->setHost($Tango::Config::TANGO_HOST);
	# $client->addHeader('ApiAuthorization'	, $Tango::Config::API_KEY_TANGO); 
	# $client->addHeader('Company'			, $Tango::Config::COMPANY_TANGO_AR);
	# $client->addHeader('Content-Type'		, 'application/json');
	
	##allow_nonref->encode(JSON::true)
	###my $json_data = encode_json($data);
	my $json_data = $json->encode($data);
	$Std::Config::debugging_digikol->ShowOnDebug('PED.pm --> json_data : ' . $json_data. " --- "  . '<br>');
	$client->POST('/Api/Create?process=19845', $json_data);
	my $response = from_json($client->responseContent());
	
	###print $client->responseContent();
	
	if (!$response->{'savedId'})
	{
      	### Falló la ejecución de la api
    	return(0, $response->{exceptionInfo}->{messages}->[0]);
	}

	## Si es exitoso genero registro en isa_liquidaciones 
	# 1) obtengo Nro de pedido con el api de consulta. 
	$client->GET('/Api/GetById?process=19845&id=' . $response->{'savedId'});
	my $response = from_json($client->responseContent());
	
	
	if ( !$response->{'value'}->{'NRO_PEDIDO'} )
	{
		$Std::Config::debugging_digikol->ShowOnDebug('PED.pm --> No se pudo recuperar el pedido  : ' . $response->{'savedId'}. " --- "  . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('PED.pm --> Debería cancelarse este pedido y volver a generar otro. --- <br>');
		return (0, $response->{exceptionInfo}->{messages}->[0]);
	}	
			
	$query->inittran();
	
	for ( my $i = 1; $i <= $object->getMaxLine(); $i++) 
	{
		### Insert la tabla de liquidaciones

		my $txtconsulta = "INSERT INTO isa_liquidaciones ( ";
		$txtconsulta .= "   id_preliquidacion, ";
		$txtconsulta .= "   parada, ";
		$txtconsulta .= "   item, ";
		$txtconsulta .= "   desc_item_liq, ";
		$txtconsulta .= "   id_sucursal_item_liq, ";
		$txtconsulta .= "   monto, ";
		$txtconsulta .= "   linea_liq, ";
		$txtconsulta .= "   nro_pedido, ";
		$txtconsulta .= "   n_renglon ";
		$txtconsulta .= ") VALUES ( ";
		$txtconsulta .= "    " . $id_preliquidacion								. " ,";
		$txtconsulta .= "    " . $parada_preliq									. " ,";
		$txtconsulta .= "    " . $object->getLineProperty('L_ID_ITEM', $i)		. " ,";
		$txtconsulta .= "   '" . $object->getLineProperty('L_R_DESC', $i)		. "' ,";
		$txtconsulta .= "   '" . $object->getLineProperty('L_ID_SUCURSAL_ITEM', $i)	. "' ,";
		$txtconsulta .= "    " . $object->getLineProperty('L_PRECIO', $i)		. " ,";
		$txtconsulta .= "    " . $i-1											. " ,";
		$txtconsulta .= "   '" . $response->{'value'}->{'NRO_PEDIDO'} 			. "',"; # nro_pedido
		$txtconsulta .= "    " . $i; 											# nro_renglon.
		$txtconsulta .= " ) ";
		
		$Std::Config::debugging_digikol->ShowOnDebug('Inserto Liquidacion: ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
			
		if ($result) 
		{	
			 $Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló obtener nro de pedido.....<br>');
			 $query->rollbacktran(); 
			 return (0,$result);
		}	
	}
		
	$query->committran();	
		
	return ($response->{'value'}->{'NRO_PEDIDO'} ,$result);	
	
}

sub setInfoCabPedidoxSuc {

	my $object		= shift;
	
	my $ID_TALON_PED 	= 	"";
	my $depo_sta22		= 379;
	my $id_gva24		= 1;  ## codigo de transporte
	my $id_gva23		= 3;
	my $id_gva10		= 1;
	
	my $errores = "";
	
	if (  $object->getProperty('id_sucursal') eq 7 or $object->getProperty('id_sucursal') eq 8 or $object->getProperty('id_sucursal') eq 10)
	{
		my $queryst = "	SELECT ID_GVA23 FROM " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablavendedores . 
						" WHERE COD_VENDED = '" . $object->getProperty('COD_VENDED') . "' ";
		my $querysucped			= Std::Query->new($object->{'CONEXION'});
		my $idgva23_rec		= $querysucped->queryrecord($queryst);

		$Std::Config::debugging_digikol->ShowOnDebug('PED.pm --> setInfoCabPedidoxSuc --> Consulta vendedor.... >>' . $queryst);
		if ( $idgva23_rec->{'ID_GVA23'} )
			{$id_gva23 = $idgva23_rec->{'ID_GVA23'};}
	}
	$Std::Config::debugging_digikol->ShowOnDebug('PED.pm --> setInfoCabPedidoxSuc --> Idvendedor....<br>' . $id_gva23);
		
	
	if ( $object->getProperty('id_sucursal') eq 1) ## ISA_AR
	{ 	$ID_TALON_PED = $Tango::Config::TALON_PED_AR; 
	}elsif( $object->getProperty('id_sucursal') eq 6) ## INDEP_UY
	{ 	$ID_TALON_PED = $Tango::Config::TALON_PED_INDEP_UY; 
	}elsif( $object->getProperty('id_sucursal') eq 3) ## ISA_UY
	{ 	$ID_TALON_PED = $Tango::Config::TALON_PED_UY; 
	}elsif ( $object->getProperty('id_sucursal') eq 7) ## NAVI_AR
	{ 	$ID_TALON_PED 	= $Tango::Config::TALON_PED_NAVI_AR; 
		$depo_sta22		= 1;
	}elsif ( $object->getProperty('id_sucursal') eq 10) ## CRUSING
	{ 	$ID_TALON_PED 	= $Tango::Config::TALON_PED_CRUISING; 
		$depo_sta22		= 1;
	}elsif ( $object->getProperty('id_sucursal') eq 8) ## TSOLLIS_UY
	{ 	$ID_TALON_PED 	= $Tango::Config::TALON_PED_NAVI_UY; 
		$depo_sta22		= 1;
		$id_gva10		= 2;
	}
	
	if ( $ID_TALON_PED )
	{
		$object->setProperty('ID_TALON_PED'	, $ID_TALON_PED);
	}
	else {
		$errores = "No existe talonario para esta empresa. Consultar al administrador <br> ";
	}	
	$object->setProperty('ID_STA22'		, $depo_sta22);
	$object->setProperty('ID_GVA24'		, $id_gva24);
	$object->setProperty('ID_GVA23'		, $id_gva23);
	$object->setProperty('ID_GVA10'		, $id_gva10);
	
	if ( $object->getProperty('id_company'))
	{
		$client->addHeader('Company', $object->getProperty('id_company'));	
	}	
	else {
		$errores .= "La companía no está seteada para esta sucursal. No se puede generar un pedido. <br> ";
	}
	return $errores;
}

sub generoTxtCabPED { 
	my $object	= shift;
	my $data	= shift;
	
	my $errores = "";
	
	$errores = $object->setInfoCabPedidoxSuc();			
				
		
	# Obtener la fecha actual
	my $today 		= Date::Simple->today;
	my $formatted 	= $today->format . 'T00:00:00';	
	
	my $moneda = 2;		#-- id 2 = USD!
	my $lista =  $object->getProperty('ID_GVA10');		#-- id 1 = Lista en USD!
	if ( $object->getProperty('MON_CTE') == 1)
		{	$moneda = 1; 
			$lista = 3;} #-- Moneda corriente 
			
	$Std::Config::debugging_digikol->ShowOnDebug('en LEYENDA4: ' . $object->getProperty('LEYENDA_4') . " --- "  . '<br>');
	
	$data->{'ID_GVA43_TALON_PED'} 	= $object->getProperty('ID_TALON_PED');
	$data->{'ESTADO'} 				= $object->getProperty('ESTADO');
	$data->{'FECHA_PEDIDO'} 		= $formatted ;
	$data->{'ID_GVA14'} 			= $object->getProperty('ID_GVA14');
	$data->{'ES_CLIENTE_HABITUAL'}	= JSON::true;
	$data->{'ID_GVA01'} 			= $object->getProperty('ID_GVA01');
	$data->{'ID_GVA23'} 			= $object->getProperty('ID_GVA23');
	$data->{'ID_GVA24'} 			= $object->getProperty('ID_GVA24');
	$data->{'ID_STA22'} 			= $object->getProperty('ID_STA22');
	$data->{'ID_MONEDA'} 			= $moneda;
	$data->{'ID_GVA10'} 			= $lista;
	$data->{'COTIZACION'} 			= $object->getProperty('COTIZ');
	$data->{'ID_ASIENTO_MODELO_GV'} = 1;
	$data->{'ID_GVA81'} 			= $object->getProperty('ID_GVA81');
	$data->{'COMPROMETE_STOCK'} 	= JSON::false;
	$data->{'LEYENDA_1'} 			= $object->getProperty('LEYENDA_1');
	$data->{'LEYENDA_2'} 			= $object->getProperty('LEYENDA_2');
	$data->{'LEYENDA_3'} 			= $object->getProperty('LEYENDA_3') ;
	$data->{'LEYENDA_4'} 			= $object->getProperty('LEYENDA_4');
	$data->{'LEYENDA_5'} 			= $object->getProperty('LEYENDA_5');
	$data->{'NRO_OC_COMP'} 			= $object->getProperty('NRO_OC_COMP');
	$data->{'OBSERVACIONES'} 		= 'X API x Perl' ;
		
	
	return $errores, $data;
  
}

sub generoTxtRenglonPED {

	my $object	= shift;
	my $data	= shift;
	
	
	my $cantReng = $object->getMaxLine();
	
	$Std::Config::debugging_digikol->ShowOnDebug('en GeneroTxtRenglon: ' . $cantReng . " --- "  . '<br>');
	my $totalPed	= 0.0;
	
	if ( $cantReng > 0 )
	{
		for ( my $i = 1; $i <= $cantReng; $i++) 
		{
			 $totalPed = $totalPed + $object->getLineProperty('L_PRECIO', $i);
			 
			 $Std::Config::debugging_digikol->ShowOnDebug('en GeneroTxtRenglon: ' .$object->getLineProperty('L_ID_ITEM', $i) . " --- "  . '<br>');
			 			 
			 $data->{'RENGLON_DTO'}->[$i-1]->{'ID_STA11'} 					 = $object->getLineProperty('L_ID_ITEM', $i);
			 $data->{'RENGLON_DTO'}->[$i-1]->{'ID_STA22'} 					 = $object->getProperty('ID_STA22');
			 $data->{'RENGLON_DTO'}->[$i-1]->{'DESCRIPCION_ARTICULO'} 		 =  substr($object->getLineProperty('L_R_DESC', $i), 0, 50)  ;
			 $data->{'RENGLON_DTO'}->[$i-1]->{'DESCRIPCION_ADICIONAL_ARTICULO'}=  substr($object->getLineProperty('L_R_DESC', $i), 50, 20);
			 $data->{'RENGLON_DTO'}->[$i-1]->{'CANTIDAD_PEDIDA'}				 = $object->getProperty('D_CANT_PEDID');
			 $data->{'RENGLON_DTO'}->[$i-1]->{'CANTIDAD_A_FACTURAR'}			 = $object->getProperty('D_CANT_A_FAC');
			 $data->{'RENGLON_DTO'}->[$i-1]->{'CANTIDAD_PENDIENTE_A_FACTURAR'} = $object->getProperty('D_CANT_PEN_F');
			 $data->{'RENGLON_DTO'}->[$i-1]->{'PRECIO'}						 = $object->getLineProperty('L_PRECIO', $i);
			 $data->{'RENGLON_DTO'}->[$i-1]->{'ID_GVA81'} 					 = $object->getProperty('ID_GVA81');
			 $data->{'RENGLON_DTO'}->[$i-1]->{'OBSERVACIONES'} 				 = undef;
		}
			
	}	

	return $data;
}

sub getNextNroPedido {
		my $object	= shift;
		
		
	my $result = "";
		## GVA21


		# Obtengo el próximo número a utilizar

		if ( $object->getProperty('id_sucursal') eq 2)  ## ISA_UK
		{ 
			$object->setProperty('TALON_PED', '15');
			$object->setProperty('D_TALON_PED','15');
			$object->setProperty('R_TALONARIO', '15');
		} elsif ( $object->getProperty('id_sucursal') eq 4) ## ISA_CH
		{ 
			$object->setProperty('TALON_PED', '16');
			$object->setProperty('D_TALON_PED','16');
			$object->setProperty('R_TALONARIO', '16');
		} elsif ( $object->getProperty('id_sucursal') eq 6) ## INDEP_UY
		{ 
			$object->setProperty('TALON_PED', '17');
			$object->setProperty('D_TALON_PED','17');
			$object->setProperty('R_TALONARIO', '17');
		}
			
		#### Obtengo el nro de sucursal
		my $queryst = "	SELECT SUCURSAL FROM " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablatalonarioPedidos . 
						" WHERE TALONARIO = '" . $object->getProperty('TALON_PED') . "' ";
		my $querysucped			= Std::Query->new($object->{'CONEXION'});
		my $sucursal_rec		= $querysucped->queryrecord($queryst);
		
		$Std::Config::debugging_digikol->ShowOnDebug('PED.pm --> getNextPedido --> Consulta sucursal.... >>' . $queryst);
		$Std::Config::debugging_digikol->ShowOnDebug('PED.pm --> getNextPedido --> Sucursal....<br>' . $sucursal_rec->{'SUCURSAL'});
		
		if ( !$sucursal_rec->{'SUCURSAL'} )
		{
			$result = "No se pudo obtener la sucursal del talonario de pedidos nro.: " .  $object->getProperty('TALON_PED') . "<br>";
			return (0 , $result);
		}

						
		$queryst = "SELECT  '" . $sucursal_rec->{'SUCURSAL'} . 
							"'  + REPLICATE('0', 8 - LEN(CONVERT(varchar,MAX(CONVERT(int,RIGHT(nro_pedido, 8))+ 1))))
							   + CONVERT(varchar,MAX(CONVERT(int,RIGHT(nro_pedido, 8))+ 1)) pedido
					FROM  " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablapedidoscab . "  WITH (UPDLOCK)

					WHERE TALON_PED = '" . $object->getProperty('TALON_PED') . "' ";

		$Std::Config::debugging_digikol->ShowOnDebug('PED.pm --> getNextPedido --> Consulta prox. nro .....<br>' . $queryst );						
		my $queryncomp		= Std::Query->new($object->{'CONEXION'});
		my $ncomp_rec 		= $queryncomp->queryrecord($queryst);
		$Std::Config::debugging_digikol->ShowOnDebug('PED.pm --> getNextPedido --> Pedido....<br>' . $ncomp_rec->{'pedido'});
		
		if ( !$ncomp_rec->{'pedido'})
		{
			$ncomp_rec->{'pedido'} = $sucursal_rec->{'SUCURSAL'} . '00000001';
		}
		return ($ncomp_rec->{'pedido'}, $result);
}

sub getDescEstadoPedido {
	my $object    = shift;
	my $id_estado = shift;

	my $desc_estado = "Estado Desconocido";

	if    ( $id_estado eq 1 ) { $desc_estado = "Ingresado"; } 	# NO CREO LO USEMOS , ESTO ES SI ESTA PARAMETRIZADO LA APROBACION DEL MISMO ANTES DE FACTURAR.
	elsif ( $id_estado eq 2 ) { $desc_estado = "Aprobado"; } 	# ASI DEBERIAN DE INGRESAR.
	elsif ( $id_estado eq 3 ) { $desc_estado = "Cumplido"; } 	# UNA VEZ FACTURADO EN SU TOTALIDAD.
	elsif ( $id_estado eq 4 ) { $desc_estado = "Cerrado"; } 	# ES CUANDO SE FACTURA PARCIAL Y EL PENDIENTE NO SE VA A FACTURAR MAS.
	elsif ( $id_estado eq 5 ) { $desc_estado = "Anulado"; }
	elsif ( $id_estado eq 6 ) { $desc_estado = "Revisado"; } 	# SI USAMOS APROBACION.
	elsif ( $id_estado eq 7 ) { $desc_estado = "Desaprobado"; } # IDEM ATERIOR.
	
	return $desc_estado;
}

sub cancelarPED {
	my $object       = shift;

	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtupdate = "";
	$txtupdate  = " UPDATE " . $object->getProperty('sucursal_dblink') . 
								$Tango::Config::tablapedidoscab . " SET estado = 5 "; # id 5 corresponde a estado ANULADO
	$txtupdate .= " WHERE ltrim(NRO_PEDIDO) = ltrim('" . $object->getProperty('NRO_PEDIDO') . "')";
	$txtupdate .= "    AND TALON_PED = " . $object->getProperty('TALON_PED') . " ";
			
	$Std::Config::debugging_digikol->ShowOnDebug('PED.pm --> cancelarPED : ' . $txtupdate . " --- "  . '<br>');
	my $result = $query->ejecutatran($txtupdate);
		
	return $result;
		
}

sub cancelarIsaLiqPED {
	my $object       = shift;

	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtupdate = "";
	$txtupdate  = " DELETE FROM  isa_liquidaciones ";
	$txtupdate .= " WHERE ltrim(NRO_PEDIDO) = ltrim('" . $object->getProperty('NRO_PEDIDO') . "') ";
			
	$Std::Config::debugging_digikol->ShowOnDebug('borro registros en isa_liquidaciones: ' . $txtupdate . " --- "  . '<br>');
	my $result = $query->ejecutatran($txtupdate);
		
	return $result;

}

sub cancelado()
{	
	my $object       = shift;

	my $query       = Std::Query->new( $object->{'CONEXION'} );
	
	my $queryst="";
	$queryst.=" SELECT ESTADO ";
	$queryst.=" FROM " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablapedidoscab;
	$queryst.=" WHERE ltrim(NRO_PEDIDO) = ltrim('" . $object->getProperty('NRO_PEDIDO') . "') ";

	my $query_rec = $query->queryrecord($queryst);

	if ( $query_rec->{'ESTADO'} eq 5 ) ### CANCELADO
	{
		return 'Y';
	}else{
		return 'N';
	}
}
sub graboCabeceraPED {
	my $object       = shift;

	#=======================================
	# Grabo la Cabecera de la Factura
	#=======================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $result		= "";
	my $txtconsulta = "";
	
	$txtconsulta = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablapedidoscab;
	$txtconsulta .= " ( ";
	$txtconsulta .= " FILLER , APRUEBA, ";
	$txtconsulta .= "CIRCUITO, ";
	$txtconsulta .= " COD_CLIENT, COD_SUCURS, ";
	$txtconsulta .= " COD_TRANSP, COD_VENDED, COMENTARIO, COMP_STK, COND_VTA,";
	$txtconsulta .= " COTIZ,";
	$txtconsulta .= " ESTADO, EXPORTADO, FECHA_APRU, ";
	$txtconsulta .= " FECHA_ENTR,FECHA_PEDI, HORA_APRUE,ID_EXTERNO,";
	$txtconsulta .= " LEYENDA_1,LEYENDA_2,LEYENDA_3,LEYENDA_4,LEYENDA_5,";
	$txtconsulta .= " MON_CTE,N_LISTA,N_REMITO,NRO_O_COMP,";
	$txtconsulta .= " NRO_PEDIDO,NRO_SUCURS,ORIGEN,PORC_DESC,";
	$txtconsulta .= " REVISO_FAC,REVISO_PRE,REVISO_STK,TALONARIO,";
	$txtconsulta .= " TALON_PED,TOTAL_PEDI,TIPO_ASIEN,MOTIVO,";
	$txtconsulta .= " HORA,COD_CLASIF,ID_ASIENTO_MODELO_GV,TAL_PE_ORI,";
	$txtconsulta .= " NRO_PE_ORI, " ; 
	$txtconsulta .= " FECHA_INGRESO,HORA_INGRESO,USUARIO_INGRESO,";
	$txtconsulta .= " TERMINAL_INGRESO, ";
	$txtconsulta .= " ID_DIRECCION_ENTREGA, ";
	$txtconsulta .= " METODO_EXPORTACION ";
	##$txtconsulta .= " FECHA_ULTIMA_MODIFICACION,HORA_ULTIMA_MODIFICACION,";
	#$txtconsulta .= " USUA_ULTIMA_MODIFICACION,TERM_ULTIMA_MODIFICACION";
	$txtconsulta .= " )VALUES";
	$txtconsulta .= "	( ";
	$txtconsulta .= "'" 	. 	$object->getProperty('FILLER') . "'";	
	##$txtconsulta .= ",  " 	. 	$object->getProperty('ID_GVA21') .  "";
	$txtconsulta .= ", '" 	. 	$object->getProperty('APRUEBA') . "'";	
	$txtconsulta .= ", " 	. 	$object->getProperty('CIRCUITO') . " ";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('COD_CLIENT') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('COD_SUCURS') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('COD_TRANSP') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('COD_VENDED') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('COMENTARIO') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('COMP_STK') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('COND_VTA') . "'";	
	$txtconsulta .= ", " 	.	$object->getProperty('COTIZ') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('ESTADO') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('EXPORTADO') ;	
	$txtconsulta .= ", '" 	. 	$object->getProperty('FECHA_APRU') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('FECHA_ENTR') . "'";;	 	# Fecha Entrega
	##$txtconsulta .= ", 		replace(convert(varchar, getdate(), 111), '/', '-')"; 		# Fecha pedido
	$txtconsulta .= ", 		cast(getdate() As Date) " ; 			# Fecha pedido
	$txtconsulta .= ", '" 	. 	$object->getProperty('HORA_APRUE') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('ID_EXTERNO') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('LEYENDA_1') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('LEYENDA_2') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('LEYENDA_3') . "'";	
	$txtconsulta .= ", '" 	. 	substr($object->getProperty('LEYENDA_4'), 0,60) . "'";	
	##$txtconsulta .= ", '" 	. 	$object->getProperty('LEYENDA_4') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('LEYENDA_5') . "'";	
	$txtconsulta .= ", " 	. 	$object->getProperty('MON_CTE') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('N_LISTA') ;	
	$txtconsulta .= ", '" 	.	$object->getProperty('N_REMITO')   . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('NRO_O_COMP') . "'";
	$txtconsulta .= ", ' "  . 	$object->getProperty('NRO_PEDIDO') . "'";	
	$txtconsulta .= ", " 	.	$object->getProperty('NRO_SUCURS') ;	
	$txtconsulta .= ", '" 	. 	$object->getProperty('ORIGEN') . "'" ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('PORC_DESC') ;	
	$txtconsulta .= ", '" 	. 	$object->getProperty('REVISO_FAC'). "'" ;	
	$txtconsulta .= ", '" 	. 	$object->getProperty('REVISO_PRE') . "'" ;		
	$txtconsulta .= ", '" 	. 	$object->getProperty('REVISO_STK') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('TALONARIO') . "'";;	
	$txtconsulta .= ", " 	. 	$object->getProperty('TALON_PED') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('TOTAL_PEDI') ;
	$txtconsulta .= ", '" 	. 	$object->getProperty('TIPO_ASIEN') . "'" ;	
	$txtconsulta .= ", '" 	. 	$object->getProperty('MOTIVO') . "'" ;		
	$txtconsulta .= ", '" 	. 	$object->getProperty('HORA') . "'" ;		
	$txtconsulta .= ", '" 	. 	$object->getProperty('COD_CLASIF') . "'";	
	$txtconsulta .= ", NULL " ;	# ID_ASIENTO_MODELO_GV
	$txtconsulta .= ", " 	. 	$object->getProperty('TAL_PE_ORI') ;	
	$txtconsulta .= ", '" 	. 	$object->getProperty('NRO_PE_ORI') . "'";	
	$txtconsulta .= ", cast(getdate() As Date) ";
	$txtconsulta .= ", '" 	. 	$object->getProperty('HORA_INGRESO') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('USUARIO_INGRESO') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('TERMINAL_INGRESO') . "'";	
	if ( !$object->getProperty('ID_DIRECCION_ENTREGA') )
		{ $txtconsulta .= ", NULL ";	}
	else 
		{ $txtconsulta .= ", " 	. 	$object->getProperty('ID_DIRECCION_ENTREGA') . " ";	}
	
	$txtconsulta .= ", '" 	. 	$object->getProperty('METODO_EXPORTACION') . "'";	
	#$txtconsulta .= ", " 	. 	$object->getProperty('HORA_ULTIMA_MODIFICACION') ;	
	#$txtconsulta .= ", " 	. 	$object->getProperty('USUA_ULTIMA_MODIFICACION') ;	
	#$txtconsulta .= ", " 	. 	$object->getProperty('TERM_ULTIMA_MODIFICACION') ;	
	$txtconsulta .= " )" ;

	
	$Std::Config::debugging_digikol->ShowOnDebug('gen cabecera ped: --' . $txtconsulta . '---<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	return $result;

}

sub graboRenglonPED {
	my $object          	= shift;
	my $id_preliquidacion	= shift;
	my $parada_preliq		= shift;
	
	
	# my $arregloitems	= shift;
	# my $cantitems		= shift;
	
	
    
	my $query       = Std::Query->new( $object->{'CONEXION'});
	my $txtconsulta = "";
	my $result		= "";
	my $totalPed	= 0.0;
	my $nro_renglon = 0;
	##for ( my $i = 0, $nro_renglon = 1; $i < $cantitems; $i++, $nro_renglon++) {
	for ( my $i = 1; $i <= $object->getMaxLine(); $i++) {

		
		# $object->setProperty('D_COD_ARTICU', 	$obj_art->getProperty('cod_tango'));
		# $object->setProperty('D_PRECIO', 		$arregloitems->[$i]{'monto'});
		# $object->setProperty('R_DESC', 			$arregloitems->[$i]{'desc_item_liq'});
		
		$totalPed = $totalPed + $object->getLineProperty('L_PRECIO', $i);
		
		# GVA03
		$txtconsulta = "";
		$txtconsulta .= "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablapedidosdet . " ( ";
		$txtconsulta .= " CAN_EQUI_V, CANT_A_DES, CANT_A_FAC, CANT_PEDID, ";
		$txtconsulta .= " CANT_PEN_D, CANT_PEN_F, COD_ARTICU, DESCUENTO, N_RENGLON,  ";
		$txtconsulta .= " NRO_PEDIDO, PEN_REM_FC,PEN_FAC_RE, PRECIO, TALON_PED, ";
		$txtconsulta .= " COD_CLASIF ,";
		#$txtconsulta .= "CANT_A_DES_2, CANT_A_FAC_2, CANT_PEDID_2,CANT_PEN_D_2, "; 
		#$txtconsulta .= " CANT_PEN_F_2, PEN_REM_FC_2, PEN_FAC_RE_2, 
		$txtconsulta .= " ID_MEDIDA_VENTAS, ID_MEDIDA_STOCK, UNIDAD_MEDIDA_SELECCIONADA, PRECIO_BONIF ) ";
		#$txtconsulta .= " ID_MEDIDA_STOCK_2, 
		$txtconsulta .= " VALUES( ";
		#$txtconsulta .= "'"		. $object->getProperty('D_FILLER') . "',";	
	    $txtconsulta .= "    " 	. $object->getProperty('D_CAN_EQUI_V');	        
		$txtconsulta .= " , '" 	. $object->getProperty('D_CANT_A_DES') . "'";	
	    $txtconsulta .= " , '" 	. $object->getProperty('D_CANT_A_FAC') . "'";  	
		$txtconsulta .= " , '" 	. $object->getProperty('D_CANT_PEDID') . "'";  	
		$txtconsulta .= " , "  	. $object->getProperty('D_CANT_PEN_D');	 		     	
		$txtconsulta .= " , "  	. $object->getProperty('D_CANT_PEN_F');	 		 
		$txtconsulta .= " , '" 	. $object->getLineProperty('L_COD_ARTICU', $i) . "'"; 			
		$txtconsulta .= " , "  	. $object->getProperty('D_DESCUENTO') ;	 
		$txtconsulta .= " , "  	. $i; # n_rengl_c
		$txtconsulta .= " , ' " . $object->getProperty('NRO_PEDIDO') . "'"; # le agrego un espacio adelante				
		$txtconsulta .= " , "  	. $object->getProperty('D_PEN_REM_FC');	 		
		$txtconsulta .= " , "  	. $object->getProperty('D_PEN_FAC_RE') ;	 
		$txtconsulta .= " , "  	. $object->getLineProperty('L_PRECIO', $i)  ;	 
		$txtconsulta .= " , '"  . $object->getProperty('D_TALON_PED') . "'" ; 
		$txtconsulta .= " , '"  . $object->getProperty('COD_CLASIF') . "'" ; 
		$txtconsulta .= " , '"  . $object->getProperty('D_ID_MEDIDA_VENTAS') . "'" ; 
		$txtconsulta .= " , '"  . $object->getProperty('D_ID_MEDIDA_STOCK') . "'" ; 
		$txtconsulta .= " , '"  . $object->getProperty('D_UNIDAD_MEDIDA_SELECCIONADA') . "'" ; 
		$txtconsulta .= " , "  . $object->getLineProperty('L_PRECIO', $i). " " ; 
		$txtconsulta .= " ) " ;  
		$Std::Config::debugging_digikol->ShowOnDebug('INSERT DE RENGLONES PEDIDO: ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
			
		if ( $result )
			{ return $result;}
			
		## Agrego las descripciones custom a la tabla de descripciones
		## GVA45 - tablapedidosdetDescripciones
		$txtconsulta = "";
		$txtconsulta .= "INSERT INTO " . $object->getProperty('sucursal_dblink') . 
											$Tango::Config::tablapedidosdetDescripciones;
		$txtconsulta .= " ( FILLER, COD_MODELO, [DESC], DESC_ADIC, ";
		$txtconsulta .= " N_COMP, N_RENGLON, T_COMP, ";
		$txtconsulta .= " TALONARIO ) ";
		$txtconsulta .= " VALUES( ";
		$txtconsulta .= "'"		. $object->getProperty('R_FILLER') . "'";	
	    $txtconsulta .= " , '"  	. $object->getProperty('R_COD_MODELO') . "'";
		# $txtconsulta .= " , '" 	. substr($object->getProperty('R_DESC'), 0, 30) . "'";	
		$txtconsulta .= " , '" 	. substr($object->getLineProperty('L_R_DESC', $i), 0, 30) . "'";		
	    #$txtconsulta .= " , '" 	. substr($object->getProperty('R_DESC_ADIC'), 0,20) . "'";  	
		$txtconsulta .= " , '" 	. substr($object->getLineProperty('L_R_DESC', $i), 30, 20) . "'";		
	    $txtconsulta .= " , ' " . $object->getProperty('NRO_PEDIDO') . "'" ; 
		$txtconsulta .= " , "  	. $i;	 		     	
		$txtconsulta .= " , '"  	. $object->getProperty('R_T_COMP'). "'";	 		 
		$txtconsulta .= " , " 	. $object->getProperty('R_TALONARIO') . " ) "; 			
		
		$Std::Config::debugging_digikol->ShowOnDebug('insert descripcion de renglones: ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
			
		if ( $result )
			{ return $result;}
		
		
		### Insert la tabla de liquidaciones
		
		$txtconsulta = "INSERT INTO isa_liquidaciones ( ";
		$txtconsulta .= "   id_preliquidacion, ";
		$txtconsulta .= "   parada, ";
		$txtconsulta .= "   item, ";
		$txtconsulta .= "   desc_item_liq, ";
		$txtconsulta .= "   id_sucursal_item_liq, ";
		$txtconsulta .= "   monto, ";
		$txtconsulta .= "   linea_liq, ";
		$txtconsulta .= "   nro_pedido, ";
		$txtconsulta .= "   n_renglon ";
		$txtconsulta .= ") VALUES ( ";
		$txtconsulta .= "    " . $id_preliquidacion								. " ,";
		$txtconsulta .= "    " . $parada_preliq									. " ,";
		$txtconsulta .= "    " . $object->getLineProperty('L_ID_ITEM', $i)		. " ,";
		$txtconsulta .= "   '" . $object->getLineProperty('L_R_DESC', $i)		. "' ,";
		$txtconsulta .= "   '" . $object->getLineProperty('L_ID_SUCURSAL_ITEM', $i)	. "' ,";
		$txtconsulta .= "    " . $object->getLineProperty('L_PRECIO', $i)		. " ,";
		$txtconsulta .= "    " . $i-1											. " ,";
		$txtconsulta .= "   ' " . $object->getProperty('NRO_PEDIDO') 			. "',"; # nro_pedido
		$txtconsulta .= "    " . $i; 											# nro_renglon.
		$txtconsulta .= " ) ";

		# my $txtupdate = "";
		# $txtupdate  = " UPDATE isa_liquidaciones ";
		# $txtupdate .= " SET nro_pedido = ' " . $object->getProperty('NRO_PEDIDO'). "'";
		# $txtupdate .= "   , n_renglon = " .  $nro_renglon;
		# $txtupdate .= " WHERE id_preliquidacion = " . $arregloitems->[$i]{'id_preliquidacion'};
		# $txtupdate .= " AND parada = " . $arregloitems->[$i]{'parada'};
		# $txtupdate .= " AND item = '" . $arregloitems->[$i]{'item'} . "'";
		# $txtupdate .= " AND id_sucursal_item_liq = '" . $arregloitems->[$i]{'id_sucursal_item_liq'} . "'";
		
		$Std::Config::debugging_digikol->ShowOnDebug('Inserto Liquidacion: ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
		
		if ( $result )
			{ return $result;}
			
		
	} # Fin for de items liquidacion
	return ($result, $totalPed);
}


#===============================================================
# Función : 		getTablaItems
# Parámetros: 	tipo (string)  - Define si la pantalla es standard o popup
# Descripcion: 	Devuelve en código html, una tabla con todos los renglones del Pedido. Acciones: Ver operacion, Consultar facturas asociadas al renglón.
#===============================================================
sub getTablaItems() {
	my $object			= shift;
	my $tipo			= shift;	
	
	
	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $object->getProperty('id_sucursal'));
    my $listado_html	="";
	my $queryst="";
	
	$object->getPedidoApi();
	# Consulta del Pedido
	# $queryst.="SELECT r.*, d.* ";
	# $queryst	.= " FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablapedidosdet . " r " 
							# . "LEFT JOIN ". $sucursal_aux->getProperty('dblink') . $Tango::Config::tablapedidosdetDescripciones . " d  ON  ( " 
							# . " 	   r.nro_pedido 	= d.n_comp 
								 # AND   r.N_RENGLON		= d.n_renglon 
								 # AND   d.TALONARIO		= " . $object->getProperty('TALON_PED') . "
								 # AND   d.T_COMP			= 'PED' ) ";
	# $queryst	.= " WHERE ltrim(r.nro_pedido)= ltrim('" . $object->getProperty('NRO_PEDIDO') . "') ";
	# $queryst	.="  ORDER BY r.N_RENGLON ";
	# my $queryocs		= Std::Query->new($object->{'CONEXION'});
	# $queryocs->querymultiple($queryst);
	# my $arregloocs	= $queryocs->getfilas();
	# my $cantocs   	= $queryocs->getcantfilas();
	$Std::Config::debugging_digikol->ShowOnDebug('cant de renglones: ' . $object->getMaxLine() . " --- "  . '<br>');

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

	#==== Header de la Columna Total Proformado
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_precio_proformado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Proformado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Total Proformado
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_precio_diferencia');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Diferencia');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	# Detalle		
	my $importe_pedido 			= 0;
	my $tot_importe_proformado 	= 0;
	
	##my $query      = Std::Query->new( $object->{'CONEXION'} );
    # for (my $x_ocs=0; $x_ocs<$cantocs; $x_ocs++)
	 # {

        # $listado_html .= "<tr>\n";
		# my $content="";
		# my $txt_botonera=""; # Para armar el campo acciones

		# $importe_pedido = $arregloocs->[$x_ocs]{'PRECIO'};
		# #==== Acumulo Totalizadores
		# $tot_importe_pedido += $importe_pedido;
					
		# #==== Detalle de la Columna NRO RENGLON
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','nro_' . $x_ocs);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
		# $tag->setproperty('content',$arregloocs->[$x_ocs]{'N_RENGLON'});
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		
		
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','nro_' . $x_ocs);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		# $tag->setproperty('content',$arregloocs->[$x_ocs]{'DESC'} . $arregloocs->[$x_ocs]{'DESC_ADIC'});
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

	
		# #==== Detalle de la Columna Importe
		# my $content="";
		# my $numero = Std::Numero->new($importe_pedido);
		# $content=$numero->FormatoNumero('MONEDA');

		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','importe' . $x_ocs);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		# $tag->setproperty('content',$content);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();
		
		# my $articuloaux = Ope::Articulo->new( $object->{'CONEXION'});
		# $articuloaux->getDatosArticuloFromTango($object->getProperty('id_sucursal'), $arregloocs->[$x_ocs]{'COD_ARTICU'});
		# if ( !$articuloaux->getProperty('id_item'))
			# { return "Se debe dar de alta el item en la base de items de ISA. <br>";}
		# my $operacionaux = Ope::Operacion->new($object->{'CONEXION'});
		# $operacionaux->getIdfromNroExterno($object->getProperty('OPERACION'));
		# my $preliq_obj = Tango::Preliquidacion->new( $object->{'CONEXION'}, $object->getIdPreliquidacion());
		# $Std::Config::debugging_digikol->ShowOnDebug('ID_PRELIQUIDACION EN PEDIDO: ' . $preliq_obj->getProperty('id_preliquidacion') . " --- "  . '<br>');
		# $Std::Config::debugging_digikol->ShowOnDebug('PARADA_PRELIQ: ' . $preliq_obj->getProperty('parada_preliq') . " --- "  . '<br>');
		# my $importe_proformado_item = $operacionaux->GetMontoProformadoxItem( $preliq_obj->getProperty('id_sucursal'),
															# $articuloaux->getProperty('id_item'), 
															# $preliq_obj->getProperty('parada_preliq'));
		
		# #==== Detalle de la Columna Importe Proformado
		# $tot_importe_proformado = $tot_importe_proformado + $importe_proformado_item;
		# my $content="";
		# my $numero = Std::Numero->new($importe_proformado_item);
		# $content=$numero->FormatoNumero('MONEDA');

		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','importe_proformado' . $x_ocs);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		# $tag->setproperty('content',$content);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		# #==== Detalle de la Columna diferencia ( Importe real - Proformado)
		# my $dif_importes = $importe_pedido - $importe_proformado_item;
		# my $content="";
		# my $numero = Std::Numero->new($dif_importes);
		# $content=$numero->FormatoNumero('MONEDA');

		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','diferencia' . $x_ocs);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		# $tag->setproperty('content',$content);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

	   # $listado_html .= "</tr>\n";
	 # }
	 
	 for (my $x_ocs=1; $x_ocs<=$object->getMaxLine(); $x_ocs++)
	 {

        $listado_html .= "<tr>\n";
		my $content="";
		my $txt_botonera=""; # Para armar el campo acciones
		
		$Std::Config::debugging_digikol->ShowOnDebug('PRECIO EN tablaItems : ' . $object->getLineProperty('L_PRECIO', $x_ocs) . ' <br>');

		$importe_pedido = $object->getLineProperty('L_PRECIO', $x_ocs) ;
		#==== Acumulo Totalizadores
		$tot_importe_pedido += $importe_pedido;
					
		#==== Detalle de la Columna NRO RENGLON
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_' . $x_ocs);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
		$tag->setproperty('content',$object->getLineProperty('L_RENGLON', $x_ocs));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_' . $x_ocs);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$object->getLineProperty('L_R_DESC', $x_ocs));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	
		#==== Detalle de la Columna Importe
		my $content="";
		$Std::Config::debugging_digikol->ShowOnDebug('IMPORTE tablaItems : (' . $x_ocs . ') --> ' . $importe_pedido . ' <br>');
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
		
		$Std::Config::debugging_digikol->ShowOnDebug('SUCURSAL PEDIDO: ' . $object->getProperty('id_sucursal') . " --- "  . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('ID_ITEM: ' . $object->getLineProperty('L_ID_ITEM', $x_ocs) . " --- "  . '<br>');
		my $articuloaux = Ope::Articulo->new( $object->{'CONEXION'}, $object->getProperty('id_sucursal'), $object->getLineProperty('L_ID_ITEM', $x_ocs));
		####$articuloaux->getDatosArticuloFromTango($object->getProperty('id_sucursal'), $arregloocs->[$x_ocs]{'COD_ARTICU'});
		if ( !$articuloaux->getProperty('id_item'))
			{ return "Se debe dar de alta el item en la base de items de ISA. <br>";}
		my $operacionaux = Ope::Operacion->new($object->{'CONEXION'});
		$operacionaux->getIdfromNroExterno($object->getProperty('OPERACION'));
		my $preliq_obj = Tango::Preliquidacion->new( $object->{'CONEXION'}, $object->getIdPreliquidacion());
		$Std::Config::debugging_digikol->ShowOnDebug('ID_PRELIQUIDACION EN PEDIDO: ' . $preliq_obj->getProperty('id_preliquidacion') . " --- "  . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('PARADA_PRELIQ: ' . $preliq_obj->getProperty('parada_preliq') . " --- "  . '<br>');
		my $importe_proformado_item = $operacionaux->GetMontoProformadoxItem( $preliq_obj->getProperty('id_sucursal'),
															$articuloaux->getProperty('id_item'), 
															$preliq_obj->getProperty('parada_preliq'));
		
		#==== Detalle de la Columna Importe Proformado
		$tot_importe_proformado = $tot_importe_proformado + $importe_proformado_item;
		my $content="";
		my $numero = Std::Numero->new($importe_proformado_item);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe_proformado' . $x_ocs);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna diferencia ( Importe real - Proformado)
		my $dif_importes = $importe_pedido - $importe_proformado_item;
		my $content="";
		my $numero = Std::Numero->new($dif_importes);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','diferencia' . $x_ocs);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
	 }

	#Pie de tabla 
   #==== Verifico si no hay recibo
   if ( $object->getMaxLine() == 0)
   	{
		#==== OPeración sin recibos
	   $listado_html .= "<tr>\n";

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','no_hay_items');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Este pedido de venta no tiene líneas.');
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

		#==== Pie de la Columna Importe Proformado
		my $content="";
		my $numero = Std::Numero->new($tot_importe_proformado);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tot_importe_proformado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Diferencia
		my $diferencia_total = $tot_importe_pedido - $tot_importe_proformado;
		my $content="";
		my $numero = Std::Numero->new($diferencia_total);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tot_importe_diferencia');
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

# sub getPedidoItems() {
	# my $object			= shift;
	# my $tipo			= shift;	
	
    # my $listado_html	="";
	# my $queryst="";
	#Consulta del Pedido
	# $queryst.="SELECT r.* , d.* ";
	# $queryst	.= " FROM " . $Tango::Config::tablapedidosdet . " r , " . $Tango::Config::tablapedidosdetDescripciones . " d " ;
	# $queryst	.= " WHERE ltrim(r.nro_pedido)= ltrim('" . $object->getProperty('NRO_PEDIDO') . "') ";
	# $queryst	.= " AND   r.nro_pedido 	= d.n_comp ";
	# $queryst	.= " AND   r.N_RENGLON		= d.n_renglon ";
	# $queryst.="  ORDER BY r.N_RENGLON ";

	# $Std::Config::debugging_digikol->ShowOnDebug('Renglones del pedido: ' . $queryst . " --- "  . '<br>');

	# my $queryocs		= Std::Query->new($object->{'CONEXION'});
	# $queryocs->querymultiple($queryst);
	# my $arregloocs	= $queryocs->getfilas();
	# my $cantocs   	= $queryocs->getcantfilas();
	
	# return ($arregloocs, $cantocs);
# }	
	
#===============================================================
# Función : 		getTablaFacturas
# Parámetros: 	tipo (string)  - Define si la pantalla es standard o popup
# Descripcion: 	Devuelve en código html, una tabla con todas las facturas asociadas. 
#===============================================================
sub getTablaFacturas() {
	my $object			= shift;
	my $tipo			= shift;	
	
    my $listado_html	="";
	(my $arregloocs, my $cantocs )   	= $object->GetFactAsociadasPED();

    my $tot_importe_pedido	= 0;
	my $tot_cant_pedida 	= 0;
	my $tot_cant_pendiente	= 0;

    my $listado_html	="";

    $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width =  \"95%\">\n";

	#==== Header de la columna comprobante
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_renglon');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Comprobante');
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
	
	# Detalle		
	my $importe_pedido = "";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
    for (my $x_ocs=0; $x_ocs<$cantocs; $x_ocs++)
	 {

        $listado_html .= "<tr>\n";
		my $content="";
		my $txt_botonera=""; # Para armar el campo acciones

		$importe_pedido = $arregloocs->[$x_ocs]{'UNIDADES'};
		#==== Acumulo Totalizadores
		$tot_importe_pedido += $importe_pedido;
	
		##my $file = 'C:/ProgramData/Axoft/029620-002/Comunes/ISA/FCElectronica/COMP/13744/FACE000500005548/FACE000500005548.pdf';
		##my $upload_file = '../../tmp/FACE000500005548.pdf';

		##copy($file, $upload_file);
		
		#==== Detalle de la Columna comprobante
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','comprob_' . $x_ocs);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
		$tag->setproperty('content',$arregloocs->[$x_ocs]{'T_COMP'} . '.' . $arregloocs->[$x_ocs]{'N_COMP'});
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
		$tag->setproperty('content','Este pedido de venta no tiene líneas.');
		my $atributos=undef;
		$atributos->{'colspan'}='7';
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

		
	   $listado_html .= "</tr>\n";
	 }

   $listado_html .= "</table>\n";

   return $listado_html;
}

sub getBotonera 
{
	my $object 	= shift;
	my $tipo 	= shift;

	my $txt_botonera="";
	
	### Seteo imagen para el boton Imprimir Proforma
	my $tagimgimprimir	= Std::HTMLObject->new();
	$tagimgimprimir->setproperty('tipo','img');
	$tagimgimprimir->setproperty('name','img_imprimirproforma');
	$tagimgimprimir->setproperty('alt','Imprimir la proforma de esta Operación');

	my $atributos=undef;
	if ($tipo eq "GRANDE")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';
			
			$tagimgimprimir->setproperty('src',$Std::Theme::botonimprimirgde);
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgimprimir->setproperty('src',$Std::Theme::botonimprimirproforma);			
		}
	$tagimgimprimir->setproperty('atributos',$atributos);
	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	# Armo celda de Impresión 
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkprint');
	$linktag->setproperty('href', $Ope::Config::cgiliscomprobantes . "?action=imprimir&tipocomp=PED" . 
										"&id_sucursal=" . $object->getProperty('id_sucursal') . 
										"&tipo=popup&nro=" . $object->getProperty('NRO_PEDIDO'));
	$linktag->setproperty('content',$tagimgimprimir->gethtml());
	my $atributos=undef;
	$atributos->{'target'}='_self';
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
sub ImprimoVouchers 
{
	
	my $object			= shift;
	my @nro_renglon 	= @_;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Cant Renglones antes del for:  ' . @nro_renglon . ' <br>'); 
	## Obtengo fecha fechas de entrada y partida
	my @fechas = split('/', $object->getProperty('FECHAS'));
	## Tomo la fecha de partida ( fecha[1])
	$fechas[1] =~ s/^\s+//;	
	my $fecha_partida = Std::Fecha->new($fechas[1]);
	my $fecha_voucher = Std::Fecha->new();
	# Defino archivo pdf a completar......
	my $directorio = $Std::Config::DirImpresiones;
    my $archivo    = $directorio . "/vouchers_" . $object->getProperty('NRO_PEDIDO') . "_" . $$ . ".pdf";
    my $pdf = PDF::API2->new(-file => $archivo);
	
	##my $logo= $Std::Theme::isalogo;
	my $logo = "";
	
	if (($object->getProperty('id_sucursal') eq 1) || ($object->getProperty('id_sucursal') eq 6))
		{
			$logo= $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logo_isa_1020x1020.gif';
	} elsif ($object->getProperty('id_sucursal') eq 2) {
		$logo= $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logoUK.gif';
	} elsif ($object->getProperty('id_sucursal') eq 3) {
		$logo= $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logoUY.gif';
	} elsif ($object->getProperty('id_sucursal') eq 4) {
		$logo= $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logoCH.gif';
	} elsif ($object->getProperty('id_sucursal') eq 7 || $object->getProperty('id_sucursal') eq 8 || $object->getProperty('id_sucursal') eq 10){
		$logo= $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logoNAV.gif';
	
	} else {
		$logo= $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logo.gif';
	}
    $Std::Config::debugging_digikol->ShowOnDebug('LOGO:  ' . $logo . ' <br>');     
	my $formato_base = "%mon %d, %Y";
	
	$object->getPedidoApi();
	$Std::Config::debugging_digikol->ShowOnDebug('Cotizacion :  ' . $object->getProperty('COTIZ') . ' <br>');
	## Busco ID DE PUERTO PARA BUSCAR DETALLES VOUCHER. 
	$object->setIdPuerto();
    for (my $x_itemsvouch=0; $x_itemsvouch<@nro_renglon; $x_itemsvouch++)
	{ 	
		$Std::Config::debugging_digikol->ShowOnDebug('Cant Renglones:  ' . @nro_renglon . ' <br>'); 
		$Std::Config::debugging_digikol->ShowOnDebug('Renglones:  ' . $nro_renglon[$x_itemsvouch] . ' <br>'); 
		##my $registro_renglon = $object->GetDatosLineaPED($nro_renglon[$x_itemsvouch]);
		my $registro_renglon = $nro_renglon[$x_itemsvouch];
		##generar_pagina_pdf( $object, $registro_renglon, $pdf, $logo, $fecha_partida, $fecha_voucher, $object->getProperty('id_sucursal'));
		generar_pagina_pdf( $object, $registro_renglon, $pdf, $logo, $fecha_partida, $fecha_voucher, $object->getProperty('id_sucursal'));
	} 	
	
	$pdf->saveas();

	return $archivo;
	
	

}	
	
sub generar_pagina_pdf() {
    my $object 				= shift;
	my $registro_renglon	= shift;
	my $pdf					= shift;
	my $logo				= shift;
	my $fecha_partida		= shift;
	my $fecha_voucher		= shift;
	my $id_sucursal 		= shift;
	
	# Definiciones de la página 
    my $page = $pdf->page();
    $pdf->mediabox('A4');
	## FONT
	my $fnt = $pdf->corefont('Arial-Bold');
	my $fntNro = $pdf->corefont('Arial');

	##  Se agrega el numero de renglon en el margen superior derecho a pedido de Nina LFS
	# if ( $id_sucursal ne '7' and  $id_sucursal ne '8')
	# {
		# my $gfx = $page->gfx;
		# $gfx->textlabel(510,790 ,$fntNro,20 , $registro_renglon->{'N_RENGLON'});
	# }
	## LOGO
	my $photo = $page->gfx;
    ##die("No pudo abrir el archivo: $!") unless -e $logo;
    my $photo_file = $pdf->image_gif($logo);
	
	
	if ($id_sucursal eq '1'){
		$photo->image( $photo_file, 85 / mm, 250 / mm, 50 / mm, 50 / mm );	
	}else{
		$photo->image( $photo_file, 85 / mm, 250 / mm, 50 / mm, 24 / mm );	
	}
	##  PUERTO
	my $gfx = $page->gfx;
    $gfx->textlabel(80,660 ,$fnt,16 , $object->getProperty('PUERTO'));
	my $gfx = $page->gfx;
    ##$gfx->textlabel(450,660 ,$fnt,12 , $fecha_voucher->getnombredelmes('RESUMEN') . ' ' . $fecha_voucher->getDia . ', ' . $fecha_voucher->getAnio);
	

	### LINEA QUE ABRE ENCABEZADO DEL BUQUE
	my $v_line = $page->gfx;
	$v_line->strokecolor('black');
	$v_line->move(80, 610 );
	$v_line->line( 520, 610 );
	$v_line->stroke;

	my $cotiz = $object->getProperty('COTIZ');
	$cotiz = sprintf("%.3f", $cotiz);
	$cotiz =~ s/\.?0+$//;
	my $gfx = $page->gfx;
    $gfx->textlabel(80,585 ,$fnt,24 ,'VESSEL: ' . $object->getProperty('BUQUE'));
	my $gfx = $page->gfx;
    $gfx->textlabel(80,565 ,$fnt,16 ,'SAILED: ' . $fecha_partida->getnombredelmes('RESUMEN') . ' ' . $fecha_partida->getDia . ', ' . $fecha_partida->getAnio );
	my $gfx = $page->gfx;
	$gfx->textlabel(80,545 ,$fnt,16 ,'RATE OF EXCHANGE: ' . $cotiz);
	
	
	my $v_line = $page->gfx;
	$v_line->strokecolor('black');
	$v_line->move(80, 540 );
	$v_line->line( 520, 540 );

	$v_line->stroke;
	### FIN LINEA  ENCABEZADO DEL BUQUE

	## DETALLE DEL ITEM. SE CORTA PARA MEJORAR LA VISUALIZACION	
	my $x_cord = 460;
	my $max_line = 35;
	###my @d_item = split(' ', $registro_renglon->{'DESC'} . $registro_renglon->{'DESC_ADIC'}); 
	my @d_item = split(' ', $object->getLineProperty('L_R_DESC', $registro_renglon)); 
	my $largo_linea = 0;
	my $largo_aux	 = 0;
	my $texto_item	= "";
	foreach my $val (@d_item) {
		
		$largo_aux = $largo_linea + length($val);
		$Std::Config::debugging_digikol->ShowOnDebug('largo_aux : ' . $largo_aux .  'max_line: ' . $max_line . "<br>");
		# $Std::Config::debugging_digikol->ShowOnDebug('DESCRIPCION ITEM------> : ' . $registro_renglon->{'DESC'} . $registro_renglon->{'DESC_ADIC'} . "<br>");

		if ( $largo_aux > $max_line ) 
		{ 
			$Std::Config::debugging_digikol->ShowOnDebug('Armo otra linea: ' . $texto_item . ' largo_linea: ' . $largo_linea . " <br>");
			
			my $gfx = $page->gfx;
			$gfx->textlabel(80,$x_cord ,$fnt, 18 , $texto_item);
			$x_cord = $x_cord - 17;
			$largo_linea = 0;
			$texto_item = $val . " ";
			##$texto_item = "";
		}else{
			if ( !$largo_linea)
				{$texto_item  .= $val ;}
			else	
				{$texto_item  .= " " . $val ;}
			$largo_linea = $largo_linea + length($val) + 1;	
		}		
    }
	
	if ( $texto_item ne "" ) 
	{
			my $gfx = $page->gfx;
			$gfx->textlabel(80,$x_cord, $fnt, 18 , $texto_item);
	}
	$Std::Config::debugging_digikol->ShowOnDebug('X_CORD : ' . $x_cord .  "<br>");	
	$x_cord = $x_cord - 100;
	## MONTO DEL ITEM
	my $numero = Number::Format->new(	-thousands_sep   => ',',
										-decimal_point   => '.',
										-int_curr_symbol => 'USD');
	###my $monto	= $numero->format_number($registro_renglon->{'PRECIO'});
	my $monto	= $numero->format_number($object->getLineProperty('L_PRECIO', $registro_renglon));
	my $gfx = $page->gfx;
    ##$gfx->textlabel(250,340 ,$fnt, 22 ,'USD ' . $monto);
	$gfx->textlabel(250,$x_cord ,$fnt, 22 ,'USD ' . $monto);
	

	##  Se agrega el detalle del voucher a pedido de Nina LFS
	## Se agrega con el pdf::textblock para que quede mejor y se pueda justificar
	
	
	$x_cord = $x_cord - 50;
 	##my $detalle_voucher = $object->getDetalleVoucher($registro_renglon->{'id_item'}, $registro_renglon->{'id_puerto'} ); 
	my $detalle_voucher = $object->getDetalleVoucher($object->getLineProperty('L_ID_ITEM', $registro_renglon), $object->getProperty('id_puerto') ); 
		$Std::Config::debugging_digikol->ShowOnDebug('detalle voucher-----> : ' . $detalle_voucher . "<br>");

	my $tb  = PDF::TextBlock->new({
		pdf       => $pdf,
		page => $page,
		fonts     => {
			b => PDF::TextBlock::Font->new({
				pdf  => $pdf,
				font => $fntNro ,
			}),
		},
	});
	$tb->text($detalle_voucher);
	$tb->y($x_cord);
	$tb->x(80);
	$tb->w(440);
	$tb->apply;
	
	# PIE DE PAGINA
	my $txt = $page->text; 
	$txt->font($fnt, 8); 
	$txt->translate(170, 100);
	###$txt->translate(200, 200);	
	$txt->lead(20); 
	
	
	my $pie_pagina1= "Av. del Libertador 602 - 9th Floor - C1001ABT - Buenos Aires - Argentina" ;
	if ($object->getProperty('id_sucursal') eq 2){
		$pie_pagina1= "Unit 10, Universal House. 88-94 Wentworth Street, E1 7SA, UK" ;
	} elsif  ($object->getProperty('id_sucursal') eq 3){
		$pie_pagina1= "Rincon 610 Of. 410 - CP 11000 - Montevideo - Uruguay" ;
	}elsif  ($object->getProperty('id_sucursal') eq 4){
		$pie_pagina1= "Chemin des Chalets 7 - CP 1279 - Chavannes de Bogis -  Switzerland" ;
	}elsif  ($object->getProperty('id_sucursal') eq 6){
		$pie_pagina1= "25 de mayo 713 - 8th floor. Of. 805-806 - CP 11000 - Montevideo - Uruguay" ;
	}elsif($object->getProperty('id_sucursal') eq 10){
		$pie_pagina1= "" ;
	}
	
	$txt->text($pie_pagina1 , -align => 'center'); 
	
	my $txt = $page->text; 
	$txt->font($fnt, 8); 
	##$txt->translate(160, 190);
	$txt->translate(140, 90);	
	$txt->lead(20); 
	my $pie_pagina2= "Phone (+54 11) 4819-4100 - Fax (+54 11) 4819-4101 - disbursements\@isa-agents.com.ar";
	if ($object->getProperty('id_sucursal') eq 2)
	{
		$pie_pagina2= "                   Phone (+44) 7440782738  -  accounting\@isa-corporate.com ";
	} elsif ($object->getProperty('id_sucursal') eq 3){
		$pie_pagina2= "Phone (+598) 9341-5324 - Fax (+598) 9341-5324 - account\@southatlantic-agents.com " ;
	}elsif ($object->getProperty('id_sucursal') eq 4){
		$pie_pagina2= "Phone (+41) 22 510 0551  - Fax (+41) 22 776 0961  - corporate\@isa-suisse.com" ;
	}elsif  ($object->getProperty('id_sucursal') eq 6){
		$pie_pagina2= "                   		        Phone (+598) 2902 3265 -  disbursements\@isa-agents.com.ar" ;
	}elsif	(($object->getProperty('id_sucursal') eq 7)  || ($object->getProperty('id_sucursal') eq 8) || ($object->getProperty('id_sucursal') eq 10)){
		$txt->translate(190, 90); 
		$pie_pagina2 ="Phone (+54 11) 4819-4154 - da\@navijetagents.com.ar  "
	}
	
	$txt->text($pie_pagina2, -align => 'center'); 

}

#--------------------------------------------------------------------------------------------------------------------
# Function: getIdPreliquidacion
# Parámetros: 
#		Object: 	Objeto Pedido
#
# Descripción: Devuelve el id de preliquidacion de ese pedido.
# Creada por MMQ.
#--------------------------------------------------------------------------------------------------------------------
sub getIdPreliquidacion() {
	my $object			= shift;
		
	my $query      	= Std::Query->new( $object->{'CONEXION'} );
	my $queryst     = "  SELECT  distinct id_preliquidacion ";
	$queryst  		.= " FROM   isa_liquidaciones il";
	$queryst  		.= " WHERE  il.nro_pedido		= '" . $object->getProperty('NRO_PEDIDO') . "' ";  
	
	my $query_rec 	= $query->queryrecord($queryst);
	my $id_preliquidacion  = $query_rec->{'id_preliquidacion'} ; 
	$Std::Config::debugging_digikol->ShowOnDebug('id_preliquidacion ???? : ' . $id_preliquidacion  . ' <br>');	
	return $id_preliquidacion;
}

sub getDetalleVoucher() {
	my $object			= shift;
	my $id_item			= shift;
	my $id_puerto		= shift;
	
	my $detalle_voucher;
	my $query      	= Std::Query->new( $object->{'CONEXION'} );
	my $queryst     =  " SELECT  detalle_voucher ";
	$queryst  		.= " FROM   isa_vouchers_items_puertos ";
	$queryst  		.= " WHERE  id_sucursal		= '".$object->getProperty('id_sucursal').
						"' AND id_item = '".$id_item."'  AND id_puerto = '".$id_puerto."' ";  
	
	my $query_rec 	= $query->queryrecord($queryst);
	$detalle_voucher  = $query_rec->{'detalle_voucher'} ; 
	
	$Std::Config::debugging_digikol->ShowOnDebug('detalle voucher  con puerto ???? : ' . $detalle_voucher  . ' <br>');	

	$Std::Config::debugging_digikol->ShowOnDebug('detalle voucher query con puerto ???? : ' . $queryst  . ' <br>');	
	
	if (!$detalle_voucher){
		my $queryst     =  " SELECT  detalle_voucher ";
		$queryst  		.= " FROM   isa_vouchers_items_puertos ";
		$queryst  		.= " WHERE  id_sucursal		= '".$object->getProperty('id_sucursal').
				"' AND id_item = '".$id_item."'  AND id_puerto = '0' ";  
		
		$Std::Config::debugging_digikol->ShowOnDebug('detalle voucher query sin puerto ???? : ' . $queryst  . ' <br>');	

		my $query_rec 	= $query->queryrecord($queryst);
		
		$detalle_voucher  = $query_rec->{'detalle_voucher'} ; 
		
		$Std::Config::debugging_digikol->ShowOnDebug('detalle voucher  sin puerto ???? : ' . $detalle_voucher  . ' <br>');	


	}
	

	return $detalle_voucher;
}


sub getTotalPedido() {
	my $object			= shift;
	
	my $query      	= Std::Query->new( $object->{'CONEXION'} );

	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $object->getProperty('id_sucursal'));
   	my $queryst="";
	
	# Consulta del Pedido
	$queryst.="SELECT sum(precio) as total";
	$queryst	.= " FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablapedidosdet . " r  " ;
	$queryst	.= " WHERE ltrim(r.nro_pedido)= ltrim('" . $object->getProperty('NRO_PEDIDO') . "') ";
	
	my $query_rec 	= $query->queryrecord($queryst);
	
	my $total  = $query_rec->{'total'} ; 
	
	return $total;

	
}

sub getPedLiqbyFac() {
	my $object		= shift;
	my $id_sucursal = shift;
	my $n_comp		= shift;
	my $cod_client  = shift;
	
	my $query      	= Std::Query->new( $object->{'CONEXION'} );

	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal);
   	my $queryst="";
	
	# Consulta del Pedido
	$queryst.="SELECT p.nro_pedido, l.id_preliquidacion";
	$queryst	.= " FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablapedidosfacturas . " p  " ;
	$queryst	.= " LEFT JOIN isa_liquidaciones l on p.nro_pedido = l.nro_pedido COLLATE Modern_Spanish_CI_AS " ;
	$queryst	.= " WHERE p.n_comp = '".$n_comp."' and p.cod_client = '".$cod_client."' and l.id_sucursal_item_liq = '".$id_sucursal."' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('etPedLiqbyFac???? : ' . $queryst  . ' <br>');	

	my $query_rec 	= $query->queryrecord($queryst);
	
	my $nro_pedido  = $query_rec->{'nro_pedido'} ; 
	my $id_preliquidacion  = $query_rec->{'id_preliquidacion'} ; 
	
	return ( $nro_pedido, $id_preliquidacion );


	
}


1;