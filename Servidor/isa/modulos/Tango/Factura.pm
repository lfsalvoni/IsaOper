#!/usr/bin/perl
##############################################################################
# Nombre Clase: 	Factura
# Ubicación:	Tango
# Descripción: 	Administra Facturas en Tango
#
# Version:				1.00
# Fecha de Release:		20/08/2009
# Autor:				Martha Quinteros
##############################################################################
package Tango::Factura;
use strict;

use Sys::Hostname;
use Ope::TipoCambio;
use Ope::Articulo;
use Std::Fecha;
use Std::Hora;
use Seg::Permisos;
use Ope::Config;
use Crm::Reclamo;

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

	if ( $id_sucursal	ne "" && $t_comp ne "" && $n_comp ne "" && $cod_provee ne "") {
		$object->getDatosFactura($id_sucursal, $t_comp, $n_comp, $cod_provee);
	}
	else {
		$object->inicializoFAC();
	}

	return $object;
}

sub getDatosFactura() {
	my $object			= shift;
	my $id_sucursal		= shift;
	my $t_comp			= shift;
	my $n_comp			= shift;
	my $cod_provee		= shift;
	
	
	my $fechaaux = Std::Fecha->new();
	
	
	
    
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	
	my $sucursal_aux	= Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal);
	$queryst.="SELECT c.ID_CPA04, c.COD_CLASIF, c.COD_PROVEE, c.T_COMP, c.N_COMP, c.TCOMP_IN_C, c.NCOMP_IN_C,   ";
	$queryst.= $fechaaux->getSqlServerSelect('c.FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.= $fechaaux->getSqlServerSelect('cuo.FECHA_VTO', 'FECHA_VTO') . ", ";
	$queryst.= " c.ESTADO, ";
	$queryst.=" c.MON_CTE, c.UNIDADES, c.IMPORTE_TO, c.ESTADO_AUT, c.COTIZACION ";
	$queryst.=" FROM ";
	$queryst.= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacomprobantescpa;
	$queryst.= " c , " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacuoasfacturacpa . " cuo ";
	$queryst.=" WHERE c.T_COMP	 = '" 	. $t_comp 		. "' ";
	$queryst.="   AND c.N_COMP 	 =  '" 	. $n_comp 		. "' ";
	$queryst.="   AND c.COD_PROVEE = '" 	. $cod_provee 	. "' ";
	$queryst.="   AND c.T_COMP = cuo.T_COMP AND c.N_COMP = cuo.N_COMP AND c.COD_PROVEE = cuo.COD_PROVEE " ;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Factura.pm --> getDatosFactura : ' . $queryst . " --- "  . '<br>');
	my $comprec 			= $query->queryrecord($queryst);
	
	$object->setProperty('sucursal_dblink'	, $sucursal_aux->getProperty('dblink'));
	$object->setProperty('COD_CLASIF'		, $comprec->{'COD_CLASIF'});
	$object->setProperty('id_sucursal'		, $id_sucursal );
	$object->setProperty('nombre_sucursal'	, $sucursal_aux->getProperty('nombre_sucursal') );
	$object->setProperty('COD_PROVEE'		, $comprec->{'COD_PROVEE'});
	$object->setProperty('T_COMP'			, $comprec->{'T_COMP'});
	$object->setProperty('N_COMP'			, $comprec->{'N_COMP'});
	$object->setProperty('TCOMP_IN_C'		, $comprec->{'TCOMP_IN_C'});
	$object->setProperty('NCOMP_IN_C'		, $comprec->{'NCOMP_IN_C'});
	$object->setProperty('FECHA_EMIS'		, $comprec->{'FECHA_EMIS'});
	$object->setProperty('FECHA_VTO'		, $comprec->{'FECHA_VTO'});
	$object->setProperty('MON_CTE'			, $comprec->{'MON_CTE'});
	$object->setProperty('UNIDADES'			, $comprec->{'UNIDADES'});
	$object->setProperty('IMPORTE_TO'		, $comprec->{'IMPORTE_TO'});
	$object->setProperty('ESTADO_AUT'		, $comprec->{'ESTADO_AUT'});
	$object->setProperty('COTIZACION'		, $comprec->{'COTIZACION'});
	$object->setProperty('ESTADO'			, $comprec->{'ESTADO'});
	$object->setProperty('ID_CPA04'			, $comprec->{'ID_CPA04'});
	
	
	
}	
# Se inicializa el objeto
sub inicializoFAC{
	my $object = shift;

	my $obj_fecha = Std::Fecha->new(); #Incializo Objeto fecha con Fecha de Hoy
	my $obj_hora  = Std::Hora->new();  #Incializo Objeto fecha con Hora Actual

    $Std::Config::debugging_digikol->ShowOnDebug('inicializoFAC <br>');
	my $obj_fecha_null = Std::Fecha->new('1800-01-01', '%Y-%m-%d');
	
	my $hostlocal = hostname;
	
	## Campos internos
	## Por ahora solo se crean N/Cs para Argentina. Seteo Sucursal.
	###$object->setProperty('id_sucursal',	1); 
	### CAMPOS TANGO
	$object->setProperty('ID_CPA04',	'NULL'); 		#  Identidad de la tabla de tango
	$object->setProperty('FILLER',	  		'');		#
	$object->setProperty('BARRA_FON',	  	0);			#  Está en 0 para todas las facturas de proveedores de ISA
	$object->setProperty('CAI',	  			'');		# Nro. al  pie de las facturas. No lo ingresan.
	$object->setProperty('CAT_IVA',	  		'');		# lo completo en la clase al asignar el proveedor
	$object->setProperty('CITI_OPERA',	  	'E');		# Siempre exenta
	$object->setProperty('CITI_TIPO',	  	'B');		# Siempre es "B". Bienes cambiado el 25/06/2015
	$object->setProperty('COD_GASTO',	  	'');		#  No se usa en ISA
	$object->setProperty('COD_PROVEE',	  	'');		# COMPLETAR -- lo completo en la clase al asignar el proveedor
	$object->setProperty('COD_SECTOR',	  	'');		# COMPLETAR --  lo completo con el nro_ext_operacion
	$object->setProperty('COMP_AFIP',	  	0);			# 
	$object->setProperty('COND_COMPR',	  	3);			#  Condición de compra. Pago a 15 días.
	$object->setProperty('CONTABILIZ',	  	0);		#  
	$object->setProperty('CONTFISCAL',	  	0);		#  
	$object->setProperty('COTIZACION',	  	0.0);		#  COMPLETAR -- lo completo con la cotización ingresada
	$object->setProperty('DESPACHO',	  	'');		#  
	$object->setProperty('ESTADO',	  		'PEN');		#  
	$object->setProperty('ESTADO_STK',	  	'F');		#  
	$object->setProperty('FECHA_CONT',	  	'');		#  COMPLETAR -- Fecha contable
	##$object->setProperty('FECHA_EMIS',	  	'');		#  COMPLETAR -- Fecha emision
	$object->setProperty('FECHA_VTO',	  	$obj_fecha_null->getFecha('DB'));		#  Fecha vto nula
	$object->setProperty('IMPORTE_AN',	  	0);		#   -- Importe  1 
	$object->setProperty('IMPORTE_BO',	  	0);		#   -- Importe  2 
	$object->setProperty('IMPORTE_EX',	  	0);		#  COMPLETAR -- Importe  3 . Alguno de los tres tiene valor según si el importe está gravado o no.
	$object->setProperty('IMPORTE_FL',	  	0);			#  Importe  4 . Creo es que flete no??
	$object->setProperty('IMPORTE_IN',	  	0);		#   -- Importe  5 . 
	$object->setProperty('IMPORTE_NE',	  	0);		#   -- Importe  6 . 
	$object->setProperty('IMPORTE_TO',	  	0);		#  COMPLETAR -- Importe  7 . SIEMPRE EN PESOS   Alguno de estos últimos tres tiene valor si el importe está gravado
	$object->setProperty('INC_II',	  		0);		#  ???? SI INCLUYE IMPUESTOS INTERNOS (FALSO)
	$object->setProperty('INC_IVA',	  		0);		#  ????? SI INCLUYE IVA (CREO QUE ES FALSO,TENDRIA QUE VER LA BASE DE ISA)
	$object->setProperty('LEYENDA',	  		''),		# COMPLETAR -- Se graba unos datos el numero de op y el buque
	$object->setProperty('LOTE',	  		0);		
	$object->setProperty('MON_CTE',	  		'');		# COMPLETAR -- 0/1 según si es dolares o moneda local
	$object->setProperty('N_COMP',	  		'');		# COMPLETAR -- Se carga el numero del comprobante
	$object->setProperty('N_COMP_FON',	  	'');	# No se usa.
	$object->setProperty('NCOMP_IN_C',	  	0);	# COMPLETAR -- comprobante interno. Lo obtengo del la tabla de parametros
	$object->setProperty('PORC_BONIF',	  	0);	# Bonificacion...supuestamente no lo usan pero hay cargados distintos porcentajes.
	$object->setProperty('SUBT_EXENT',	  	0);	# COMPLETAR -- ????? ES EL IMPORTE EXENTO
	$object->setProperty('SUBT_GRAVA',	  	0);	#  -- ?????ES EL IMPORTE GRAVADO
	###$object->setProperty('TIPO_ASIEN',	  	'01');	# Asiento contable para las facturas remito
	$object->setProperty('TIPO_ASIEN',	  	'');	# Como en ASTOR va sin valor queda blanqueado el campo hasta definir sucursal
	$object->setProperty('TIPO_COMPR',	  	'A');	# Aparentemente el valor es siempre A ??
	$object->setProperty('TIPO_IMPOR',	  	'');	# Aparentemente el valor es siempre A ??
	$object->setProperty('T_COMP',	  		'FAC');		# Tipo de comprobante
	$object->setProperty('T_COMP_FON',	  	'');	# No se usa
	$object->setProperty('TCOMP_IN_C',	  	'FS');	#  Tipo de comprobante interno para facturas remito
	$object->setProperty('UNIDADES',	  	'');	#  COMPLETAR -- Tipo de comprobante interno para facturas remito
	$object->setProperty('COD_IVA1',	  	'0');	#   -- Solo tiene valor aquel código de iva asociado a esta
	$object->setProperty('COD_IVA2',	  	'0');	#   -- factura según lo seleccionado de la tabla de alícuotas
	$object->setProperty('COD_IVA3',	  	'0');	#   -- 
	$object->setProperty('COD_IVA4',	  	'0');	#   -- 
	$object->setProperty('COD_IVA5',	  	'0');	#   -- 
	$object->setProperty('PORC_IVA1',	  	'0');	#  -- 
	$object->setProperty('PORC_IVA2',	  	'0');	#  -- 
	$object->setProperty('PORC_IVA3',	  	'0');	#  -- 
	$object->setProperty('PORC_IVA4',	  	'0');	#  -- 
	$object->setProperty('PORC_IVA5',	  	'0');	#  -- 
	$object->setProperty('IMP_IVA1',	  	'0');	#  -- 	
	$object->setProperty('IMP_IVA2',	  	'0');	#  -- 	
	$object->setProperty('IMP_IVA3',	  	'0');	#  -- 	
	$object->setProperty('IMP_IVA4',	  	'0');	#  -- 	
	$object->setProperty('IMP_IVA5',	  	'0');	#  -- 	
	$object->setProperty('ESTADO_AUT',	  	'');	# 	Parece no usarse
	$object->setProperty('HORA',	  	$obj_hora->getHora('%H%M%S'));  # hora real
	$object->setProperty('DIFERENCIA',	  	'N');  	# 
	$object->setProperty('EXPORTADO',	  	0);  	# 
	$object->setProperty('NRO_SUCURS',	  	0);  	# sucursal
	$object->setProperty('CCONTROL',	  	'');  	# vacio ....???
	$object->setProperty('BO_AUTORIZ',	  	0);  	# 
	$object->setProperty('DOC_ELECTR',	  	'');  	#  No se usa
	$object->setProperty('CAICAE_VTO',	$obj_fecha_null->getFecha('DB'));  	# 
	$object->setProperty('MO_NO_CRED',	  	'');  	#  ?????
	$object->setProperty('INF_IVA',	  		'S'); 	#  ?????
	$object->setProperty('CAICAE',	  		'');  	#  ?????
	$object->setProperty('CERRADO',	  		1);  	#  ?????
	$object->setProperty('LOG_USUARIO', 		'');
	$object->setProperty('RG_3685_TIPO_OPERACION_COMPRAS', 		'E');
	$object->setProperty('RG_3685_COMPROBANTE_COMPRAS', 		'');
	$object->setProperty('RG_3685_IVA_COMISION', 		0.00);
	$object->setProperty('ID_MODELO_ASIENTO_CP', 		'01');
	$object->setProperty('HORA_INGRESO', 		$obj_hora->getHora('%H%M%S'));
	$object->setProperty('USUARIO_INGRESO', 		'ISA');
	$object->setProperty('TERMINAL_INGRESO', 		 $hostlocal);
	$object->setProperty('COD_CLASIF', 		 '');	### Futuro nro de operacion en Tango.
	$object->setProperty('BO_TIPO_COMPRA', 		 '0');	### 
	$object->setProperty('BO_ES_COMBUSTIBLE', 	 '0');	### 
	$object->setProperty('CONVERSOR_CLAUSULA_DIFERENCIA_ESTADOS', 	 'N');	### 
	$object->setProperty('FECHA_VTO_T54',  $obj_fecha_null->getFecha('DB') );
		
	# INICIALIZO VALORES DEFAULT PARA LINEAS DE FACTURAS
	$object->setProperty('CANTLINES',   0 ); 
	$object->setProperty('L_CANTIDAD',   1 );
    $object->setProperty('L_COD_DEPOSI', '00' );
    ### Comentado por cambio de versión tango
    ##$object->setProperty('L_COD_PRE_CO', 'US' );
	$object->setProperty('L_ID_MEDIDA_STOCK', 4 );
	##$object->setProperty('L_UNIDAD_MEDIDA_SELECCIONADA',  'P' );
	### Por cambio de versión a 16 cambio de P a C --- Vuelve a P 21/03/2017
	$object->setProperty('L_UNIDAD_MEDIDA_SELECCIONADA',  'P' );
	##$object->setProperty('L_UMC', '10');
	$object->setProperty('L_TALONARIOC', '1');
	
	#__________________________________________________
	$object->setProperty('L_EQUIVALENC', 1 );
	$object->setProperty('L_FALTA_REM',  0 );
	$object->setProperty('L_PORCE_DCTO', 0 );
	$object->setProperty('L_TCOMP_IN_C', 'FS' );
	
	# INICIALIZO VALORES DEFAULT CUOTAS DE FACTURAS
	$object->setProperty('C_ESTADO_VTO',   'PEN' ); 
	$object->setProperty('C_Estado_Aut',   '' );
	
	# INICIALIZO VALORES DEFAULT CABECERA STOCK
	$object->setProperty('SC_ESTADO_MOV',  'F' ); 
	$object->setProperty('SC_EXPORTADO',   	0 );
	$object->setProperty('SC_FECHA_ANU',	$obj_fecha_null->getFecha('DB'));  
	$object->setProperty('SC_HORA',	'0000');  
	$object->setProperty('SC_ID_CARPETA',   '' ); 
	$object->setProperty('SC_LISTA_REM',   	0 );
	$object->setProperty('SC_LOTE',   		0 );
	$object->setProperty('SC_LOTE_ANU',   	0 );
	$object->setProperty('SC_MOTIVO_REM',   '' ); 
	$object->setProperty('SC_NRO_SUCURS',   0 ); 
	$object->setProperty('SC_NCOMP_ORIG',   '' ); 
	$object->setProperty('SC_N_REMITO',   	'' ); 
	$object->setProperty('SC_OBSERVACIO',   '' );
	$object->setProperty('SC_SUC_ORIG',   	0 ); 	
	$object->setProperty('SC_TALONARIO',   	0 ); 
	$object->setProperty('SC_T_COMP',   	'FAC' ); 
	$object->setProperty('SC_TCOMP_IN_S',   'FS' ); 
	$object->setProperty('SC_TCOMP_ORIG',   '' ); 
	$object->setProperty('SC_USUARIO',   	'ISA' ); ## Ver en ISA
	$object->setProperty('SC_EXP_STOCK',   	0 ); 
	$object->setProperty('SC_COD_TRANSP',   '' );        
	$object->setProperty('SC_HORA_COMP',   $obj_hora->getHora('%H%M%S') );  ## Ver si le ponemos los valores correctos
	$object->setProperty('SC_ID_A_RENTA',   0 ); 
	$object->setProperty('SC_DOC_ELECTR',   0 ); 
	$object->setProperty('SC_COD_CLASIF',   '' );        
	$object->setProperty('SC_AUDIT_IMP',   	'' ); 
	$object->setProperty('SC_IMP_IVA',   	0 ); 	
	$object->setProperty('SC_IMP_OTIMP',   	0 ); 	
	$object->setProperty('SC_IMPORTE_BO',   0 ); 
    $object->setProperty('SC_DIFERENCIA',   'N' ); 
	$object->setProperty('SC_SUC_DESTIN',   0 ); 
	$object->setProperty('SC_T_DOC_DTE',   	'' ); 	
	$object->setProperty('SC_LEYENDA1',   	'' ); 	
	$object->setProperty('SC_LEYENDA2',   	'' ); 	
	$object->setProperty('SC_LEYENDA3',   	'' ); 	
	$object->setProperty('SC_LEYENDA4',   	'' ); 	
	$object->setProperty('SC_LEYENDA5',   	'' ); 	
	
	# INICIALIZO VALORES DEFAULT DETALLE STOCK
	$object->setProperty('RS_CANTIDAD',     1 ); 		
	$object->setProperty('RS_CANT_DEV',     0 ); 		
	$object->setProperty('RS_CANT_OC',      1 ); 		
	$object->setProperty('RS_CANT_PEND',    0 ); 		
	$object->setProperty('RS_CANT_SCRAP',   0 ); 		
	$object->setProperty('RS_CANT_EQUI_V', 1 ); 		
	$object->setProperty('RS_COD_DEPOSI',	'00' ); 		       
	## Cambio tango saco	
	##$object->setProperty('RS_COD_PRE_CO',	'US' );
	$object->setProperty('RS_ID_MEDIDA_STOCK', 	4 ); 		
	$object->setProperty('RS_ID_MEDIDA_VENTAS', 	4 );  ### VA?????
	$object->setProperty('RS_UNIDAD_MEDIDA_SELECCIONADA',	'P' );
	#--------------------------------------------------------	
	$object->setProperty('RS_DEPOSI_DDE',	'' );
	$object->setProperty('RS_EQUIVALENC', 	1 ); 		
	$object->setProperty('RS_PLISTA_REM', 	0 ); 		
	$object->setProperty('RS_PPP_EX', 		0 ); 		
	$object->setProperty('RS_PPP_LO', 		0 ); 		
	$object->setProperty('RS_PRECIO_REM', 	0 ); 		
	$object->setProperty('RS_TIPO_MOV',	 	'E' );
	$object->setProperty('RS_T_COMP_IN_S',	'FS' );
	$object->setProperty('RS_COD_CLASIF',	'' );
	$object->setProperty('RS_CANT_FACTU', 	1 ); 		
           
	# INICIALIZO VALORES DEFAULT  relacion stock/oc	   
	$object->setProperty('SO_CANTIDAD', 	1 );
	# INICIALIZO CONTADOR DE IMPORTE PARA ASIENTO DEL DEBE
	$object->setProperty('IMPORTEDEBE'				, 0 );
	$object->setProperty('A_COD_CUENTA_PERC'		, '');
	$object->setProperty('A_IMPORTE_IB'				, 0);
	$object->setProperty('A_ID_CUENTA_PERC'			, '');
	$object->setProperty('A_COD_CUENTA_PERC2'		, '');
	$object->setProperty('A_IMPORTE_IB2'			, 0);
	$object->setProperty('A_ID_CUENTA_PERC2'		, '');
	$object->setProperty('A_COD_CUENTA_PERC3'		, '');
	$object->setProperty('A_IMPORTE_IB3'			, 0);
	$object->setProperty('A_ID_CUENTA_PERC3'		, '');
	
	$object->setProperty('A_IMPORTE_IVA_PERC'		, 0);
	$object->setProperty('A_COD_CUENTA_IVA_PERC'	, '');
	$object->setProperty('A_ID_CUENTA_IVA_PERC'	, '');
    
	# INICIALIZO VALORES PARA LA TABLA DE MOV. POR CENTRO DE COSTOS
	$object->setProperty('CC_COD_COSTO'	, '024');
	
	# INICIALIZO VALORES DEFAULT tabla impuestos
	$object->setProperty('COD_PROV'				, '' );
	$object->setProperty('COD_SII'				, '');
	
	# INICIALIZO VALORES DEFAULT PARA ASTOR
	
	 
	$object->setProperty('COMP_CP_USUARIO_CONTABILIZACION',  'ISA' ); 
	$object->setProperty('COMP_TERMINAL_CONTABILIZACION', $hostlocal );
	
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
	if ( $campo eq 'FECHA_EMIS' ) {
		# en el caso de Fecha de Emision debo derivar la fecha Contable y Validar si la fecha
		# de emision es una fecha valida para el periodo contable de tango habilitado para ingreso de facturas
		##$Std::Config::debugging_digikol->ShowOnDebug('Seteo la fecha de emision ....' . $object->{$campo} . ' <br>');
		(my $fecha_contable, my $fecha_factura) = $object->calculoFechaFactura($object->{$campo});
		$object->{'FECHA_CONT'} = $fecha_contable->getFecha('DB');
		###$Std::Config::debugging_digikol->ShowOnDebug('Seteo la fecha CONTABLE ....' . $fecha_contable->getFecha('DB'). ' <br>');
		$valor = $fecha_factura->getFecha('DB');
		$object->{$campo} = $valor;
		
	}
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
	$articulo_aux->getDatosArticuloFromTango( $object->getProperty('id_sucursal') , $cod_articu);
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

	# if ( $object->getProperty('id_sucursal') == 1 || $object->getProperty('id_sucursal') == 7 )
	# {
		# $object->setLineProperty('L_IMPORTE_EXENTO', $indice, '' );
	# }else {
		# $Std::Config::debugging_digikol->ShowOnDebug('En addLine 3 <br>');
		# $object->setLineProperty('L_IMPORTE_EXENTO', $indice, $importe);
			# $Std::Config::debugging_digikol->ShowOnDebug('En addLine 4 <br>');
	# }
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
	
	($result , $v_ncomp_in_c)	= $object->getNextIdComprobanteInternoFactura();
	
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo .....<br>');
		$query->rollbacktran(); 
		return ( 0, $result );
	}
	
	#  INSERT de la Cabecera
	$Std::Config::debugging_digikol->ShowOnDebug('Sigo...inserto cabecera ....<br>' . $v_ncomp_in_c);
	# Seteo el Campo N_COMP_IN_C  con el numero
	$object->setProperty('NCOMP_IN_C', $v_ncomp_in_c);
	#Realizo Insert Cabecera 
	$result = $object->graboCabeceraFAC();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló insert cabecera.....<br>');
		$query->rollbacktran(); 
		return ( 0, $result );
	}
	#  INSERT renglones
	$Std::Config::debugging_digikol->ShowOnDebug('Sigo...inserto renglones ....<br>' . $object->getProperty('NCOMP_IN_C'));
	$result = $object->graboRenglonFAC();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló insert renglones.....<br>');
		$query->rollbacktran(); 
		return ( 0, $result );
	}	
	#  INSERT de las LINEAS  STOCK  y RESTO DE TABLAS ...  
	my $v_ncomp_in_s 	= $object->getIdComprobanteInternoStock();
	$Std::Config::debugging_digikol->ShowOnDebug('Numero interno stock ' . $v_ncomp_in_s . ' ....<br>');
	$object->setProperty('NCOMP_IN_S', $v_ncomp_in_s );
	
	$Std::Config::debugging_digikol->ShowOnDebug('Sigo....inserto cabecera stock ....<br>');
	$result = $object->graboCabeceraStock();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló insert cabecera stock.....<br>');
		$query->rollbacktran(); 
		return ( 0, $result );
	}
	$Std::Config::debugging_digikol->ShowOnDebug('Sigo....inserto detalle stock y relacion comp/oc ....<br>');
	$result = $object->graboRenglonesStock();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló detalle stock y relacion comp/oc.....<br>');
		$query->rollbacktran(); 
		return ( 0, $result );
	}
	$Std::Config::debugging_digikol->ShowOnDebug('Sigo....modifico el renglon de la oc ....<br>');
	$result = $object->updateRenglonOC();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló modificacion del renglon de la oc .....<br>');
		$query->rollbacktran(); 
		return ( 0, $result );
	}
	$Std::Config::debugging_digikol->ShowOnDebug('Sigo....modifico CC del proveedor ....<br>');
	$result = $object->updateCCProveedor();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló modificacion CC del proveedor.....<br>');
		$query->rollbacktran(); 
		return ( 0, $result );
	}
	
	$Std::Config::debugging_digikol->ShowOnDebug('Sigo....Grabo Grabo clasificacion comprobantes SIAP ....<br>');
	$result = $object->graboClasificacionComprobantes();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló grabo impuestos.....<br>');
		$query->rollbacktran(); 
		return ( 0, $result );
	}
	
	$Std::Config::debugging_digikol->ShowOnDebug('Sigo....Grabo impuestos ....<br>');
	$result = $object->graboImpuestosOtros();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló grabo impuestos.....<br>');
		$query->rollbacktran(); 
		return ( 0, $result );
	}
	$Std::Config::debugging_digikol->ShowOnDebug('Sigo....inserto asiento contable ....<br>');
	# if ( $object->getProperty('id_sucursal') == 1 )
	# {
		# $result = $object->graboAsientosContables();
	# } else {
	$result = $object->graboAsientosContablesASTOR();
	#}
	
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló insert asientos contables.....<br>');
		$query->rollbacktran(); 
		return ( 0, $result );
	}
	$Std::Config::debugging_digikol->ShowOnDebug('Sigo....inserto log de la creacion de la factura ....<br>');
	$result = $object->graboLogFactura();
	
	###$result = "No Grabo la factura";
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló insert log factura.....<br>');
		$query->rollbacktran(); 
		return ( 0, $result );
	}
	# Si llego hasta aca es por que pudo grabar toda la informacion
	###$query->rollbacktran(); 

	$query->committran(); 

	return ($v_ncomp_in_c ,$result);	
	
}

sub graboCabeceraStock {
	my $object	= shift;
	
	
	#=======================================
	# Grabo la Cabecera de Stock - STA14
	#=======================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $result		= "";
	my $txtconsulta = "";
	
	$txtconsulta = " INSERT INTO " . $object->getProperty('sucursal_dblink') . 	$Tango::Config::tablacabmovstock;
    $txtconsulta .= "    ([FILLER] ,[COD_PRO_CL] ,[COTIZ] ,[ESTADO_MOV] ";
    $txtconsulta .= "    ,[EXPORTADO],[FECHA_ANU],[FECHA_MOV],[HORA] ";
    $txtconsulta .= "    ,[LISTA_REM],[LOTE],[LOTE_ANU] ";
    $txtconsulta .= "    ,[MON_CTE],[MOTIVO_REM],[NRO_SUCURS],[N_COMP] ";
    $txtconsulta .= "    ,[NCOMP_IN_S],[NCOMP_ORIG],[N_REMITO],[OBSERVACIO] ";
    $txtconsulta .= "    ,[SUC_ORIG],[TALONARIO],[T_COMP] ,[TCOMP_IN_S] ";
    $txtconsulta .= "    ,[TCOMP_ORIG],[USUARIO],[EXP_STOCK],[COD_TRANSP] ";
    $txtconsulta .= "    ,[HORA_COMP],[ID_A_RENTA] ,[DOC_ELECTR] ,[COD_CLASIF] ";
    $txtconsulta .= "    ,[AUDIT_IMP],[IMP_IVA] ,[IMP_OTIMP] ,[IMPORTE_BO] ";
    $txtconsulta .= "    ,[IMPORTE_TO],[DIFERENCIA],[SUC_DESTIN],[T_DOC_DTE] ";
    $txtconsulta .= "    ,[LEYENDA1],[LEYENDA2],[LEYENDA3],[LEYENDA4] ";
    $txtconsulta .= "    ,[LEYENDA5],[FECHA_INGRESO], [USUARIO_INGRESO] ";
	$txtconsulta .= "	 , [HORA_INGRESO], [TERMINAL_INGRESO]) ";
    $txtconsulta .= " VALUES  ( ";
	$txtconsulta .= "'" 	. 	$object->getProperty('FILLER') . "'";	
	$txtconsulta .= " , '" 	. 	$object->getProperty('COD_PROVEE') . "'";	
	$txtconsulta .= " , " 	. 	$object->getProperty('COTIZACION') . " ";	
    $txtconsulta .= " , '" 	. 	$object->getProperty('SC_ESTADO_MOV') . "'"; 
	$txtconsulta .= " , " 	. 	$object->getProperty('SC_EXPORTADO') . " ";
    $txtconsulta .= " , '" 	. 	$object->getProperty('SC_FECHA_ANU') . "' ";  	
	$txtconsulta .= " , convert(date, '" 	. 	$object->getProperty('FECHA_EMIS') . "') ";	   # fecha_mov
	$txtconsulta .= ", '" 	. 	$object->getProperty('SC_HORA')   . "'";	      		# ,'0000'           --- <HORA, varchar(4),>
    ##$txtconsulta .= " , '" 	. 	$object->setProperty('SC_ID_CARPETA') . "' "; 
	$txtconsulta .= " , " 	. 	$object->getProperty('SC_LISTA_REM') . " ";
	$txtconsulta .= " , " 	. 	$object->getProperty('SC_LOTE') . " ";       
    $txtconsulta .= " , " 	. 	$object->getProperty('SC_LOTE_ANU') . " ";              
    $txtconsulta .= " , " 	. 	$object->getProperty('MON_CTE') . " "; 
	$txtconsulta .= " , '" 	. 	$object->getProperty('SC_MOTIVO_REM') . "' "; 	
	$txtconsulta .= " , " 	. 	$object->getProperty('SC_NRO_SUCURS') . " ";
	$txtconsulta .= " , '" 	. 	$object->getProperty('N_COMP') . "' "; 
	$txtconsulta .= " , '" 	. 	$object->getProperty('NCOMP_IN_S') . "' "; 
    $txtconsulta .= " , '" 	. 	$object->getProperty('SC_NCOMP_ORIG') . "' "; 	
	$txtconsulta .= " , '" 	. 	$object->getProperty('SC_N_REMITO') . "' "; 	
	$txtconsulta .= " , '" 	. 	$object->getProperty('SC_OBSERVACIO') . "' "; 	
	$txtconsulta .= " , " 	. 	$object->getProperty('SC_SUC_ORIG') . " "; 
	$txtconsulta .= " , " 	. 	$object->getProperty('SC_TALONARIO') . " "; 
	$txtconsulta .= " , '" 	. 	$object->getProperty('T_COMP') . "' "; 
	$txtconsulta .= " , '" 	. 	$object->getProperty('SC_TCOMP_IN_S') . "' "; 
	$txtconsulta .= " , '" 	. 	$object->getProperty('SC_TCOMP_ORIG') . "' ";        
	$txtconsulta .= " , '" 	. 	$object->getProperty('SC_USUARIO') . "' "; 
	$txtconsulta .= " , " 	. 	$object->getProperty('SC_EXP_STOCK') . " ";
	$txtconsulta .= " , '" 	. 	$object->getProperty('SC_COD_TRANSP') . "' "; 	
    $txtconsulta .= ", '" 	. 	$object->getProperty('HORA') . "'";	            # ,'000000'           ---  <HORA_COMP, varchar(6),>
	$txtconsulta .= " , " 	. 	$object->getProperty('SC_ID_A_RENTA') . " ";
	$txtconsulta .= " , " 	. 	$object->getProperty('SC_DOC_ELECTR') . " ";
	$txtconsulta .= " , '" 	. 	$object->getProperty('SC_COD_CLASIF') . "' "; 	
	$txtconsulta .= " , '" 	. 	$object->getProperty('SC_AUDIT_IMP') . "' "; 	
	$txtconsulta .= " , " 	. 	$object->getProperty('SC_IMP_IVA') . " ";
	$txtconsulta .= " , " 	. 	$object->getProperty('SC_IMP_OTIMP') . " ";
	$txtconsulta .= " , " 	. 	$object->getProperty('SC_IMPORTE_BO') . " ";
	$txtconsulta .= ", " 	. 	$object->getProperty('IMPORTE_TO') ;			# ,2951.76                 --- <IMPORTE_TO, DECIMAL_TG,>
	$txtconsulta .= " , '" 	. 	$object->getProperty('SC_DIFERENCIA') . "' "; 	
	$txtconsulta .= " , " 	. 	$object->getProperty('SC_SUC_DESTIN') . " ";
	$txtconsulta .= " , '" 	. 	$object->getProperty('SC_T_DOC_DTE') . "' "; 	
	$txtconsulta .= " , '" 	. 	$object->getProperty('SC_LEYENDA1') . "' "; 	
	$txtconsulta .= " , '" 	. 	$object->getProperty('SC_LEYENDA2') . "' "; 	
	$txtconsulta .= " , '" 	. 	$object->getProperty('SC_LEYENDA3') . "' "; 	
	$txtconsulta .= " , '" 	. 	$object->getProperty('SC_LEYENDA4') . "' "; 	
	$txtconsulta .= " , '" 	. 	$object->getProperty('SC_LEYENDA5') . "' "; 
	$txtconsulta .= " , convert(date,getdate()) "; 
	$txtconsulta .= " , '" 	. 	$object->getProperty('SC_USUARIO') . "' ";
	$txtconsulta .= " , '" 	. 	$object->getProperty('HORA_INGRESO') . "' ";
	$txtconsulta .= " , '" 	. 	$object->getProperty('TERMINAL_INGRESO') . "' "; 
	$txtconsulta .= " ) ";    

	$Std::Config::debugging_digikol->ShowOnDebug('gen cabecera stock: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	if ( $result )
		{ return $result;}
}

sub graboRenglonesStock {

	my $object	= shift;
	
	#=======================================
	# Grabo Detalle de stock
	#=======================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $result		= "";
	my $txtconsulta = "";
    for ( my $i = 1; $i <= $object->getMaxLine(); $i++) {
	
	
		## STA20
		$txtconsulta =  " INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tabladetmovstock ;
	    $txtconsulta .= "     ([FILLER], [CANTIDAD],[CANT_DEV],[CANT_OC] ";
	    $txtconsulta .= "       ,[CANT_PEND],[CANT_SCRAP],[CAN_EQUI_V],[COD_ARTICU] ,[COD_DEPOSI]" ;
	    $txtconsulta .= "       ,[ID_MEDIDA_STOCK],[ID_MEDIDA_VENTAS],[UNIDAD_MEDIDA_SELECCIONADA] ";
		## $txtconsulta .= "		,[ID_MEDIDA_COMPRA]" ;
		$txtconsulta .= "       ,[DEPOSI_DDE],[EQUIVALENC] " ;
	    $txtconsulta .= "       ,[FECHA_MOV],[NCOMP_IN_S],[N_ORDEN_CO] ,[N_RENGL_OC] ";
	    $txtconsulta .= "       ,[N_RENGL_S],[PLISTA_REM],[PPP_EX],[PPP_LO] ";
	    $txtconsulta .= "       ,[PRECIO],[PRECIO_REM],[TIPO_MOV],[TCOMP_IN_S] " ;
	    $txtconsulta .= "		,[COD_CLASIF],[CANT_FACTU], [TALONARIO_OC]) ";
	    $txtconsulta .= " VALUES ( ";
		$txtconsulta .= "'" 	. 	$object->getProperty('FILLER') . "'";	
		$txtconsulta .= " , " 	. 	$object->getProperty('RS_CANTIDAD') . " ";					# CANTIDAD
		$txtconsulta .= " , " 	. 	$object->getProperty('RS_CANT_DEV') . " ";					# CANT_DEV
		$txtconsulta .= " , " 	. 	$object->getProperty('RS_CANT_OC') . " ";					# CANT_OC
		$txtconsulta .= " , " 	. 	$object->getProperty('RS_CANT_PEND') . " ";					# CANT_PEND
		$txtconsulta .= " , " 	. 	$object->getProperty('RS_CANT_SCRAP') . " ";				# CANT_SCRAP
		$txtconsulta .= " , " 	. 	$object->getProperty('RS_CANT_EQUI_V') . " ";				# CANT_EQUI_V
		$txtconsulta .= " , '" 	.   $object->getLineProperty('COD_ARTICU', $i) . "'";			# COD_ARTICU, varchar(15)
	    $txtconsulta .= " , '" 	. 	$object->getProperty('RS_COD_DEPOSI') . "'";
		$txtconsulta .= " , " 	. 	$object->getProperty('RS_ID_MEDIDA_STOCK') . " ";	
		$txtconsulta .= " , " 	. 	$object->getProperty('RS_ID_MEDIDA_VENTAS') . " ";	
		$txtconsulta .= " , '" 	. 	$object->getProperty('RS_UNIDAD_MEDIDA_SELECCIONADA') . "'";	
		##$txtconsulta .= " , '" 	. 	$object->getProperty('L_UMC') . "'";						# ID_MEDIDA_COMPRA			
		$txtconsulta .= " , '" 	. 	$object->getProperty('RS_DEPOSI_DDE') . "'";	  
		$txtconsulta .= " , " 	. 	$object->getProperty('RS_EQUIVALENC') . " ";				# CANT_EQUI_V
		$txtconsulta .= " , convert(date, '" 	. 	$object->getProperty('FECHA_EMIS') . "') ";	# FECHA_MOV
		$txtconsulta .= " , '" 	. 	$object->getProperty('NCOMP_IN_S') . "'";	  
		$txtconsulta .= " , '"  .   $object->getLineProperty('L_N_ORDEN_CO', $i) . "'";			# N_ORDEN_CO, varchar(13),>
		$txtconsulta .= " , "  	.   $object->getLineProperty('L_N_RENGL_OC', $i) ; 				# N_RENGL_OC, ENTERO_TG,>
	    $txtconsulta .= " , " 	. 	$i . "";	  												# N_RENGL_S, ENTERO_TG,>
		$txtconsulta .= " , " 	. 	$object->getProperty('RS_PLISTA_REM') . " ";	
		$txtconsulta .= " , " 	. 	$object->getProperty('RS_PPP_EX') . " ";	
		$txtconsulta .= " , " 	. 	$object->getProperty('RS_PPP_LO') . " ";	
		$txtconsulta .= " , "  	.   $object->getLineProperty('L_IMP_NETO_P', $i) ; 				# PRECIO, DECIMAL_TG,>
		$txtconsulta .= " , " 	. 	$object->getProperty('RS_PRECIO_REM') . " ";	
		$txtconsulta .= " , '" 	. 	$object->getProperty('RS_TIPO_MOV') . "'";	  
		$txtconsulta .= " , '" 	. 	$object->getProperty('SC_TCOMP_IN_S') . "'";	  
		$txtconsulta .= " , '" 	. 	$object->getProperty('RS_COD_CLASIF') . "'";	  	
		$txtconsulta .= " , " 	. 	$object->getProperty('RS_CANT_FACTU') . " ";	
		$txtconsulta .= " , '" 	. 	$object->getProperty('L_TALONARIOC') . "' ";	
		$txtconsulta .= " ) ";
				
		$Std::Config::debugging_digikol->ShowOnDebug('gen detalle stock: ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
		
		if ( $result )
			{ return $result;}

		#====================================================================================
		#  Sigo para grabar relacion stock / comprobante compra - CPA48
		#====================================================================================
		
		$txtconsulta =  " INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tabla_rel_CpaStock; 
		$txtconsulta .= "     ([FILLER],[CANTIDAD],[NCOMP_IN_C],[NCOMP_IN_S] ";
	    $txtconsulta .= "      ,[N_RENGL_C],[N_RENGL_S],[TCOMP_IN_C],[TCOMP_IN_S]) " ;
	    $txtconsulta .= " VALUES ( " ;
		$txtconsulta .= "'" 	. 	$object->getProperty('FILLER') . "'";	
		$txtconsulta .= ", " 	. 	$object->getProperty('SO_CANTIDAD') . " ";	
		$txtconsulta .= ", RIGHT('        ' + CONVERT(VARCHAR,CONVERT(INTEGER, "	.	$object->getProperty('NCOMP_IN_C') . ")), 8) ";  
		$txtconsulta .= ", '"	.	$object->getProperty('NCOMP_IN_S') . "'";	
	    $txtconsulta .= " , " 	. 	$i . "";	  #       , 1           -- <N_RENGL_C, ENTERO_TG,>
	    $txtconsulta .= " , " 	. 	$i . "";	  #       , 1           -- <N_RENGL_S, ENTERO_TG,>
		$txtconsulta .= ", '"	.	$object->getProperty('TCOMP_IN_C') . "'";
		$txtconsulta .= ", '"	.	$object->getProperty('SC_TCOMP_IN_S') . "'";
	    $txtconsulta .= " )	 ";
		
		# $Std::Config::debugging_digikol->ShowOnDebug('gen relacion stock/oc: ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
		
		#====================================================================================
		#  Sigo para grabar relacion  oc_factura
		#====================================================================================
		$txtconsulta =  " INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablacpa_oc_factura; 
		$txtconsulta .= "     ([CANTIDAD],[CANTIDAD_2],[TCOMP_IN_C], [NCOMP_IN_C] ";
	    $txtconsulta .= "      ,[N_RENGL_C],[TALONARIO_OC],[N_ORDEN_CO],[N_RENGL_OC]) " ;
	    $txtconsulta .= " VALUES ( " ;
		$txtconsulta .= $object->getProperty('SO_CANTIDAD') . " ";	
		$txtconsulta .= ", 0.00 ";	
		$txtconsulta .= ", '"	.	$object->getProperty('TCOMP_IN_C') . "'";
		$txtconsulta .= ", "	.	$object->getProperty('NCOMP_IN_C') . " ";  
		$txtconsulta .= ", " 	. 	$i . "";	  #       , 1           -- <N_RENGL_C, ENTERO_TG,>
		$txtconsulta .= ", " 	. 	$object->getProperty('L_TALONARIOC') . "";	  #       , 1           -- <N_RENGL_C, ENTERO_TG,>
	   	$txtconsulta .= ", '"	.	$object->getLineProperty('L_N_ORDEN_CO', $i) . "'";
		$txtconsulta .= ", '"	.	$object->getLineProperty('L_N_RENGL_OC', $i) . "'";
	    $txtconsulta .= " )	 ";
		
		$Std::Config::debugging_digikol->ShowOnDebug('gen relacion stock/oc: ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
		
		if ( $result )
			{ return $result;}
			
		#====================================================================================
		#  Sigo para grabar relacion  oc_remito_factura
		#====================================================================================
		$txtconsulta =  " INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablacpa_oc_remito_factura; 
		$txtconsulta .= "     ([CANTIDAD],[CANTIDAD_2],[TALONARIO_OC] ,[N_ORDEN_CO]
								,[N_RENGL_OC] ,[TCOMP_IN_C] ,[NCOMP_IN_C],[N_RENGL_C]
								,[TCOMP_IN_S] ,[NCOMP_IN_S] ,[N_RENGL_S]) " ;
	    $txtconsulta .= " VALUES ( " ;
		$txtconsulta .= $object->getProperty('SO_CANTIDAD') . " ";	
		$txtconsulta .= ", 0.00 ";	
		$txtconsulta .= ", " 	. 	$object->getProperty('L_TALONARIOC') . "";	
		$txtconsulta .= ", '"	.	$object->getLineProperty('L_N_ORDEN_CO', $i) . "'";
		$txtconsulta .= ", '"	.	$object->getLineProperty('L_N_RENGL_OC', $i) . "'";
		$txtconsulta .= ", '"	.	$object->getProperty('TCOMP_IN_C') . "'";
		$txtconsulta .= ", "	.	$object->getProperty('NCOMP_IN_C') . " ";  
		$txtconsulta .= ", " 	. 	$i . "";	  #       , 1           -- <N_RENGL_C, ENTERO_TG,>
		$txtconsulta .= " , '" 	. 	$object->getProperty('SC_TCOMP_IN_S') . "'";	
		$txtconsulta .= " , '" 	. 	$object->getProperty('NCOMP_IN_S') . "'";
		$txtconsulta .= ", " 	. 	$i . "";	  ##  N_RENGL_S
		$txtconsulta .= " )	 ";
		
		$Std::Config::debugging_digikol->ShowOnDebug('gen relacion stock/oc - remito - factura: ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
		
		if ( $result )
			{ return $result;}	
	}
		
}

# sub graboAsientosContables {
	# my $object	= shift;
	
	# #=======================================
	# # Grabo Detalle de stock
	# #=======================================
	# my $query       = Std::Query->new( $object->{'CONEXION'} );
	# my $result		= "";
	# my $queryst = "";

	# my $total_debe  = 0.0;
	# my $total_haber = 0.0;
	
	# ## CPA09
    # $queryst  = "SELECT cod_cuenta " ;
    # $queryst .= "  FROM " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablamodeloasientos;
    # $queryst .= " WHERE tipo_asien = '01' " ;
    # $queryst .= "   AND haber      = 'TO' " ;
   
	# my $cta_haber_rec 	= $query->queryrecord($queryst);
	# my $cta_haber 		= $cta_haber_rec->{'cod_cuenta'};
	
	# my $importe_haber = 0.0;
	# ## Cambio por tema de importe exento  - 17/10/2014
	# if ($object->getProperty('MON_CTE') eq '0')
	# {
		# $importe_haber = $object->getProperty('UNIDADES');
	
	# } else {
		# $importe_haber = $object->getProperty('IMPORTE_TO');
	# }	
		
	# # CPA31
    # my $txtconsulta  = "" ;
    # $txtconsulta  .= "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasientoscontables; 
    # $txtconsulta  .= "([FILLER],[COD_CUENTA],[COD_PROVEE],[CONCEPTO]"; 
    # $txtconsulta  .= ",[D_H],[IMPORTE],[NCOMP_IN_C],[N_RENGLON]";
    # $txtconsulta  .= ",[TCOMP_IN_C],[VAL_CUENTA],[TIPO_ASIEN])"; 
    # $txtconsulta  .= " VALUES ("; 
	# $txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
    # $txtconsulta  .= ", '"	.	$cta_haber . "'";
	# $txtconsulta  .= ", '"	.	$object->getProperty('COD_PROVEE') . "'";
    # $txtconsulta  .= ", ''";		#<CONCEPTO, varchar(30),>
    # $txtconsulta  .= ", 'H'";						# <D_H, varchar(1),>
	# $txtconsulta  .= ", "	.	$importe_haber . "";
	# $txtconsulta  .= ", "	.	$object->getProperty('NCOMP_IN_C') . "";
    # $txtconsulta  .= ", 1"	;	# N_RENGLON
	# $txtconsulta  .= ", '"	.	$object->getProperty('TCOMP_IN_C') . "'";
    # $txtconsulta  .= ", ''"	;  	#VAL_CUENTA
    # $txtconsulta  .= ", 'C'";  	#TIPO_ASIEN
    # $txtconsulta  .= " )";  	#

	# ##$total_haber  = $object->getProperty('IMPORTE_EX'); 
	# $total_haber  = $importe_haber;
	
	# $Std::Config::debugging_digikol->ShowOnDebug('gen aseintos haber: ' . $txtconsulta . " --- "  . '<br>');
	# $result = $query->ejecutatran($txtconsulta);
	# if ( $result )
		# { return $result;}

    # $txtconsulta   = "";
    # $txtconsulta  .= " SELECT fl.ncomp_in_c, art.cta_compra, sum(fl.imp_neto_p) as importe "; 
    # $txtconsulta  .= " FROM " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablarenglonesfacturacpa . " fl  "; 
    # $txtconsulta  .= "   , " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaarticulos . " art "; 
    # $txtconsulta  .= " WHERE fl.cod_articu = art.cod_articu "; 
    # $txtconsulta  .= " AND   fl.ncomp_in_c = " . $object->getProperty('NCOMP_IN_C'); 
    # $txtconsulta  .= " GROUP BY fl.ncomp_in_c, art.cta_compra "; 
	
	
	# $Std::Config::debugging_digikol->ShowOnDebug('agrupo importes: ' . $txtconsulta . " --- "  . '<br>');	
	# $query->querymultiple($txtconsulta);
	# my $arregloasientos	= $query->getfilas();		   
	# my $cantasientos	= $query->getcantfilas();
			
    # my $renglon = 2; 
	# my $art_cta_compra = "";
	
	# for (my $x_asientos=0; $x_asientos<$cantasientos; $x_asientos++)
	# {

		
		# $Std::Config::debugging_digikol->ShowOnDebug('importe ' . $arregloasientos->[$x_asientos]{'importe'} . " , "  . '<br>');		
		# $art_cta_compra = $arregloasientos->[$x_asientos]{'cta_compra'};
		# $Std::Config::debugging_digikol->ShowOnDebug('cta compra ' . $art_cta_compra . " , "  . '<br>');	

		# if ( $art_cta_compra eq $Tango::Config::cta_fees )
		# {
			# #CPA59 
			# $txtconsulta   = "";
			# $txtconsulta  .= "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablamovcentrocostos; 
			# $txtconsulta  .= "([FILLER],[COD_COSTO],[COD_PROVEE],[IMPORTE]"; 
			# $txtconsulta  .= ",[N_COMP_INT],[N_RENGLON]";
			# $txtconsulta  .= ",[T_COMP_INT])"; 
			# $txtconsulta  .= " VALUES ("; 
			# $txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
			# $txtconsulta  .= " , '"	.	$object->getProperty('CC_COD_COSTO') . "'";
			# $txtconsulta  .= " , '"	.	$object->getProperty('COD_PROVEE') . "'";
			# $txtconsulta  .= " , "	.	$arregloasientos->[$x_asientos]{'importe'} . "";
			# $txtconsulta  .= " , '"	.	$object->getProperty('NCOMP_IN_C') . "' ";
			# $txtconsulta  .= " , '" .   $renglon . "' "	;  	#VAL_CUENTA
			# $txtconsulta  .= " , '"	.	$object->getProperty('TCOMP_IN_C') . "'";
			# $txtconsulta  .= " )";  	#
			# $Std::Config::debugging_digikol->ShowOnDebug('gen centro de costos: ' . $txtconsulta . " --- "  . '<br>');
			# $result = $query->ejecutatran($txtconsulta);
			# if ( $result )
				# { return $result;}
		# }
	
	    # $txtconsulta   = "";
	    # $txtconsulta  .= "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasientoscontables; 
	    # $txtconsulta  .= "([FILLER],[COD_CUENTA],[COD_PROVEE],[CONCEPTO]"; 
	    # $txtconsulta  .= ",[D_H],[IMPORTE],[NCOMP_IN_C],[N_RENGLON]";
	    # $txtconsulta  .= ",[TCOMP_IN_C],[VAL_CUENTA],[TIPO_ASIEN])"; 
	    # $txtconsulta  .= " VALUES ("; 
		# $txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
	    # $txtconsulta  .= " , '"	.	$arregloasientos->[$x_asientos]{'cta_compra'} . "'";
		# $txtconsulta  .= " , '"	.	$object->getProperty('COD_PROVEE') . "'";
	    # $txtconsulta  .= " , ''";		#<CONCEPTO, varchar(30),>
	    # $txtconsulta  .= " , 'D'";						# <D_H, varchar(1),>
		# $txtconsulta  .= " , "	.	$arregloasientos->[$x_asientos]{'importe'} . "";
		# $txtconsulta  .= " , '"	.	$object->getProperty('NCOMP_IN_C') . "' ";
	    # $txtconsulta  .= " , '" .   $renglon . "' "	;  	#VAL_CUENTA
		# $txtconsulta  .= " , '"	.	$object->getProperty('TCOMP_IN_C') . "'";
	    # $txtconsulta  .= " , ''"	;  	#VAL_CUENTA
	    # $txtconsulta  .= " , 'C'";  	#TIPO_ASIEN
	    # $txtconsulta  .= " )";  	#
	
		# $Std::Config::debugging_digikol->ShowOnDebug('gen asientos debe: ' . $txtconsulta . " --- "  . '<br>');
		# $result = $query->ejecutatran($txtconsulta);
		# if ( $result )
			# { return $result;}
		
		# $total_debe  += $arregloasientos->[$x_asientos]{'importe'} ; 
		# $renglon++; 

	# }

	# ## Verifico la existencia de percepciones de ingresos brutos 
	# if ( $object->getProperty('A_COD_CUENTA_PERC') )
	# {
		# $txtconsulta   = "";
	    # $txtconsulta  .= "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasientoscontables; 
	    # $txtconsulta  .= "([FILLER],[COD_CUENTA],[COD_PROVEE],[CONCEPTO]"; 
	    # $txtconsulta  .= ",[D_H],[IMPORTE],[NCOMP_IN_C],[N_RENGLON]";
	    # $txtconsulta  .= ",[TCOMP_IN_C],[VAL_CUENTA],[TIPO_ASIEN])"; 
	    # $txtconsulta  .= " VALUES ("; 
		# $txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
	    # $txtconsulta  .= " , '"	.	$object->getProperty('A_COD_CUENTA_PERC') . "'";
		# $txtconsulta  .= " , '"	.	$object->getProperty('COD_PROVEE') . "'";
	    # $txtconsulta  .= " , ''";		#<CONCEPTO, varchar(30),>
	    # $txtconsulta  .= " , 'D'";						# <D_H, varchar(1),>
		# $txtconsulta  .= " , "	.	$object->getProperty('A_IMPORTE_IB') . "";
		# $txtconsulta  .= " , '"	.	$object->getProperty('NCOMP_IN_C') . "' ";
	    # $txtconsulta  .= " , '" .   $renglon . "' "	;  	#VAL_CUENTA
		# $txtconsulta  .= " , '"	.	$object->getProperty('TCOMP_IN_C') . "'";
	    # $txtconsulta  .= " , ''"	;  	#VAL_CUENTA
	    # $txtconsulta  .= " , 'C'";  	#TIPO_ASIEN
	    # $txtconsulta  .= " )";  	#
		# $Std::Config::debugging_digikol->ShowOnDebug('gen asientos debe: ' . $txtconsulta . " --- "  . '<br>');
		# $result = $query->ejecutatran($txtconsulta);
		# if ( $result )
			# { return $result;}
		# $renglon++;
		# $total_debe  += $object->getProperty('A_IMPORTE_IB'); 
	# }
	
	# ## Verifico la existencia de percepciones de ingresos brutos 
	# if ( $object->getProperty('A_COD_CUENTA_PERC2') )
	# {
		# $txtconsulta   = "";
	    # $txtconsulta  .= "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasientoscontables; 
	    # $txtconsulta  .= "([FILLER],[COD_CUENTA],[COD_PROVEE],[CONCEPTO]"; 
	    # $txtconsulta  .= ",[D_H],[IMPORTE],[NCOMP_IN_C],[N_RENGLON]";
	    # $txtconsulta  .= ",[TCOMP_IN_C],[VAL_CUENTA],[TIPO_ASIEN])"; 
	    # $txtconsulta  .= " VALUES ("; 
		# $txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
	    # $txtconsulta  .= " , '"	.	$object->getProperty('A_COD_CUENTA_PERC2') . "'";
		# $txtconsulta  .= " , '"	.	$object->getProperty('COD_PROVEE') . "'";
	    # $txtconsulta  .= " , ''";		#<CONCEPTO, varchar(30),>
	    # $txtconsulta  .= " , 'D'";						# <D_H, varchar(1),>
		# $txtconsulta  .= " , "	.	$object->getProperty('A_IMPORTE_IB2') . "";
		# $txtconsulta  .= " , '"	.	$object->getProperty('NCOMP_IN_C') . "' ";
	    # $txtconsulta  .= " , '" .   $renglon . "' "	;  	#VAL_CUENTA
		# $txtconsulta  .= " , '"	.	$object->getProperty('TCOMP_IN_C') . "'";
	    # $txtconsulta  .= " , ''"	;  	#VAL_CUENTA
	    # $txtconsulta  .= " , 'C'";  	#TIPO_ASIEN
	    # $txtconsulta  .= " )";  	#
		# $Std::Config::debugging_digikol->ShowOnDebug('gen asientos debe: ' . $txtconsulta . " --- "  . '<br>');
		# $result = $query->ejecutatran($txtconsulta);
		# if ( $result )
			# { return $result;}
		# $renglon++;
		# $total_debe  += $object->getProperty('A_IMPORTE_IB2'); 
	# }
	
	# ## Verifico la existencia de percepciones de ingresos brutos 
	# if ( $object->getProperty('A_COD_CUENTA_PERC3') )
	# {
		# $txtconsulta   = "";
	    # $txtconsulta  .= "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasientoscontables; 
	    # $txtconsulta  .= "([FILLER],[COD_CUENTA],[COD_PROVEE],[CONCEPTO]"; 
	    # $txtconsulta  .= ",[D_H],[IMPORTE],[NCOMP_IN_C],[N_RENGLON]";
	    # $txtconsulta  .= ",[TCOMP_IN_C],[VAL_CUENTA],[TIPO_ASIEN])"; 
	    # $txtconsulta  .= " VALUES ("; 
		# $txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
	    # $txtconsulta  .= " , '"	.	$object->getProperty('A_COD_CUENTA_PERC3') . "'";
		# $txtconsulta  .= " , '"	.	$object->getProperty('COD_PROVEE') . "'";
	    # $txtconsulta  .= " , ''";		#<CONCEPTO, varchar(30),>
	    # $txtconsulta  .= " , 'D'";						# <D_H, varchar(1),>
		# $txtconsulta  .= " , "	.	$object->getProperty('A_IMPORTE_IB3') . "";
		# $txtconsulta  .= " , '"	.	$object->getProperty('NCOMP_IN_C') . "' ";
	    # $txtconsulta  .= " , '" .   $renglon . "' "	;  	#VAL_CUENTA
		# $txtconsulta  .= " , '"	.	$object->getProperty('TCOMP_IN_C') . "'";
	    # $txtconsulta  .= " , ''"	;  	#VAL_CUENTA
	    # $txtconsulta  .= " , 'C'";  	#TIPO_ASIEN
	    # $txtconsulta  .= " )";  	#
		# $Std::Config::debugging_digikol->ShowOnDebug('gen asientos debe: ' . $txtconsulta . " --- "  . '<br>');
		# $result = $query->ejecutatran($txtconsulta);
		# if ( $result )
			# { return $result;}
		# $renglon++;
		# $total_debe  += $object->getProperty('A_IMPORTE_IB3'); 
	# }
	# $Std::Config::debugging_digikol->ShowOnDebug('COD_IVA PERC : ' . $object->getProperty('A_COD_CUENTA_IVA_PERC') . " --- "  . '<br>');
	# ## Verifico la existencia de percepciones de ingresos brutos 
	# if ( $object->getProperty('A_COD_CUENTA_IVA_PERC') )
	# {
	
		# $Std::Config::debugging_digikol->ShowOnDebug('ID PERCEPCION: ' . $Tango::Config::codigo_impuesto_perc_iva . " --- "  . '<br>');
		# $txtconsulta   = "";
	    # $txtconsulta  .= "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasientoscontables;
	    # $txtconsulta  .= "([FILLER],[COD_CUENTA],[COD_PROVEE],[CONCEPTO]"; 
	    # $txtconsulta  .= ",[D_H],[IMPORTE],[NCOMP_IN_C],[N_RENGLON]";
	    # $txtconsulta  .= ",[TCOMP_IN_C],[VAL_CUENTA],[TIPO_ASIEN])"; 
	    # $txtconsulta  .= " VALUES ("; 
		# $txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
	    # $txtconsulta  .= " , '"	.	$Tango::Config::codigo_impuesto_perc_iva . "'";
		# $txtconsulta  .= " , '"	.	$object->getProperty('COD_PROVEE') . "'";
	    # $txtconsulta  .= " , ''";		#<CONCEPTO, varchar(30),>
	    # $txtconsulta  .= " , 'D'";						# <D_H, varchar(1),>
		# $txtconsulta  .= " , "	.	$object->getProperty('A_IMPORTE_IVA_PERC') . "";
		# $txtconsulta  .= " , '"	.	$object->getProperty('NCOMP_IN_C') . "' ";
	    # $txtconsulta  .= " , '" .   $renglon . "' "	;  	#VAL_CUENTA
		# $txtconsulta  .= " , '"	.	$object->getProperty('TCOMP_IN_C') . "'";
	    # $txtconsulta  .= " , ''"	;  	#VAL_CUENTA
	    # $txtconsulta  .= " , 'C'";  	#TIPO_ASIEN
	    # $txtconsulta  .= " )";  	#
		
		# $Std::Config::debugging_digikol->ShowOnDebug('gen asientos debe: ' . $txtconsulta . " --- "  . '<br>');
		# $result = $query->ejecutatran($txtconsulta);
		# if ( $result )
			# { return $result;}

			# $total_debe  += $object->getProperty('A_IMPORTE_IVA_PERC'); 
		
	# }
	
	# $Std::Config::debugging_digikol->ShowOnDebug('haber : ' . $total_haber . " --- "  . '<br>');
	# $Std::Config::debugging_digikol->ShowOnDebug(' debe: ' . $total_debe . " --- "  . '<br>');
	
	# if ( ! equal($total_debe, $total_haber , 10) ) #: returns true if NUM1 and NUM2 are equal to ACCURACY number of decimal places
	# {
				# return 'El importe del Haber: ' . $total_haber 
					# . ' difiere del importe del Debe: ' . $total_debe;
	# }
	
	# return $result;
# }



sub graboAsientosContablesASTOR {
	my $object	= shift;
	
	#=======================================
	# Grabo asiento contable ASTOR
	#=======================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $result		= "";
	my $queryst 	= "";

	my $total_debe  		= 0.0;
	my $total_haber 		= 0.0;
	my $total_debe_usd 		= 0.0;
	my $total_haber_usd 	= 0.0;
	my $subtotal_usd_debe	 = 0.0;
	
	## Anterior CPA09 donde buscaba la cuenta del haber ahora voy a RENGLON_MODELO_CP
	$queryst  = "SELECT id_cuenta , desc_leyenda_renglon " ;
	$queryst .= "  FROM " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablarenglon_modelo_cp;
    $queryst .= " WHERE 1 =1 ";
	$queryst .= "   AND D_H = 'H'";
	$queryst .= "   AND ID_ASIENTO_MODELO_CP = 1 ";
       
	my $cta_haber_rec 		= $query->queryrecord($queryst);
	my $cta_haber 			= $cta_haber_rec->{'id_cuenta'};
	my $cta_haber_descrip	= $cta_haber_rec->{'desc_leyenda_renglon'};
	
	#=========================================================
	# GENERO ID DE ASIENTO CONTABLE Y GRABO SU CABECERA
	#=========================================================
	my $queryst 		= " SELECT NEXT VALUE FOR " . 
								$object->getProperty('sucursal_dblink') . 
							"SEQUENCE_ASIENTO_COMPROBANTE_CP AS id_asiento_comprobante_cp_next " ;
	my $id_asiento_comprobante_cp_rec     = $query->queryrecord($queryst);
			
	my $id_asiento_comprobante_cp = $id_asiento_comprobante_cp_rec->{'id_asiento_comprobante_cp_next'};
	if (!$id_asiento_comprobante_cp ) 
		{ return " No se pudo conseguir ID para la tabla ASIENTO_COMPROBANTE_CP ";}
		
	## Inserto la cabecera en ASIENTO_COMPROBANTE_CP
	my $txtconsulta  = "" ;
    $txtconsulta  .= "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_comp_cp; 
    $txtconsulta  .= " ( [ID_ASIENTO_COMPROBANTE_CP],[NCOMP_IN_C],[ASIENTO_ANULACION] ,[CONTABILIZADO] ";
    ##$txtconsulta  .= "  ,[USUARIO_CONTABILIZACION] ,[FECHA_CONTABILIZACION] ,[TERMINAL_CONTABILIZACION] ";
     $txtconsulta  .= " ,[TRANSFERIDO_CN]) ";
    $txtconsulta  .= " VALUES ("; 
	$txtconsulta  .= " "	.	$id_asiento_comprobante_cp . " ";
    $txtconsulta  .= ", "	.	$object->getProperty('NCOMP_IN_C') . "";
	$txtconsulta  .= ", 'N'";   	### [ASIENTO_ANULACION]
    $txtconsulta  .= ", 'N'";		###  CONTABILIZADO
	## $txtconsulta  .= ", 'S'";		###  CONTABILIZADO
    # $txtconsulta  .= ", '" 	.	$object->getProperty('COMP_CP_USUARIO_CONTABILIZACION') . "' "; ###  USUARIO_CONTABILIZACION
	# $txtconsulta  .= ", getdate() "	; ###  FECHA_CONTABILIZACION
	# $txtconsulta  .= ", '" 	.	$object->getProperty('COMP_CP_TERMINAL_CONTABILIZACION') . "' "; ###  TERMINAL_CONTABILIZACION
    $txtconsulta  .= ", 'N'";  	#TRANSFERIDO_CN
    $txtconsulta  .= " )";  	

	$Std::Config::debugging_digikol->ShowOnDebug('cabecera en ASIENTO_COMPROBANTE_CP: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	if ( $result )
		{ return $result;}
		
	#=========================================================
	# GENERO ID DE ASIENTO RENGLON HABER
	#=========================================================
	
	# $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . 
										# "SEQUENCE_ASIENTO_CP AS id_asiento_cp_next " ;
	# my $id_asiento_cp_rec     = $query->queryrecord($queryst);
			
	# my $id_asiento_haber = $id_asiento_cp_rec->{'id_asiento_cp_next'};
	# if (!$id_asiento_haber ) 
		# { return " No se pudo conseguir ID para la tabla ASIENTO_CP ";}
	
	# $Std::Config::debugging_digikol->ShowOnDebug('ID_ASIENTO_CP ( HABER ) : ' . $id_asiento_haber . " --- "  . '<br>');  
		
    # my $txtconsulta  = "" ;
    # $txtconsulta  .= "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_cp; 
    # $txtconsulta  .= "  ([ID_ASIENTO_CP] ,[ID_ASIENTO_COMPROBANTE_CP] ,[NRO_RENGLON_ASIENTO_CP] ";
    # $txtconsulta  .= "    ,[ID_CUENTA],[D_H],[IMPORTE_RENGLON_BASE_CP] ,[IMPORTE_RENGLON_ALTER_CP] ";
    # $txtconsulta  .= "    ,[DESC_LEYENDA],[EDITA_CUENTA]) ";
    # $txtconsulta  .= " VALUES ("; 
	# $txtconsulta  .= "  "	.	$id_asiento_haber . "";
    # $txtconsulta  .= ", "	.	$id_asiento_comprobante_cp . "";
	# $txtconsulta  .= ", 1";   #### NRO_RENGLON_ASIENTO_CP ;
    # $txtconsulta  .= ", '" . $cta_haber . "'";		
    # $txtconsulta  .= ", 'H'";						# <D_H, varchar(1),>
	# $txtconsulta  .= ", "	.	$object->getProperty('IMPORTE_TO') 	. "";
	# $txtconsulta  .= ", "	.	$object->getProperty('UNIDADES') 	. "";
    # $txtconsulta  .= ", '' " ;  	
    # $txtconsulta  .= ", 'S'" ;  	### EDITA_CUENTA
    # $txtconsulta  .= " )" ;  	
	# $Std::Config::debugging_digikol->ShowOnDebug('genero asiento haber: ' . $txtconsulta . " --- "  . '<br>');
	# $result = $query->ejecutatran($txtconsulta);
	# if ( $result )
		# { return $result;}
		
	# $total_haber 		= $object->getProperty('IMPORTE_TO');
	# $total_haber_usd 	= $object->getProperty('UNIDADES');
		
		
	# my $renglon = 2; 	
	# #=========================================================
	# # GENERO IDs DE ASIENTO DEL DEBE
	# #=========================================================	
	# ## Verifico la existencia de percepciones de ingresos brutos 
	# if ( $object->getProperty('A_COD_IMPUESTO_PERC') )
	# {
	
		# $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . 
										# "SEQUENCE_ASIENTO_CP AS id_asiento_cp_next " ;
		# my $id_asiento_cp_rec     = $query->queryrecord($queryst);
			
		# my $id_asiento_debe = $id_asiento_cp_rec->{'id_asiento_cp_next'};
		# if (!$id_asiento_debe ) 
			# { return " No se pudo conseguir ID para la tabla ASIENTO_CP ";}
			
			
		# #### Verifico la moneda de la factura
		# my $importe_base 		= 0.0;
		# my $a_importe_ib_usd 	= 0.0;
		# if ( $object->getProperty('MON_CTE') eq 1 )
		# {
			# $importe_base 	= $object->getProperty('A_IMPORTE_IB');
			# $a_importe_ib_usd = sprintf("%.2f", $object->getProperty('A_IMPORTE_IB') / $object->getProperty('COTIZACION'));
		# }
		# else 
		# {
			# $importe_base 		= sprintf("%.2f", $object->getProperty('A_IMPORTE_IB') * $object->getProperty('COTIZACION'));
			# $a_importe_ib_usd 	= $object->getProperty('A_IMPORTE_IB');
		# }
		
	
		# $Std::Config::debugging_digikol->ShowOnDebug('ID_ASIENTO_CP ( DEBE - ' . $renglon . ' ) : ' . $id_asiento_debe . " --- "  . '<br>');  
		# $Std::Config::debugging_digikol->ShowOnDebug('A_COD_IMPUESTO_PERC --> ' .  $object->getProperty('A_COD_IMPUESTO_PERC') . " --- "  . '<br>');  
			
		# $txtconsulta  = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_cp; 
		# $txtconsulta  .= "  ([ID_ASIENTO_CP] ,[ID_ASIENTO_COMPROBANTE_CP] ,[NRO_RENGLON_ASIENTO_CP] ";
		# $txtconsulta  .= "    ,[ID_CUENTA],[D_H],[IMPORTE_RENGLON_BASE_CP] ,[IMPORTE_RENGLON_ALTER_CP] ";
		# $txtconsulta  .= "    ,[DESC_LEYENDA],[EDITA_CUENTA]) ";
		# $txtconsulta  .= " VALUES ("; 
		# $txtconsulta  .= "  "	.	$id_asiento_debe . "";
		# $txtconsulta  .= ", "	.	$id_asiento_comprobante_cp . "";
		# $txtconsulta  .= "," 	. 	$renglon . " " ;   #### NRO_RENGLON_ASIENTO_CP ;
		# $txtconsulta  .= ", " 	. 	$object->getProperty('A_COD_IMPUESTO_PERC') . " ";		
		# $txtconsulta  .= ", 'D'";						# <D_H, varchar(1),>
		# $txtconsulta  .= ", "	.	$importe_base . "";
		# $txtconsulta  .= ", "	.	$a_importe_ib_usd . "";
		# $txtconsulta  .= ", ' '"	;  	
		# $txtconsulta  .= ", 'S'";  	### EDITA_CUENTA
		# $txtconsulta  .= " )";  	
		# #
		# $Std::Config::debugging_digikol->ShowOnDebug('gen asientos debe: ' . $txtconsulta . " --- "  . '<br>');
		# $result = $query->ejecutatran($txtconsulta);
		# if ( $result )
			# { return $result;}
		# $renglon++;
		# $total_debe  		+= $importe_base;
		# $total_debe_usd  	+= $a_importe_ib_usd ; 		
	# }
	
	# ## Verifico la existencia de percepciones de ingresos brutos 
	# if ( $object->getProperty('A_COD_IMPUESTO_PERC2') )
	# {
	
		# $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . 
										# "SEQUENCE_ASIENTO_CP AS id_asiento_cp_next " ;
		# my $id_asiento_cp_rec     = $query->queryrecord($queryst);
			
		# my $id_asiento_debe = $id_asiento_cp_rec->{'id_asiento_cp_next'};
		# if (!$id_asiento_debe ) 
			# { return " No se pudo conseguir ID para la tabla ASIENTO_CP ";}
			
		# #### Verifico la moneda de la factura
		# my $importe_base 		= 0.0;
		# my $a_importe_ib2_usd 	= 0.0;
		# if ( $object->getProperty('MON_CTE') eq 1 )
		# {
			# $importe_base 	= $object->getProperty('A_IMPORTE_IB2');
			# $a_importe_ib2_usd = sprintf("%.2f", $object->getProperty('A_IMPORTE_IB2') / $object->getProperty('COTIZACION'));
		# }
		# else 
		# {
			# $importe_base 		= sprintf("%.2f", $object->getProperty('A_IMPORTE_IB2') * $object->getProperty('COTIZACION'));
			# $a_importe_ib2_usd 	= $object->getProperty('A_IMPORTE_IB2');
		# }	
	
		# $Std::Config::debugging_digikol->ShowOnDebug('ID_ASIENTO_CP ( DEBE - ' . $renglon . ' ) : ' . $id_asiento_debe . " --- "  . '<br>');  
				
		# $txtconsulta   = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_cp; 
		# $txtconsulta  .= "  ([ID_ASIENTO_CP] ,[ID_ASIENTO_COMPROBANTE_CP] ,[NRO_RENGLON_ASIENTO_CP] ";
		# $txtconsulta  .= "    ,[ID_CUENTA],[D_H],[IMPORTE_RENGLON_BASE_CP] ,[IMPORTE_RENGLON_ALTER_CP] ";
		# $txtconsulta  .= "    ,[DESC_LEYENDA],[EDITA_CUENTA]) ";
		# $txtconsulta  .= " VALUES ("; 
		# $txtconsulta  .= "  "	.	$id_asiento_debe . "";
		# $txtconsulta  .= ", "	.	$id_asiento_comprobante_cp . "";
		# $txtconsulta  .= "," 	. 	$renglon . " " ;   #### NRO_RENGLON_ASIENTO_CP ;
		# $txtconsulta  .= ", " 	. 	$object->getProperty('A_COD_IMPUESTO_PERC2') . " ";		
		# $txtconsulta  .= ", 'D'";						# <D_H, varchar(1),>
		# $txtconsulta  .= ", "	.	$importe_base . "";
		# $txtconsulta  .= ", "	.	$a_importe_ib2_usd . "";
		# $txtconsulta  .= ", ' '"	;  	
		# $txtconsulta  .= ", 'S'";  	### EDITA_CUENTA
		# $txtconsulta  .= " )";  	
		# # 	#
		# $Std::Config::debugging_digikol->ShowOnDebug('gen asientos debe: ' . $txtconsulta . " --- "  . '<br>');
		# $result = $query->ejecutatran($txtconsulta);
		# if ( $result )
			# { return $result;}
		# $renglon++;
		# $total_debe  		+= $importe_base; 
		# $total_debe_usd  	+= $a_importe_ib2_usd ; 
	# }
	
	# ## Verifico la existencia de percepciones de ingresos brutos 
	# if ( $object->getProperty('A_COD_IMPUESTO_PERC3') )
	# {
	
		# $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . 
										# "SEQUENCE_ASIENTO_CP AS id_asiento_cp_next " ;
		# my $id_asiento_cp_rec     = $query->queryrecord($queryst);
			
		# my $id_asiento_debe = $id_asiento_cp_rec->{'id_asiento_cp_next'};
		# if (!$id_asiento_debe ) 
			# { return " No se pudo conseguir ID para la tabla ASIENTO_CP ";}
			
		# #### Verifico la moneda de la factura
		# my $importe_base 		= 0.0;
		# my $a_importe_ib3_usd 	= 0.0;
		# if ( $object->getProperty('MON_CTE') eq 1 )
		# {
			# $importe_base 	= $object->getProperty('A_IMPORTE_IB3');
			# $a_importe_ib3_usd = sprintf("%.2f", $object->getProperty('A_IMPORTE_IB3') / $object->getProperty('COTIZACION'));
		# }
		# else 
		# {
			# $importe_base 		= sprintf("%.2f", $object->getProperty('A_IMPORTE_IB3') * $object->getProperty('COTIZACION'));
			# $a_importe_ib3_usd 	= $object->getProperty('A_IMPORTE_IB3');
		# }		
	
		# $Std::Config::debugging_digikol->ShowOnDebug('ID_ASIENTO_CP ( DEBE - ' . $renglon . ' ) : ' . $id_asiento_debe . " --- "  . '<br>');  
				
		# $txtconsulta   = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_cp; 
		# $txtconsulta  .= "  ([ID_ASIENTO_CP] ,[ID_ASIENTO_COMPROBANTE_CP] ,[NRO_RENGLON_ASIENTO_CP] ";
		# $txtconsulta  .= "    ,[ID_CUENTA],[D_H],[IMPORTE_RENGLON_BASE_CP] ,[IMPORTE_RENGLON_ALTER_CP] ";
		# $txtconsulta  .= "    ,[DESC_LEYENDA],[EDITA_CUENTA]) ";
		# $txtconsulta  .= " VALUES ("; 
		# $txtconsulta  .= "  "	.	$id_asiento_debe . "";
		# $txtconsulta  .= ", "	.	$id_asiento_comprobante_cp . "";
		# $txtconsulta  .= "," 	. 	$renglon . " " ;   #### NRO_RENGLON_ASIENTO_CP ;
		# $txtconsulta  .= ", " 	. 	$object->getProperty('A_COD_IMPUESTO_PERC3') . " ";		
		# $txtconsulta  .= ", 'D'";						# <D_H, varchar(1),>
		# $txtconsulta  .= ", "	.	$importe_base . "";
		# $txtconsulta  .= ", "	.	$a_importe_ib3_usd . "";
		# $txtconsulta  .= ", ' '"	;  	
		# $txtconsulta  .= ", 'S'";  	### EDITA_CUENTA
		# $txtconsulta  .= " )";  	
		# # 	#
		# $Std::Config::debugging_digikol->ShowOnDebug('gen asientos debe: ' . $txtconsulta . " --- "  . '<br>');
		# $result = $query->ejecutatran($txtconsulta);
		# if ( $result )
			# { return $result;}
		# $renglon++;
		# $total_debe  		+= $importe_base; 
		# $total_debe_usd  	+= $a_importe_ib3_usd ; 
	# }
	
	# ## Verifico la existencia de percepciones de ingresos brutos 
	# if ( $object->getProperty('A_COD_CUENTA_IVA_PERC') )
	# {
		# $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . 
										# "SEQUENCE_ASIENTO_CP AS id_asiento_cp_next " ;
		# my $id_asiento_cp_rec     = $query->queryrecord($queryst);
			
		# my $id_asiento_debe = $id_asiento_cp_rec->{'id_asiento_cp_next'};
		# if (!$id_asiento_debe ) 
			# { return " No se pudo conseguir ID para la tabla ASIENTO_CP ";}
			
		# #### Verifico la moneda de la factura
		# my $importe_base 		= 0.0;
		# my $a_importe_iva_per_usd 	= 0.0;
		# if ( $object->getProperty('MON_CTE') eq 1 )
		# {
			# $importe_base 	= $object->getProperty('A_IMPORTE_IVA_PERC');
			# $a_importe_iva_per_usd = sprintf("%.2f", $object->getProperty('A_IMPORTE_IVA_PERC') / $object->getProperty('COTIZACION'));
		# }
		# else 
		# {
			# $importe_base 		= sprintf("%.2f", $object->getProperty('A_IMPORTE_IVA_PERC') * $object->getProperty('COTIZACION'));
			# $a_importe_iva_per_usd 	= $object->getProperty('A_IMPORTE_IVA_PERC');
		# }			
	
		# $Std::Config::debugging_digikol->ShowOnDebug('ID_ASIENTO_CP ( DEBE - ' . $renglon . ' ) : ' . $id_asiento_debe . " --- "  . '<br>');  
			
		# $txtconsulta   = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_cp; 
		# $txtconsulta  .= "  ([ID_ASIENTO_CP] ,[ID_ASIENTO_COMPROBANTE_CP] ,[NRO_RENGLON_ASIENTO_CP] ";
		# $txtconsulta  .= "    ,[ID_CUENTA],[D_H],[IMPORTE_RENGLON_BASE_CP] ,[IMPORTE_RENGLON_ALTER_CP] ";
		# $txtconsulta  .= "    ,[DESC_LEYENDA],[EDITA_CUENTA]) ";
		# $txtconsulta  .= " VALUES ("; 
		# $txtconsulta  .= "  "	.	$id_asiento_debe . "";
		# $txtconsulta  .= ", "	.	$id_asiento_comprobante_cp . "";
		# $txtconsulta  .= "," 	. 	$renglon . " " ;   #### NRO_RENGLON_ASIENTO_CP ;
		 # $txtconsulta  .= " , '"	.	$Tango::Config::codigo_impuesto_perc_iva . "'";	
		# $txtconsulta  .= ", 'D'";						# <D_H, varchar(1),>
		# $txtconsulta  .= ", "	.	$importe_base . "";
		# $txtconsulta  .= ", "	.	$a_importe_iva_per_usd . "";
		# $txtconsulta  .= ", ' '"	;  	
		# $txtconsulta  .= ", 'S'";  	### EDITA_CUENTA
		# $txtconsulta  .= " )";  	
		
		# $Std::Config::debugging_digikol->ShowOnDebug('gen asientos debe: ' . $txtconsulta . " --- "  . '<br>');
		# $result = $query->ejecutatran($txtconsulta);
		# if ( $result )
			# { return $result;}
		# $renglon++;
		# $total_debe  		+= $importe_base; 
		# $total_debe_usd  	+= $a_importe_iva_per_usd ; 
		
	# }
	
	# $subtotal_usd_debe = $total_haber_usd - $total_debe_usd;
	
	# $Std::Config::debugging_digikol->ShowOnDebug('subtotal en USDs DEBE : ' . $subtotal_usd_debe . " --- "  . '<br>');
	
	# $txtconsulta   = " SELECT fl.ncomp_in_c, cuentas.id_cuenta as cta_compra , sum(fl.imp_neto_p) as importe "; 
    # $txtconsulta  .= " FROM " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablarenglonesfacturacpa . " fl  "; 
    # $txtconsulta  .= "   , "  . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaarticulos . " art "; 
	# $txtconsulta  .= "   , "  . $object->getProperty('sucursal_dblink') . $Tango::Config::tablacuentas . " cuentas "; 
    # $txtconsulta  .= " WHERE fl.cod_articu = art.cod_articu "; 
	# $txtconsulta  .= "   AND art.cta_compra = cuentas.cod_cuenta "; 
    # $txtconsulta  .= "   AND fl.ncomp_in_c = " . $object->getProperty('NCOMP_IN_C'); 
    # $txtconsulta  .= " GROUP BY fl.ncomp_in_c, cuentas.id_cuenta "; 
	# $Std::Config::debugging_digikol->ShowOnDebug('agrupo importes: ' . $txtconsulta . " --- "  . '<br>');	
	# $query->querymultiple($txtconsulta);
	# my $arregloasientos	= $query->getfilas();		   
	# my $cantasientos	= $query->getcantfilas();
			
   
	# my $art_cta_compra = "";
	
	# if ( $cantasientos gt 1 )
	# {
		# return "Este comprobante tiene más de una cuenta asociada en el DEBE, debe generarse por TANGO ";
	# }	
	
	# for (my $x_asientos=0; $x_asientos<$cantasientos; $x_asientos++)
	# {

		
		# $Std::Config::debugging_digikol->ShowOnDebug('importe ' . $arregloasientos->[$x_asientos]{'importe'} . " , "  . '<br>');		
		# $art_cta_compra = $arregloasientos->[$x_asientos]{'cta_compra'};
		# $Std::Config::debugging_digikol->ShowOnDebug('cta compra ' . $art_cta_compra . " , "  . '<br>');	

		# if ( $art_cta_compra eq $Tango::Config::id_cuenta_fees )
		# {
			# #CPA59 
			# $txtconsulta   = "";
			# $txtconsulta  .= "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablamovcentrocostos; 
			# $txtconsulta  .= "([FILLER],[COD_COSTO],[COD_PROVEE],[IMPORTE]"; 
			# $txtconsulta  .= ",[N_COMP_INT],[N_RENGLON]";
			# $txtconsulta  .= ",[T_COMP_INT])"; 
			# $txtconsulta  .= " VALUES ("; 
			# $txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
			# $txtconsulta  .= " , '"	.	$object->getProperty('CC_COD_COSTO') . "'";
			# $txtconsulta  .= " , '"	.	$object->getProperty('COD_PROVEE') . "'";
			# $txtconsulta  .= " , "	.	$arregloasientos->[$x_asientos]{'importe'} . "";
			# $txtconsulta  .= " , '"	.	$object->getProperty('NCOMP_IN_C') . "' ";
			# $txtconsulta  .= " , '" .   $renglon . "' "	;  	#VAL_CUENTA
			# $txtconsulta  .= " , '"	.	$object->getProperty('TCOMP_IN_C') . "'";
			# $txtconsulta  .= " )";  	#
			# $Std::Config::debugging_digikol->ShowOnDebug('gen centro de costos: ' . $txtconsulta . " --- "  . '<br>');
			# $result = $query->ejecutatran($txtconsulta);
			# if ( $result )
				# { return $result;}
		# }
	
		# $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . 
										# "SEQUENCE_ASIENTO_CP AS id_asiento_cp_next " ;
		# my $id_asiento_cp_rec     = $query->queryrecord($queryst);
			
		# my $id_asiento_debe = $id_asiento_cp_rec->{'id_asiento_cp_next'};
		# if (!$id_asiento_debe ) 
			# { return " No se pudo conseguir ID para la tabla ASIENTO_CP ";}
			
		# #### Verifico la moneda de la factura
		# my $importe_base 	= 0.0;
		# my $importe_en_usd 	= 0.0;
		# if ( $object->getProperty('MON_CTE') eq 1 )
		# {
			# $importe_base 	= $arregloasientos->[$x_asientos]{'importe'};
			# $importe_en_usd = $subtotal_usd_debe;
		# }
		# else 
		# {
			# $importe_base 	= sprintf("%.2f", $arregloasientos->[$x_asientos]{'importe'} * $object->getProperty('COTIZACION'));
			# $importe_en_usd = $arregloasientos->[$x_asientos]{'importe'};
		# }
		# $Std::Config::debugging_digikol->ShowOnDebug('ID_ASIENTO_CP ( DEBE - ' . $renglon . ' ) : ' . $id_asiento_debe . " --- "  . '<br>');  
		 
			
		# $txtconsulta  = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_cp; 
		# $txtconsulta  .= "  ([ID_ASIENTO_CP] ,[ID_ASIENTO_COMPROBANTE_CP] ,[NRO_RENGLON_ASIENTO_CP] ";
		# $txtconsulta  .= "    ,[ID_CUENTA],[D_H],[IMPORTE_RENGLON_BASE_CP] ,[IMPORTE_RENGLON_ALTER_CP] ";
		# $txtconsulta  .= "    ,[DESC_LEYENDA],[EDITA_CUENTA]) ";
		# $txtconsulta  .= " VALUES ("; 
		# $txtconsulta  .= "  "	.	$id_asiento_debe . "";
		# $txtconsulta  .= ", "	.	$id_asiento_comprobante_cp . "";
		# $txtconsulta  .= "," 	. 	$renglon . " " ;   #### NRO_RENGLON_ASIENTO_CP ;
		# $txtconsulta  .= ", " 	. 	$art_cta_compra . " ";		
		# $txtconsulta  .= ", 'D'";						# <D_H, varchar(1),>
		# $txtconsulta  .= ", "	.	$importe_base . "";
		# $txtconsulta  .= ", "	.	$importe_en_usd . "";
		# $txtconsulta  .= ", ' '"	;  	
		# $txtconsulta  .= ", 'S'";  	### EDITA_CUENTA
		# $txtconsulta  .= " )";  	

		# $Std::Config::debugging_digikol->ShowOnDebug('gen asientos debe: ' . $txtconsulta . " --- "  . '<br>');
		# $result = $query->ejecutatran($txtconsulta);
		# if ( $result )
			# { return $result;}
	
		# $total_debe  		+= $importe_base ; 
		# $total_debe_usd  	+= $importe_en_usd ; 
		# $renglon++; 

	# }

	
	
	# $Std::Config::debugging_digikol->ShowOnDebug('haber $$: ' 		. $total_haber . " --- "  . '<br>');
	# $Std::Config::debugging_digikol->ShowOnDebug(' debe $$ : ' 		. $total_debe . " --- "  . '<br>');
	# $Std::Config::debugging_digikol->ShowOnDebug(' debe USD : ' 	. $total_debe_usd . " --- "  . '<br>');
	
	# if ( ! equal($total_debe, $total_haber , 10) ) #: returns true if NUM1 and NUM2 are equal to ACCURACY number of decimal places
	# {
				# return 'El importe del Haber: ' . $total_haber 
					# . ' difiere del importe del Debe: ' . $total_debe;
	# }

	# if ( ! equal($total_debe_usd, $total_haber_usd , 10) ) #: returns true if NUM1 and NUM2 are equal to ACCURACY number of decimal places
	# {
				# return 'El importe del Haber en DOL: ' . $total_haber_usd 
					# . ' difiere del importe del Debe en DOL : ' . $total_debe_usd;
	# }	

	return $result;
}

sub  getIdAsientoCP { 
	my $object	= shift;
	
	my $queryncomp	= Std::Query->new($object->{'CONEXION'});
    my $queryst = ""; 
      
	$queryst  = 'DECLARE @vnint table ( '; 
    $queryst .= '     ultimoid nvarchar(max)); '; 
    $queryst .= " UPDATE " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablaproviderid;
    $queryst .= ' SET ultimoid = ultimoid + 1';
    $queryst .= ' OUTPUT inserted.ultimoid INTO @vnint '; 
    $queryst .= " WHERE tabla = 'ASIENTO_CP'; ";
    $queryst .= ' SELECT ultimoid as ID_ASIENTO_CP FROM @vnint; ';
	
	# Obtengo el ultimo numero utilizado 
   my $ncomp_rec 	= $queryncomp->queryrecord($queryst);
  
   $Std::Config::debugging_digikol->ShowOnDebug('ID_ASIENTO_CP: ' .  $ncomp_rec->{'ID_ASIENTO_CP'} . " --- "  . '<br>');    
   #
   #
   # Valido si esta utilizado
   #
   my $ncomp_cpa =""; 
   my $prox_id_asiento = $ncomp_rec->{'ID_ASIENTO_CP'}; 
   # ASIGNO un valor para que ingrese por primera vez al while una vez que falle 
   # la consulta queda en null y sale del while
   my $asiento_id = 999999; 
   while  ($asiento_id) {
       $queryst  = ' SELECT ID_ASIENTO_CP ';
	   $queryst .= ' FROM ' . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_cp;
	   $queryst .= ' WHERE  ID_ASIENTO_CP = ' .  $prox_id_asiento;

	   # Obtengo el ultimo numero utilizado 
	   $ncomp_cpa 	= $queryncomp->queryrecord($queryst);
  
	   $Std::Config::debugging_digikol->ShowOnDebug('ID_ASIENTO_CP: ' .  $ncomp_cpa->{'ID_ASIENTO_CP'} . " --- "  . '<br>');    

       $asiento_id = $ncomp_cpa->{'ID_ASIENTO_CP'} ; 
       $prox_id_asiento++; 
	   
   }
   ## tengo que descontar el uno porque sino el ++ de dentro del while saltearia un valor
   $prox_id_asiento--; 
   
   my $result = "";
   # Si el nro obtenido en parametros es menor que el numero de la transaccion 
   # se debe actualizar la tabla de parametros
    
	if ($prox_id_asiento > $ncomp_rec->{'ID_ASIENTO_CP'} ) 
	{
		$queryst  = ' UPDATE ' . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaproviderid;
		$queryst .= ' SET   ULTIMOID =  ' . $prox_id_asiento ;
		$queryst .= " WHERE TABLA  = 'ASIENTO_CP' ";
		
	   # Obtengo el ultimo numero utilizado 
	   $result 	= $queryncomp->ejecutatran($queryst);
   }
   return $result, $prox_id_asiento;
   
}

sub graboLogFactura {
	my $object	= shift;
	
	#=======================================
	# Grabo Log 
	#=======================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $result		= "";
		
    my $txtconsulta  = "" ;
    $txtconsulta  .= "INSERT INTO isa_log_comprobantes_tango"; 
    $txtconsulta  .= "(id_sucursal, t_comp,n_comp,cod_provee,usuario, fecha_alta, estado)"; 
    $txtconsulta  .= " VALUES ("; 
	$txtconsulta  .= "'"	.	$object->getProperty('id_sucursal') . "'";
	$txtconsulta  .= ", '"	.	$object->getProperty('T_COMP') . "'";
    $txtconsulta  .= ", '"	.	$object->getProperty('N_COMP') . "'";
	$txtconsulta  .= ", '"	.	$object->getProperty('COD_PROVEE') . "'";
    $txtconsulta  .= ", '"	.	$object->getProperty('LOG_USUARIO') . "'";
	$txtconsulta .= " ,  " 	. 'getdate()'					 	. "  ";
    $txtconsulta  .= ", 'ACTIVO')";  	#
	
	$Std::Config::debugging_digikol->ShowOnDebug('Grabo Log Factura: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	return $result;
	
}

sub graboClasificacionComprobantes {
	my $object	= shift;
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $result		= "";

	my $txtconsulta  = "" ;
		
	# CPA63
	my $importe = $object->getProperty('UNIDADES');
	if ( $object->getProperty('MON_CTE') )
		{ $importe = $object->getProperty('IMPORTE_TO') ;}
		
	$txtconsulta   = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaclasifSIAP; 
	$txtconsulta  .= " ([FILLER] ,[CLAS_SIAP] ,[IMPORTE] ,[NCOMP_IN_C] ,[PORC_ALICU] ,[TCOMP_IN_C])"; 
	$txtconsulta  .= " VALUES ("; 
	$txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
	$txtconsulta  .= ", 'SIN' ";
	$txtconsulta  .= " , "	.	$importe . "";
	$txtconsulta  .= ", "	.	$object->getProperty('NCOMP_IN_C') . "";
	$txtconsulta  .= " , 0.000 ";
	$txtconsulta  .= ", '"	.	$object->getProperty('TCOMP_IN_C') . "'";
	$txtconsulta  .= " )";  	#
		
	$Std::Config::debugging_digikol->ShowOnDebug('gen registro de percepciones de IVA - CPA63 --> <br> ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	return $result;
	
	
}

sub graboImpuestosOtros {
	my $object	= shift;
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $result		= "";

	my $txtconsulta  = "" ;
	$Std::Config::debugging_digikol->ShowOnDebug('Codigos: ' . $Tango::Config::codigo_impuesto_perc_ib . " --- "  . 
																$Tango::Config::codigo_impuesto_perc_iva . 
													'<br>');
		
	if ( $object->getProperty('A_COD_IMPUESTO_PERC') )
	{
		# CPA18
		$txtconsulta   = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaotrosimpuestos; 
		$txtconsulta  .= "([FILLER] ,[COD_IMPUES] ,[COD_PROVEE] ,[F_COMP] ";
		$txtconsulta  .= " ,[IMPORTE],[NCOMP_IN_C] ,[TCOMP_IN_C] ,[COD_PROV] ,[COD_SII])"; 
		$txtconsulta  .= " VALUES ("; 
		$txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
	    $txtconsulta  .= ", '"	.	$object->getProperty('A_COD_IMPUESTO_PERC') . "' ";
		$txtconsulta  .= ", '"	.	$object->getProperty('COD_PROVEE') . "'";
		$txtconsulta  .= ", convert(date,'"  . 	$object->getProperty('FECHA_EMIS') . "') "; 
		$txtconsulta  .= " , "	.	$object->getProperty('A_IMPORTE_IB') . "";
		$txtconsulta  .= ", "	.	$object->getProperty('NCOMP_IN_C') . "";
		$txtconsulta  .= ", '"	.	$object->getProperty('TCOMP_IN_C') . "'";
		$txtconsulta  .= ", '" .	$object->getProperty('COD_PROV') . "'";
		$txtconsulta  .= ", '" . 	$object->getProperty('COD_SII') . "'";
		$txtconsulta  .= " )";  	#
		
		$Std::Config::debugging_digikol->ShowOnDebug('gen registro percepcion de ingresos brutos en tabla impuestos: ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
		if ( $result )
			{ return $result;}
	}
	
	if ( $object->getProperty('A_COD_IMPUESTO_PERC2') )
	{
		# CPA18
		$txtconsulta   = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaotrosimpuestos; 
		$txtconsulta  .= "([FILLER] ,[COD_IMPUES] ,[COD_PROVEE] ,[F_COMP] ";
		$txtconsulta  .= " ,[IMPORTE],[NCOMP_IN_C] ,[TCOMP_IN_C] ,[COD_PROV] ,[COD_SII])"; 
		$txtconsulta  .= " VALUES ("; 
		$txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
	    $txtconsulta  .= ", '"	.	$object->getProperty('A_COD_IMPUESTO_PERC2') . "' ";
		$txtconsulta  .= ", '"	.	$object->getProperty('COD_PROVEE') . "'";
		$txtconsulta  .= ", convert(date,'"  . 	$object->getProperty('FECHA_EMIS') . "') "; 
		$txtconsulta  .= " , "	.	$object->getProperty('A_IMPORTE_IB2') . "";
		$txtconsulta  .= ", "	.	$object->getProperty('NCOMP_IN_C') . "";
		$txtconsulta  .= ", '"	.	$object->getProperty('TCOMP_IN_C') . "'";
		$txtconsulta  .= ", '" .	$object->getProperty('COD_PROV') . "'";
		$txtconsulta  .= ", '" . 	$object->getProperty('COD_SII') . "'";
		$txtconsulta  .= " )";  	#
		
		$Std::Config::debugging_digikol->ShowOnDebug('gen registro percepcion de ingresos brutos en tabla impuestos: ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
		if ( $result )
			{ return $result;}
	}
	
	if ( $object->getProperty('A_COD_IMPUESTO_PERC3') )
	{
		# CPA18
		$txtconsulta   = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaotrosimpuestos; 
		$txtconsulta  .= "([FILLER] ,[COD_IMPUES] ,[COD_PROVEE] ,[F_COMP] ";
		$txtconsulta  .= " ,[IMPORTE],[NCOMP_IN_C] ,[TCOMP_IN_C] ,[COD_PROV] ,[COD_SII])"; 
		$txtconsulta  .= " VALUES ("; 
		$txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
	   $txtconsulta  .= ", '"	.	$object->getProperty('A_COD_IMPUESTO_PERC3') . "' ";
		$txtconsulta  .= ", '"	.	$object->getProperty('COD_PROVEE') . "'";
		$txtconsulta  .= ", convert(date,'"  . 	$object->getProperty('FECHA_EMIS') . "') "; 
		$txtconsulta  .= " , "	.	$object->getProperty('A_IMPORTE_IB3') . "";
		$txtconsulta  .= ", "	.	$object->getProperty('NCOMP_IN_C') . "";
		$txtconsulta  .= ", '"	.	$object->getProperty('TCOMP_IN_C') . "'";
		$txtconsulta  .= ", '" .	$object->getProperty('COD_PROV') . "'";
		$txtconsulta  .= ", '" . 	$object->getProperty('COD_SII') . "'";
		$txtconsulta  .= " )";  	#
		
		$Std::Config::debugging_digikol->ShowOnDebug('gen registro percepcion de ingresos brutos en tabla impuestos: ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
		if ( $result )
			{ return $result;}
	}
	
	
	if ( $object->getProperty('A_COD_CUENTA_IVA_PERC') )
	{
	
		$txtconsulta  = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaotrosimpuestos; 
		$txtconsulta  .= "([FILLER] ,[COD_IMPUES] ,[COD_PROVEE] ,[F_COMP] ";
		$txtconsulta  .= " ,[IMPORTE],[NCOMP_IN_C] ,[TCOMP_IN_C] ,[COD_PROV] ,[COD_SII])"; 
		$txtconsulta  .= " VALUES ("; 
		$txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
	    $txtconsulta  .= ", "	.	$object->getProperty('A_COD_CUENTA_IVA_PERC') . "";
		$txtconsulta  .= ", '"	.	$object->getProperty('COD_PROVEE') . "'";
		$txtconsulta  .= ", '"  . 	$object->getProperty('FECHA_EMIS') . "'"; 
		$txtconsulta  .= " , "	.	$object->getProperty('A_IMPORTE_IVA_PERC') . "";
		$txtconsulta  .= ", "	.	$object->getProperty('NCOMP_IN_C') . "";
		$txtconsulta  .= ", '"	.	$object->getProperty('TCOMP_IN_C') . "'";
		$txtconsulta  .= ", '" .	$object->getProperty('COD_PROV') . "'";
		$txtconsulta  .= ", '" . 	$object->getProperty('COD_SII') . "'";
		$txtconsulta  .= " )";  	#
		
		$Std::Config::debugging_digikol->ShowOnDebug('gen registro percepcion de IVA en tabla impuestos:: ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
		if ( $result )
			{ return $result;}
	}
	
	if ( $object->getProperty('A_COD_CUENTA_PERC_GCIA') )
	{
	
		$txtconsulta  = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaotrosimpuestos; 
		$txtconsulta  .= "([FILLER] ,[COD_IMPUES] ,[COD_PROVEE] ,[F_COMP] ";
		$txtconsulta  .= " ,[IMPORTE],[NCOMP_IN_C] ,[TCOMP_IN_C] ,[COD_PROV] ,[COD_SII])"; 
		$txtconsulta  .= " VALUES ("; 
		$txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
	    $txtconsulta  .= ", "	.	$object->getProperty('A_COD_CUENTA_PERC_GCIA') . "";
		$txtconsulta  .= ", '"	.	$object->getProperty('COD_PROVEE') . "'";
		$txtconsulta  .= ", '"  . 	$object->getProperty('FECHA_EMIS') . "'"; 
		$txtconsulta  .= " , "	.	$object->getProperty('A_IMPORTE_PERC_GCIA') . "";
		$txtconsulta  .= ", "	.	$object->getProperty('NCOMP_IN_C') . "";
		$txtconsulta  .= ", '"	.	$object->getProperty('TCOMP_IN_C') . "'";
		$txtconsulta  .= ", '" .	$object->getProperty('COD_PROV') . "'";
		$txtconsulta  .= ", '" . 	$object->getProperty('COD_SII') . "'";
		$txtconsulta  .= " )";  	#
		
		$Std::Config::debugging_digikol->ShowOnDebug('gen registro percepcion de GCIA en tabla impuestos:: ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
		if ( $result )
			{ return $result;}
	}
	
	return $result;
}

sub getCuentaCompras { 

	my $object	= shift;
	my $v_campo	= shift;
	my $tipo	= shift;
	my $cselected = shift;
	
	#====================================================================================
	# Traigo codigos de iva
	#====================================================================================
	my $queryst="";
	my $cod_impuesto = '';
	
	if ( $tipo eq 'PERC_GCIA')
	 {
		$cod_impuesto = 99;
	 }else	
	 {$cod_impuesto = 56;}
		
	$queryst =" SELECT cod_iva as cod_impuesto, desc_iva as desc_cuenta ";
	$queryst.="  FROM " . 	$object->getProperty('sucursal_dblink') . $Tango::Config::tablaalicuota . " "  ;
	$queryst.="  WHERE 1=1 ";
				   #AND TIPO_ALI = 'IV'
				   #AND  PERCEPCION = 1	
	$queryst.="     AND  COD_IVA  = " . $cod_impuesto ;  ### esto se pone en 56 porque sino no sale en otros impuestos.
				 
	$Std::Config::debugging_digikol->ShowOnDebug('Cta compras :  -> ' . $queryst . "<br> ");

	my $queryperc		= Std::Query->new($object->{'CONEXION'});
	$queryperc->querymultiple($queryst);
	my $arregloperc		= $queryperc->getfilas();
	my $cantperc	   	= $queryperc->getcantfilas();
	
	
	my $combotipo= Std::ComboOpciones->new($v_campo, $cselected);
	

	$combotipo->addopcion( '','' );
    for (my $x_perc=0; $x_perc<$cantperc; $x_perc++)
	 {
		$combotipo->addopcion($arregloperc->[$x_perc]{'cod_impuesto'},$arregloperc->[$x_perc]{'desc_cuenta'} );
	 }

	return $combotipo;
}	


sub getCuentaComprasIB { 

	my $object		= shift;
	my $v_campo		= shift;
	my $cselected	= shift;
	
	my $campo_selected = "";
	my $queryst="";
	if ( $cselected )
	{
	
		# $queryst .= " SELECT tc.cod_cuenta, ma.id_cuenta as cod_impuesto ";
		# $queryst.="   FROM " . 	$object->getProperty('sucursal_dblink') . $Tango::Config::tablacuentas  . " tc,  " . 
								# $object->getProperty('sucursal_dblink') . $Tango::Config::tablarenglon_modelo_cp  . " ma ";
		# $queryst.="   WHERE tc.ca_204_agupacion	= 'PERC. IIBB' ";
		# $queryst.="     AND tc.id_cuenta	= ma.id_cuenta";
		# $queryst.="     AND ma.id_cuenta 	= '" . $cselected . "' " ;
		$queryst.=" SELECT cod_iva as cod_impuesto, desc_iva as desc_cuenta ";
		$queryst.="   FROM " .	$object->getProperty('sucursal_dblink') . $Tango::Config::tablaalicuota ;
		$queryst.=" WHERE  TIPO_ALI = 'IB' ";
		$queryst.="	  AND COD_PROV <> '' ";
		$queryst.="   AND REC_BANC = 0 ";
		$queryst.="   AND COD_IVA = " . $cselected ;
		my $query_selected = Std::Query->new( $object->{'CONEXION'} );					
		my $reg_selected = $query_selected->queryrecord($queryst);
	
		###$campo_selected = $reg_selected->{'cod_cuenta'} . "_" . $reg_selected->{'cod_impuesto'};
		$campo_selected =  $reg_selected->{'cod_impuesto'};
	}
	#====================================================================================
	# Traigo codigos de iva
	#====================================================================================
	my $queryst="";
	# $queryst.=" SELECT tc.cod_cuenta , ma.id_cuenta as cod_impuesto, tc.desc_cuenta ";
	# $queryst.="   FROM " .	$object->getProperty('sucursal_dblink') . $Tango::Config::tablacuentas  . " tc,  " . 
							# $object->getProperty('sucursal_dblink') . $Tango::Config::tablarenglon_modelo_cp  . " ma ";
	# $queryst.="   WHERE tc.ca_204_agupacion	= 'PERC. IIBB' ";
	# $queryst.="     AND tc.id_cuenta	= ma.id_cuenta";
	
	$queryst.=" SELECT cod_iva as cod_impuesto, desc_iva as desc_cuenta ";
	$queryst.="   FROM " .	$object->getProperty('sucursal_dblink') . $Tango::Config::tablaalicuota ;
	$queryst.=" WHERE  TIPO_ALI = 'IB' ";
	$queryst.="	  AND COD_PROV <> '' ";
	$queryst.="   AND REC_BANC = 0 ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Cta compras :  -> ' . $queryst . "<br> ");
	my $queryperc		= Std::Query->new($object->{'CONEXION'});
	$queryperc->querymultiple($queryst);
	my $arregloperc		= $queryperc->getfilas();
	my $cantperc	   	= $queryperc->getcantfilas();

	
	my $combotipo= Std::ComboOpciones->new($v_campo,$campo_selected);

	$combotipo->addopcion( '','' );
    for (my $x_perc=0; $x_perc<$cantperc; $x_perc++)
	 {
		$combotipo->addopcion( $arregloperc->[$x_perc]{'cod_impuesto'}, 	$arregloperc->[$x_perc]{'desc_cuenta'} );
	 }

	return $combotipo;
}	
	
sub gettipo_operacion_afip { 

	my $object	= shift;
	my $v_campo	= shift;
	
	#====================================================================================
	# Traigo codigos de tipo de operacion
	#====================================================================================
	my $queryst="";
	$queryst.=" SELECT COD_OPERACION_AFIP, DESC_OPERACION_AFIP
				FROM isa_2005_solo_informes.dbo.OPERACION_AFIP
				WHERE modulo = 'C'
				  AND ID_OPERACION_AFIP = 11 ";  ### Solo muestro tipo de operaciones exentas
	
	$Std::Config::debugging_digikol->ShowOnDebug(' FACTURA.PM : gettipo_operacion_afip:  -> ' . $queryst . "<br> ");

	my $queryperc		= Std::Query->new($object->{'CONEXION'});
	$queryperc->querymultiple($queryst);
	my $arregloperc		= $queryperc->getfilas();
	my $cantperc	   	= $queryperc->getcantfilas();

	my $combotipo= Std::ComboOpciones->new($v_campo);

	###$combotipo->addopcion( '','' );
    for (my $x_perc=0; $x_perc<$cantperc; $x_perc++)
	 {
		$combotipo->addopcion($arregloperc->[$x_perc]{'COD_OPERACION_AFIP'},$arregloperc->[$x_perc]{'DESC_OPERACION_AFIP'} );
	 }

	return $combotipo;
}	
	
sub gettipo_comprobante_afip { 

	my $object	= shift;
	my $v_campo	= shift;
		
	#====================================================================================
	# Traigo codigos de tipo de comprobante
	#====================================================================================
	my $queryst="";
	$queryst.=" SELECT COD_TIPO_COMPROBANTE_AFIP, DESC_TIPO_COMPROBANTE_AFIP
				 FROM  isa_2005_solo_informes.dbo.TIPO_COMPROBANTE_AFIP
				 WHERE 1 = 1
					AND COD_TIPO_COMPROBANTE_AFIP in ('001','003', '006', '008', '011','013', '019', '021') ";



	
	$Std::Config::debugging_digikol->ShowOnDebug(' FACTURA.PM : gettipo_comprobante_afip:  -> ' . $queryst . "<br> ");

	my $queryperc		= Std::Query->new($object->{'CONEXION'});
	$queryperc->querymultiple($queryst);
	my $arregloperc		= $queryperc->getfilas();
	my $cantperc	   	= $queryperc->getcantfilas();

	my $combotipo= Std::ComboOpciones->new($v_campo);

	$combotipo->addopcion( '','' );
    for (my $x_perc=0; $x_perc<$cantperc; $x_perc++)
	 {
		$combotipo->addopcion($arregloperc->[$x_perc]{'COD_TIPO_COMPROBANTE_AFIP'},$arregloperc->[$x_perc]{'DESC_TIPO_COMPROBANTE_AFIP'} );
	 }

	return $combotipo;
}	
	
sub GetComboImpuestos {
	my $object	= shift;
	my $v_campo	= shift;
	my $tipo	= shift;

	#====================================================================================
	# Traigo codigos de iva
	#====================================================================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" " . $Tango::Config::tablaimpuestos . "." . $Tango::Config::campo_cod_iva . " codigo_iva, ";
	$queryst.=" " . $Tango::Config::tablaimpuestos . "." . $Tango::Config::campo_desc_impuesto . "  desc_impuesto, ";
	$queryst.=" " . $Tango::Config::tablaimpuestos . "." . $Tango::Config::campo_porc_iva . "  porc_iva ";
	$queryst.="FROM " . $Tango::Config::tablaimpuestos . " ";
	if ( $tipo eq 'iva')
		{$queryst.="WHERE " . $Tango::Config::tablaimpuestos . "." . $Tango::Config::campo_cod_iva . " <= 20 ";}
	else
		{$queryst.="WHERE " . $Tango::Config::tablaimpuestos . "." . $Tango::Config::campo_cod_iva . " >= 40 ";}
		
	$Std::Config::debugging_digikol->ShowOnDebug('Codigos de IVA :  -> ' . $queryst . "<br> ");

	my $queryiva	= Std::Query->new($object->{'CONEXION'});
	$queryiva->querymultiple($queryst);
	my $arregloiva	= $queryiva->getfilas();
	my $cantiva	   	= $queryiva->getcantfilas();

	my $combotipo= Std::ComboOpciones->new($v_campo);

    for (my $x_iva=0; $x_iva<$cantiva; $x_iva++)
	 {
		$Std::Config::debugging_digikol->ShowOnDebug('arregloiva :  -> ' . $arregloiva->[$x_iva]{'codigo_iva'} . " - " .
							$arregloiva->[$x_iva]{'desc_impuesto'} . " - " . $arregloiva->[$x_iva]{'porc_iva'} . "<br> ");		
		$combotipo->addopcion($arregloiva->[$x_iva]{'codigo_iva'},$arregloiva->[$x_iva]{'desc_impuesto'} . " - " . $arregloiva->[$x_iva]{'porc_iva'});
	 }

	return $combotipo;
}	
	

sub graboCabeceraFAC {
	my $object       = shift;

	#=======================================
	# Grabo la Cabecera de la Factura
	#=======================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $result		= "";
	my $txtconsulta = "";
	
	my $queryst 		= " SELECT NEXT VALUE FOR " . 
								$object->getProperty('sucursal_dblink') . 
							"SEQUENCE_CPA04 AS id_cpa04_next " ;
	my $idcpa04_rec     = $query->queryrecord($queryst);
			
	my $id_cpa04 = $idcpa04_rec->{'id_cpa04_next'};
	if (!$id_cpa04 ) 
		{ return " No se pudo conseguir ID para la tabla CPA04 ";}
	
	$txtconsulta = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobantescpa ;
	$txtconsulta .= " ( ";
	$txtconsulta .= "	ID_CPA04, FILLER,	BARRA_FON ";
	$txtconsulta .= "	, CAI,	CAT_IVA,CITI_OPERA, CITI_TIPO, COD_GASTO, COD_PROVEE, ";
	$txtconsulta .= "	COD_SECTOR,	COMP_AFIP, COND_COMPR, CONTABILIZ, CONTFISCAL, COTIZACION ,";
	$txtconsulta .= "	DESPACHO, ESTADO, ESTADO_STK, FECHA_CONT, FECHA_EMIS, ";
	$txtconsulta .= "	FECHA_VTO, IMPORTE_AN, IMPORTE_BO, IMPORTE_EX, IMPORTE_FL,";
	$txtconsulta .= "	IMPORTE_IN, IMPORTE_NE, IMPORTE_TO, INC_II, INC_IVA, LEYENDA,";
	$txtconsulta .= "	LOTE, MON_CTE, N_COMP, N_COMP_FON, NCOMP_IN_C, PORC_BONIF,";
	$txtconsulta .= "	SUBT_EXENT, SUBT_GRAVA, TIPO_ASIEN, TIPO_COMPR, TIPO_IMPOR,";
	$txtconsulta .= "	T_COMP, T_COMP_FON,	TCOMP_IN_C, UNIDADES, COD_IVA1, COD_IVA2, ";
	$txtconsulta .= "	COD_IVA3, COD_IVA4, COD_IVA5, PORC_IVA1, PORC_IVA2, PORC_IVA3,";
	$txtconsulta .= "	PORC_IVA4, PORC_IVA5, IMP_IVA1, IMP_IVA2 , IMP_IVA3 , IMP_IVA4 ,";
	$txtconsulta .= "	IMP_IVA5 , Estado_Aut , HORA , DIFERENCIA, EXPORTADO, NRO_SUCURS, CCONTROL,";
	$txtconsulta .= "	BO_AUTORIZ, DOC_ELECTR , CAICAE_VTO, MO_NO_CRED, INF_IVA, CAICAE , CERRADO, FECHA_INGRESO, ";
	$txtconsulta .= "	ID_ASIENTO_MODELO_CP, RG_3685_TIPO_OPERACION_COMPRAS, RG_3685_COMPROBANTE_COMPRAS , RG_3685_IVA_COMISION, "; 
	$txtconsulta .= "	HORA_INGRESO, USUARIO_INGRESO, TERMINAL_INGRESO, COD_CLASIF, BO_TIPO_COMPRA, "; 
	$txtconsulta .= "	 BO_ES_COMBUSTIBLE, ESTADO_UNIDADES, TALONARIO, CONVERSOR_CLAUSULA_DIFERENCIA_ESTADOS "; 
	$txtconsulta .= " )VALUES";
	$txtconsulta .= "	( ";
	$txtconsulta .=  $id_cpa04 ;  # Asumo ID Automático 
	$txtconsulta .= ", '" 	. 	$object->getProperty('FILLER') . "'";	
	$txtconsulta .= ", " 	. 	$object->getProperty('BARRA_FON') ;	
	$txtconsulta .= ", '" 	. 	$object->getProperty('CAI') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('CAT_IVA') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('CITI_OPERA') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('CITI_TIPO') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('COD_GASTO') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('COD_PROVEE') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('COD_SECTOR') . "'";	
	$txtconsulta .= ", " 	.	$object->getProperty('COMP_AFIP') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('COND_COMPR') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('CONTABILIZ') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('CONTFISCAL') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('COTIZACION') ;	
	$txtconsulta .= ", '" 	. 	$object->getProperty('DESPACHO') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('ESTADO') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('ESTADO_STK') . "'";	
	$txtconsulta .= ", convert(date, '" 	. 	$object->getProperty('FECHA_CONT') . "') ";	
	$txtconsulta .= ", convert(date, '" 	. 	$object->getProperty('FECHA_EMIS') . "') ";	
	$txtconsulta .= ", convert(date, '" 	. 	$object->getProperty('FECHA_VTO')  . "') ";	
	$txtconsulta .= ", " 	. 	$object->getProperty('IMPORTE_AN') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('IMPORTE_BO') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('IMPORTE_EX') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('IMPORTE_FL') ;	
	$txtconsulta .= ", " 	.	$object->getProperty('IMPORTE_IN') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('IMPORTE_NE') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('IMPORTE_TO') ;	
	$txtconsulta .= ", " 	.	$object->getProperty('INC_II') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('INC_IVA') ;	
	$txtconsulta .= ", '" 	. 	$object->getProperty('LEYENDA') . "'";	
	$txtconsulta .= ", " 	. 	$object->getProperty('LOTE') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('MON_CTE') ;	
	$txtconsulta .= ", '" 	. 	$object->getProperty('N_COMP') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('N_COMP_FON') . "'";	
	$txtconsulta .= ", " 	. 	$object->getProperty('NCOMP_IN_C') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('PORC_BONIF') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('SUBT_EXENT')  ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('SUBT_GRAVA') ;	
	$txtconsulta .= ", '" 	. 	$object->getProperty('TIPO_ASIEN') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('TIPO_COMPR') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('TIPO_IMPOR') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('T_COMP') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('T_COMP_FON') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('TCOMP_IN_C') . "'";	
	$txtconsulta .= ", " 	. 	$object->getProperty('UNIDADES') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('COD_IVA1') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('COD_IVA2') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('COD_IVA3') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('COD_IVA4') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('COD_IVA5') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('PORC_IVA1') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('PORC_IVA2') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('PORC_IVA3') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('PORC_IVA4') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('PORC_IVA5') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('IMP_IVA1') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('IMP_IVA2') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('IMP_IVA3') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('IMP_IVA4') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('IMP_IVA5') ;	
	$txtconsulta .= ", '" 	. 	$object->getProperty('ESTADO_AUT') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('HORA') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('DIFERENCIA') . "'";	
	$txtconsulta .= ", " 	. 	$object->getProperty('EXPORTADO') ;	
	$txtconsulta .= ", " 	. 	$object->getProperty('NRO_SUCURS') ;	
	$txtconsulta .= ", '" 	. 	$object->getProperty('CCONTRO') . "'";	
	$txtconsulta .= ", " 	. 	$object->getProperty('BO_AUTORIZ') ;	
	$txtconsulta .= ", '" 	. 	$object->getProperty('DOC_ELECTR') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('CAICAE_VTO') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('MO_NO_CRED') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('INF_IVA') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('CAICAE') . "'";
	$txtconsulta .= ", '" 	. 	$object->getProperty('CERRADO') . "'";
	$txtconsulta .= ", convert(date, GETDATE()) ";
	$txtconsulta .= ", '" 	. 	$object->getProperty('ID_MODELO_ASIENTO_CP') . "'";
	$txtconsulta .= ", '" 	. 	$object->getProperty('RG_3685_TIPO_OPERACION_COMPRAS') . "'";
	$txtconsulta .= ", '" 	. 	$object->getProperty('RG_3685_COMPROBANTE_COMPRAS') . "'";
	$txtconsulta .= ", " 	. 	$object->getProperty('RG_3685_IVA_COMISION') ;
	$txtconsulta .= ", '" 	. 	$object->getProperty('HORA_INGRESO'). "'";
	$txtconsulta .= ", '" 	. 	$object->getProperty('USUARIO_INGRESO'). "'";
	$txtconsulta .= ", '" 	. 	$object->getProperty('TERMINAL_INGRESO'). "'  ";
	$txtconsulta .= ", '" 	. 	$object->getProperty('COD_CLASIF'). "' ";
	$txtconsulta .= ", '" 	. 	$object->getProperty('BO_TIPO_COMPRA'). "'  ";
	$txtconsulta .= ", '" 	. 	$object->getProperty('BO_ES_COMBUSTIBLE'). "' ";
	$txtconsulta .= ", '" 	. 	$object->getProperty('ESTADO') . "'	";
	$txtconsulta .= ", " 	. 	$object->getProperty('SC_TALONARIO') . " ";
	$txtconsulta .= ", '" 	. 	$object->getProperty('CONVERSOR_CLAUSULA_DIFERENCIA_ESTADOS') . "' )";
	
	$Std::Config::debugging_digikol->ShowOnDebug('gen cabecera fac: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	if ( $result )
		{ return $result;}
	
	#=======================================
	# Cuotas de Facturas
	#=======================================
	## my $fecha_emis 		= Std::Fecha->new($object->getProperty('FECHA_EMIS')); # modifiqué 20-10-2009
	## my $fecha_vto		= $fecha_emis->sumodias('15');
	my $fecha_emis 		= Std::Fecha->new($object->getProperty('FECHA_EMIS')); # modifiqué 20-10-2009
	$Std::Config::debugging_digikol->ShowOnDebug('dias a vencer : ' . $object->getProperty('DIAS_A_VENCER') . " --- "  . '<br>');
	my $fecha_vto		= $fecha_emis->sumodias($object->getProperty('DIAS_A_VENCER') );
	
	if (!$fecha_vto)
	{	
		return " No se pudo calcular la fecha de vencimiento --> " . $object->getProperty('DIAS_A_VENCER') ;
	}
	
	### CPA54
	$txtconsulta = "INSERT INTO ". $object->getProperty('sucursal_dblink') . $Tango::Config::tablacuoasfacturacpa ;
	$txtconsulta .= "( ";
	$txtconsulta .= " [FILLER] ,[COD_PROVEE] ,[ESTADO_VTO] ,[FECHA_VTO] ";
    $txtconsulta .= " ,[IMPORT_VTO] ,[N_COMP] ,[T_COMP] ,[Estado_Aut] ";
	$txtconsulta .= " ,[ESTADO_UNIDADES] ,[IMPORTE_VENCIMIENTO_UNIDADES] ,[ID_CPA04] ) ";
    $txtconsulta .= " VALUES ( " ;
	$txtconsulta .= "'" 	. $object->getProperty('FILLER') . "'";	
	$txtconsulta .= " , '" 	. $object->getProperty('COD_PROVEE') . "'";	
	$txtconsulta .= " , '" 	. $object->getProperty('C_ESTADO_VTO') . "'";	    
    $txtconsulta .= " , '" 	. $fecha_vto->getFecha() . "'";  ## Modifiqué 19-10-2009 - le agregué el DB.
	$txtconsulta .= " , '" 	. $object->getProperty('IMPORTE_TO') . "'";	    
	$txtconsulta .= " , '" 	. $object->getProperty('N_COMP') . "'";	    
	$txtconsulta .= " , '" 	. $object->getProperty('T_COMP') . "'";	 
	$txtconsulta .= " , '" 	. $object->getProperty('C_ESTADO_AUT') . "'";	
	$txtconsulta .= " , '" 	. $object->getProperty('C_ESTADO_VTO') . "'";	
	$txtconsulta .= " , '" 	. $object->getProperty('UNIDADES') . "'";
	$txtconsulta .= " , " . $id_cpa04 . " ";    
    $txtconsulta .= " ) ";

	$Std::Config::debugging_digikol->ShowOnDebug('gen cuotas fac: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	if ( !$result)
		{  $object->setProperty('FECHA_VTO_T54',  $fecha_vto->getFecha() ); }
	
	return $result;

}

sub graboRenglonFAC {
	my $object          = shift;
	my $cod_articu		= shift;
	my $importe_tot_reng	= shift;
	my $n_renglon		= shift;
	
    
	my $query       = Std::Query->new( $object->{'CONEXION'});
	my $txtconsulta = "";
	my $result		= "";
    for ( my $i = 1; $i <= $object->getMaxLine(); $i++) {
		
		$txtconsulta = "";
		$txtconsulta .= "INSERT INTO " . 
							$object->getProperty('sucursal_dblink') . 
							$Tango::Config::tablarenglonesfacturacpa . " ( ";
		$txtconsulta .= " [FILLER] ,[CANTIDAD] ,[COD_ARTICU],[COD_DEPOSI] ";
		$txtconsulta .= " ,[ID_MEDIDA_STOCK], [UNIDAD_MEDIDA_SELECCIONADA] , [EQUIVALENC],[FALTA_REM],[FECHA_MOV] ";
	    $txtconsulta .= " ,[IMP_NETO_P],[NCOMP_IN_C],[N_RENGL_C],[PORCE_DCTO] ";
	    $txtconsulta .= " ,[PRECIO_NET],[PRECIO_PAN] ,[IMPORTE_EXENTO] ,[IMPORTE_GRAVADO] ,[TCOMP_IN_C], [COD_CLASIF] ) ";
		$txtconsulta .= " VALUES( ";
		$txtconsulta .= "'"		. $object->getProperty('FILLER') . "'";	
	    $txtconsulta .= " , "  	. $object->getProperty('L_CANTIDAD');	        
		$txtconsulta .= " , '" 	. $object->getLineProperty('COD_ARTICU', $i) . "'";	
	    $txtconsulta .= " , '" 	. $object->getProperty('L_COD_DEPOSI') . "'";  					## Cod_deposi
		$txtconsulta .= " , "  	. $object->getProperty('L_ID_MEDIDA_STOCK');	 				## equivalenc       	
		$txtconsulta .= " , '" 	. $object->getProperty('L_UNIDAD_MEDIDA_SELECCIONADA') . "'"; 	# fecha_mov		
		$txtconsulta .= " , "  	. $object->getProperty('L_EQUIVALENC');	 						## equivalenc       	
		$txtconsulta .= " , "  	. $object->getProperty('L_FALTA_REM');	 						## falta_rem  
		$txtconsulta .= " , convert(date, '" 	. $object->getProperty('FECHA_EMIS') . "') "; 	# fecha_mov		
		$txtconsulta .= " , "  	. $object->getLineProperty('L_IMP_NETO_P', $i) ;				# imp_neto_p
		$txtconsulta .= " , "  	. $object->getProperty('NCOMP_IN_C') ; 							# comprobante interno	
		$txtconsulta .= " , "  	. $i ; 															# n_rengl_c
		$txtconsulta .= " , "  	. $object->getProperty('L_PORCE_DCTO');	 						## porce_dcto
		$txtconsulta .= " , "  	. $object->getLineProperty('L_PRECIO_NET', $i) ;	 			# precio_net
		$txtconsulta .= " , "  	. $object->getLineProperty('L_PRECIO_PAN', $i)  ;	 			# precio_pan
		$txtconsulta .= " , "  	. $object->getLineProperty('L_IMPORTE_EXENTO', $i)  ;	 		# importe exento
		$txtconsulta .= " ,0.00 "  ;	 														# importe gravado
		$txtconsulta .= " , '"  	. $object->getProperty('L_TCOMP_IN_C') . "'" ; 				# tcomp_in_c
		$txtconsulta .= " , '"  	. $object->getProperty('COD_CLASIF') . "'" ; 				# COD_CLASIF
		##$txtconsulta .= " , '"  	. $object->getProperty('L_UMC') . "'" ; 				# Id_medida_compra
		$txtconsulta .= " ) " ;  
		
		$Std::Config::debugging_digikol->ShowOnDebug('insert de renglones: ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
			
		if ( $result )
			{ return $result;}
		my $importe = 	$object->getProperty('IMPORTEDEBE') + $object->getLineProperty('L_IMP_NETO_P', $i);
		$object->setProperty('IMPORTEDEBE',  $importe );	
	}
	return $result;
}


sub existeFactura() {
	my $object			= shift;
	
    
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $result = "";

	$queryst.="SELECT 'Y' as existe , RG_3685_COMPROBANTE_COMPRAS ";
	$queryst.=" FROM ";
	$queryst.=  $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobantescpa;
	$queryst.=" WHERE T_COMP	 = '" . $object->getProperty('T_COMP') . "' ";
	$queryst.="   AND N_COMP 	 =  '" . $object->getProperty('N_COMP') . "' ";
	$queryst.="   AND COD_PROVEE = '" . $object->getProperty('COD_PROVEE') . "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Existe esta nota de credito ??? : ' . $queryst . " --- "  . '<br>');
	my $existe_rec 			= $query->queryrecord($queryst);
	
	if (! $existe_rec->{'existe'})
		{ return 0;}
	
	if ( $existe_rec->{'RG_3685_COMPROBANTE_COMPRAS'} ne $object->getProperty('RG_3685_COMPROBANTE_COMPRAS')) 
	{
		my $v_comp = $object->getProperty('N_COMP');
		$v_comp =~ tr/A-Z/a-z/;
			
		$queryst ="SELECT 'Y' existe ";
		$queryst.=" FROM ";
		$queryst.= $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobantescpa;
		$queryst.=" WHERE T_COMP	 					= '" . $object->getProperty('T_COMP') . "' ";
		$queryst.="   AND N_COMP 	 					=  '" . $v_comp . "' ";
		$queryst.="   AND COD_PROVEE 					= '" . $object->getProperty('COD_PROVEE') . "' ";
		$queryst.="   AND RG_3685_COMPROBANTE_COMPRAS 	= '" . $object->getProperty('RG_3685_COMPROBANTE_COMPRAS') . "' ";
	
		$Std::Config::debugging_digikol->ShowOnDebug('Existe esta factura con igual código de compras? : ' . $queryst . " --- "  . '<br>');
		my $existe_rec 			= $query->queryrecord($queryst);
		
		if ( !$existe_rec->{'existe'} ) 
		{
			### cambio la letra a minuscula
			$object->setProperty('N_COMP', $v_comp);
			$Std::Config::debugging_digikol->ShowOnDebug('Nro comp  : ' . $object->getProperty('N_COMP') . " --- "  . '<br>');
			return 0;
		} 		
	}
	
	return 1 ;
	
}

sub calculoFechaFactura {

		my $object			= shift;
		my $fecha_emision	= shift;
		
		my $fecha_factura 		= Std::Fecha->new($fecha_emision);
		my $fecha_contable;		
		
		if ( $fecha_factura ){
		 ## NUEVO
			#my $fechaaux = Std::Fecha->new();
			#my $queryst = "SELECT " . $fechaaux->getSqlServerSelect('fecha_cierre', 'fecha_cierre') . "  FROM dbo.GetParametrosCompra() ";
		## NUEVO	
		my $queryst = "";
		
		if ( $object->getProperty('id_sucursal')  ne 1 )
			{	 $queryst = "SELECT convert(char(10), cierre_con, 111)  as fecha_cierre FROM "  . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaparametroscpa; } 
		else 	
			{ $queryst = "SELECT fecha_cierre FROM dbo.GetParametrosCompra() ";} 
			
			my $queryfechacierre	= Std::Query->new($object->{'CONEXION'});
			my $fechac_rec 			= $queryfechacierre->queryrecord($queryst);
			my $fecha_cierre		= Std::Fecha->new($fechac_rec->{'fecha_cierre'}, '%Y-%m-%d');
		
			##$Std::Config::debugging_digikol->ShowOnDebug('FECHA CIERRE CONTABLE: ' . $fecha_cierre->getFecha('DB') . '<br>');
			###$Std::Config::debugging_digikol->ShowOnDebug('FECHA FACTURA EMISION : ' . $fecha_factura->getFecha() . '<br>');
			if ( $fecha_factura->compara($fecha_cierre, '<=' ) ){
				# Si la fecha es inferior a la fecha de cierre del modulo contable le sumo un día y esa fecha será la fecha de la factura, asi como la contable.
				my $fecha_nueva = $fecha_cierre->sumodias(1);
				$fecha_factura = $fecha_nueva;
				###$Std::Config::debugging_digikol->ShowOnDebug('La nueva fecha de la factura es : ' . $fecha_factura->getFecha() . '<br>');
			}
		}
		
		$fecha_contable = $fecha_factura;
			
		return ($fecha_contable, $fecha_factura);
		
}

sub getNextIdComprobanteInternoFactura {
	my $object	= shift;
		
   
   my $queryncomp	= Std::Query->new($object->{'CONEXION'});
   my $queryst = ""; 
      
   if ( $object->getProperty('id_sucursal') eq 1 || $object->getProperty('id_sucursal') eq 7 || $object->getProperty('id_sucursal') eq 8 )
   {
	   $queryst .= 'DECLARE @vnint table ( '; 
	   $queryst .= '  PROX_N_INT nvarchar(max)); ';
	   $queryst .= 'UPDATE ' . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaparametroscpa;
	   $queryst .= ' SET   PROX_N_INT = PROX_N_INT + 1 ';
	   $queryst .= ' OUTPUT deleted.PROX_N_INT INTO @vnint  ; ';
	   $queryst .= ' SELECT PROX_N_INT  FROM @vnint; ';
    } else {
	   $queryst .= 'DECLARE @vnint table ( '; 
	   $queryst .= "  PROX_N_INT nvarchar(max)); ";
	   $queryst .= " UPDATE " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaproximonro;
	   $queryst .= " SET   PROXIMO_NUMERO = PROXIMO_NUMERO + 1 ";
	   $queryst .= ' OUTPUT deleted.PROXIMO_NUMERO INTO @vnint  ';
	   $queryst .= " WHERE  CAMPO = 'PROX_N_INT' AND TABLA = 'CPA10'; ";
	   $queryst .= ' SELECT PROX_N_INT  FROM @vnint; ';
		
	}
	  
	
   # Obtengo el ultimo numero utilizado 
   my $ncomp_rec 	= $queryncomp->queryrecord($queryst);
  
   $Std::Config::debugging_digikol->ShowOnDebug('PROX_N_INT: ' .  $ncomp_rec->{'PROX_N_INT'} . " --- "  . '<br>');    
   #
   # Valido si esta utilizado
   #
   my $ncomp_cpa =""; 
   my $prox_n_int = $ncomp_rec->{'PROX_N_INT'}; 
   # ASIGNO un valor para que ingrese por primera vez al while una vez que falle 
   # la consulta queda en null y sale del while
   my $ncomp_in_c = 999999; 
   while  ($ncomp_in_c) {
       $queryst  = ' SELECT NCOMP_IN_C ';
	   $queryst .= ' FROM ' . $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobantescpa;
	   $queryst .= ' WHERE  NCOMP_IN_C = ' .  $prox_n_int;

	   # Obtengo el ultimo numero utilizado 
	   $ncomp_cpa 	= $queryncomp->queryrecord($queryst);
  
	   $Std::Config::debugging_digikol->ShowOnDebug('NCOMP_IN_C: ' .  $ncomp_cpa->{'NCOMP_IN_C'} . " --- "  . '<br>');    

       $ncomp_in_c = $ncomp_cpa->{'NCOMP_IN_C'} ; 
       $prox_n_int++; 
	   
   }
   ## tengo que descontar el uno porque sino el ++ de dentro del while saltearia un valor
   $prox_n_int--; 
   
   my $result = "";
   # Si el nro obtenido en parametros es menor que el numero de la transaccion 
   # se debe actualizar la tabla de parametros
    
	if ($prox_n_int > $ncomp_rec->{'PROX_N_INT'} ) 
	{
		if ( $object->getProperty('id_sucursal') eq 1 || $object->getProperty('id_sucursal') eq 7 || $object->getProperty('id_sucursal') eq 8 )
		{
		   $queryst  = 'UPDATE ' . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaparametroscpa;
		   $queryst .= ' SET   PROX_N_INT =  ' . $prox_n_int . ' + 1 ';
		} else {
		   $queryst  = ' UPDATE ' . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaproximonro;
		   $queryst .= ' SET   PROXIMO_NUMERO =  ' . $prox_n_int . ' + 1 ';
		   $queryst .= " WHERE TABLA  = 'CPA10' AND CAMPO = 'PROX_N_INT' ";
		}
		$Std::Config::debugging_digikol->ShowOnDebug('ACTUALIZO PROX NCOMP_IN_C: ' .  $queryst . " --- "  . '<br>');  	
	   # Obtengo el ultimo numero utilizado 
	   $result 	= $queryncomp->ejecutatran($queryst);
   }
   
   return ($result, $prox_n_int);
		
}

sub getIdComprobanteInternoStock {
		my $object	= shift;
		
		my $queryst 		= "SELECT RIGHT('00000000' + CONVERT(VARCHAR,max( ncomp_in_s) + 1), 8)PROX_S_INT 
								FROM " . $object->getProperty('sucursal_dblink') . 
								$Tango::Config::tablacabmovstock . 
								" WHERE TCOMP_IN_S = 'FS'";
								
		my $queryncomp		= Std::Query->new($object->{'CONEXION'});
		my $ncomp_rec 		= $queryncomp->queryrecord($queryst);
		
		if (!$ncomp_rec->{'PROX_S_INT'})
			{ return '00000001';}
		else 	
			{return $ncomp_rec->{'PROX_S_INT'};}
}


sub updateCCProveedor {
	my $object	= shift;
	
	$Std::Config::debugging_digikol->ShowOnDebug('PROVEEDOR A ACTUALIZAR: ' . $object->getProperty('COD_PROVEE') . " --- "  . '<br>');
	my $queryst 	 = "  UPDATE " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaproveedores;
	$queryst 		.=	"  SET  [SALDO_CC] 			= [SALDO_CC] 			- " .  $object->getProperty('IMPORTE_TO') .
						   " ,  [SALDO_CC_UNIDADES] = [SALDO_CC_UNIDADES] 	- " .  $object->getProperty('UNIDADES') .
						" WHERE COD_PROVEE ='" . $object->getProperty('COD_PROVEE') . "' ";
	$Std::Config::debugging_digikol->ShowOnDebug('update proveedor: ' . $queryst . " --- "  . '<br>');
	my $queryncomp		= Std::Query->new($object->{'CONEXION'});
			
	return $queryncomp->ejecutatran($queryst);
}

sub updateRenglonOC {
	my $object	= shift;
	
	my $queryncomp		= Std::Query->new($object->{'CONEXION'});
	## CPA36
	my $queryst_base	= " UPDATE " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaitems_oc;  
	$queryst_base	   .= " SET   can_pendie = can_pendie - 1  , can_recibi = can_recibi + 1  " ;
	my $queryst			= "";
	my $result          = ""; 
    for ( my $i = 1; $i <= $object->getMaxLine(); $i++) {

		my $v_oc 	= $object->getLineProperty('L_N_ORDEN_CO', $i);
		my $v_rengl = $object->getLineProperty('L_N_RENGL_OC', $i);
		$queryst	= $queryst_base  . " WHERE N_ORDEN_CO = '" . $v_oc  . "' "
						.   " AND N_RENGL_OC = "   . $v_rengl  . " ";
		$Std::Config::debugging_digikol->ShowOnDebug('update OC : ' . $queryst .  ' <br>');
		$result     = $queryncomp->ejecutatran($queryst); 
		if ($result ) {
			return $result; 
		}
	}
	return $result; 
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
	$queryst.="   AND N_COMP 	 	=  '" 	. 	$object->getProperty('N_COMP') . "' COLLATE Latin1_General_100_CS_AS ";
	$queryst.="   AND COD_PROVEE 	= '"	. 	$object->getProperty('COD_PROVEE') . "' ";
	$queryst.="   AND id_sucursal 	= '" 	. 	$object->getProperty('id_sucursal') . "' ";
	
	
	$Std::Config::debugging_digikol->ShowOnDebug('Existe imagen ??? : ' . $queryst . " --- "  . '<br>');
	my $existe_rec 			= $query->queryrecord($queryst);
	
	if ( !$existe_rec->{'id_imagen'} )
	{
	
		$queryst ="SELECT id_imagen ";
		$queryst.=" FROM ";
		$queryst.="  isa_comprobantes.dbo.cmp_comprobantes c";
		$queryst.=" WHERE c.tipo_comp		= '" 	. 	$object->getProperty('T_COMP') . "' ";
		$queryst.="   AND c.nro_comp 	 	= '" 	. 	$object->getProperty('N_COMP') . "' ";
		$queryst.="   AND c.cod_provee 		= '"	. 	$object->getProperty('COD_PROVEE') . "' ";
			
		$Std::Config::debugging_digikol->ShowOnDebug('Existe imagen en comprobantes ??? : ' . $queryst . " --- "  . '<br>');
		$existe_rec 			= $query->queryrecord($queryst);
		
	}
	
	return $existe_rec->{'id_imagen'} ;
}

sub getBotonera() {
	my $object 			= shift;
	my $tipo			= shift;
	my $permisos		= shift;
	my $programa		= shift;
	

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
	
	### Seteo imagen para el boton Reclamo
	my $tagimgreclamo	= Std::HTMLObject->new();
	$tagimgreclamo->setproperty('tipo','img');
	$tagimgreclamo->setproperty('name','img_delete');
	$tagimgreclamo->setproperty('alt','Crear Reclamo');

	### Seteo imagen para el boton Desaprobar
	my $tagimgdesaprobar	= Std::HTMLObject->new();
	$tagimgdesaprobar->setproperty('tipo','img');
	$tagimgdesaprobar->setproperty('name','img_desaprobar');
	$tagimgdesaprobar->setproperty('alt','Desaprobar');
	
	### Seteo imagen para el boton Reclamo Inhabilitado
	my $tagimgreclamoinhab	= Std::HTMLObject->new();
	$tagimgreclamoinhab->setproperty('tipo','img');
	$tagimgreclamoinhab->setproperty('name','img_delete_inhab');
	$tagimgreclamoinhab->setproperty('alt','No puede crear el reclamo');

	### Seteo imagen para el boton quitar Reclamo
	my $tagimgquitarreclamo	= Std::HTMLObject->new();
	$tagimgquitarreclamo->setproperty('tipo','img');
	$tagimgquitarreclamo->setproperty('name','img_quitar');
	$tagimgquitarreclamo->setproperty('alt','Cancelar Reclamo');										  
	my $atributos=undef;
	if ($tipo eq "GRANDE")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';
			$tagimgreclamo->setproperty('src',$Std::Theme::botonreclamogde);
			$tagimgreclamoinhab->setproperty('src',$Std::Theme::botonareclamogdeinhab);
			$tagimgquitarreclamo->setproperty('src',$Std::Theme::botonquitarreclamo);																
			$tagimgview->setproperty('src',$Std::Theme::botonconsultargde);
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';
			$tagimgreclamo->setproperty('src',$Std::Theme::botonreclamo);
			$tagimgreclamoinhab->setproperty('src',$Std::Theme::botonareclamoinhab);
			$tagimgquitarreclamo->setproperty('src',$Std::Theme::botonquitarreclamo);																
			$tagimgdesaprobar->setproperty('src',$Std::Theme::botondesaprobar);
			$tagimgview->setproperty('src',		$Std::Theme::botonfacturaasociadaOC);
			$tagimgviewinhab->setproperty('src',$Std::Theme::botonfacturaasociadaOCinhab);
		}

	$tagimgreclamo->setproperty('atributos',$atributos);
	$tagimgreclamoinhab->setproperty('atributos',$atributos);
	$tagimgquitarreclamo->setproperty('atributos',$atributos);													   
	$tagimgdesaprobar->setproperty('atributos',$atributos);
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
	if ( $object->getProperty('id_sucursal') eq 1  or $object->getProperty('id_sucursal') eq 7)
	{
		my $new_path = Ope::Documento->getImgRouteView($id_imagen);
		$linktag->setproperty('href',  $new_path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 2)
	{
		$link_href = $Ope::Config::dirimagenes_uk . "/" . $id_imagen . "." . $Ope::Config::ext_img;
		if (-e $link_href) {
			$path = $link_href;
		} else {
			$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_uk . '/' .  $id_imagen . "." . $Ope::Config::ext_img;
		}
		$linktag->setproperty('href',  $path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 10)
	{
		$link_href = $Ope::Config::dirimagenes_ush . "/" . $id_imagen . "." . $Ope::Config::ext_img;
		if (-e $link_href) {
			$path = $link_href;
		}
		$linktag->setproperty('href',  $path ) ;												 
	}elsif 	( $object->getProperty('id_sucursal') eq 3 or $object->getProperty('id_sucursal') eq 8 )
	{
		$link_href = $Ope::Config::dirimagenes_uy . "/" . $id_imagen . "." . $Ope::Config::ext_img;
		if (-e $link_href) {
			$path = $link_href;
		} else {
			$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_uy . '/' .  $id_imagen . "." . $Ope::Config::ext_img;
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
	
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','reclamar');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);															   
	if ( $programa ne 'lispagos')
	{
		
		if ( $object->getProperty('ESTADO_AUT') ne 'A' )
		{
			# Armo celda de Reclamo
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkdelete');
			$linktag->setproperty('href', "javascript:reclama('" . $object->getProperty('T_COMP') . '-' . 
															  $object->getProperty('N_COMP')  . "','" . 
							$Ope::Config::cgicargarcomprobantes . '?action=cargar_reclamo&programa='.$programa.'&id_sucursal=' . 
							$object->getProperty('id_sucursal') . 	"&tcomp=" 		. $object->getProperty('T_COMP') . 
																	"&ncomp=" 		. $object->getProperty('N_COMP') .
																	"&cod_provee=" 	. $object->getProperty('COD_PROVEE') . "');");
			$linktag->setproperty('content',$tagimgreclamo->gethtml());					
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);
		
			
			if ( $object->getProperty('ESTADO_AUT') ne 'R' and $object->getProperty('ESTADO') ne 'IMP' and $object->getProperty('ESTADO') ne 'CAN'){
				$tag->setproperty('content', $linktag->gethtml());
			} elsif ( $object->getProperty('ESTADO_AUT') eq 'R')  { 
			
			if ($programa ne 'lisfacsproveexope' and $programa ne 'liscomprobantes'){

				# Armo celda de Reclamo
				my $linktag = Std::HTMLObject->new();
				$linktag->setproperty('tipo', 'link');
				$linktag->setproperty('name', 'linkdelete');
				$linktag->setproperty('href', "javascript:reclama_delete('" . $object->getProperty('T_COMP') . '-' . 
				$object->getProperty('N_COMP')  . "','" . 
				$Ope::Config::cgicargarcomprobantes . '?action=cargar_reclamo&programa='.$programa.'&id_sucursal=' . 
				$object->getProperty('id_sucursal') . 	"&tcomp=" 		. $object->getProperty('T_COMP') . 
																"&ncomp=" 		. $object->getProperty('N_COMP') ."&desreclamar=1&cod_provee=" 	. $object->getProperty('COD_PROVEE') . "&nro_operacion=" 	. $object->getProperty('COD_CLASIF') . "');");
																
				
				$linktag->setproperty('content',$tagimgquitarreclamo->gethtml());					
				my $atributos=undef;
				$linktag->setproperty('atributos',$atributos);
				$tag->setproperty('content', $linktag->gethtml());
			}else{
				# Armo celda de Reclamo
					my $linktag = Std::HTMLObject->new();
					$linktag->setproperty('tipo', 'link');
					$linktag->setproperty('name', 'linkdelete');
					$linktag->setproperty('href', "javascript:advertencia_reclamos();");
																
				
				$linktag->setproperty('content',$tagimgquitarreclamo->gethtml());					
				my $atributos=undef;
				$linktag->setproperty('atributos',$atributos);
				$tag->setproperty('content', $linktag->gethtml());
			}				
				
			} else {
				$tag->setproperty('content',$tagimgreclamoinhab->gethtml());
			}
			
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$txt_botonera.=$tag->gethtml();
		} 
		else {

			if ($programa eq 'aprobaciones') {
				# Armo celda de Desaprobar
				my $linktag = Std::HTMLObject->new();
				$linktag->setproperty('tipo', 'link');
				$linktag->setproperty('name', 'linkdelete');
				$linktag->setproperty('href', "javascript:desaprobar('" . 	$object->getProperty('T_COMP') . '-' . 
																			$object->getProperty('N_COMP')  . "','" . 
									$Ope::Config::cgiaprobaciones . '?action=desaprobar&id_sucursal=' . 
												$object->getProperty('id_sucursal') . 	"&tipocomp=" 	  . 
												$object->getProperty('T_COMP') . 		"&nro=" 	  . 
												$object->getProperty('N_COMP') .		"&cod_provee=" 	. 
												$object->getProperty('COD_PROVEE') . "');");
				$linktag->setproperty('content',$tagimgdesaprobar->gethtml());					
				my $atributos=undef;
				$linktag->setproperty('atributos',$atributos);
  
			
				
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','desaprobar');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $linktag->gethtml());
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$txt_botonera.=$tag->gethtml();	
			} else {
				
				$tag->setproperty('content',$tagimgreclamoinhab->gethtml());
				$txt_botonera.=$tag->gethtml();
			}
		}
	}

	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}
sub  esProveedorAutorizado { 

	my $object	= shift;
	
	
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );

	$queryst.="SELECT '1' existe ";
	$queryst.=" FROM isa_proveedores_autorizados ";
	$queryst.=" WHERE id_sucursal	 = " . $object->getProperty('id_sucursal') . " ";
	$queryst.="   AND cod_provee     = '" . $object->getProperty('COD_PROVEE') . "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Consulta de provee autorizado ??? : ' . $queryst . " --- "  . '<br>');
	my $existe_rec 			= $query->queryrecord($queryst);
	
	if (  $existe_rec->{'existe'} ) 
		{		return 1;	}
	else 
		{		return 0;	}
	
}
sub aprobar {
	
	my $object = shift; 
		
	my $result 			= "";
	my $error 			= 'N'	;
	
	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $object->getProperty('id_sucursal'));
	
	$Std::Config::debugging_digikol->ShowOnDebug('Begin transaccion <br>');
	my $query	= Std::Query->new($object->{'CONEXION'});		
	$query->inittran(); 
			
	#  INSERT de la Cabecera
	$Std::Config::debugging_digikol->ShowOnDebug('Creo registro de auditoria ....<br>' );
	$result = $object->graboAuditoriaAprobacion($sucursal_aux);
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló registro de auditoria de aprobación.....<br>');
		$query->rollbacktran(); 
		return $result;
	}
	
	$Std::Config::debugging_digikol->ShowOnDebug('Sigo....modifico el renglon de la oc ....<br>');
	$result = $object->updateFactura($sucursal_aux);
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló modificacion del renglon de la oc .....<br>');
		$query->rollbacktran(); 
		return $result;
	}
	
	$Std::Config::debugging_digikol->ShowOnDebug('Sigo....modifico el renglon de la oc ....<br>');
	$result = $object->generarLogAprobaciones();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló modificacion del renglon de la oc .....<br>');
		$query->rollbacktran(); 
		return $result;
	}
	
	# Si llego hasta aca es por que pudo grabar toda la informacion
	####$query->rollbacktran(); 

	$query->committran(); 

	return $result;	
	
}

sub desaprobar {
	
	my $object = shift; 
		
	my $result 			= "";
	my $error 			= 'N'	;
	
	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $object->getProperty('id_sucursal'));
	
	$Std::Config::debugging_digikol->ShowOnDebug('Begin transaccion <br>');
	my $query	= Std::Query->new($object->{'CONEXION'});		
	$query->inittran(); 
			
	#  INSERT de la Cabecera
	$Std::Config::debugging_digikol->ShowOnDebug('Creo registro de auditoria ....<br>' );
	$result = $object->borroAuditoriaAprobacion($sucursal_aux);
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló registro de auditoria de aprobación.....<br>');
		$query->rollbacktran(); 
		return $result;
	}
	
	$Std::Config::debugging_digikol->ShowOnDebug('Sigo....modifico el renglon de la oc ....<br>');
	$result = $object->updateFactura($sucursal_aux, 'D');
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló modificacion del renglon de la oc .....<br>');
		$query->rollbacktran(); 
		return $result;
	}
	
	$Std::Config::debugging_digikol->ShowOnDebug('Sigo....modifico el renglon de la oc ....<br>');
	$result = $object->generarLogAprobaciones('D');
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló modificacion del renglon de la oc .....<br>');
		$query->rollbacktran(); 
		return $result;
	}
	
	# Si llego hasta aca es por que pudo grabar toda la informacion
	###$query->rollbacktran(); 

	$query->committran(); 

	return $result;	
	
}

sub borroAuditoriaAprobacion {
	my $object			= shift;
	my $sucursal_aux 	= shift;
	
	
	## Continuo insertando el registro de auditoria de la aprobación.
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	
	my $txtconsulta = " DELETE  " ;
	$txtconsulta .= " FROM "  . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaauditaprob ; 
    $txtconsulta .= " WHERE 1=1 ";
	$txtconsulta .= "	AND COD_PROVEE 	='" . 	$object->getProperty('COD_PROVEE') . "'";	
	$txtconsulta .= "  AND N_COMP 		='" 	. 	$object->getProperty('N_COMP') . "'";	
	$txtconsulta .= "  AND T_COMP		='" 	. 	$object->getProperty('T_COMP') . "'";	
	
	$Std::Config::debugging_digikol->ShowOnDebug('FACTURA.pm -->borroAuditoriaAprobacion: ' . $txtconsulta . " --- "  . '<br>');
	my $result = $query->ejecutatran($txtconsulta);
	
	return $result;

}

sub generarLogAprobaciones {
	
	my $object	= shift;
	my $accion	= shift;
	
	#=======================================
	# Grabo Log 
	#=======================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $result		= "";
	my $descrip_mov = "APROBADO";
		
	if ( $accion eq 'D')
	{
		 $descrip_mov = "DESAPROBADO";
	}
	
    my $txtconsulta  = "" ;
    $txtconsulta  .= "INSERT INTO isa_log_comp_modificaciones "; 
    $txtconsulta  .= "(id_sucursal, t_comp,n_comp,cod_provee,usuario, fecha_modificacion, movimiento)"; 
    $txtconsulta  .= " VALUES ("; 
	$txtconsulta  .= "'"	.	$object->getProperty('id_sucursal') . "'";
	$txtconsulta  .= ", '"	.	$object->getProperty('T_COMP') . "'";
    $txtconsulta  .= ", '"	.	$object->getProperty('N_COMP') . "'";
	$txtconsulta  .= ", '"	.	$object->getProperty('COD_PROVEE') . "'";
    $txtconsulta  .= ", '"	.	$object->getProperty('USUARIO_MODIF') . "'";
	$txtconsulta .= " ,  " 	. 'getdate()'					 	. "  ";
    $txtconsulta  .= ", '"  .   $descrip_mov . "')";  	#
	
	$Std::Config::debugging_digikol->ShowOnDebug('Grabo Log Movimiento: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	return $result;

}



sub graboAuditoriaAprobacion {
	my $object       	= shift;
	my $sucursal_aux	= shift;

	#=======================================
	# Grabo Registro de Auditoria
	#=======================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $result		= "";
	my $txtconsulta = "";
	my $importe_aut	= 0.00;
	
	my $obj_hora  = Std::Hora->new();  #Incializo Objeto fecha con Hora Actual
	
	### Primero valido que ya no haya sido aprobado anteriormente
	$txtconsulta =" SELECT 'Y' existe ";
	$txtconsulta.=" FROM ";
	$txtconsulta.= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaauditaprob;
	$txtconsulta.=" WHERE T_COMP	 = '" . $object->getProperty('T_COMP') . "' ";
	$txtconsulta.="   AND N_COMP 	 = '" . $object->getProperty('N_COMP') . "' ";
	$txtconsulta.="   AND COD_PROVEE = '" . $object->getProperty('COD_PROVEE') . "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Existe aprobación ??? : ' . $txtconsulta . " --- "  . '<br>');
	my $existe_rec 			= $query->queryrecord($txtconsulta);
	
	if ( $existe_rec->{'existe'} )
	{
		return " Este comprobante ya a sido aprobado ";
	}		
	
	## Continuo insertando el registro de auditoria de la aprobación.
	
	$txtconsulta = "INSERT INTO " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaauditaprob ;
	$txtconsulta .= " ([COD_PROVEE] ,[ESTADO_AUT] ,[FECHA_AUT] ,[FECHA_VTO] ,[FILLER]  ,[HORA_AUT], ";
    $txtconsulta .= " [IMPORT_AUT]  ,[MONEDA_AUT] ,[N_COMP]    ,[T_COMP]    ,[USUARIO] " ; 
	$txtconsulta .= " )VALUES";
	$txtconsulta .= "	( ";
	$txtconsulta .= " '" 	. 	$object->getProperty('COD_PROVEE') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('ESTADO_AUT') . "'";	
	$txtconsulta .= ", convert(date, GETDATE()) ";	
	$txtconsulta .= ", convert(date, '" 	. 	$object->getProperty('FECHA_VTO')  . "') ";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('FILLER') . "'";	
	$txtconsulta .= ", '" 	. 	$obj_hora->getHora('%H%M') . "'";	
	$txtconsulta .= ", " 	. 	$object->getProperty('IMPORTE_TO');	
	$txtconsulta .= ", '" 	. 	$object->getProperty('MONEDA_AUT') . "'" ;	
	$txtconsulta .= ", '" 	. 	$object->getProperty('N_COMP') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('T_COMP') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('USUARIO_AUT') . "' ) ";	
	
	$Std::Config::debugging_digikol->ShowOnDebug('FACTURA.pm -->graboAuditoriaAprobación: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	return $result;
}	

sub updateFactura {

	my $object 			= shift;
	my $sucursal_aux	= shift;
	my $tipo			= shift;
	
	my $estado			= "A";
		
	if ( $tipo eq 'D')
	{
		$estado = "";
	}
		
	my $queryst 	 = " UPDATE " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacomprobantescpa;
	$queryst 		.=	" SET Estado_Aut = '" . $estado . "' " .
						  " WHERE COD_PROVEE ='" . $object->getProperty('COD_PROVEE') . "' " . 
						  "   AND T_COMP = '" .  $object->getProperty('T_COMP') . "' " .
						  "   AND N_COMP = '" .  $object->getProperty('N_COMP') . "' ";						  
						  
	$Std::Config::debugging_digikol->ShowOnDebug('Factura.pm --> update comprobante: ' . $queryst . " --- "  . '<br>');
	my $queryncomp		= Std::Query->new($object->{'CONEXION'});
			
	return $queryncomp->ejecutatran($queryst);
}

sub getTotalIIBB {
	my $object	= shift;
	
	
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	
	## Solo sirve para Argentina.
	$queryst.="	SELECT SUM ( importe ) as imp_ibb " ;
	$queryst.=" FROM " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaotrosimpuestos . " oi ";
	$queryst.="   ,isa_plan_cuentas_tango pc , isa_modelos_asientos_tango ma";
	$queryst.=" WHERE pc.cod_agrupa = 'IB' ";
	$queryst.="   AND pc.cod_cta = ma.cod_cuenta ";
	$queryst.="   AND pc.cod_cta = ma.cod_cuenta ";
	$queryst.="   AND oi.NCOMP_IN_C =  " . $object->getProperty('NCOMP_IN_C');
	$queryst.="   AND oi.TCOMP_IN_C =  '" . $object->getProperty('TCOMP_IN_C') . "' ";
	$queryst.="   AND oi.COD_PROVEE =  '" . $object->getProperty('COD_PROVEE') . "' ";
	$queryst.="   AND oi.COD_IMPUES =  ma.debe ";
	$queryst.="   AND ma.TIPO_ASIEN =  '01' ";
	$Std::Config::debugging_digikol->ShowOnDebug('Factura.pm --> getTotalIIBB --> ' . $queryst . " --- "  . '<br>');
	my $existe_rec 			= $query->queryrecord($queryst);
	
	return $existe_rec->{'imp_ibb'} ;

}


sub getTotalIVA {
	my $object	= shift;
	
	
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	
	## Solo sirve para Argentina.
	$queryst.="	SELECT SUM ( importe ) as imp_iva " ;
	$queryst.=" FROM " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaotrosimpuestos . " oi ";
	$queryst.=" WHERE oi.COD_IMPUES = '56' ";
	$queryst.="   AND oi.NCOMP_IN_C =  "  . $object->getProperty('NCOMP_IN_C');
	$queryst.="   AND oi.TCOMP_IN_C =  '" . $object->getProperty('TCOMP_IN_C') . "' ";
	$queryst.="   AND oi.COD_PROVEE =  '" . $object->getProperty('COD_PROVEE') . "' ";
	$Std::Config::debugging_digikol->ShowOnDebug('Factura.pm --> getTotalIVA --> ' . $queryst . " --- "  . '<br>');
	my $existe_rec 			= $query->queryrecord($queryst);
	
	return $existe_rec->{'imp_iva'} ;

}


sub equal {
    my ($A, $B, $dp) = @_;

    return sprintf("%.${dp}g", $A) eq sprintf("%.${dp}g", $B);
}
1;
