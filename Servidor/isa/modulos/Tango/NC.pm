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
package Tango::NC;
use strict;

use Sys::Hostname;
use Ope::TipoCambio;
use Ope::Articulo;
use Ope::Operacion;
use Ope::Buque;
use Std::Fecha;
use Std::Hora;
use Crm::Reclamo;
use PDF::API2;
use PDF::Table;
use Number::Format;
use constant mm => 25.4 / 72;			   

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
		$object->getDatosNC($id_sucursal, $t_comp, $n_comp, $cod_provee);
	}
	else {
		$object->inicializoNC();
	}

	return $object;
}

sub getDatosNC() {
	my $object			= shift;
	my $id_sucursal		= shift;
	my $t_comp			= shift;
	my $n_comp			= shift;
	my $cod_provee		= shift;
	
	
	my $fechaaux = Std::Fecha->new();
	
	
	
    
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	
	my $sucursal_aux	= Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal);
	$queryst.="SELECT ID_CPA04, COD_CLASIF, COD_PROVEE, T_COMP, N_COMP, TCOMP_IN_C, NCOMP_IN_C,  ";
	$queryst.= $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.= $fechaaux->getSqlServerSelect('FECHA_VTO', 'FECHA__VTO') . ", ";
	$queryst.=" MON_CTE, UNIDADES, IMPORTE_TO, ESTADO, ESTADO_AUT ";
	$queryst.=" FROM ";
	$queryst.= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacomprobantescpa;
	$queryst.=" WHERE T_COMP	 = '" 	. $t_comp 		. "' ";
	$queryst.="   AND N_COMP 	 =  '" 	. $n_comp 		. "' ";
	$queryst.="   AND COD_PROVEE = '" 	. $cod_provee 	. "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('NC.pm --> getDatosNC : ' . $queryst . " --- "  . '<br>');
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
	$object->setProperty('ESTADO'			, $comprec->{'ESTADO'});
	$object->setProperty('ID_CPA04'			, $comprec->{'ID_CPA04'});
	
	
}	
# Se inicializa el objeto
sub inicializoNC {
	my $object = shift;

	my $obj_fecha = Std::Fecha->new(); #Incializo Objeto fecha con Fecha de Hoy
	my $obj_hora  = Std::Hora->new();  #Incializo Objeto fecha con Hora Actual

    $Std::Config::debugging_digikol->ShowOnDebug('inicializoNC <br>');

	my $obj_fecha_null = Std::Fecha->new('1800-01-01', '%Y-%m-%d');
	
	my $hostlocal = hostname;
	## Campos internos
	## Por ahora solo se crean N/Cs para Argentina. Seteo Sucursal.
	$object->setProperty('id_sucursal', 1);
	### CAMPOS TANGO
	$object->setProperty('ID_CPA04',	'NULL'); 		#  Identidad de la tabla de tango
	$object->setProperty('FILLER',	  		'');		#
	$object->setProperty('BARRA_FON',	  	0);			#  Está en 0 para todas las n/c  de proveedores de ISA
	$object->setProperty('CAI',	  			'');		# Nro. al  pie de las facturas. No lo ingresan.
	$object->setProperty('CAT_IVA',	  		'');		# lo completo en la clase al asignar el proveedor
	$object->setProperty('CITI_OPERA',	  	'E');		# Siempre exenta
	$object->setProperty('CITI_TIPO',	  	'B');		# Siempre es "B". Bienes desde el 25/06/2015
	$object->setProperty('COD_GASTO',	  	'');		#  No se usa en ISA
	$object->setProperty('COD_PROVEE',	  	'');		# COMPLETAR -- lo completo en la clase al asignar el proveedor
	$object->setProperty('COD_SECTOR',	  	'');		# COMPLETAR --  lo completo con el nro_ext_operacion
	$object->setProperty('COMP_AFIP',	  	0);			# 
	$object->setProperty('COND_COMPR',	  	3);			#  Condición de compra. Pago a 15 días.
	$object->setProperty('CONTABILIZ',	  	0);		#  
	$object->setProperty('CONTFISCAL',	  	0);		#  
	$object->setProperty('COTIZACION',	  	0.0);		#  COMPLETAR -- lo completo con la cotización ingresada
	$object->setProperty('DESPACHO',	  	'');		#  
	$object->setProperty('ESTADO',	  		'CTA');		#  
	$object->setProperty('ESTADO_STK',	  	'R');		#  
	$object->setProperty('FECHA_CONT',	  	'');		#  COMPLETAR -- Fecha contable
	###$object->setProperty('FECHA_EMIS',	  	'');		#  COMPLETAR -- Fecha emision
	$object->setProperty('FECHA_VTO',	  	$obj_fecha_null->getFecha('DB'));		#  Fecha vto nula
	$object->setProperty('IMPORTE_AN',	  	0);		#   -- Importe  1 
	$object->setProperty('IMPORTE_BO',	  	0);		#   -- Importe  2 
	$object->setProperty('IMPORTE_EX',	  	0);		#  COMPLETAR -- Importe  3 . Alguno de los tres tiene valor según si el importe está gravado o no.
	$object->setProperty('IMPORTE_FL',	  	0);			#  Importe  4 . Creo es que flete no??
	$object->setProperty('IMPORTE_IN',	  	0);		#   -- Importe  5 . 
	$object->setProperty('IMPORTE_NE',	  	0);		#   -- Importe  6 . 
	$object->setProperty('IMPORTE_TO',	  	0);		#  COMPLETAR -- Importe  7 . SIEMPRE EN PESOS   Alguno de estos últimos tres tiene valor si el importe está gravado
	$object->setProperty('INC_II',	  	0);		#  ???? SI INCLUYE IMPUESTOS INTERNOS (FALSO)
	$object->setProperty('INC_IVA',	  	0);		#  ????? SI INCLUYE IVA (CREO QUE ES FALSO,TENDRIA QUE VER LA BASE DE ISA)
	$object->setProperty('LEYENDA',	  	''),		# COMPLETAR -- Se graba unos datos el numero de op y el buque
	$object->setProperty('LOTE',	  	0);		
	$object->setProperty('MON_CTE',	  	'');		# COMPLETAR -- 0/1 según si es dolares o moneda local
	$object->setProperty('N_COMP',	  	'');		# COMPLETAR -- Se carga el numero del comprobante
	$object->setProperty('N_COMP_FON',	  	'');	# No se usa.
	$object->setProperty('NCOMP_IN_C',	  	0);	# COMPLETAR -- comprobante interno. Lo obtengo del la tabla de parametros
	$object->setProperty('PORC_BONIF',	  	0);	# Bonificacion...supuestamente no lo usan pero hay cargados distintos porcentajes.
	$object->setProperty('SUBT_EXENT',	  	0);	# COMPLETAR -- ????? ES EL IMPORTE EXENTO
	$object->setProperty('SUBT_GRAVA',	  	0);	#  -- ?????ES EL IMPORTE GRAVADO
	$object->setProperty('TIPO_ASIEN',	  	'');	# Asiento contable para las facturas remito
	$object->setProperty('TIPO_COMPR',	  	'C');	# Aparentemente el valor es siempre A ??
	$object->setProperty('TIPO_IMPOR',	  	'');	# Aparentemente el valor es siempre A ??
	$object->setProperty('T_COMP',	  		'N/C');		# Tipo de comprobante
	$object->setProperty('T_COMP_FON',	  	'');	# No se usa
	$object->setProperty('TCOMP_IN_C',	  	'CP');	#  Tipo de comprobante interno para las notas de credito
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
	$object->setProperty('HORA',	  	$obj_hora->getHora('%H%M%S'));  # hora ficticia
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
	$object->setProperty('ID_MODELO_ASIENTO_CP', 		5);
	$object->setProperty('HORA_INGRESO', 		$obj_hora->getHora('%H%M%S'));
	$object->setProperty('USUARIO_INGRESO', 		'ISA');
	$object->setProperty('TERMINAL_INGRESO', 		 $hostlocal);
	$object->setProperty('COD_CLASIF', 		 '');
	$object->setProperty('BO_TIPO_COMPRA', 		 '0');	### 
	$object->setProperty('BO_ES_COMBUSTIBLE', 	 '0');	### 
	$object->setProperty('CONVERSOR_CLAUSULA_DIFERENCIA_ESTADOS', 	 'N');	### 
	$object->setProperty('TALONARIO', 	 '0');	### 	
	# INICIALIZO VALORES DEFAULT PARA EL RENGLON DE LA NOTA DE CREDITO
	$object->setProperty('R_COD_CONCEP',   '032' ); 
	$object->setProperty('R_N_RENGL_C', 	1 );
	
	
	# INICIALIZO CONTADOR DE IMPORTE PARA ASIENTO DEL DEBE
	$object->setProperty('IMPORTEDEBE'				, 0 );
	$object->setProperty('A_COD_CUENTA_PERC'		, '');
	$object->setProperty('A_IMPORTE_IB'				, 0);
	$object->setProperty('A_IMPORTE_IVA_PERC'		, 0);
	$object->setProperty('A_COD_CUENTA_IVA_PERC'	, '');
    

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
		##$Std::Config::debugging_digikol->ShowOnDebug('Campo Factura a setear <br>' . $campo);
		(my $fecha_contable, my $fecha_factura) = $object->calculoFechaFactura($object->{$campo});
		$object->{'FECHA_CONT'} = $fecha_contable->getFecha('DB');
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
	my $object = shift;
	my $campo  = shift;
	my $linea   = shift; 
	my $valor  = shift;

	$object->{$campo}->{$linea} = $valor;
	return $object->{$campo}->{$linea};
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
	### Genero id de imagen
	if ( $object->getProperty('T_COMP') eq 'NCI')
	{
		$result = $object->generoID_imagen();
		if ($result) 
		{	
			$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..generar ID de imagen automático.....<br>');
			$query->rollbacktran(); 
			return ( 0, $result );
		}
	}	
	#  INSERT de la Cabecera
	$Std::Config::debugging_digikol->ShowOnDebug('Sigo...inserto cabecera ....<br>');
	# Seteo el Campo N_COMP_IN_C  con el numero
	$object->setProperty('NCOMP_IN_C', $v_ncomp_in_c);
	#Realizo Insert Cabecera 
	$result = $object->graboCabeceraNC();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló insert cabecera.....<br>');
		$query->rollbacktran(); 
		return ( 0, $result );
	}
	#  INSERT renglones
	$Std::Config::debugging_digikol->ShowOnDebug('Sigo...inserto renglon ....<br>');
	$result = $object->graboRenglonNC();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló insert renglon.....<br>');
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
	
	$Std::Config::debugging_digikol->ShowOnDebug('Sigo....inserto log de la creacion de la NC ....<br>');
	$result = $object->graboLogNC();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló insert log NC.....<br>');
		$query->rollbacktran(); 
		return ( 0, $result );
	}
		
	if ( $object->getProperty('T_COMP') eq 'NCI')
	{
		$result = $object->generoPDFCompInterno();
			
		if ($result) 
		{	
			$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló generación archivo pdf NCI.....<br>');
			$query->rollbacktran(); 
			return ( 0, $result );
		}
		
	}																								   
	# Si llego hasta aca es por que pudo grabar toda la informacion
	$query->committran(); 
	##$query->rollbacktran(); 
	
	return ($v_ncomp_in_c ,$result);	
	
}

sub graboClasificacionComprobantes 
{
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

sub graboLogNC {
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
	$txtconsulta  .= ",'"	.	$object->getProperty('T_COMP') . "'";
    $txtconsulta  .= ", '"	.	$object->getProperty('N_COMP') . "'";
	$txtconsulta  .= ", '"	.	$object->getProperty('COD_PROVEE') . "'";
    $txtconsulta  .= ", '"	.	$object->getProperty('LOG_USUARIO') . "'";
	$txtconsulta .= " ,  " 	. 'getdate()'					 	. "  ";
    $txtconsulta  .= ", 'ACTIVO' )";  	#
	
	$Std::Config::debugging_digikol->ShowOnDebug('gen log de insert del comprobante.: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	return $result;
	
}


sub graboAsientosContables {
	my $object	= shift;
		
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $result		= "";
	my $queryst 	= "";

	my $total_debe  = 0.0;
	my $total_haber = 0.0;
	
    $queryst  = "SELECT cod_cuenta " ;
    $queryst .= "  FROM " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablamodeloasientos;
    $queryst .= " WHERE tipo_asien = '10' " ;
    $queryst .= "   AND debe      = 'TO' " ;
   
	my $cta_debe_rec 	= $query->queryrecord($queryst);
	my $cta_debe 		= $cta_debe_rec->{'cod_cuenta'};
		
	
	## Cambio por tema de importe exento  - 17/10/2014
	if ($object->getProperty('MON_CTE') eq '0')
	{
		$total_debe		= $object->getProperty('UNIDADES')
	
	} else {
		$total_debe		= $object->getProperty('IMPORTE_TO');
	}		

    my $txtconsulta  = "" ;
    $txtconsulta  .= "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasientoscontables; 
    $txtconsulta  .= "([FILLER],[COD_CUENTA],[COD_PROVEE],[CONCEPTO]"; 
    $txtconsulta  .= ",[D_H],[IMPORTE],[NCOMP_IN_C],[N_RENGLON]";
    $txtconsulta  .= ",[TCOMP_IN_C],[VAL_CUENTA],[TIPO_ASIEN])"; 
    $txtconsulta  .= " VALUES ("; 
	$txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
    $txtconsulta  .= ", '"	.	$cta_debe . "'";
	$txtconsulta  .= ", '"	.	$object->getProperty('COD_PROVEE') . "'";
    $txtconsulta  .= ", ''";		#<CONCEPTO, varchar(30),>
    $txtconsulta  .= ", 'D'";						# <D_H, varchar(1),>
	###$txtconsulta  .= ", "	.	$object->getProperty('IMPORTE_EX') . "";
	$txtconsulta  .= ", "	.	$total_debe . "";
	$txtconsulta  .= ", "	.	$object->getProperty('NCOMP_IN_C') . "";
    $txtconsulta  .= ", 1"	;	# N_RENGLON
	$txtconsulta  .= ", '"	.	$object->getProperty('TCOMP_IN_C') . "'";
    $txtconsulta  .= ", ''"	;  	#VAL_CUENTA
    $txtconsulta  .= ", 'C'";  	#TIPO_ASIEN
    $txtconsulta  .= " )";  	#

	###$total_debe  = $object->getProperty('IMPORTE_EX'); 
	
	$Std::Config::debugging_digikol->ShowOnDebug('gen asiento debe: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	if ( $result )
		{ return $result;}

	$queryst  = " SELECT imputacion as cod_cuenta " ;
    $queryst .= " FROM " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaconceptos;
    $queryst .= " WHERE cod_concep = '" . $object->getProperty('R_COD_CONCEP') . "' ";
    
	my $cta_haber_rec 	= $query->queryrecord($queryst);
	my $cta_haber 		= $cta_haber_rec->{'cod_cuenta'};
		
    my $renglon = 2; 
	my $importe_debe_cta = $object->getProperty('IMPORTE_EX');
	
	# if ( $object->getProperty('A_COD_CUENTA_PERC'))
		# { $importe_debe_cta = $importe_debe_cta - $object->getProperty('A_IMPORTE_IB'); }
	
	# if ( $object->getProperty('A_COD_CUENTA_IVA_PERC') )
		# { $importe_debe_cta = $importe_debe_cta - $object->getProperty('A_IMPORTE_IVA_PERC') ;}
		
	$Std::Config::debugging_digikol->ShowOnDebug('importe_deb_cta' . $importe_debe_cta . '  ....<br>');
	
	$txtconsulta   = "";
	$txtconsulta  .= "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasientoscontables; 
	$txtconsulta  .= "([FILLER],[COD_CUENTA],[COD_PROVEE],[CONCEPTO]"; 
	$txtconsulta  .= ",[D_H],[IMPORTE],[NCOMP_IN_C],[N_RENGLON]";
	$txtconsulta  .= ",[TCOMP_IN_C],[VAL_CUENTA],[TIPO_ASIEN])"; 
	$txtconsulta  .= " VALUES ("; 
	$txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
	$txtconsulta  .= " , '"	.	$cta_haber_rec->{'cod_cuenta'} . "'";
	$txtconsulta  .= " , '"	.	$object->getProperty('COD_PROVEE') . "'";
	$txtconsulta  .= " , ''";		#<CONCEPTO, varchar(30),>
	$txtconsulta  .= " , 'H'";						# <D_H, varchar(1),>
	$txtconsulta  .= " , "	.	$importe_debe_cta . "";
	$txtconsulta  .= " , '"	.	$object->getProperty('NCOMP_IN_C') . "' ";
	$txtconsulta  .= " , '" .   $renglon . "' "	;  	#VAL_CUENTA
	$txtconsulta  .= " , '"	.	$object->getProperty('TCOMP_IN_C') . "'";
	$txtconsulta  .= " , ''"	;  	#VAL_CUENTA
	$txtconsulta  .= " , 'C'";  	#TIPO_ASIEN
	$txtconsulta  .= " )";  	#
	
	$Std::Config::debugging_digikol->ShowOnDebug('gen asientos debe: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	if ( $result )
		{ return $result;}
		
	$total_haber  += $importe_debe_cta; 
	$renglon++; 
	

	## Verifico la existencia de percepciones de ingresos brutos 
	if ( $object->getProperty('A_COD_CUENTA_PERC') )
	{
		$txtconsulta   = "";
	    $txtconsulta  .= "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasientoscontables; 
	    $txtconsulta  .= "([FILLER],[COD_CUENTA],[COD_PROVEE],[CONCEPTO]"; 
	    $txtconsulta  .= ",[D_H],[IMPORTE],[NCOMP_IN_C],[N_RENGLON]";
	    $txtconsulta  .= ",[TCOMP_IN_C],[VAL_CUENTA],[TIPO_ASIEN])"; 
	    $txtconsulta  .= " VALUES ("; 
		$txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
	    $txtconsulta  .= " , '"	.	$object->getProperty('A_COD_CUENTA_PERC') . "'";
		$txtconsulta  .= " , '"	.	$object->getProperty('COD_PROVEE') . "'";
	    $txtconsulta  .= " , ''";		#<CONCEPTO, varchar(30),>
	    $txtconsulta  .= " , 'H'";						# <D_H, varchar(1),>
		$txtconsulta  .= " , "	.	$object->getProperty('A_IMPORTE_IB') . "";
		$txtconsulta  .= " , '"	.	$object->getProperty('NCOMP_IN_C') . "' ";
	    $txtconsulta  .= " , '" .   $renglon . "' "	;  	#VAL_CUENTA
		$txtconsulta  .= " , '"	.	$object->getProperty('TCOMP_IN_C') . "'";
	    $txtconsulta  .= " , ''"	;  	#VAL_CUENTA
	    $txtconsulta  .= " , 'C'";  	#TIPO_ASIEN
	    $txtconsulta  .= " )";  	#
		$Std::Config::debugging_digikol->ShowOnDebug('gen asientos debe: ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
		if ( $result )
			{ return $result;}
		$renglon++;
		$total_haber  += $object->getProperty('A_IMPORTE_IB'); 
	}
	
	## Verifico la existencia de percepciones de ingresos brutos 
	if ( $object->getProperty('A_COD_CUENTA_PERC2') )
	{
		$txtconsulta   = "";
	    $txtconsulta  .= "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasientoscontables; 
	    $txtconsulta  .= "([FILLER],[COD_CUENTA],[COD_PROVEE],[CONCEPTO]"; 
	    $txtconsulta  .= ",[D_H],[IMPORTE],[NCOMP_IN_C],[N_RENGLON]";
	    $txtconsulta  .= ",[TCOMP_IN_C],[VAL_CUENTA],[TIPO_ASIEN])"; 
	    $txtconsulta  .= " VALUES ("; 
		$txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
	    $txtconsulta  .= " , '"	.	$object->getProperty('A_COD_CUENTA_PERC2') . "'";
		$txtconsulta  .= " , '"	.	$object->getProperty('COD_PROVEE') . "'";
	    $txtconsulta  .= " , ''";		#<CONCEPTO, varchar(30),>
	    $txtconsulta  .= " , 'H'";						# <D_H, varchar(1),>
		$txtconsulta  .= " , "	.	$object->getProperty('A_IMPORTE_IB2') . "";
		$txtconsulta  .= " , '"	.	$object->getProperty('NCOMP_IN_C') . "' ";
	    $txtconsulta  .= " , '" .   $renglon . "' "	;  	#VAL_CUENTA
		$txtconsulta  .= " , '"	.	$object->getProperty('TCOMP_IN_C') . "'";
	    $txtconsulta  .= " , ''"	;  	#VAL_CUENTA
	    $txtconsulta  .= " , 'C'";  	#TIPO_ASIEN
	    $txtconsulta  .= " )";  	#
		$Std::Config::debugging_digikol->ShowOnDebug('gen asientos debe: ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
		if ( $result )
			{ return $result;}
		$renglon++;
		$total_haber  += $object->getProperty('A_IMPORTE_IB2'); 
	}
	
	## Verifico la existencia de percepciones de ingresos brutos 
	if ( $object->getProperty('A_COD_CUENTA_PERC3') )
	{
		$txtconsulta   = "";
	    $txtconsulta  .= "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasientoscontables; 
	    $txtconsulta  .= "([FILLER],[COD_CUENTA],[COD_PROVEE],[CONCEPTO]"; 
	    $txtconsulta  .= ",[D_H],[IMPORTE],[NCOMP_IN_C],[N_RENGLON]";
	    $txtconsulta  .= ",[TCOMP_IN_C],[VAL_CUENTA],[TIPO_ASIEN])"; 
	    $txtconsulta  .= " VALUES ("; 
		$txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
	    $txtconsulta  .= " , '"	.	$object->getProperty('A_COD_CUENTA_PERC3') . "'";
		$txtconsulta  .= " , '"	.	$object->getProperty('COD_PROVEE') . "'";
	    $txtconsulta  .= " , ''";		#<CONCEPTO, varchar(30),>
	    $txtconsulta  .= " , 'H'";						# <D_H, varchar(1),>
		$txtconsulta  .= " , "	.	$object->getProperty('A_IMPORTE_IB3') . "";
		$txtconsulta  .= " , '"	.	$object->getProperty('NCOMP_IN_C') . "' ";
	    $txtconsulta  .= " , '" .   $renglon . "' "	;  	#VAL_CUENTA
		$txtconsulta  .= " , '"	.	$object->getProperty('TCOMP_IN_C') . "'";
	    $txtconsulta  .= " , ''"	;  	#VAL_CUENTA
	    $txtconsulta  .= " , 'C'";  	#TIPO_ASIEN
	    $txtconsulta  .= " )";  	#
		$Std::Config::debugging_digikol->ShowOnDebug('gen asientos debe: ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
		if ( $result )
			{ return $result;}
		$renglon++;
		$total_haber  += $object->getProperty('A_IMPORTE_IB3'); 
	}

	## Verifico la existencia de percepciones de ingresos brutos 
	if ( $object->getProperty('A_COD_CUENTA_IVA_PERC') )
	{
		$txtconsulta   = "";
	    $txtconsulta  .= "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasientoscontables; 
	    $txtconsulta  .= "([FILLER],[COD_CUENTA],[COD_PROVEE],[CONCEPTO]"; 
	    $txtconsulta  .= ",[D_H],[IMPORTE],[NCOMP_IN_C],[N_RENGLON]";
	    $txtconsulta  .= ",[TCOMP_IN_C],[VAL_CUENTA],[TIPO_ASIEN])"; 
	    $txtconsulta  .= " VALUES ("; 
		$txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
	    $txtconsulta  .= " , '"	.	$object->getProperty('A_COD_CUENTA_IVA_PERC') . "'";
		$txtconsulta  .= " , '"	.	$object->getProperty('COD_PROVEE') . "'";
	    $txtconsulta  .= " , ''";		#<CONCEPTO, varchar(30),>
	    $txtconsulta  .= " , 'H'";						# <D_H, varchar(1),>
		$txtconsulta  .= " , "	.	$object->getProperty('A_IMPORTE_IVA_PERC') . "";
		$txtconsulta  .= " , '"	.	$object->getProperty('NCOMP_IN_C') . "' ";
	    $txtconsulta  .= " , '" .   $renglon . "' "	;  	#VAL_CUENTA
		$txtconsulta  .= " , '"	.	$object->getProperty('TCOMP_IN_C') . "'";
	    $txtconsulta  .= " , ''"	;  	#VAL_CUENTA
	    $txtconsulta  .= " , 'C'";  	#TIPO_ASIEN
	    $txtconsulta  .= " )";  	#
		
		$Std::Config::debugging_digikol->ShowOnDebug('gen asientos debe: ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
		if ( $result )
			{ return $result;}

			$total_haber += $object->getProperty('A_IMPORTE_IVA_PERC'); 
		
	}
	
	$Std::Config::debugging_digikol->ShowOnDebug('haber : ' . $total_haber . " --- "  . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' debe: ' . $total_debe . " --- "  . '<br>');
	if ( ! equal($total_debe, $total_haber , 10) ) #: returns true if NUM1 and NUM2 are equal to ACCURACY number of decimal places
	{
				return 'El importe del Haber: ' . $total_haber 
					. ' difiere del importe del Debe: ' . $total_debe;
	}
	
	return $result;
}

sub graboAsientosContablesASTOR {
	my $object	= shift;
	
	#=======================================
	# Grabo asiento contable ASTOR
	#=======================================
	my $query       	= Std::Query->new( $object->{'CONEXION'} );
	my $result			= "";
	my $total_debe  	= 0.0;
	my $total_haber 	= 0.0;
	my $total_debe_usd 	= 0.0;
	my $total_haber_usd = 0.0;
	my $importe_base 	= 0.0;
	my $importe_en_usd 	= 0.0;
	
	#=========================================================
	# GENERO ID DE ASIENTO CONTABLE Y GRABO SU CABECERA
	#=========================================================
	my $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . 
								"SEQUENCE_ASIENTO_COMPROBANTE_CP AS id_asiento_comprobante_cp_next " ;
	my $id_asiento_comprobante_cp_rec     = $query->queryrecord($queryst);
	my $id_asiento_comprobante_cp = $id_asiento_comprobante_cp_rec->{'id_asiento_comprobante_cp_next'};
	if (!$id_asiento_comprobante_cp ) 
		{ return " No se pudo conseguir ID para la tabla ASIENTO_COMPROBANTE_CP ";}
		
	## Inserto la cabecera en ASIENTO_COMPROBANTE_CP
	my $txtconsulta  = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_comp_cp; 
    $txtconsulta  .= " ( [ID_ASIENTO_COMPROBANTE_CP],[NCOMP_IN_C],[ASIENTO_ANULACION] ,[CONTABILIZADO] ";
    #$txtconsulta  .= "  ,[USUARIO_CONTABILIZACION] ,[FECHA_CONTABILIZACION] ,[TERMINAL_CONTABILIZACION] ";
    $txtconsulta  .= " ,[TRANSFERIDO_CN]) ";
    $txtconsulta  .= " VALUES ("; 
	$txtconsulta  .= " "	.	$id_asiento_comprobante_cp . " ";
    $txtconsulta  .= ", "	.	$object->getProperty('NCOMP_IN_C') . "";
	$txtconsulta  .= ", 'N'";   	### [ASIENTO_ANULACION]
    $txtconsulta  .= ", 'N'";		###  CONTABILIZADO
    # $txtconsulta  .= ", 'S'";		###  CONTABILIZADO
    # $txtconsulta  .= ", '" 	.	$object->getProperty('COMP_CP_USUARIO_CONTABILIZACION') . "' "; ###  USUARIO_CONTABILIZACION
	# $txtconsulta  .= ", getdate() "	; ###  FECHA_CONTABILIZACION
	# $txtconsulta  .= ", '" 	.	$object->getProperty('COMP_CP_TERMINAL_CONTABILIZACION') . "' "; ###  TERMINAL_CONTABILIZACION
    $txtconsulta  .= ", 'N'";  	#TRANSFERIDO_CN
    $txtconsulta  .= " )";  	

	$Std::Config::debugging_digikol->ShowOnDebug('cabecera en ASIENTO_COMPROBANTE_CP: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	if ( $result )	{ return $result;}
		
	# #=========================================================
	# # GENERO ID DE ASIENTO RENGLON DEBE
	# #=========================================================		
	# ### Busco cuenta asociada.
	# $queryst  = "SELECT id_cuenta , desc_leyenda_renglon " ;
	# $queryst .= "  FROM " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablarenglon_modelo_cp;
    # $queryst .= " WHERE 1 =1 ";
	# $queryst .= "   AND D_H = 'D'";
	# $queryst .= "   AND ID_ASIENTO_MODELO_CP = 5 ";
	# $queryst .= "   AND ID_TIPO_CONTABLE = 12 ";
    # my $cta_debe_rec 		= $query->queryrecord($queryst);
	# my $cta_debe 			= $cta_debe_rec->{'id_cuenta'};
	# my $cta_debe_descrip	= $cta_debe_rec->{'desc_leyenda_renglon'};
	
	# $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . 
										# "SEQUENCE_ASIENTO_CP AS id_asiento_cp_next " ;
	# my $id_asiento_cp_rec     = $query->queryrecord($queryst);
	# my $id_asiento_debe = $id_asiento_cp_rec->{'id_asiento_cp_next'};
	# if (!$id_asiento_debe ) 
		# { return " No se pudo conseguir ID para la tabla ASIENTO_CP ";}
	
	# $Std::Config::debugging_digikol->ShowOnDebug('ID_ASIENTO_CP ( DEBE ) : ' . $id_asiento_debe . " --- "  . '<br>');  
	   
    # $txtconsulta   = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_cp; 
    # $txtconsulta  .= "  ([ID_ASIENTO_CP] ,[ID_ASIENTO_COMPROBANTE_CP] ,[NRO_RENGLON_ASIENTO_CP] ";
    # $txtconsulta  .= "    ,[ID_CUENTA],[D_H],[IMPORTE_RENGLON_BASE_CP] ,[IMPORTE_RENGLON_ALTER_CP] ";
    # $txtconsulta  .= "    ,[DESC_LEYENDA],[EDITA_CUENTA]) ";
    # $txtconsulta  .= " VALUES ("; 
	# $txtconsulta  .= "  "	.	$id_asiento_debe . "";
    # $txtconsulta  .= ", "	.	$id_asiento_comprobante_cp . "";
	# $txtconsulta  .= ", 1";   #### NRO_RENGLON_ASIENTO_CP ;
    # $txtconsulta  .= ", '" . $cta_debe . "'";		
    # $txtconsulta  .= ", 'D'";						# <D_H, varchar(1),>
	# $txtconsulta  .= ", "	.	$object->getProperty('IMPORTE_TO') 	. "";
	# $txtconsulta  .= ", "	.	$object->getProperty('UNIDADES') 	. "";
    # $txtconsulta  .= ", '' " ;  	
    # $txtconsulta  .= ", 'S'" ;  	### EDITA_CUENTA
    # $txtconsulta  .= " )" ;  	
	# $Std::Config::debugging_digikol->ShowOnDebug('genero asiento debe: ' . $txtconsulta . " --- "  . '<br>');
	# $result = $query->ejecutatran($txtconsulta);
	# if ( $result )	{ return $result;}
		
	# $total_debe 		= $object->getProperty('IMPORTE_TO');
	# $total_debe_usd 	= $object->getProperty('UNIDADES');
	
	# #=========================================================
	# # GENERO IDs DE ASIENTO DEL HABER
	# #=========================================================	
	
	# my $renglon = 2; 
	
	# ## Verifico la existencia de percepciones de ingresos brutos 
	# if ( $object->getProperty('A_COD_IMPUESTO_PERC') )
	# {
	
		# $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . 
										# "SEQUENCE_ASIENTO_CP AS id_asiento_cp_next " ;
		# my $id_asiento_cp_rec     = $query->queryrecord($queryst);
		# my $id_asiento_haber = $id_asiento_cp_rec->{'id_asiento_cp_next'};
		# if (!$id_asiento_haber ) 
			# { return " No se pudo conseguir ID para la tabla ASIENTO_CP ";}
			
		# #### Verifico la moneda de la factura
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
		
		# $Std::Config::debugging_digikol->ShowOnDebug('ID_ASIENTO_CP ( HABER - ' . $renglon . ' ) : ' . $id_asiento_haber . " --- "  . '<br>');  
		# $Std::Config::debugging_digikol->ShowOnDebug('A_COD_IMPUESTO_PERC --> ' .  $object->getProperty('A_COD_IMPUESTO_PERC') . " --- "  . '<br>');  
			
		# $txtconsulta  = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_cp; 
		# $txtconsulta  .= "  ([ID_ASIENTO_CP] ,[ID_ASIENTO_COMPROBANTE_CP] ,[NRO_RENGLON_ASIENTO_CP] ";
		# $txtconsulta  .= "    ,[ID_CUENTA],[D_H],[IMPORTE_RENGLON_BASE_CP] ,[IMPORTE_RENGLON_ALTER_CP] ";
		# $txtconsulta  .= "    ,[DESC_LEYENDA],[EDITA_CUENTA]) ";
		# $txtconsulta  .= " VALUES ("; 
		# $txtconsulta  .= "  "	.	$id_asiento_haber . "";
		# $txtconsulta  .= ", "	.	$id_asiento_comprobante_cp . "";
		# $txtconsulta  .= "," 	. 	$renglon . " " ;   #### NRO_RENGLON_ASIENTO_CP ;
		# $txtconsulta  .= ", " 	. 	$object->getProperty('A_COD_IMPUESTO_PERC') . " ";		
		# $txtconsulta  .= ", 'H'";						# <D_H, varchar(1),>
		# $txtconsulta  .= ", "	.	$importe_base . "";
		# $txtconsulta  .= ", "	.	$a_importe_ib_usd . "";
		# $txtconsulta  .= ", ' '"	;  	
		# $txtconsulta  .= ", 'S'";  	### EDITA_CUENTA
		# $txtconsulta  .= " )";  	
		# #
		# $Std::Config::debugging_digikol->ShowOnDebug('gen asientos debe: ' . $txtconsulta . " --- "  . '<br>');
		# $result = $query->ejecutatran($txtconsulta);
		# if ( $result )	{ return $result;}
		# $total_haber  		+= $importe_base;
		# $total_haber_usd  	+= $a_importe_ib_usd ;
		# $renglon++; 		
	# }
	
	# ## Verifico la existencia de percepciones de ingresos brutos 
	# if ( $object->getProperty('A_COD_IMPUESTO_PERC2') )
	# {
	
		# $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . 
										# "SEQUENCE_ASIENTO_CP AS id_asiento_cp_next " ;
		# my $id_asiento_cp_rec     = $query->queryrecord($queryst);
		# my $id_asiento_haber = $id_asiento_cp_rec->{'id_asiento_cp_next'};
		# if (!$id_asiento_haber ) 
			# { return " No se pudo conseguir ID para la tabla ASIENTO_CP ";}
			
		# #### Verifico la moneda de la factura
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
	
		# $Std::Config::debugging_digikol->ShowOnDebug('ID_ASIENTO_CP ( HABER - ' . $renglon . ' ) : ' . $id_asiento_haber . " --- "  . '<br>');  
				
		# $txtconsulta   = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_cp; 
		# $txtconsulta  .= "  ([ID_ASIENTO_CP] ,[ID_ASIENTO_COMPROBANTE_CP] ,[NRO_RENGLON_ASIENTO_CP] ";
		# $txtconsulta  .= "    ,[ID_CUENTA],[D_H],[IMPORTE_RENGLON_BASE_CP] ,[IMPORTE_RENGLON_ALTER_CP] ";
		# $txtconsulta  .= "    ,[DESC_LEYENDA],[EDITA_CUENTA]) ";
		# $txtconsulta  .= " VALUES ("; 
		# $txtconsulta  .= "  "	.	$id_asiento_haber . "";
		# $txtconsulta  .= ", "	.	$id_asiento_comprobante_cp . "";
		# $txtconsulta  .= "," 	. 	$renglon . " " ;   #### NRO_RENGLON_ASIENTO_CP ;
		# $txtconsulta  .= ", " 	. 	$object->getProperty('A_COD_IMPUESTO_PERC2') . " ";		
		# $txtconsulta  .= ", 'H'";						# <D_H, varchar(1),>
		# $txtconsulta  .= ", "	.	$importe_base . "";
		# $txtconsulta  .= ", "	.	$a_importe_ib2_usd . "";
		# $txtconsulta  .= ", ' '"	;  	
		# $txtconsulta  .= ", 'S'";  	### EDITA_CUENTA
		# $txtconsulta  .= " )";  	
		# # 	#
		# $Std::Config::debugging_digikol->ShowOnDebug('gen asientos debe: ' . $txtconsulta . " --- "  . '<br>');
		# $result = $query->ejecutatran($txtconsulta);
		# if ( $result ) 	{ return $result;}
		
		# $total_haber  		+= $importe_base; 
		# $total_haber_usd  	+= $a_importe_ib2_usd ; 
		# $renglon++;
	# }
	
	# ## Verifico la existencia de percepciones de ingresos brutos 
	# if ( $object->getProperty('A_COD_IMPUESTO_PERC3') )
	# {
	
		# $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . 
										# "SEQUENCE_ASIENTO_CP AS id_asiento_cp_next " ;
		# my $id_asiento_cp_rec     = $query->queryrecord($queryst);
		# my $id_asiento_haber = $id_asiento_cp_rec->{'id_asiento_cp_next'};
		# if (!$id_asiento_haber ) 
			# { return " No se pudo conseguir ID para la tabla ASIENTO_CP ";}
			
		# #### Verifico la moneda de la factura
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
	
		# $Std::Config::debugging_digikol->ShowOnDebug('ID_ASIENTO_CP ( HABER - ' . $renglon . ' ) : ' . $id_asiento_haber . " --- "  . '<br>');  
				
		# $txtconsulta   = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_cp; 
		# $txtconsulta  .= "  ([ID_ASIENTO_CP] ,[ID_ASIENTO_COMPROBANTE_CP] ,[NRO_RENGLON_ASIENTO_CP] ";
		# $txtconsulta  .= "    ,[ID_CUENTA],[D_H],[IMPORTE_RENGLON_BASE_CP] ,[IMPORTE_RENGLON_ALTER_CP] ";
		# $txtconsulta  .= "    ,[DESC_LEYENDA],[EDITA_CUENTA]) ";
		# $txtconsulta  .= " VALUES ("; 
		# $txtconsulta  .= "  "	.	$id_asiento_haber . "";
		# $txtconsulta  .= ", "	.	$id_asiento_comprobante_cp . "";
		# $txtconsulta  .= "," 	. 	$renglon . " " ;   #### NRO_RENGLON_ASIENTO_CP ;
		# $txtconsulta  .= ", " 	. 	$object->getProperty('A_COD_IMPUESTO_PERC3') . " ";		
		# $txtconsulta  .= ", 'H'";						# <D_H, varchar(1),>
		# $txtconsulta  .= ", "	.	$importe_base . "";
		# $txtconsulta  .= ", "	.	$a_importe_ib3_usd . "";
		# $txtconsulta  .= ", ' '"	;  	
		# $txtconsulta  .= ", 'S'";  	### EDITA_CUENTA
		# $txtconsulta  .= " )";  	
		# # 	#
		# $Std::Config::debugging_digikol->ShowOnDebug('gen asientos haber: ' . $txtconsulta . " --- "  . '<br>');
		# $result = $query->ejecutatran($txtconsulta);
		# if ( $result )	{ return $result;}
		
		# $total_haber  		+= $importe_base; 
		# $total_haber_usd  	+= $a_importe_ib3_usd ; 
		# $renglon++;
	# }
	
	# ## Verifico la existencia de percepciones de ingresos brutos 
	# if ( $object->getProperty('A_COD_CUENTA_IVA_PERC') )
	# {
		# $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . 
										# "SEQUENCE_ASIENTO_CP AS id_asiento_cp_next " ;
		# my $id_asiento_cp_rec     = $query->queryrecord($queryst);
		# my $id_asiento_haber = $id_asiento_cp_rec->{'id_asiento_cp_next'};
		# if (!$id_asiento_haber ) 
			# { return " No se pudo conseguir ID para la tabla ASIENTO_CP ";}
			
		# #### Verifico la moneda de la factura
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
	
		# $Std::Config::debugging_digikol->ShowOnDebug('ID_ASIENTO_CP ( HABER - ' . $renglon . ' ) : ' . $id_asiento_haber . " --- "  . '<br>');  
			
		# $txtconsulta   = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_cp; 
		# $txtconsulta  .= "  ([ID_ASIENTO_CP] ,[ID_ASIENTO_COMPROBANTE_CP] ,[NRO_RENGLON_ASIENTO_CP] ";
		# $txtconsulta  .= "    ,[ID_CUENTA],[D_H],[IMPORTE_RENGLON_BASE_CP] ,[IMPORTE_RENGLON_ALTER_CP] ";
		# $txtconsulta  .= "    ,[DESC_LEYENDA],[EDITA_CUENTA]) ";
		# $txtconsulta  .= " VALUES ("; 
		# $txtconsulta  .= "  "	.	$id_asiento_haber . "";
		# $txtconsulta  .= ", "	.	$id_asiento_comprobante_cp . "";
		# $txtconsulta  .= "," 	. 	$renglon . " " ;   #### NRO_RENGLON_ASIENTO_CP ;
		# $txtconsulta  .= " , '"	.	$Tango::Config::codigo_impuesto_perc_iva . "'";		
		# $txtconsulta  .= ", 'H'";						# <D_H, varchar(1),>
		# $txtconsulta  .= ", "	.	$importe_base . "";
		# $txtconsulta  .= ", "	.	$a_importe_iva_per_usd . "";
		# $txtconsulta  .= ", ' '"	;  	
		# $txtconsulta  .= ", 'S'";  	### EDITA_CUENTA
		# $txtconsulta  .= " )";  	
		
		# $Std::Config::debugging_digikol->ShowOnDebug('gen asientos debe: ' . $txtconsulta . " --- "  . '<br>');
		# $result = $query->ejecutatran($txtconsulta);
		# if ( $result )	{ return $result;}

		# $total_haber  		+= $importe_base; 
		# $total_haber_usd  	+= $a_importe_iva_per_usd ; 
		# $renglon++;
		
	# }
	
	# $subtotal_usd_haber = $total_debe_usd - $total_haber_usd;
	
	# ## Busco cuenta
    # $queryst  = " SELECT id_cuenta  " ;
    # $queryst .= " FROM " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaconceptos;
	# $queryst .= "   c ," . $object->getProperty('sucursal_dblink') . $Tango::Config::tablacuentas . " cu ";
    # $queryst .= " WHERE c.cod_concep = '" . $object->getProperty('R_COD_CONCEP') . "' ";
	# $queryst .= "   AND  c.imputacion = cu.cod_cuenta ";
    
	# my $cta_haber_rec 	= $query->queryrecord($queryst);
	# my $cta_haber 		= $cta_haber_rec->{'id_cuenta'};
	
		
	# $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . 
										# "SEQUENCE_ASIENTO_CP AS id_asiento_cp_next " ;
	# my $id_asiento_cp_rec     = $query->queryrecord($queryst);
	# my $id_asiento_haber = $id_asiento_cp_rec->{'id_asiento_cp_next'};
	# if (!$id_asiento_haber ) 
		# { return " No se pudo conseguir ID para la tabla ASIENTO_CP ";}
			
	# #### Verifico la moneda de la factura
	# if ( $object->getProperty('MON_CTE') eq 1 )
	# {
		# $importe_base 	= $object->getProperty('IMPORTE_EX');
		# $importe_en_usd = $subtotal_usd_haber;
	# }
	# else 
	# {
		# $importe_base 	= sprintf("%.2f",$object->getProperty('IMPORTE_EX') * $object->getProperty('COTIZACION'));
		# $importe_en_usd = $object->getProperty('IMPORTE_EX');
	# }
	# $Std::Config::debugging_digikol->ShowOnDebug('ID_ASIENTO_CP ( HABER - ' . $renglon . ' ) : ' . $id_asiento_haber . " --- "  . '<br>');  
				
	# $txtconsulta  = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_cp; 
	# $txtconsulta  .= "  ([ID_ASIENTO_CP] ,[ID_ASIENTO_COMPROBANTE_CP] ,[NRO_RENGLON_ASIENTO_CP] ";
	# $txtconsulta  .= "    ,[ID_CUENTA],[D_H],[IMPORTE_RENGLON_BASE_CP] ,[IMPORTE_RENGLON_ALTER_CP] ";
	# $txtconsulta  .= "    ,[DESC_LEYENDA],[EDITA_CUENTA]) ";
	# $txtconsulta  .= " VALUES ("; 
	# $txtconsulta  .= "  "	.	$id_asiento_haber . "";
	# $txtconsulta  .= ", "	.	$id_asiento_comprobante_cp . "";
	# $txtconsulta  .= "," 	. 	$renglon . " " ;   #### NRO_RENGLON_ASIENTO_CP ;
	# $txtconsulta  .= ", " 	. 	$cta_haber . " ";		
	# $txtconsulta  .= ", 'H'";						# <D_H, varchar(1),>
	# $txtconsulta  .= ", "	.	$importe_base . "";
	# $txtconsulta  .= ", "	.	$importe_en_usd . "";
	# $txtconsulta  .= ", ' '"	;  	
	# $txtconsulta  .= ", 'S'";  	### EDITA_CUENTA
	# $txtconsulta  .= " )";  	

	# $Std::Config::debugging_digikol->ShowOnDebug('gen asientos debe: ' . $txtconsulta . " --- "  . '<br>');
	# $result = $query->ejecutatran($txtconsulta);
	# if ( $result )	{ return $result;}
	
	# $total_haber  		+= $importe_base ; 
	# $total_haber_usd  	+= $importe_en_usd ; 
	 
	
	
	
	# $Std::Config::debugging_digikol->ShowOnDebug(' haber $$: ' 		. $total_haber 		. " --- "  . '<br>');
	# $Std::Config::debugging_digikol->ShowOnDebug(' haber USD : ' 	. $total_haber_usd 	. " --- "  . '<br>');
	# $Std::Config::debugging_digikol->ShowOnDebug(' debe $$ : ' 		. $total_debe 		. " --- "  . '<br>');
	# $Std::Config::debugging_digikol->ShowOnDebug(' debe USD : ' 	. $total_debe_usd 	. " --- "  . '<br>');
	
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


sub graboImpuestosOtros {
	my $object	= shift;
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $result		= "";

	my $txtconsulta  = "" ;
	$Std::Config::debugging_digikol->ShowOnDebug('NC.pm --> graboImpuestosOtros -->Codigos: ' . 
															$object->getProperty('A_COD_IMPUESTO_PERC') . 
															" --- "  . 
															$Tango::Config::codigo_impuesto_perc_iva . 
												'<br>');
		
	if ( $object->getProperty('A_COD_IMPUESTO_PERC') )
	{
		$txtconsulta   = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaotrosimpuestos; 
		$txtconsulta  .= " ([FILLER] ,[COD_IMPUES] ,[COD_PROVEE] ,[F_COMP] ";
		$txtconsulta  .= " ,[IMPORTE],[NCOMP_IN_C] ,[TCOMP_IN_C] ,[COD_PROV] ,[COD_SII])"; 
		$txtconsulta  .= " VALUES ("; 
		$txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
	    $txtconsulta  .= ", "	.	$object->getProperty('A_COD_IMPUESTO_PERC') . "";
		$txtconsulta  .= ", '"	.	$object->getProperty('COD_PROVEE') . "'";
		$txtconsulta  .= ", convert(date, '"  . 	$object->getProperty('FECHA_EMIS') . "')"; 
		$txtconsulta  .= " , "	.	$object->getProperty('A_IMPORTE_IB') . "";
		$txtconsulta  .= ", "	.	$object->getProperty('NCOMP_IN_C') . "";
		$txtconsulta  .= ", '"	.	$object->getProperty('TCOMP_IN_C') . "'";
		$txtconsulta  .= ", '" .	$object->getProperty('COD_PROV') . "'";
		$txtconsulta  .= ", '" . 	$object->getProperty('COD_SII') . "'";
		$txtconsulta  .= " )";  	#
		
		$Std::Config::debugging_digikol->ShowOnDebug('NC.pm --> graboImpuestosOtros --> Grabo Percep IB en CPA18 --- <br> ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
		if ( $result )
			{ return $result;}
	}
	
	if ( $object->getProperty('A_COD_IMPUESTO_PERC2') )
	{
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
		
		$Std::Config::debugging_digikol->ShowOnDebug('NC.pm --> graboImpuestosOtros --> Grabo Percep IB en CPA18 --- <br>' . $txtconsulta . " --- "  . '<br>');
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
		
		$Std::Config::debugging_digikol->ShowOnDebug('NC.pm --> graboImpuestosOtros --> Grabo Percep IB en CPA18 --- <br> ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
		if ( $result )
			{ return $result;}
	}
	
	
	if ( $object->getProperty('A_COD_CUENTA_IVA_PERC') )
	{
	
		$txtconsulta  = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaotrosimpuestos; 
		$txtconsulta  .= " ([FILLER] ,[COD_IMPUES] ,[COD_PROVEE] ,[F_COMP] ";
		$txtconsulta  .= " ,[IMPORTE],[NCOMP_IN_C] ,[TCOMP_IN_C] ,[COD_PROV] ,[COD_SII])"; 
		$txtconsulta  .= " VALUES ("; 
		$txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
	    $txtconsulta  .= ", "	.	$object->getProperty('A_COD_CUENTA_IVA_PERC') . "";
		$txtconsulta  .= ", '"	.	$object->getProperty('COD_PROVEE') . "'";
		$txtconsulta  .= ", convert(date, '"  . 	$object->getProperty('FECHA_EMIS') . "')"; 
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
		$txtconsulta  .= " ([FILLER] ,[COD_IMPUES] ,[COD_PROVEE] ,[F_COMP] ";
		$txtconsulta  .= " ,[IMPORTE],[NCOMP_IN_C] ,[TCOMP_IN_C] ,[COD_PROV] ,[COD_SII])"; 
		$txtconsulta  .= " VALUES ("; 
		$txtconsulta  .= "'"	.	$object->getProperty('FILLER') . "'";
	    $txtconsulta  .= ", "	.	$object->getProperty('A_COD_CUENTA_PERC_GCIA') . "";
		$txtconsulta  .= ", '"	.	$object->getProperty('COD_PROVEE') . "'";
		$txtconsulta  .= ", convert(date, '"  . 	$object->getProperty('FECHA_EMIS') . "')"; 
		$txtconsulta  .= " , "	.	$object->getProperty('A_IMPORTE_PERC_GCIA') . "";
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
	return $result;
}

sub getCuentaCompras { 

	my $object	= shift;
	my $v_campo	= shift;
	my $tipo	= shift;
	
	#====================================================================================
	# Traigo codigos de iva
	#====================================================================================
	my $queryst="";
	$queryst.="SELECT cod_cta , descripcio ";
	$queryst.="FROM isa_plan_cuentas_tango ";
	if ( $tipo eq 'Ingresos Brutos')
		{$queryst.="WHERE cod_agrupa = 'IB' ";}
	else	
		{$queryst.="WHERE cod_agrupa = 'IV' ";}
	$Std::Config::debugging_digikol->ShowOnDebug('Cta compras :  -> ' . $queryst . "<br> ");

	my $queryperc		= Std::Query->new($object->{'CONEXION'});
	$queryperc->querymultiple($queryst);
	my $arregloperc		= $queryperc->getfilas();
	my $cantperc	   	= $queryperc->getcantfilas();

	my $combotipo= Std::ComboOpciones->new($v_campo);

	$combotipo->addopcion( '','' );
    for (my $x_perc=0; $x_perc<$cantperc; $x_perc++)
	 {
		$combotipo->addopcion($arregloperc->[$x_perc]{'cod_cta'},$arregloperc->[$x_perc]{'descripcio'} );
	 }

	return $combotipo;
}	

sub graboCabeceraNC {
	my $object       = shift;

	#=======================================
	# Grabo la Cabecera de la Nota de Crédito.
	#=======================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $result		= "";
	my $txtconsulta = "";
	
	if ( $object->getProperty('T_COMP') eq 'NCI')
	{
		$txtconsulta = "SELECT 'Y' as comp_existe FROM " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobantescpa ;
		$txtconsulta .= " WHERE T_COMP = '" . $object->getProperty('T_COMP') . "'";
		$txtconsulta .= " AND N_COMP = '" . $object->getProperty('N_COMP') . "'";
		$Std::Config::debugging_digikol->ShowOnDebug('gen cabecera nc: ' . $txtconsulta . " --- "  . '<br>');
		my $comp_rec       = $query->queryrecord($txtconsulta);
	
		if ( $comp_rec->{'comp_existe'})
		{
			### El comprobante ya existe. Cancelar.
			$result = "El comprobante ya existe. Volver a generar uno!. ";
			return $result;
		}	
	}
	
	$txtconsulta = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobantescpa ;
	$txtconsulta .= "( ";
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
	$txtconsulta .= "	BO_AUTORIZ, DOC_ELECTR , CAICAE_VTO, MO_NO_CRED, INF_IVA, CAICAE, CERRADO, FECHA_INGRESO, ";
	$txtconsulta .= "	ID_ASIENTO_MODELO_CP, RG_3685_TIPO_OPERACION_COMPRAS, RG_3685_COMPROBANTE_COMPRAS , RG_3685_IVA_COMISION,  "; 
	$txtconsulta .= "	HORA_INGRESO, USUARIO_INGRESO, TERMINAL_INGRESO, COD_CLASIF, BO_TIPO_COMPRA, BO_ES_COMBUSTIBLE, "; 
	$txtconsulta .= " 	ESTADO_UNIDADES, TALONARIO,CONVERSOR_CLAUSULA_DIFERENCIA_ESTADOS ) VALUES";
	$txtconsulta .= "	( ";
	$txtconsulta .= "  NEXT VALUE FOR " .  $object->getProperty('sucursal_dblink') . "SEQUENCE_CPA04 ";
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
	$txtconsulta .= ", convert(date, '" 	. 	$object->getProperty('FECHA_VTO') . "') ";	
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
	$txtconsulta .= ", convert(date,'" 	. 	$object->getProperty('CAICAE_VTO') . "')";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('MO_NO_CRED') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('INF_IVA') . "'";	
	$txtconsulta .= ", '" 	. 	$object->getProperty('CAICAE') . "'";
	$txtconsulta .= ", '" 	. 	$object->getProperty('CERRADO') . "'";
	$txtconsulta .= ", GETDATE() ";
	$txtconsulta .= ", " 	. 	$object->getProperty('ID_MODELO_ASIENTO_CP') . "";
	$txtconsulta .= ", '" 	. 	$object->getProperty('RG_3685_TIPO_OPERACION_COMPRAS') . "'";
	$txtconsulta .= ", '" 	. 	$object->getProperty('RG_3685_COMPROBANTE_COMPRAS') . "'";
	$txtconsulta .= ", " 	. 	$object->getProperty('RG_3685_IVA_COMISION') ;
	$txtconsulta .= ", '" 	. 	$object->getProperty('HORA_INGRESO'). "'";
	$txtconsulta .= ", '" 	. 	$object->getProperty('USUARIO_INGRESO'). "'";
	$txtconsulta .= ", '" 	. 	$object->getProperty('TERMINAL_INGRESO'). "' ";
	$txtconsulta .= ", '" 	. 	$object->getProperty('COD_CLASIF'). "' " ;
	$txtconsulta .= ", '" 	. 	$object->getProperty('BO_TIPO_COMPRA'). "'  ";
	$txtconsulta .= ", '" 	. 	$object->getProperty('BO_ES_COMBUSTIBLE'). "'	" ;
	$txtconsulta .= ", '" 	. 	$object->getProperty('ESTADO') . "'	";
	$txtconsulta .= ", " 	. 	$object->getProperty('TALONARIO') . " ";
	$txtconsulta .= ", '" 	. 	$object->getProperty('CONVERSOR_CLAUSULA_DIFERENCIA_ESTADOS'). "'	" ;
	$txtconsulta .= " ) ";

	
	$Std::Config::debugging_digikol->ShowOnDebug('gen cabecera nc: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	return $result;

}

sub graboRenglonNC {
	my $object          = shift;
	
    
	my $query       = Std::Query->new( $object->{'CONEXION'});
	my $txtconsulta = "";
	my $result		= "";
  		
	$txtconsulta = "";
	# CPA47
	$txtconsulta .= "INSERT INTO "  . $object->getProperty('sucursal_dblink') . $Tango::Config::tablancrenglones . " ( ";
	$txtconsulta .= " [FILLER] ,[COD_CONCEP] ,[FECHA_MOV] ,[IMPORTE_NE] ";
    $txtconsulta .= " ,[IMP_NETO_P],[IMPORT_PAN],[IMPORTE_EXENTO],[IMPORTE_GRAVADO],[NCOMP_IN_C],[N_RENGL_C] ,[TCOMP_IN_C], [COD_CLASIF]) ";
	$txtconsulta .= " VALUES( ";
	$txtconsulta .=    "'"	. $object->getProperty('FILLER') . "'";	
	$txtconsulta .= " , '" 	. $object->getProperty('R_COD_CONCEP') . "'";	        
	$txtconsulta .= " , convert(date, '" 	. $object->getProperty('FECHA_EMIS') . "' ) "; 	# fecha_mov		
	$txtconsulta .= " , "  	. $object->getProperty('IMPORTE_EX') ;	 		# imp_neto_p
	$txtconsulta .= " , "  	. $object->getProperty('IMPORTE_EX') ;	 		# imp_neto_p
	$txtconsulta .= " , "  	. $object->getProperty('IMPORTE_EX')  ;	 		# precio_pan
	$txtconsulta .= " , "  	. $object->getProperty('IMPORTE_EX') ;	 		# imp_neto_p
	$txtconsulta .= " , 0.00";		# precio_pan
	$txtconsulta .= " , "  	. $object->getProperty('NCOMP_IN_C') ; 			# comprobante interno	
	$txtconsulta .= " , "  	. $object->getProperty('R_N_RENGL_C') ;	 		# precio_net
	$txtconsulta .= " , '"  . $object->getProperty('TCOMP_IN_C') . "'" ; 	# tcomp_in_c
	$txtconsulta .= " , '"  . $object->getProperty('COD_CLASIF') . "'" ; 	# cod_clasif
	$txtconsulta .= " ) " ;  
	$Std::Config::debugging_digikol->ShowOnDebug('insert de renglones: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
			
		
	return $result;
}

sub generoNroNCI() {
	my $object		= shift;
	
	my $query	= Std::Query->new($object->{'CONEXION'});
	my $queryst =" SELECT CONVERT(varchar,MAX(CONVERT(int,SUBSTRING(N_COMP, 7, 13)))+ 1) as nro"; 
	$queryst.=" FROM isa_2005_solo_informes.dbo.CPA04 ";
	$queryst.=" WHERE T_COMP = '" . $Tango::Config::NCI_comp . "'";
	$queryst.="  AND  N_COMP like '" . $Tango::Config::NCI_letra . $Tango::Config::NCI_puntoventa . "%'";
		
	$Std::Config::debugging_digikol->ShowOnDebug('Nro max ??? : ' . $queryst . " --- "  . '<br>');
	my $punto_vta_rec 			= $query->queryrecord($queryst);
	my $nro_comp = "";
		
	if ( !$punto_vta_rec->{'nro'} )
	{	
	 $nro_comp = $Tango::Config::NCI_letra . $Tango::Config::NCI_puntoventa . '00000001';
	 } else {
	 $nro_comp = $Tango::Config::NCI_letra . $Tango::Config::NCI_puntoventa .  sprintf( "%08s" , $punto_vta_rec->{'nro'});
	}	
	$Std::Config::debugging_digikol->ShowOnDebug('Nro max ??? : ' . $nro_comp  . " --- "  . '<br>');	
	
	return $nro_comp;

}

sub existeNotaCredito() {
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

sub generoPDFCompInterno {
	my $object	= shift;

	# # Inicializo PDF 
	my $pdftable = new PDF::Table;
	my $directorio = ""; 
	
	if ( $object->getProperty('id_sucursal') eq 1  or $object->getProperty('id_sucursal') eq 7)
	{
			my $new_path = Ope::Documento->getImgRoute($object->getProperty('LEYENDA'));
			$directorio =  $Ope::Config::dirimagenes_ar .'/'. $new_path;
	}elsif 	( $object->getProperty('id_sucursal') eq 2)
		{	$directorio =  $Ope::Config::dirimagenes_uk;
	}elsif 	( $object->getProperty('id_sucursal') eq 3)
		{	$directorio =  $Ope::Config::dirimagenes_uy;
	}
	my $archivo    = $directorio . "/" . $object->getProperty('LEYENDA') . '.' . $Ope::Config::ext_img;
	
	my $operacionaux = Ope::Operacion->new( $object->{'CONEXION'});
	$operacionaux->getIdfromNroExterno($object->getProperty('COD_CLASIF'));
	
	my $buqueaux = Ope::Buque->new( $object->{'CONEXION'} , $operacionaux->getProperty('id_buque'));
 
	my $pdf = new PDF::API2(-file => $archivo);
	my $page = $pdf->page();
	$pdf->mediabox('A4');
	## A4 as defined by PDF::API2 is h=842 w=545 for portrait
	my @mbox = $page->get_mediabox;
	my $gfx = $page->gfx;
	$gfx->linewidth(1);
	$gfx->strokecolor('#000000');
	$gfx->rect($mbox[0]+10, $mbox[1]+10, $mbox[2]-20, $mbox[3]-20);
	$gfx->stroke;
	

	my $logo= $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logo.gif';
	
    $Std::Config::debugging_digikol->ShowOnDebug('LOGO:  ' . $logo . ' <br>');                         


	my $encabezado ; 
	my $encabezado2;
	my $encabezado3;
	my $Firmas ; 
	my $curr_page     		= $page;
	my $prev_page     		= $page;
	my $curr_start_y  		= 0;
	my $curr_head_y  		= 0;
	my $curr_page_num 		= 1;
	# my $page_spawned 		= 1;
    # my $next_page_start_y 	= 750; #$curr_start_y ;
    # my $next_page_start_y2 	= 661; #$curr_start_y ;

	my $moneda_desc         = ""; 
	if ($object->getProperty('MON_CTE') eq '0' ) { 
		$moneda_desc         = "DOLARES"; 
	} else {
		$moneda_desc         = "PESOS"; 
	}
	
    $Std::Config::debugging_digikol->ShowOnDebug('HORA:  ' . $object->getProperty('HORA') . ' <br>');                         

	my $obj_fecha = Std::Fecha->new($object->getProperty('FECHA_EMIS'), 'DB');
	my $obj_hora  = Std::Hora->new($object->getProperty('HORA'), "%H%M%S");
	
	my $fmt_cotiz = Number::Format->new(	-thousands_sep   => '.',
										-decimal_point   => ','	,
										-decimal_fill	 => 1,
										-decimal_digits => 3);
	my $fmt_nro = Number::Format->new(	-thousands_sep   => '.',
										-decimal_point   => ','	,
										-decimal_fill	 => 1,
										-decimal_digits => 2);									
		my $unidades_fmt	= $fmt_nro->format_number( $object->getProperty('UNIDADES'));
		my $importe_to_fmt	= $fmt_nro->format_number($object->getProperty('IMPORTE_TO'));
		my $cotiz_fmt		= $fmt_cotiz->format_number($object->getProperty('COTIZACION'));
	
	$$encabezado[0] = ['NOTA DE CREDITO INTERNA'];
	$$encabezado2[0] = ['', '', 'NCI  ' . substr($object->getProperty('N_COMP'),0,5) . '-' . substr($object->getProperty('N_COMP'),6,13)];
	$$encabezado3[0] = ['Fecha De Emisión:', $obj_fecha->getFecha()];
   	$$encabezado3[1] = ['Proveedor:', '(' . $object->getProperty('COD_PROVEE') . ')  ' . $object->getProperty('NOM_PROVEE')];
	$$encabezado3[2] = ['Moneda:', $moneda_desc];	
	$$encabezado3[3] = [' ', ' '];	
	$$encabezado3[4] = ['Importe en Dólares: USD ',$unidades_fmt];
	$$encabezado3[5] = ['Cotización:', $cotiz_fmt];
	$$encabezado3[6] = ['Importe en Pesos: $ ', $importe_to_fmt];
	$$encabezado3[7] = [' ', ' '];
	$$encabezado3[8] = ['Operación', $object->getProperty('COD_CLASIF')];
	$$encabezado3[9] = ['Buque:', $buqueaux->getProperty('nombre')];
	$$encabezado3[10] = ['', ''];
	$$encabezado3[11] = ['', ''];
	$$encabezado3[12] = ['Obs.:', ''];
	
	$$Firmas [0] = [' ' ,' ' ,' ' ]; 
	$$Firmas [1] = ['---------------' ,' ','--------------------']; 
	$$Firmas [2] = ['   CARGA   ' ,' ',' APROBACION ']; 
	
	
	
	# ## GENERO LLAMADA A TABLA             
	&pdfPrintEncabezado($pdftable
					    , $pdf
					    , $curr_page
					    , $encabezado
						, $encabezado2
						, $encabezado3
						, $Firmas
					    , $logo
	                    , $curr_page_num
					   );
	
	$Std::Config::debugging_digikol->ShowOnDebug('Grabo PDF: ' . $archivo .  ' <br>');
	my $error = $pdf->saveas();

	return $error	
    
} # generoPDFOP
	
sub   pdfPrintEncabezado {
       my $pdftable       = shift;
       my $pdf            = shift;
       my $page           = shift;
       my $encabezado     = shift;
	   my $encabezado2    = shift;
	   my $encabezado3    = shift;
	   my $firmas		  = shift;
       my $logo           = shift;
       my $num_page   	  = shift;

	   my $font_size     = 10; 
	   
	 $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintEncabezado -> Agrego el logo  <br>');                         
	 $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintEncabezado -> Numero PAGINA ' . $num_page.  '<br>' );

     # Si se quiere el LOGO descomentar esta seccion
     my $photo = $page->gfx;
     ##die("No pudo abrir el archivo: $!") unless -e $logo;
     my $photo_file = $pdf->image_gif($logo);
     $photo->image( $photo_file, 15 / mm, 260 / mm, 50 / mm, 25 / mm );
	 ##$photo->image( $photo_file, 125 / mm, 270 / mm, 50 / mm, 18 / mm );
     # FIN Si se quiere el LOGO descomentar esta seccion

    my $curr_start_y  = 0;
    my $pages_spanned = 0;
    my $curr_page    = $page; 
    
	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintEncabezado -> Tabla Encabezado  <br>');                         

    # build the table layout
    $pdftable->table(
         # required params
         $pdf,
         $page,
         $encabezado,
         x => 80/mm,
         -w => 120/mm,
         start_y => 270/mm, #795
         next_y  => 270/mm,
         -start_h => 50/mm,
         next_h  => 50/mm,
         # some optional params
         -padding => 2,
         padding_right => 2,
		 # Con white no se ven las lineas
		 ##border_color => 'white',
		 border_color => 'white',
        # background_color_odd  => 'lightblue',
        # background_color_even => "#CCCCCC", #cell background color for even rows
         header_props          => { 
             bg_color   => "#FFFFFF",
             font       => $pdf->corefont("Arial Bold", -encoding => "latin1"),
             font_size  => 14,
             #font_color => "#006600",
             #repeat     => 1,
         },
        column_props => [
            {
                min_w => 100,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
               
            },
		],	
         cell_props => [
           [#This is the first(header) row of the table and here wins header_props
           ],
           [#Row 2 
           ],
           # etc.
         ],
    );
	# Tabla Nro comprobante
	$pdftable->table(
         # # required params
         $pdf,
         $page,
         $encabezado2,
         x => 100/mm,
         -w => 100/mm,
         start_y => 250/mm, #795
         next_y  => 250/mm,
         -start_h => 50/mm,
         next_h  => 50/mm,
         # some optional params
         -padding => 3,
         padding_right => 1,
		 # Con white no se ven las lineas
		 ##draw_border => 'white',
		 border_color => 'white',
         # background_color_odd  => 'lightblue',
         # background_color_even => "#CCCCCC", #cell background color for even rows
         header_props          => { 
              bg_color   => "#FFFFFF",
              font       => $pdf->corefont("Arial Bold", -encoding => "latin1"),
              font_size  => 14,
              #font_color => "#006600",
              #repeat     => 1,
          },
         column_props => [
            {
                 justify => "lef",
                 font => $pdf->corefont("Arial Bold", -encoding => "latin1"),
                 font_size => $font_size,
                 #font_color=> 'white',
                 #background_color => '#8CA6C5',
             },
			   {
                 justify => "left",
                 font => $pdf->corefont("Arial", -encoding => "latin1"),
                 font_size => $font_size,
                 #font_color=> 'white',
                 #background_color => '#8CA6C5',
				 
				},	
				
          
          ],
          cell_props => [
            [#This is the first(header) row of the table and here wins header_props
            ],
            [#Row 2 
            ],
		    # # etc.
          ],
    );
	# Tabla de detalle del comprobante.
	$pdftable->table(
         # # required params
         $pdf,
         $page,
         $encabezado3,
         x => 20/mm,
         -w => 175/mm,
         start_y => 240/mm, #795
         next_y  => 240/mm,
         -start_h => 100/mm,
         next_h  => 60/mm,
         # some optional params
         -padding => 2,
         #padding_right => 1,
		 # Con white no se ven las lineas
		 ##draw_border => 'white',
		 border_color => 'white',
         # background_color_odd  => 'lightblue',
         # background_color_even => "#CCCCCC", #cell background color for even rows
         column_props => [
            {
				 min_w => 60,
                 justify => "left",
                 font => $pdf->corefont("Arial Bold", -encoding => "latin1"),
                 font_size => $font_size,
                 #font_color=> 'white',
                 #background_color => '#8CA6C5',
             },
			   {
                 min_w => 300,
                 justify => "left",
                 font => $pdf->corefont("Arial", -encoding => "latin1"),
                 font_size => $font_size,
                 #font_color=> 'white',
                 #background_color => '#8CA6C5',
				 
				},	
	
          ],
          cell_props => [
            [#This is the first(header) row of the table and here wins header_props
			],
            [#Row 2 - Moneda
				{},
				{font_color => 'dark blue',},
			],
		    [#Row 3- importe en dolares
			],
			[#Row 4 - cotizacion
				{},
				{font_color => 'dark blue', font_size => '14',},
			],
			[#Row 5 - importe en pesos
			],
			[#Row 2 
		    ],
			[#Row 2 
		    ],
			[#Row 2 
		    ],
			
           # # etc.
          ],
    );
	
	$pdftable->table(
         # required params
         $pdf,
         $page,
         $firmas,
         x => 40/mm,
         -w => 150/mm,
         start_y => 80/mm, #795
         next_y  => 80/mm,
         -start_h => 100/mm,
         next_h  => 50/mm,
         # some optional params
         -padding => 2,
         padding_right => 2,
		 font_size => $font_size, 
		 padding_top => 1, 
		 padding_bottom => 1, 
		 border_color => 'white',
        # background_color_odd  => 'lightblue',
        # background_color_even => "#CCCCCC", #cell background color for even rows
#         header_props          => { 
#             bg_color   => "#FFFFFF",  # blanco
#             font       => $pdf->corefont("Arial", -encoding => "latin1"),
#             font_size  => 10,
#             repeat     => 1,
#         },
         column_props => [
            {
                #min_w => 150,
                justify => "center",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
			},
            {
                #min_w => 150,
                justify => "center",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
            {
                justify => "center",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
			}
         ],
         cell_props => [
           [#This is the first(header) row of the table and here wins header_props
           ],
           [#Row 2 
           ],
           [#Row 3
           ],
           [#Row 4
           ],
#           # etc.
         ],
    );


   $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintEncabezado -> Fin Encabezado <br>');                         

  return 1;

}    	

sub calculoFechaFactura {

		my $object			= shift;
		my $fecha_emision	= shift;
		
		my $fecha_factura 		= Std::Fecha->new($fecha_emision);
		my $fecha_contable;		
		
		if ( $fecha_factura ){
			my $queryst = "";
		
			if ( $object->getProperty('id_sucursal')  ne 1 )
				{	 $queryst = "SELECT convert(char(10), cierre_con, 111)  as fecha_cierre FROM "  . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaparametroscpa; } 
			else 	
				{ $queryst = "SELECT fecha_cierre FROM dbo.GetParametrosCompra() ";} 
			
			my $queryfechacierre	= Std::Query->new($object->{'CONEXION'});
			my $fechac_rec 			= $queryfechacierre->queryrecord($queryst);
			my $fecha_cierre		= Std::Fecha->new($fechac_rec->{'fecha_cierre'}, '%Y-%m-%d');
		
			if ( $fecha_factura->compara($fecha_cierre, '<=' )){
				# Si la fecha es inferior a la fecha de cierre del modulo contable le sumo un día y esa fecha será la fecha de la factura, asi como la contable.
				my $fecha_nueva = $fecha_cierre->sumodias(1);
				$fecha_factura = $fecha_nueva;
				##$Std::Config::debugging_digikol->ShowOnDebug('La nueva fecha de la factura es : ' . $fecha_factura->getFecha() . '<br>');
			}
		}
		
		$fecha_contable = $fecha_factura;
			
		return ($fecha_contable, $fecha_factura);
		
}

sub getNextIdComprobanteInternoFactura {
	
   my $object	= shift;
		
		
   my $queryncomp	= Std::Query->new($object->{'CONEXION'});
   my $queryst = ""; 
   
   if ( $object->getProperty('id_sucursal') eq 1 ||  $object->getProperty('id_sucursal') eq 7 ||  $object->getProperty('id_sucursal') eq 8  )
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
	   $queryst .= ' FROM  ' . $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobantescpa;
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
		if ( $object->getProperty('id_sucursal') eq 1 || $object->getProperty('id_sucursal') eq 7  || $object->getProperty('id_sucursal') eq 8 )
		{
		   $queryst  = 'UPDATE ' . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaparametroscpa;
		   $queryst .= ' SET   PROX_N_INT =  ' . $prox_n_int . ' + 1 ';
		} else {
		   $queryst  = ' UPDATE ' . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaproximonro;
		   $queryst .= ' SET   PROXIMO_NUMERO =  ' . $prox_n_int . ' + 1 ';
		   $queryst .= " WHERE TABLA  = 'CPA10' AND CAMPO = 'PROX_N_INT' ";
		}
	   # Obtengo el ultimo numero utilizado 
	   $result 	= $queryncomp->ejecutatran($queryst);
   }    
   return ($result, $prox_n_int);
		
}


sub updateCCProveedor {
	my $object	= shift;
	
	$Std::Config::debugging_digikol->ShowOnDebug('PROVEEDOR A ACTUALIZAR: ' . $object->getProperty('COD_PROVEE') . " --- "  . '<br>');
	my $queryst 		= " UPDATE " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaproveedores;
	$queryst 		   .= " SET [SALDO_CC]			 = [SALDO_CC] 			+ " .  $object->getProperty('IMPORTE_TO') .
						  " ,   [SALDO_CC_UNIDADES]	 = [SALDO_CC_UNIDADES]  + " .  $object->getProperty('UNIDADES') .
						  " WHERE COD_PROVEE ='" . $object->getProperty('COD_PROVEE') . "' ";
	$Std::Config::debugging_digikol->ShowOnDebug('update proveedor: ' . $queryst . " --- "  . '<br>');
	my $queryncomp		= Std::Query->new($object->{'CONEXION'});
			
	return $queryncomp->ejecutatran($queryst);
}


sub generoID_imagen {
					
	my $object	= shift;
						 
	my $query	= Std::Query->new($object->{'CONEXION'});
   
	my $queryst="";
	my $result = "";
																			 
	   

    # Actualizo el nuevo valor
    $queryst  =" UPDATE seg_parametros ";
    $queryst .=" SET    valor = valor + 1 ";
    $queryst .=" WHERE  parametro = 'NUMERO_IMG_NCI'" ;

	$result= $query->ejecutatran($queryst);

    # Recupero el nuevo valor
    $queryst  =" SELECT valor ";
    $queryst .=" FROM   seg_parametros ";
    $queryst .=" WHERE parametro = 'NUMERO_IMG_NCI'" ; 

	$query->ejecuta($queryst);

	my $query_rec = $query->queryrecord($queryst);

	my $id_imagen = $Tango::Config::NCI_letra_img . $query_rec->{'valor'};
	$Std::Config::debugging_digikol->ShowOnDebug('Imagen NCI --> : ' . $id_imagen . " --- "  . '<br>');
	$object->setProperty('LEYENDA', $id_imagen);

    return $result;

}

sub getImagen {
	my $object			= shift;
	
    
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $result = "";

	$queryst.="SELECT id_imagen ";
	$queryst.=" FROM ";
	$queryst.="  isa_operaciones_imagenes ";
	$queryst.=" WHERE T_COMP	 = '" . 	$object->getProperty('T_COMP') . "' ";
	$queryst.="   AND N_COMP 	 =  '" . 	$object->getProperty('N_COMP') . "' COLLATE Latin1_General_100_CS_AS ";
	$queryst.="   AND COD_PROVEE = '" . 	$object->getProperty('COD_PROVEE') . "' ";
	$queryst.="   AND id_sucursal = '" . 	$object->getProperty('id_sucursal') . "' ";
	
	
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
			
			if ($programa ne 'lisncsproveexope'){
				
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

# sub existeReclamo() {
	# my $object			= shift;
	
    
	
	# my $conexionbdRemCRM = Std::BD->conectoRemotoCRM(); 
	# my $queryst="";
	# my $query      = Std::Query->new( $conexionbdRemCRM->conexion() );
	# my $result = "";

	# my $sucursalaux = Ope::Sucursal->new($object->{'CONEXION'}, $object->getProperty('id_sucursal'));
	
	# $queryst.="SELECT 'Y' existe ";
	# $queryst.=" FROM comp_ComprobantesReclamados ";
	# $queryst.=" WHERE t_comp	 	= '" . $object->getProperty('T_COMP') . "' ";
	# $queryst.="   AND n_comp 	 	=  '" . $object->getProperty('N_COMP') . "' ";
	# $queryst.="   AND cod_provee 	= '" . $object->getProperty('COD_PROVEE') . "' ";
	# $queryst.="   AND id_sucursal 	= '" . $object->getProperty('id_sucursal') . "' ";
	# $queryst.="   AND procesado		= 1 ";
	
	# $Std::Config::debugging_digikol->ShowOnDebug('NC.pm --> Existe Reclamo ??? : ' . $queryst . " --- "  . '<br>');
	# my $existe_rec 			= $query->queryrecord($queryst);
	
	# my $v_reclamo = $existe_rec->{'existe'};
	
	# if ( $v_reclamo ) 
	# { 
	
		# $sucursalaux->getSucursalCRM();
	
		# $queryst =" SELECT c.StatusCode as Estado ";
		# $queryst.=" FROM CrmTest_MSCRM.dbo.axx_comprobantes c,  CrmTest_MSCRM.dbo.AccountBase a ";
		# $queryst.=" WHERE c.axx_TipodeComprobanteName 	= '" . $object->getProperty('T_COMP') . "' ";
		# $queryst.="   AND c.Subject 	 				= '" . $object->getProperty('N_COMP') . "' ";
		# $queryst.="   AND a.axx_CodigodeProveedor 		= '" . $object->getProperty('COD_PROVEE') . "' ";
		# $queryst.="   AND c.axx_procedencia 			=  " . $sucursalaux->getProperty('id_empresa_CRM') . " ";
		# $queryst.="   AND c.axx_Empresa 				= a.AccountId ";
		
		# $Std::Config::debugging_digikol->ShowOnDebug('NC.pm --> Estado del Comprobante en CRM ??? : ' . $queryst . " --- "  . '<br>');
		# my $status_rec 			= $query->queryrecord($queryst);
		
		# $Std::Config::debugging_digikol->ShowOnDebug('NC.pm --> Status CRM ??? : ' . $status_rec->{'Estado'} . " --- "  . '<br>');
		# if ($status_rec->{'Estado'} eq 2 or !$status_rec->{'Estado'})
		# {
			# ## El comprobante fue cerrado
			# $v_reclamo = 0;
		# }
	# }
	
	
			
	# return $v_reclamo ;
	
# }	

sub vinculoImagen {
	
	my $object	= shift;
	

	### Busco la empresa correcta
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $result = "";

	$queryst.="SELECT id_empresa ";
	$queryst.=" FROM ";
	$queryst.="  isa_comprobantes.dbo.cmp_empresas ";
	$queryst.=" WHERE id_sucursal	 = " . 	$object->getProperty('id_sucursal') . " ";
		
	$Std::Config::debugging_digikol->ShowOnDebug('Existe empresa ??? : ' . $queryst . " --- "  . '<br>');
	my $existe_rec 			= $query->queryrecord($queryst);
	my $id_empresa			= $existe_rec->{'id_empresa'};
	
	## inserto imagen el la base de comprobantes
	if ( $id_empresa )
	{
	
		$queryst =" INSERT INTO isa_comprobantes.dbo.cmp_comprobantes ( ";
		$queryst.="  [id_empresa] ,[cod_provee],[provee_nombre],[CUIT]
					 ,[tipo_comp] ,[nro_comp]  ,[fecha_vto]    ,[fecha_recep]
					 ,[id_imagen]) ";
		$queryst.=" VALUES ( ";
		$queryst.=" " . $id_empresa ;
		$queryst.=", '" . $object->getProperty('COD_PROVEE') . "' " ;
		$queryst.=", '" . $object->getProperty('NOM_PROVEE') . "' " ;
		$queryst.=", '" . $object->getProperty('CUIT') . "' " ;
		$queryst.=", '" . $object->getProperty('T_COMP') . "' " ;
		$queryst.=", '" . $object->getProperty('N_COMP') . "' " ;
		$queryst.=", '" . $object->getProperty('FECHA_EMIS') . "' " ;
		$queryst.=", getdate() " ;
		$queryst.=", '" . $object->getProperty('LEYENDA') . "'); " ;
		
		$Std::Config::debugging_digikol->ShowOnDebug('Inserto comprobante  : ' . $queryst . " --- "  . '<br>');
		$query->inittran(); 
	
		$result= $query->ejecutatran($queryst);
	
		if ($result) 
		{	
			$Std::Config::debugging_digikol->ShowOnDebug('No se pudo guardar imagen en la base de comprobantes.<br>');
			$query->rollbacktran(); 
			return ( $result );
		}
		$query->committran(); 
	
	}
	return $result;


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
	
	$Std::Config::debugging_digikol->ShowOnDebug('Sigo....modifico el comprobante de crédito ....<br>');
	$result = $object->updateNC($sucursal_aux);
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló modificación el comprobante de crédito .....<br>');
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
	###$query->rollbacktran(); 
	$query->committran(); 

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
	
	$Std::Config::debugging_digikol->ShowOnDebug('NC.pm -->graboAuditoriaAprobación: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	return $result;
}	

sub updateNC {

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
						  
	$Std::Config::debugging_digikol->ShowOnDebug('NC.pm --> update comprobante: ' . $queryst . " --- "  . '<br>');
	my $queryncomp		= Std::Query->new($object->{'CONEXION'});
			
	return $queryncomp->ejecutatran($queryst);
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
	$result = $object->updateNC($sucursal_aux, 'D');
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
	
	$Std::Config::debugging_digikol->ShowOnDebug('NC.pm -->borroAuditoriaAprobacion: ' . $txtconsulta . " --- "  . '<br>');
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
	$Std::Config::debugging_digikol->ShowOnDebug('NC.pm --> getTotalIIBB --> ' . $queryst . " --- "  . '<br>');
	my $existe_rec 			= $query->queryrecord($queryst);
	
	return $existe_rec->{'imp_ibb'} ;

}

sub getTotalIVA {
	my $object	= shift;
	
	
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	
	$queryst.="	SELECT SUM ( importe ) as imp_iva " ;
	$queryst.=" FROM " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaotrosimpuestos . " oi ";
	$queryst.=" WHERE oi.COD_IMPUES = '56' ";
	$queryst.="   AND oi.NCOMP_IN_C =  "  . $object->getProperty('NCOMP_IN_C');
	$queryst.="   AND oi.TCOMP_IN_C =  '" . $object->getProperty('TCOMP_IN_C') . "' ";
	$queryst.="   AND oi.COD_PROVEE =  '" . $object->getProperty('COD_PROVEE') . "' ";
	$Std::Config::debugging_digikol->ShowOnDebug('NC.pm --> getTotalIVA --> ' . $queryst . " --- "  . '<br>');
	my $existe_rec 			= $query->queryrecord($queryst);
	
	return $existe_rec->{'imp_iva'} ;

}

sub equal {
    my ($A, $B, $dp) = @_;

    return sprintf("%.${dp}g", $A) eq sprintf("%.${dp}g", $B);
}
1;
