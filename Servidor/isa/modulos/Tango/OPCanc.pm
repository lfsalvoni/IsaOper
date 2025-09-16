#!/usr/bin/perl
##############################################################################
# Nombre Clase:   Ordenes de Pago
# Ubicación:  Tango
# Descripción:   Administra las Ordenes de Pago en Tango
#
# Version:        1.00
# Fecha de Release:    09/03/2013
# Autor:        Martha Quinteros
##############################################################################
package Tango::OPCanc;
use strict;

use Sys::Hostname;
use Ope::TipoCambio;
use Ope::Articulo;
use Std::Fecha;
use Std::Hora;
use Tango::Cbte_CPA;
use Date::Simple('date','today','ymd');
use PDF::API2;
use PDF::Table;
use Number::Format;
use constant mm => 25.4 / 72;

# Creación del objeto
sub new {
  my $class         = shift;
  my $conexion      = shift;
  my $nro_op        = shift;
  my $estado_op		= shift;
  
  my $object = {};

  bless $object, $class;
  $object->setProperty( 'CONEXION', $conexion );

  if ( $nro_op  ne "" ) {
    # no hago nado por ahora....
  }
  else {
    $object->inicializoOPCanc($estado_op);
  }

  return $object;
}

# Se inicializa el objeto
sub inicializoOPCanc{
  my $object 	= shift;
  my $estado_op	= shift;

  my $obj_fecha = Std::Fecha->new(); #Incializo Objeto fecha con Fecha de Hoy
  my $obj_hora  = Std::Hora->new();  #Incializo Objeto fecha con Hora Actual

  #$Std::Config::debugging_digikol->ShowOnDebug('inicializoOP <br>');
  #$Std::Config::debugging_digikol->ShowOnDebug('inicializoOP ESTADO: ' . $estado_op . '<br>');
  my $hostlocal = hostname;

  my $obj_fecha_null = Std::Fecha->new('1800-01-01', '%Y-%m-%d');
  my $estado = "";
  
  if ( $estado_op )
  {
	$estado = $estado_op;
   }else{
   	$estado = 'IMP';
   }	

  ### CAMPOS TANGO
  $object->setProperty('ID_CPA04',  'NULL');     #  Identidad de la tabla de tango
  $object->setProperty('FILLER',        '');    #
  $object->setProperty('BARRA_FON',      0);      #  Está en 0 para todas las facturas de proveedores de ISA
  $object->setProperty('CAI',          '');    # Nro. al  pie de las facturas. No lo ingresan.
  $object->setProperty('CAT_IVA',        '');    # lo completo en la clase al asignar el proveedor
  $object->setProperty('CITI_OPERA',      '');    # Siempre exenta
  $object->setProperty('CITI_TIPO',      '');    # Simpre es "No informa".
  $object->setProperty('COD_GASTO',      '');    #  No se usa en ISA
  $object->setProperty('COD_PROVEE',      '');    # COMPLETAR -- lo completo en la clase al asignar el proveedor
  $object->setProperty('COD_SECTOR',      '');    # COMPLETAR --  lo completo con el nro_ext_operacion
  $object->setProperty('COMP_AFIP',      0);      # 
  $object->setProperty('COND_COMPR',      0);      #  Condición de compra. Pago a 15 días.
  $object->setProperty('CONTABILIZ',      0);    #  
  $object->setProperty('CONTFISCAL',      0);    #  
  $object->setProperty('COTIZACION',      0.0);    #  COMPLETAR -- lo completo con la cotización ingresada
  $object->setProperty('DESPACHO',      '');    #  
  $object->setProperty('ESTADO',        $estado);    #  
  $object->setProperty('ESTADO_STK',      '');    #  
  $object->setProperty('FECHA_CONT',      '');    #  COMPLETAR -- Fecha contable
  $object->setProperty('FECHA_EMIS',      '');    #  COMPLETAR -- Fecha emision
  $object->setProperty('FECHA_VTO',      $obj_fecha_null->getFecha('DB'));    #  Fecha vto nula
  $object->setProperty('IMPORTE_AN',      0);    #   -- Importe  1 
  $object->setProperty('IMPORTE_BO',      0);    #   -- Importe  2 
  $object->setProperty('IMPORTE_EX',      0);    #  COMPLETAR -- Importe  3 . Alguno de los tres tiene valor según si el importe está gravado o no.
  $object->setProperty('IMPORTE_FL',      0);      #  Importe  4 . Creo es que flete no??
  $object->setProperty('IMPORTE_IN',      0);    #   -- Importe  5 . 
  $object->setProperty('IMPORTE_NE',      0);    #   -- Importe  6 . 
  $object->setProperty('IMPORTE_TO',      0);    #  COMPLETAR -- Importe  7 . SIEMPRE EN PESOS   Alguno de estos últimos tres tiene valor si el importe está gravado
  $object->setProperty('IMPORTE_TO_APPLY',      0);    #  
  $object->setProperty('IMPORTE_TO_SUM_CBTE', 0);    #  COMPLETAR -- Importe  7 . SIEMPRE EN PESOS   Alguno de estos últimos tres tiene valor si el importe está gravado
  $object->setProperty('IMPORTE_TO_SUM_COTIZ_CBTE', 0);    #  COMPLETAR -- Importe  7 . SIEMPRE EN PESOS   Alguno de estos últimos tres tiene valor si el importe está gravado
  $object->setProperty('INC_II',        0);    #  ???? SI INCLUYE IMPUESTOS INTERNOS (FALSO)
  $object->setProperty('INC_IVA',        0);    #  ????? SI INCLUYE IVA (CREO QUE ES FALSO,TENDRIA QUE VER LA BASE DE ISA)
  $object->setProperty('LEYENDA',        ''),    # COMPLETAR -- Se graba unos datos el numero de op y el buque
  $object->setProperty('LOTE',        0);    
  $object->setProperty('MON_CTE',        '');    # COMPLETAR -- 0/1 según si es dolares o moneda local
  $object->setProperty('N_COMP',        '');    # COMPLETAR -- Se carga el numero del comprobante
  $object->setProperty('N_COMP_FON',      '');  # No se usa.
  $object->setProperty('NCOMP_IN_C',      0);  # COMPLETAR -- comprobante interno. Lo obtengo del la tabla de parametros
  $object->setProperty('PORC_BONIF',      0);  # Bonificacion...supuestamente no lo usan pero hay cargados distintos porcentajes.
  $object->setProperty('SUBT_EXENT',      0);  # COMPLETAR -- ????? ES EL IMPORTE EXENTO
  $object->setProperty('SUBT_GRAVA',      0);  #  -- ?????ES EL IMPORTE GRAVADO
  $object->setProperty('TIPO_ASIEN',      '');  # Asiento contable para las facturas remito
  $object->setProperty('TIPO_COMPR',      '');  # Aparentemente el valor es siempre A ??
  $object->setProperty('TIPO_IMPOR',      '');  # Aparentemente el valor es siempre A ??
  $object->setProperty('T_COMP',        'O/P');    # Tipo de comprobante
  $object->setProperty('T_COMP_FON',      '');  # No se usa
  $object->setProperty('TCOMP_IN_C',      'OP');  #  Tipo de comprobante interno para facturas remito
  $object->setProperty('UNIDADES',      '');  #  COMPLETAR -- Tipo de comprobante interno para facturas remito
  $object->setProperty('COD_IVA1',      '0');  #   -- Solo tiene valor aquel código de iva asociado a esta
  $object->setProperty('COD_IVA2',      '0');  #   -- factura según lo seleccionado de la tabla de alícuotas
  $object->setProperty('COD_IVA3',      '0');  #   -- 
  $object->setProperty('COD_IVA4',      '0');  #   -- 
  $object->setProperty('COD_IVA5',      '0');  #   -- 
  $object->setProperty('PORC_IVA1',      '0');  #  -- 
  $object->setProperty('PORC_IVA2',      '0');  #  -- 
  $object->setProperty('PORC_IVA3',      '0');  #  -- 
  $object->setProperty('PORC_IVA4',      '0');  #  -- 
  $object->setProperty('PORC_IVA5',      '0');  #  -- 
  $object->setProperty('IMP_IVA1',      '0');  #  --   
  $object->setProperty('IMP_IVA2',      '0');  #  --   
  $object->setProperty('IMP_IVA3',      '0');  #  --   
  $object->setProperty('IMP_IVA4',      '0');  #  --   
  $object->setProperty('IMP_IVA5',      '0');  #  --   
  $object->setProperty('ESTADO_AUT',      '');  #   Parece no usarse
  $object->setProperty('HORA',      $obj_hora->getHora('%H%M%S'));  # hora real
  $object->setProperty('TERMINAL',   $hostlocal );
  $object->setProperty('USUARIO',   'ISA' );
  $object->setProperty('DIFERENCIA',      'N');    # 
  $object->setProperty('EXPORTADO',      0);    # 
  $object->setProperty('NRO_SUCURS',      0);    # sucursal
  $object->setProperty('CCONTROL',      '');    # vacio ....???
  $object->setProperty('BO_AUTORIZ',      0);    # 
  $object->setProperty('DOC_ELECTR',      '');    #  No se usa
  $object->setProperty('BO_TIPO_COMPRA',   0);    #  No se usa
  $object->setProperty('CAICAE_VTO',  $obj_fecha_null->getFecha('DB'));    # 
  $object->setProperty('MO_NO_CRED',      '');    #  ?????
  $object->setProperty('INF_IVA',        'S');   #  ?????
  $object->setProperty('CAICAE',        '');    #  ?????
  $object->setProperty('CERRADO',        1);    #  ?????
  $object->setProperty('GENERA_ASIENTO',        'N');    #  ?????
  $object->setProperty('LOG_USUARIO',     '');
  $object->setProperty('RG_3685_IVA_COMISION',      0); 
  $object->setProperty('RG_3685_TIPO_OPERACION_COMPRAS',      '');
  $object->setProperty('RG_3685_COMPROBANTE_COMPRAS',     '');
  $object->setProperty('COD_CLASIF',        '888899');    #  ?????
  $object->setProperty('OP_NETO_GRAVADO_PAGO_CUENTA',  0);
  $object->setProperty('OP_IMPORTE_TOTAL_PAGO_CUENTA', 0);
  $object->setProperty('OP_IMPORTE_SIN_IVA_PAGO_CUENTA', 0);
  
  $object->setProperty('LIST_PRO_PRC',    '');

  # INICIALIZO VALORES DEFAULT PARA LINEAS DE FACTURAS
  
   $object->setProperty('IMPUTACION_MODIFICADA',     'N');
  $object->setProperty('COD_CPA01',     '');  
  
  $object->setProperty('CANTLINES',   0 ); 
  $object->setProperty('CANTLINESRET',   0 ); 
  $object->setProperty('CANTLINESFON',   0 ); 
    
  ## Valores para la tabla CPA29
  ##$txtconsulta .= " , '"   .   $object->getProperty('CAT_IVA') . "' ";  
  $object->setProperty('T_COMP' , 'O/P') ;  
  $object->setProperty('T_COMP_PAG', 'O/P') ;  
  $object->setProperty('N_CERT_REL', '');  
  $object->setProperty('T_RET_CPR', 'RET') ;  
  $object->setProperty('BASE_CALCU', 0.00) ;
  
  ## Valores para la tabla SBA04 - Cabecera de movimientos de tesoreria.
  $object->setProperty('TMC_BARRA',   0 );
  $object->setProperty('TMC_CERRADO',   0 );
  $object->setProperty('TMC_CLASE',   2 );
  $object->setProperty('TMC_CONCEPTO',  'PAGOS A PROVEEDORES' );
  $object->setProperty('TMC_EXPORTADO',  0 );
  $object->setProperty('TMC_EXTERNO',   1 );
  $object->setProperty('TMC_HORA',      $obj_hora->getHora('%H%M%S'));  # hora real
  $object->setProperty('TMC_PASE',   0 );
  $object->setProperty('TMC_SITUACION',   'N' );
  $object->setProperty('TMC_TERMINAL',   $hostlocal );
  $object->setProperty('TMC_USUARIO',   'ISA' );
  $object->setProperty('TMC_LOTE', 0);
  $object->setProperty('TMC_LOTE_ANU', 0);
  $object->setProperty('TMC_SUCUR_ORI', 0) ;
  $object->setProperty('TMC_FECHA_ORI', $obj_fecha_null->getFecha('DB'));
  $object->setProperty('TMC_C_COMP_ORI', '');
  $object->setProperty('TMC_N_COMP_ORI', '') ;
  $object->setProperty('TMC_BARRA_ORI', 0);
  $object->setProperty('TMC_GENERA_ASIENTO', 'S');
  $object->setProperty('TMC_FECHA_ULT_MODIF', $obj_fecha_null->getFecha('DB')) ;  
  $object->setProperty('TMC_ID_SBA02', 3) ;
  $object->setProperty('TMC_COD_GVA14', '') ;
  $object->setProperty('TMC_OBSERVACIONES', '') ;
  $object->setProperty('TMC_TIPO_COD_RELACIONADO', 'P');
  $object->setProperty('TMC_CN_ASTOR','S');
  $object->setProperty('TMC_TRANSFERENCIA_DEVOLUCION_CUPONES', 'N');
   
  ## Valores para la tabla SBA05 - Detalle  de movimientos de tesoreria.
  $object->setProperty('TMD_CHEQUES',0.0);
  $object->setProperty('TMD_COD_OPERAC','');
  $object->setProperty('TMD_CONCILIADO',0);
  $object->setProperty('TMD_COTIZ_MONE',1.0);
  $object->setProperty('TMD_EFECTIVO',0.0);
  $object->setProperty('TMD_FECHA_CONC',$obj_fecha_null->getFecha('DB'));
  $object->setProperty('TMD_LEYENDA','');
  $object->setProperty('TMD_VA_DIRECTO','N');
  $object->setProperty('TMD_CONC_EFTV',0);
  $object->setProperty('TMD_F_CONC_EFT',$obj_fecha_null->getFecha('DB'));
  $object->setProperty('TMD_COMENTARIO','');
  $object->setProperty('TMD_COMENTARIO_EFT','');     
  
  ## Default tabla cheques propios
  $object->setProperty('TCP_CLEARING',0); 
  $object->setProperty('TCP_DIAS',0); 
  $object->setProperty('TCP_ESTADO','E');
  $object->setProperty('TCP_FECHA_CONC',$obj_fecha_null->getFecha('DB'));
  $object->setProperty('TCP_FECHA_PASA',$obj_fecha_null->getFecha('DB'));
  $object->setProperty('TCP_FECHA_RECH',$obj_fecha_null->getFecha('DB'));
  $object->setProperty('TCP_F_REGISTRO',$obj_fecha_null->getFecha('DB'));
  $object->setProperty('TCP_HIST_EMI',0);
  $object->setProperty('TCP_HIST_PASAJ',0);
  $object->setProperty('TCP_HIST_RECH',0);  
  $object->setProperty('TCP_M_CONC_EMI',0);
  $object->setProperty('TCP_M_CONC_RCH',0);  
  $object->setProperty('TCP_N_COMP_PAS','');
  $object->setProperty('TCP_N_COMP_RCH','');  
  $object->setProperty('TCP_TIPO_CHEQU','C');  
  $object->setProperty('TCP_T_COMP_PAS','');
  $object->setProperty('TCP_T_COMP_RCH','');  
  $object->setProperty('TCP_COMENTARIO','');
  $object->setProperty('TCP_RENGLON_EMI',0);
  $object->setProperty('TCP_FECHA_EXTRACTO_RECH',$obj_fecha_null->getFecha('DB'));    
  $object->setProperty('TCP_COMENTARIO_RECH','');
  $object->setProperty('TCP_COBSERVACIONES','');
  $object->setProperty('TCP_RENGLON_PASA',0);
  $object->setProperty('TCP_ULT_RENGLON',1);
  $object->setProperty('TCP_RENGLON_RECH',0);  
      
  $object->setProperty('ASTOR_SB_USUARIO_CONTABILIZACION',  'ISA' ); 
  $object->setProperty('ASTOR_SB_TERMINAL_CONTABILIZACION', $hostlocal );
      	  
  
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
  my $object = shift;
  my $campo  = shift;
  my $linea   = shift; 
  my $valor  = shift;

  $object->{$campo}->{$linea} = $valor;
  return $object->{$campo}->{$linea};
}


sub getNextLineOrden {
    my $object = shift; 
  $object->{'CANTLINESORDER'}++;
  return $object->{'CANTLINESORDER'};
}

sub getMaxLineOrden {
    my $object = shift; 
  return $object->{'CANTLINESORDER'};
}

sub addLineOrden {
  my $object      	= shift;
  my $t_comp      	= shift;
  my $n_comp      	= shift;
  my $cod_provee    = shift;
  my $unidades    	= shift;
  my $total      	= shift;
  my $neto      	= shift;
  my $exento      	= shift;
  my $moneda      	= shift;
  my $cotiz_cbte	= shift;
  my $fecha_emis    = shift;
  my $cod_sector	= shift;
  my $fecha_vto		= shift;
  my $tcomp_apli    = shift;
  my $ncomp_apli    = shift;
  

	my $calling_sequence = "  OPCanc.AddLineOrder ";
	$Std::Config::debugging_digikol->ShowOnDebug('<br>+=============== Inicio ' . $calling_sequence . ' =============+<br>');

    # ================================================================================
	# ACUMULO TOTAL DE PAGO PESOS SEGUN SUMATORIA DE CBTES
	# ================================================================================
	my $signo = 1; 
	if ($t_comp  eq 'N/C' or $t_comp eq 'NCI' or $t_comp eq 'PRC' or $t_comp eq 'O/P') {
		$signo = -1; 
	}

	my $errores   = "";
	my $txtconsulta = "";
	
	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '+=============== AddLineOrderFAC M A M: Busco la posicion =============+<br>');
	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . 'Indice en AddLineOrderFAC M A M: Busco la posicion <br>');
	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . 'Indice en AddLineOrderFAC M A M: t_comp ' . $t_comp . ' <br>');
	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . 'Indice en AddLineOrderFAC M A M: n_comp ' . $n_comp . ' <br>');
	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . 'Indice en AddLineOrderFAC M A M: tcomp_apli ' . $tcomp_apli . ' <br>');
	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . 'Indice en AddLineOrderFAC M A M: ncomp_apli ' . $ncomp_apli . ' <br>');
	# Busco la posicion donde insertarlo
	my $i = 1; 
	BREAK: {
		for ( ;$i <= $object->getMaxLineOrden(); $i++) {
			# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.    BuscoFAC M A M: POSICION ' . $i . ' <br>');
			# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.    BuscoFAC M A M: l_t_comp ' . $object->getLineProperty('LOR_T_COMP', $i) . ' <br>');
			# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.    BuscoFAC M A M: l_n_comp ' . $object->getLineProperty('LOR_N_COMP', $i) . ' <br>');
			# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.    BuscoFAC M A M: l_t_comp_apli ' . $object->getLineProperty('LOR_TCOMP_APLICA', $i) . ' <br>');
			# # $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.    BuscoFAC M A M: l_n_comp_apli ' . $object->getLineProperty('LOR_NCOMP_APLICA', $i) . ' <br>');
	  
			# Reviso el ordenamiento
			if ( $t_comp eq 'FAC' ) {		
				#$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.    BuscoFAC M A M: FAC <br>');
				if ( $object->getLineProperty('LOR_T_COMP', $i) eq 'FAC' )  {
					#$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.    BuscoFAC M A M: FAC & FAC  <br>');
					if ( $unidades <= $object->getLineProperty('LOR_UNIDADES', $i))  {
						#$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.    BuscoFAC M A M: BREAK FAC & FAC <br>');
						last BREAK;
					}
				} else { 
					if ( $n_comp lt $object->getLineProperty('LOR_NCOMP_APLICA', $i)
					    || $n_comp eq $object->getLineProperty('LOR_NCOMP_APLICA', $i) )  {
						#$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.    BuscoFAC M A M: BREAK FAC & N/C <br>');
						last BREAK;
					}			
				}
			} 

			if ( $t_comp eq 'N/C' or $t_comp eq 'NCI'  or $t_comp eq 'N/D' ) {		
				if ( $object->getLineProperty('LOR_T_COMP', $i) eq 'FAC' )  {
					if ( $ncomp_apli lt $object->getLineProperty('LOR_N_COMP', $i))  {
						#$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.    BuscoFAC M A M: BREAK N/C & FAC <br>');
						last BREAK;
					}
				} else {
					if ( $ncomp_apli lt $object->getLineProperty('LOR_NCOMP_APLICA', $i))  {
						#$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.    BuscoFAC M A M: BREAK N/C & N/C < <br>');
					   last BREAK;
					} else {	
						if ($ncomp_apli	eq $object->getLineProperty('LOR_NCOMP_APLICA', $i)) {
							if ( $n_comp lt $object->getLineProperty('LOR_N_COMP', $i))  {
								#$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.    Busco: BREAK N/C & N/C = <br>');
								last BREAK;
							}
						}
					}			
				}
			} 
		}
	} # BREAK
	# muevo desde el ultimo a la posicion donde debo insertar el objeto 

	#$Std::Config::debugging_digikol->ShowOnDebug('Indice en AddLineOrder: Muevo la info existente despues de la posicion '. $i . ' <br>');
	my $indice = $object->getNextLineOrden(); 
	for ( ; $indice > $i && $indice > 1; $indice--) {
		$object->setLineProperty('LOR_T_COMP',       		$indice, $object->getLineProperty('LOR_T_COMP', 		$indice-1));
		$object->setLineProperty('LOR_N_COMP',     			$indice, $object->getLineProperty('LOR_N_COMP', 		$indice-1));
		$object->setLineProperty('LOR_COD_PROVEE',  		$indice, $object->getLineProperty('LOR_COD_PROVEE', 	$indice-1));
		$object->setLineProperty('LOR_UNIDADES',     		$indice, $object->getLineProperty('LOR_UNIDADES', 		$indice-1));
		$object->setLineProperty('LOR_IMPORTE_TO',   		$indice, $object->getLineProperty('LOR_IMPORTE_TO', 		$indice-1));
		$object->setLineProperty('LOR_IMPORTE_NE',   		$indice, $object->getLineProperty('LOR_IMPORTE_NE', 	$indice-1));
		$object->setLineProperty('LOR_IMPORTE_EX',   		$indice, $object->getLineProperty('LOR_IMPORTE_EX', 	$indice-1));
		$object->setLineProperty('LOR_MON_CTE',     		$indice, $object->getLineProperty('LOR_MON_CTE', 		$indice-1));
		$object->setLineProperty('LOR_FECHA_EMIS',   		$indice, $object->getLineProperty('LOR_FECHA_EMIS', 	$indice-1));
		$object->setLineProperty('LOR_COD_SECTOR',     		$indice, $object->getLineProperty('LOR_COD_SECTOR',		$indice-1));
		$object->setLineProperty('LOR_FECHA_VTO',   		$indice, $object->getLineProperty('LOR_FECHA_VTO', 		$indice-1));
		$object->setLineProperty('LOR_COTIZACION_CBTE', 	$indice, $object->getLineProperty('LOR_COTIZACION_CBTE',$indice-1));
		$object->setLineProperty('LOR_TCOMP_APLICA',   	  	$indice, $object->getLineProperty('LOR_TCOMP_APLICA', 	$indice-1));
		$object->setLineProperty('LOR_NCOMP_APLICA',      	$indice, $object->getLineProperty('LOR_NCOMP_APLICA', 	$indice-1));
		$object->setLineProperty('LOR_UNIDADES_APLI',     	$indice, $object->getLineProperty('LOR_UNIDADES_APLI', 	$indice-1));
		$object->setLineProperty('LOR_IMPORTE_TO_APLI',   	$indice, $object->getLineProperty('LOR_IMPORTE_TO_APLI', 	$indice-1));
		$object->setLineProperty('LOR_IMPORTE_NE_APLI',   	$indice, $object->getLineProperty('LOR_IMPORTE_NE_APLI', 	$indice-1));
		$object->setLineProperty('LOR_IMPORTE_EX_APLI',   	$indice, $object->getLineProperty('LOR_IMPORTE_EX_APLI', 	$indice-1));
		$object->setLineProperty('LOR_MON_CTE_APLI',      	$indice, $object->getLineProperty('LOR_MON_CTE_APLI', 	$indice-1));
		$object->setLineProperty('LOR_FECHA_EMIS_APLI',   	$indice, $object->getLineProperty('LOR_FECHA_EMIS_APLI', 	$indice-1));
		$object->setLineProperty('LOR_COTIZACION_APLI',   	$indice, $object->getLineProperty('LOR_COTIZACION_APLI', 	$indice-1));  
		$object->setLineProperty('LOR_FECHA_VTO_APLI',    	$indice, $object->getLineProperty('LOR_FECHA_VTO_APLI', 	$indice-1));  

		
	
	}

	#$Std::Config::debugging_digikol->ShowOnDebug('Indice en AddLine: Inserto la nueva info en la posicion ' . $indice . ' <br>');

	# INSERTO LOS VALORES PARA  EL COMPROBANTE IMPUTADO EN LA POSCION QUE LE CORRESPONDE
	my $fecha_emision 		= Std::Fecha->new($fecha_emis );
	my $fecha_ven			= Std::Fecha->new($fecha_vto);
	$object->setLineProperty('LOR_T_COMP',       		$indice, $t_comp);
	$object->setLineProperty('LOR_N_COMP',			$indice, $n_comp);
	$object->setLineProperty('LOR_COD_PROVEE',  		$indice, $cod_provee);
	$object->setLineProperty('LOR_UNIDADES',     		$indice, $unidades);
	$object->setLineProperty('LOR_IMPORTE_TO',   		$indice, $total);
	$object->setLineProperty('LOR_IMPORTE_NE',   		$indice, $neto);
	$object->setLineProperty('LOR_IMPORTE_EX',   		$indice, $exento);
	$object->setLineProperty('LOR_MON_CTE',     		$indice, $moneda);
	$object->setLineProperty('LOR_FECHA_EMIS',   		$indice, $fecha_emision->getFecha('DB')); ## Agregarle 
	$object->setLineProperty('LOR_COD_SECTOR',		$indice, $cod_sector);
	$object->setLineProperty('LOR_FECHA_VTO',			$indice, $fecha_ven->getFecha('DB'));
	$object->setLineProperty('LOR_COTIZACION_CBTE',	$indice, $cotiz_cbte);
	$object->setLineProperty('LOR_TCOMP_APLICA',   	$indice, "");
	$object->setLineProperty('LOR_NCOMP_APLICA',   	$indice, "");
    $object->setLineProperty('LOR_UNIDADES_APLI',   	$indice, "");
    $object->setLineProperty('LOR_IMPORTE_TO_APLI',   $indice, "");
    $object->setLineProperty('LOR_IMPORTE_NE_APLI',   $indice, "");
    $object->setLineProperty('LOR_IMPORTE_EX_APLI',   $indice, "");
    $object->setLineProperty('LOR_MON_CTE_APLI',     	$indice, "");
    $object->setLineProperty('LOR_FECHA_EMIS_APLI',   $indice, "");
    $object->setLineProperty('LOR_COTIZACION_APLI',   $indice, "");  
	$object->setLineProperty('LOR_FECHA_VTO_APLI',   	$indice, "");  

	## Tengo que traer los datos del comprabante aplicado a la nc
  if ( $tcomp_apli ) {
	#$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . ' Recupero Datos Comprobante Aplicado <br>');
	my $fechaaux = Std::Fecha->new();
	## existe comprobante aplicado, busco los datos.
    $txtconsulta  = "  SELECT cp4.T_COMP, cp4.N_COMP, cp4.COD_PROVEE, cp4.IMPORTE_TO, cp4.IMPORTE_NE, cp4.IMPORTE_EX, cp4.UNIDADES, ";
	$txtconsulta .= "			cp4.MON_CTE, cp4.FECHA_EMIS, cp4.COTIZACION, " . $fechaaux->getSqlServerSelect('cp54.FECHA_VTO', 'FECHA_VTO') ;
    $txtconsulta .= "  FROM isa_comprobantes_cpa_tango cp4 ";
	$txtconsulta .= "  			LEFT JOIN isa_cuotas_fac_tango  cp54 ON ( cp4.T_COMP = cp54.T_COMP ";
	$txtconsulta .= "  														AND cp4.N_COMP = cp54.N_COMP ";
	$txtconsulta .= "  														AND cp4.COD_PROVEE = cp54.COD_PROVEE ) ";
    $txtconsulta .= " WHERE 1= 1";
    $txtconsulta .= " AND  cp4.T_COMP = '" . $tcomp_apli . "'";
    $txtconsulta .= " AND  cp4.N_COMP = '" . $ncomp_apli . "'";
    $txtconsulta .= " AND  cp4.COD_PROVEE = '" . $object->getProperty('COD_PROVEE') . "'";
    my $queryrec = Std::Query->new($object->{'CONEXION'});
    my $comp_apli_rec  = $queryrec->queryrecord($txtconsulta);

	my $fecha_ven_apli			= Std::Fecha->new($comp_apli_rec->{'FECHA_VTO'});
	$object->setLineProperty('LOR_TCOMP_APLICA',   	$indice, $tcomp_apli);
	$object->setLineProperty('LOR_NCOMP_APLICA',   	$indice, $ncomp_apli);
    $object->setLineProperty('LOR_UNIDADES_APLI',   	$indice, $comp_apli_rec->{'UNIDADES'});
    $object->setLineProperty('LOR_IMPORTE_TO_APLI',   $indice, $comp_apli_rec->{'IMPORTE_TO'});
    $object->setLineProperty('LOR_IMPORTE_NE_APLI',   $indice, $comp_apli_rec->{'IMPORTE_NE'});
    $object->setLineProperty('LOR_IMPORTE_EX_APLI',   $indice, $comp_apli_rec->{'IMPORTE_EX'});
    $object->setLineProperty('LOR_MON_CTE_APLI',     	$indice, $comp_apli_rec->{'MON_CTE'});
    $object->setLineProperty('LOR_FECHA_EMIS_APLI',   $indice, $comp_apli_rec->{'FECHA_EMIS'});
    $object->setLineProperty('LOR_COTIZACION_APLI',   $indice, $comp_apli_rec->{'COTIZACION'});  
	$object->setLineProperty('LOR_FECHA_VTO_APLI',   	$indice, $fecha_ven_apli->getFecha('DB'));  

	$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . 'VTO APLI ' . $object->getLineProperty('LOR_FECHA_VTO_APLI',   	$indice) . ' <br>');
	$Std::Config::debugging_digikol->ShowOnDebug('<br>+=============== Fin ' . $calling_sequence . ' =============+<br>');

  }
    
  
  return $errores;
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
  my $object      	= shift;
  my $t_comp      	= shift;
  my $n_comp      	= shift;
  my $cod_provee    = shift;
  my $unidades    	= shift;
  my $total      	= shift;
  my $neto      	= shift;
  my $exento      	= shift;
  my $moneda      	= shift;
  my $cotiz_cbte	= shift;
  my $fecha_emis    = shift;
  my $cod_sector	= shift;
  my $fecha_vto		= shift;
  my $tcomp_apli    = shift;
  my $ncomp_apli    = shift;
  
	my $calling_sequence = " OPCanc.addLine ";

	$Std::Config::debugging_digikol->ShowOnDebug('<br>+=============== Inicio ' . $calling_sequence . ' =============+<br>');

    # addLine Order para poder utilizarlo durante la apliacion de las OP a Cta
   $object->addLineOrden( $t_comp
                        , $n_comp
                        , $cod_provee
                        , $unidades
                        , $total
                        , $neto
                        , $exento
                        , $moneda
                        , $cotiz_cbte
                        , $fecha_emis
                        , $cod_sector
                        , $fecha_vto
                        , $tcomp_apli
                        , $ncomp_apli); 
  
	# ================================================================================
	# ACUMULO TOTAL DE PAGO PESOS SEGUN SUMATORIA DE CBTES
	# ================================================================================
	my $monto_total_cbte = 0.00;
	my $monto_total_cotiz_cbte = 0.00;
	my $signo = 1; 
	if ($t_comp  eq 'N/C' or $t_comp eq 'NCI' or $t_comp eq 'PRC' or $t_comp eq 'O/P') {
		$signo = -1; 
	}
	if ( $moneda eq 1 ) { # 0 Dolares - 1 Pesos	
		$monto_total_cbte  += $total * $signo; 
		$monto_total_cotiz_cbte += $total * $signo; 
	} else {
		$monto_total_cotiz_cbte += sprintf("%.2f", $unidades * $cotiz_cbte * $signo);
		if ( $t_comp  eq 'PRO' or $t_comp eq 'PRC' or $t_comp eq 'O/P')
		{
			$monto_total_cbte  += sprintf("%.2f", $unidades * $cotiz_cbte * $signo); 
		}else{	
			$monto_total_cbte  += sprintf("%.2f", $unidades * $object->getProperty('COTIZACION') * $signo); 
		}	
	}
	
	
  	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . ' moneda: ' .$moneda . '<br>');
  	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . ' cotiz: ' .$object->getProperty('COTIZACION') . '<br>');
  	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . ' unidades: ' .$unidades . '<br>');
  	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . ' cotiz_cbte: ' .$cotiz_cbte . '<br>');
  	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . ' total: ' . $total . '<br>');
  	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . ' signo: ' . $signo . '<br>');
  	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . ' Antes IMPORTE_TO_SUM_CBTE: ' . $object->getProperty('IMPORTE_TO_SUM_CBTE') . '<br>');
  	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . ' Antes IMPORTE_TO_SUM_COTIZ_CBTE: ' . $object->getProperty('IMPORTE_TO_SUM_COTIZ_CBTE') . '<br>');

	$object->setProperty('IMPORTE_TO_SUM_CBTE', $object->getProperty('IMPORTE_TO_SUM_CBTE') + $monto_total_cbte);
	$object->setProperty('IMPORTE_TO_SUM_COTIZ_CBTE', $object->getProperty('IMPORTE_TO_SUM_COTIZ_CBTE') + $monto_total_cotiz_cbte);

  	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . ' IMPORTE_TO_SUM_CBTE: ' .$object->getProperty('IMPORTE_TO_SUM_CBTE') . '<br>');
  	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . ' IMPORTE_TO_SUM_COTIZ_CBTE: ' .$object->getProperty('IMPORTE_TO_SUM_COTIZ_CBTE') . '<br>');

    if ( $t_comp  eq 'PRO' or $t_comp eq 'PRC' ) {
	   my $list = $object->getProperty('LIST_PRO_PRC'); 
	   if (!$list) {
	      $object->setProperty('LIST_PRO_PRC', $t_comp . '-'. $n_comp); 
	   } else { 
	      $object->setProperty('LIST_PRO_PRC', $list . '; ' . $t_comp . '-'. $n_comp); 
	   } 
	}
  
  my $errores   = "";
  my $txtconsulta = "";
	
	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '<br>+=============== AddLine: Busco la posicion =============+<br>');
	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . 'Busco la posicion <br>');
	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '      t_comp ' . $t_comp . ' <br>');
	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '      n_comp ' . $n_comp . ' <br>');
	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '      tcomp_apli ' . $tcomp_apli . ' <br>');
	# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '      ncomp_apli ' . $ncomp_apli . ' <br>');
	# # Busco la posicion donde insertarlo
	my $i = 1; 
	BREAK: {
		for ( ;$i <= $object->getMaxLine(); $i++) {
			# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.   POSICION ' . $i . ' <br>');
			# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.   l_t_comp ' . $object->getLineProperty('L_T_COMP', $i) . ' <br>');
			# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.   l_n_comp ' . $object->getLineProperty('L_N_COMP', $i) . ' <br>');
			# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.   l_t_comp_apli ' . $object->getLineProperty('L_TCOMP_APLICA', $i) . ' <br>');
			# $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.   l_n_comp_apli ' . $object->getLineProperty('L_NCOMP_APLICA', $i) . ' <br>');
	  
			# Reviso el ordenamiento
			if ( $t_comp eq 'FAC' ) {		
				#$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.   FAC <br>');
				if ( $object->getLineProperty('L_T_COMP', $i) eq 'FAC' )  {
					#$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.   FAC & FAC  <br>');
					if ( $n_comp lt $object->getLineProperty('L_N_COMP', $i))  {
						#$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.   BREAK FAC & FAC <br>');
						last BREAK;
					}
				} else { 
					if ( $n_comp lt $object->getLineProperty('L_NCOMP_APLICA', $i)
					    || $n_comp eq $object->getLineProperty('L_NCOMP_APLICA', $i) )  {
						#$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.   BREAK FAC & N/C <br>');
						last BREAK;
					}			
				}
			} 

			if ( $t_comp eq 'N/C' or $t_comp eq 'NCI') {		
				if ( $object->getLineProperty('L_T_COMP', $i) eq 'FAC' )  {
					if ( $ncomp_apli lt $object->getLineProperty('L_N_COMP', $i))  {
						#$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.   BREAK N/C & FAC <br>');
						last BREAK;
					}
				} else {
					if ( $ncomp_apli lt $object->getLineProperty('L_NCOMP_APLICA', $i))  {
						#$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.   BREAK N/C & N/C < <br>');
					   last BREAK;
					} else {	
						if ($ncomp_apli	eq $object->getLineProperty('L_NCOMP_APLICA', $i)) {
							if ( $n_comp lt $object->getLineProperty('L_N_COMP', $i))  {
								#$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . '.   BREAK N/C & N/C = <br>');
								last BREAK;
							}
						}
					}			
				}
			} 
		}
	} # BREAK
	# muevo desde el ultimo a la posicion donde debo insertar el objeto 

	#$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . 'Indice en AddLine: Muevo la info existente despues de la posicion '. $i . ' <br>');
	my $indice = $object->getNextLine(); 
	for ( ; $indice > $i && $indice > 1; $indice--) {
		$object->setLineProperty('L_T_COMP',       		$indice, $object->getLineProperty('L_T_COMP', 		$indice-1));
		$object->setLineProperty('L_N_COMP',     		$indice, $object->getLineProperty('L_N_COMP', 		$indice-1));
		$object->setLineProperty('L_COD_PROVEE',  		$indice, $object->getLineProperty('L_COD_PROVEE', 	$indice-1));
		$object->setLineProperty('L_UNIDADES',     		$indice, $object->getLineProperty('L_UNIDADES', 	$indice-1));
		$object->setLineProperty('L_IMPORTE_TO',   		$indice, $object->getLineProperty('L_IMPORTE_TO', 	$indice-1));
		$object->setLineProperty('L_IMPORTE_NE',   		$indice, $object->getLineProperty('L_IMPORTE_NE', 	$indice-1));
		$object->setLineProperty('L_IMPORTE_EX',   		$indice, $object->getLineProperty('L_IMPORTE_EX', 	$indice-1));
		$object->setLineProperty('L_MON_CTE',     		$indice, $object->getLineProperty('L_MON_CTE', 		$indice-1));
		$object->setLineProperty('L_FECHA_EMIS',   		$indice, $object->getLineProperty('L_FECHA_EMIS', 	$indice-1));
		$object->setLineProperty('L_COD_SECTOR',     	$indice, $object->getLineProperty('L_COD_SECTOR',	$indice-1));
		$object->setLineProperty('L_FECHA_VTO',   		$indice, $object->getLineProperty('L_FECHA_VTO', 	$indice-1));
		$object->setLineProperty('L_COTIZACION_CBTE', 	$indice, $object->getLineProperty('L_COTIZACION_CBTE', 	$indice-1));
		$object->setLineProperty('L_TCOMP_APLICA',   	$indice, $object->getLineProperty('L_TCOMP_APLICA', 	$indice-1));
		$object->setLineProperty('L_NCOMP_APLICA',   	$indice, $object->getLineProperty('L_NCOMP_APLICA', 	$indice-1));
		$object->setLineProperty('L_UNIDADES_APLI',   	$indice, $object->getLineProperty('L_UNIDADES_APLI', 	$indice-1));
		$object->setLineProperty('L_IMPORTE_TO_APLI',   $indice, $object->getLineProperty('L_IMPORTE_TO_APLI', 	$indice-1));
		$object->setLineProperty('L_IMPORTE_NE_APLI',   $indice, $object->getLineProperty('L_IMPORTE_NE_APLI', 	$indice-1));
		$object->setLineProperty('L_IMPORTE_EX_APLI',   $indice, $object->getLineProperty('L_IMPORTE_EX_APLI', 	$indice-1));
		$object->setLineProperty('L_MON_CTE_APLI',     	$indice, $object->getLineProperty('L_MON_CTE_APLI', 	$indice-1));
		$object->setLineProperty('L_FECHA_EMIS_APLI',   $indice, $object->getLineProperty('L_FECHA_EMIS_APLI', 	$indice-1));
		$object->setLineProperty('L_COTIZACION_APLI',   $indice, $object->getLineProperty('L_COTIZACION_APLI', 	$indice-1));  
		$object->setLineProperty('L_FECHA_VTO_APLI',    $indice, $object->getLineProperty('L_FECHA_VTO_APLI', 	$indice-1));  

		
	
	}

	#$Std::Config::debugging_digikol->ShowOnDebug('Indice en AddLine: Inserto la nueva info en la posicion ' . $indice . ' <br>');

	# INSERTO LOS VALORES PARA  EL COMPROBANTE IMPUTADO EN LA POSCION QUE LE CORRESPONDE
	my $fecha_emision 		= Std::Fecha->new($fecha_emis );
	my $fecha_ven			= Std::Fecha->new($fecha_vto);
	$object->setLineProperty('L_T_COMP',       		$indice, $t_comp);
	$object->setLineProperty('L_N_COMP',			$indice, $n_comp);
	$object->setLineProperty('L_COD_PROVEE',  		$indice, $cod_provee);
	$object->setLineProperty('L_UNIDADES',     		$indice, $unidades);
	$object->setLineProperty('L_IMPORTE_TO',   		$indice, $total);
	$object->setLineProperty('L_IMPORTE_NE',   		$indice, $neto);
	$object->setLineProperty('L_IMPORTE_EX',   		$indice, $exento);
	$object->setLineProperty('L_MON_CTE',     		$indice, $moneda);
	$object->setLineProperty('L_FECHA_EMIS',   		$indice, $fecha_emision->getFecha('DB')); ## Agregarle 
	$object->setLineProperty('L_COD_SECTOR',		$indice, $cod_sector);
	$object->setLineProperty('L_FECHA_VTO',			$indice, $fecha_ven->getFecha('DB'));
	$object->setLineProperty('L_COTIZACION_CBTE',	$indice, $cotiz_cbte);
	$object->setLineProperty('L_TCOMP_APLICA',   	$indice, "");
	$object->setLineProperty('L_NCOMP_APLICA',   	$indice, "");
    $object->setLineProperty('L_UNIDADES_APLI',   	$indice, "");
    $object->setLineProperty('L_IMPORTE_TO_APLI',   $indice, "");
    $object->setLineProperty('L_IMPORTE_NE_APLI',   $indice, "");
    $object->setLineProperty('L_IMPORTE_EX_APLI',   $indice, "");
    $object->setLineProperty('L_MON_CTE_APLI',     	$indice, "");
    $object->setLineProperty('L_FECHA_EMIS_APLI',   $indice, "");
    $object->setLineProperty('L_COTIZACION_APLI',   $indice, "");  
	$object->setLineProperty('L_FECHA_VTO_APLI',   	$indice, "");  

	## Tengo que traer los datos del comprabante aplicado a la nc
  if ( $tcomp_apli )
  {
	$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . 'Busco datos comprobante aplicado <br>');
	my $fechaaux = Std::Fecha->new();
	## existe comprobante aplicado, busco los datos.
    $txtconsulta  = "  SELECT cp4.T_COMP, cp4.N_COMP, cp4.COD_PROVEE, cp4.IMPORTE_TO, cp4.IMPORTE_NE, cp4.IMPORTE_EX, cp4.UNIDADES, ";
	$txtconsulta .= "			cp4.MON_CTE, cp4.FECHA_EMIS, cp4.COTIZACION, " . $fechaaux->getSqlServerSelect('cp54.FECHA_VTO', 'FECHA_VTO') ;
    $txtconsulta .= "  FROM isa_comprobantes_cpa_tango cp4 ";
	$txtconsulta .= "  			LEFT JOIN isa_cuotas_fac_tango  cp54 ON ( cp4.T_COMP = cp54.T_COMP ";
	$txtconsulta .= "  														AND cp4.N_COMP = cp54.N_COMP ";
	$txtconsulta .= "  														AND cp4.COD_PROVEE = cp54.COD_PROVEE ) ";
    $txtconsulta .= " WHERE 1= 1";
    $txtconsulta .= " AND  cp4.T_COMP = '" . $tcomp_apli . "'";
    $txtconsulta .= " AND  cp4.N_COMP = '" . $ncomp_apli . "'";
    $txtconsulta .= " AND  cp4.COD_PROVEE = '" . $object->getProperty('COD_PROVEE') . "'";
    my $queryrec = Std::Query->new($object->{'CONEXION'});
    my $comp_apli_rec  = $queryrec->queryrecord($txtconsulta);

	my $fecha_ven_apli			= Std::Fecha->new($comp_apli_rec->{'FECHA_VTO'});
	$object->setLineProperty('L_TCOMP_APLICA',   	$indice, $tcomp_apli);
	$object->setLineProperty('L_NCOMP_APLICA',   	$indice, $ncomp_apli);
    $object->setLineProperty('L_UNIDADES_APLI',   	$indice, $comp_apli_rec->{'UNIDADES'});
    $object->setLineProperty('L_IMPORTE_TO_APLI',   $indice, $comp_apli_rec->{'IMPORTE_TO'});
    $object->setLineProperty('L_IMPORTE_NE_APLI',   $indice, $comp_apli_rec->{'IMPORTE_NE'});
    $object->setLineProperty('L_IMPORTE_EX_APLI',   $indice, $comp_apli_rec->{'IMPORTE_EX'});
    $object->setLineProperty('L_MON_CTE_APLI',     	$indice, $comp_apli_rec->{'MON_CTE'});
    $object->setLineProperty('L_FECHA_EMIS_APLI',   $indice, $comp_apli_rec->{'FECHA_EMIS'});
    $object->setLineProperty('L_COTIZACION_APLI',   $indice, $comp_apli_rec->{'COTIZACION'});  
	$object->setLineProperty('L_FECHA_VTO_APLI',   	$indice, $fecha_ven_apli->getFecha('DB'));  

	#$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . 'Indice en AddLine: VTO APLI ' . $object->getLineProperty('L_FECHA_VTO_APLI',   	$indice) . ' <br>');
	# $Std::Config::debugging_digikol->ShowOnDebug('<br>+=============== Fin ' . $calling_sequence . ' =============+<br>');

}
    
  
  return $errores;
}

sub getNextLineRet {
    my $object = shift; 
  $object->{'CANTLINESRET'}++;
  return $object->{'CANTLINESRET'};
}

sub getMaxLineRet {
    my $object = shift; 
  return $object->{'CANTLINESRET'};
}

sub addLineRet{
  my $object    = shift;
  my $tipo    = shift;
  my $cod_reten  = shift;
  my $retencion  = shift;
  
  my $errores = "";
  my $importe = "";

  my $indice=$object->getNextLineRet();

  # busco informacion adicional de la retencion ( cuenta , descripcion  , moneda) 
  my ($cod_cuenta, $desc_cuenta, $moneda
    , $cod_regimen
	, $observacion
	, $descripcion
	, $year_reten
	, $base
	, $porce_ret
	, $id_cuenta ) = $object->getInfoRet( $tipo, $cod_reten);

  $Std::Config::debugging_digikol->ShowOnDebug('Indice en AddLineRet: ' . $indice . ' <br>');
  $Std::Config::debugging_digikol->ShowOnDebug('Codigo en AddLineRet: ' . $cod_reten . ' <br>');
  $Std::Config::debugging_digikol->ShowOnDebug('cod_regimen en AddLineRet: ' . $cod_regimen . ' <br>');
  $Std::Config::debugging_digikol->ShowOnDebug('observacion en AddLineRet: ' . $observacion . ' <br>');
  my $desc_retencion = ''; 

  if ($tipo eq 'G') {
	$desc_retencion = 'IMPUESTO A LAS GANANCIAS'; 
  }
  if ($tipo eq 'B') {
		$desc_retencion = 'RETENCION DE INGRESOS BRUTOS - PBA'; 
  } 
  if ($tipo eq 'O') {
		$desc_retencion = 'RETENCION MONOTRIBUTISTAS - ' . $descripcion; 
  }   
  if ($tipo eq 'I') {
		$desc_retencion = 'RETENCION DE IVA'; 
  }   

  # CALCULO UNIDADES e IMPORTE 
  # En el caso de la retencion el importe calculado es siempre en PESOS
  
  my $unidades = 0.0; 
  if ($moneda eq '0') { # Pesos
     $importe  = $retencion; 
	 $unidades   = sprintf("%.2f",  $retencion / $object->getProperty('COTIZACION')); 
  } else { # Dolares
     $importe    = sprintf("%.2f", $retencion * $object->getProperty('COTIZACION'));
     $unidades   = sprintf("%.2f", $retencion * $object->getProperty('COTIZACION'));
  } 
  
  # INICIALIZO VALORES DEFAULT PARA COMPROBANTES IMPUTADOS
  $object->setLineProperty('LRET_TIPO_RETEN',     $indice, $tipo);
  $object->setLineProperty('LRET_COD_RETEN',      $indice, $cod_reten);
  $object->setLineProperty('LRET_RETENCIONES',    $indice, $importe);
  $object->setLineProperty('LRET_UNIDADES',       $indice, $unidades);
  $object->setLineProperty('LRET_MONEDA',         $indice, $moneda);
  $object->setLineProperty('LRET_COD_CUENTA',     $indice, $cod_cuenta);
  $object->setLineProperty('LRET_ID_CUENTA',      $indice, $id_cuenta);
  $object->setLineProperty('LRET_DESC_CUENTA',    $indice, $desc_cuenta);
  $object->setLineProperty('LRET_COD_REGIMEN',    $indice, $cod_regimen);
  $object->setLineProperty('LRET_CONCEPTO',       $indice, $descripcion);
  $object->setLineProperty('LRET_OBSERVACION',    $indice, $observacion);
  $object->setLineProperty('LRET_DESC_RETENCION', $indice, $desc_retencion);
  $object->setLineProperty('LRET_YEAR',           $indice, $year_reten);
  $object->setLineProperty('LRET_BASE',           $indice, $base);
  $object->setLineProperty('LRET_PORCE_RET',      $indice, $porce_ret);
  


  $Std::Config::debugging_digikol->ShowOnDebug('cod_regimen en AddLineRet 2: ' . $object->getLineProperty('LRET_COD_REGIMEN',    $indice) . ' <br>');
  
  # Acumulo la imputacion de la cuenta
  my $renglon_emi = 0; 

  ( $renglon_emi ) = $object->addLineImputaCuenta($cod_cuenta, $desc_cuenta, $retencion, 'RETENCION', $unidades, $moneda, $id_cuenta); 

  if  ( $renglon_emi ne -99999) {  
	$object->setLineProperty('LRET_RENGLON_EMI'    , $indice, $renglon_emi);
  }

  return $errores;
}

sub getInfoRet (){
  my $object     = shift;
  my $tipo_reten = shift;
  my $cod_reten  = shift;
  
  my $query      = Std::Query->new( $object->{'CONEXION'} );
  my $queryst="";
  
   if ( $tipo_reten eq $Pag::Config::tipo_reten_dc )
  {
	## Solo busco los datos de la cuenta.
	$queryst.=" SELECT itc.cod_cta, itc.descripcio desc_cuenta, itc.moneda_ex moneda, c.ID_CUENTA " ;
    $queryst.=" FROM " 	. $object->getProperty('sucursal_dblink') .	$Tango::Config::tablates_cuentas . " itc, "
						. $object->getProperty('sucursal_dblink') .	$Tango::Config::tablacuentas . " c ";
    $queryst.=" WHERE itc.COD_CTA = '420025'";
	$queryst.="   AND itc.COD_CTA =  c.COD_CUENTA ";
  } else { 
	   $queryst.=" SELECT itc.cod_cta, itc.descripcio desc_cuenta, c.ID_CUENTA, itc.moneda_ex moneda" ;
	  $queryst.="       , ir.cod_anexo   as cod_regimen " ;
	  $queryst.="       , ir.leyenda     as observacion" ;
	  $queryst.="       , ir.descripcio as descripcion" ;
	  $queryst.="       , ir.base " ;
	  $queryst.="       , ir.porce_ret " ;
	  $queryst.="       , year(getdate()) as year_reten" ;
	  $queryst.=" FROM " . $object->getProperty('sucursal_dblink') .	$Tango::Config::tablaretenciones . " ir, " 
						 . $object->getProperty('sucursal_dblink') .	$Tango::Config::tablates_cuentas . " itc, "
						 . $object->getProperty('sucursal_dblink') .	$Tango::Config::tablacuentas . " c ";
	  $queryst.=" WHERE itc.COD_CTA = ir.cue_fondos ";
	  $queryst.=" AND 	itc.COD_CTA = c.COD_CUENTA ";
	  $queryst.=" AND   ir.tipo_reten = '" . $tipo_reten . "'";
	  $queryst.=" AND   ir.cod_reten  = '" . $cod_reten  . "'";
  }
  $Std::Config::debugging_digikol->ShowOnDebug('getInfoRet : ' 
                                             . 'tipo_reten ' . $tipo_reten 
											 . 'cod_reten '  . $cod_reten 
											 . " --- "  . '<br>');
  $Std::Config::debugging_digikol->ShowOnDebug('getInfoRet : ' . $queryst . " --- "  . '<br>');
  my $reten_rec       = $query->queryrecord($queryst);
  
  $Std::Config::debugging_digikol->ShowOnDebug('getInfoRet Retorna: '  
											. ' cod_cta '     . $reten_rec->{'cod_cta'}
											. ' desc_cuenta ' . $reten_rec->{'desc_cuenta'}
											. ' id_cuenta ' . $reten_rec->{'ID_CUENTA'}
											. ' moneda '      . $reten_rec->{'moneda'}
											. ' cod_regimen '      . $reten_rec->{'cod_regimen'}
											. ' observacion '      . $reten_rec->{'observacion'}
											. ' descripcion '      . $reten_rec->{'descripcion'}
											. ' base '        . $reten_rec->{'base'}
											. ' porce_ret '   . $reten_rec->{'porce_ret'}
											. '<br>');
  return ( $reten_rec->{'cod_cta'}
         , $reten_rec->{'desc_cuenta'}
         , $reten_rec->{'moneda'}
         , $reten_rec->{'cod_regimen'}
         , $reten_rec->{'observacion'}
         , $reten_rec->{'descripcion'}
         , $reten_rec->{'year_reten'}
		 , $reten_rec->{'base'}
		 , $reten_rec->{'porce_ret'}
		 , $reten_rec->{'ID_CUENTA'}
         ) ; 
}

sub getNextLineFon {
    my $object = shift; 
  $object->{'CANTLINESFON'}++;
  return $object->{'CANTLINESFON'};
}

sub getMaxLineFon {
    my $object = shift; 
  return $object->{'CANTLINESFON'};
}

sub addLineFondos{
  my $object      	= shift;
  my $cod_cuenta    = shift;
  my $chequera    	= shift;
  my $nro_cheque    = shift;
  my $importe      	= shift;
  my $orden      	= shift;
  my $n_interno    	= shift;
  my $fecha_cheque  = shift; 

   my $indice=$object->getNextLineFon();
  
  my ($tipo_cuenta, $id_banco, $desc_cuenta, $desc_banco, $moneda, $id_cuenta) = $object->getTipoCuenta( $cod_cuenta);

  if (!$fecha_cheque) {
    #==== Campo Fecha O/P
    my $dia = today->day;
    my $mes = today->month;
    if (length($mes)  == 1) {$mes = "0$mes";}
    if (length($dia) == 1) {$dia = "0$dia";}
    $fecha_cheque = Std::Fecha->new($dia. '-' . $mes . '-' . today->year);
  
  }
  
  my $unidades      = 0.0; 
  my $importe_pesos = 0.0; 

  $Std::Config::debugging_digikol->ShowOnDebug('moneda : ' . $moneda . " --- "  . '<br>');

  if ($moneda eq '0') { # Pesos
     $importe_pesos = $importe; 
     $unidades      = sprintf("%.2f", $importe / $object->getProperty('COTIZACION')); 
  } 
  else { # Dolares
     $importe_pesos = sprintf("%.2f", $importe * $object->getProperty('COTIZACION')); 
     $unidades      = $importe;
  } 
  
  $object->setLineProperty('LFON_COD_CUENTA'     , $indice, $cod_cuenta);
  $object->setLineProperty('LFON_ID_CUENTA'      , $indice, $id_cuenta);
  $object->setLineProperty('LFON_CHEQUERA'       , $indice, $chequera);
  $object->setLineProperty('LFON_FECHA_CHEQUE'   , $indice, $fecha_cheque->getFecha());
  $object->setLineProperty('LFON_NRO_CHEQUE'     , $indice, $nro_cheque);
  $object->setLineProperty('LFON_IMPORTE_CHEQUE' , $indice, $importe);
  $object->setLineProperty('LFON_IMPORTE_PESOS_CHEQUE', $indice, $importe_pesos);
  $object->setLineProperty('LFON_UNIDADES_CHEQUE', $indice, $unidades);
  $object->setLineProperty('LFON_MONEDA'         , $indice, $moneda);
  $object->setLineProperty('LFON_ORDEN_CHEQUE'   , $indice, $orden);
  $object->setLineProperty('LFON_TIPO_CUENTA'    , $indice, $tipo_cuenta);
  $object->setLineProperty('LFON_DESC_CUENTA'    , $indice, $desc_cuenta);
  $object->setLineProperty('LFON_ID_BANCO'       , $indice, $id_banco);
  $object->setLineProperty('LFON_DESC_BANCO'     , $indice, $desc_banco);
  $object->setLineProperty('LFON_N_INTERNO'      , $indice, $n_interno);

  my $renglon_emi = 0; 

  ( $renglon_emi ) = $object->addLineImputaCuenta($cod_cuenta, $desc_cuenta, $importe_pesos, 'CHEQUE', $unidades, $moneda, $id_cuenta); 

  if  ( $renglon_emi ne -99999) {  
	$object->setLineProperty('LFON_RENGLON_EMI'    , $indice, $renglon_emi);
  }


  return ($importe_pesos);
}

sub getTipoCuenta (){
  my $object  = shift;
  my $cod_cuenta = shift;
  
  my $query      = Std::Query->new( $object->{'CONEXION'} );
  my $queryst="";
  $queryst.=" SELECT  c.ID_CUENTA, itc.tipo tipo_cuenta,   itc.descripcio desc_cuenta" ;
  $queryst.="       , itc.id_banco, ibt.desc_banco" ;
  $queryst.="       , itc.moneda_ex  moneda" ;
  $queryst.=" FROM  " . $object->getProperty('sucursal_dblink') 		. $Tango::Config::tablacuentas . " c, "
					  . $object->getProperty('sucursal_dblink') 		. $Tango::Config::tablates_cuentas . " itc ";
  $queryst.="   LEFT JOIN " . $object->getProperty('sucursal_dblink') 	. $Tango::Config::tablates_bancos . " ibt 
						ON itc.ID_BANCO = ibt.ID_BANCO";
  $queryst.=" WHERE c.COD_CUENTA = '" . $cod_cuenta . "' ";
  $queryst.="  AND  c.COD_CUENTA = itc.COD_CTA ";
  
  $Std::Config::debugging_digikol->ShowOnDebug('getTipoCuenta : ' . $queryst . " --- "  . '<br>');
  my $reten_acum_rec       = $query->queryrecord($queryst);
  
  $Std::Config::debugging_digikol->ShowOnDebug('getTipoCuenta : ' 
                                            . ' desc_cuenta ' . $reten_acum_rec->{'desc_cuenta'} 
											. ' moneda '      . $reten_acum_rec->{'moneda'} 
											. " --- "  . '<br>');
  return ( $reten_acum_rec->{'tipo_cuenta'}
         , $reten_acum_rec->{'id_banco'}
         , $reten_acum_rec->{'desc_cuenta'}
         , $reten_acum_rec->{'desc_banco'}
         , $reten_acum_rec->{'moneda'}
		 , $reten_acum_rec->{'ID_CUENTA'}
         ) ; 
}

sub getNextLineImputaCuenta {
    my $object = shift; 
  $object->{'CANTLINESIMPUTACUENTA'}++;
  return $object->{'CANTLINESIMPUTACUENTA'};
}

sub getMaxLineImputaCuenta {
    my $object = shift; 
  return $object->{'CANTLINESIMPUTACUENTA'};
}

sub addLineImputaCuenta{
  my $object      		= shift;
  my $cod_cuenta    	= shift;
  my $desc_cuenta    	= shift;
  my $importe      		= shift;
  my $tipo_imputacion  	= shift;
  my $unidades    		= shift;
  my $moneda      		= shift;
  my $id_cuenta			= shift;
  
  my $indice      = -99999; 

  # Solo se agregan las imputacions si el valor es  distinto de cero
  if ($tipo_imputacion eq 'RETENCION' && $importe eq '0.00' ) {
	return $indice; 
  }
  
  # reviso si ya existe en el objeto una imputacion para la cuenta en cuestion 
  # si existe acumulo en la imputacion 
  my $match_cuenta = 'N';
  for ( my $i = 1; $i <= $object->getMaxLineImputaCuenta(); $i++)
  {
    if ($object->getLineProperty('LIC_COD_CUENTA',  $i) eq $cod_cuenta) {
      $object->setLineProperty( 'LIC_IMPORTE'
                              , $i
                  , $object->getLineProperty('LIC_IMPORTE',  $i) + $importe);    
      $object->setLineProperty( 'LIC_UNIDADES'
                              , $i
                  , $object->getLineProperty('LIC_UNIDADES',  $i) + $unidades);    
      $match_cuenta = 'Y';
      $indice       = $i; 
    }
  }
  
  # sino creo una nueva linea con el importe pasado como parametro
  if ($match_cuenta eq 'N') {
    $indice=$object->getNextLineImputaCuenta();
    $object->setLineProperty('LIC_COD_CUENTA'      , $indice, $cod_cuenta);
    $object->setLineProperty('LIC_DESC_CUENTA'     , $indice, $desc_cuenta);
	$object->setLineProperty('LIC_ID_CUENTA'       , $indice, $id_cuenta);
    $object->setLineProperty('LIC_IMPORTE'         , $indice, $importe);
    $object->setLineProperty('LIC_UNIDADES'        , $indice, $unidades);
    $object->setLineProperty('LIC_MONEDA'          , $indice, $moneda);
    $object->setLineProperty('LIC_TIPO_IMPUTACION' , $indice, $tipo_imputacion);
  }
  
  return $indice;
}

# ==================================================================================================
# Aplicacion de Comprobantes O/P a Cuenta PRO y PRC 
# ==================================================================================================

sub getNextLineAppCbte {
    my $object = shift; 
  $object->{'CANTLINESAPPCBTE'}++;
  return $object->{'CANTLINESAPPCBTE'};
}

sub getMaxLineAppCbte {
    my $object = shift; 
  return $object->{'CANTLINESAPPCBTE'};
}

sub addLineAppCbte{
  my $object             = shift;
  my $nro_cbte           = shift;
  my $t_cbte             = shift;
  my $nro_cbte_apli      = shift;
  my $t_cbte_apli        = shift;
  my $importe            = shift;
  my $f_fecha_vto_apli   = shift;
  my $importe_to_apli    = shift;
  my $unidades           = shift;
  
  my $indice      = 0; 

  $indice=$object->getNextLineAppCbte();
  $object->setLineProperty('AC_NRO_COMP'        , $indice, $nro_cbte);
  $object->setLineProperty('AC_T_COMP'          , $indice, $t_cbte);
  $object->setLineProperty('AC_IMPORTE'         , $indice, $importe);
  $object->setLineProperty('AC_UNIDADES'        , $indice, $unidades);
  $object->setLineProperty('AC_NRO_COMP_APLIC'  , $indice, $nro_cbte_apli);
  $object->setLineProperty('AC_T_COMP_APLIC'    , $indice, $t_cbte_apli);
  $object->setLineProperty('AC_FECHA_VTO_APLIC' , $indice, $f_fecha_vto_apli);
  $object->setLineProperty('AC_IMPORTE_TO_APLIC', $indice, $importe_to_apli);

  $Std::Config::debugging_digikol->ShowOnDebug('...........addLineAppCbte: AC_NRO_COMP_APLIC: '	. $nro_cbte_apli . '<br>' );
  $Std::Config::debugging_digikol->ShowOnDebug('...........addLineAppCbte: AC_IMPORTE: '		. $importe . '<br>' );
  $Std::Config::debugging_digikol->ShowOnDebug('...........addLineAppCbte: AC_UNIDADES: '		. $unidades . '<br>' );

  return $indice;
}
  
# ============================================================================================================================== 
# Nombre: AplicoCbteCta
#           Aplico Comprobantes a Cuenta, recorre los comprobantes de tipo OP, PRO y PRC, por cada uno de ellos los aplica segun necesidad
#           En el caso de las OP las va aplicando y descontando de las facturas hasta quedar en cero.
# ============================================================================================================================== 

sub AplicoCbteCta {
    
	my $object  = shift;
    
	my $result                  = ""; 
	my $importe_to_apply        = 0.0;
	my $importe_aplicado        = 0.0;
	my $unidades_to_apply       = 0.0;
	my $unidades_aplicado       = 0.0;
	my $importe_cbte_a_aplicar  = 0.0;
	my $unidades_cbte_a_aplicar  = 0.0;
	my $importe_nc_cotizop      = 0.0;
	my $importe_nc_cotiznc      = 0.0;
	my $unidades_nc             = 0.0;
	my $importe_op_cta          = 0.0; 
	my $unidades_op_cta         = 0.0; 
	my $controlo_cod_sec        = "Y"; 
					  
	for ( my $i = 1; $i <= $object->getMaxLineOrden(); $i++) 
	{
        $importe_to_apply   = $object->getLineProperty('LOR_IMPORTE_TO', $i); 
		$importe_aplicado   = 0.0; 
        $unidades_to_apply   = $object->getLineProperty('LOR_UNIDADES', $i); 
		$unidades_aplicado  = 0.0; 
		
		
		if ( $object->getLineProperty('LOR_T_COMP', $i) eq "O/P" 
          or $object->getLineProperty('LOR_T_COMP', $i) eq "PRO" 
          or $object->getLineProperty('LOR_T_COMP', $i) eq "PRC") 
		{
			$Std::Config::debugging_digikol->ShowOnDebug('AplicoCbteCta  =========================================================== <br>' );
			$Std::Config::debugging_digikol->ShowOnDebug('AplicoCbteCta: N_COMP OP o PRO-PROC'	. $object->getLineProperty('LOR_N_COMP', $i) . ' -' 
																								. $object->getLineProperty('LOR_T_COMP', $i) . '<br>' );
			$Std::Config::debugging_digikol->ShowOnDebug('AplicoCbteCta: NCOMP_APLICA '			. $object->getLineProperty('LOR_TCOMP_APLICA', $i) . ' -' . 
																								  $object->getLineProperty('LOR_NCOMP_APLICA', $i) . '<br>' );
			$Std::Config::debugging_digikol->ShowOnDebug('AplicoCbteCta: IMPORTE_TO OP o PRO-PRC'. $object->getLineProperty('LOR_IMPORTE_TO', $i). '<br>' );
			
			
          BREAK: {
        	for ( my $app = 1; $app <= $object->getMaxLineOrden(); $app++) 
			{
		        if (    $object->getLineProperty('LOR_T_COMP', $app) eq "FAC" ) 
				{

			          $Std::Config::debugging_digikol->ShowOnDebug('....AplicoCbteCta: APP COMP FAC  '	. $object->getLineProperty('LOR_N_COMP', $app) . '-' 
																										. $object->getLineProperty('LOR_T_COMP', $app) . '<br>' );
			          $Std::Config::debugging_digikol->ShowOnDebug('....AplicoCbteCta: APP L_IMPORTE_TO '	. $object->getLineProperty('LOR_IMPORTE_TO', $app) . '<br>' );
					   $Std::Config::debugging_digikol->ShowOnDebug('....AplicoCbteCta: APP L_UNIDADES '	. $object->getLineProperty('LOR_UNIDADES', $app) . '<br>' );
			         

				      # Obtengo el importe disponible del comprobante
					  if ( $object->getLineProperty('LOR_T_COMP', $i) ne "PRO" 
                       and $object->getLineProperty('LOR_T_COMP', $i) ne "PRC") 
					   {
						  ### ES UNA OP
						  # -----------------------------------------------------------------------------
					      # Veo el disponible del Comprobante 
						  # Cuanto tiene aplicado por NC
						  # -----------------------------------------------------------------------------
						  (  $importe_nc_cotizop
						  , $importe_nc_cotiznc
						  , $unidades_nc) 	= $object->TraigoImpNCasoc($object->getLineProperty('LOR_N_COMP', $app));

						  # -----------------------------------------------------------------------------
						  # Cuanto tiene aplicado por Otros Cbtes
						  # -----------------------------------------------------------------------------
						  ($importe_op_cta, $unidades_op_cta) 	= $object->TraigoImpCbteCtaApp($object->getLineProperty('LOR_N_COMP', $app));

						  $importe_cbte_a_aplicar   = $object->getLineProperty('LOR_IMPORTE_TO', $app) + $importe_nc_cotiznc + $importe_op_cta; 
						  $unidades_cbte_a_aplicar  = $object->getLineProperty('LOR_UNIDADES', $app)    + $unidades_nc        + $unidades_op_cta; 
			             						 
						  ##if ( $object->getProperty('CLAUSULA_PROVEE') )
						  if ( $object->getProperty('MON_CTE') eq '0')
						  {
							
							$Std::Config::debugging_digikol->ShowOnDebug('...Prov Clausula . Cotiz de la op  -- ' 
											. $object->getLineProperty('LOR_COTIZACION_CBTE', $i) . '<br>' );
							##$Std::Config::debugging_digikol->ShowOnDebug('...' . $importe_cbte_a_aplicar . '  -- ' 	. $importe_cbte_a_aplicar . '<br>' );	
							### Se aplica según cotización del comprobante original					
							$importe_cbte_a_aplicar = sprintf("%.2f",$unidades_cbte_a_aplicar *
												$object->getLineProperty('LOR_COTIZACION_CBTE', $i) );
						  }	
						  $Std::Config::debugging_digikol->ShowOnDebug('...AplicoCbteCta: Importe $$ cte a apli segun fac = '. $importe_cbte_a_aplicar . '<br>' );
						  $Std::Config::debugging_digikol->ShowOnDebug('...AplicoCbteCta: Importe USD cte a apli segun fac = '. $unidades_cbte_a_aplicar . '<br>' );

					  }
			          
			          $Std::Config::debugging_digikol->ShowOnDebug('.AplicoCbteCta: importe_to_apply '	. $importe_to_apply . '<br>' );
			          $Std::Config::debugging_digikol->ShowOnDebug('..AplicoCbteCta: unidades_to_apply '. $unidades_to_apply . '<br>' );
					  
					  if ($object->getLineProperty('LOR_T_COMP', $i) eq "PRO" 
                       or $object->getLineProperty('LOR_T_COMP', $i) eq "PRC") {
					  	  $Std::Config::debugging_digikol->ShowOnDebug('........AplicoCbteCta: importe_aplicado PRO o PRC <br>' );
					      $importe_aplicado = $importe_to_apply; 
						  $importe_to_apply = 0.00;
					  } 
					  elsif ($importe_to_apply   <=  $importe_cbte_a_aplicar ) {
					  	  $Std::Config::debugging_digikol->ShowOnDebug('........AplicoCbteCta: importe_aplicado Less Than o Equal <br>' );

					      $importe_aplicado = $importe_to_apply; 
						  $importe_to_apply = 0.00;
					  } else {
					  	  $Std::Config::debugging_digikol->ShowOnDebug('........AplicoCbteCta: importe_aplicado ELSE <br>' );
						  $importe_aplicado = $importe_cbte_a_aplicar  ; 
						  $importe_to_apply = sprintf("%.2f", $importe_to_apply - $importe_cbte_a_aplicar) ;					  
					  }
					  # USD
					  if ($object->getLineProperty('LOR_T_COMP', $i) eq "PRO" 
                       or $object->getLineProperty('LOR_T_COMP', $i) eq "PRC") {
					  	  $Std::Config::debugging_digikol->ShowOnDebug('........AplicoCbteCta: unidades_aplicado PRO o PRC <br>' );
					      $unidades_aplicado = $unidades_to_apply; 
						  $unidades_to_apply = 0.00;
					  } elsif ($unidades_to_apply   <=  $unidades_cbte_a_aplicar ) {
					  	  $Std::Config::debugging_digikol->ShowOnDebug('........AplicoCbteCta: unidades_aplicado Less Than o Equal <br>' );

					      $unidades_aplicado = $unidades_to_apply; 
						  $unidades_to_apply = 0.00;
					  } else {
					  	  $Std::Config::debugging_digikol->ShowOnDebug('........AplicoCbteCta: unidades_aplicado ELSE <br>' );
					      $unidades_aplicado = $unidades_cbte_a_aplicar  ; 
						  $unidades_to_apply = $unidades_to_apply - $unidades_cbte_a_aplicar ;					  
					  }

					  $Std::Config::debugging_digikol->ShowOnDebug('........AplicoCbteCta: ' . $object->getLineProperty('LOR_N_COMP', $app) 
																							 . ' - ' 
																							 . $object->getLineProperty('LOR_T_COMP', $app) 
																							 . 'importe_aplicado '		. $importe_aplicado . '<br>' );
			          $Std::Config::debugging_digikol->ShowOnDebug('........AplicoCbteCta: unidades_aplicado '		. $unidades_aplicado . '<br>' );
					  if ( $importe_aplicado != 0.0 || $unidades_aplicado != 0.00 ) {
					         $object->addLineAppCbte(
					                  $object->getLineProperty('LOR_N_COMP', $i)
					                , $object->getLineProperty('LOR_T_COMP', $i)
					                , $object->getLineProperty('LOR_N_COMP', $app) # nro_cbte_apli 
					                , $object->getLineProperty('LOR_T_COMP', $app)
					                , $importe_aplicado  
									, $object->getLineProperty('LOR_FECHA_VTO', $app)
									, $object->getLineProperty('LOR_IMPORTE_TO', $app)
					                , $unidades_aplicado  
									);
					  }
				  } ### Si no es una factura sigue con el siguiente....
				  
			      $Std::Config::debugging_digikol->ShowOnDebug('........AplicoCbteCta: ---------------------------------------- <br>' );
				  
				  if ( $importe_to_apply eq 0.00 ) {
				     last BREAK;
				  }
                  if ( $app == $object->getMaxLineOrden()) {
                      $app = 0; 
                     
				  }				  
            } # Cursor de comprobantes  aplicados
          } # BREAK 
		  $Std::Config::debugging_digikol->ShowOnDebug('AplicoCbteCta: importe_to_apply '		. $importe_to_apply . '<br>' );
		  if ( $importe_to_apply != 0.0 ) {
              $result =  "El comprobante " . $object->getLineProperty('LOR_T_COMP', $i)
			           . " numero "        . $object->getLineProperty('LOR_N_COMP', $i)
			           . " no pudo ser imputado completamente.";
          }
		  $Std::Config::debugging_digikol->ShowOnDebug('AplicoCbteCta  =========================================================== <br>' );
        } # if   O/P   PRC  PRO
    } # Cursor Cbtes a aplicar
    return $result;
}

# ============================================================================================================================== 
# Nombre: TraigoImpCbteCtaApp
#           Retorna el importe aplicado a OP a cuenta para la factura
# ============================================================================================================================== 

sub TraigoImpCbteCtaApp {
	my $object		= shift;
	my $n_comp_fac	= shift;
	
	$Std::Config::debugging_digikol->ShowOnDebug('En TraigoImpCbteCtaApp FACTURA: ' . $n_comp_fac . " --- "  . '<br>');
	my $importe	 = 0.0;
	my $unidades = 0.0;

	for ( my $i = 1; $i <= $object->getMaxLineAppCbte(); $i++) 
    {
		if (    $object->getLineProperty('AC_NRO_COMP_APLIC', $i) eq $n_comp_fac
		   and  $object->getLineProperty('AC_T_COMP', $i) eq "O/P") {
			$importe  = $importe - $object->getLineProperty('AC_IMPORTE', $i);  
			$unidades = $unidades - $object->getLineProperty('AC_UNIDADES', $i);  
		}	
	}

	$Std::Config::debugging_digikol->ShowOnDebug('En TraigoImpCbteCtaApp importe: ' . $importe . " --- "  . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('En TraigoImpCbteCtaApp importe: ' . $unidades . " --- "  . '<br>');

	return $importe, $unidades;
  
}

# ============================================================================================================================== 
# Insert
# ============================================================================================================================== 

sub insert {
  
  my $object = shift; 
    
  my $v_ncomp_in_c 	= 0;
  my $result      	= "";
  my $error       	= 'N'  ;
  $Std::Config::debugging_digikol->ShowOnDebug(' =======================================================<br>');
  $Std::Config::debugging_digikol->ShowOnDebug('Begin transaccion <br>');
  $Std::Config::debugging_digikol->ShowOnDebug(' =======================================================<br>');
  my $query  = Std::Query->new($object->{'CONEXION'});    
  $query->inittran(); 
  
  ## Busco de la tabla de parámetros los valores de comprobante interno y comprobante
   $result		= $object->getNextNroComprobanteOP($query);
   
   if ($result) 
   {  
		$Std::Config::debugging_digikol->ShowOnDebug('No pudo obtener nro de OP. NO continuo .....<br>');
		$query->rollbacktran(); 
		return ( 0, 0, $result );
   }
  ## Busco de la tabla de comprobantes el siguiente nro. interno de OPs
  $v_ncomp_in_c  = $object->getNcomp_in_COP();
  $object->setProperty('NCOMP_IN_C', $v_ncomp_in_c);
    
  
  #Realizo Insert Cabecera 
  $Std::Config::debugging_digikol->ShowOnDebug(' =======================================================<br>');
  $Std::Config::debugging_digikol->ShowOnDebug('graboCabeceraOP <br>');
  $Std::Config::debugging_digikol->ShowOnDebug(' =======================================================<br>');
  
  $result = $object->graboCabeceraOP();
  
  if ($result) 
  {  
    $Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló insert cabecera.....<br>');
    $query->rollbacktran(); 
    return ( 0, 0, $result );
  }
    
  #Realizo Insert graboCotizacionOP 
  $Std::Config::debugging_digikol->ShowOnDebug(' <br> =======================================================<br>');
  $Std::Config::debugging_digikol->ShowOnDebug('graboCotizacionOP <br>');
  $Std::Config::debugging_digikol->ShowOnDebug(' =======================================================<br>');
  $result = $object->graboCotizacionOP();
 
  if ($result) 
  {  
    $Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló insert cotizacion OP.....<br>');
    $query->rollbacktran(); 
    return ( 0, 0, $result );
  }
    
  ## Actualizo las facturas a pagadas en la tabla de cuotas. 
  $Std::Config::debugging_digikol->ShowOnDebug(' <br> =======================================================<br>');
  $Std::Config::debugging_digikol->ShowOnDebug('actualizoCuotasFAC <br>');
  $Std::Config::debugging_digikol->ShowOnDebug(' =======================================================<br>');
  if ( $object->getProperty('ESTADO') ne 'CTA' )
  {
	$result = $object->actualizoCuotasFAC();
	if ($result) 
	{  
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló actualización de facturas.....<br>');
		$query->rollbacktran(); 
		return ( 0, 0, $result );
	}
  } 	
  
  ##### Grabo los comprobantes imputados a la OP.
  $Std::Config::debugging_digikol->ShowOnDebug(' <br> =======================================================<br>');
  $Std::Config::debugging_digikol->ShowOnDebug('ImputoComprobantes <br>');
  $Std::Config::debugging_digikol->ShowOnDebug(' =======================================================<br>'); 
  if ( $object->getProperty('ESTADO') ne 'CTA' )
  {
	$result = $object->ImputoComprobantes();
	if ($result) 
	{  
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló imputación de comprobantes.....<br>');
		$query->rollbacktran(); 
		return ( 0, 0, $result );
	}
   }
  ##### Debo actualizar el estado de los comprobantes en la tabla de comprobantes de compra.
  $Std::Config::debugging_digikol->ShowOnDebug(' <br> =======================================================<br>');
  $Std::Config::debugging_digikol->ShowOnDebug('actualizoComprobantes <br>');
  $Std::Config::debugging_digikol->ShowOnDebug(' =======================================================<br>'); 
  if ( $object->getProperty('ESTADO') ne 'CTA' )
  {
	$Std::Config::debugging_digikol->ShowOnDebug('Sigo....actualizando los comprobantes de compra afectados por la OP. ....<br>');
	$result = $object->actualizoComprobantes();
	if ($result) 
	{	  
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló actualización de comprobantes.....<br>');
		$query->rollbacktran(); 
		return ( 0, 0, $result );
	}
  }  
  # $Std::Config::debugging_digikol->ShowOnDebug('Cargo tabla impositiva ....<br>');
  ##### Grabo la tabla de cargas impositivas acumuladas GVA29.
  $Std::Config::debugging_digikol->ShowOnDebug('<br>  =======================================================<br>');
  $Std::Config::debugging_digikol->ShowOnDebug('graboRetenciones <br>');
  $Std::Config::debugging_digikol->ShowOnDebug(' =======================================================<br>'); 
  if ( $object->getProperty('ESTADO') ne 'CTA' )
  {
	$result = $object->graboRetenciones();
	if ($result) 
	{  
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló cargas impositivas.....<br>');
		$query->rollbacktran(); 
		return ( 0, 0, $result );
	}
  }	
   $Std::Config::debugging_digikol->ShowOnDebug('Sigo....Movimientos de tesorería cabecera...<br>');
   # Grabo el movimiento de tesorería.
   $Std::Config::debugging_digikol->ShowOnDebug(' <br> =======================================================<br>');
  $Std::Config::debugging_digikol->ShowOnDebug('graboCabeceraMovTesoreria <br>');
  $Std::Config::debugging_digikol->ShowOnDebug(' =======================================================<br>'); 
   $result = $object->graboCabeceraMovTesoreria();
   
   if ($result) 
   {  
     $Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló la carga del movimiento cabecera de tesoreria.....<br>');
     $query->rollbacktran(); 
     return ( 0, 0, $result );
   }
  
  $Std::Config::debugging_digikol->ShowOnDebug(' <br> =======================================================<br>');
  $Std::Config::debugging_digikol->ShowOnDebug('graboDetMovTesoreria <br>');
  $Std::Config::debugging_digikol->ShowOnDebug(' =======================================================<br>'); 
   $result = $object->graboDetMovTesoreria();
   if ($result) 
   {  
     $Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló la carga del movimiento detalle de tesoreria.....<br>');
     $query->rollbacktran(); 
     return ( 0, 0, $result );
   }
   
  $Std::Config::debugging_digikol->ShowOnDebug(' <br> =======================================================<br>');
  $Std::Config::debugging_digikol->ShowOnDebug('graboFormaPago <br>');
  $Std::Config::debugging_digikol->ShowOnDebug(' =======================================================<br>'); 
   $result = $object->graboFormaPago();
   if ($result) 
   {  
     $Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló grabo cheque propio......<br>');
     $query->rollbacktran(); 
     return ( 0, 0, $result );
   }
   
   ##### Debo actualizar el estado de los comprobantes en la tabla de comprobantes de compra.
  $Std::Config::debugging_digikol->ShowOnDebug(' <br> =======================================================<br>');
  $Std::Config::debugging_digikol->ShowOnDebug('updateCCProveedor <br>');
  $Std::Config::debugging_digikol->ShowOnDebug(' =======================================================<br>'); 
  $result = $object->updateCCProveedor();
  if ($result) 
  {  
    $Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló modificacion CC del proveedor.....<br>');
    $query->rollbacktran(); 
    return ( 0, 0, $result );
  }
  
  # $Std::Config::debugging_digikol->ShowOnDebug('Sigo....inserto imagen de OP ....<br>');
  # $result = $object->graboImagenOP();
  # if ($result) 
  # {  
    # $Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló modificacion CC del proveedor.....<br>');
    # $query->rollbacktran(); 
    # return ( 0, 0, $result );
  # }

  $Std::Config::debugging_digikol->ShowOnDebug('Sigo....Genero PDF OP ....<br>');
  my $archivo = $object->generoPDFOP();

  #$Std::Config::debugging_digikol->ShowOnDebug('Sigo....Agrego TXT OP ....<br>');
  #my $archivo_txt = $object->generoTXTOP();

  ###$query->rollbacktran(); 
  $query->committran(); 

  return ($v_ncomp_in_c ,  $object->getProperty('N_COMP'), $result);  
  
}

sub graboImagenOP () {

  my $object  = shift;

  my $linea_horizontal_compl   = "ÚÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄ¿";
  my $separador_columna    = "³";
  my $atributos_linea_titulos  = "NOMBRE=\"\" POS=\"1\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\"";
  my $columna_final_linea    = "        <CAMPO NOMBRE=\"\" POS=\"80\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $separador_columna . "</CAMPO>\r\n";
  my $nro_pag          = 0;
  my $nro_copia        = 1;
  my $linea          = 1;
  my $cant_lineas        = 0;
    
  my $imagen_op  = "";
    
  ## Comienzo documento
  $imagen_op  = "<XML>\r\n";
  $imagen_op .= "  <PAGINA NUMERO=\"" . $nro_pag . "\">\r\n";
  $imagen_op .= "     <COPIA NUMERO=\"" . $nro_copia . "\">\r\n";

  # ENCABEZADO
  $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
  $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">"  . $linea_horizontal_compl . "</CAMPO>\r\n";
  $imagen_op .= "      </LINEA>\r\n";
    $linea ++;
  $cant_lineas ++;
  $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
  my $empresalogo = "ISA";
  if ( $object->getProperty('id_sucursal') eq 2 )
  {
	$empresalogo = "ISA CORP";
  } 
    $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">"  . $separador_columna . $empresalogo . "                    O R D E N   D E   P A G O                            " . $separador_columna  . "</CAMPO>\r\n";  
  $imagen_op .= "      </LINEA>\r\n";
  $linea ++;
  $cant_lineas ++;
  $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
  $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">"  . $separador_columna . "NºOrden de Pago: </CAMPO>\r\n";  
    $imagen_op .= "        <CAMPO NOMBRE=\"\@NR\" POS=\"19\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $object->getProperty('N_COMP') . "</CAMPO>\r\n";  
  $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"57\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">Fecha    : </CAMPO>\r\n";  
  $imagen_op .= "        <CAMPO NOMBRE=\"\@FR\" POS=\"68\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $object->getProperty('FECHA_EMIS') . "</CAMPO>\r\n";  
    $imagen_op .=        $columna_final_linea;      
    $imagen_op .= "      </LINEA>";    
    $linea ++;
  $cant_lineas ++;
  $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
  $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">"  . $separador_columna . "Proveedor      : </CAMPO>\r\n";   
    $imagen_op .= "        <CAMPO NOMBRE=\"\@CP\" POS=\"19\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $object->getProperty('COD_PROVEE') . "</CAMPO>\r\n";    
    $imagen_op .= "        <CAMPO NOMBRE=\"\@NP\" POS=\"26\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $object->getProperty('NOMBRE_PROVEE') . "</CAMPO>\r\n";    
    $imagen_op .= $columna_final_linea;      
    $imagen_op .= "      </LINEA>\r\n";    
    $linea ++;
  $cant_lineas ++;
  $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
  $imagen_op .= "        <CAMPO " . $atributos_linea_titulos . ">"  . $separador_columna . "C.U.I.T.       : </CAMPO>\r\n";   
  $imagen_op .= "        <CAMPO NOMBRE=\"\@CU\" POS=\"19\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $object->getProperty('CUIT') . "</CAMPO>\r\n";       
  $imagen_op .= "      </LINEA>\r\n";    
  $linea ++;
  $cant_lineas ++;
  $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
  $imagen_op .= "        <CAMPO " . $atributos_linea_titulos . ">ÀÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÙ</CAMPO>\r\n";
  #  $imagen_op .= $columna_final_linea;      
  $imagen_op .= "      </LINEA>\r\n";    
    
  ## Sección Imputaciones
  $linea ++;
  $cant_lineas ++;
  $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
  $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">ÚÄÄÄÄÄÄÄÄÄÄÄÄÂÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄ IMPUTACION ÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÂÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄ¿</CAMPO>\r\n"; 
  $imagen_op .= "      </LINEA>\r\n";
  
  ## Comprobantes
  $linea ++;
  $cant_lineas ++;
  $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
  $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">" . $separador_columna . " Tipo Comp. " . $separador_columna . 
                  "    Nro. Comprobante    " . $separador_columna . "     Fecha Vto.     " . $separador_columna . 
                  "      Importe      " . $separador_columna . "</CAMPO>\r\n";
    $imagen_op .= "      </LINEA>\r\n";  
  $linea ++;
  $cant_lineas ++;
  $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
  $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">"  . $linea_horizontal_compl . "</CAMPO>\r\n";
  $imagen_op .= "      </LINEA>\r\n";
  $linea ++;
  $cant_lineas ++;
  my $monto_total_cbte = 0.0; 
  my $importe_linea    = 0.0; 
  my $max_len_importe  = 14; 
  my $pad_importe      = 0; 
  # Comprobantes imputados.
  for ( my $i = 1; $i <= $object->getMaxLine(); $i++)
  {
   # formateo el importe a 2 decimales 
    $importe_linea = sprintf("%.2f",  $object->getLineProperty('L_IMPORTE_TO',  $i) ); 
   # calculo la cantidad de espacio para que la cifra llega a la cantidad de espacios especificada
	$pad_importe   = $max_len_importe - length $importe_linea; 
	
    $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
    $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">"  . $separador_columna . "</CAMPO>\r\n";
    $imagen_op .= "        <CAMPO NOMBRE=\"\@TC\" POS=\"6\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $object->getLineProperty('L_T_COMP',  $i) . "</CAMPO>\r\n";    
    $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"14\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">"  . $separador_columna . "</CAMPO>\r\n";
    $imagen_op .= "        <CAMPO NOMBRE=\"\@NC\" POS=\"20\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $object->getLineProperty('L_N_COMP',  $i) . "</CAMPO>\r\n";    
    $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"39\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">"  . $separador_columna . "</CAMPO>\r\n";
    $imagen_op .= "        <CAMPO NOMBRE=\"\@FV\" POS=\"45\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $object->getLineProperty('L_FECHA_EMIS',  $i) . "</CAMPO>\r\n";    
    $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"60\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">"  . $separador_columna . "</CAMPO>\r\n";
    $imagen_op .= "        <CAMPO NOMBRE=\"\@IM\" POS=\"64\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" 
	                                         . ' ' x $pad_importe . $importe_linea . "</CAMPO>\r\n";    
    $imagen_op .=      $columna_final_linea;      
    $imagen_op .= "      </LINEA>\r\n";
    $linea ++;
    $cant_lineas ++;
    if ($object->getLineProperty('L_T_COMP',  $i) eq 'N/C' or $object->getLineProperty('L_T_COMP',  $i)  eq 'NCI') {
	   $monto_total_cbte -=  $object->getLineProperty('L_IMPORTE_TO',  $i); 
	} else { 
	   $monto_total_cbte +=  $object->getLineProperty('L_IMPORTE_TO',  $i); 
	} 
   }
   # Lineas en blanco
   while ( $linea <=45 ) 
   { 
		$imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
		$imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">"  . $separador_columna . "</CAMPO>\r\n";
		$imagen_op .= "        <CAMPO NOMBRE=\"\@TC\" POS=\"6\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">   </CAMPO>\r\n";    
		$imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"14\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">"  . $separador_columna . "</CAMPO>\r\n";
		$imagen_op .= "        <CAMPO NOMBRE=\"\@NC\" POS=\"20\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">   </CAMPO>\r\n";     
		$imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"39\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">"  . $separador_columna . "</CAMPO>\r\n";
		$imagen_op .= "        <CAMPO NOMBRE=\"\@FV\" POS=\"45\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">   </CAMPO>\r\n";     
		$imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"60\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">"  . $separador_columna . "</CAMPO>\r\n";
		$imagen_op .= "        <CAMPO NOMBRE=\"\@IM\" POS=\"64\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">   </CAMPO>\r\n";     
		$imagen_op .= $columna_final_linea;      
		$imagen_op .= "      </LINEA>\r\n";
		$linea ++;
		$cant_lineas ++;
   }  
   $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
   $imagen_op .= "        <CAMPO " . $atributos_linea_titulos . ">ÀÄÄÄÄÄÄÄÄÄÄÄÄÁÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÅÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÅÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄ´</CAMPO>\r\n";
   $imagen_op .= "      </LINEA>\r\n";
   $linea ++;
   $cant_lineas ++;
   $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
   $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"39\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" .
                  $separador_columna . " PAGO A CUENTA:     " . $separador_columna . "</CAMPO>\r\n";
   $imagen_op .= "        <CAMPO NOMBRE=\"\@PC\" POS=\"64\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">         0.00</CAMPO>\r\n";                
   $imagen_op .=           $columna_final_linea;      
   $imagen_op .= "      </LINEA>\r\n";
   $linea ++;
   $cant_lineas ++;   
   $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
   $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"39\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" .
                  $separador_columna . " TOTAL  </CAMPO>\r\n";

   
   if ( $object->getProperty('MON_CTE') eq 1 ) # 0 Dolares - 1 Pesos
   {
      $imagen_op .= "        <CAMPO NOMBRE=\"\@LM\" POS=\"48\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">PESOS</CAMPO>\r\n";

   }else{
      $imagen_op .= "        <CAMPO NOMBRE=\"\@LM\" POS=\"48\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">DOLARES</CAMPO>\r\n";

   }
   $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"60\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" 
                                                                       . $separador_columna . "</CAMPO>\r\n";


   # formateo el importe a 2 decimales 
   $monto_total_cbte = sprintf("%.2f",  $monto_total_cbte ); 
   # calculo la cantidad de espacio para que la cifra llega a la cantidad de espacios especificada
   $pad_importe   = $max_len_importe - length $monto_total_cbte; 
	
   $imagen_op .= "        <CAMPO NOMBRE=\"\@TP\" POS=\"62\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" 
                                                                    . ' ' x $pad_importe  . $monto_total_cbte . "</CAMPO>\r\n";                                
   $imagen_op .= $columna_final_linea;      
   $imagen_op .= "      </LINEA>\r\n";
   $linea ++;
   $cant_lineas ++;   
   $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
   $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"39\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">ÀÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÁÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÙ</CAMPO>\r\n";
   $imagen_op .= "      </LINEA>\r\n";   
      
   ## Sección Detalle del pago 
   $linea ++;
   $cant_lineas ++;   
   $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
   $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">ÚÄÄÄÄÄÄÄÄÄÄÄÄÄÄDETALLE DE PAGOÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÂÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄ¿</CAMPO>\r\n";
   $imagen_op .= "      </LINEA>\r\n";   
   
   $linea ++;
   $cant_lineas ++;   
   $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
   $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">" 
                                       . $separador_columna . " IMPUTACION                                               " 
                     . $separador_columna . "        IMPORTE    " 
                     . $separador_columna . "</CAMPO>\r\n";      
   $imagen_op .= "      </LINEA>\r\n";   
   
   $linea ++;
   $cant_lineas ++;   
   $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
   $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">ÃÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÅÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄ´</CAMPO>\r\n";
   $imagen_op .= "      </LINEA>\r\n";   
   
   $linea ++;
   $cant_lineas ++;   
   $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
   $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">" 
                                             . $separador_columna . "             RETENCION DE GANANCIAS                       " 
                         . $separador_columna . "</CAMPO>\r\n";
  my $flag = 0;
  # Agrega las lineas de retenciones IGUAL a Ganancias , si existe sino va una linea vacia
  for ( my $i = 1; $i <= $object->getMaxLineRet(); $i++)
  {
    if ( $object->getLineProperty('LRET_TIPO_RETEN',  $i) eq 'G' 
	  && $object->getLineProperty('LRET_RETENCIONES',  $i) )
    {

	   # formateo el importe a 2 decimales 
	   my $importe = sprintf("%.2f",   $object->getLineProperty('LRET_RETENCIONES',  $i) ); 
	   # calculo la cantidad de espacio para que la cifra llega a la cantidad de espacios especificada
	   $pad_importe   = $max_len_importe - length $importe; 
		
       $imagen_op .= "        <CAMPO NOMBRE=\"\@L2\" POS=\"62\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . 
                  ' ' x $pad_importe . $importe . "</CAMPO>\r\n";   
      $flag  = 1;            
    }              
  }
  if ( !$flag)
  {
       $imagen_op .= "        <CAMPO NOMBRE=\"\@L2\" POS=\"62\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\"></CAMPO>\r\n";   
  }
   
   $imagen_op .= $columna_final_linea;      
   $imagen_op .= "      </LINEA>\r\n";   
   $linea ++;
   $cant_lineas ++;   

  # Agrega las lineas de retenciones DISTINTAS a Ganancias
  for ( my $i = 1; $i <= $object->getMaxLineRet(); $i++)
  {
    if (   $object->getLineProperty('LRET_TIPO_RETEN',  $i) ne 'G'
        && $object->getLineProperty('LRET_RETENCIONES',  $i) )
    {
		$imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
		$imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">"  . $separador_columna . "</CAMPO>\r\n";
			$imagen_op .= "        <CAMPO NOMBRE=\"\@CO\" POS=\"2\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $object->getLineProperty('LRET_COD_CUENTA',   $i) . "</CAMPO>\r\n";  
		$imagen_op .= "        <CAMPO NOMBRE=\"\@DC\" POS=\"15\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $object->getLineProperty('LRET_DESC_CUENTA',  $i) . "</CAMPO>\r\n";       
		$imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"60\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $separador_columna . "</CAMPO>\r\n";
		

	   # formateo el importe a 2 decimales 
	   my $importe = sprintf("%.2f",   $object->getLineProperty('LRET_RETENCIONES',  $i) ); 
	   # calculo la cantidad de espacio para que la cifra llega a la cantidad de espacios especificada
	   $pad_importe   = $max_len_importe - length $importe; 
		
	
		$imagen_op .= "        <CAMPO NOMBRE=\"\@IP\" POS=\"62\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . ' ' x $pad_importe . $importe . "</CAMPO>\r\n";       
		$imagen_op .=         $columna_final_linea;      
		$imagen_op .= " </LINEA>\r\n";   
		
		$linea ++;
		$cant_lineas ++;   
    }              
  }
 
     # Agrega las lineas de Cheques acumuladas por cuentas
  for ( my $i = 1; $i <= $object->getMaxLineImputaCuenta(); $i++)
  {
    if ( $object->getLineProperty('LIC_TIPO_IMPUTACION',  $i) eq 'CHEQUE') 
    {
      $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
      $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">"  . $separador_columna . "</CAMPO>\r\n";
      $imagen_op .= "        <CAMPO NOMBRE=\"\@CO\" POS=\"2\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $object->getLineProperty('LIC_COD_CUENTA', $i) . "</CAMPO>\r\n";  
      $imagen_op .= "        <CAMPO NOMBRE=\"\@DC\" POS=\"15\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $object->getLineProperty('LIC_DESC_CUENTA', $i) . "</CAMPO>\r\n";       
      $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"60\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $separador_columna . "</CAMPO>\r\n";
	   # formateo el importe a 2 decimales 
	   my $importe = sprintf("%.2f",   $object->getLineProperty('LIC_IMPORTE', $i)  ); 
	   # calculo la cantidad de espacio para que la cifra llega a la cantidad de espacios especificada
	   $pad_importe   = $max_len_importe - length $importe; 
		

      $imagen_op .= "        <CAMPO NOMBRE=\"\@IP\" POS=\"62\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . ' ' x $pad_importe . $importe  . "</CAMPO>\r\n";        
      $imagen_op .=        $columna_final_linea;      
      $imagen_op .= " </LINEA>\r\n";   
      
      $linea ++;
      $cant_lineas ++;  
    }
   }
   
   while ( $linea <=57 ) 
   {
   
        $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n";
    $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">"  . $separador_columna . "</CAMPO>\r\n";
    $imagen_op .= "        <CAMPO NOMBRE=\"\@CO\" POS=\"2\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">   </CAMPO>\r\n";  
    $imagen_op .= "        <CAMPO NOMBRE=\"\@DC\" POS=\"15\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">   </CAMPO>\r\n";  
    $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"60\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">"  . $separador_columna . "</CAMPO>\r\n";  
    $imagen_op .= "        <CAMPO NOMBRE=\"\@IP\" POS=\"62\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">   </CAMPO>\r\n";  
    $imagen_op .= $columna_final_linea;      
    $imagen_op .= "      </LINEA>\r\n";   
    
    $linea ++;
    $cant_lineas ++;   
  }  
        $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n"; 
        $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">ÀÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÂÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÂÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄ¿</CAMPO>\r\n";
    $imagen_op .= "      </LINEA>\r\n";   
    
    $linea ++;
    $cant_lineas ++;   

    $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n"; 
    $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"20\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">TOTALES      :      " . $separador_columna . 
                                            "                   " . $separador_columna . "</CAMPO>\r\n";

	   # formateo el importe a 2 decimales 
	   my $importe = sprintf("%.2f",   $object->getProperty('IMPORTE_TO')  ); 
	   # calculo la cantidad de espacio para que la cifra llega a la cantidad de espacios especificada
	   $pad_importe   = $max_len_importe - length $importe; 
		
		
    $imagen_op .= "    <CAMPO NOMBRE=\"\@L1\" POS=\"66\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" .  ' ' x $pad_importe . $importe  . "</CAMPO>\r\n"  ;
    $imagen_op .=        $columna_final_linea;      
    $imagen_op .= " </LINEA>\r\n";  
        $linea ++;
    $cant_lineas ++;   
      $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n"; 
        $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"40\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">ÀÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÁÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÙ</CAMPO>\r\n";  
        $imagen_op .= "      </LINEA>\r\n";  
    
    ## Sección detalle Cheques
    $linea ++;
    $cant_lineas ++;   
      $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n"; 
    $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">ÚÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÂÄÄÄÄÄDetalle de ChequesÄÄÄÄÄÄÄÄÄÄÂÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄ¿</CAMPO>\r\n";
    $imagen_op .= "      </LINEA>\r\n";  
    
    ## Sección detalle Cheques
    $linea ++;
    $cant_lineas ++;   
      $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n"; 
    $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">" . $separador_columna . "          Banco         " . 
                                                                    $separador_columna . "   Nro.Cheque     " . 
                                    $separador_columna . "   Fecha      " . 
                                    $separador_columna . "       Importe     " .
                                    $separador_columna . "</CAMPO>\r\n";
      $imagen_op .= "      </LINEA>\r\n";    
      $linea ++;
      $cant_lineas ++;   
      $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n"; 
      $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">ÃÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÅÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÅÄÄÄÄÄÄÄÄÄÄÄÄÄÄÅÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄ´</CAMPO>\r\n";
      $imagen_op .= "      </LINEA>\r\n";    
      $linea ++;
      $cant_lineas ++;   
    
      # Lista de Cheques
    # Comprobantes imputados.
    for ( my $i = 1; $i <= $object->getMaxLineFon(); $i++)
    {
      $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n"; 
      $imagen_op .= "        <CAMPO " . $atributos_linea_titulos . ">"  . $separador_columna . "</CAMPO>\r\n";
      $imagen_op .= "        <CAMPO NOMBRE=\"\@BC\" POS=\"2\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $object->getLineProperty('LFON_DESC_BANCO',  $i) . "</CAMPO>\r\n";
      $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"26\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $separador_columna . "</CAMPO>\r\n";
      $imagen_op .= "        <CAMPO NOMBRE=\"\@NQ\" POS=\"27\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $object->getLineProperty('LFON_NRO_CHEQUE',  $i) . "</CAMPO>\r\n";
      $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"45\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $separador_columna . "</CAMPO>\r\n";
      $imagen_op .= "        <CAMPO NOMBRE=\"\@FC\" POS=\"49\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $object->getLineProperty('LFON_FECHA_CHEQUE',  $i) . "</CAMPO>\r\n";
      $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"60\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $separador_columna . "</CAMPO>\r\n";
      $imagen_op .= "        <CAMPO NOMBRE=\"\@IC\" POS=\"69\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $object->getLineProperty('LFON_IMPORTE_CHEQUE',  $i) . "</CAMPO>\r\n";
      $imagen_op .=         $columna_final_linea;      
      $imagen_op .= " </LINEA>\r\n";  
      $linea ++;
      $cant_lineas ++;   
    }
    
    while ( $linea <=70 )
    {
      $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n"; 
      $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">"  . $separador_columna . "</CAMPO>\r\n";
      $imagen_op .= "        <CAMPO NOMBRE=\"\@BC\" POS=\"2\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">   </CAMPO>\r\n";
      $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"26\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $separador_columna . "</CAMPO>\r\n";
      $imagen_op .= "        <CAMPO NOMBRE=\"\@NQ\" POS=\"27\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">   </CAMPO>\r\n";
      $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"45\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $separador_columna . "</CAMPO>\r\n";
      $imagen_op .= "        <CAMPO NOMBRE=\"\@FC\" POS=\"49\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">   </CAMPO>\r\n";
      $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"60\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $separador_columna . "</CAMPO>\r\n";
      $imagen_op .= "        <CAMPO NOMBRE=\"\@IC\" POS=\"69\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">   </CAMPO>\r\n";
      $imagen_op .= $columna_final_linea;      
      $imagen_op .= "      </LINEA>\r\n";  
      $linea ++;
      $cant_lineas ++;   
    }
       
       $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n"; 
       $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">ÃÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÁÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÁÄÄÄÄÄÄÄÄÄÄÄÄÄÄÅÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄ´</CAMPO>\r\n";
       $imagen_op .= "      </LINEA>\r\n";  
     $linea ++;
     $cant_lineas ++;   
       $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n"; 
       $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">" . $separador_columna . "COTIZACION PAGO: </CAMPO>\r\n"; 
     $imagen_op .= "        <CAMPO NOMBRE=\"\@CZ\" POS=\"19\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">" . $object->getProperty('COTIZACION') . "</CAMPO>\r\n";
       $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"37\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">ARS/USD                " .
                                  $separador_columna . "                   " . 
                                  $separador_columna . "</CAMPO>\r\n";
       $imagen_op .= "      </LINEA>\r\n";  
     $linea ++;
     $cant_lineas ++;   
       $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n"; 
       $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . ">ÀÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÁÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÙ</CAMPO>\r\n";
       $imagen_op .= "      </LINEA>\r\n";  
     $linea ++;
     $cant_lineas ++;   

     $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n"; 
       $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . "></CAMPO>\r\n";
     $imagen_op .= "      </LINEA>\r\n";  
     $linea ++;
     $cant_lineas ++;   

     $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n"; 
     $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"7\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">----------------          ---------------          ------------------</CAMPO>\r\n";
     $imagen_op .= "      </LINEA>\r\n";  
     $linea ++;
     $cant_lineas ++;  
    
     $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n"; 
     $imagen_op .= "        <CAMPO NOMBRE=\"\" POS=\"7\" COMP=\"\" NEGR=\"NO\" SUBR=\"NO\" CBAR=\"NO\" ALTOBAR=\"0\">CONFECCIONO           APROBACION (CA)          FIRMA(PC/MS/JE/GCH)</CAMPO>\r\n";
     $imagen_op .= "      </LINEA>\r\n";  
     $linea ++;
     $cant_lineas ++;  
     
     $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n"; 
       $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . "></CAMPO>\r\n";
     $imagen_op .= "      </LINEA>";  
     $linea ++;
     $cant_lineas ++;  
     
     $imagen_op .= "      <LINEA NUMERO=\"" . $linea . "\">\r\n"; 
       $imagen_op .= "       <CAMPO " . $atributos_linea_titulos . "></CAMPO>\r\n";
     $imagen_op .= "      </LINEA>\r\n";  
     
     # Fin del la impresión. Cierre del documento
       $imagen_op .= "  </COPIA>\r\n";
     $imagen_op .= " </PAGINA>\r\n";
     $imagen_op .= "</XML>\r\n";
    
    # Fin de XML !!! 
    
    ## Inserción en tabla cpa04ty
    my $query       = Std::Query->new( $object->{'CONEXION'} );
    my $result    = "";
    my $txtconsulta = "";
    
    $txtconsulta = " INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablacpa_imagenes_comp . " "; ##CPA04TY
        $txtconsulta .= "    ([FILLER] ,[TCOMP_IN_C] ,[NCOMP_IN_C] ,[IMG_TYP]) ";
    $txtconsulta .= " VALUES ";
        $txtconsulta .= " ('"   . $object->getProperty('FILLER') . "' ";              ## FILLER
        $txtconsulta .= ",  '" .  $object->getProperty('TCOMP_IN_C') . "' ";
    $txtconsulta .= ",  " .  $object->getProperty('NCOMP_IN_C') . " ";
    $txtconsulta .= ",  '" .  $imagen_op . "') ";
           
    $Std::Config::debugging_digikol->ShowOnDebug('Insert Texto Impresion OP..: ' . $txtconsulta .  ' <br>');

    return $query->ejecutatran($txtconsulta);
    
} # graboImagenOP

sub   pdfPrintEncabezadoOP {
       my $pdftable       = shift;
       my $pdf            = shift;
       my $page           = shift;
       my $encabezado     = shift; 
       my $logo           = shift;
       my $num_page   	  = shift;
	   my $id_sucursal    = shift;
	   my $font_size     = 10; 
	   
	 $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintEncabezadoOP -> Agrego el logo  <br>');                         
	 $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintEncabezadoOP -> Numero PAGINA ' . $num_page.  '<br>' );

     # Si se quiere el LOGO descomentar esta seccion
     my $photo = $page->gfx;
     ##die("No pudo abrir el archivo: $!") unless -e $logo;
     my $photo_file = $pdf->image_gif($logo);
	 if ($id_sucursal eq 1){
		$photo->image( $photo_file, 150 / mm, 260 / mm, 37.5 / mm, 37.5 / mm );
	}elsif ($id_sucursal eq 10){
		$photo->image( $photo_file, 140 / mm, 270 / mm, 50 / mm, 21 / mm );
	 }else{
		$photo->image( $photo_file, 125 / mm, 270 / mm, 50 / mm, 21 / mm );
	 }
     # FIN Si se quiere el LOGO descomentar esta seccion

    my $curr_start_y  = 0;
    my $pages_spanned = 0;
    my $curr_page    = $page; 
    
	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintEncabezadoOP -> Tabla Encabezado  <br>');                         

    # build the table layout
    ($curr_page, $pages_spanned, $curr_start_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $encabezado,
         x => 50,
         -w => 495,
         start_y => 750, #795
         next_y  => 750,
         -start_h => 100,
         next_h  => 100,
         # some optional params
         -padding => 3,
         padding_right => 10,
		 # Con white no se ven las lineas
		 border_color => 'white',
        # background_color_odd  => 'lightblue',
        # background_color_even => "#CCCCCC", #cell background color for even rows
         header_props          => { 
             bg_color   => "#FFFFFF",
             font       => $pdf->corefont("Arial Bold", -encoding => "latin1"),
             font_size  => 14,
             #font_color => "#006600",
             repeat     => 1,
         },
         column_props => [
            {
                #min_w => 150,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
            {
                min_w => 150,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
            {
                #min_w => 150,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
			},
            {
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
           [#Row 3
           ],
           [#Row 4
           ],
#           # etc.
         ],
    );

   $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintEncabezadoOP -> Fin Encabezado <br>');                         

  return ($curr_page, $num_page + 1, $curr_start_y);

}    
 
sub   pdfPrintZoneOP5Col {
       my $pdftable 	= shift;
       my $pdf      	= shift;
       my $page     	= shift;
       my $texto 		= shift; 
       my $start_y  	= shift;
       my $next_start_y 	= shift; 
	   my $head_bg_color	= shift; 
	   
	 $Std::Config::debugging_digikol->ShowOnDebug('.     pdfPrintZoneOP5Col -> Inicio  <br>');                         
	   my $font_size     = 8; 
	 
	 # Esto es para que si en algun momento la tabla se va a 
	 # crear debajo del area de impresion le demos un inicio 

	 if ( $start_y <= 60 ) {
	   $start_y = $next_start_y;
	   $page    =  $pdf->page();
     
	 }

	 my $start_h = (646 - ( 676 - $start_y)); 
 
	 $Std::Config::debugging_digikol->ShowOnDebug('.     pdfPrintZoneOP5Col -> start_y  ' 		. $start_y 		. ' <br>');                         
	 $Std::Config::debugging_digikol->ShowOnDebug('.     pdfPrintZoneOP5Col -> start_h  ' 		. $start_h 		. ' <br>');                         
	 $Std::Config::debugging_digikol->ShowOnDebug('.     pdfPrintZoneOP5Col -> next_start_y  ' 	. $next_start_y . ' <br>');                         
     
	my $header_font = ""; 
	if ( $head_bg_color eq "#CCCCCC" ) {
		$header_font = "Arial Bold";


		(my $end_page, my $pages_spanned, my $table_bot_y)= $pdftable->table(
			 # required params
			 $pdf,
			 $page,
			 $texto,
			 x => 50,
			 -w => 495,
			 start_y => $start_y,
			 next_y  => $next_start_y,
			 ##-start_h => 400,
			 # 676 Es la posicion de Inicio de Todas las Paginas
			 # 616 es todo lo que quiero imprimir en cada pagina
			 -start_h => $start_h, #616 - ( 676 - $start_y),
			 #-start_h => 500,
			 next_h   => 500,
			 # some optional params
			 -padding => 2,
			 padding_right => 10,
			 font_size => $font_size, 
			 padding_top => 1, 
			 padding_bottom => 1, 
			 draw_border => 'vline', # tline, hline, vline, bline, all, none
			 # background_color_odd  => 'lightblue',
			 # background_color_even => "#CCCCCC", #cell background color for even rows
			 header_props          => { 
				 bg_color    => $head_bg_color, ##CCCCCC #8CA6C5
				 font        => $pdf->corefont($header_font , -encoding => "latin1"),
				 font_size   => $font_size,
				 repeat      => 1,
				 draw_border => 'all',
			 },
			 column_props => [
				{
					min_w => 50,
					justify => "center",
					font => $pdf->corefont("Arial", -encoding => "latin1"),
					font_size => $font_size,
					#font_color=> 'white',
					#background_color => '#8CA6C5',
				},
				{
					min_w => 80,
					justify => "center",
					font => $pdf->corefont("Arial", -encoding => "latin1"),
					font_size => $font_size,
					#font_color=> 'white',
					#background_color => '#8CA6C5',
				},
				{
					min_w => 105,
					justify => "center",
					font => $pdf->corefont("Arial", -encoding => "latin1"),
					font_size => $font_size,
					#font_color=> 'white',
					#background_color => '#8CA6C5',
				},
				{
					min_w => 80,
					justify => "center",
					font => $pdf->corefont("Arial", -encoding => "latin1"),
					font_size => $font_size,
					#font_color=> 'white',
					#background_color => '#8CA6C5',
				},
				{
					min_w => 80,
					justify 	=> "right",
					font => $pdf->corefont("Arial", -encoding => "latin1"),
					font_size => $font_size,
				},
				{
					min_w => 80,
					justify 	=> "right",
					font 		=> $pdf->corefont("Arial", -encoding => "latin1"),
					font_size 	=> $font_size,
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
			   [#Row 5
			   ],
			   [#Row 6
			   ],
			 ],
		);
		$Std::Config::debugging_digikol->ShowOnDebug('.     pdfPrintZoneOP5Col -> Fin <br>');                         

		return ($end_page, $table_bot_y, $pages_spanned);
	} else { 
		$header_font = "Arial";



			(my $end_page, my $pages_spanned, my $table_bot_y)= $pdftable->table(
				 # required params
				 $pdf,
				 $page,
				 $texto,
				 x => 50,
				 -w => 495,
				 start_y => $start_y,
				 next_y  => $next_start_y,
				 ##-start_h => 400,
				 # 676 Es la posicion de Inicio de Todas las Paginas
				 # 616 es todo lo que quiero imprimir en cada pagina
				 -start_h => $start_h, #616 - ( 676 - $start_y),
				 #-start_h => 500,
				 next_h   => 500,
				 # some optional params
				 -padding => 2,
				 padding_right => 10,
				 font_size => $font_size, 
				 padding_top => 1, 
				 padding_bottom => 1, 
				 draw_border => 'vline', # tline, hline, vline, bline, all
				 # background_color_odd  => 'lightblue',
				 # background_color_even => "#CCCCCC", #cell background color for even rows
		#         header_props          => { 
		#             bg_color   => $head_bg_color, ##CCCCCC #8CA6C5
		#             font       => $pdf->corefont($header_font , -encoding => "latin1"),
		#             font_size  => 10,
		#             repeat     => 1,
		#         },
				 column_props => [
					{
						min_w => 50,
						justify => "center",
						font => $pdf->corefont("Arial", -encoding => "latin1"),
						font_size => $font_size,
						#font_color=> 'white',
						#background_color => '#8CA6C5',
					},
					{
						min_w => 80,
						justify => "center",
						font => $pdf->corefont("Arial", -encoding => "latin1"),
						font_size => $font_size,
						#font_color=> 'white',
						#background_color => '#8CA6C5',
					},
					{
						min_w => 105,
						justify => "center",
						font => $pdf->corefont("Arial", -encoding => "latin1"),
						font_size => $font_size,
						#font_color=> 'white',
						#background_color => '#8CA6C5',
					},
					{
						min_w => 80,
						justify => "center",
						font => $pdf->corefont("Arial", -encoding => "latin1"),
						font_size => $font_size,
						#font_color=> 'white',
						#background_color => '#8CA6C5',
					},
					{
						min_w => 80,
						justify 	=> "right",
						font => $pdf->corefont("Arial", -encoding => "latin1"),
						font_size => $font_size,
					},
					{
						min_w => 80,
						justify 	=> "right",
						font 		=> $pdf->corefont("Arial", -encoding => "latin1"),
						font_size 	=> $font_size,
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
				   [#Row 5
				   ],
				   [#Row 6
				   ],
				 ],
			);		

			$Std::Config::debugging_digikol->ShowOnDebug('.     pdfPrintZoneOP5Col -> Fin <br>');                         

			return ($end_page, $table_bot_y, $pages_spanned);	
	}




}    




sub   pdfPrintZoneOP4Col {
       my $pdftable 	= shift;
       my $pdf      	= shift;
       my $page     	= shift;
       my $texto 		= shift; 
       my $start_y  	= shift;
       my $next_start_y  = shift;
 	   my $head_bg_color = shift;   
	  
	 $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP4Col -> Inicio  <br>');                         
	my $font_size = 8 ; 
	 # Esto es para que si en algun momento la tabla se va a 
	 # crear debajo del area de impresion le demos un inicio 

	 if ( $start_y <= 30 ) {
	   $start_y = $next_start_y;
	   $page    =  $pdf->page();
     }

	 my $start_h = (646 - ( 676 - $start_y)); 
 
	 $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP4Col -> start_y  ' 		. $start_y 		. ' <br>');                         
	 $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP4Col -> start_h  ' 		. $start_h 		. ' <br>');                         
	 $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP4Col -> next_start_y  ' 	. $next_start_y . ' <br>');                         
	 $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP4Col -> texto  ' 			. $texto 		. ' <br>');                         
     
	my $header_font = "";  
	if ( $head_bg_color eq "#CCCCCC" ) {
		$header_font = "Arial Bold";
	} else { 
		$header_font = "Arial";
	}


	(my $end_page, my $pages_spanned, my $table_bot_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $texto,
         x => 50,
         -w => 495,
         start_y => $start_y,
         next_y  => $next_start_y,
         ##-start_h => 400,
         # 676 Es la posicion de Inicio de Todas las Paginas
         # 616 es todo lo que quiero imprimir en cada pagina
         -start_h => $start_h, #616 - ( 676 - $start_y),
		 #-start_h => 500,
         next_h   => 500,
         # some optional params
         -padding => 2,
         padding_right => 10,
		 font_size => $font_size, 
		 padding_top => 1, 
		 padding_bottom => 1, 
		 draw_border => "vline",
		 # background_color_odd  =>$head_bg_color, 
         # background_color_even => $head_bg_color,  #cell background color for even rows
         header_props          => { 
             bg_color    => $head_bg_color, ##CCCCCC #8CA6C5
             font        => $pdf->corefont($header_font , -encoding => "latin1"),
             font_size   => $font_size,
             repeat      => 1,
             draw_border => "all",
         },
         column_props => [
            {
                min_w => 110,
                justify => "center",
                font => $pdf->corefont('Arial' , -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
			},
            {
                min_w => 135,
                justify => "center",
                font => $pdf->corefont('Arial' , -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
			{
                min_w => 135,
                justify => "center",
                font => $pdf->corefont('Arial'  , -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
            {
                min_w => 110,
                justify 	=> "right",
                font => $pdf->corefont('Arial'  , -encoding => "latin1"),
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
         ],
    );

	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP4Col -> Fin <br>');                         

	return ($end_page, $table_bot_y, $pages_spanned);

}    

sub   pdfPrintZoneOP3Col {
       my $pdftable 	= shift;
       my $pdf      	= shift;
       my $page     	= shift;
       my $texto 		= shift; 
       my $start_y  	= shift;
       my $next_start_y = shift; 


	my $font_size = 10 ; 

	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP3Col -> Inicio <br>');                         
	 # Esto es para que si en algun momento la tabla se va a 
	 # crear debajo del area de impresion le demos un inicio 
	 # FGBM
	 if ( $start_y <= 30 ) {
	   $start_y = $next_start_y;
	   $page    =  $pdf->page();
     }
#fgbm
	 #	 my $start_h = (646 - ( 676 - $start_y)); 
 

 (my $end_page, my $pages_spanned, my $table_bot_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $texto,
         x => 50,
         -w => 495,
         start_y => $start_y,
         next_y  => $next_start_y,
         ##-start_h => 400,
         # 676 Es la posicion de Inicio de Todas las Paginas
         # 616 es todo lo que quiero imprimir en cada pagina
#fgbm
		 #         -start_h => $start_h, #616 - ( 676 - $start_y),
		 -start_h => 700 - ( 750 - $start_y),
         next_h  => 500,
         # some optional params
         -padding => 2,
         padding_right => 10,
		 font_size => $font_size, 
		 padding_top => 1, 
		 padding_bottom => 1, 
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

	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP3Col -> Fin <br>');                         
	return ($end_page, $table_bot_y, $pages_spanned);

}    

sub   pdfPrintZoneOP2Col {
       my $pdftable 	= shift;
       my $pdf      	= shift;
       my $page     	= shift;
       my $texto 	    = shift; 
       my $start_y  	= shift;
       my $next_start_y = shift;    
       my $bg_color     = shift;   

	   
	my $font_size = 8; 
	
	 # Esto es para que si en algun momento la tabla se va a 
	 # crear debajo del area de impresion le demos un inicio 
	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP2Col -> Inicio <br>');                         
	if ( $start_y <= 30 ) {
	   $start_y = $next_start_y;
	   $page    =  $pdf->page();
    }
	#	 my $start_h = (646 - ( 676 - $start_y)); 
	my $header_font = ""; 
	if ( $bg_color eq  "#CCCCCC" ){ 
		$header_font = "Arial Bold"; 
	} else {
		$header_font = "Arial"; 
	}
	

	(my $end_page, my $pages_spanned, my $table_bot_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $texto,
         x => 50,
         -w => 495,
         start_y => $start_y,
         next_y  => $next_start_y,
         ##-start_h => 400,
         # 676 Es la posicion de Inicio de Todas las Paginas
         # 616 es todo lo que quiero imprimir en cada pagina
		 #         -start_h => $start_h, #616 - ( 676 - $start_y),
		 -start_h => 700 - (750 - $start_y),
         next_h  => 500,
         # some optional params
         -padding => 2,
         padding_right => 10,
		 font_size => $font_size, 
		 padding_top => 1, 
		 padding_bottom => 1, 
		 draw_border => 'vline',
        # background_color_odd  => 'lightblue',
        # background_color_even => "#CCCCCC", #cell background color for even rows
         header_props          => { 
             bg_color   => $bg_color, ##CCCCCC",
             font       => $pdf->corefont($header_font , -encoding => "latin1"),
             font_size  => $font_size,
             #font_color => "#006600",
             repeat     => 1,
			 draw_border => 'all',
         },
         column_props => [
            {
                #min_w => 150,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
			},

            {
                justify => "right",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
			},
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

         ],
    );

	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP2Col -> Fin <br>');                         

	return ($end_page, $table_bot_y, $pages_spanned);

}    


sub   pdfPrintZoneOP1Col {
       my $pdftable 	= shift;
       my $pdf      	= shift;
       my $page     	= shift;
       my $texto 	    = shift; 
       my $start_y  	= shift;
       my $next_start_y = shift;    
       my $bg_color     = shift;   

	   
	my $font_size = 8; 
	
	 # Esto es para que si en algun momento la tabla se va a 
	 # crear debajo del area de impresion le demos un inicio 
	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP1Col -> Inicio <br>');                         
	if ( $start_y <= 30 ) {
	   $start_y = $next_start_y;
	   $page    =  $pdf->page();
    }
	#	 my $start_h = (646 - ( 676 - $start_y)); 
	my $header_font = ""; 
	if ( $bg_color eq  "#CCCCCC" ){ 
		$header_font = "Arial Bold"; 
	} else {
		$header_font = "Arial"; 
	}
	
	(my $end_page, my $pages_spanned, my $table_bot_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $texto,
         x => 50,
         -w => 495,
         start_y => $start_y,
         next_y  => $next_start_y,
         ##-start_h => 400,
         # 676 Es la posicion de Inicio de Todas las Paginas
         # 616 es todo lo que quiero imprimir en cada pagina
		 #         -start_h => $start_h, #616 - ( 676 - $start_y),
		 -start_h => 700 - ( 750 - $start_y),
         next_h  => 500,
         # some optional params
         -padding => 2,
         padding_right => 10,
		 font_size => $font_size, 
		 padding_top => 1, 
		 padding_bottom => 1, 
		 draw_border => 'vline',
        # background_color_odd  => 'lightblue',
        # background_color_even => "#CCCCCC", #cell background color for even rows
         header_props          => { 
             bg_color   => $bg_color, ##CCCCCC",
             font       => $pdf->corefont($header_font , -encoding => "latin1"),
             font_size  => $font_size,
             font_color => "#000000",
             repeat     => 1,
			 draw_border => 'all',
         },
         column_props => [
            {
                #min_w => 150,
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
           [#Row 3
           ],
           [#Row 4
           ],

         ],
    );

	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneOP1Col -> Fin <br>');                         

	return ($end_page, $table_bot_y, $pages_spanned);

}    

sub   pdfPrintZoneRET1Col {
       my $pdftable 	= shift;
       my $pdf      	= shift;
       my $page     	= shift;
       my $texto 	    = shift; 
       my $start_y  	= shift;
       my $next_start_y = shift;  
       my $logo         = shift;  
	   my $id_sucursal 	= shift;
	
	my $font_size = 8; 
	 # Esto es para que si en algun momento la tabla se va a 
	 # crear debajo del area de impresion le demos un inicio 
	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneRET1Col -> Inicio <br>');                         

	# Siempre una pagina nueva
	$start_y = $next_start_y;
    $page    =  $pdf->page();

     # Si se quiere el LOGO descomentar esta seccion
     my $photo = $page->gfx;
     my $photo_file = $pdf->image_gif($logo);
	 
	 if ($id_sucursal eq 1){
		$photo->image( $photo_file, 150 / mm, 260 / mm, 37.5 / mm, 37.5 / mm );
	}elsif ($id_sucursal eq 10){
		$photo->image( $photo_file, 140 / mm, 270 / mm, 50 / mm, 21 / mm );
	 }else{
		$photo->image( $photo_file, 125 / mm, 270 / mm, 50 / mm, 21 / mm );
     }
     # FIN Si se quiere el LOGO descomentar esta seccion

	
	(my $end_page, my $pages_spanned, my $table_bot_y)= $pdftable->table(
         # required params
         $pdf,
         $page,
         $texto,
         x => 50,
         -w => 495,
         start_y => $start_y,
         next_y  => $next_start_y,
		 -start_h => 500,
         next_h  => 500,
         # some optional params
         -padding => 2,
         padding_right => 10,
		 font_size => $font_size, 
		 padding_top => 1, 
		 padding_bottom => 1, 
		 draw_border => 'none',
         column_props => [
            {
                #min_w => 150,
                justify   => "left",
                font      => $pdf->corefont("Courier", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
			},
         ],
         cell_props => [
           [#This is the first(header) row of the table and here wins header_props
           ],
         ],
    );

	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintZoneRET1Col -> Fin <br>');                         

	return ($end_page, $table_bot_y, $pages_spanned);

}    

sub generoTXTOP () {
		my $object  = shift;

	my $directorio = $Std::Config::DirImpresionesOPS;
	my $archivo    = $directorio 	.  "/TXT/LISTADO_OP_GENERADAS.txt" ;
	my $separador  = ";";
	
	open (DF,'>>',$archivo); 

	for (my $linea=1; $linea <= $object->getMaxLine(); $linea++) {
	
		print  DF
			               $object->getProperty('FECHA_EMIS') 
			. $separador . $object->getProperty('N_COMP') 
			. $separador . $object->getProperty('COD_PROVEE') 
			. $separador . "\"" . $object->getProperty('NOMBRE_PROVEE') . "\""
			. $separador . $object->getLineProperty('L_T_COMP',  $linea)
			. $separador . $object->getLineProperty('L_N_COMP',  $linea)
			. $separador . $object->getLineProperty('L_FECHA_EMIS',  $linea)
			. $separador . $object->getLineProperty('L_MON_CTE',  $linea)
			. $separador . sprintf("%.2f",  $object->getLineProperty('L_IMPORTE_TO',  $linea))
			. $separador . sprintf("%.2f",  $object->getLineProperty('L_UNIDADES',  $linea))
			. "\n"
			; 
	}
	
	return $archivo;	
    
}

sub generoPDFOP () {
		my $object  = shift;

	# Inicializo PDF 
	my $pdftable = new PDF::Table;
	my $directorio = $Std::Config::DirImpresionesOPS; 
	if ( $object->getProperty('id_sucursal') eq 2)
	{	
		$directorio = $Std::Config::DirImpresionesOPS_uk;
	}elsif (  $object->getProperty('id_sucursal') eq 7)
	{
		$directorio = $Std::Config::DirImpresionesOPS_nav;
	}elsif (  $object->getProperty('id_sucursal') eq 10)
	{
		$directorio = $Std::Config::DirImpresionesOPS_ush;
	}

	my $sufijo = "";
	my $chequera = $object->getProperty('CHEQUERA');
	if ($chequera eq '90') {
		$sufijo = '_T';
	}
	elsif ($chequera eq '80') {
		$sufijo = '_E';
	}
	
	$Std::Config::debugging_digikol->ShowOnDebug('En generoPDFOP:  ' . $directorio . ' <br>'); 
	my $archivo    = $directorio . "/OP_" . $object->getProperty('N_COMP') . "_"  . $object->getProperty('COD_PROVEE') .  $sufijo . ".pdf";
 	$Std::Config::debugging_digikol->ShowOnDebug('En generoPDFOP:  ' . $archivo . ' <br>');
	my $pdf = new PDF::API2(-file => $archivo);
	my $page = $pdf->page();
	$pdf->mediabox('A4');
	# A4 as defined by PDF::API2 is h=842 w=545 for portrait
	$Std::Config::debugging_digikol->ShowOnDebug('En generoPDFOP: Sigo.... <br>');
	my $logo= $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logo_isa_1020x1020.gif';
	if ( $object->getProperty('id_sucursal') eq 2)
	{
		$logo=  $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logoUK.gif';
	} elsif  ( $object->getProperty('id_sucursal') eq 7)
	{
		$logo= $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logoNAV.gif';
	}	
	elsif  ( $object->getProperty('id_sucursal') eq 10)
	{
		$logo= $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logocruising.gif';
	}
	##my $logo= '//isa-agents/datos/SERVIDOR_APACHE/Isa/public_html/share/grafs/logo.gif';
    $Std::Config::debugging_digikol->ShowOnDebug('LOGO:  ' . $logo . ' <br>');                         


	my $encabezado ; 
	my $curr_page     		= $page;
	my $prev_page     		= $page;
	my $curr_start_y  		= 0;
	my $curr_head_y  		= 0;
	my $curr_page_num 		= 1;
	my $page_spawned 		= 1;
    my $next_page_start_y 	= 750; #$curr_start_y ;
    my $next_page_start_y2 	= 661; #$curr_start_y ;

	my $moneda_desc         = ""; 
	if ($object->getProperty('MON_CTE') eq '0' ) { 
		$moneda_desc         = "DOLARES"; 
	} else {
		$moneda_desc         = "PESOS"; 
	}
	# ==================================================================================
	# ZONA : ENCABEZADO DEL PAGO
	# ==================================================================================

    $Std::Config::debugging_digikol->ShowOnDebug('HORA:  ' . $object->getProperty('HORA') . ' <br>');                         

	my $obj_fecha = Std::Fecha->new($object->getProperty('FECHA_EMIS'), 'DB');
	my $obj_hora  = Std::Hora->new($object->getProperty('HORA'), "%H%M%S");
	
	$$encabezado[0] = ['', '         ORDEN DE PAGO', '', ''];
    $$encabezado[1] = ['N° Orden de Pago:'
	                 , $object->getProperty('N_COMP')
					 , 'Fecha: '
					 , $obj_fecha->getFecha()
					 . ' ' . $obj_hora->getHora('%H:%M')];
	$$encabezado[2] = ['Proveedor:'
	                 , $object->getProperty('COD_PROVEE') 
	                              . " " . substr($object->getProperty('NOMBRE_PROVEE'),0,20)
					 , 'Hoja: '
					 , $curr_page_num];
	$$encabezado[3] = ['C.U.I.T.:', $object->getProperty('CUIT'), 'Moneda: ', $moneda_desc];
	
	## GENERO LLAMADA A TABLA             
	(my $curr_page, my $curr_page_num, my $curr_start_y) =  
	                                    pdfPrintEncabezadoOP($pdftable
										                   , $pdf
														   , $curr_page
														   , $encabezado
														   , $logo
	                                                       , $curr_page_num
														   , $object->getProperty('id_sucursal')
														   );

         
	 $Std::Config::debugging_digikol->ShowOnDebug('Despues pdfPrintEncabezadoOP -> Numero PAGINA ' . $curr_page_num.  '<br>' );
	 $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y:  ' . $curr_start_y . ' <br>');                         
    
	$curr_start_y = 661;
	
	# ==================================================================================
	# ZONA : IMPUTACION DEL PAGO
	# ==================================================================================
	my $bodyImputacion ; 
	my $total_linea_pag = 0; 
	my $linea			= 1;
	my $body_index		= 0;
	$$bodyImputacion [$body_index] = ['Tipo Comp.', 'Nro. Comprobante ', 'Buque','Fecha Emisión','Importe M/O', 'Importe Pesificado' ]; 
	$body_index++; 
	$total_linea_pag++; 
	
	my $monto_total_cbte    	= 0.0; 
	my $monto_total_cbte_ori  	= 0.0; 
	my $importe_linea     		= 0.0;
	my $importe_linea_ori 		= 0.0; 
	my $moneda_origen			= "";
	
	# Comprobantes imputados.
	if ( $object->getProperty('ESTADO') ne 'CTA' )
	{
		
		for (; $linea <= $object->getMaxLine(); $linea++) {
		
		    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - sector:  ' . 
													$object->getLineProperty('L_COD_SECTOR',  $linea) . 
													' <br>');
			### Busco el buque de cada comprobante
			my $queryst ="SELECT ";
			$queryst.=" substring(DESCRIP,0,18) 		as nombre_buque ";
			$queryst.=" FROM  " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaoperaciones ;
			$queryst.=" WHERE COD_CLASIF		= '" . $object->getLineProperty('L_COD_SECTOR',  $linea). "'" ;
            
			$Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - query:  ' .   $queryst .  ' <br>');
			
			my $query			= Std::Query->new($object->{'CONEXION'});
			my $buquereg		= $query->queryrecord($queryst);
			my $buque 			= $buquereg->{'nombre_buque'};
						
			if ( !$buque)
			{
				$buque =  "";
			}	
		
			if ( $object->getLineProperty('L_T_COMP',  $linea)  ne 'PRO' and
			     $object->getLineProperty('L_T_COMP',  $linea)  ne 'PRC')
			{	 
			# $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - Linea:  ' .   $linea
                                                     # . ' Cbtte ' . $object->getLineProperty('L_T_COMP',  $linea)
                                                     # . ' - ' .  $object->getLineProperty('L_N_COMP',  $linea)
                                                     # . ' <br>');
														
				$moneda_origen = $object->getLineProperty('L_MON_CTE',  $linea);
				if ( $moneda_origen eq 1 ) { # 0 Dolares - 1 Pesos	
					# formateo el importe a 2 decimales 
					$importe_linea_ori = sprintf("%.2f",  $object->getLineProperty('L_IMPORTE_TO',  $linea) ); 
					$importe_linea     = sprintf("%.2f",  $object->getLineProperty('L_IMPORTE_TO',  $linea) ); 
				
					if ($object->getLineProperty('L_T_COMP',  $linea)  eq 'N/C' or 
						$object->getLineProperty('L_T_COMP',  $linea)  eq 'NCI' or 
						$object->getLineProperty('L_T_COMP',  $linea)  eq 'O/P'	) {
						$monto_total_cbte_ori -=  $object->getLineProperty('L_IMPORTE_TO',  $linea); 
						$monto_total_cbte     -=  $object->getLineProperty('L_IMPORTE_TO',  $linea); 
					} else { 
						$monto_total_cbte_ori +=  $object->getLineProperty('L_IMPORTE_TO',  $linea); 
						$monto_total_cbte     +=  $object->getLineProperty('L_IMPORTE_TO',  $linea); 
					} 
				} else {
				     # El comprobante está en dolares
					$Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - MONEDA OP:  ' . $object->getProperty('MON_CTE') . ' <br>'); 
				
					# formateo el importe a 2 decimales 
					$importe_linea_ori = sprintf("%.2f",  $object->getLineProperty('L_UNIDADES',  $linea) ); 
					$importe_linea     = sprintf("%.2f",  $object->getLineProperty('L_UNIDADES',  $linea)  
													* $object->getProperty('COTIZACION')); 

					if ( $object->getLineProperty('L_T_COMP',  $linea)  eq 'O/P' 
					   # OP estas en PESOS
					   and $object->getProperty('MON_CTE') eq 1)
					{
						$Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - COTIZA CBTE:  ' . 
																	$object->getLineProperty('L_COTIZACION_CBTE', $linea) . ' <br>'); 
						$importe_linea_ori = sprintf("%.2f",  $object->getLineProperty('L_UNIDADES',  $linea) 
													* $object->getLineProperty('L_COTIZACION_CBTE', $linea)); 
						$importe_linea     = $importe_linea_ori; 
				    }

					if (    $object->getLineProperty('L_T_COMP',  $linea)  eq 'N/C' 
					  or 	$object->getLineProperty('L_T_COMP',  $linea)  eq 'NCI' 
					  or(   $object->getLineProperty('L_T_COMP',  $linea)  eq 'O/P' 
					    and $object->getProperty('MON_CTE') ne 1 ) ) {
						    $monto_total_cbte_ori -=  $object->getLineProperty('L_UNIDADES',    $linea); 
						    $monto_total_cbte     -=   sprintf("%.2f", $object->getLineProperty('L_UNIDADES',  $linea) 
																* $object->getProperty('COTIZACION')); 
					 # debo descontar pesos si la OP que cancela está en pesos. 
					} elsif ( $object->getLineProperty('L_T_COMP',  $linea)  eq 'O/P' 
					      and $object->getProperty('MON_CTE') eq 1 ) {
					        $monto_total_cbte_ori -=  sprintf("%.2f", $object->getLineProperty('L_UNIDADES',    $linea) 
															* $object->getLineProperty('L_COTIZACION_CBTE', $linea)); 
							$monto_total_cbte     -=  sprintf("%.2f", $object->getLineProperty('L_UNIDADES',  $linea) 
															* $object->getLineProperty('L_COTIZACION_CBTE', $linea)); 

					} else { 
						$monto_total_cbte_ori +=  $object->getLineProperty('L_UNIDADES',    $linea); 
						$monto_total_cbte     +=  sprintf("%.2f", $object->getLineProperty('L_UNIDADES',  $linea) 
														   * $object->getProperty('COTIZACION')); 
					} 
				}
				### 03/07/2014
				## Formateo el nro para que tenga separadores de miles
				my $numero = Number::Format->new(	-thousands_sep   => '.',
													-decimal_point   => ',',
													-decimal_fill	 => 1,
													-decimal_digits => 2);
				my $importe_linea_ori_fmt	= $numero->format_number($importe_linea_ori);
				my $importe_linea_fmt	= $numero->format_number($importe_linea);
				
				if ($object->getLineProperty('L_T_COMP',  $linea)  eq 'N/C' or 
					$object->getLineProperty('L_T_COMP',  $linea)  eq 'NCI' or
					$object->getLineProperty('L_T_COMP',  $linea)  eq 'O/P' ) {
					$importe_linea_ori_fmt = "<" . $importe_linea_ori_fmt . ">"; 
					$importe_linea_fmt     = "<" . $importe_linea_fmt . ">"; 
				} 
			
				my $obj_l_fecha_emis = Std::Fecha->new($object->getLineProperty('L_FECHA_EMIS',  $linea), 'DB');
				# calculo la cantidad de espacio para que la cifra llega a la cantidad de espacios especificada

				$$bodyImputacion [$body_index] = [ $object->getLineProperty('L_T_COMP',  $linea) 
										, $object->getLineProperty('L_N_COMP',  $linea)
										, $buque
										, $obj_l_fecha_emis->getFecha()
										##, $importe_linea_ori            ### acá tendría que ir el importe en moneda de origen. 
										##, $importe_linea ];
										, $importe_linea_ori_fmt            ### acá tendría que ir el importe en moneda de origen. 
										, $importe_linea_fmt ];

				# Agrego linea a linea para controlar el salto de pagina.
				# INICIO MMQT 13-AGO-04
				my $header_bg_color = ""; 
				if ( $body_index > 0 ){
					$header_bg_color = "#CCCCCC"; 		
				} else {
					$header_bg_color = "#FFFFFF"; 		
				}

				($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneOP5Col( $pdftable
																			, $pdf
																			, $curr_page
																			, $bodyImputacion
																			, $curr_start_y
																			, $next_page_start_y2 
																			, $header_bg_color # header bg_color  "#FFFFFF" o "#CCCCCC"
																			);
				## Valido si me pase una pagina
				$bodyImputacion = [];
				$body_index     = 0; 
				$total_linea_pag++; 

				if ($curr_start_y <= 60) {
					$total_linea_pag = 0; 
					# Agrego la linea de encabezado
					$$bodyImputacion [$body_index] = [ 'Tipo Comp.'
												, 'Nro. Comprobante '
												, 'Buque'
												, 'Fecha Emisión'
												, 'Importe M/O'
												, 'Importe Pesificado' ]; 
					$total_linea_pag++; 
					$body_index++; 
				}
				if ($prev_page != $curr_page) {
			
					$Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - cambio de página. <br>');                         
				


					$$encabezado[0] = ['', '         ORDEN DE PAGO', '', ''];
					$$encabezado[1] = ['N° Orden de Pago:'
									, $object->getProperty('N_COMP')
									, 'Fecha: '
									, $obj_fecha->getFecha()
									. ' ' . $obj_hora->getHora('%H:%M') ];
					$$encabezado[2] = ['Proveedor:'
									, $object->getProperty('COD_PROVEE') 
											  . " " . $object->getProperty('NOMBRE_PROVEE')
									, 'Hoja: '
									, $curr_page_num];
					$$encabezado[3] = ['C.U.I.T.:', $object->getProperty('CUIT'),  'Moneda: ', $moneda_desc];
							
					## GENERO LLAMADA A TABLA             
					(my $curr_page, $curr_page_num, my $curr_start_y) = 
											pdfPrintEncabezadoOP($pdftable
															, $pdf
															, $curr_page
															, $encabezado
															, $logo
															, $curr_page_num
															, $object->getProperty('id_sucursal')); 
					$Std::Config::debugging_digikol->ShowOnDebug('Despues pdfPrintEncabezadoOP -> Numero PAGINA ' . $curr_page_num.  '<br>' );

					$prev_page   = $curr_page; 

#		} else {
#			$$bodyImputacion [$body_index] = [ ''
#										, ''
#										, ''
#										, '' ]; 
			}
		  } ## Fin del if pro-prc	
		# FIN MMQT 13-AGO-04
		} ## Fin de comprobantes imputados
	} # el if porque la op no tiene comprobantes.
	else{


		    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - sector:  ' . 
													$object->getProperty('COD_CLASIF') . 
													' <br>');
			### Busco el buque de cada comprobante
			my $queryst =" SELECT ";
			$queryst.=" substring(DESCRIP,0,25) 		as nombre_buque ";
			$queryst.=" FROM  " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaoperaciones ;
			$queryst.=" WHERE COD_CLASIF		= '"  . $object->getProperty('COD_CLASIF') . "'" ;
			 $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - query:  ' .   $queryst .  ' <br>');
			
			my $query			= Std::Query->new($object->{'CONEXION'});
			my $buquereg		= $query->queryrecord($queryst);
			my $buque 			= $buquereg->{'nombre_buque'};
						
			if ( !$buque)
			{
				$buque =  "";
			}	

				$$bodyImputacion [$body_index] = [ ''
										, $object->getProperty('COD_CLASIF')
										, $buque
										, ''
										, ''           ### acá tendría que ir el importe en moneda de origen. 
										, '' ];			
	    my $header_bg_color = ""; 
			if ( $body_index > 0 ){
				$header_bg_color = "#CCCCCC"; 		
			} else {
				$header_bg_color = "#FFFFFF"; 		
			}
		($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneOP5Col( $pdftable
																		, $pdf
																		, $curr_page
																		, $bodyImputacion
																		, $curr_start_y
																		, $next_page_start_y2 
																		, $header_bg_color # header bg_color  "#FFFFFF" o "#CCCCCC"
																		);
	}																	
	
	# Lineas en blanco
	$linea = $total_linea_pag; 
	$body_index = 0; 
	#  2014-sep-25    
	# Linea para Observaciones
	#	while ( $body_index <= 34 - $linea)
	while ( $body_index <= 32 - $linea)
	{
		$$bodyImputacion [$body_index] = [ '' 
								, ''
								, ''
								, ''
								, ''
								, ''];
		$body_index ++;

	}

	# ==================================================================================
	# SUB-ZONA : TOTALES DE LA IMPUTACION DEL PAGO
	# ==================================================================================	
	my $cta_importe_origen = "";
	
	if ( $object->getProperty('ESTADO') ne 'CTA' ){
		$$bodyImputacion [$body_index] = [ '' 
								, ''
								, ''
								, 'PAGO A CUENTA:'
								, '0,00'
								, '0,00'];   
	} else{
		if ( $object->getProperty('MON_CTE') eq '0' ) { # 0 es Dolar
			$cta_importe_origen= sprintf("%.2f",   $object->getProperty('UNIDADES') ); 
		} else { 
			$cta_importe_origen= sprintf("%.2f",   $object->getProperty('IMPORTE_TO') ); 
		}
		### 03/07/2014
		## Formateo el nro para que tenga separadores de miles
		my $numero = Number::Format->new(	-thousands_sep   => '.',
											-decimal_point   => ',',
											-decimal_fill	 => 1,
											-decimal_digits => 2);
		my $cta_importe_origen_fmt	= $numero->format_number($cta_importe_origen);
		my $importe_to_fmt	= $numero->format_number($object->getProperty('IMPORTE_TO'));
		$$bodyImputacion [$body_index] = [ '' 
								, ''
								, ''
								, 'PAGO A CUENTA:'
								, $cta_importe_origen_fmt
								, $importe_to_fmt];   
	}
	
	$body_index ++;

		# Agrego linea a linea para controlar el salto de pagina.
		# INICIO MMQT 13-AGO-04
		($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneOP5Col( $pdftable
																	, $pdf
																	, $curr_page
																	, $bodyImputacion
																	, $curr_start_y
																	, $next_page_start_y2 
																	,   "#FFFFFF" 
																	);
		# ========================================================
        # Imprimo encabezado si se pasa de pagina
		# ========================================================
        if ($prev_page != $curr_page) {
        #if ($curr_start_y <= 60) {

		#		my $obj_hora  = Std::Hora->new($object->getProperty('HORA'), "%H:%M");
			$$encabezado[0] = ['', '         ORDEN DE PAGO', '', ''];
			$$encabezado[1] = ['N° Orden de Pago:'
							 , $object->getProperty('N_COMP')
							 , 'Fecha: '
							 ,$obj_fecha->getFecha()  
					          . ' ' . $obj_hora->getHora('%H:%M')];
			$$encabezado[2] = ['Proveedor:'
							 , $object->getProperty('COD_PROVEE') 
										  . " " . $object->getProperty('NOMBRE_PROVEE')
					 , 'Hoja: '
					 , $curr_page_num];
			$$encabezado[3] = ['C.U.I.T.:', $object->getProperty('CUIT'),  'Moneda: ', $moneda_desc];
						
			## GENERO LLAMADA A TABLA             
			(my $curr_page,  $curr_page_num, my $curr_start_y) = 
			                        pdfPrintEncabezadoOP($pdftable
									                   , $pdf
													   , $curr_page
													   , $encabezado
													   , $logo
													   , $curr_page_num
													   , $object->getProperty('id_sucursal')); 
            $prev_page   = $curr_page; 
		}
		# FIN MMQT 13-AGO-04	

	# ==================================================================================
	# SUB-ZONA : redondeo
	# ==================================================================================	
	# Sumo los cheques y las retenciones
	# ==================================================================================	
# SE AGREGA DIFERENCIA COMO IMPUTACION DEL COMPROBANTE
	# my $total_cheques = 0.0; 
	# for ( my $i = 1; $i <= $object->getMaxLineFon(); $i++)
    # {
		# $total_cheques += $object->getLineProperty('LFON_IMPORTE_CHEQUE',  $i)
    # }
	# for ( my $i = 1; $i <= $object->getMaxLineRet(); $i++)
	# { 
		# $total_cheques += $object->getLineProperty('LRET_RETENCIONES',  $i); 
	# }

	# ==================================================================================	
	# Valido si el total de cbtes es distinto al total de cheques en cuyo caso agrego una linea con la diferencia
	# ==================================================================================	
     $bodyImputacion = [];
	 $body_index     = 0; 
	 my $redondeo = sprintf("%.2f", ($object->getProperty('IMPORTE_TO') - $monto_total_cbte)); 
	if ( $moneda_origen eq 0 ) { # 0 Dolares - 1 Pesos	) 

	$Std::Config::debugging_digikol->ShowOnDebug('Redondeo:  ' . $redondeo . ' <br>'); 
		if ( $redondeo < 0.0 || $redondeo > 0.0 ) {
			
			$$bodyImputacion [$body_index] = [ '' 
									, ''
									, ''
									, 'Difer. Menores:'
									, ''
									, $redondeo
									];   
			$body_index ++;

			# Agrego linea a linea para controlar el salto de pagina.
			# INICIO MMQT 13-AGO-04
			($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneOP5Col( $pdftable
																		, $pdf
																		, $curr_page
																		, $bodyImputacion
																		, $curr_start_y
																		, $next_page_start_y2 
																		,   "#FFFFFF" 
																		);
			# ========================================================
			# Imprimo encabezado si se pasa de pagina
			# ========================================================
		   if ($prev_page != $curr_page) {
#				my $obj_hora  = Std::Hora->new($object->getProperty('HORA'), "%H:%M");
				$$encabezado[0] = ['', '         ORDEN DE PAGO', '', ''];
				$$encabezado[1] = ['N° Orden de Pago:'
								 , $object->getProperty('N_COMP')
								 , 'Fecha: '
								 , $obj_fecha->getFecha() 
								  . ' ' . $obj_hora->getHora('%H:%M')];
				$$encabezado[2] = ['Proveedor:'
								 , $object->getProperty('COD_PROVEE') 
											  . " " . $object->getProperty('NOMBRE_PROVEE')
						 , 'Hoja: '
						 , $curr_page_num];
				$$encabezado[3] = ['C.U.I.T.:', $object->getProperty('CUIT'),  'Moneda: ', $moneda_desc];
							
				## GENERO LLAMADA A TABLA             
				(my $curr_page,  $curr_page_num, my $curr_start_y) = 
										pdfPrintEncabezadoOP($pdftable
														   , $pdf
														   , $curr_page
														   , $encabezado
														   , $logo
														   , $curr_page_num
														   , $object->getProperty('id_sucursal'));
			   $prev_page   = $curr_page; 
			}
		# FIN MMQT 13-AGO-04	
		}
# FIN REDONDEO
	}
	# ==================================================================================
	# SUB-ZONA : TOTAL
	# ==================================================================================	
    $bodyImputacion = [];
	$body_index     = 0; 
		
								
	# formateo el importe a 2 decimales 
	$monto_total_cbte     = sprintf("%.2f",  $monto_total_cbte ); 
	$monto_total_cbte_ori = sprintf("%.2f",  $monto_total_cbte_ori ); 

	### 03/07/2014
	## Formateo el nro para que tenga separadores de miles
	my $numero = Number::Format->new(	-thousands_sep   => '.',
										-decimal_point   => ',',
										-decimal_fill	 => 1,
										-decimal_digits => 2);
	my $cta_importe_origen_fmt	= $numero->format_number($monto_total_cbte_ori);
	my $total_gral_fmt			= $numero->format_number(sprintf("%.2f", $monto_total_cbte + $redondeo));
	$$bodyImputacion [$body_index] = [ '' 
							, ''
							, ''
							#, 'TOTAL ' . $monedaImputacion
							, 'TOTALES'
							##, $monto_total_cbte_ori
							##, sprintf("%.2f", $monto_total_cbte + $redondeo)]; 
							, $cta_importe_origen_fmt
							, $total_gral_fmt]; 							
#							, sprintf("%.2f", $monto_total_cbte)];   

    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y2:  ' . $curr_start_y . ' <br>');                         

		# Agrego linea a linea para controlar el salto de pagina.
		# INICIO MMQT 13-AGO-04
		($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneOP5Col( $pdftable
																	, $pdf
																	, $curr_page
																	, $bodyImputacion
																	, $curr_start_y
																	, $next_page_start_y2 
																	, "#FFFFFF" 
																	);
        ## Valido si me pase una pagina
        $bodyImputacion = [];
		$body_index       = 0; 
		$total_linea_pag++; 

        if ($prev_page != $curr_page) {
#			my $obj_hora  = Std::Hora->new($object->getProperty('HORA'), "%H:%M");
			$$encabezado[0] = ['', '         ORDEN DE PAGO', '', ''];
			$$encabezado[1] = ['N° Orden de Pago:'
							 , $object->getProperty('N_COMP')
							 , 'Fecha: '
							 , $obj_fecha->getFecha() 
					          . ' ' . $obj_hora->getHora('%H:%M')];
			$$encabezado[2] = ['Proveedor:'
							 , $object->getProperty('COD_PROVEE') 
										  . " " . $object->getProperty('NOMBRE_PROVEE')
					 , 'Hoja: '
					 , $curr_page_num];
			$$encabezado[3] = ['C.U.I.T.:', $object->getProperty('CUIT'),  'Moneda: ', $moneda_desc];
					
			## GENERO LLAMADA A TABLA             
			(my $curr_page,  $curr_page_num, my $curr_start_y) = 
			                        pdfPrintEncabezadoOP($pdftable
									                   , $pdf
													   , $curr_page
													   , $encabezado
													   , $logo
													   , $curr_page_num
													   , $object->getProperty('id_sucursal'));
            $prev_page   = $curr_page; 
 
		}
		# FIN MMQT 13-AGO-04	
													
    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y3:  ' . $curr_start_y . ' <br>');                         

	$curr_start_y = $curr_start_y - 5; 
	
	# ==================================================================================
	# ZONA : DELLATE DE LOS COMPROBANTES PAGO 
	# ==================================================================================
	my $bodyDetallePago ; 
    $bodyDetallePago = [];
	$linea = 0; 
	$$bodyDetallePago [$linea] = ['IMPUTACION', 'IMPORTE' ]; 
	$linea ++;
   
	my $flag = 0;
	my $montoGanancias = 0.0;
	# Agrega las lineas de retenciones IGUAL a Ganancias , si existe sino va una linea vacia
	for ( my $i = 1; $i <= $object->getMaxLineRet(); $i++) {
		if (  $object->getLineProperty('LRET_TIPO_RETEN',  $i) eq 'G'
		   && $object->getLineProperty('LRET_RETENCIONES',  $i)  ne '0.00' ) {
			# formateo el importe a 2 decimales 
			$montoGanancias = sprintf("%.2f",   $object->getLineProperty('LRET_RETENCIONES',  $i) ); 
			$flag  = 1;            
		}              
	}
	if ( !$flag) {
		$montoGanancias = '0.00';   
	}
	### 03/07/2014
	## Formateo el nro para que tenga separadores de miles
	my $numero = Number::Format->new(	-thousands_sep   => '.',
										-decimal_point   => ',',
										-decimal_fill	 => 1,
										-decimal_digits => 2);
	my $montoGanancias_fmt	= $numero->format_number($montoGanancias);
	##$$bodyDetallePago [$linea] = ['             RETENCION DE GANANCIAS', $montoGanancias ]; 
	$$bodyDetallePago [$linea] = ['             RETENCION DE GANANCIAS', $montoGanancias_fmt ]; 
	$linea ++;

	# Agrega las lineas de retenciones DISTINTAS a Ganancias
	for ( my $i = 1; $i <= $object->getMaxLineRet(); $i++)
	{
		if ( $object->getLineProperty('LRET_TIPO_RETEN',  $i) ne 'G'
		   && $object->getLineProperty('LRET_RETENCIONES',  $i) ne '0.00' ) {
			# formateo el importe a 2 decimales 
			my $importe = sprintf("%.2f",   $object->getLineProperty('LRET_RETENCIONES',  $i) ); 

			### 03/07/2014
			## Formateo el nro para que tenga separadores de miles
			my $numero = Number::Format->new(	-thousands_sep   => '.',
												-decimal_point   => ',',
												-decimal_fill	 => 1,
												-decimal_digits => 2);
			my $importe_fmt	= $numero->format_number($importe);
			$$bodyDetallePago [$linea] = [sprintf("%.0f",   $object->getLineProperty('LRET_COD_CUENTA',   $i))
			                           . '     ' . $object->getLineProperty('LRET_DESC_CUENTA',  $i) , $importe_fmt ]; 
			$linea ++;
		}              
	}
 
	# Agrega las lineas de Cheques acumuladas por cuentas
#MMQ 27-feb-2014
#	my $diferencia = 0.0; 
	for ( my $i = 1; $i <= $object->getMaxLineImputaCuenta(); $i++) {  
		my $importe = 0.0;
		if ($object->getLineProperty('LIC_MONEDA', $i) eq '1') {  # 1 = Dolares
			$importe = sprintf("%.2f",   $object->getLineProperty('LIC_UNIDADES', $i)  ); 
		} else {
			$importe = sprintf("%.2f",   $object->getLineProperty('LIC_IMPORTE', $i)  ); 
		}

#MMQ 27-feb-2014
#		if ( $object->getLineProperty('LIC_TIPO_IMPUTACION',  $i) eq		'DIFERENCIA' ) {
#			$diferencia = $importe; 
#		}
	
		if ( $object->getLineProperty('LIC_TIPO_IMPUTACION',  $i) ne 'RETENCION' ) {
			# formateo el importe a 2 decimales 
			
			### 03/07/2014
			## Formateo el nro para que tenga separadores de miles
			my $numero = Number::Format->new(	-thousands_sep   => '.',
												-decimal_point   => ',',
												-decimal_fill	 => 1,
												-decimal_digits => 2);
			my $importe_fmt	= $numero->format_number($importe);
			$$bodyDetallePago [$linea] = [sprintf("%.0f",   $object->getLineProperty('LIC_COD_CUENTA', $i) )
			                           . '     ' . $object->getLineProperty('LIC_DESC_CUENTA', $i)  , $importe_fmt ]; 
			$linea ++;
		}
	}
   
	while ( $linea <=6 ) {
   
		$$bodyDetallePago [$linea] = ['', '']; 
		$linea ++;
	}  

	# formateo el importe a 2 decimales 
	my $importe_tot = 0.0;
	if ( $object->getLineProperty('LIC_MONEDA', 1) eq '1') { # 1 es Dolar
		$importe_tot= sprintf("%.2f",   $object->getProperty('UNIDADES') ); 
	} else { 
		$importe_tot= sprintf("%.2f",   $object->getProperty('IMPORTE_TO') ); 
	}
	### 03/07/2014
	## Formateo el nro para que tenga separadores de miles
	my $numero = Number::Format->new(	-thousands_sep   => '.',
										-decimal_point   => ',',
										-decimal_fill	 => 1,
										-decimal_digits => 2);
	my $importe_tot_fmt	= $numero->format_number($importe_tot);	
	$$bodyDetallePago [$linea] = ['TOTALES      :', $importe_tot_fmt]; 
	$linea ++;

    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y4:  ' . $curr_start_y . ' <br>');                         

	# =========================================================================
	# INICIO MMQT 13-AGO-04	
	# VALIDO SI EL GRUPO ENTRA EN LA PAGINA CORRIENTE
	# =========================================================================
	if ( $curr_start_y <= 180 ) {
		$curr_start_y 	= $next_page_start_y2;
		$curr_page   	=  $pdf->page();
#my $obj_hora  = Std::Hora->new($object->getProperty('HORA'), "%H:%M");
			$$encabezado[0] = ['', '         ORDEN DE PAGO', '', ''];
			$$encabezado[1] = ['N° Orden de Pago:'
							 , $object->getProperty('N_COMP')
							 , 'Fecha: '
							 , $obj_fecha->getFecha() 
					          . ' ' . $obj_hora->getHora('%H:%M')];
			$$encabezado[2] = ['Proveedor:'
							 , $object->getProperty('COD_PROVEE') 
										  . " " . $object->getProperty('NOMBRE_PROVEE')
					 , 'Hoja: '
					 , $curr_page_num];
			$$encabezado[3] = ['C.U.I.T.:', $object->getProperty('CUIT'),  'Moneda: ', $moneda_desc];
							
		## GENERO LLAMADA A TABLA             
		(my $curr_page,  $curr_page_num, my $curr_start_y) = 
			                        pdfPrintEncabezadoOP($pdftable
									                   , $pdf
													   , $curr_page
													   , $encabezado
													   , $logo
													   , $curr_page_num
													   , $object->getProperty('id_sucursal'));		  
		$prev_page 		= $curr_page; 
    }
	# =========================================================================
	# FIN MMQT 13-AGO-04
	# =========================================================================

	($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneOP2Col($pdftable
													 , $pdf
													 , $curr_page
													 , $bodyDetallePago
	                                                 , $curr_start_y
													 , $next_page_start_y2
													 , "#CCCCCC");

    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y5:  ' . $curr_start_y . ' <br>');                         

	$curr_start_y = $curr_start_y - 5; 
	
	
	
    ## Sección detalle Cheques
    my $bodyCheque ; 
    $bodyCheque = [];
	$linea = 0;
	$$bodyCheque [$linea] = ['Banco'
	                           , 'Chequera/Nro.Cheque'
							   , 'Fecha'
							   , 'Importe'
							   ]; 
	$linea ++;
    
    # Lista de Cheques
    # Comprobantes imputados.
    for ( my $i = 1; $i <= $object->getMaxLineFon(); $i++)
    {
	$Std::Config::debugging_digikol->ShowOnDebug(' LFON moneda: '  . $object->getLineProperty('LFON_MONEDA',  $i)
											  . '  unidades: '   . $object->getLineProperty('LFON_UNIDADES_CHEQUE',  $i)
											  . '  importe: '   . $object->getLineProperty('LFON_IMPORTE_PESOS_CHEQUE',  $i)
											  . '<br>');

		my $importe_cheque = 0.0; 
		if ($object->getLineProperty('LFON_MONEDA',  $i) eq "1") { 
			$importe_cheque = $object->getLineProperty('LFON_UNIDADES_CHEQUE',  $i)
		} else {
			$importe_cheque = $object->getLineProperty('LFON_IMPORTE_PESOS_CHEQUE',  $i)
		}
		
		### 03/07/2014
		## Formateo el nro para que tenga separadores de miles
		my $numero = Number::Format->new(	-thousands_sep   => '.',
										-decimal_point   => ',',
										-decimal_fill	 => 1,
										-decimal_digits => 2);
		my $importe_cheque_fmt	= $numero->format_number($importe_cheque);	
		
		$$bodyCheque [$linea] = [$object->getLineProperty('LFON_DESC_BANCO',  $i)
	                           , $object->getLineProperty('LFON_CHEQUERA',  $i) . "-" . $object->getLineProperty('LFON_NRO_CHEQUE',  $i) 
							   , $object->getLineProperty('LFON_FECHA_CHEQUE',  $i) 
							   , $importe_cheque_fmt
							   ]; 
		$linea ++;
    }
    
    while ( $linea <=5 ) {
		$$bodyCheque [$linea] = ['', '', '' , '']; 
		$linea ++;
    }

	# =========================================================================
	# INICIO MMQT 13-AGO-04	
	# VALIDO SI EL GRUPO ENTRA EN LA PAGINA CORRIENTE
	# =========================================================================
	if ( $curr_start_y <= 70 ) {
		$curr_start_y 	= $next_page_start_y2;
		$curr_page   	=  $pdf->page();
#			my $obj_hora  = Std::Hora->new($object->getProperty('HORA'), "%H:%M");
			$$encabezado[0] = ['', '         ORDEN DE PAGO', '', ''];
			$$encabezado[1] = ['N° Orden de Pago:'
							 , $object->getProperty('N_COMP')
							 , 'Fecha: '
							 , $obj_fecha->getFecha() 
					          . ' ' . $obj_hora->getHora('%H:%M') ];
			$$encabezado[2] = ['Proveedor:'
							 , $object->getProperty('COD_PROVEE') 
										  . " " . $object->getProperty('NOMBRE_PROVEE')
					 , 'Hoja: '
					 , $curr_page_num];
			$$encabezado[3] = ['C.U.I.T.:', $object->getProperty('CUIT'),  'Moneda: ', $moneda_desc];
							
		## GENERO LLAMADA A TABLA             
		(my $curr_page,  $curr_page_num, my $curr_start_y) = 
			                        pdfPrintEncabezadoOP($pdftable
									                   , $pdf
													   , $curr_page
													   , $encabezado
													   , $logo
													   , $curr_page_num
													   , $object->getProperty('id_sucursal'));		  
		$prev_page 		= $curr_page; 
    }
	# =========================================================================
	# FIN MMQT 13-AGO-04
	# =========================================================================

	## Add Tabla Imputacion
    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y5.1:  ' . $curr_start_y . ' <br>');                         
	($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneOP4Col($pdftable
	                                               , $pdf
												   , $curr_page
												   , $bodyCheque
												   , $curr_start_y
												   , $next_page_start_y2
												   ,  "#CCCCCC" 
												   );


    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y5.2:  ' . $curr_start_y . ' <br>');                         
	$curr_start_y = $curr_start_y - 3; 

	# Inicio 2014-sep-25
	# Linea de observaciones
    $linea = 0; 
	my $bodyObs ; 	
	# $$bodyObs [$linea++] = ['Texto Primera Linea en la segunda hay 80 1234567890123456789012345678901234567890' 
	                      # . ' 1234567890123456789012345678901234567890123456789012345678901234567890123456789012345678901234567890123456789012345678901234567890123456789012345678901234567890'];
	my $observaciones;		
		
	if ($object->getProperty('OBSERVACIONES')){
		$observaciones = $object->getProperty('OBSERVACIONES');
	}else{
		$observaciones = ' 
		 
		  ';
	}
	
	
	$$bodyObs [$linea++] = ['Observaciones :   ' . $observaciones];
	                      
	
	($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneOP1Col($pdftable
														 , $pdf
														 , $curr_page
														 , $bodyObs
														 , $curr_start_y
														 , $next_page_start_y2
														 , "#FFFFFF");

	$Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y5:  ' . $curr_start_y . ' <br>');
	$curr_start_y = $curr_start_y - 3; 
## Fin 2014-sep-25
##	
##	# Imprimo PRC y PROs
##	# Si no es null se imprime.
##	if ( $object->getProperty('LIST_PRO_PRC') ) {
##
##	    $linea = 0; 
##		my $bodyProPrc ; 
##		$$bodyProPrc [$linea] = [$object->getProperty('LIST_PRO_PRC')];
##		($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneOP1Col($pdftable
##														 , $pdf
##														 , $curr_page
##														 , $bodyProPrc
##														 , $curr_start_y
##														 , $next_page_start_y2
##														 , "#FFFFFF");
##
##		$Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y5:  ' . $curr_start_y . ' <br>');                         
##
##		$curr_start_y = $curr_start_y - 3; 
##	
##	}
	
	## Sección detalle Cotizacion
    my $bodyCotizacion ; 
	$linea = 0;
	### 03/07/2014
	## Formateo el nro para que tenga separadores de miles
	my $numero = Number::Format->new(	-thousands_sep   => '.',
									-decimal_point   => ','	,
									-decimal_fill	 => 1,
									-decimal_digits => 3);
	my $cotizacion_fmt	= $numero->format_number($object->getProperty('COTIZACION'));
	$$bodyCotizacion [$linea] = ['COTIZACION'
	                           , $cotizacion_fmt
							   ]; 
	$linea ++;
	## Add Tabla Imputacion
    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y6:  ' . $curr_start_y . ' <br>');                         

	# =========================================================================
	# INICIO MMQT 13-AGO-04	
	# VALIDO SI EL GRUPO ENTRA EN LA PAGINA CORRIENTE
	# =========================================================================
	if ( $curr_start_y <= 60 ) {
		$curr_start_y 	= $next_page_start_y2;
		$curr_page   	=  $pdf->page();
#			my $obj_hora  = Std::Hora->new($object->getProperty('HORA'), "%H:%M");
			$$encabezado[0] = ['', '         ORDEN DE PAGO', '', ''];
			$$encabezado[1] = ['N° Orden de Pago:'
							 , $object->getProperty('N_COMP')
							 , 'Fecha: '
							 , $obj_fecha->getFecha() 
					          . ' ' . $obj_hora->getHora('%H:%M') ];
			$$encabezado[2] = ['Proveedor:'
							 , $object->getProperty('COD_PROVEE') 
										  . " " . $object->getProperty('NOMBRE_PROVEE')
					 , 'Hoja: '
					 , $curr_page_num];
			$$encabezado[3] = ['C.U.I.T.:', $object->getProperty('CUIT'), 'Moneda: ', $moneda_desc];
							
		## GENERO LLAMADA A TABLA             
		(my $curr_page,  $curr_page_num, my $curr_start_y) = 
			                        pdfPrintEncabezadoOP($pdftable
									                   , $pdf
													   , $curr_page
													   , $encabezado
													   , $logo
													   , $curr_page_num
													   , $object->getProperty('id_sucursal'));		  
		$prev_page 		= $curr_page; 
    }
	# =========================================================================
	# FIN MMQT 13-AGO-04	
	# =========================================================================
	
	($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneOP2Col($pdftable, $pdf, $curr_page, $bodyCotizacion
	                                               , $curr_start_y, $next_page_start_y2
												   , "#FFFFFF");

    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y7:  ' . $curr_start_y . ' <br>');                         

	$curr_start_y = $curr_start_y - 10; 
	

	## Sección detalle Cotizacion
    my $bodyFirmas ; 
	$linea = 0;
	$$bodyFirmas [$linea] = [' '
	                           ,' '
	                           ,' '
							   ]; 
	$linea ++;
	my $confecciono = "CONFECCIONO ";
	my $firma		= "FIRMA(";
	if ( $object->getProperty('id_sucursal') eq 10)
	{	
		$firma .= 'PTSOLIS';
	} else {	
		$firma .= 'PC/MS/JE/GCH';
	}	
		
	if ( $object->getProperty('id_sucursal') eq 2 )
	{
		$confecciono .= "(HB/RD/RDC)";
	
	}
	$$bodyFirmas [$linea] = ['     ' . $confecciono
	                           ,'     APROBACION (NS)'
	                          ,'   ' . $firma . ')'
							   ]; 
	$linea ++;

	# =========================================================================
	# INICIO MMQT 13-AGO-04	
	# VALIDO SI EL GRUPO ENTRA EN LA PAGINA CORRIENTE
	# =========================================================================
	if ( $curr_start_y <= 60 ) {
		$curr_start_y 	= $next_page_start_y2;
		$curr_page   	=  $pdf->page();
#		    my $obj_hora  = Std::Hora->new($object->getProperty('HORA'), "%H:%M");
			$$encabezado[0] = ['', '         ORDEN DE PAGO', '', ''];
			$$encabezado[1] = ['N° Orden de Pago:'
							 , $object->getProperty('N_COMP')
							 , 'Fecha: '
							 , $obj_fecha->getFecha() 
					          . ' ' . $obj_hora->getHora('%H:%M') ];
			$$encabezado[2] = ['Proveedor:'
							 , $object->getProperty('COD_PROVEE') 
										  . " " . $object->getProperty('NOMBRE_PROVEE')
					 , 'Hoja: '
					 , $curr_page_num];
			$$encabezado[3] = ['C.U.I.T.:', $object->getProperty('CUIT'), 'Moneda: ', $moneda_desc];
							
		## GENERO LLAMADA A TABLA             
		(my $curr_page,  $curr_page_num, my $curr_start_y) = 
			                        pdfPrintEncabezadoOP($pdftable
									                   , $pdf
													   , $curr_page
													   , $encabezado
													   , $logo
													   , $curr_page_num
													   , $object->getProperty('id_sucursal'));	  
		$prev_page 		= $curr_page; 
    }
	# =========================================================================
	# FIN MMQT 13-AGO-04	
	# =========================================================================
		
    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y8:  ' . $curr_start_y . ' <br>');                         
	($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneOP3Col(
															  $pdftable
															, $pdf
															, $curr_page
															, $bodyFirmas
															, $curr_start_y
															, $next_page_start_y2);

    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y9:  ' . $curr_start_y . ' <br>');                         

	
	# ==================================================================#
	#                            UNA PAGINA POR CADA RETENCION                                     # 
	# ==================================================================#

	my $montoRetencion   = 0.00;
	my $baseImponible    = 0.00;
	my $baseImponibleNIB = sprintf("%.2f",    $object->getProperty('TOTAL_IMPONIBLE_PESOS') ); 
	my $baseImponibleIB  = sprintf("%.2f",    $object->getProperty('TOTAL_IMPONIBLE_PESOS_IB') ); 
	my $bodyDetalleRet  = [];
	my $v_razon_social	 = 'INDEPENDENT SHIP AGENTS SA';
	my $v_direccion		 = 'AV. DEL LIBERTADOR 602 - piso 9';
	my $v_cuit			 = '30-70813875-0';
	my $v_responsable	 = 'NICOLAS SILVA';
	my $v_cargo			 = ' JEFE ADMINISTRACION'; 
	my $v_provincia		 = 'CAPITAL FEDERAL';												  
	
	if ( $object->getProperty('id_sucursal') eq 7 )
	{
		$v_razon_social	 = 'TSOLIS SHIPPING AND SERVICES INTERNATIONAL S.A.S.';
		$v_cuit			 = '30-71592532-6';
		$v_responsable	 = 'PABLO TSOLIS';
		$v_cargo		 = 'PRESIDENTE'; 
		$v_direccion	 = 'AV. DEL LIBERTADOR 602 - piso 12';
	}

	
	if ( $object->getProperty('id_sucursal') eq 10 )
	{
		$v_razon_social	 = 'CRUISING USHUAIA SA';
		$v_direccion	 = 'GOBERNADOR GODOY 36 - piso 3 Depto 14 (9410) USHUAIA';
		$v_cuit			 = '33-71857768-9';
		$v_responsable	 = ' ';
		$v_cargo		 = 'ADMINISTRACION'; 
		$v_provincia	 = 'TIERRA DEL FUEGO';
	
	}

	# Agrega las lineas de retenciones IGUAL a Ganancias , si existe sino va una linea vacia
	# Se imprimen dos copias 
	
	for ( my $i = 1; $i <= $object->getMaxLineRet(); $i++) 
	{
			
			if (  $object->getLineProperty('LRET_RETENCIONES',  $i)  ne '0.00' and  $object->getLineProperty('LRET_COD_RETEN',  $i)  ne 'X') {
				$linea = 0;
					
				# formateo el importe a 2 decimales 
				$montoRetencion = sprintf("%.2f",   $object->getLineProperty('LRET_RETENCIONES',  $i) ); 
				if ( $object->getLineProperty('LRET_TIPO_RETEN',  $i) eq 'B' ) {
					$baseImponible = $baseImponibleIB; 
				} else {
					$baseImponible = $baseImponibleNIB; 
				}
				
				### 03/07/2014
				## Formateo el nro para que tenga separadores de miles
				my $numero = Number::Format->new(	-thousands_sep   => '.',
										-decimal_point   => ',',
										-decimal_fill	 => 1,
										-decimal_digits => 2);
				my $baseImponible_fmt	= $numero->format_number($baseImponible);	
				my $retenido_fmt		= $numero->format_number($object->getLineProperty('LRET_RETENCIONES',  $i));
				
#				my $obj_hora  = Std::Hora->new($object->getProperty('HORA'), "%H:%M");
				
				$$bodyDetalleRet [$linea++] = [ $v_razon_social ]; 		
				$$bodyDetalleRet [$linea++] = [ $v_direccion ];
				$$bodyDetalleRet [$linea++] = [ $v_provincia];
				$$bodyDetalleRet [$linea++] = [ '' ]; 		
				$$bodyDetalleRet [$linea++] = [ 'C.U.I.T.: ' . $v_cuit ]; 			
				$$bodyDetalleRet [$linea++] = [ 'Ingresos Brutos: CM 901-062612-3']; 		
				$$bodyDetalleRet [$linea++] = [ 'Nro. de Agente :' ]; 		
				$$bodyDetalleRet [$linea++] = [ '' ]; 		
				$$bodyDetalleRet [$linea++] = [ 'Comprobante de Retencion      ' .  
												$object->getLineProperty('LRET_DESC_RETENCION',  $i)]; 		
				$$bodyDetalleRet [$linea++] = [ '' ]; 		
				$$bodyDetalleRet [$linea++] = [ '' ]; 		
				$$bodyDetalleRet [$linea++] = [ '.                       Nro. Certificado: ' .
												sprintf( "%04s", $object->getLineProperty('LRET_N_SUCURSAL',  $i)) . '-' . 
												# $object->getLineProperty('LRET_YEAR',  $i) . 
												# '-'      . 
												sprintf( "%08s", $object->getLineProperty('LRET_N_CERTIFIC',  $i))
												]; 		
				$$bodyDetalleRet [$linea++] = [ '.                       O/P             : ' .
												$object->getProperty('N_COMP')]; 		
				$$bodyDetalleRet [$linea++] = [ '.                       Fecha           : ' .
												$obj_fecha->getFecha()  
					                             . ' ' . $obj_hora->getHora('%H:%M')]; 		
				$$bodyDetalleRet [$linea++] = [ '' ]; 		
				$$bodyDetalleRet [$linea++] = [ 'Apellido y Nombre o' ]; 		
				$$bodyDetalleRet [$linea++] = [ 'Razon Social      :' . 
												$object->getProperty('NOMBRE_PROVEE')];
				$$bodyDetalleRet [$linea++] = [ 'Domicilio         :' .
												$object->getProperty('PROVEE_DOMICILIO')]; 		
				$$bodyDetalleRet [$linea++] = [ '.                 :' .
												$object->getProperty('PROVEE_C_POSTAL') . ' - ' . 
												$object->getProperty('PROVEE_LOCALIDAD')]; 		
				$$bodyDetalleRet [$linea++] = [ 'Nro. de C.U.I.T.          :' .
												$object->getProperty('CUIT')]; 		

				if ($object->getLineProperty('LRET_TIPO_RETEN',  $i) eq 'B') {
					$$bodyDetalleRet [$linea++] = [ 'Nro. de Ingresos Brutos:'.
												$object->getProperty('PROVEE_N_ING_BRUT') ];
				}
				if ($object->getLineProperty('LRET_TIPO_RETEN',  $i) eq 'G') {
					$$bodyDetalleRet [$linea++] = [ 'Concepto del Pago :'  .
												$object->getLineProperty('LRET_CONCEPTO',  $i)];
					$$bodyDetalleRet [$linea++] = [ 'Código del Regimen:'  .
												$object->getLineProperty('LRET_COD_REGIMEN',  $i)];
				}

				$$bodyDetalleRet [$linea++] = [ 'Importe pagado sujeto a retencion :' . 
												$baseImponible_fmt]; 		
				$$bodyDetalleRet [$linea++] = [ 'Importe retenido                  :' .
												##$object->getLineProperty('LRET_RETENCIONES',  $i) ];
												$retenido_fmt ];												

				if ($object->getLineProperty('LRET_TIPO_RETEN',  $i) eq 'B') {
					$$bodyDetalleRet [$linea++] = [ 'Observaciones:'  .
													 $object->getLineProperty('LRET_OBSERVACION',  $i)
												   ];
				}
				$$bodyDetalleRet [$linea++] = [ '' ]; 		
				$$bodyDetalleRet [$linea++] = [ $v_provincia . ', ' .  
												 $obj_fecha->getFecha()  ]; 
				$$bodyDetalleRet [$linea++] = [ 'Por ' . $v_razon_social ];
				$$bodyDetalleRet [$linea++] = [ '' ]; 		
				$$bodyDetalleRet [$linea++] = [ '.                     ..............................' ]; 		
				$$bodyDetalleRet [$linea++] = [ '.                    ' . $v_responsable ]; 		
				$$bodyDetalleRet [$linea++] = [ '.                    ' . $v_cargo ]; 		
				$$bodyDetalleRet [$linea++] = [ '' ]; 		
				$$bodyDetalleRet [$linea++] = [ 'Declaro que los datos consignados en este Formulario son correctos '
				                              . 'y completos sin omitir ni falsear dato alguno que deba contener, '
											  . 'siendo fiel expresión de la verdad.' ];

				(my $curr_page, my $curr_start_y, my $curr_page_num) = pdfPrintZoneRET1Col(
																   $pdftable
																 , $pdf
																 , $curr_page
																 , $bodyDetalleRet
																 , $curr_start_y
																 , $next_page_start_y
																 , $logo
																 , $object->getProperty('id_sucursal'));

				$Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y5:  ' . $curr_start_y . ' <br>');                         
			
			} 
		}
	
	
    $Std::Config::debugging_digikol->ShowOnDebug('Grabo PDF: ' . $archivo .  ' <br>');
	$pdf->saveas();

	return $archivo;	
    
} # generoPDFOP

sub graboFormaPago(){
  my $object  = shift;

  my $query       = Std::Query->new( $object->{'CONEXION'} );
  my $result    = "";
  my $txtconsulta = "";
  
  for ( my $i = 1; $i <= $object->getMaxLineFon(); $i++) 
  {

	  if (	$object->getLineProperty('LFON_NRO_CHEQUE', $i) ne ""  and 
			($object->getLineProperty('LFON_COD_CUENTA', $i) eq "" or 
			 $object->getLineProperty('LFON_CHEQUERA'  , $i) eq "" )   ) {
          return   'La chequera o el Numero de Cuenta no puede estar vacios '
		         . ' si se selecciono un numero de cheque. '
				 . 'Vuelva a seleccionar los datos.';
	  }

	  ## Inserto solo si son cuentas de banco.
    
    if ( $object->getLineProperty('LFON_TIPO_CUENTA',  $i) eq 'B')
    {
		  #=======================================
		  # Valido Numero de Cheque Disponible
		  #=======================================
		  $Std::Config::debugging_digikol->ShowOnDebug('Sigo....Valido el Nro de Cheque ....' . $object->getLineProperty('LFON_NRO_CHEQUE', $i). '<br>');

		  # SBA13
		  $txtconsulta   = " SELECT  PROXIMO_NR "; 
		  $txtconsulta  .= " FROM  " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablates_chequeras; 
		  $txtconsulta  .= " WHERE COD_CUENTA = '" . $object->getLineProperty('LFON_COD_CUENTA', $i) . "' ";
		  $txtconsulta  .= " AND   N_CHEQUERA = '" . $object->getLineProperty('LFON_CHEQUERA', $i)   . "' ";

		  $Std::Config::debugging_digikol->ShowOnDebug('Sigo....Obtengo Proximo Numero ....' . $txtconsulta . '<br>');
		  my $queryrec = Std::Query->new($object->{'CONEXION'});
		  my $tes_rec  = $queryrec->queryrecord($txtconsulta);

		  if ( $tes_rec->{'PROXIMO_NR'} != $object->getLineProperty('LFON_NRO_CHEQUE', $i)) {
			  return  'El numero '
					 . $object->getLineProperty('LFON_NRO_CHEQUE', $i)
					 . ' no es el último numero utilizado para la chequera'
					 . ' Refresque la página y seleccione la cuenta nuevamente.';
		  }

		   #=======================================
		   # Valido que el nro. no esté siendo usado por TANGO ( SBA90)
		   #=======================================
			$txtconsulta   = " SELECT  1 as existe "; 
			$txtconsulta  .= " FROM    " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablates_loqueos ; 
			$txtconsulta  .= " WHERE R15_N_CHEQ = '" . $object->getLineProperty('LFON_NRO_CHEQUE', $i) . "' ";
			$txtconsulta  .= " AND   R15_N_CHRA = '" . $object->getLineProperty('LFON_CHEQUERA', $i)  . "' ";
			  
			$Std::Config::debugging_digikol->ShowOnDebug('Sigo..ValidoDatosCheque. Loqueo : ' . $txtconsulta . ' <br>');
			my $lock_rec  = $queryrec->queryrecord($txtconsulta);

			$Std::Config::debugging_digikol->ShowOnDebug('Sigo....Valido datos <br>' 
						. '    ---> Está loqueado: ' . $lock_rec->{'existe'} );
						
			if ( $lock_rec->{'existe'} ) {
				 return    'El cheque ' . $object->getLineProperty('LFON_CHEQUERA', $i) . '-' 
							. $object->getLineProperty('LFON_NRO_CHEQUE', $i) . ' está siendo usado. <br>'
					        . 'Espere y vuelva a seleccionar los datos.<br>';
			}  
		
		### Agregado el 16/07/2015 - MMQ		
		### Debo validar que ya no esté usado el cheque en cuestión. Si lo está debo actualizar no puedo continuar!!.
			$txtconsulta   = " SELECT  1 as existe_cheque_usado "; 
			$txtconsulta  .= " FROM " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablates_cheques_propios; 
			$txtconsulta  .= " WHERE CTA_BANCO  = '" . $object->getLineProperty('LFON_COD_CUENTA',  $i) . "' ";
			$txtconsulta  .= "   AND N_CHEQUERA = '" . $object->getLineProperty('LFON_CHEQUERA',  $i) . "' ";
			$txtconsulta  .= "   AND   N_CHEQUE = '" . $object->getLineProperty('LFON_NRO_CHEQUE',  $i)  . "' ";
			$Std::Config::debugging_digikol->ShowOnDebug('Sigo..ValidoDatosCheque. Si este cheque fue usado : ' . $txtconsulta . ' <br>');
			my $cheq_rec  = $queryrec->queryrecord($txtconsulta);

			$Std::Config::debugging_digikol->ShowOnDebug('Sigo....Valido datos <br>' 
						. '    ---> Está loqueado: ' . $cheq_rec->{'existe_cheque_usado'} );
						
			if ( $cheq_rec->{'existe_cheque_usado'} ) {
				 return    'El cheque ' . $object->getLineProperty('LFON_CHEQUERA', $i) . '-'
										. $object->getLineProperty('LFON_NRO_CHEQUE', $i) . ' fue usado. <br>'
										. 'Verifique cual debería ser el próximo nro a utilizar.<br>';
			}

		### Agregado el 16/07/2015 - MMQ		
		### Debo validar que ya no esté usado el cheque en cuestión. Fin validacion.	
		## SBA15
      # Cuenta Banco. Se crea un cheque propio.
      $txtconsulta = " INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablates_cheques_propios;
      $txtconsulta .= "       ([FILLER]   ,[BARRA_EMI] ,[BARRA_PASA]  ,[BARRA_RECH]  ,[CLEARING]   ,[CTA_BANCO] ";
      $txtconsulta .= "       ,[CTA_EMISIO]  ,[DIAS]  ,[ESTADO]  ,[FECHA_CHEQ] ,[FECHA_CONC] ,[FECHA_EMI],[FECHA_PASA] ";
      $txtconsulta .= "       ,[FECHA_RECH]  ,[F_REGISTRO] ,[HIST_EMI] ,[HIST_PASAJ] ,[HIST_RECH] ,[IMPORTE_CH] ,[M_CONC_EMI],[M_CONC_RCH] ";
      $txtconsulta .= "       ,[N_CHEQUE] ,[N_CHEQUERA] ,[N_COMP_EMI] ,[N_COMP_PAS] ,[N_COMP_RCH],[ORDEN] ,[PROVEEDOR],[TIPO_CHEQU] ,[T_COMP_EMI]";
      $txtconsulta .= "       ,[T_COMP_PAS] ,[T_COMP_RCH] ,[ULT_BARRA]  ,[ULT_N_COMP] ,[ULT_T_COMP] ,[ID_BANCO] ,[COD_CPA01]  ,[ID_SBA02_EMI] ";
      $txtconsulta .= "       ,[ID_SBA02_ULT],[CONCILIADO],[COMENTARIO]  ,[RENGLON_EMI]  ,[CONCILIADO_RECH]";
      $txtconsulta .= "       ,[FECHA_EXTRACTO_RECH],[COMENTARIO_RECH],[OBSERVACIONES] ,[RENGLON_PASA] ,[ULT_RENGLON] ,[RENGLON_RECH])";
      $txtconsulta .= " VALUES ";
      $txtconsulta .= " ('"   . $object->getProperty('FILLER') . "' ";              ## FILLER
      $txtconsulta .= ",  "  . $object->getProperty('TMC_BARRA') . "  " ;             ## BARRA_EMI
      $txtconsulta .= ",  "  . $object->getProperty('TMC_BARRA') . "  " ;             ## BARRA_PASA
      $txtconsulta .= ",  "  . $object->getProperty('TMC_BARRA') . "  " ;             ## BARRA_RECH
      $txtconsulta .= ",  "  . $object->getProperty('TCP_CLEARING') . "  " ;             ## CLEARING
      $txtconsulta .= ",  '"  . $object->getLineProperty('LFON_COD_CUENTA',  $i) . "'  " ;    ## CTA_BANCO
      $txtconsulta .= ",  '"  . $object->getLineProperty('LFON_COD_CUENTA',  $i) . "'  " ;    ## CTA_EMISIO
      $txtconsulta .= ",  "  . $object->getProperty('TCP_DIAS') . "  " ;               ## DIAS
      $txtconsulta .= ",  '"  . $object->getProperty('TCP_ESTADO') . "'  " ;             ## ESTADO
      $txtconsulta .= ",  convert(date,'"  . $object->getProperty('FECHA_EMIS') . "')  " ;             ## FECHA_CHEQ
      $txtconsulta .= ",  convert(date,'"  . $object->getProperty('TCP_FECHA_CONC') . "')  " ;           ## FECHA_CONC
      $txtconsulta .= ",  convert(date,'"  . $object->getProperty('FECHA_EMIS') . "')  " ;             ## FECHA_EMI
      $txtconsulta .= ",  convert(date,'"  . $object->getProperty('TCP_FECHA_PASA') . "')  " ;           ## FECHA_PASA
      $txtconsulta .= ",  convert(date,'"  . $object->getProperty('TCP_FECHA_RECH') . "')  " ;           ## FECHA_RECH
      $txtconsulta .= ",  convert(date,'"  . $object->getProperty('TCP_F_REGISTRO') . "')  " ;           ## F_REGISTRO     
      $txtconsulta .= ",  "  . $object->getProperty('TCP_HIST_EMI') . "  " ;             ## HIST_EMI        
      $txtconsulta .= ",  "  . $object->getProperty('TCP_HIST_PASAJ') . "  " ;           ## HIST_PASAJ        
      $txtconsulta .= ",  "  . $object->getProperty('TCP_HIST_RECH') . "  " ;           ## HIST_RECH 
      $txtconsulta .= ",  "  . $object->getLineProperty('LFON_IMPORTE_CHEQUE',  $i) . "  " ;  ## IMPORTE_CH    
      $txtconsulta .= ",  "  . $object->getProperty('TCP_M_CONC_EMI') . "  " ;           ## M_CONC_EMI
      $txtconsulta .= ",  "  . $object->getProperty('TCP_M_CONC_RCH') . "  " ;           ## M_CONC_RCH
      $txtconsulta .= ",  "  . $object->getLineProperty('LFON_NRO_CHEQUE',  $i) . "  " ;    ## N_CHEQUE    
      $txtconsulta .= ",  '"  . $object->getLineProperty('LFON_CHEQUERA',  $i) . "'  " ;      ## N_CHEQUERA,
      $txtconsulta .= ",  '"  . $object->getProperty('N_COMP') . "'  " ;               ## N_COMP_EMI  
      $txtconsulta .= ",  '"  . $object->getProperty('TCP_N_COMP_PAS') . "'  " ;           ## N_COMP_PAS  
      $txtconsulta .= ",  '"  . $object->getProperty('TCP_N_COMP_RCH') . "'  " ;           ##N_COMP_RCH  
      $txtconsulta .= ",  '"  . $object->getLineProperty('LFON_ORDEN_CHEQUE',  $i) . "'  " ;         ## ORDEN
      $txtconsulta .= ",  '"  . $object->getProperty('COD_PROVEE') . "'  " ;             ## PROVEEDOR  
      $txtconsulta .= ",  '"  . $object->getProperty('TCP_TIPO_CHEQU') . "'  " ;           ## TIPO_CHEQU  
      $txtconsulta .= ",  '"  . $object->getProperty('T_COMP') . "'  " ;               ## T_COMP_EMI  
      $txtconsulta .= ",  '"  . $object->getProperty('TCP_T_COMP_PAS') . "'  " ;           ## T_COMP_PAS  
      $txtconsulta .= ",  '"  . $object->getProperty('TCP_T_COMP_RCH') . "'  " ;           ## T_COMP_RCH  
      $txtconsulta .= ",  "  . $object->getProperty('TMC_BARRA') . "  " ;             ##ULT_BARRA
      $txtconsulta .= ",  '"  . $object->getProperty('N_COMP') . "'  " ;               ## ULT_N_COMP  
      $txtconsulta .= ",  '"  . $object->getProperty('T_COMP') . "'  " ;               ## ULT_T_COMP  
      $txtconsulta .= ",  "  . $object->getLineProperty('LFON_ID_BANCO',  $i) . " " ;         ## ID_BANCO
      $txtconsulta .= ",  '"  . $object->getProperty('COD_PROVEE') . "'  " ;             ## COD_CPA01
      $txtconsulta .= ",  "  . $object->getProperty('TMC_ID_SBA02') . "  " ;             ##ID_SBA02_EMI
      $txtconsulta .= ",  "  . $object->getProperty('TMC_ID_SBA02') . "  " ;             ##ID_SBA02_ULT
      $txtconsulta .= ",  "  . $object->getProperty('TMD_CONCILIADO') . "  " ;        ##CONCILIADO
      $txtconsulta .= ",  '"  . $object->getProperty('TCP_COMENTARIO') . "'  " ;           ## COMENTARIO
      $txtconsulta .= ",  "  . $object->getLineProperty('LFON_RENGLON_EMI',  $i) . "  " ;           ## RENGLON_EMI
      $txtconsulta .= ",  '"  . $object->getProperty('TCP_CONCILIADO_RECH') . "'  " ;      ## CONCILIADO_RECH
      $txtconsulta .= ",  '"  . $object->getProperty('TCP_FECHA_EXTRACTO_RECH') . "'  " ;    ## FECHA_EXTRACTO_RECH
      $txtconsulta .= ",  '"  . $object->getProperty('TCP_COMENTARIO_RECH') . "'  " ;         ## COMENTARIO_RECH
      $txtconsulta .= ",  '"  . $object->getProperty('TCP_COBSERVACIONES') . "'  " ;         ## OBSERVACIONES 
      $txtconsulta .= ",  "  . $object->getProperty('TCP_RENGLON_PASA') . "  " ;           ## RENGLON_PASA  
      $txtconsulta .= ",  "  . $object->getProperty('TCP_ULT_RENGLON') . "  " ;          ## ULT_RENGLON    
      $txtconsulta .= ",  "  . $object->getProperty('TCP_RENGLON_RECH') . " ) " ;         ## RENGLON_RECH
      
      $Std::Config::debugging_digikol->ShowOnDebug('Grabo en SBA15 : ' . $txtconsulta . " --- "  . '<br>');
      $result = $query->ejecutatran($txtconsulta);
      if ($result ) {
        return $result; 
      }

      
      #=======================================
      # actualizoChequerasBancos
      #=======================================
      $Std::Config::debugging_digikol->ShowOnDebug('Sigo....actualizo las chequeras de los bancos ....<br>');
	  # SBA13
      $txtconsulta   = " UPDATE " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablates_chequeras;
	   $txtconsulta .=  " SET  PROXIMO_NR = " . $object->getLineProperty('LFON_NRO_CHEQUE', $i). " + 1";
      $txtconsulta  .=  " WHERE COD_CUENTA = '" . $object->getLineProperty('LFON_COD_CUENTA', $i) . "' ";
      $txtconsulta  .=  " AND N_CHEQUERA = '" . $object->getLineProperty('LFON_CHEQUERA', $i) . "' ";
            
      $Std::Config::debugging_digikol->ShowOnDebug('update SBA13 : ' . $txtconsulta .  ' <br>');
      $result     = $query->ejecutatran($txtconsulta); 
      if ($result ) {
        return $result; 
      }
    } elsif ( $object->getLineProperty('LFON_TIPO_CUENTA',  $i) eq 'C')
      {
      # Se utilizan cheques de Terceros.
        $txtconsulta  = "  UPDATE " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablates_cheques_terceros ;
        $txtconsulta  .= " SET ESTADO = 'A', ";
        $txtconsulta  .= " FECHA_SAL = '" . $object->getProperty('FECHA_EMIS')   . "',  " ;
        $txtconsulta  .= " N_COMP_SAL ='" . $object->getProperty('N_COMP')     . "',  " ;
        $txtconsulta  .= " T_COMP_SAL ='" . $object->getProperty('T_COMP')     . "',  " ;
        $txtconsulta  .= " ULT_N_COMP ='" . $object->getProperty('N_COMP')     . "',  " ;
        $txtconsulta  .= " ULT_T_COMP ='" . $object->getProperty('T_COMP')     . "',  " ;
        $txtconsulta  .= " ID_SBA02_SAL = " . $object->getProperty('TMC_ID_SBA02') . "  " ;  
        $txtconsulta  .= " WHERE  N_CHEQUE   = "   . $object->getLineProperty('LFON_NRO_CHEQUE',  $i)  . " ";
        $txtconsulta  .= "  AND N_INTERNO    = '"  .  $object->getLineProperty('LFON_N_INTERNO',  $i) . "' ";
                
        $Std::Config::debugging_digikol->ShowOnDebug('update de cheques de terceros..: ' . $txtconsulta .  ' <br>');
        $result     = $query->ejecutatran($txtconsulta); 
        if ($result ) {
          return $result; 
        }  
      }    
  }
    return $result;
}
  
sub graboRetenciones(){
  my $object  = shift;
  
  
  my $query       = Std::Query->new( $object->{'CONEXION'} );
  my $result    = "";
  my $txtconsulta = "";
  
  #=======================================
  # Grabo Comprobantes en la tabla CPA29
  #=======================================
  $Std::Config::debugging_digikol->ShowOnDebug('MAX LINEAS RET: '  . $object->getMaxLineRet() . '.....<br>');
  for ( my $i = 1; $i <= $object->getMaxLineRet(); $i++)
  {
	if ( $object->getLineProperty('LRET_TIPO_RETEN', $i) ne $Pag::Config::tipo_reten_dc	 and $object->getLineProperty('LRET_COD_RETEN' , $i) ne $Pag::Config::cod_reten_dc)
	{
		## Cuando no se le retiene grabo 0 en el nro. de certificado, sino busco el max. del tipo de reten y le genero un numero nuevo.
		my $queryrec;
		my $ncertific_rec;
		
		if ( $object->getLineProperty('LRET_RETENCIONES', $i) eq '0.00' )
		{
		  $object->setLineProperty('LRET_N_CERTIFIC', $i, '00000000');
		}else{
		  ###REPLICATE('0', (8 - LEN(MAX(5546)+1)))+ cast((MAX(5546)+1) as varchar)
		  $txtconsulta = "  SELECT REPLICATE('0', (8 - LEN(t.PROXIMO))) + cast(t.PROXIMO as varchar) as nro_certificado, 
							t.talonario, t.sucursal ";
		  $txtconsulta .= " FROM " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablatalonarios_oc . "  t, " . $object->getProperty('sucursal_dblink') .  $Tango::Config::tablaretenciones . "  r ";
		  $txtconsulta .= " WHERE 1= 1";
		  $txtconsulta .= " AND  r.TIPO_RETEN = '" . $object->getLineProperty('LRET_TIPO_RETEN', $i) . "'";
		  $txtconsulta .= " AND  r.COD_RETEN = '"  . $object->getLineProperty('LRET_COD_RETEN' , $i) . "'";
		  $txtconsulta .= " AND  r.TALONARIO = t.TALONARIO ";

		  $Std::Config::debugging_digikol->ShowOnDebug('CONSULTA RETENCION : '  . $txtconsulta . '.....<br>');
		  $ncertific_rec  = $query->queryrecord($txtconsulta);
		
		  $Std::Config::debugging_digikol->ShowOnDebug('Nro Certificado: '  . $ncertific_rec->{'nro_certificado'} . '.....<br>');
		  $object->setLineProperty('LRET_N_CERTIFIC'     , $i,  $ncertific_rec->{'nro_certificado'});
		  $object->setLineProperty('LRET_TALONARIO_RETEN', $i,  $ncertific_rec->{'talonario'});
		  $object->setLineProperty('LRET_N_SUCURSAL',      $i,  $ncertific_rec->{'sucursal'});
		  
		  ## ACTUALIZO EL PROXIMO NUMERO
		  #=======================================
		  # actualizoChequerasBancos
		  #=======================================
		  $Std::Config::debugging_digikol->ShowOnDebug('Sigo....actualizo el prox nro de certificado ....<br>');
		  $txtconsulta   = " UPDATE " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablatalonarios_oc . "   SET  PROXIMO = REPLICATE('0', (8 - LEN(PROXIMO+1))) + cast(PROXIMO+1 as varchar)";
		  $txtconsulta  .=  " WHERE TALONARIO = '" . $object->getLineProperty('LRET_TALONARIO_RETEN', $i) . "' ";
		  $Std::Config::debugging_digikol->ShowOnDebug('update isa_talonarios_tango : ' . $txtconsulta .  ' <br>');

		  $result     = $query->ejecutatran($txtconsulta); 
		  if ($result ) {
			return $result; 
		  }
		  
		}
		my $base_imponible = 0.00; 
		if ($object->getLineProperty('LRET_TIPO_RETEN', $i) ne 'B' ) {
			$base_imponible = $object->getProperty('TOTAL_IMPONIBLE_PESOS'); 
		} else {
			$base_imponible = $object->getProperty('TOTAL_IMPONIBLE_PESOS_IB'); 
		}

		$txtconsulta =  " INSERT INTO  " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablaretacumuladas . " " ;
		$txtconsulta .= "      ([FILLER],[CAT_IVA] ,[COD_PROVEE] ,[COD_RETEN] ";
		$txtconsulta .= "     ,[FEC_RET],[IMP_PAGO],[IMP_RETEN],[N_CERTIFIC] ";
		$txtconsulta .= "      ,[N_COMP],[N_COMP_PAG],[TIPO_RETEN],[T_COMP] ";
		$txtconsulta .= "      ,[T_COMP_PAG],[N_CERT_REL],[T_RET_CPR] ";
		$txtconsulta .= "      ,[DESCRIPCION] ,[LEYENDA] ,[REGIMEN] ,[BASE_CALCULO] ";
        $txtconsulta .= "      ,[BASE_CALCULO_DESCRIPCION] ,[ID_CPA04],[ID_CPA04_PAG],[PORCENTAJE_RETENCION] ";
		$txtconsulta .= "  ) VALUES ( ";
		$txtconsulta .= "'"   		.   $object->getProperty('FILLER')                   . "'";  
		$txtconsulta .= " , '"   	.   $object->getProperty('CAT_IVA')                  . "' ";  
		$txtconsulta .= " , '"   	.   $object->getProperty('COD_PROVEE')               . "' ";  
		$txtconsulta .= " , '"   	.   $object->getLineProperty('LRET_COD_RETEN', $i)   . "' ";    		##$object->getProperty('COD_RETEN')
		$txtconsulta .= " , convert(date,'"   	.   $object->getProperty('FECHA_EMIS')   . "') ";        			##$object->getProperty('FEC_RET')
		$txtconsulta .= " , "   	.   $base_imponible                                  . " ";     		 	##$object->getProperty('IMP_PAGO')
		$txtconsulta .= " , "   	.   $object->getLineProperty('LRET_RETENCIONES', $i) . " ";  		##$object->getProperty('IMP_RETEN')
		$txtconsulta .= " , '"   	.   $object->getLineProperty('LRET_N_CERTIFIC', $i)  . "' ";  
		$txtconsulta .= " , '"   	.   $object->getProperty('N_COMP')                   . "' ";  
		$txtconsulta .= " , '"   	.   $object->getProperty('N_COMP')                   . "' ";          			##$object->getProperty('N_COMP_PAG')
		$txtconsulta .= " , '"   	.   $object->getLineProperty('LRET_TIPO_RETEN', $i)  . "' "; 		 ## $object->getProperty('TIPO_RETEN') . 
		$txtconsulta .= " , '"   	.   $object->getProperty('T_COMP')                   . "' ";  
		$txtconsulta .= " , '"   	.   $object->getProperty('T_COMP_PAG')               . "' ";  
		$txtconsulta .= " , '"   	.   $object->getProperty('N_CERT_REL')               . "' ";  
		$txtconsulta .= " , '"   	.   $object->getProperty('T_RET_CPR')                . "' ";  
		$txtconsulta .= " , '"   	.   substr($object->getLineProperty('LRET_DESC_RETENCION', $i), 0,30) . "' ";
		$txtconsulta .= " , '' "; 
		$txtconsulta .= " , " 		. 	$object->getLineProperty('LRET_COD_REGIMEN', $i)  . " "; 
		$txtconsulta .= " , " 		.  	$object->getProperty('IMPORTE_TO')        		 . " "; 
        $txtconsulta .= " , '" 		.   $object->getLineProperty('LRET_BASE', $i)	 	. "' ";
		$txtconsulta .= " , " 		. 	$object->getProperty('ID_CPA04')				 . " "; 
		$txtconsulta .= " , " 		. 	$object->getProperty('ID_CPA04')				 . " " ;
		$txtconsulta .= " , " 		. 	$object->getLineProperty('LRET_PORCE_RET', $i) 	 . "  )";

		$Std::Config::debugging_digikol->ShowOnDebug('Grabo en CPA29 : ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);
	  
	  }
   }	  
  return $result;  
  
}

sub graboCabeceraMovTesoreria {
  my $object       = shift;

  #=======================================
  # Grabo la Cabecera de la Factura
  #=======================================
  my $query       		= Std::Query->new( $object->{'CONEXION'} );
  my $result    		= "";
  my $txtconsulta 		= "";
   my $total_haber		= 0.00;
  my $total_haber_usd	= 0.00;
  
  ## DEBO OBTENER EL NRO. INTERNO DEL MOVIMIENTO.
  #SBA04
  #txtconsulta = " SELECT MAX(N_INTERNO) + 1 as N_INTERNO FROM isa_tesoreria_movimientos_cab ";
    my $queryst = ""; 
   $queryst .= ' DECLARE @vnint table ( ULTIMOVALOR int); ';
   $queryst .= "UPDATE " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablates_idsba04;
   $queryst .= " SET   ULTIMOVALOR = ULTIMOVALOR + 1 ";
   $queryst .= ' OUTPUT inserted.ULTIMOVALOR INTO @vnint ';
   $queryst .= "WHERE  TABLA = 'SBA04' ; ";
   $queryst .= 'SELECT ULTIMOVALOR  FROM @vnint; ';
   
   

   # Obtengo el ultimo numero utilizado 
   my $ncomp_rec 	= $query->queryrecord($queryst);
  
   $Std::Config::debugging_digikol->ShowOnDebug('ULTIMOVALOR: ' .  $ncomp_rec->{'ULTIMOVALOR'} . " --- "  . '<br>');    
  #my $queryrec    = Std::Query->new($object->{'CONEXION'});
  #my $n_interno_rec  = $queryrec->queryrecord($txtconsulta);
  
  #$Std::Config::debugging_digikol->ShowOnDebug('Nro Interno tesoreria: '  . $n_interno_rec->{'N_INTERNO'} . '.....<br>');
  #$object->setProperty('TMC_N_INTERNO',  $n_interno_rec->{'N_INTERNO'});
  $object->setProperty('TMC_N_INTERNO',  $ncomp_rec->{'ULTIMOVALOR'});
  
  my $total_debe 		=  $object->getProperty('IMPORTE_TO');
  my $total_debe_usd	=  $object->getProperty('UNIDADES');
  
  for ( my $i = 1; $i <= $object->getMaxLineImputaCuenta(); $i++) 
  {
		$total_haber 		+= $object->getLineProperty('LIC_IMPORTE',  $i);
		$total_haber_usd 	+= $object->getLineProperty('LIC_UNIDADES', $i);
  }
  
  if (  ! equal($total_debe, $total_haber , 10) ) 
  {
		return " No puede generarse la OP. El total del debe " . $total_debe  . " No coincide con el total del haber " . $total_haber;
  }
  
  if (  ! equal($total_debe_usd, $total_haber_usd , 10)  && $object->getProperty('MON_CTE') eq 0 ) 
  {
		my $diferencia = $total_haber_usd - $total_debe_usd ;
		
		if ( $diferencia > 0.00 )
		{
			my $cod_cuenta      = "522109";

			my ($tipo_cuenta, $id_banco, $desc_cuenta, $desc_banco, $moneda, $id_cuenta) = $object->getTipoCuenta( $cod_cuenta);

			my $importe_pesos = sprintf("%.2f",  $diferencia * $object->getProperty('COTIZACION') ); 
			$total_haber	  = $total_haber + $importe_pesos;
			my $unidades      = sprintf("%.2f", $diferencia ); 
	  
			$object->addLineImputaCuenta($cod_cuenta, $desc_cuenta, $importe_pesos, 'DIFERENCIA', $unidades, $moneda, $id_cuenta);
			
			## si la diferencia se genera en este punto... tengo que modificar los valores de la OP general y dejar el comprobante
			## como A CUENTA
			$result = $object->modificacion_cte( $total_haber_usd, $total_haber );
			if ( $result ) { return $result; }
		}
		
  }
    
  ## Insert SBA04
  $txtconsulta = " INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablates_cabmov ;
  $txtconsulta .= " ([FILLER],[BARRA] ,[CERRADO] ,[CLASE] ";
  $txtconsulta .= "   ,[COD_COMP] ,[CONCEPTO] ,[COTIZACION] ,[EXPORTADO] ,[EXTERNO] ,[FECHA] ,[FECHA_ING] ,[HORA_ING] ";
  $txtconsulta .= "   ,[N_COMP]   ,[N_INTERNO],[PASE],[SITUACION],[TERMINAL] ,[USUARIO] ,[LOTE] ,[LOTE_ANU] ";
  $txtconsulta .= "   ,[SUCUR_ORI],[FECHA_ORI],[C_COMP_ORI],[N_COMP_ORI] ,[BARRA_ORI],[FECHA_EMIS] ,[GENERA_ASIENTO] ";
  $txtconsulta .= "   ,[FECHA_ULTIMA_MODIFICACION] ";
  $txtconsulta .= "   ,[ID_SBA02],[COD_GVA14] ,[COD_CPA01] ";
  $txtconsulta .= "   ,[OBSERVACIONES] ,[TIPO_COD_RELACIONADO] ,[CN_ASTOR] ";
  $txtconsulta .= "   ,[TOTAL_IMPORTE_CTE] ,[TOTAL_IMPORTE_EXT], [TRANSFERENCIA_DEVOLUCION_CUPONES]) ";
  $txtconsulta .= " VALUES   ( ";
  $txtconsulta .= " '"   	. $object->getProperty('FILLER') . "' ";              		## FILLER
  $txtconsulta .= ",  "  	. $object->getProperty('TMC_BARRA') . "  " ;             	## BARRA  <BARRA, ENTERO_TG,>
  $txtconsulta .= ",  "   	. $object->getProperty('TMC_CERRADO') . "  " ;              ##<CERRADO, bit,>
  $txtconsulta .= ",  "   	. $object->getProperty('TMC_CLASE') . "  " ;                ## CLASE
  $txtconsulta .= ",  '"   	. $object->getProperty('T_COMP') . "'  " ;                  ## COD_COMP
  $txtconsulta .= ",  '"   	. $object->getProperty('TMC_CONCEPTO') . "'  " ;            ## CONCEPTO
  $txtconsulta .= ",  "   	. $object->getProperty('COTIZACION') . "  " ;               ## COTIZACION
  $txtconsulta .= ",  "   	. $object->getProperty('TMC_EXPORTADO'). "  " ;             ## EXPORTADO
  $txtconsulta .= ",  "   	. $object->getProperty('TMC_EXTERNO'). "  " ;          		## EXTERNO
  $txtconsulta .= ",  convert(date,'"   	. $object->getProperty('FECHA_EMIS'). "')  " ;          		## FECHA
  $txtconsulta .= ",  convert(date,'"   	. $object->getProperty('FECHA_EMIS'). "')  " ;          		## FECHA_ING
  $txtconsulta .= ",  '"   	. $object->getProperty('TMC_HORA'). "'  " ;            		## HORA_ING
  $txtconsulta .= ",  '"   	. $object->getProperty('N_COMP') . "'  " ;                  ## N_COMP
  $txtconsulta .= ",  "   	. $object->getProperty('TMC_N_INTERNO') . "  " ;            ## N_INTERNO   
  $txtconsulta .= ",  "   	. $object->getProperty('TMC_PASE') . "  " ;                 ## PASE     
  $txtconsulta .= ",  '"   	. $object->getProperty('TMC_SITUACION') . "'  " ;           ## SITUACION
  $txtconsulta .= ",  '"   	. $object->getProperty('TMC_TERMINAL') . "'  " ;            ## TERMINAL
  $txtconsulta .= ",  '"  	. $object->getProperty('TMC_USUARIO') . "'  " ;             ## USUARIO
  $txtconsulta .= ",  "   	. $object->getProperty('TMC_LOTE') . "  " ;                 ## LOTE
  $txtconsulta .= ",  "   	. $object->getProperty('TMC_LOTE_ANU') . "  " ;             ## LOTE_ANU
  $txtconsulta .= ",  "   	. $object->getProperty('TMC_SUCUR_ORI') . "  " ;            ## SUCUR_ORI
  $txtconsulta .= ",  convert(date,'"   	. $object->getProperty('TMC_FECHA_ORI') . "')  " ;           ## FECHA_ORI
  $txtconsulta .= ",  '"   	. $object->getProperty('TMC_C_COMP_ORI') . "'  " ;          ## C_COMP_ORI
  $txtconsulta .= ",  '"   	. $object->getProperty('TMC_N_COMP_ORI') . "'  " ;          ## N_COMP_ORI
  $txtconsulta .= ",  "   	. $object->getProperty('TMC_BARRA_ORI') . "  " ;            ## BARRA_ORI
  $txtconsulta .= ",  convert(date,'"   	. $object->getProperty('FECHA_EMIS') . "')  " ;              ## FECHA_EMIS
  $txtconsulta .= ",  '"   	. $object->getProperty('TMC_GENERA_ASIENTO') . "'  " ;      ## GENERA_ASIENTO
  $txtconsulta .= ",  convert(date,'"   	. $object->getProperty('TMC_FECHA_ULT_MODIF') . "')  " ;     ## FECHA_ULTIMA_MODIFICACION  
  $txtconsulta .= ",  "   	. $object->getProperty('TMC_ID_SBA02') . " " ;              ## IB_SBA02  
  $txtconsulta .= ",  '"   	. $object->getProperty('TMC_COD_GVA14') . "'  " ;           ## COD_GVA14  
  $txtconsulta .= ",  '"   	. $object->getProperty('COD_PROVEE') . "'  " ;              ## COD_CPA01  - COD_PROVEE
  $txtconsulta .= ",  '"   	. $object->getProperty('TMC_OBSERVACIONES') . "'  " ;       ## OBSERVACIONES  
  $txtconsulta .= ",  '"   	. $object->getProperty('TMC_TIPO_COD_RELACIONADO') . "'  " ;## TIPO_COD_RELACIONADO
  $txtconsulta .= ",  '"   	. $object->getProperty('TMC_CN_ASTOR') . "'  " ;            ## CN_ASTOR  
  $txtconsulta .= ",  "   	. $object->getProperty('IMPORTE_TO') . "  " ;               #TOTAL_IMPORTE_CTE  
  $txtconsulta .= ",  "   	. $object->getProperty('UNIDADES') . "  " ;              	## TOTAL_IMPORTE_EXT  
  $txtconsulta .= ",  '"   	. $object->getProperty('TMC_TRANSFERENCIA_DEVOLUCION_CUPONES') . "' );  " ;   ## TRANSFERENCIA_DEVOLUCION_CUPONES   
     
  $Std::Config::debugging_digikol->ShowOnDebug('Grabo en SBA04 : ' . $txtconsulta . " --- "  . '<br>');
  $result = $query->ejecutatran($txtconsulta); 
  
   if ( $result )	{ return $result;}
  
  #=========================================================
  # GENERO ID DE ASIENTO CONTABLE Y GRABO SU CABECERA
  #=========================================================
  my $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . 
								"SEQUENCE_ASIENTO_COMPROBANTE_SB AS id_asiento_comprobante_sb_next " ;
	my $id_asiento_comprobante_sb_rec     = $query->queryrecord($queryst);
	my $id_asiento_comprobante_sb = $id_asiento_comprobante_sb_rec->{'id_asiento_comprobante_sb_next'};
	if (!$id_asiento_comprobante_sb ) 
		{ return " No se pudo conseguir ID para la tabla ASIENTO_COMPROBANTE_SB ";}
		
	## Inserto la cabecera en ASIENTO_COMPROBANTE_SB
	my $txtconsulta  = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_comp_sb; 
    $txtconsulta  .= " ( [ID_ASIENTO_COMPROBANTE_SB],[N_INTERNO],[ASIENTO_ANULACION] ,[CONTABILIZADO] ";
    #$txtconsulta  .= "  ,[USUARIO_CONTABILIZACION] ,[FECHA_CONTABILIZACION] ,[TERMINAL_CONTABILIZACION] ";
    $txtconsulta  .= " ,[TRANSFERIDO_CN]) ";
    $txtconsulta  .= " VALUES ("; 
	$txtconsulta  .= " "	.	$id_asiento_comprobante_sb 				. " ";
    $txtconsulta  .= ", "	.	$object->getProperty('TMC_N_INTERNO') 	. "";
	$txtconsulta  .= ", 'N'";   	### [ASIENTO_ANULACION]
    $txtconsulta  .= ", 'N'";		###  CONTABILIZADO
    #$txtconsulta  .= ", '" 	.	$object->getProperty('ASTOR_SB_USUARIO_CONTABILIZACION') . "' "; ###  USUARIO_CONTABILIZACION
	#$txtconsulta  .= ", getdate() "	; ###  FECHA_CONTABILIZACION
	#$txtconsulta  .= ", '" 	.	$object->getProperty('ASTOR_SB_TERMINAL_CONTABILIZACION') . "' "; ###  TERMINAL_CONTABILIZACION
    $txtconsulta  .= ", 'N'";  	#TRANSFERIDO_CN
    $txtconsulta  .= " )";  	

	$Std::Config::debugging_digikol->ShowOnDebug('cabecera en ASIENTO_COMPROBANTE_SB: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	if ( $result )	{ return $result;}
	
	$object->setProperty('ID_ASIENTO_COMPROBANTE_SB',  $id_asiento_comprobante_sb);
	
	return $result;
  
}

sub modificacion_cte 
{
	my $object			= shift;
	my $importe_dol		= shift;
	my $importe_pesos	= shift;

	my $result = "";
	
	
	my $query		= Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = " UPDATE " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobantescpa ;
	$txtconsulta .= " SET 	IMPORTE_TO		=  " . $importe_pesos . " , " ;
	$txtconsulta .= " 		IMPORTE_NE		=  " . $importe_pesos . " , " ;
	$txtconsulta .= "	  UNIDADES			=  " . $importe_dol . " , " ;
	$txtconsulta .= "	  ESTADO 			=  'CTA', " ;
	$txtconsulta .= "	  ESTADO_UNIDADES	=  'CTA' " ;
	$txtconsulta .= " WHERE T_COMP 	= 'O/P'   ";
	$txtconsulta .= " AND COD_PROVEE 	= '" .  $object->getProperty('COD_PROVEE') . "' " ;
	$txtconsulta .= " AND N_COMP 		= '"  . $object->getProperty('N_COMP') . "'; " ;   
  
	$Std::Config::debugging_digikol->ShowOnDebug('gen asiento del DEBE: ' . $txtconsulta . " --- "  . '<br>');
	my $result = $query->ejecutatran($txtconsulta);
	
	if ( !$result ) 
	{
		$object->setProperty('IMPORTE_TO', $importe_pesos);
		$object->setProperty('IMPORTE_NE', $importe_pesos);
		$object->setProperty('UNIDADES', $importe_dol);
	}
	return $result; 
}	

sub graboDetMovTesoreria {
  
  my $object       = shift;

 
  my $query       		= Std::Query->new( $object->{'CONEXION'} );
  my $result    		= "";
  my $total_debe		= 0.00;
  my $total_debe_usd	= 0.00;
  my $total_haber		= 0.00;
  my $total_haber_usd	= 0.00;
  
  ### Son los asientos contables
  my $txtconsulta  = " SELECT cast(sb2.CTA_HABITU as varchar) CTA_HABITU, c.ID_CUENTA " ; 
  $txtconsulta 	  .= " FROM " 	. $object->getProperty('sucursal_dblink') . $Tango::Config::tablates_tipomov .  " sb2, " 	
							. $object->getProperty('sucursal_dblink') . $Tango::Config::tablacuentas .	" c " . 
				  " WHERE sb2.CLASE = 2 " . 
				  "		AND sb2.COD_COMP	= 'O/P' " . 
				  "  	AND sb2.CTA_HABITU 	= c.COD_CUENTA "; 
  my $queryrec    = Std::Query->new($object->{'CONEXION'});
  my $rec  = $queryrec->queryrecord($txtconsulta);
  
  $object->setProperty('CUENTA_PROVEE', $rec->{'CTA_HABITU'});
  my $cuenta_debe =  $rec->{'ID_CUENTA'};
  
  
  # El primer asiento es el del DEBE - Cta Proveedores
  
	$txtconsulta = " INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablates_detmov ;
    $txtconsulta .= "  ([FILLER]  ,[BARRA]   ,[CANT_MONE]  ,[CHEQUES] ,[CLASE] ,[COD_COMP] ,[COD_CTA] ";
    $txtconsulta .= "   ,[COD_OPERAC] ,[CONCILIADO] ,[COTIZ_MONE] ,[D_H] ,[EFECTIVO] ,[FECHA] ,[FECHA_CONC]" ;
    $txtconsulta .= "   ,[LEYENDA],[MONTO] ,[N_COMP] ,[RENGLON] ,[UNIDADES],[VA_DIRECTO],[ID_SBA02]  ";
    $txtconsulta .= "   ,[CONC_EFTV] ,[F_CONC_EFT] ,[COMENTARIO] ,[COMENTARIO_EFT] ,[COD_GVA14] ,[COD_CPA01] ";
    $txtconsulta .= "   ,[TIPO_COD_RELACIONADO] ) ";
    $txtconsulta .= " VALUES (";
	$txtconsulta .= " '"   	. $object->getProperty('FILLER') . "' ";              ## FILLER
    $txtconsulta .= ",  "  	. $object->getProperty('TMC_BARRA') . "  " ;          ## BARRA  <BARRA, ENTERO_TG,>
	
    $txtconsulta .= ",  "  	. $object->getProperty('IMPORTE_TO') . "  " ;         ## CANT_MONE  

    $txtconsulta .= ",  "  	. $object->getProperty('TMD_CHEQUES') . "  " ;             ## CHEQUES
	$txtconsulta .= ",  "  	. $object->getProperty('TMC_CLASE') . "  " ;             ## CLASE
    $txtconsulta .= ",  '"  . $object->getProperty('T_COMP') . "'  " ;               ## COD_COMP    
	$txtconsulta .= ",  '"  . $object->getProperty('CUENTA_PROVEE') . "'  " ;               ## COD_CTA
	$txtconsulta .= ",  '"  . $object->getProperty('TMD_COD_OPERAC') . "'  " ;           ## COD_OPERAC  
	$txtconsulta .= ",  '"  . $object->getProperty('TMD_CONCILIADO') . "'  " ;           ## CONCILIADO
	$txtconsulta .= ",  '"  . $object->getProperty('TMD_COTIZ_MONE') . "'  " ;           ## COTIZ_MONE
	$txtconsulta .= ",  'D'  " ;           ## D_H
    $txtconsulta .= ",  "  	. $object->getProperty('TMD_EFECTIVO') . " " ;             ## EFECTIVO     
	$txtconsulta .= ",  convert(date,'" 	. $object->getProperty('FECHA_EMIS') . "') " ;             ## FECHA   
    $txtconsulta .= ",  convert(date,'"  . $object->getProperty('TMD_FECHA_CONC') . "') " ;        ## FECHA_CONC
	$txtconsulta .= ",  '"  . $object->getProperty('TMD_LEYENDA') . "' " ;          ## LEYENDA
	$txtconsulta .= ",  "  	. $object->getProperty('IMPORTE_TO') . " " ;          ## MONTO
	$txtconsulta .= ",  '"  . $object->getProperty('N_COMP') . "' " ;            ## N_COMP
	$txtconsulta .= ",  0 " ;      ## RENGLON
	$txtconsulta .= ",  "  	. $object->getProperty('UNIDADES') . " " ;            ## UNIDADES
	$txtconsulta .= ",  '"  . $object->getProperty('TMD_VA_DIRECTO') . "' " ;        ## VA_DIRECTO
    $txtconsulta .= ",  "  	. $object->getProperty('TMC_ID_SBA02') . " " ;            ## ID_SBA02      
    $txtconsulta .= ",  "  	. $object->getProperty('TMD_CONC_EFTV') . " " ;            ## CONC_EFTV
	$txtconsulta .= ",  '"  . $object->getProperty('TMD_F_CONC_EFT') . "' " ;          ## F_CONC_EFT       
	$txtconsulta .= ",  '"  . $object->getProperty('TMD_COMENTARIO') . "' " ;          ## COMENTARIO
	$txtconsulta .= ",  NULL " ;                                                      ## COMENTARIO_EFT        
	$txtconsulta .= ",  '"  . $object->getProperty('COD_GVA14') . "' " ;          ## COD_GVA14    
	$txtconsulta .= ",  '"  . $object->getProperty('COD_PROVEE') . "' " ;          ## COD_CPA01    
	$txtconsulta .= ",  '"  . $object->getProperty('TMC_TIPO_COD_RELACIONADO') . "'); " ;    ## TIPO_COD_RELACIONADO    
  
	$Std::Config::debugging_digikol->ShowOnDebug('gen asiento del DEBE: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	if ( $result ) { return $result; }
	
	#=========================================================
	# GENERO ID DE ASIENTO RENGLON DEBE ASTOR
	#=========================================================		
	# my $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . 
										# "SEQUENCE_ASIENTO_SB AS id_asiento_sb_next " ;
	# my $id_asiento_sb_rec     = $query->queryrecord($queryst);
	# my $id_asiento_debe = $id_asiento_sb_rec->{'id_asiento_sb_next'};
	# if (!$id_asiento_debe ) 
		# { return " No se pudo conseguir ID para la tabla ASIENTO_SB ";}
	
	# $Std::Config::debugging_digikol->ShowOnDebug('ID_ASIENTO_SB ( DEBE ) : ' . $id_asiento_debe . " --- "  . '<br>');  
	   
    # $txtconsulta   = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_sb; 
    # $txtconsulta  .= "  ([ID_ASIENTO_SB] ,[ID_ASIENTO_COMPROBANTE_SB] ,[NRO_RENGLON_ASIENTO_SB] ";
    # $txtconsulta  .= "    ,[ID_CUENTA],[D_H],[IMPORTE_RENGLON_BASE_SB] ,[IMPORTE_RENGLON_ALTER_SB] ";
    # $txtconsulta  .= "    ,[DESC_LEYENDA],[EDITA_CUENTA]) ";
    # $txtconsulta  .= " VALUES ("; 
	# $txtconsulta  .= "  "	.	$id_asiento_debe . "";
    # $txtconsulta  .= ", "	.	$object->getProperty('ID_ASIENTO_COMPROBANTE_SB') . "";
	# $txtconsulta  .= ", 1";   #### NRO_RENGLON_ASIENTO_CP ;
    # $txtconsulta  .= ", '" . $cuenta_debe . "'";		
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

	# Genero la actualizacion de SALDO 
    $Std::Config::debugging_digikol->ShowOnDebug('actualizo cuenta DEBE: ' 
	                                            . $object->getProperty('CUENTA_PROVEE') . " --- "  . '<br>');

    $txtconsulta  = "UPDATE  " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablates_cuentas ;    
	$txtconsulta .= " SET  saldo_a_mo = saldo_a_mo + " . $object->getProperty('IMPORTE_TO') ; 
	$txtconsulta .= "   , saldo_a_un  = saldo_a_un  + " . $object->getProperty('UNIDADES') ; 
	$txtconsulta .= "	, saldo_act  = saldo_act  + " . $object->getProperty('IMPORTE_TO') ; 
	$txtconsulta .= " WHERE cod_cta =  '"  . $object->getProperty('CUENTA_PROVEE') . "'  " ;               ## COD_CTA

	$result = $query->ejecutatran($txtconsulta);
	$Std::Config::debugging_digikol->ShowOnDebug('actualizo cuenta DEBE RESULT: ' . $result . " "  . '<br>');
	if ( $result ) { return $result;}

   # El primer asiento es el del HABER 
    $Std::Config::debugging_digikol->ShowOnDebug('Cant Imputacio Cuenta: ' . $object->getMaxLineImputaCuenta() . '<br>');
	my $renglon_h = 2;
	for ( my $i = 1; $i <= $object->getMaxLineImputaCuenta(); $i++) 
	{
  
        $Std::Config::debugging_digikol->ShowOnDebug('IMPORTE: ' 
                                               . $object->getLineProperty('LIC_IMPORTE',  $i)
                               . " --- "  . '<br>');
        $Std::Config::debugging_digikol->ShowOnDebug('CUENTA: ' 
                                               . $object->getLineProperty('LIC_COD_CUENTA',  $i)
                               . " --- "  . '<br>');
    $txtconsulta = " INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablates_detmov;
    $txtconsulta .= "  ([FILLER]  ,[BARRA]   ,[CANT_MONE]  ,[CHEQUES] ,[CLASE] ,[COD_COMP] ,[COD_CTA] ";
    $txtconsulta .= "   ,[COD_OPERAC] ,[CONCILIADO] ,[COTIZ_MONE] ,[D_H] ,[EFECTIVO] ,[FECHA] ,[FECHA_CONC]" ;
    $txtconsulta .= "   ,[LEYENDA],[MONTO] ,[N_COMP] ,[RENGLON] ,[UNIDADES],[VA_DIRECTO],[ID_SBA02]  ";
    $txtconsulta .= "   ,[CONC_EFTV] ,[F_CONC_EFT] ,[COMENTARIO] ,[COMENTARIO_EFT] ,[COD_GVA14] ,[COD_CPA01] ";
    $txtconsulta .= "   ,[TIPO_COD_RELACIONADO] ,[ID_TIPO_COTIZACION] ) ";
    $txtconsulta .= " VALUES (";
    $txtconsulta .= " '"   . $object->getProperty('FILLER') . "' ";              ## FILLER
    $txtconsulta .= ",  "  . $object->getProperty('TMC_BARRA') . "  " ;             ## BARRA  <BARRA, ENTERO_TG,>
    # Si la moneda de la cuenta es dolar
	if($object->getLineProperty('LIC_MONEDA',  $i) eq '1' ){
		$txtconsulta .= ",  "  . $object->getLineProperty('LIC_UNIDADES',  $i) . "  " ;  ## CANT_MONE
	} else {
		$txtconsulta .= ",  "  . $object->getLineProperty('LIC_IMPORTE',  $i) . "  " ;  ## CANT_MONE
	}
    $txtconsulta .= ",  "  . $object->getProperty('TMD_CHEQUES') . "  " ;               ## CHEQUES
    $txtconsulta .= ",  "  . $object->getProperty('TMC_CLASE') . "  " ;             ## CLASE
    $txtconsulta .= ",  '"  . $object->getProperty('T_COMP') . "'  " ;               ## COD_COMP    
    $txtconsulta .= ",  '"  . $object->getLineProperty('LIC_COD_CUENTA',  $i) . "'  " ;    ## COD_CTA
    $txtconsulta .= ",  '"  . $object->getProperty('TMD_COD_OPERAC') . "'  " ;           ## COD_OPERAC  
    $txtconsulta .= ",  '"  . $object->getProperty('TMD_CONCILIADO') . "'  " ;           ## CONCILIADO
    # Si la moneda de la cuenta es dolar
	if($object->getLineProperty('LIC_MONEDA',  $i) eq '1' ){
		$txtconsulta .= ",  '"  . $object->getProperty('COTIZACION')     . "'  " ;           ## COTIZ_MONE
	} else {
		$txtconsulta .= ",  '"  . $object->getProperty('TMD_COTIZ_MONE') . "'  " ;           ## COTIZ_MONE
	}
    $txtconsulta .= ",  'H'  " ;           ## D_H
    $txtconsulta .= ",  "  . $object->getProperty('TMD_EFECTIVO') . " " ;             ## EFECTIVO     
    $txtconsulta .= ",  convert(date,'"  . $object->getProperty('FECHA_EMIS') . "') " ;             ## FECHA   
    $txtconsulta .= ",  convert(date,'"  . $object->getProperty('TMD_FECHA_CONC') . "') " ;         ## FECHA_CONC
    $txtconsulta .= ",  '"  . $object->getProperty('TMD_LEYENDA') . "' " ;            ## LEYENDA
    $txtconsulta .= ",  "  . $object->getLineProperty('LIC_IMPORTE',  $i) . "  " ;    ## MONTO
    $txtconsulta .= ",  '"  . $object->getProperty('N_COMP') . "' " ;                 ## N_COMP
    $txtconsulta .= ",   " . $i ;                                                     ## RENGLON
    $txtconsulta .= ",  "  . $object->getLineProperty('LIC_UNIDADES',  $i)  . " " ;   ## UNIDADES
    $txtconsulta .= ",  '"  . $object->getProperty('TMD_VA_DIRECTO') . "' " ;         ## VA_DIRECTO
    $txtconsulta .= ",  "  . $object->getProperty('TMC_ID_SBA02') . " " ;             ## ID_SBA02      
    $txtconsulta .= ",  "  . $object->getProperty('TMD_CONC_EFTV') . " " ;            ## CONC_EFTV
    $txtconsulta .= ",  '"  . $object->getProperty('TMD_F_CONC_EFT') . "' " ;         ## F_CONC_EFT       
    $txtconsulta .= ",  '"  . $object->getProperty('TMD_COMENTARIO') . "' " ;         ## COMENTARIO
    $txtconsulta .= ",  NULL " ;                                                      ## COMENTARIO_EFT    
    $txtconsulta .= ",  '"  . $object->getProperty('COD_GVA14') . "' " ;              ## COD_GVA14    
    $txtconsulta .= ",  '"  . $object->getProperty('COD_PROVEE') . "' " ;                ## COD_CPA01    
    $txtconsulta .= ",  '"  . $object->getProperty('TMC_TIPO_COD_RELACIONADO') . "' ";   ## TIPO_COD_RELACIONADO    
    # Si la moneda de la cuenta es dolar
	if($object->getLineProperty('LIC_MONEDA',  $i) eq '1' ){
		$txtconsulta .= ",  '1'); "; ## ID_TIPO_COTIZACION    
	} else {
		$txtconsulta .= ",  NULL); "; ## ID_TIPO_COTIZACION    
	}
	$Std::Config::debugging_digikol->ShowOnDebug('gen asiento del HABER: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	if ( $result ) { return $result;}

	# #=========================================================
		# # GENERO ID DE ASIENTO RENGLON DEBE ASTOR
		# #=========================================================		
		# $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . 
											# "SEQUENCE_ASIENTO_SB AS id_asiento_sb_next " ;
		# my $id_asiento_sb_rec     = $query->queryrecord($queryst);
		# my $id_asiento_haber = $id_asiento_sb_rec->{'id_asiento_sb_next'};
		# if (!$id_asiento_haber ) 
			# { return " No se pudo conseguir ID para la tabla ASIENTO_SB ";}
		
		# $Std::Config::debugging_digikol->ShowOnDebug('ID_ASIENTO_SB ( HABER  ) : ' . $id_asiento_haber . " RENGLON " . $i . "--- "  . '<br>');  
		   
		# $txtconsulta   = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_sb; 
		# $txtconsulta  .= "  ([ID_ASIENTO_SB] ,[ID_ASIENTO_COMPROBANTE_SB] ,[NRO_RENGLON_ASIENTO_SB] ";
		# $txtconsulta  .= "    ,[ID_CUENTA],[D_H],[IMPORTE_RENGLON_BASE_SB] ,[IMPORTE_RENGLON_ALTER_SB] ";
		# $txtconsulta  .= "    ,[DESC_LEYENDA],[EDITA_CUENTA], [ID_MONEDA],[ID_TIPO_COTIZACION] ";
		# $txtconsulta  .= "    ,[COTIZACION_MONEDA],[IMPORTE_MONEDA_SB]) ";
		# $txtconsulta  .= " VALUES ("; 
		# $txtconsulta  .= "  "	. $id_asiento_haber . "";
		# $txtconsulta  .= ", "	. $object->getProperty('ID_ASIENTO_COMPROBANTE_SB') . "";
		# $txtconsulta  .= ", " 	. $renglon_h;   #### NRO_RENGLON_ASIENTO_CP ;
		# $txtconsulta  .= ", '" 	. $object->getLineProperty('LIC_ID_CUENTA',  $i) 	. "'";		
		# $txtconsulta  .= ", 'H'";						# <D_H, varchar(1),>
		# $txtconsulta  .= ", "	. $object->getLineProperty('LIC_IMPORTE',  $i) 		. "";
		# $txtconsulta  .= ", "	. $object->getLineProperty('LIC_UNIDADES',  $i) 	. "";
		# $txtconsulta  .= ", '' " ;  	
		# $txtconsulta  .= ", 'S'" ;  	### EDITA_CUENTA	
		# # Si la moneda de la cuenta es dolar
		# if($object->getLineProperty('LIC_MONEDA',  $i) eq '1' )
		# {
			# $txtconsulta  .= ", 2 " ;  		### ID_MONEDA
			# $txtconsulta  .= ", 1 "	;  		### ID_TIPO_COTIZACION
			# $txtconsulta  .= ", " . $object->getProperty('COTIZACION');  			### COTIZACION_MONEDA
			# $txtconsulta  .= ", " . $object->getLineProperty('LIC_UNIDADES',  $i) ; ## IMPORTE_MONEDA_SB
		# } else {
			# $txtconsulta  .= ", NULL " ;  	### ID_MONEDA
			# $txtconsulta  .= ", NULL " ;  	### ID_TIPO_COTIZACION
			# $txtconsulta  .= ", NULL " ;  	### COTIZACION_MONEDA
			# $txtconsulta  .= ", NULL " ;  	### IMPORTE_MONEDA_SB
		# }		
		
		# $txtconsulta  .= " )" ;  	
		# $Std::Config::debugging_digikol->ShowOnDebug('genero asiento haber: ' . $txtconsulta . " --- "  . '<br>');
		# $result = $query->ejecutatran($txtconsulta);
		# if ( $result )	{ return $result;}
			
		# $total_haber 		+= $object->getLineProperty('LIC_IMPORTE',  $i);
		# $total_haber_usd 	+= $object->getLineProperty('LIC_UNIDADES', $i);
		# $renglon_h ++;
		# Genero la actualizacion de SALDO 
		$Std::Config::debugging_digikol->ShowOnDebug('actualizo cuenta HABER: ' 
													. $object->getLineProperty('LIC_COD_CUENTA',  $i). " --- "  . '<br>');

		$txtconsulta  = "UPDATE  " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablates_cuentas;    
		$txtconsulta .= " SET  saldo_a_mo = saldo_a_mo - " . $object->getLineProperty('LIC_IMPORTE',  $i)  ; 
		$txtconsulta .= "   , saldo_a_un  = saldo_a_un  - " . $object->getLineProperty('LIC_UNIDADES',  $i) ; 
		$txtconsulta .= "	, saldo_act  = saldo_act  - " . $object->getLineProperty('LIC_IMPORTE',  $i)  ; 
		$txtconsulta .= " WHERE cod_cta =  '"  . $object->getLineProperty('LIC_COD_CUENTA',  $i) . "'  " ;               ## COD_CTA

		$result = $query->ejecutatran($txtconsulta);
		$Std::Config::debugging_digikol->ShowOnDebug('actualizo cuenta haber RESULT: ' . $result . " "  . '<br>');
		if ( $result ) { return $result;}
  } ### Termina el for del HABER.

  # $Std::Config::debugging_digikol->ShowOnDebug(' haber $$: ' 	. $total_haber 		. " --- "  . '<br>');
  # $Std::Config::debugging_digikol->ShowOnDebug(' haber USD : ' 	. $total_haber_usd 	. " --- "  . '<br>');
  # $Std::Config::debugging_digikol->ShowOnDebug(' debe $$ : ' 	. $total_debe 		. " --- "  . '<br>');
  # $Std::Config::debugging_digikol->ShowOnDebug(' debe USD : ' 	. $total_debe_usd 	. " --- "  . '<br>');
	
  # if ( ! equal($total_debe, $total_haber , 10) ) #: returns true if NUM1 and NUM2 are equal to ACCURACY number of decimal places
  # {
		# return 'El importe del Haber: ' . $total_haber . ' difiere del importe del Debe: ' . $total_debe;
  # }

  # if ( ! equal($total_debe_usd, $total_haber_usd , 10) ) #: returns true if NUM1 and NUM2 are equal to ACCURACY number of decimal places
  # {
		# return 'El importe del Haber en DOL: ' . $total_haber_usd . ' difiere del importe del Debe en DOL : ' . $total_debe_usd;
  # }
  
  return $result;
}

sub actualizoCuotasFAC {
  my $object   = shift;
  #=======================================
  # Cuotas de Facturas
  #=======================================
  my $query       = Std::Query->new( $object->{'CONEXION'} );
  my $result    = "";
  my $queryst      = "";
    
  for ( my $i = 1; $i <= $object->getMaxLine(); $i++) {

    my $v_t_comp     = $object->getLineProperty('L_T_COMP', $i);
    my $v_n_comp    = $object->getLineProperty('L_N_COMP', $i);
    my $v_cod_provee    = $object->getLineProperty('L_COD_PROVEE', $i);
    if ( $v_t_comp  eq 'FAC')
    {
        $queryst  = "  UPDATE " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablacuoasfacturacpa;    
		$queryst  .= " 	SET   ESTADO_VTO = 'PAG', ESTADO_UNIDADES = 'PAG' " ;
        $queryst  .= " WHERE  T_COMP     	= '" 	. $v_t_comp  . "' "
					. " AND N_COMP     		= '"   	. $v_n_comp  . "' "
					. " AND COD_PROVEE   	= '"   	. $v_cod_provee  . "' ";
        $Std::Config::debugging_digikol->ShowOnDebug('UPDATE FACTURAS --> CPA54 > -- : ' . $queryst .  ' <br>');
        $result     = $query->ejecutatran($queryst); 
        if ($result ) {
          return $result; 
        }  
    }      
  } # fin For de comprobantes.
  return $result;
  
}  

sub actualizoComprobantes {
  my $object   = shift;
  #=======================================
  # Cambio el estado de los comprobantes de compra
  #=======================================
  my $query       = Std::Query->new( $object->{'CONEXION'} );
  my $result    = "";
  my $queryst      = "";
  
  my $estado 			= 'CAN';
  my $estado_unidades 	= 'CAN';
  for ( my $i = 1; $i <= $object->getMaxLine(); $i++) {

    my $v_t_comp     	= $object->getLineProperty('L_T_COMP', $i);
    my $v_n_comp    	= $object->getLineProperty('L_N_COMP', $i);
    my $v_cod_provee    = $object->getLineProperty('L_COD_PROVEE', $i);
	if ( $object->getLineProperty('L_T_COMP', $i) eq 'N/C'   || $object->getLineProperty('L_T_COMP', $i) eq 'N/D' 
	   || $object->getLineProperty('L_T_COMP', $i) eq 'PRO'  || $object->getLineProperty('L_T_COMP', $i) eq 'PRC'
	   || $object->getLineProperty('L_T_COMP', $i) eq 'O/P' || $object->getLineProperty('L_T_COMP', $i) eq 'NCI') {
			$estado = 'IMP';
			$estado_unidades = 'IMP';
	}else{
			$estado = 'CAN';
			$estado_unidades = 'CAN';
	}	

	if ( !$object->getProperty('CLAUSULA_PROVEE') && 
			( $object->getProperty('COTIZACION') != $object->getLineProperty('L_COTIZACION_CBTE', $i)))
	{
			$estado_unidades = 'PAG';
	}
	
	$queryst   =" UPDATE  " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobantescpa .   
				"	SET   ESTADO 			= '" . $estado . "',
						  ESTADO_UNIDADES 	= '" . $estado_unidades . "' " ;
    $queryst  .=  " WHERE T_COMP 		= '" 	. $v_t_comp  . "' "
				.   " AND N_COMP     	= '"   	. $v_n_comp  . "' "
				.   " AND COD_PROVEE   	= '"   	. $v_cod_provee  . "' ";
    $Std::Config::debugging_digikol->ShowOnDebug('update CPA04: ' . $queryst .  ' <br>');
    $result     = $query->ejecutatran($queryst); 
    if ($result ) {
      return $result; 
    }
  } # for de comprobantes.
    
  return $result;
  
}  

sub ImputoComprobantes 
{
  my $object  = shift;
  
  my $query       	= Std::Query->new( $object->{'CONEXION'} );
  my $result    	= "";
  my $txtconsulta 	= "";
  my $v_cod_sector 	= "99999"; 
  my $calling_sequence = "  OPCanc.ImputoComprobantes ";
  
  
  my $total_dif_cambio_dcg  = 0.0;
  my $total_dif_cambio_dcp  = 0.0;
  my $v_t_comp          = "";
  my $vtcomp_int	    = "";
  my $n_comp_dif_cambio_dcg	= "D" . substr($object->getProperty('N_COMP'), 1);
  my $n_comp_dif_cambio_dcp	= "D" . substr($object->getProperty('N_COMP'), 1);
  my $n_comp_dif_cambio	= "";
  my $v_id_cpa04_dcp	= "";
  my $v_id_cpa04_dcg	= "";
  my $v_id_cpa04 	 	= "";
  my $hay_difcambio_dcp	= 0;
  my $hay_difcambio_dcg	= 0;

  my $total_dif_cambio_na	= 0.0;
  my $v_id_cpa04			= "";
  my $facaux;
  my $ncaux;

  # Aplico las op a cta
  $result = $object->AplicoCbteCta(); 
  # si se produjo un error no sigo adelante
  if ($result) {
	return $result;
  }
  
  
  # my $redondeo = sprintf("%.2f", $object->getProperty('IMPORTE_TO') - $object->getProperty('IMPORTE_TO_SUM_CBTE'))  ; 
  # my $redondeo_cotiz_cbte = sprintf("%.2f", $object->getProperty('IMPORTE_TO') - $object->getProperty('IMPORTE_TO_SUM_COTIZ_CBTE'))  ; 
  # my $tcbte_a_castigar          = "FAC"; 
  # my $ncbte_a_castigar          = ""; 
  # my $indice_a_castigar         = -1; 
  # my $fecha_vto_a_castigar      = ""; 
  # my $grabar_diff_gen           = "N"; 
  # my $tcomp_diff_gen_a_castigar     = ""; 
  # my $ncomp_diff_dcg_gen_a_castigar = ""; 
  # my $ncomp_diff_dcp_gen_a_castigar = ""; 
  my $total_op_can_apli             = 0.0; 
  
  # $Std::Config::debugging_digikol->ShowOnDebug('---------------- REDONDEO  ---------------- '  . '<br>' );
  # $Std::Config::debugging_digikol->ShowOnDebug('ImputoComp  IMPORTE_TO_SUM_CBTE'	. $object->getProperty('IMPORTE_TO_SUM_CBTE') . '<br>' );
  # $Std::Config::debugging_digikol->ShowOnDebug('ImputoComp  IMPORTE_TO_SUM_COTIZ_CBTE'	. $object->getProperty('IMPORTE_TO_SUM_COTIZ_CBTE') . '<br>' );
  # $Std::Config::debugging_digikol->ShowOnDebug('ImputoComp: IMPORTE_TO OP'			. $object->getProperty('IMPORTE_TO') . '<br>' );
  # $Std::Config::debugging_digikol->ShowOnDebug('ImputoComp: redondeo OP'			. $redondeo . '<br>' );
  # $Std::Config::debugging_digikol->ShowOnDebug('ImputoComp: redondeo COTIZ_CBTE'			. $redondeo_cotiz_cbte . '<br>' );
  # $Std::Config::debugging_digikol->ShowOnDebug('<br>' );
  $object->setProperty('IMPORTE_TO_APPLY'	, $object->getProperty('IMPORTE_TO'));
  $object->setProperty('UNIDADES_APPLY'		, $object->getProperty('UNIDADES'));
  ###$Std::Config::debugging_digikol->ShowOnDebug('ImputoComp: IMPORTE_TO_APPLY OP'			. $object->getProperty('IMPORTE_TO_APPLY') . '<br>' );

  my $fac_ind = 1;
  my $arreglo_fac_imp;
  
  for ( my $i = 1; $i <= $object->getMaxLineOrden(); $i++) 
  {

    $Std::Config::debugging_digikol->ShowOnDebug('<br>' . '---------------- RECORRO COMPROBANTES ---------------- '  . '<br>' );
    $Std::Config::debugging_digikol->ShowOnDebug('ImputoComprobantes: N_COMP '			. $object->getLineProperty('LOR_N_COMP', $i) . '<br>' );
    $Std::Config::debugging_digikol->ShowOnDebug('ImputoComprobantes: T_COMP '			. $object->getLineProperty('LOR_T_COMP', $i) . '<br>' );
    $Std::Config::debugging_digikol->ShowOnDebug('ImputoComprobantes: NCOMP_APLICA '	. $object->getLineProperty('LOR_NCOMP_APLICA', $i) . '<br>' );
    $Std::Config::debugging_digikol->ShowOnDebug('ImputoComprobantes: L_IMPORTE_TO '	. $object->getLineProperty('LOR_IMPORTE_TO', $i). '<br>' );
    $Std::Config::debugging_digikol->ShowOnDebug('ImputoComprobantes: L_IMPORTE_TO_APLI '. $object->getLineProperty('LOR_IMPORTE_TO_APLI', $i). '<br>' );	  
    $Std::Config::debugging_digikol->ShowOnDebug('ImputoComprobantes: L_FECHA_EMIS '	. $object->getLineProperty('LOR_FECHA_EMIS', $i). '<br>' );
	$Std::Config::debugging_digikol->ShowOnDebug('ImputoComprobantes: L_FECHA_VTO '		. $object->getLineProperty('LOR_FECHA_VTO', $i). '<br>' );
	
	##$grabar_diff_gen    = 'N'; 
	my $fecha_emis     	= Std::Fecha->new($object->getLineProperty('LOR_FECHA_EMIS', $i), 'DB'); # modifiqué 20-10-2009
	my $fecha_vto     	= Std::Fecha->new($object->getLineProperty('LOR_FECHA_VTO', $i), 'DB'); # modifiqué 20-10-2009
	

    ###$Std::Config::debugging_digikol->ShowOnDebug('ImputoComprobantes: L_FECHA_EMIS Dia '. $fecha_emis->getDia(). '<br>' );

	##my $fecha_vto    	= $fecha_emis->sumodias('15');
    my $importe_nc_cotizop	= 0.0;
	my $importe_nc_cotiznc	= 0.0;
	my $unidades_nc			= 0.0; 
	my $importe_op_can		= 0.0;
	my $importe_op_can_uni	= 0.0;
	my $importe_fc_can		= 0.0;
	my $diferencia_cambio 	= 0.0;
	my $importe_op_cta      = 0.0;
	my $unidades_op_cta     = 0.0;

	
	if ( $object->getLineProperty('LOR_T_COMP', $i) eq "FAC" ) 
	{
		$facaux = Tango::Factura->new($object->{'CONEXION'}, 	$object->getProperty('id_sucursal'),
																$object->getLineProperty('LOR_T_COMP', $i),
																$object->getLineProperty('LOR_N_COMP', $i),
																$object->getLineProperty('LOR_COD_PROVEE', $i));
																 
		## Genero un array con los datos básicos de las facturas para luego usarlo para corregir las diferencias 
		## de centavos menores
		$arreglo_fac_imp->[$fac_ind]{'N_COMP'} 		=  $object->getLineProperty('LOR_N_COMP', $i);
		$arreglo_fac_imp->[$fac_ind]{'COD_PROVEE'} 	=  $object->getLineProperty('LOR_COD_PROVEE', $i);
		$arreglo_fac_imp->[$fac_ind]{'IMPORTE_TO'} 	=  $facaux->getProperty('IMPORTE_TO');
		$arreglo_fac_imp->[$fac_ind]{'COTIZACION'} 	=  $facaux->getProperty('COTIZACION');
		$arreglo_fac_imp->[$fac_ind]{'UNIDADES'} 	=  $facaux->getProperty('UNIDADES');
		$fac_ind++;
				
	  	# Me tengo que fijar si la FAC tiene alguna NC asociada.
		($importe_nc_cotizop, $importe_nc_cotiznc, $unidades_nc) 	
								= $object->TraigoImpNCasoc($object->getLineProperty('LOR_N_COMP', $i));
		
		($importe_op_cta, $unidades_op_cta) 	= $object->TraigoImpCbteCtaApp($object->getLineProperty('LOR_N_COMP', $i));

		$Std::Config::debugging_digikol->ShowOnDebug('ImputoC: unidades NC  :'		. $unidades_nc			. '<br>' );
		$Std::Config::debugging_digikol->ShowOnDebug('ImputoC: importe_to NC:'		. $importe_nc_cotiznc	. '<br>' );
		$Std::Config::debugging_digikol->ShowOnDebug('ImputoC: importe_to OP CTA :'	. $importe_op_cta		. '<br>' );
		$Std::Config::debugging_digikol->ShowOnDebug('ImputoC: unidades op_cta:'	. $unidades_op_cta		. '<br>' );
		$Std::Config::debugging_digikol->ShowOnDebug('ImputoC: (FAC) LOR_IMPORTE_TO:'	. $object->getLineProperty('LOR_IMPORTE_TO', $i). '<br>' );
		$Std::Config::debugging_digikol->ShowOnDebug('ImputoC: (FAC) LOR_UNIDADES:'		. $object->getLineProperty('LOR_UNIDADES', $i). '<br>' );

	    $importe_op_can    	 = $object->getLineProperty('LOR_IMPORTE_TO', $i)+ $importe_nc_cotiznc 	+ $importe_op_cta  ;
		$importe_op_can_uni  = $object->getLineProperty('LOR_UNIDADES', $i)  + $unidades_nc 		+ $unidades_op_cta  ;		

		$Std::Config::debugging_digikol->ShowOnDebug('ImputoC: importe_op_can en $$ '		. $importe_op_can			. '<br>' );
		$Std::Config::debugging_digikol->ShowOnDebug('ImputoC: importe_op_can_uni en USD '	. $importe_op_can_uni	. '<br>' );
	
		# agregado por temas de aplicacion de OP Cta
		if ( $importe_op_can < 0.0) 
			{   $importe_op_can 		= 0.0;	} 
						
		$importe_fc_can    = 	$object->getLineProperty('LOR_IMPORTE_TO', $i) + $importe_nc_cotiznc + $importe_op_cta ;
		$Std::Config::debugging_digikol->ShowOnDebug('ImputoComprobantes: importe_fc_can '. $importe_fc_can. '<br>' );
		
		
		# agregado por temas de aplicacion de OP Cta
		# if ( $importe_op_can == 0.0) 
		# {
			# $diferencia_cambio = 0.0; 
		# } 
		# else 
		# {
			# if ( $object->getProperty('CLAUSULA_PROVEE'))
			# {
				# my $v1 = $importe_op_can_uni * $object->getProperty('COTIZACION');
				# $Std::Config::debugging_digikol->ShowOnDebug(' CANCELADO EN TC OP '. $v1 . '<br>' );
				# ###my $v2 = sprintf("%.2f", $importe_op_can_uni * $facaux->getProperty('COTIZACION'));
				# my $v2 =  $importe_op_can_uni * $facaux->getProperty('COTIZACION');
				# $Std::Config::debugging_digikol->ShowOnDebug('TC FAC ' . $facaux->getProperty('COTIZACION') . '<br>' );
				# $Std::Config::debugging_digikol->ShowOnDebug('CANCELADO EN TC FAC '. $v2 . '<br>' );
				# ##$diferencia_cambio = int( ($v1 - $v2) * $factor) / $factor; 
				# $diferencia_cambio = sprintf("%.2f", $v1 - $v2) ; 
				# ##$diferencia_cambio =  $v1 - $v2 ; 
				# $Std::Config::debugging_digikol->ShowOnDebug('Diferencia_cambio '. $diferencia_cambio . '<br>' );
			# }else {
				# $diferencia_cambio = sprintf("%.2f",$importe_op_can - $importe_fc_can);
			# }	
        # }
		###$Std::Config::debugging_digikol->ShowOnDebug('FECHA VTO --> '  .   $fecha_vto->getFecha('DB') . '<br>');
	   $Std::Config::debugging_digikol->ShowOnDebug('ImputoComprobantes: importe_op_can antes del if  '. $importe_op_can. '<br>' );
       if ( $importe_op_can == 0.00 ) 
	   {
		   $Std::Config::debugging_digikol->ShowOnDebug('NO Grabo en CPA05 por importe_op_can = CERO <br>');
	   } 
	   elsif ( $importe_op_can_uni == 0 && $object->getProperty('CLAUSULA_PROVEE'))
	   {
			$Std::Config::debugging_digikol->ShowOnDebug('NO Grabo en CPA05 por importe_op_can_uni = CERO (' 
														. $importe_op_can_uni . ") --- "  . '<br>');
	   }												
	   else 
	   { 
			$Std::Config::debugging_digikol->ShowOnDebug('ImputoComprobantes: importe_op_can en el else   '. $importe_op_can. '<br>' );
			if ( $object->getProperty('MON_CTE') eq '0' )
			###if ( $object->getProperty('CLAUSULA_PROVEE') )
			{
				$importe_op_can = sprintf("%.2f", $importe_op_can_uni * $object->getProperty('COTIZACION'));
			}
			# if ($object->getProperty('IMPORTE_TO_APPLY') < $importe_op_can ) {
				# #$diferencia_cambio	= $object->getProperty('IMPORTE_TO_APPLY') - $importe_op_can;
				# $importe_op_can		= $object->getProperty('IMPORTE_TO_APPLY');
				# $object->setProperty('IMPORTE_TO_APPLY', 0.0);
					
			# } else {
				
				
				# $object->setProperty('IMPORTE_TO_APPLY', $object->getProperty('IMPORTE_TO_APPLY') - $importe_op_can);
			# }
			# $Std::Config::debugging_digikol->ShowOnDebug('--------- IMPORTE_TO_APPLY: '         .
			##												($object->getProperty('IMPORTE_TO_APPLY'))           . '<br>');  
			
			$Std::Config::debugging_digikol->ShowOnDebug('--------- importe_op_can: ' . $importe_op_can            . '<br>');  
			if ( $importe_op_can > 0.00 ) 
			{
				$txtconsulta =  " INSERT INTO " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobimputaciones ;
				$txtconsulta .= "     ([FILLER] ,[COD_PROVEE] ,[FECHA_VTO] ,[F_COMP_CAN] , ";
				$txtconsulta .= "		 [IMPORT_CAN],[IMPORT_VTO] ,[N_COMP_CAN] ,";
				$txtconsulta .= "     [N_COMP_FAC] ,[T_COMP_CAN] ,[T_COMP_FAC] , [IMPORTE_CANCELADO_UNIDADES], " ;
				$txtconsulta .= "     [IMPORTE_VENCIMIENTO_UNIDADES] ,[ID_CPA04_CANCELADO] ,[ID_CPA04] ,[ID_CPA04_OP] ) " ;
				$txtconsulta .= " VALUES ( ";
				$txtconsulta .= "'"   		.   $object->getProperty('FILLER') . "'";  
				$txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_COD_PROVEE', $i) . "' ";		#PROVEEDOR
				$txtconsulta .= " , convert(date,'"   	.   $fecha_vto->getFecha('DB'). "') ";				#FECHA_VTO .
				$txtconsulta .= " , convert(date,'"   	.   $object->getProperty('FECHA_EMIS'). "') ";		#FECHA_CAN - Fecha de la op
				$txtconsulta .= " , "   	.   $importe_op_can . " ";		  								#IMPORT_CAN
				$txtconsulta .= " , "   	.   $object->getLineProperty('LOR_IMPORTE_TO', $i) . " ";		#IMPORT_VTO
				$txtconsulta .= " , '"  	.   $object->getProperty('N_COMP') . "' ";						#N_COMP_CAN
				$txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_N_COMP', $i) . "'";		  	#N_COMP_FAC
				$txtconsulta .= " , '"  	.   $object->getProperty('T_COMP') . "'";						#T_COMP_CAN
				$txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_T_COMP', $i) . "' ";		#T_COMP_FAC
				$txtconsulta .= " , "   	.   $importe_op_can_uni . " ";								#IMPORTE_CANCELADO_UNIDADES
				$txtconsulta .= " , "   	.   $facaux->getProperty('UNIDADES') . " ";					#IMPORTE_VENCIMIENTO_UNIDADES
				$txtconsulta .= " , "  		.   $object->getProperty('ID_CPA04') . " ";					#ID_CPA04_CANCELADO
				$txtconsulta .= " , "   	.   $facaux->getProperty('ID_CPA04') . " ";		  			#ID_CPA04
				$txtconsulta .= " , "   	.   $object->getProperty('ID_CPA04') . " );";		  		#ID_CPA04_OP
			
				$Std::Config::debugging_digikol->ShowOnDebug('  FAC -------  Grabo CPA05 : <br>' . $txtconsulta . " --- "  . '<br>');
				$result = $query->ejecutatran($txtconsulta);
				if ($result) 
					{ return $result; }
			   
				#=======================================
				# Grabo en la tabla de historial!!!. CPA_HISTORIAL_CUENTAS_CORRIENTES.
				#=======================================
				$txtconsulta =  " INSERT INTO " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablahistorial_cc ;      
				$txtconsulta .= "   ([FILLER],[FECHA_VENCIMIENTO] ,[FECHA_COMP_CAN]
								 ,[IMPORTE_VENCIMIENTO],[IMPORTE_CANCELADO] ,[COD_PROVEE]
								 ,[N_COMP],[N_COMP_CAN] ,[T_COMP] ,[T_COMP_CAN]
								 ,[IMPORTE_CANCELADO_UNIDADES],[IMPORTE_VENCIMIENTO_UNIDADES] ,[ID_CPA04]
								 ,[ID_CPA04_CANCELADO],[ORIGEN] ,[OPERACION] ,[FECHA]
								 ,[USUARIO] ,[TERMINAL] ) ";
				$txtconsulta .= " VALUES ( ";
				$txtconsulta .= "'"   	.   $object->getProperty('FILLER') . "'";  
				$txtconsulta .= " , convert(date,'"   	.   $fecha_vto->getFecha('DB'). "') ";         	#FECHA_VTO .
				$txtconsulta .= " , convert(date,'"   	.   $object->getProperty('FECHA_EMIS'). "') ";	#FECHA_CAN - Fecha de la op
				$txtconsulta .= " , "   	.   $object->getLineProperty('LOR_IMPORTE_TO', $i) . " ";  	#IMPORT_VTO - Importe de la Factura
				$txtconsulta .= " , "   	.   $importe_op_can . " ";      							#IMPORT_CAN importe del comprobante acc.
				$txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_COD_PROVEE', $i) . "' ";  #PROVEEDOR
				$txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_N_COMP', $i). "'";    	#N_COMP_FAC
				$txtconsulta .= " , '"   	.   $object->getProperty('N_COMP') . "' ";      			#N_COMP_CAN
				$txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_T_COMP', $i) . "' ";  	#T_COMP_FAC
				$txtconsulta .= " , '"   	.   $object->getProperty('T_COMP') . "'";        			#T_COMP_CAN
				$txtconsulta .= " , "   	.   $importe_op_can_uni . " ";								#IMPORTE_CANCELADO_UNIDADES
				$txtconsulta .= " , "   	.  $facaux->getProperty('UNIDADES') . " ";					#IMPORTE_VENCIMIENTO_UNIDADES
				$txtconsulta .= " , "   	.   $facaux->getProperty('ID_CPA04') . " ";  				#ID_CPA04
				$txtconsulta .= " , "   	.   $object->getProperty('ID_CPA04') . " ";			  		# ID_CPA04_CANCELADO
				$txtconsulta .= " , 'Pagos' ";			  												# ORIGEN
				$txtconsulta .= " , 'A' ";			  													# OPERACION
				$txtconsulta .= " , getdate() ";			  											# FECHA
				$txtconsulta .= ", '"   	.   $object->getProperty('USUARIO') . "'";
				$txtconsulta .= ", '"   	.   $object->getProperty('TERMINAL') . "' );";
			
				$result = $query->ejecutatran($txtconsulta);
				if ($result) 
					{ return $result; }
				#ID_CPA04_OP
				$Std::Config::debugging_digikol->ShowOnDebug(' Grabo en historial X FAC!!  CC :<br> ' . $txtconsulta . " --- "  . '<br>');
					
				
		}
	   } 
	  ### Termina la imputacion de la factura.     
    }
	elsif ( $object->getLineProperty('LOR_T_COMP', $i) eq "N/C" or $object->getLineProperty('LOR_T_COMP', $i) eq "NCI"
		or $object->getLineProperty('LOR_T_COMP', $i) eq "N/D") 													  
	{
		$Std::Config::debugging_digikol->ShowOnDebug('Imputacon N/C : ' 
	                         . $object->getLineProperty('LOR_N_COMP', $i) 
							 . ' aplica:  ' . $object->getLineProperty('LOR_NCOMP_APLICA', $i)  . ' <br>');

	    $ncaux = Tango::NC->new($object->{'CONEXION'},  	 	 $object->getProperty('id_sucursal'),
																 $object->getLineProperty('LOR_T_COMP', $i),
																 $object->getLineProperty('LOR_N_COMP', $i),
																 $object->getLineProperty('LOR_COD_PROVEE', $i));
																 
	    $facaux = Tango::Factura->new($object->{'CONEXION'},  	 $object->getProperty('id_sucursal'),
																 $object->getLineProperty('LOR_TCOMP_APLICA', $i),
																 $object->getLineProperty('LOR_NCOMP_APLICA', $i),
																 $object->getLineProperty('LOR_COD_PROVEE', $i));
		my $fecha_vto_apli     	= Std::Fecha->new($facaux->getProperty('FECHA_VTO'), 'DB'); 														 
		
		my $doc_apliaux;
		
		if ( $object->getLineProperty('LOR_T_COMP', $i) eq "N/D")
		{
			$doc_apliaux = Tango::ND->new($object->{'CONEXION'}, $object->getProperty('id_sucursal'),
																 $object->getLineProperty('LOR_T_COMP', $i),
																 $object->getLineProperty('LOR_N_COMP', $i),
																 $object->getLineProperty('LOR_COD_PROVEE', $i));
		}else {														 
			$doc_apliaux = Tango::NC->new($object->{'CONEXION'}, $object->getProperty('id_sucursal'),
																	$object->getLineProperty('LOR_T_COMP', $i),
																 $object->getLineProperty('LOR_N_COMP', $i),
																 $object->getLineProperty('LOR_COD_PROVEE', $i));
		}														 
      		
		
		$Std::Config::debugging_digikol->ShowOnDebug('FECHA VTO APLI --> '  .   $facaux->getProperty('FECHA_VTO') . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('FECHA VTO APLI --> '  .   $fecha_vto_apli->getFecha('DB') . '<br>');		 
																 
		# if ( $object->getProperty('CLAUSULA_PROVEE'))
		# {
				# ###$Std::Config::debugging_digikol->ShowOnDebug('ImputoComprobantes: CANCELADO EN TC OP '. $v1 . '<br>' );
				# my $v2 = sprintf("%.2f",  $ncaux->getProperty('UNIDADES') * $facaux->getProperty('COTIZACION'));
				# $Std::Config::debugging_digikol->ShowOnDebug('ImputoComprobantes: TC FAC ' . $facaux->getProperty('COTIZACION') . '<br>' );
				# $Std::Config::debugging_digikol->ShowOnDebug('ImputoComprobantes: CANCELADO EN TC FAC '. $v2 . '<br>' );
				# $Std::Config::debugging_digikol->ShowOnDebug('ImputoComprobantes: CANCELADO EN TC NC '.$ncaux->getProperty('IMPORTE_TO') . '<br>' );
				# ##$diferencia_cambio = int( ($v1 - $v2) * $factor) / $factor; 
				# $diferencia_cambio = sprintf("%.2f", $ncaux->getProperty('IMPORTE_TO')  - $v2) ; 
				# $Std::Config::debugging_digikol->ShowOnDebug('ImputoComprobantes: diferencia_cambio '. $diferencia_cambio . '<br>' );
		# }														 
	 
	  $txtconsulta =  " INSERT INTO " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobimputaciones ;
      $txtconsulta .= "     ([FILLER] ,[COD_PROVEE] ,[FECHA_VTO] ,[F_COMP_CAN] , ";
      $txtconsulta .= "       [IMPORT_CAN],[IMPORT_VTO] ,[N_COMP_CAN] ,";
      $txtconsulta .= "     [N_COMP_FAC] ,[T_COMP_CAN] ,[T_COMP_FAC] , [IMPORTE_CANCELADO_UNIDADES], " ;
	  $txtconsulta .= "     [IMPORTE_VENCIMIENTO_UNIDADES] ,[ID_CPA04_CANCELADO] ,[ID_CPA04] ,[ID_CPA04_OP] ) " ;
      $txtconsulta .= " VALUES ( ";
      $txtconsulta .= "'"   	.   $object->getProperty('FILLER') . "'";  
      $txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_COD_PROVEE', $i) . "' ";    	#PROVEEDOR
      $txtconsulta .= " , '"   	.   $fecha_vto_apli->getFecha('DB'). "' ";               		#FECHA_VTO .
      $txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_FECHA_EMIS', $i). "' ";     	#FECHA_CAN - Fecha de la op
      $txtconsulta .= " , "   	.   $object->getLineProperty('LOR_IMPORTE_TO', $i) . " ";      	#IMPORT_CAN importe del comprobante acc.
      $txtconsulta .= " , "   	.   $facaux->getProperty('IMPORTE_TO'). " ";  					#IMPORT_VTO - Importe de la Factura
      $txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_N_COMP', $i) . "' ";      	#N_COMP_CAN
      $txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_NCOMP_APLICA', $i). "'";    	#N_COMP_FAC
      $txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_T_COMP', $i) . "'";        	#T_COMP_CAN
      $txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_TCOMP_APLICA', $i) . "' ";  	#T_COMP_FAC
	  $txtconsulta .= " , "   	.   $doc_apliaux->getProperty('UNIDADES')	. " ";						#IMPORTE_CANCELADO_UNIDADES
	  $txtconsulta .= " , "   	. 	$facaux->getProperty('UNIDADES') . " ";						#IMPORTE_VENCIMIENTO_UNIDADES
	  $txtconsulta .= " , "  	.   $doc_apliaux->getProperty('ID_CPA04') . " ";						#ID_CPA04_CANCELADO
	  $txtconsulta .= " , "   	.   $facaux->getProperty('ID_CPA04') . " ";		  				#ID_CPA04
	  $txtconsulta .= " , "   	.   $object->getProperty('ID_CPA04') . " );";		  			#ID_CPA04_OP
      $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . ' x NC!!!! Grabo en CPA05 : <br>' . $txtconsulta . " --- "  . '<br>');
      
      $result = $query->ejecutatran($txtconsulta);
	  if ($result)
		{ return $result; }
	  
	  #=======================================
	  # Grabo en la tabla de historial!!!. CPA_HISTORIAL_CUENTAS_CORRIENTES.
	  #=======================================
	  $txtconsulta =  " INSERT INTO " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablahistorial_cc ;      
	  $txtconsulta .= "   ([FILLER],[FECHA_VENCIMIENTO] ,[FECHA_COMP_CAN]
							 ,[IMPORTE_VENCIMIENTO],[IMPORTE_CANCELADO] ,[COD_PROVEE]
							 ,[N_COMP],[N_COMP_CAN] ,[T_COMP] ,[T_COMP_CAN]
							 ,[IMPORTE_CANCELADO_UNIDADES],[IMPORTE_VENCIMIENTO_UNIDADES] ,[ID_CPA04]
							 ,[ID_CPA04_CANCELADO],[ORIGEN] ,[OPERACION] ,[FECHA]
							 ,[USUARIO] ,[TERMINAL] ) ";
		$txtconsulta .= " VALUES ( ";
		$txtconsulta .= "'"   .   $object->getProperty('FILLER') . "'";  
		$txtconsulta .= " , '".   $fecha_vto_apli->getFecha('DB') . "' ";  			       	#FECHA_VTO .
		$txtconsulta .= " , '".   $object->getLineProperty('LOR_FECHA_EMIS', $i)  . "' ";	#FECHA_CAN - Fecha de la op
		$txtconsulta .= " , " .   $facaux->getProperty('IMPORTE_TO') 			 . " ";#IMPORT_VTO - Importe de la Factura
		$txtconsulta .= " , " .   $object->getLineProperty('LOR_IMPORTE_TO', $i) . " ";  	#IMPORT_CAN importe del comprobante acc.
		$txtconsulta .= " , '".   $object->getLineProperty('LOR_COD_PROVEE', $i) . "' ";    #PROVEEDOR
		$txtconsulta .= " , '".   $object->getLineProperty('LOR_NCOMP_APLICA', $i). "'";    #N_COMP_FAC
		$txtconsulta .= " , '".   $object->getLineProperty('LOR_N_COMP', $i) . "' ";      	#N_COMP_CAN
		$txtconsulta .= " , '".   $object->getLineProperty('LOR_TCOMP_APLICA', $i) . "' ";  #T_COMP_FAC
		$txtconsulta .= " , '".   $object->getLineProperty('LOR_T_COMP', $i) . "'";        	#T_COMP_CAN
		$txtconsulta .= " , " .   $doc_apliaux->getProperty('UNIDADES') . " ";					#IMPORTE_CANCELADO_UNIDADES
		$txtconsulta .= " , " .   $facaux->getProperty('UNIDADES'). " ";					#IMPORTE_VENCIMIENTO_UNIDADES
		$txtconsulta .= " , " .   $facaux->getProperty('ID_CPA04') . " ";  					#ID_CPA04
		$txtconsulta .= " , " .   $doc_apliaux->getProperty('ID_CPA04') . " ";			  		# ID_CPA04_CANCELADO
		$txtconsulta .= " , 'Pagos' ";			  											# ORIGEN
		$txtconsulta .= " , 'A' ";			  												# OPERACION
		$txtconsulta .= " , getdate() ";			  										# FECHA
		$txtconsulta .= ", '"   	.   $object->getProperty('USUARIO') . "'";				# USUARIO
		$txtconsulta .= ", '"   	.   $object->getProperty('TERMINAL') . "' );";			# TERMINAL
		
		$Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . 'Grabo en Historial x NC!!!!! CC : ' . $txtconsulta . " --- "  . '<br>');
      
		$result = $query->ejecutatran($txtconsulta);	
		
		 if ($result) 
			{	return $result; }
		
		#=======================================
		# Grabo diferencia de cambio
		#=======================================
		# $Std::Config::debugging_digikol->ShowOnDebug('CLAUSULA : ' . $object->getProperty('CLAUSULA_PROVEE') . " --- "  . '<br>');
		# $Std::Config::debugging_digikol->ShowOnDebug('Genero Imputacion diferencia_cambio : ' . $diferencia_cambio . " --- "  . '<br>');

			# if (    ( $diferencia_cambio > 0.0 || $diferencia_cambio < 0.0 )) 
			# {
				# my $v_t_comp 	 = "";
				# my $vtcomp_int 	 = "";
				# my $tipo_asiento = "";

				# if ( $diferencia_cambio >  0 ) {
							# $v_t_comp = 'DCP';
							# $vtcomp_int	= 'DP';
							# $total_dif_cambio_dcp  = $total_dif_cambio_dcp + $diferencia_cambio ;
							# $n_comp_dif_cambio     = $n_comp_dif_cambio_dcp; 
							
							# if ( !$hay_difcambio_dcp)
							# {
								# my $queryst 		= " SELECT NEXT VALUE FOR " . 
										# $object->getProperty('sucursal_dblink') . 
										# "SEQUENCE_CPA04 AS id_cpa04_next " ;
								# my $idcpa04_rec     = $query->queryrecord($queryst);
								# $v_id_cpa04_dcp = $idcpa04_rec->{'id_cpa04_next'};	
								# $hay_difcambio_dcp = 1;
							# }
							# $v_id_cpa04 = $v_id_cpa04_dcp;	
				  # } else {
							# $v_t_comp = 'DCG';
							# $vtcomp_int	= 'CP';
							# $diferencia_cambio = $diferencia_cambio  * -1; 
							# $total_dif_cambio_dcg  = $total_dif_cambio_dcg + $diferencia_cambio ;
							# $n_comp_dif_cambio     = $n_comp_dif_cambio_dcg; 
							
							# if ( !$hay_difcambio_dcg)
							# {
								# my $queryst 		= " SELECT NEXT VALUE FOR " . 
									# $object->getProperty('sucursal_dblink') . 
									# "SEQUENCE_CPA04 AS id_cpa04_next " ;
								# my $idcpa04_rec     = $query->queryrecord($queryst);
								# $v_id_cpa04_dcg = $idcpa04_rec->{'id_cpa04_next'};	
								# $hay_difcambio_dcg = 1;
							# }
							# $v_id_cpa04 = $v_id_cpa04_dcg;	
				  # }		
			
			# my $fecha_vto     	= Std::Fecha->new($object->getLineProperty('L_FECHA_VTO'), 'DB');													 													 
			# ### Pregunto si ya existe una Dif De cambio para esa factura y del mismo tipo
			# $txtconsulta =  " SELECT 1 as existe ";
			# $txtconsulta .= " FROM " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobimputaciones ;
			# $txtconsulta .= " WHERE T_COMP_CAN = '" .  $v_t_comp 			. "' "; 
			# $txtconsulta .= "   AND N_COMP_CAN = '" .  $n_comp_dif_cambio 	. "' "; 
			# $txtconsulta .= "   AND N_COMP_FAC = '" .   $object->getLineProperty('LOR_NCOMP_APLICA', $i) 	. "'";
			# $txtconsulta .= "   AND COD_PROVEE = '" .  $object->getLineProperty('LOR_COD_PROVEE', $i) 		. "' ";
			# my $df_rec   = $query->queryrecord($txtconsulta);	
			# if ( $df_rec->{'existe'})
			# {
				# ## Actualizo el valor de la imputación a esa factura!!!. 
				# $txtconsulta =  " UPDATE " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobimputaciones ;
				# $txtconsulta .= " SET IMPORT_CAN = IMPORT_CAN + " . $diferencia_cambio ;
				# $txtconsulta .= " WHERE T_COMP_CAN = '" .  $v_t_comp 			. "' "; 
				# $txtconsulta .= "   AND N_COMP_CAN = '" .  $n_comp_dif_cambio 	. "' "; 
				# $txtconsulta .= "   AND N_COMP_FAC = '" .  $object->getLineProperty('LOR_NCOMP_APLICA', $i) 	. "'";
				# $txtconsulta .= "   AND COD_PROVEE = '" .  $object->getLineProperty('LOR_COD_PROVEE', $i) 		. "' ";
						
				# $Std::Config::debugging_digikol->ShowOnDebug('Grabo en CPA05  UPDATE DIFERENCIA DE CAMBIO : ' 
															# . $txtconsulta . " --- "  . '<br>');
				# $result = $query->ejecutatran($txtconsulta);	
						
				# $txtconsulta =  " UPDATE "  .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablahistorial_cc ;    
				# $txtconsulta .= " SET IMPORTE_CANCELADO = IMPORTE_CANCELADO + " . $diferencia_cambio ;
				# $txtconsulta .= " WHERE T_COMP_CAN = '" .  $v_t_comp 			. "' "; 
				# $txtconsulta .= "   AND N_COMP_CAN = '" .  $n_comp_dif_cambio 	. "' "; 
				# $txtconsulta .= "   AND N_COMP = '" 	.  $object->getLineProperty('LOR_NCOMP_APLICA', $i) 	. "'";
				# $txtconsulta .= "   AND T_COMP = '" 	.  $object->getLineProperty('LOR_TCOMP_APLICA', $i) 	. "'";
				# $txtconsulta .= "   AND COD_PROVEE = '" .  $object->getLineProperty('LOR_COD_PROVEE', $i) 		. "' ";
						
				# $Std::Config::debugging_digikol->ShowOnDebug('Grabo en tabla historial  UPDATE DIFERENCIA DE CAMBIO : ' 
															# . $txtconsulta . " --- "  . '<br>');
				# $result = $query->ejecutatran($txtconsulta);	
						
			# } else 
			# {				
			
				# # # IMPUTO EL COMPROBANTE
				# $txtconsulta =  " INSERT INTO " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobimputaciones ;
				# $txtconsulta .= "     ([FILLER] ,[COD_PROVEE] ,[FECHA_VTO] ,[F_COMP_CAN] , ";
				# $txtconsulta .= "       [IMPORT_CAN],[IMPORT_VTO] ,[N_COMP_CAN] ,";
				# $txtconsulta .= "     [N_COMP_FAC] ,[T_COMP_CAN] ,[T_COMP_FAC] , [IMPORTE_CANCELADO_UNIDADES], " ;
				# $txtconsulta .= "     [IMPORTE_VENCIMIENTO_UNIDADES] ,[ID_CPA04_CANCELADO] ,[ID_CPA04] ,[ID_CPA04_OP] ) " ;
				# $txtconsulta .= " VALUES ( ";
				# $txtconsulta .= "'"   		.   $object->getProperty('FILLER') . "'";  
				# $txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_COD_PROVEE', $i) . "' ";     	#PROVEEDOR
				# $txtconsulta .= " , '"   	.   $fecha_vto_apli->getFecha('DB'). "' ";                  	#FECHA_VTO .
				# $txtconsulta .= " , '"   	.   $object->getProperty('FECHA_EMIS'). "' ";          			#FECHA_CAN - Fecha de la op
				# $txtconsulta .= " , "   	.   $diferencia_cambio . " ";        							#IMPORT_CAN
				# $txtconsulta .= " , "   	.   $facaux->getProperty('IMPORTE_TO') . " ";      				#IMPORT_VTO
				# $txtconsulta .= " , '"  	.   $n_comp_dif_cambio. "' ";            			            #N_COMP_CAN
				# $txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_NCOMP_APLICA', $i) . "'";   	#N_COMP_FAC
				# $txtconsulta .= " , '"  	.   $v_t_comp . "'";            			                    #T_COMP_CAN
				# $txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_TCOMP_APLICA', $i) . "' ";    #T_COMP_FAC
				# $txtconsulta .= " , 0.000 ";		  														#IMPORTE_CANCELADO_UNIDADES
				# $txtconsulta .= " , "   	.   $facaux->getProperty('UNIDADES') . " ";						#IMPORTE_VENCIMIENTO_UNIDADES
				# $txtconsulta .= " , "  		.   $v_id_cpa04 . " ";											#ID_CPA04_CANCELADO
				# $txtconsulta .= " , "   	.   $facaux->getProperty('ID_CPA04') . " "; 	 				#ID_CPA04
				# $txtconsulta .= " , NULL );";		  				#ID_CPA04_OP
				# $Std::Config::debugging_digikol->ShowOnDebug('Grabo en CPA05  LA DIFERENCIA DE CAMBIO : ' 
														# . $txtconsulta . " --- "  . '<br>');
				# $result = $query->ejecutatran($txtconsulta);	

				# #=======================================
				# # Grabo en la tabla de historial!!!. CPA_HISTORIAL_CUENTAS_CORRIENTES.
				# #=======================================
				# $txtconsulta =  " INSERT INTO " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablahistorial_cc ;      
				# $txtconsulta .= "   ([FILLER],[FECHA_VENCIMIENTO] ,[FECHA_COMP_CAN]
									 # ,[IMPORTE_VENCIMIENTO],[IMPORTE_CANCELADO] ,[COD_PROVEE]
									 # ,[N_COMP],[N_COMP_CAN] ,[T_COMP] ,[T_COMP_CAN]
									 # ,[IMPORTE_CANCELADO_UNIDADES],[IMPORTE_VENCIMIENTO_UNIDADES] ,[ID_CPA04]
									 # ,[ID_CPA04_CANCELADO],[ORIGEN] ,[OPERACION] ,[FECHA]
									 # ,[USUARIO] ,[TERMINAL] ) ";
				# $txtconsulta .= " VALUES ( ";
				# $txtconsulta .= "'"   	.   $object->getProperty('FILLER') . "'";  
				# $txtconsulta .= " , convert(date,'"   	.   $fecha_vto_apli->getFecha('DB'). "') ";         		#FECHA_VTO .
				# $txtconsulta .= " , convert(date,'"   	.   $object->getProperty('FECHA_EMIS'). "') ";	   	#FECHA_CAN - Fecha de la op
				# $txtconsulta .= " , "   	.   $facaux->getProperty('IMPORTE_TO') . " ";  		#IMPORT_VTO - Importe de la Factura
				# $txtconsulta .= " , "   	.   $diferencia_cambio . " ";      								#IMPORT_CAN importe del comprobante acc.
				# $txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_COD_PROVEE', $i) . "' ";    	#PROVEEDOR
				# $txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_NCOMP_APLICA', $i). "'";     	#N_COMP_FAC
				# $txtconsulta .= " , '"   	.   $n_comp_dif_cambio. "' ";      								#N_COMP_CAN
				# $txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_TCOMP_APLICA', $i) . "' ";  	#T_COMP_FAC
				# $txtconsulta .= " , '"   	.   $v_t_comp . "'";        									#T_COMP_CAN
				# $txtconsulta .= " , 0.00 ";																	#IMPORTE_CANCELADO_UNIDADES
				# $txtconsulta .= " , "   	.   $facaux->getProperty('UNIDADES') . " ";						#IMPORTE_VENCIMIENTO_UNIDADES
				# $txtconsulta .= " , "   	.   $facaux->getProperty('ID_CPA04') . " ";  					#ID_CPA04
				# $txtconsulta .= " , "   	.   $v_id_cpa04 . " ";			  								# ID_CPA04_CANCELADO
				# $txtconsulta .= " , 'Ajuste Diferencia de Cambio' ";			  							# ORIGEN
				# $txtconsulta .= " , 'A' ";			  														# OPERACION
				# $txtconsulta .= " , getdate() ";			  												# FECHA
				# $txtconsulta .= ", '"   	.   $object->getProperty('USUARIO') . "'";
				# $txtconsulta .= ", '"   	.   $object->getProperty('TERMINAL') . "' );";
				
				# $result = $query->ejecutatran($txtconsulta);
			# }	
			
		
	}			
	### Termina Imputacion NC   
	elsif ( $object->getLineProperty('LOR_T_COMP', $i) eq "PRO" or 
             $object->getLineProperty('LOR_T_COMP', $i) eq "PRC" or 
             $object->getLineProperty('LOR_T_COMP', $i) eq "O/P" 
             ) 
	 {
			$Std::Config::debugging_digikol->ShowOnDebug('Imputacion en imputaciones : ' . 
								$object->getLineProperty('LOR_T_COMP', $i) . " ". $object->getLineProperty('LOR_N_COMP', $i). '<br>' );
													   
			my $tipo_fac = "";
			my $nro_fac  = "";
			#my $df		 = 0.0;
												   
													   
			my $cbtecpaaux = Tango::Cbte_CPA->new($object->{'CONEXION'},  $object->getProperty('id_sucursal'),
																 $object->getLineProperty('LOR_T_COMP', $i),
																 $object->getLineProperty('LOR_N_COMP', $i),
																 $object->getLineProperty('LOR_COD_PROVEE', $i));										   
			for ( my $app = 1; $app <= $object->getMaxLineAppCbte(); $app++)  
			{

                  $Std::Config::debugging_digikol->ShowOnDebug('---------------- RECORRO IMPUTACIONES PRO-PRC-OP Cta  ---------------- '  . '<br>' );
			      $Std::Config::debugging_digikol->ShowOnDebug('IMP COMP: ' . $object->getLineProperty('LOR_T_COMP', $i) 
		                                                     . ' ASOCIADO: ' . $object->getLineProperty('AC_NRO_COMP', $app) . '<br>');
															 
															 
			      if (   $object->getLineProperty('LOR_N_COMP', $i) eq $object->getLineProperty('AC_NRO_COMP', $app) 
				     and $object->getLineProperty('LOR_T_COMP', $i) eq $object->getLineProperty('AC_T_COMP', $app) ) 
				  {

					  $tipo_fac = $object->getLineProperty('AC_T_COMP_APLIC', $app);
					  $nro_fac  = $object->getLineProperty('AC_NRO_COMP_APLIC', $app);	
					  
					  $Std::Config::debugging_digikol->ShowOnDebug('tipo_fac --> '  . $tipo_fac 	. '<br>');
					  $Std::Config::debugging_digikol->ShowOnDebug('nro_fac --> '    . $nro_fac 		. '<br>');
					  
					  my $facaux = Tango::Factura->new($object->{'CONEXION'},  $object->getProperty('id_sucursal'),
																 $tipo_fac,
																 $nro_fac,
																 $object->getLineProperty('LOR_COD_PROVEE', $i));

					  my $fecha_vto_apli     	= Std::Fecha->new($object->getLineProperty('AC_FECHA_VTO_APLIC', $app), 'DB');
					  my $importe_pesos_fac = sprintf("%.2f", $object->getLineProperty('AC_UNIDADES', $app) *
													$facaux->getProperty('COTIZACION'));
					  # if ( 	$facaux->getProperty('MON_CTE') eq 0 )
					  # {		
						# if ( $object->getLineProperty('AC_IMPORTE', $app) != $importe_pesos_fac )
						# {
								# $df = sprintf("%.2f", $object->getLineProperty('AC_IMPORTE', $app) - $importe_pesos_fac) ;
								# # $df = $object->getLineProperty('AC_IMPORTE', $app) - 
												# # sprintf("%.2f", $object->getLineProperty('AC_UNIDADES', $app) *
														# # $facaux->getProperty('COTIZACION')) ;
								
										
						# } else {
								# $df = 0;
						# }		
					  # }			
					  $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . ' AC_IMPORTE : ' . $object->getLineProperty('AC_IMPORTE', $app). " --- "  . '<br>');
					  $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . ' AC_UNI en PESOS COT FAC : ' . $importe_pesos_fac . " --- "  . '<br>');
					  ### $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . ' DIF en OPs : ' . $df . " --- "  . '<br>');
					 			  
					  $txtconsulta =  " INSERT INTO " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobimputaciones ;
					  $txtconsulta .= "     ([FILLER] ,[COD_PROVEE] ,[FECHA_VTO] ,[F_COMP_CAN] , ";
					  $txtconsulta .= "       [IMPORT_CAN],[IMPORT_VTO] ,[N_COMP_CAN] ,";
					  $txtconsulta .= "     [N_COMP_FAC] ,[T_COMP_CAN] ,[T_COMP_FAC] , [IMPORTE_CANCELADO_UNIDADES], " ;
					  $txtconsulta .= "     [IMPORTE_VENCIMIENTO_UNIDADES] ,[ID_CPA04_CANCELADO] ,[ID_CPA04] ,[ID_CPA04_OP] ) " ;
					  $txtconsulta .= " VALUES ( ";
					  $txtconsulta .= "'"   	.   $object->getProperty('FILLER') . "'";  
					  $txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_COD_PROVEE', $i) . "' ";    	#PROVEEDOR
					  $txtconsulta .= " , '"   	.   $fecha_vto_apli->getFecha('DB'). "' ";               		#FECHA_VTO .
					  $txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_FECHA_EMIS', $i). "' ";     	#FECHA_CAN - Fecha de la op
					  $txtconsulta .= " , "   	.   $object->getLineProperty('AC_IMPORTE', $app) . " ";      	#IMPORT_CAN importe del comprobante acc.
					  $txtconsulta .= " , "   	.   $facaux->getProperty('IMPORTE_TO') . " ";         #IMPORT_VTO - Importe de la Factura
					  $txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_N_COMP', $i) . "' ";      		#N_COMP_CAN
					  $txtconsulta .= " , '"   	.   $object->getLineProperty('AC_NRO_COMP_APLIC', $app). "'";    	#N_COMP_FAC
					  $txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_T_COMP', $i) . "'";        		#T_COMP_CAN
					  $txtconsulta .= " , '"   	.   $object->getLineProperty('AC_T_COMP_APLIC', $app) . "' ";  	#T_COMP_FAC
					  $txtconsulta .= " , "   	.   $object->getLineProperty('AC_UNIDADES', $app). " ";				#IMPORTE_CANCELADO_UNIDADES
					  $txtconsulta .= " , "   	. 	$facaux->getProperty('UNIDADES') . " ";						#IMPORTE_VENCIMIENTO_UNIDADES
					  $txtconsulta .= " , "  	.   $cbtecpaaux->getProperty('ID_CPA04') . " ";						#ID_CPA04_CANCELADO
					  $txtconsulta .= " , "   	.   $facaux->getProperty('ID_CPA04') . " ";		  				#ID_CPA04
					  $txtconsulta .= " , NULL );";		  			#ID_CPA04_OP
					  $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . ' x OPs o PROs Grabo en CPA05 : ' . $txtconsulta . " --- "  . '<br>');
      
					  $result = $query->ejecutatran($txtconsulta);
					  if ($result)
						{ return $result; }
	  
					  #=======================================
					  # Grabo en la tabla de historial!!!. CPA_HISTORIAL_CUENTAS_CORRIENTES.
					  #=======================================
					  $txtconsulta =  " INSERT INTO " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablahistorial_cc ;      
					  $txtconsulta .= "   ([FILLER],[FECHA_VENCIMIENTO] ,[FECHA_COMP_CAN]
											 ,[IMPORTE_VENCIMIENTO],[IMPORTE_CANCELADO] ,[COD_PROVEE]
											 ,[N_COMP],[N_COMP_CAN] ,[T_COMP] ,[T_COMP_CAN]
											 ,[IMPORTE_CANCELADO_UNIDADES],[IMPORTE_VENCIMIENTO_UNIDADES] ,[ID_CPA04]
											 ,[ID_CPA04_CANCELADO],[ORIGEN] ,[OPERACION] ,[FECHA]
											 ,[USUARIO] ,[TERMINAL] ) ";
					  $txtconsulta .= " VALUES ( ";
					  $txtconsulta .= "'"   .   $object->getProperty('FILLER') . "'";  
					  $txtconsulta .= " , '".  $fecha_vto_apli->getFecha('DB') . "' ";  			       	#FECHA_VTO .
					  $txtconsulta .= " , '".  $object->getLineProperty('LOR_FECHA_EMIS', $i)  . "' ";	#FECHA_CAN - Fecha de la op
					  $txtconsulta .= " , "   	.   $facaux->getProperty('IMPORTE_TO') . " ";         #IMPORT_VTO - Importe de la Factura
					  $txtconsulta .= " , " .   $object->getLineProperty('AC_IMPORTE', $app) . " ";		#IMPORT_VTO - Importe de la Factura
					  $txtconsulta .= " , '".   $object->getLineProperty('LOR_COD_PROVEE', $i) . "' ";    #PROVEEDOR
					  $txtconsulta .= " , '".   $object->getLineProperty('AC_NRO_COMP_APLIC', $app). "'"; #N_COMP_FAC
					  $txtconsulta .= " , '".   $object->getLineProperty('LOR_N_COMP', $i) . "' ";      	#N_COMP_CAN
					  $txtconsulta .= " , '".   $object->getLineProperty('AC_T_COMP_APLIC', $app) . "' "; #T_COMP_FAC
					  $txtconsulta .= " , '".   $object->getLineProperty('LOR_T_COMP', $i) . "'";        	#T_COMP_CAN
					  $txtconsulta .= " , " .   $object->getLineProperty('AC_UNIDADES', $app) . " ";				#IMPORTE_CANCELADO_UNIDADES
					  $txtconsulta .= " , " .   $facaux->getProperty('UNIDADES'). " ";					#IMPORTE_VENCIMIENTO_UNIDADES
					  $txtconsulta .= " , " .   $facaux->getProperty('ID_CPA04') . " ";  					#ID_CPA04
					  $txtconsulta .= " , " .   $cbtecpaaux->getProperty('ID_CPA04') . " ";	   		    # ID_CPA04_CANCELADO
					  $txtconsulta .= " , 'Pagos' ";			  											# ORIGEN
					  $txtconsulta .= " , 'A' ";			  												# OPERACION
					  $txtconsulta .= " , getdate() ";			  										# FECHA
					  $txtconsulta .= ", '"   	.   $object->getProperty('USUARIO') . "'";				# USUARIO
					  $txtconsulta .= ", '"   	.   $object->getProperty('TERMINAL') . "' );";			# TERMINAL
					
					  $Std::Config::debugging_digikol->ShowOnDebug($calling_sequence . ' Grabo en Historial  x OPs o PROs CC : ' . $txtconsulta . " --- "  . '<br>');
					  
					  $result = $query->ejecutatran($txtconsulta);
					   if ($result)
						{ return $result; }
					  
					  #=======================================
					  # Grabo diferencia de cambio ....solo lo hago para las OP no para las PRO y PRC
					  #=======================================
					  # $Std::Config::debugging_digikol->ShowOnDebug('CLAUSULA : ' . $object->getProperty('CLAUSULA_PROVEE') . " --- "  . '<br>');
					  # $Std::Config::debugging_digikol->ShowOnDebug('Genero Imputacion diferencia_cambio : ' . $df . " --- "  . '<br>');
					  # $Std::Config::debugging_digikol->ShowOnDebug('Genero Comprobante para gen dif cambio : ' . $object->getLineProperty('LOR_T_COMP', $i) . " --- "  . '<br>');

					 # if (    ( $df > 0.0 || $df < 0.0 ) && $object->getLineProperty('LOR_T_COMP', $i) eq 'O/P') 
					 # {
						# my $v_t_comp 	 = "";
						# my $vtcomp_int 	 = "";
						# my $tipo_asiento = "";

						# if ( $df >  0 ) {
									# $v_t_comp = 'DCP';
									# $vtcomp_int	= 'DP';
									# $total_dif_cambio_dcp  = $total_dif_cambio_dcp + $df ;
									# $n_comp_dif_cambio     = $n_comp_dif_cambio_dcp; 
									
									# if ( !$hay_difcambio_dcp)
									# {
										# my $queryst 		= " SELECT NEXT VALUE FOR " . 
												# $object->getProperty('sucursal_dblink') . 
												# "SEQUENCE_CPA04 AS id_cpa04_next " ;
										# my $idcpa04_rec     = $query->queryrecord($queryst);
										# $v_id_cpa04_dcp = $idcpa04_rec->{'id_cpa04_next'};	
										# $hay_difcambio_dcp = 1;
									# }
									# $v_id_cpa04 = $v_id_cpa04_dcp;	
						  # } 
						  # else {
									# $v_t_comp = 'DCG';
									# $vtcomp_int	= 'CP';
									# $df = $df  * -1; 
									# $total_dif_cambio_dcg  = $total_dif_cambio_dcg + $df ;
									# $n_comp_dif_cambio     = $n_comp_dif_cambio_dcg; 
									
									# if ( !$hay_difcambio_dcg)
									# {
										# my $queryst 		= " SELECT NEXT VALUE FOR " . 
											# $object->getProperty('sucursal_dblink') . 
											# "SEQUENCE_CPA04 AS id_cpa04_next " ;
										# my $idcpa04_rec     = $query->queryrecord($queryst);
										# $v_id_cpa04_dcg = $idcpa04_rec->{'id_cpa04_next'};	
										# $hay_difcambio_dcg = 1;
									# }
									# $v_id_cpa04 = $v_id_cpa04_dcg;	
						  # }		
											
					# ### Pregunto si ya existe una Dif De cambio para esa factura y del mismo tipo
					# $txtconsulta =  " SELECT 1 as existe ";
					# $txtconsulta .= " FROM " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobimputaciones ;
					# $txtconsulta .= " WHERE T_COMP_CAN = '" .  $v_t_comp 			. "' "; 
					# $txtconsulta .= "   AND N_COMP_CAN = '" .  $n_comp_dif_cambio 	. "' "; 
					# $txtconsulta .= "   AND N_COMP_FAC = '" .  $object->getLineProperty('AC_NRO_COMP_APLIC', $app) 	. "'";
					# $txtconsulta .= "   AND COD_PROVEE = '" .  $object->getLineProperty('LOR_COD_PROVEE', $i) 		. "' ";
					# $Std::Config::debugging_digikol->ShowOnDebug('EXISTE DIFERENCIA DE CAMBIO??? : ' 
															# . $txtconsulta . " --- "  . '<br>');
					# my $df_rec   = $query->queryrecord($txtconsulta);
					# $Std::Config::debugging_digikol->ShowOnDebug('EXISTE DIFERENCIA DE CAMBIO??? 2 : ' 
															# .  $df_rec->{'existe'}  . " --- "  . '<br>');					
					# if ( $df_rec->{'existe'} eq 1 )
					# {
						# ## Actualizo el valor de la imputación a esa factura!!!. 
						# $txtconsulta =  " UPDATE " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobimputaciones ;
						# $txtconsulta .= " SET IMPORT_CAN = IMPORT_CAN + " . $df ;
						# $txtconsulta .= " WHERE T_COMP_CAN = '" .  $v_t_comp 			. "' "; 
						# $txtconsulta .= "   AND N_COMP_CAN = '" .  $n_comp_dif_cambio 	. "' "; 
						# $txtconsulta .= "   AND N_COMP_FAC = '" .  $object->getLineProperty('AC_NRO_COMP_APLIC', $app) 	. "'";
						# $txtconsulta .= "   AND COD_PROVEE = '" .  $object->getLineProperty('LOR_COD_PROVEE', $i) 		. "' ";
						
						# $Std::Config::debugging_digikol->ShowOnDebug('Grabo en CPA05  UPDATE DIFERENCIA DE CAMBIO : ' 
															# . $txtconsulta . " --- "  . '<br>');
						# $result = $query->ejecutatran($txtconsulta);	
						
						# $txtconsulta =  " UPDATE "  .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablahistorial_cc ;    
						# $txtconsulta .= " SET IMPORTE_CANCELADO = IMPORTE_CANCELADO + " . $df ;
						# $txtconsulta .= " WHERE T_COMP_CAN = '" .  $v_t_comp 			. "' "; 
						# $txtconsulta .= "   AND N_COMP_CAN = '" .  $n_comp_dif_cambio 	. "' "; 
						# $txtconsulta .= "   AND N_COMP = '" 	.  $object->getLineProperty('AC_NRO_COMP_APLIC', $app) 	. "'";
						# $txtconsulta .= "   AND T_COMP = '" 	.  $object->getLineProperty('AC_T_COMP_APLIC', $app) 	. "'";
						# $txtconsulta .= "   AND COD_PROVEE = '" .  $object->getLineProperty('LOR_COD_PROVEE', $i) 		. "' ";
						
						# $Std::Config::debugging_digikol->ShowOnDebug('Grabo en tabla historial  UPDATE DIFERENCIA DE CAMBIO : ' 
															# . $txtconsulta . " --- "  . '<br>');
						# $result = $query->ejecutatran($txtconsulta);	
						
					# } else 
					# {
						# # # IMPUTO EL COMPROBANTE
						# $txtconsulta =  " INSERT INTO " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobimputaciones ;
						# $txtconsulta .= "     ([FILLER] ,[COD_PROVEE] ,[FECHA_VTO] ,[F_COMP_CAN] , ";
						# $txtconsulta .= "       [IMPORT_CAN],[IMPORT_VTO] ,[N_COMP_CAN] ,";
						# $txtconsulta .= "     [N_COMP_FAC] ,[T_COMP_CAN] ,[T_COMP_FAC] , [IMPORTE_CANCELADO_UNIDADES], " ;
						# $txtconsulta .= "     [IMPORTE_VENCIMIENTO_UNIDADES] ,[ID_CPA04_CANCELADO] ,[ID_CPA04] ,[ID_CPA04_OP] ) " ;
						# $txtconsulta .= " VALUES ( ";
						# $txtconsulta .= "'"   		.   $object->getProperty('FILLER') . "'";  
						# $txtconsulta .= " , '"   	.   $object->getLineProperty('LOR_COD_PROVEE', $i) . "' ";      	#PROVEEDOR
						# $txtconsulta .= " , '"   	.   $fecha_vto_apli->getFecha('DB'). "' ";         				#FECHA_VTO .
						# $txtconsulta .= " , '"   	.   $object->getProperty('FECHA_EMIS'). "' ";          			#FECHA_CAN - Fecha de la op
						# $txtconsulta .= " , "   	.   $df . " ";        											#IMPORT_CAN
						# $txtconsulta .= " , "   	.   $facaux->getProperty('IMPORTE_TO') . " ";      				#IMPORT_VTO
						# $txtconsulta .= " , '"  	.   $n_comp_dif_cambio. "' ";            			            #N_COMP_CAN
						# $txtconsulta .= " , '"   	.   $object->getLineProperty('AC_NRO_COMP_APLIC', $app) . "'";	#N_COMP_FAC
						# $txtconsulta .= " , '"  	.   $v_t_comp . "'";            			                    #T_COMP_CAN
						# $txtconsulta .= " , '"   	.   $object->getLineProperty('AC_T_COMP_APLIC', $app) . "' ";   #T_COMP_FAC
						# $txtconsulta .= " , 0.000 ";		  														#IMPORTE_CANCELADO_UNIDADES
						# $txtconsulta .= " , "   	.    $facaux->getProperty('UNIDADES') . " ";			#IMPORTE_VENCIMIENTO_UNIDADES
						# $txtconsulta .= " , "  		.   $v_id_cpa04 . " ";											#ID_CPA04_CANCELADO
						# $txtconsulta .= " , "   	.   $facaux->getProperty('ID_CPA04') . " "; 	 				#ID_CPA04
						# $txtconsulta .= " , NULL );";		  				#ID_CPA04_OP
						# $Std::Config::debugging_digikol->ShowOnDebug('Grabo en CPA05  LA DIFERENCIA DE CAMBIO : ' 
																# . $txtconsulta . " --- "  . '<br>');
						# $result = $query->ejecutatran($txtconsulta);	

						# #=======================================
						# # Grabo en la tabla de historial!!!. CPA_HISTORIAL_CUENTAS_CORRIENTES.
						# #=======================================
						# $txtconsulta =  " INSERT INTO " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablahistorial_cc ;      
						# $txtconsulta .= "   ([FILLER],[FECHA_VENCIMIENTO] ,[FECHA_COMP_CAN]
											 # ,[IMPORTE_VENCIMIENTO],[IMPORTE_CANCELADO] ,[COD_PROVEE]
											 # ,[N_COMP],[N_COMP_CAN] ,[T_COMP] ,[T_COMP_CAN]
											 # ,[IMPORTE_CANCELADO_UNIDADES],[IMPORTE_VENCIMIENTO_UNIDADES] ,[ID_CPA04]
											 # ,[ID_CPA04_CANCELADO],[ORIGEN] ,[OPERACION] ,[FECHA]
											 # ,[USUARIO] ,[TERMINAL] ) ";
						# $txtconsulta .= " VALUES ( ";
						# $txtconsulta .= "'"   	.   $object->getProperty('FILLER') . "'";  
						# $txtconsulta .= " , convert(date,'"   	.   $fecha_vto_apli->getFecha('DB'). "') ";       	#FECHA_VTO .
						# $txtconsulta .= " , convert(date,'"   	.   $object->getProperty('FECHA_EMIS'). "') ";	   	#FECHA_CAN - Fecha de la op
						# $txtconsulta .= " , "   	.   $facaux->getProperty('IMPORTE_TO') . " ";  					#IMPORT_VTO - Importe de la Factura
						# $txtconsulta .= " , "   	.   $df . " ";      											#IMPORT_CAN importe del comprobante acc.
						# $txtconsulta .= " , '"   	.   $object->getLineProperty('L_COD_PROVEE', $i) . "' ";    	#PROVEEDOR
						# $txtconsulta .= " , '"   	.   $object->getLineProperty('L_N_COMP', $i) . "'";     		#N_COMP_FAC
						# $txtconsulta .= " , '"   	.   $n_comp_dif_cambio. "' ";      								#N_COMP_CAN
						# $txtconsulta .= " , '"   	.   $object->getLineProperty('L_T_COMP', $i) . "' ";  			#T_COMP_FAC
						# $txtconsulta .= " , '"   	.   $v_t_comp . "'";        									#T_COMP_CAN
						# $txtconsulta .= " , 0.00 ";																	#IMPORTE_CANCELADO_UNIDADES
						# $txtconsulta .= " , "   	.   $facaux->getProperty('UNIDADES') . " ";						#IMPORTE_VENCIMIENTO_UNIDADES
						# $txtconsulta .= " , "   	.   $facaux->getProperty('ID_CPA04') . " ";  					#ID_CPA04
						# $txtconsulta .= " , "   	.   $v_id_cpa04 . " ";			  								# ID_CPA04_CANCELADO
						# $txtconsulta .= " , 'Ajuste Diferencia de Cambio' ";			  							# ORIGEN
						# $txtconsulta .= " , 'A' ";			  														# OPERACION
						# $txtconsulta .= " , getdate() ";			  												# FECHA
						# $txtconsulta .= ", '"   	.   $object->getProperty('USUARIO') . "'";
						# $txtconsulta .= ", '"   	.   $object->getProperty('TERMINAL') . "' );";
						
						# $result = $query->ejecutatran($txtconsulta);
						
					
					# }			
				   }		
                 }
			}
			
	}
		

  # Fin del for de comprobantes.

  ### Aca barro el arreglo de facts para corregir el centavo.
  ### Ahora voy a generar la diferencia de cambio.
  $Std::Config::debugging_digikol->ShowOnDebug('GENERO LA DIFERENCIA DE PAGO DE TODDOS LAS FACTURAS IMPUTADAS <br>');
  for ( my $i=1; $i< $fac_ind; $i++)
  {
	$Std::Config::debugging_digikol->ShowOnDebug('Reviso FACTURA: ' . $arreglo_fac_imp->[$i]{'N_COMP'} .  '<br>');
	 $facaux = Tango::Factura->new($object->{'CONEXION'},  	 $object->getProperty('id_sucursal'),
																'FAC',
																$arreglo_fac_imp->[$i]{'N_COMP'},
																$arreglo_fac_imp->[$i]{'COD_PROVEE'});
	my $fecha_vto     	= Std::Fecha->new($facaux->getProperty('FECHA_VTO'), 'DB');
	
	### Pregunto si ya existe una Dif De cambio para esa factura y del mismo tipo
	my $txtconsulta =  " SELECT SUM(CASE WHEN T_COMP_CAN in ('N/D') 
									THEN IMPORT_CAN * ( -1) ELSE IMPORT_CAN 
									END) as importe_cancelado ";
	$txtconsulta .= " FROM " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobimputaciones ;
	$txtconsulta .= " WHERE T_COMP_FAC = 'FAC' "; 
	$txtconsulta .= "   AND N_COMP_FAC = '" .  $arreglo_fac_imp->[$i]{'N_COMP'} 	. "'";
	$txtconsulta .= "   AND COD_PROVEE = '" .  $arreglo_fac_imp->[$i]{'COD_PROVEE'} 		. "' ";
	$txtconsulta .= "   AND T_COMP_CAN NOT IN  ('PRO', 'PRC') ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('SUM CANCELADO : ' . $txtconsulta .  '<br>');
	
	my $ican_rec   = $query->queryrecord($txtconsulta);
	$Std::Config::debugging_digikol->ShowOnDebug('SUM CANCELADO 2 : ' .  $ican_rec->{'importe_cancelado'}  . " --- "  . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('$$ FAC VTO  : ' .  $arreglo_fac_imp->[$i]{'IMPORTE_TO'}  . " --- "  . '<br>');
	my $diferencia_cambio = sprintf("%.2f", ( $ican_rec->{'importe_cancelado'} - $arreglo_fac_imp->[$i]{'IMPORTE_TO'}));
	$Std::Config::debugging_digikol->ShowOnDebug(' diferencia de cambio  : ' .  $diferencia_cambio  . " --- "  . '<br>');
	if (    ( $diferencia_cambio > 0.0 || $diferencia_cambio < 0.0 )) 
	{
		my $v_t_comp 	 = "";
		my $vtcomp_int 	 = "";
		my $tipo_asiento = "";
		
		if ( $diferencia_cambio >  0 ) 
		 {
			 $v_t_comp = 'DCP';
			 $vtcomp_int	= 'DP';
			 $total_dif_cambio_dcp  = $total_dif_cambio_dcp + $diferencia_cambio ;
			 $n_comp_dif_cambio     = $n_comp_dif_cambio_dcp; 
						
			 if ( !$hay_difcambio_dcp)
			 {
				my $queryst = " SELECT NEXT VALUE FOR " . 
							$object->getProperty('sucursal_dblink') . "SEQUENCE_CPA04 AS id_cpa04_next " ;
				my $idcpa04_rec     = $query->queryrecord($queryst);
				$v_id_cpa04_dcp = $idcpa04_rec->{'id_cpa04_next'};	
				$hay_difcambio_dcp = 1;
			 }
			 $v_id_cpa04 = $v_id_cpa04_dcp;	
		  } else {
			 $v_t_comp 		= 'DCG';
			 $vtcomp_int	= 'CP';
			 $diferencia_cambio = $diferencia_cambio  * -1; 
			 $total_dif_cambio_dcg  = $total_dif_cambio_dcg + $diferencia_cambio ;
			 $n_comp_dif_cambio     = $n_comp_dif_cambio_dcg; 
						
			 if ( !$hay_difcambio_dcg)
			 {
					my $queryst 		= " SELECT NEXT VALUE FOR " . 
					 $object->getProperty('sucursal_dblink') . 
					 "SEQUENCE_CPA04 AS id_cpa04_next " ;
					 my $idcpa04_rec     = $query->queryrecord($queryst);
					 $v_id_cpa04_dcg = $idcpa04_rec->{'id_cpa04_next'};	
					 $hay_difcambio_dcg = 1;
				 }
				 $v_id_cpa04 = $v_id_cpa04_dcg;	
			  }		
				
			# # # IMPUTO EL COMPROBANTE
			$txtconsulta =  " INSERT INTO " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobimputaciones ;
			$txtconsulta .= "     ([FILLER] ,[COD_PROVEE] ,[FECHA_VTO] ,[F_COMP_CAN] , ";
			$txtconsulta .= "       [IMPORT_CAN],[IMPORT_VTO] ,[N_COMP_CAN] ,";
			$txtconsulta .= "     [N_COMP_FAC] ,[T_COMP_CAN] ,[T_COMP_FAC] , [IMPORTE_CANCELADO_UNIDADES], " ;
			$txtconsulta .= "     [IMPORTE_VENCIMIENTO_UNIDADES] ,[ID_CPA04_CANCELADO] ,[ID_CPA04] ,[ID_CPA04_OP] ) " ;
			$txtconsulta .= " VALUES ( ";
			$txtconsulta .= "'"   		.   $object->getProperty('FILLER') . "'";  
			$txtconsulta .= " , '"   	.  	$arreglo_fac_imp->[$i]{'COD_PROVEE'} . "' ";      			#PROVEEDOR
			$txtconsulta .= " , '"   	.   $fecha_vto->getFecha('DB'). "' ";                  				#FECHA_VTO .
			$txtconsulta .= " , '"   	.   $object->getProperty('FECHA_EMIS'). "' ";          			#FECHA_CAN - Fecha de la op
			$txtconsulta .= " , "   	.   $diferencia_cambio . " ";        							#IMPORT_CAN
			$txtconsulta .= " , "   	.   $facaux->getProperty('IMPORTE_TO') . " ";      				#IMPORT_VTO
			$txtconsulta .= " , '"  	.   $n_comp_dif_cambio. "' ";            			            #N_COMP_CAN
			$txtconsulta .= " , '"   	.   $facaux->getProperty('N_COMP') . "'";        				#N_COMP_FAC
			$txtconsulta .= " , '"  	.   $v_t_comp . "'";            			                    #T_COMP_CAN
			$txtconsulta .= " , 'FAC' ";        														#T_COMP_FAC
			$txtconsulta .= " , 0.000 ";		  														#IMPORTE_CANCELADO_UNIDADES
			$txtconsulta .= " , "   	.   $facaux->getProperty('UNIDADES') . " ";			#IMPORTE_VENCIMIENTO_UNIDADES
			$txtconsulta .= " , "  		.   $v_id_cpa04 . " ";											#ID_CPA04_CANCELADO
			$txtconsulta .= " , "   	.   $facaux->getProperty('ID_CPA04') . " "; 	 				#ID_CPA04
			$txtconsulta .= " , NULL );";		  				#ID_CPA04_OP
			$Std::Config::debugging_digikol->ShowOnDebug('Grabo en CPA05  LA DIFERENCIA DE CAMBIO : ' 
														. $txtconsulta . " --- "  . '<br>');
			$result = $query->ejecutatran($txtconsulta);	

			#=======================================
			# Grabo en la tabla de historial!!!. CPA_HISTORIAL_CUENTAS_CORRIENTES.
			#=======================================
			$txtconsulta =  " INSERT INTO " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablahistorial_cc ;      
			$txtconsulta .= "   ([FILLER],[FECHA_VENCIMIENTO] ,[FECHA_COMP_CAN]
								 ,[IMPORTE_VENCIMIENTO],[IMPORTE_CANCELADO] ,[COD_PROVEE]
								 ,[N_COMP],[N_COMP_CAN] ,[T_COMP] ,[T_COMP_CAN]
								 ,[IMPORTE_CANCELADO_UNIDADES],[IMPORTE_VENCIMIENTO_UNIDADES] ,[ID_CPA04]
								 ,[ID_CPA04_CANCELADO],[ORIGEN] ,[OPERACION] ,[FECHA]
								 ,[USUARIO] ,[TERMINAL] ) ";
			$txtconsulta .= " VALUES ( ";
			$txtconsulta .= "'"   	.   $object->getProperty('FILLER') . "'";  
			$txtconsulta .= " , convert(date,'"   	.   $fecha_vto->getFecha('DB'). "') ";         		#FECHA_VTO .
			$txtconsulta .= " , convert(date,'"   	.   $object->getProperty('FECHA_EMIS'). "') ";	   	#FECHA_CAN - Fecha de la op
			$txtconsulta .= " , "   	.  $facaux->getProperty('IMPORTE_TO') . " ";  					#IMPORT_VTO - Importe de la Factura
			$txtconsulta .= " , "   	.   $diferencia_cambio . " ";      								#IMPORT_CAN importe del comprobante acc.
			$txtconsulta .= " , '"   	.   $arreglo_fac_imp->[$i]{'COD_PROVEE'}  . "' ";    			#PROVEEDOR
			$txtconsulta .= " , '"   	.   $facaux->getProperty('N_COMP') . "'";     					#N_COMP_FAC
			$txtconsulta .= " , '"   	.   $n_comp_dif_cambio. "' ";      								#N_COMP_CAN
			$txtconsulta .= " , 'FAC' ";  																#T_COMP_FAC
			$txtconsulta .= " , '"   	.   $v_t_comp . "'";        									#T_COMP_CAN
			$txtconsulta .= " , 0.00 ";																	#IMPORTE_CANCELADO_UNIDADES
			$txtconsulta .= " , "   	.  $facaux->getProperty('UNIDADES') . " ";						#IMPORTE_VENCIMIENTO_UNIDADES
			$txtconsulta .= " , "   	.   $facaux->getProperty('ID_CPA04') . " ";  					#ID_CPA04
			$txtconsulta .= " , "   	.   $v_id_cpa04 . " ";			  								# ID_CPA04_CANCELADO
			$txtconsulta .= " , 'Ajuste Diferencia de Cambio' ";			  							# ORIGEN
			$txtconsulta .= " , 'A' ";			  														# OPERACION
			$txtconsulta .= " , getdate() ";			  												# FECHA
			$txtconsulta .= ", '"   	.   $object->getProperty('USUARIO') . "'";
			$txtconsulta .= ", '"   	.   $object->getProperty('TERMINAL') . "' );";
				
			$result = $query->ejecutatran($txtconsulta);
		}
	}	### Fin de analizar las facturas
  $Std::Config::debugging_digikol->ShowOnDebug('TOTAL Dif Cambio DCG : ' . $total_dif_cambio_dcg . '<br>');
  $Std::Config::debugging_digikol->ShowOnDebug('TOTAL Dif Cambio DCP : ' . $total_dif_cambio_dcp . '<br>');

  # ------------------------------------------------------------------
  # Valido si hubo diferencia de Cambio
  # ------------------------------------------------------------------
  my $ncomp_in_c = ""; 
  if (  ($total_dif_cambio_dcg > 0.00 || $total_dif_cambio_dcg  < 0.00 )
      ##&& $object->getProperty('CLAUSULA_PROVEE')
	  ) {
	  $total_dif_cambio_dcg = sprintf("%.2f", $total_dif_cambio_dcg );
	  
	  ## Acá solo debo hacer esto si se genera la diferencia de cambio realmente.
	  $object->setProperty('DIFERENCIA_CAMBIO_DCG_UNIDADES', 0.00); 
	  $object->setProperty('DIFERENCIA_CAMBIO_DCG_COTIZ'   , 0.00) ;  
	  $object->setProperty('DIFERENCIA_CAMBIO_DCG_IMPORTE' , $total_dif_cambio_dcg);
	  $object->setProperty('DIFERENCIA_CAMBIO_DCG_N_COMP'  , $n_comp_dif_cambio_dcg);
	  $object->setProperty('DIFERENCIA_CAMBIO_DCG_TIPO_ASIEN', '10');
	  $object->setProperty('DIFERENCIA_CAMBIO_DCG_ID_ASIENTO_MODELO_CP', 5);
	  $object->setProperty('DIFERENCIA_CAMBIO_DCG_T_COMP'    , 'DCG');
	  $object->setProperty('DIFERENCIA_CAMBIO_DCG_TCOMP_IN_C', 'CP');
	  $object->setProperty('DIFERENCIA_CAMBIO_DCG_COD_SECTOR', $v_cod_sector);

	  # DEBO GRABAR LA DIFERENCIA DE CAMBIO DCG
	  ($result, $ncomp_in_c) = $object->graboDiferenciaCambio(
									 $object->getProperty('DIFERENCIA_CAMBIO_DCG_UNIDADES')
									,$object->getProperty('DIFERENCIA_CAMBIO_DCG_COTIZ')
									,$object->getProperty('DIFERENCIA_CAMBIO_DCG_IMPORTE')
									,$object->getProperty('DIFERENCIA_CAMBIO_DCG_N_COMP')
									,$object->getProperty('DIFERENCIA_CAMBIO_DCG_TIPO_ASIEN')
									,$object->getProperty('DIFERENCIA_CAMBIO_DCG_T_COMP')
									,$object->getProperty('DIFERENCIA_CAMBIO_DCG_TCOMP_IN_C')
									,$object->getProperty('DIFERENCIA_CAMBIO_DCG_COD_SECTOR')
									,$object->getProperty('DIFERENCIA_CAMBIO_DCG_ID_ASIENTO_MODELO_CP')
									, $v_id_cpa04_dcg
									);
	  $object->setProperty('DIFERENCIA_CAMBIO_DCG_NCOMP_IN_C', $ncomp_in_c); 

  }
  # si se produjo un error no sigo adelante
  if ($result) {
	return $result;
  }

  if ( ( $total_dif_cambio_dcp > 0.00 ||  $total_dif_cambio_dcp < 0.00)
				## &&  $object->getProperty('CLAUSULA_PROVEE')
	   ) {
	  $total_dif_cambio_dcp = sprintf("%.2f", $total_dif_cambio_dcp );
	  
	  # # Castigo la aplicación con el importe remanente.
	  # $txtconsulta  = " UPDATE  isa_imputaciones_comp_cp_tango " ;
	  # $txtconsulta .= " SET IMPORT_CAN = IMPORT_CAN + " . $total_dif_cambio_dcp ;
	  # $txtconsulta .= " WHERE N_COMP_CAN = '" . $object->getProperty('N_COMP') . "' ";
	  # $txtconsulta .= " AND   T_COMP_CAN = '" . $object->getProperty('T_COMP') . "' ";
	  # $txtconsulta .= " AND   N_COMP_FAC = '" . $ncbte_a_castigar              . "' ";
	  # $txtconsulta .= " AND   T_COMP_FAC = '" . $tcbte_a_castigar              . "'; ";
	  # $Std::Config::debugging_digikol->ShowOnDebug('Actualizo Imputacion : ' . $txtconsulta . " --- "  . '<br>');
	  # $result = $query->ejecutatran($txtconsulta);
	  # # si se produjo un error no sigo adelante
	  # if ($result) {
		# return $result;
	  # }

	  ## Acá solo debo hacer esto si se genera la diferencia de cambio realmente.
	  $object->setProperty('DIFERENCIA_CAMBIO_DCP_UNIDADES', 0.00); 
	  $object->setProperty('DIFERENCIA_CAMBIO_DCP_COTIZ'   , 0.00) ;  
	  $object->setProperty('DIFERENCIA_CAMBIO_DCP_IMPORTE' , $total_dif_cambio_dcp);
	  $object->setProperty('DIFERENCIA_CAMBIO_DCP_N_COMP'  , $n_comp_dif_cambio_dcp);
	  $object->setProperty('DIFERENCIA_CAMBIO_DCP_TIPO_ASIEN', '01');
	  $object->setProperty('DIFERENCIA_CAMBIO_DCP_ID_ASIENTO_MODELO_CP', 1);
	  $object->setProperty('DIFERENCIA_CAMBIO_DCP_T_COMP'    , 'DCP');
	  $object->setProperty('DIFERENCIA_CAMBIO_DCP_TCOMP_IN_C', 'DP');
	  $object->setProperty('DIFERENCIA_CAMBIO_DCP_COD_SECTOR', $v_cod_sector);

	  # DEBO GRABAR LA DIFERENCIA DE CAMBIO DCP
	  ($result, $ncomp_in_c) = $object->graboDiferenciaCambio(
									 $object->getProperty('DIFERENCIA_CAMBIO_DCP_UNIDADES')
									,$object->getProperty('DIFERENCIA_CAMBIO_DCP_COTIZ')
									,$object->getProperty('DIFERENCIA_CAMBIO_DCP_IMPORTE')
									,$object->getProperty('DIFERENCIA_CAMBIO_DCP_N_COMP')
									,$object->getProperty('DIFERENCIA_CAMBIO_DCP_TIPO_ASIEN')
									,$object->getProperty('DIFERENCIA_CAMBIO_DCP_T_COMP')
									,$object->getProperty('DIFERENCIA_CAMBIO_DCP_TCOMP_IN_C')
									,$object->getProperty('DIFERENCIA_CAMBIO_DCP_COD_SECTOR')
									,$object->getProperty('DIFERENCIA_CAMBIO_DCP_ID_ASIENTO_MODELO_CP')
									, $v_id_cpa04_dcp
									 );
	  $object->setProperty('DIFERENCIA_CAMBIO_DCP_NCOMP_IN_C', $ncomp_in_c); 
  }

  return $result;
}

sub graboDiferenciaCambio {
	my 	$object	= shift;
	my  $DIFERENCIA_CAMBIO_UNIDADES 			= shift; 
	my  $DIFERENCIA_CAMBIO_COTIZ    			= shift; 
	my  $DIFERENCIA_CAMBIO_IMPORTE  			= shift; 
	my  $DIFERENCIA_CAMBIO_N_COMP   			= shift; 
	my  $DIFERENCIA_CAMBIO_TIPO_ASIEN			= shift; 
	my  $DIFERENCIA_CAMBIO_T_COMP    			= shift; 
	my  $DIFERENCIA_CAMBIO_TCOMP_IN_C			= shift; 
	my  $DIFERENCIA_CAMBIO_COD_SECTOR			= shift; 
	my  $DIFERENCIA_CAMBIO_ID_ASIENTO_MODELO_CP	= shift;
	my $ID_CPA04								= shift;
	
    $Std::Config::debugging_digikol->ShowOnDebug(' + graboDiferenciaCambio ' . '<br>');
       	
    my $query       = Std::Query->new( $object->{'CONEXION'} );
	# BUSCO El NRO INTERNO
	my $ncomp_in_c = "";
	my $result     = ""; 
	($ncomp_in_c, $result ) = $object->getNcomp_in_C(); 

 	if ( $result ) {
        $Std::Config::debugging_digikol->ShowOnDebug(' - graboDiferenciaCambio RESULT: ' . $result . '<br>');
        return $result; 
	}
  
	# GRABO EL COMPROBANTE
	my $txtconsulta = " INSERT INTO " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobantescpa;
		$txtconsulta .= "( ";
		$txtconsulta .= "  ID_CPA04, FILLER,  BARRA_FON ";
		$txtconsulta .= "  , CAI,  CAT_IVA,CITI_OPERA, CITI_TIPO, COD_GASTO, COD_PROVEE, ";
		$txtconsulta .= "  COD_SECTOR,  COMP_AFIP, COND_COMPR, CONTABILIZ, CONTFISCAL, COTIZACION ,";
		$txtconsulta .= "  DESPACHO, ESTADO, ESTADO_STK, FECHA_CONT, FECHA_EMIS, ";
		$txtconsulta .= "  FECHA_VTO, IMPORTE_AN, IMPORTE_BO, IMPORTE_EX, IMPORTE_FL,";
		$txtconsulta .= "  IMPORTE_IN, IMPORTE_NE, IMPORTE_TO, INC_II, INC_IVA, LEYENDA,";
		$txtconsulta .= "  LOTE, MON_CTE, N_COMP, N_COMP_FON, NCOMP_IN_C, PORC_BONIF,";
		$txtconsulta .= "  SUBT_EXENT, SUBT_GRAVA, TIPO_ASIEN, TIPO_COMPR, TIPO_IMPOR,";
		$txtconsulta .= "  T_COMP, T_COMP_FON,  TCOMP_IN_C, UNIDADES, COD_IVA1, COD_IVA2, ";
		$txtconsulta .= "  COD_IVA3, COD_IVA4, COD_IVA5, PORC_IVA1, PORC_IVA2, PORC_IVA3,";
		$txtconsulta .= "  PORC_IVA4, PORC_IVA5, IMP_IVA1, IMP_IVA2 , IMP_IVA3 , IMP_IVA4 ,";
		$txtconsulta .= "  IMP_IVA5 , Estado_Aut , HORA , DIFERENCIA, EXPORTADO, NRO_SUCURS, CCONTROL,";
		$txtconsulta .= "  BO_AUTORIZ, DOC_ELECTR , CAICAE_VTO, MO_NO_CRED, INF_IVA, CAICAE , CERRADO, ID_ASIENTO_MODELO_CP , ";
		$txtconsulta .= "  GENERA_ASIENTO, FECHA_INGRESO, HORA_INGRESO , USUARIO_INGRESO, TERMINAL_INGRESO, ";
		$txtconsulta .= "  RG_3685_TIPO_OPERACION_COMPRAS, RG_3685_COMPROBANTE_COMPRAS, RG_3685_IVA_COMISION, COD_CLASIF, ";
		$txtconsulta .= "  ESTADO_UNIDADES, TALONARIO, IMPUTACION_MODIFICADA, COD_CPA01 ";
		$txtconsulta .= " )VALUES ";
		$txtconsulta .= "  ( ";
		$txtconsulta .=  $ID_CPA04 ; 
		$txtconsulta .= ", '"  	.   $object->getProperty('FILLER') . "'";  
		$txtconsulta .= ", "   	.   $object->getProperty('BARRA_FON') ; 
		$txtconsulta .= ", '"  	.   $object->getProperty('CAI') . "'";  
		$txtconsulta .= ", '"  	.   $object->getProperty('CAT_IVA') . "'";  
		##$txtconsulta .= ", '"  	.   $object->getProperty('D_CITI_OPERA') . "'";  
		$txtconsulta .= ", 'E'";  ### Queda en valor exento a partir  de la incorporacion de la regl. 3685 de la AFIP
		#$txtconsulta .= ", '"  	.   $object->getProperty('D_CITI_TIPO') . "'"; 
		$txtconsulta .= ", 'N'"; 	### Queda en valor no informa a partir  de la incorporacion de la regl. 3685 de la AFIP	
		$txtconsulta .= ", '"  	.   $object->getProperty('COD_GASTO') . "'";  
		$txtconsulta .= ", '"  	.   $object->getProperty('COD_PROVEE') . "'";  
		$txtconsulta .= ", '"  	.   $DIFERENCIA_CAMBIO_COD_SECTOR . "'";  
		$txtconsulta .= ", "   	.   $object->getProperty('COMP_AFIP') ;  
		$txtconsulta .= ", 3 " ;  ##COND_COMPR
		$txtconsulta .= ", "   	.   $object->getProperty('CONTABILIZ') ;  
		$txtconsulta .= ", "   	.   $object->getProperty('CONTFISCAL') ;  
		$txtconsulta .= ", "   	.   $DIFERENCIA_CAMBIO_COTIZ ; 
		$txtconsulta .= ", '"   .   $object->getProperty('DESPACHO') . "'";  
		$txtconsulta .= ", '"   .   $object->getProperty('ESTADO') . "'";  
		$txtconsulta .= ", 'R'";  												##ESTADO_STK
		$txtconsulta .= ", convert(date,'"   .   $object->getProperty('FECHA_EMIS') . "')";   ## FECHA_CONT
		$txtconsulta .= ", convert(date,'"   .   $object->getProperty('FECHA_EMIS') . "')";  
		$txtconsulta .= ", convert(date,'"   .   $object->getProperty('FECHA_VTO') . "')";  
		$txtconsulta .= ", "   	.   $object->getProperty('IMPORTE_AN') ;  
		$txtconsulta .= ", "   	.   $object->getProperty('IMPORTE_BO') ; 
		$txtconsulta .= ", "   	.   $DIFERENCIA_CAMBIO_IMPORTE ; ## IMPORTE_EX
		$txtconsulta .= ", "   	.   0.0;  # IMPORTE_FL
		$txtconsulta .= ", "   	.   0.0;  # IMPORTE_IN
		$txtconsulta .= ", "   	.   0.0;  # IMPORTE_NE
		$txtconsulta .= ", "   	.   $DIFERENCIA_CAMBIO_IMPORTE; ## IMPORTE_TO  
		$txtconsulta .= ", "   	.   $object->getProperty('INC_II') ;  
		$txtconsulta .= ", "   	.   $object->getProperty('INC_IVA') ;  
		$txtconsulta .= ", '"  	.   $object->getProperty('LEYENDA') . "'";  
		$txtconsulta .= ", "   	.   $object->getProperty('LOTE') ;   
		$txtconsulta .= ", 1 "   ; ## MONEDA   Debe ser solo pesos.
		$txtconsulta .= ", '"  	.   $DIFERENCIA_CAMBIO_N_COMP . "'";  
		$txtconsulta .= ", '"   .   $object->getProperty('N_COMP_FON') . "'";
		$txtconsulta .= ", "   	.   $ncomp_in_c; 
		$txtconsulta .= ", "   	.   $object->getProperty('PORC_BONIF') ;  
		$txtconsulta .= ", "   	.   $DIFERENCIA_CAMBIO_IMPORTE;  ##SUBT_EXENT
		$txtconsulta .= ", "   	.   $object->getProperty('SUBT_GRAVA') ;  
		$txtconsulta .= ", '"   .   $DIFERENCIA_CAMBIO_TIPO_ASIEN . "'";  
		$txtconsulta .= ", 'C'"; 															#  TIPO_COMPR
		$txtconsulta .= ", '"   .   $object->getProperty('TIPO_IMPOR') . "'";  
		$txtconsulta .= ", '"  	.   $DIFERENCIA_CAMBIO_T_COMP . "'";    # T_COMP
		$txtconsulta .= ", '"   .   $object->getProperty('T_COMP_FON') . "'";  
		$txtconsulta .= ", '"   .   $DIFERENCIA_CAMBIO_TCOMP_IN_C . "'";   
		$txtconsulta .= ", "   	.   $DIFERENCIA_CAMBIO_UNIDADES ;  
		$txtconsulta .= ", "   	.   $object->getProperty('COD_IVA1') ;  
		$txtconsulta .= ", "   	.   $object->getProperty('COD_IVA2') ;  
		$txtconsulta .= ", "   	.   $object->getProperty('COD_IVA3') ;  
		$txtconsulta .= ", "   	.   $object->getProperty('COD_IVA4') ;  
		$txtconsulta .= ", "   	.   $object->getProperty('COD_IVA5') ;  
		$txtconsulta .= ", "   	.   $object->getProperty('PORC_IVA1') ;  
		$txtconsulta .= ", "   	.   $object->getProperty('PORC_IVA2') ;  
		$txtconsulta .= ", "   	.   $object->getProperty('PORC_IVA3') ;  
		$txtconsulta .= ", "   	.   $object->getProperty('PORC_IVA4') ;  
		$txtconsulta .= ", "   	.   $object->getProperty('PORC_IVA5') ;  
		$txtconsulta .= ", "   	.   $object->getProperty('IMP_IVA1') ;  
		$txtconsulta .= ", "   	.   $object->getProperty('IMP_IVA2') ;  
		$txtconsulta .= ", "   	.   $object->getProperty('IMP_IVA3') ;  
		$txtconsulta .= ", "   	.   $object->getProperty('IMP_IVA4') ;  
		$txtconsulta .= ", "   	.   $object->getProperty('IMP_IVA5') ;  
		$txtconsulta .= ", '"   .   $object->getProperty('ESTADO_AUT') . "'";  
		$txtconsulta .= ", '"   .   $object->getProperty('HORA') . "'";  
		$txtconsulta .= ", '"   .   $object->getProperty('DIFERENCIA') . "'";  
		$txtconsulta .= ", "   	.   $object->getProperty('EXPORTADO') ;  
		$txtconsulta .= ", "   	.   $object->getProperty('NRO_SUCURS') ;  
		$txtconsulta .= ", '"   .   $object->getProperty('CCONTRO') . "'";  
		$txtconsulta .= ", "   	.   $object->getProperty('BO_AUTORIZ') ;  
		$txtconsulta .= ", '"   .   $object->getProperty('DOC_ELECTR') . "'";  
		$txtconsulta .= ", '"   .   $object->getProperty('CAICAE_VTO') . "'";  
		$txtconsulta .= ", '"   .   $object->getProperty('MO_NO_CRED') . "'";  
		###$txtconsulta .= ", '"   .   $object->getProperty('INF_IVA') . "'";  
		$txtconsulta .= ", 'N'";  ### Queda en valor no va al subdiario de IVA compras  a partir  de la incorporacion de la regl. 3685 de la AFIP	 
		$txtconsulta .= ", '"   .   $object->getProperty('CAICAE') . "'";
		$txtconsulta .= ", '"   .   $object->getProperty('CERRADO') . "'";
		$txtconsulta .= ", " 	. 	$DIFERENCIA_CAMBIO_ID_ASIENTO_MODELO_CP;
		$txtconsulta .= ", 'S'";											#GENERA_ASIENTO
		$txtconsulta .= ", GETDATE()";
		$txtconsulta .= ", '"   .   $object->getProperty('HORA') . "'";
		$txtconsulta .= ", '"   .   $object->getProperty('USUARIO') . "'";
		$txtconsulta .= ", '"   .   $object->getProperty('TERMINAL') . "'";
		$txtconsulta .= ", ''";
		$txtconsulta .= ", ''";
		$txtconsulta .= ", "   	.   $object->getProperty('RG_3685_IVA_COMISION') . "";
		$txtconsulta .= ", '099999'";
		$txtconsulta .= ", '"   	.   $object->getProperty('ESTADO') . "'";  
		$txtconsulta .= ", "   		.   $object->getProperty('TALONARIO') . " ";
		$txtconsulta .= ", '"   	.   $object->getProperty('IMPUTACION_MODIFICADA') . "'";
		$txtconsulta .= ", '"   	.   $object->getProperty('COD_PROVEE') . "'";
		$txtconsulta .= " )" ;
		  
		$Std::Config::debugging_digikol->ShowOnDebug('GENERO COMP DIF CAMBIO '  
		                                           . $DIFERENCIA_CAMBIO_T_COMP . 
														' - CPA04: ' . $txtconsulta . " --- "  . '<br>');
		$result = $query->ejecutatran($txtconsulta);

        $Std::Config::debugging_digikol->ShowOnDebug(' - graboDiferenciaCambio RESULT Fin: ' . $result . '<br>');
		
		if ( $result )
		{ return $result;}
		
		$result = $object->graboAsientosContables($DIFERENCIA_CAMBIO_IMPORTE
												, $ncomp_in_c
												, $DIFERENCIA_CAMBIO_TCOMP_IN_C
												, $DIFERENCIA_CAMBIO_ID_ASIENTO_MODELO_CP );
		
        return ($result, $ncomp_in_c); 
}

sub TraigoImpNCasoc {
	my $object		= shift;
	my $n_comp_fac	= shift;
	
	$Std::Config::debugging_digikol->ShowOnDebug('En TraigoImpNCasoc FACTURA: ' . $n_comp_fac . " --- "  . '<br>');
	my $importe_nc_cotizop 	= 0.0;
	my $importe_nc_cotiznc	= 0.0;
	my $unidades_nc     	= 0.0;

	for ( my $i = 1; $i <= $object->getMaxLine(); $i++) 
    {
		my $signo				= 1;
		if ( $object->getLineProperty('L_NCOMP_APLICA', $i) eq $n_comp_fac)
		{
		
			$Std::Config::debugging_digikol->ShowOnDebug('En TraigoImpNCasoc NC o ND: ' . $object->getLineProperty('L_N_COMP', $i) . " --- "  . '<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('En TraigoImpNCasoc UNIDADES : ' . $object->getLineProperty('L_UNIDADES', $i) . " --- "  . '<br>');
			if ( $object->getLineProperty('L_T_COMP', $i) eq 'N/C' or $object->getLineProperty('L_T_COMP', $i) eq 'NCI')
			{
				$signo = $signo* -1;
			}	
			$unidades_nc = $unidades_nc + ($object->getLineProperty('L_UNIDADES', $i)* $signo);  
			###if ( $object->getProperty('CLAUSULA_PROVEE')){
			if ( $object->getProperty('MON_CTE') eq "0"){
				$importe_nc_cotizop = $importe_nc_cotizop + ( sprintf("%.2f",  $object->getLineProperty('L_UNIDADES', $i) 
				                                                             * $object->getProperty('COTIZACION')))* $signo;
			} else {
			# En el caso que no tenga clausula de diferencia de cambio debe tomar los pesos calculados en el cbte
			#	$importe_nc_cotizop = $importe_nc_cotizop - ( sprintf("%.2f",  $object->getLineProperty('L_UNIDADES', $i) 
			#	                                                             * $object->getLineProperty('L_COTIZACION_CBTE', $i)));
				$importe_nc_cotizop = $importe_nc_cotizop + ( $object->getLineProperty('L_IMPORTE_TO', $i) * $signo);
			}	
			$importe_nc_cotiznc = $importe_nc_cotiznc + ( $object->getLineProperty('L_IMPORTE_TO', $i) * $signo);
			
		}	
	}
	$Std::Config::debugging_digikol->ShowOnDebug('En TraigoImpNCasoc importe_nc_cotizop: ' . $importe_nc_cotizop . " --- "  . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('En TraigoImpNCasoc importe_nc_cotiznc: ' . $importe_nc_cotiznc . " --- "  . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('En TraigoImpNCasoc unidades_nc: ' 		. $unidades_nc . " --- "  . '<br>');
	
	
	return $importe_nc_cotizop, $importe_nc_cotiznc, $unidades_nc ;
  
}


sub graboAsientosContables 
{
	my $object 						  = shift;
	my $DIFERENCIA_CAMBIO_IMPORTE     = shift ; 
	my $DIFERENCIA_CAMBIO_NCOMP_IN_C  = shift ;   
	my $DIFERENCIA_CAMBIO_TCOMP_IN_C  = shift ; 
	my $DIFERENCIA_CAMBIO_TIPO_ASIEN  = shift ; 
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $result    = "";
		   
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
    ##$txtconsulta  .= "  ,[USUARIO_CONTABILIZACION] ,[FECHA_CONTABILIZACION] ,[TERMINAL_CONTABILIZACION] ";
    $txtconsulta  .= " ,[TRANSFERIDO_CN]) ";
    $txtconsulta  .= " VALUES ("; 
	$txtconsulta  .= " "	.	$id_asiento_comprobante_cp . " ";
    $txtconsulta  .= ", "	.	$DIFERENCIA_CAMBIO_NCOMP_IN_C . "";
	$txtconsulta  .= ", 'N'";   	### [ASIENTO_ANULACION]
    $txtconsulta  .= ", 'N'";		###  CONTABILIZADO
    # $txtconsulta  .= ", '" 	.	$object->getProperty('COMP_SB_USUARIO_CONTABILIZACION') . "' "; ###  USUARIO_CONTABILIZACION
	# $txtconsulta  .= ", getdate() "	; ###  FECHA_CONTABILIZACION
	# $txtconsulta  .= ", '" 	.	$object->getProperty('COMP_SB_TERMINAL_CONTABILIZACION') . "' "; ###  TERMINAL_CONTABILIZACION
    $txtconsulta  .= ", 'N'";  	#TRANSFERIDO_CN
    $txtconsulta  .= " )";  	

	$Std::Config::debugging_digikol->ShowOnDebug('cabecera en ASIENTO_COMPROBANTE_CP: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	if ( $result )	{ return $result;}
	
	#=========================================================
	# GENERO ID DE ASIENTO CONTABLE Y GRABO RENGLON 1
	#=========================================================
	# $queryst  = "SELECT ID_CUENTA, D_H, DESC_LEYENDA_RENGLON " ;
    # $queryst .= "  FROM " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablarenglon_modelo_cp;
    # $queryst .= " WHERE ID_ASIENTO_MODELO_CP = " . $DIFERENCIA_CAMBIO_TIPO_ASIEN . "";
    # $queryst .= "   AND NRO_RENGLON_MODELO_CP      = 1 " ;
   
    # my $cta_haber_rec   = $query->queryrecord($queryst);
	# my $tipo_asiento	= "";
	# my $tipo_asiento_2	= "";
	# my $renglon			= 1;
    
	# if ($cta_haber_rec->{'D_H'}  eq 'D' )
	# {
		# $tipo_asiento 	= "D";
		# $tipo_asiento_2 = "H";
	# } else {
		# $tipo_asiento 	= "H";
		# $tipo_asiento_2 = "D";
	# }
		
	# $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . 
										# "SEQUENCE_ASIENTO_CP AS id_asiento_cp_next " ;
	# my $id_asiento_cp_rec     = $query->queryrecord($queryst);
	# my $id_asiento_1 = $id_asiento_cp_rec->{'id_asiento_cp_next'};
	# if (!$id_asiento_1 ) 
		# { return " No se pudo conseguir ID para la tabla ASIENTO_CP ";}
	
	# $Std::Config::debugging_digikol->ShowOnDebug('ID_ASIENTO_CP ( '. $tipo_asiento . 
											# ' : ' . $id_asiento_1 . " --- "  . '<br>');  
	   
    # $txtconsulta   = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_cp; 
    # $txtconsulta  .= "  ([ID_ASIENTO_CP] ,[ID_ASIENTO_COMPROBANTE_CP] ,[NRO_RENGLON_ASIENTO_CP] ";
    # $txtconsulta  .= "    ,[ID_CUENTA],[D_H],[IMPORTE_RENGLON_BASE_CP] ,[IMPORTE_RENGLON_ALTER_CP] ";
    # $txtconsulta  .= "    ,[DESC_LEYENDA],[EDITA_CUENTA]) ";
    # $txtconsulta  .= " VALUES ("; 
	# $txtconsulta  .= "  "	.	$id_asiento_1 					. "";
    # $txtconsulta  .= ", "	.	$id_asiento_comprobante_cp 		. "";
	# $txtconsulta  .= ", "	. 	$renglon;   
    # $txtconsulta  .= ", '" 	. 	$cta_haber_rec->{'ID_CUENTA'} 	. "'";		
    # $txtconsulta  .= ", '"  .  	$tipo_asiento 					. "'";						
	# $txtconsulta  .= ", "	.	$DIFERENCIA_CAMBIO_IMPORTE 		. "";
	# $txtconsulta  .= ", 0.00 ";
    # $txtconsulta  .= ", '' " ;  	
    # $txtconsulta  .= ", 'S'" ;  	### EDITA_CUENTA
    # $txtconsulta  .= " )" ;  	
	# $Std::Config::debugging_digikol->ShowOnDebug('genero asiento 1 : ' . $txtconsulta . " --- "  . '<br>');
	# $result = $query->ejecutatran($txtconsulta);
	# if ( $result )	{ return $result;}
		
	# $renglon++;	
	
	# #=========================================================
	# # GENERO ID DE ASIENTO CONTABLE Y GRABO RENGLON 2
	# #=========================================================
    # $txtconsulta   = " SELECT ct.ID_CUENTA "; 
    # $txtconsulta  .= " FROM " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablaconceptos . "  c,  "
							  # .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablacuentas . "  ct  ";
    # $txtconsulta  .= " WHERE c.COD_CONCEP = 'DIF' "; 
	# $txtconsulta  .= "   AND c.IMPUTACION = ct.COD_CUENTA "; 
      
    # $Std::Config::debugging_digikol->ShowOnDebug('agrupo importes: ' . $txtconsulta . " --- "  . '<br>');  
    # my $cta_diferencia   = $query->queryrecord($txtconsulta);
	
	# $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . 
										# "SEQUENCE_ASIENTO_CP AS id_asiento_cp_next " ;
	# my $id_asiento_cp_rec     = $query->queryrecord($queryst);
	# my $id_asiento_2 = $id_asiento_cp_rec->{'id_asiento_cp_next'};
	# if (!$id_asiento_2 ) 
		# { return " No se pudo conseguir ID para la tabla ASIENTO_CP ";}
	
	# $Std::Config::debugging_digikol->ShowOnDebug('ID_ASIENTO_CP ( '. $tipo_asiento_2 . 
											# ') : ' . $id_asiento_2 . " --- "  . '<br>');  
	   
    # $txtconsulta   = "INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaasiento_cp; 
    # $txtconsulta  .= "  ([ID_ASIENTO_CP] ,[ID_ASIENTO_COMPROBANTE_CP] ,[NRO_RENGLON_ASIENTO_CP] ";
    # $txtconsulta  .= "    ,[ID_CUENTA],[D_H],[IMPORTE_RENGLON_BASE_CP] ,[IMPORTE_RENGLON_ALTER_CP] ";
    # $txtconsulta  .= "    ,[DESC_LEYENDA],[EDITA_CUENTA]) ";
    # $txtconsulta  .= " VALUES ("; 
	# $txtconsulta  .= "  "	.	$id_asiento_2 					. "";
    # $txtconsulta  .= ", "	.	$id_asiento_comprobante_cp 		. "";
	# $txtconsulta  .= ", "	. 	$renglon;   
    # $txtconsulta  .= ", '" 	. 	$cta_diferencia->{'ID_CUENTA'} 	. "'";		
    # $txtconsulta  .= ", '"  .  	$tipo_asiento_2 				. "'";						
	# $txtconsulta  .= ", "	.	$DIFERENCIA_CAMBIO_IMPORTE 		. "";
	# $txtconsulta  .= ", 0.00 ";
    # $txtconsulta  .= ", '' " ;  	
    # $txtconsulta  .= ", 'S'" ;  	### EDITA_CUENTA
    # $txtconsulta  .= " )" ;  	
	# $Std::Config::debugging_digikol->ShowOnDebug('genero asiento 2 : ' . $txtconsulta . " --- "  . '<br>');
	# $result = $query->ejecutatran($txtconsulta);
	# if ( $result )	{ return $result;}
		
	my $txtconsulta  = "" ;
    $txtconsulta  .= "INSERT INTO " .  $object->getProperty('sucursal_dblink') . $Tango::Config::tablancrenglones ; 
	$txtconsulta  .= " ([FILLER],[COD_CONCEP],[FECHA_MOV],[IMPORTE_NE]"; 
    $txtconsulta  .= ",[IMP_NETO_P],[IMPORT_PAN],[NCOMP_IN_C],[N_RENGL_C]";
    $txtconsulta  .= ",[TCOMP_IN_C],[COD_CLASIF],[IMPORTE_EXENTO], [IMPORTE_GRAVADO])"; 
    $txtconsulta  .= " VALUES ("; 
    $txtconsulta  .= "'"  	.  $object->getProperty('FILLER') . "'";
    $txtconsulta  .= ", 'DIF'";
    $txtconsulta  .= ", getdate()";
    $txtconsulta  .= ", "  	.  $DIFERENCIA_CAMBIO_IMPORTE . "";
	$txtconsulta  .= ", "  	.  $DIFERENCIA_CAMBIO_IMPORTE . "";
	$txtconsulta  .= ", "  	.  $DIFERENCIA_CAMBIO_IMPORTE . "";
    $txtconsulta  .= ", "   .  $DIFERENCIA_CAMBIO_NCOMP_IN_C . "";
    $txtconsulta  .= ", 1 ";  								# N_RENGLON
    $txtconsulta  .= ", '"  .  $DIFERENCIA_CAMBIO_TCOMP_IN_C . "'";
    $txtconsulta  .= ", ''"  ;    #COD CLASIFICACION
    $txtconsulta  .= ", " 	.  $DIFERENCIA_CAMBIO_IMPORTE . "";    #IMPORTE EXENTO
	$txtconsulta  .= ", 0.00";    #IMPORTE GRAVADO
    $txtconsulta  .= " )";    #

    $Std::Config::debugging_digikol->ShowOnDebug('gen registro conceptos renglon: ' . $txtconsulta . " --- "  . '<br>');
    $result = $query->ejecutatran($txtconsulta);
    if ( $result ) { return $result;}
    
 	return $result;
}

sub graboLogFactura {
  my $object  = shift;
  
  #=======================================
  # Grabo Log 
  #=======================================
  my $query       = Std::Query->new( $object->{'CONEXION'} );
  my $result    = "";
    
    my $txtconsulta  = "" ;
    $txtconsulta  .= "INSERT INTO isa_log_comprobantes_tango"; 
    $txtconsulta  .= "(t_comp,n_comp,cod_provee,usuario, fecha_alta, estado)"; 
    $txtconsulta  .= " VALUES ("; 
  $txtconsulta  .= "'"  .  $object->getProperty('T_COMP') . "'";
    $txtconsulta  .= ", '"  .  $object->getProperty('N_COMP') . "'";
  $txtconsulta  .= ", '"  .  $object->getProperty('COD_PROVEE') . "'";
    $txtconsulta  .= ", '"  .  $object->getProperty('LOG_USUARIO') . "'";
  $txtconsulta .= " ,  "   . 'getdate()'             . "  ";
    $txtconsulta  .= ", 'ACTIVO')";    #
  
  $Std::Config::debugging_digikol->ShowOnDebug('Grabo Log Factura: ' . $txtconsulta . " --- "  . '<br>');
  $result = $query->ejecutatran($txtconsulta);
  
  return $result;
  
}

sub graboImpuestosOtros {
  my $object  = shift;
  
  my $query       = Std::Query->new( $object->{'CONEXION'} );
  my $result    = "";

  my $txtconsulta  = "" ;
  $Std::Config::debugging_digikol->ShowOnDebug('Codigos: ' . $Tango::Config::codigo_impuesto_perc_ib . " --- "  . 
                                $Tango::Config::codigo_impuesto_perc_iva . 
                          '<br>');
    
  if ( $object->getProperty('A_COD_CUENTA_PERC') )
  {
    $txtconsulta   = "INSERT INTO isa_impuestos_otros_tango"; 
    $txtconsulta  .= "([FILLER] ,[COD_IMPUES] ,[COD_PROVEE] ,[F_COMP] ";
    $txtconsulta  .= " ,[IMPORTE],[NCOMP_IN_C] ,[TCOMP_IN_C] ,[COD_PROV] ,[COD_SII])"; 
    $txtconsulta  .= " VALUES ("; 
    $txtconsulta  .= "'"  .  $object->getProperty('FILLER') . "'";
      $txtconsulta  .= ", "  .  $Tango::Config::codigo_impuesto_perc_ib . "";
    $txtconsulta  .= ", '"  .  $object->getProperty('COD_PROVEE') . "'";
    $txtconsulta  .= ", '"  .   $object->getProperty('FECHA_EMIS') . "'"; 
    $txtconsulta  .= " , "  .  $object->getProperty('A_IMPORTE_IB') . "";
    $txtconsulta  .= ", "  .  $object->getProperty('NCOMP_IN_C') . "";
    $txtconsulta  .= ", '"  .  $object->getProperty('TCOMP_IN_C') . "'";
    $txtconsulta  .= ", '" .  $object->getProperty('COD_PROV') . "'";
    $txtconsulta  .= ", '" .   $object->getProperty('COD_SII') . "'";
    $txtconsulta  .= " )";    #
    
    $Std::Config::debugging_digikol->ShowOnDebug('gen registro percepcion de ingresos brutos en tabla impuestos: ' . $txtconsulta . " --- "  . '<br>');
    $result = $query->ejecutatran($txtconsulta);
    if ( $result )
      { return $result;}
  }
  
  if ( $object->getProperty('A_COD_CUENTA_IVA_PERC') )
  {
  
    $txtconsulta  = "INSERT INTO isa_impuestos_otros_tango"; 
    $txtconsulta  .= "([FILLER] ,[COD_IMPUES] ,[COD_PROVEE] ,[F_COMP] ";
    $txtconsulta  .= " ,[IMPORTE],[NCOMP_IN_C] ,[TCOMP_IN_C] ,[COD_PROV] ,[COD_SII])"; 
    $txtconsulta  .= " VALUES ("; 
    $txtconsulta  .= "'"  .  $object->getProperty('FILLER') . "'";
      $txtconsulta  .= ", "  .  $Tango::Config::codigo_impuesto_perc_iva . "";
    $txtconsulta  .= ", '"  .  $object->getProperty('COD_PROVEE') . "'";
    $txtconsulta  .= ", '"  .   $object->getProperty('FECHA_EMIS') . "'"; 
    $txtconsulta  .= " , "  .  $object->getProperty('A_IMPORTE_IVA_PERC') . "";
    $txtconsulta  .= ", "  .  $object->getProperty('NCOMP_IN_C') . "";
    $txtconsulta  .= ", '"  .  $object->getProperty('TCOMP_IN_C') . "'";
    $txtconsulta  .= ", '" .  $object->getProperty('COD_PROV') . "'";
    $txtconsulta  .= ", '" .   $object->getProperty('COD_SII') . "'";
    $txtconsulta  .= " )";    #
    
    $Std::Config::debugging_digikol->ShowOnDebug('gen registro percepcion de IVA en tabla impuestos:: ' . $txtconsulta . " --- "  . '<br>');
    $result = $query->ejecutatran($txtconsulta);
    if ( $result )
      { return $result;}
  }
  return $result;
}

sub getCuentaCompras { 

  my $object  = shift;
  my $v_campo  = shift;
  my $tipo  = shift;
  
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

  my $queryperc    = Std::Query->new($object->{'CONEXION'});
  $queryperc->querymultiple($queryst);
  my $arregloperc    = $queryperc->getfilas();
  my $cantperc       = $queryperc->getcantfilas();

  my $combotipo= Std::ComboOpciones->new($v_campo);

  $combotipo->addopcion( '','' );
    for (my $x_perc=0; $x_perc<$cantperc; $x_perc++)
   {
    $combotipo->addopcion($arregloperc->[$x_perc]{'cod_cta'},$arregloperc->[$x_perc]{'descripcio'} );
   }

  return $combotipo;
}  
    
sub GetComboImpuestos {
  my $object  = shift;
  my $v_campo  = shift;
  my $tipo  = shift;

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

  my $queryiva  = Std::Query->new($object->{'CONEXION'});
  $queryiva->querymultiple($queryst);
  my $arregloiva  = $queryiva->getfilas();
  my $cantiva       = $queryiva->getcantfilas();

  my $combotipo= Std::ComboOpciones->new($v_campo);

    for (my $x_iva=0; $x_iva<$cantiva; $x_iva++)
   {
    $Std::Config::debugging_digikol->ShowOnDebug('arregloiva :  -> ' . $arregloiva->[$x_iva]{'codigo_iva'} . " - " .
              $arregloiva->[$x_iva]{'desc_impuesto'} . " - " . $arregloiva->[$x_iva]{'porc_iva'} . "<br> ");    
    $combotipo->addopcion($arregloiva->[$x_iva]{'codigo_iva'},$arregloiva->[$x_iva]{'desc_impuesto'} . " - " . $arregloiva->[$x_iva]{'porc_iva'});
   }

  return $combotipo;
}  
  
sub graboCabeceraOP {
  my $object       = shift;

  #=======================================
  # Grabo la Cabecera de la OP
  #=======================================
  my $query       = Std::Query->new( $object->{'CONEXION'} );
  my $result    = "";
  my $txtconsulta = "";
  
  my $queryst 		= " SELECT NEXT VALUE FOR " . $object->getProperty('sucursal_dblink') . "SEQUENCE_CPA04 AS id_cpa04_next " ;
  my $id_cpa04_rec     = $query->queryrecord($queryst);
			
  my $id_cpa04 = $id_cpa04_rec->{'id_cpa04_next'};
  if (!$id_cpa04 ) 
	{ return " No se pudo conseguir ID para la tabla CPA04 - Cabecera Comprobantes ";}
	
  $txtconsulta = " INSERT INTO  " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobantescpa;
  $txtconsulta .= " ( ";
  $txtconsulta .= "  ID_CPA04, FILLER,  BARRA_FON ";
  $txtconsulta .= "  , CAI,  CAT_IVA,CITI_OPERA, CITI_TIPO, COD_GASTO, COD_PROVEE, ";
  $txtconsulta .= "  COD_SECTOR,  COMP_AFIP, COND_COMPR, CONTABILIZ, CONTFISCAL, COTIZACION ,";
  $txtconsulta .= "  DESPACHO, ESTADO, ESTADO_STK, FECHA_CONT, FECHA_EMIS, ";
  $txtconsulta .= "  FECHA_VTO, IMPORTE_AN, IMPORTE_BO, IMPORTE_EX, IMPORTE_FL,";
  $txtconsulta .= "  IMPORTE_IN, IMPORTE_NE, IMPORTE_TO, INC_II, INC_IVA, LEYENDA,";
  $txtconsulta .= "  LOTE, MON_CTE, N_COMP, N_COMP_FON, NCOMP_IN_C, PORC_BONIF,";
  $txtconsulta .= "  SUBT_EXENT, SUBT_GRAVA, TIPO_ASIEN, TIPO_COMPR, TIPO_IMPOR,";
  $txtconsulta .= "  T_COMP, T_COMP_FON,  TCOMP_IN_C, UNIDADES, COD_IVA1, COD_IVA2, ";
  $txtconsulta .= "  COD_IVA3, COD_IVA4, COD_IVA5, PORC_IVA1, PORC_IVA2, PORC_IVA3,";
  $txtconsulta .= "  PORC_IVA4, PORC_IVA5, IMP_IVA1, IMP_IVA2 , IMP_IVA3 , IMP_IVA4 ,";
  $txtconsulta .= "  IMP_IVA5 , Estado_Aut , HORA , DIFERENCIA, EXPORTADO, NRO_SUCURS, CCONTROL,";
  $txtconsulta .= "  BO_AUTORIZ, DOC_ELECTR , CAICAE_VTO, MO_NO_CRED, INF_IVA, CAICAE , CERRADO, GENERA_ASIENTO, ";
  $txtconsulta .= "  FECHA_INGRESO, HORA_INGRESO, USUARIO_INGRESO, TERMINAL_INGRESO, ";
  $txtconsulta .= "  RG_3685_TIPO_OPERACION_COMPRAS, RG_3685_COMPROBANTE_COMPRAS, RG_3685_IVA_COMISION, ";
  $txtconsulta .= "  BO_TIPO_COMPRA, ESTADO_UNIDADES, COD_CLASIF, TALONARIO, IMPUTACION_MODIFICADA, COD_CPA01, ";
  $txtconsulta .= "  OP_NETO_GRAVADO_PAGO_CUENTA, OP_IMPORTE_TOTAL_PAGO_CUENTA, OP_IMPORTE_SIN_IVA_PAGO_CUENTA ";
  $txtconsulta .= " )VALUES";
  $txtconsulta .= "  ( ";
  $txtconsulta .= "  " 		.   $id_cpa04 ;
  $txtconsulta .= ",'"   	.   $object->getProperty('FILLER') . "'";  
  $txtconsulta .= ", "   	.   $object->getProperty('BARRA_FON') ;  
  $txtconsulta .= ", '"   	.   $object->getProperty('CAI') . "'";  
  $txtconsulta .= ", '"   	.   $object->getProperty('CAT_IVA') . "'";  
  $txtconsulta .= ", '"   	.   $object->getProperty('CITI_OPERA') . "'";  
  $txtconsulta .= ", '"   	.   $object->getProperty('CITI_TIPO') . "'";  
  $txtconsulta .= ", '"   	.   $object->getProperty('COD_GASTO') . "'";  
  $txtconsulta .= ", '"   	.   $object->getProperty('COD_PROVEE') . "'";  
  $txtconsulta .= ", '"   	.   $object->getProperty('COD_SECTOR') . "'";  
  $txtconsulta .= ", "   	.   $object->getProperty('COMP_AFIP') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('COND_COMPR') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('CONTABILIZ') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('CONTFISCAL') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('COTIZACION') ;  
  $txtconsulta .= ", '"   	.   $object->getProperty('DESPACHO') . "'";  
  $txtconsulta .= ", '"   	.   $object->getProperty('ESTADO') . "'";  
  $txtconsulta .= ", '"   	.   $object->getProperty('ESTADO_STK') . "'";  
  $txtconsulta .= ", convert(date,'"   	.   $object->getProperty('FECHA_EMIS') . "')";   ## FECHA_CONT
  $txtconsulta .= ", convert(date,'"   	.   $object->getProperty('FECHA_EMIS') . "')";  
  $txtconsulta .= ", convert(date,'"   	.   $object->getProperty('FECHA_VTO') . "')";  
  $txtconsulta .= ", "   	.   $object->getProperty('IMPORTE_AN') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('IMPORTE_BO') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('IMPORTE_EX') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('IMPORTE_FL') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('IMPORTE_IN') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('IMPORTE_NE') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('IMPORTE_TO') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('INC_II') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('INC_IVA') ;  
  $txtconsulta .= ", '"   	.   $object->getProperty('LEYENDA') . "'";  
  $txtconsulta .= ", "   	.   $object->getProperty('LOTE') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('MON_CTE') ;  
  $txtconsulta .= ", '"   	.   $object->getProperty('N_COMP') . "'";  
  $txtconsulta .= ", '"   	.   $object->getProperty('N_COMP') . "'";  	# N_COMP_FON
  $txtconsulta .= ", "   	.   $object->getProperty('NCOMP_IN_C') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('PORC_BONIF') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('SUBT_EXENT')  ;  
  $txtconsulta .= ", "   	.   $object->getProperty('SUBT_GRAVA') ;  
  $txtconsulta .= ", '"   	.   $object->getProperty('TIPO_ASIEN') . "'";  
  $txtconsulta .= ", '"   	.   $object->getProperty('TIPO_COMPR') . "'";  
  $txtconsulta .= ", '"   	.   $object->getProperty('TIPO_IMPOR') . "'";  
  $txtconsulta .= ", '"   	.   $object->getProperty('T_COMP') . "'";  
  $txtconsulta .= ", '"   	.   $object->getProperty('T_COMP') . "'";   	## T_COMP_FON
  $txtconsulta .= ", '"   	.   $object->getProperty('TCOMP_IN_C') . "'";  
  $txtconsulta .= ", "   	.   $object->getProperty('UNIDADES') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('COD_IVA1') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('COD_IVA2') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('COD_IVA3') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('COD_IVA4') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('COD_IVA5') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('PORC_IVA1') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('PORC_IVA2') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('PORC_IVA3') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('PORC_IVA4') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('PORC_IVA5') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('IMP_IVA1') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('IMP_IVA2') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('IMP_IVA3') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('IMP_IVA4') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('IMP_IVA5') ;  
  $txtconsulta .= ", '"   	.   $object->getProperty('ESTADO_AUT') . "'";  
  $txtconsulta .= ", '"   	.   $object->getProperty('HORA') . "'";  
  $txtconsulta .= ", '"   	.   $object->getProperty('DIFERENCIA') . "'";  
  $txtconsulta .= ", "   	.   $object->getProperty('EXPORTADO') ;  
  $txtconsulta .= ", "   	.   $object->getProperty('NRO_SUCURS') ;  
  $txtconsulta .= ", '"   	.   $object->getProperty('CCONTRO') . "'";  
  $txtconsulta .= ", "   	.   $object->getProperty('BO_AUTORIZ') ;  
  $txtconsulta .= ", '"   	.   $object->getProperty('DOC_ELECTR') . "'";  
  $txtconsulta .= ", convert(date,'"   	.   $object->getProperty('CAICAE_VTO') . "')";  
  $txtconsulta .= ", '"   	.   $object->getProperty('MO_NO_CRED') . "'";  
  $txtconsulta .= ", '"   	.   $object->getProperty('INF_IVA') . "'";  
  $txtconsulta .= ", '"   	.   $object->getProperty('CAICAE') . "'";
  $txtconsulta .= ", '"   	.   $object->getProperty('CERRADO') . "'";
  $txtconsulta .= ", '"   	.   $object->getProperty('GENERA_ASIENTO') . "'";
  $txtconsulta .= ",  convert(date,GETDATE()) ";
  $txtconsulta .= ", '"   	.   $object->getProperty('HORA') . "'";
  $txtconsulta .= ", '"   	.   $object->getProperty('USUARIO') . "'";
  $txtconsulta .= ", '"   	.   $object->getProperty('TERMINAL') . "'";
  $txtconsulta .= ", '"   	.   $object->getProperty('RG_3685_TIPO_OPERACION_COMPRAS') . "'";
  $txtconsulta .= ", '"   	.   $object->getProperty('RG_3685_COMPROBANTE_COMPRAS') . "'";
  $txtconsulta .= ", "   	.   $object->getProperty('RG_3685_IVA_COMISION') . "";
  $txtconsulta .= ", "   	.   $object->getProperty('BO_TIPO_COMPRA') ; 
  $txtconsulta .= ", '"   	.   $object->getProperty('ESTADO') . "'";
  $txtconsulta .= ", '"   	.   $object->getProperty('COD_CLASIF') . "'";
  $txtconsulta .= ", "   	.   $object->getProperty('TALONARIO') . " ";
  $txtconsulta .= ", '"   	.   $object->getProperty('IMPUTACION_MODIFICADA') . "'";
  $txtconsulta .= ", '"   	.   $object->getProperty('COD_PROVEE') . "'";
  $txtconsulta .= ", "   	.   $object->getProperty('OP_NETO_GRAVADO_PAGO_CUENTA') . " ";
  $txtconsulta .= ", "   	.   $object->getProperty('OP_IMPORTE_TOTAL_PAGO_CUENTA') . " ";
  $txtconsulta .= ", "   	.   $object->getProperty('OP_IMPORTE_SIN_IVA_PAGO_CUENTA') . " ";
  $txtconsulta .= " )" ;
  
  $Std::Config::debugging_digikol->ShowOnDebug('GENERO COMP OP - CPA04: ' . $txtconsulta . " --- "  . '<br>');
  $Std::Config::debugging_digikol->ShowOnDebug(' #============== GEN OP ================' . '<br>');
  $Std::Config::debugging_digikol->ShowOnDebug(' # ' .  $object->getProperty('T_COMP') . '-' .  $object->getProperty('N_COMP')  . '<br>');
  $Std::Config::debugging_digikol->ShowOnDebug(' # PESOS ->' .  $object->getProperty('IMPORTE_TO') . ' USD -> ' .  $object->getProperty('UNIDADES')  . '<br>');
  $Std::Config::debugging_digikol->ShowOnDebug(' # MONEDA ->' .  $object->getProperty('MON_CTE') . ' ESTADO -> ' .  $object->getProperty('ESTADO')  . '<br>' );
  $Std::Config::debugging_digikol->ShowOnDebug(' #============== GEN OP ================' . '<br>');
  $result = $query->ejecutatran($txtconsulta);
  
   if (!$result)
	{ $object->setProperty('ID_CPA04', $id_cpa04);}
    
  return $result;

}

sub graboCotizacionOP {
  my $object       = shift;

  #=======================================
  # Grabo la Cabecera de la OP
  #=======================================
  my $query       = Std::Query->new( $object->{'CONEXION'} );
  my $result    = "";
  my $txtconsulta = "";
  
  $txtconsulta = " INSERT INTO " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablates_cotizsb ;
  $txtconsulta .= " ( ID_COMPROBANTE_COTIZACION_SB, ";
  $txtconsulta .= "  ID_MONEDA, ";
  $txtconsulta .= "  ID_TIPO_COTIZACION, ";
  $txtconsulta .= "  COTIZACION, ";
  $txtconsulta .= "  ID_SBA02,  ";
  $txtconsulta .= "  N_COMP,  ";
  $txtconsulta .= "  BARRA ";
  $txtconsulta .= " ) VALUES ";
  $txtconsulta .= "  ( NEXT VALUE FOR " .  $object->getProperty('sucursal_dblink') . "SEQUENCE_COMPROBANTE_COTIZACION_SB  "; 
  $txtconsulta .= ", 2" ;     #  ID_MONEDA
  $txtconsulta .= ", 1 " ;    #  ID_TIPO_COTIZACION
 $txtconsulta .= ", "   	. $object->getProperty('COTIZACION') ;  
  $txtconsulta .= ", "  	. $object->getProperty('TMC_ID_SBA02') ;    #  ID_SBA02 -- CAMBIADO X MQ 01-12-2024 ,antes estaba el codigo 3
  $txtconsulta .= ", '"  	. $object->getProperty('N_COMP') . "'" ; 
  $txtconsulta .= ", 0 " ;    #  BARRA
  $txtconsulta .= " ) " ;

  $Std::Config::debugging_digikol->ShowOnDebug('GENERO COMP Cotizacion OP - COMPROBANTE_COTIZACION_SB: ' 
                                              . $txtconsulta . " --- "  . '<br>');
  $result = $query->ejecutatran($txtconsulta);
  
  return $result;

}

sub existeOP() {
  my $object      = shift;
  
    
  my $queryst="";
  my $query      = Std::Query->new( $object->{'CONEXION'} );
  my $result = "";

  $queryst.="SELECT 'Y' existe ";
  $queryst.=" FROM ";
  $queryst.="  isa_comprobantes_cpa_tango ";
  $queryst.=" WHERE T_COMP   = '" . $object->getProperty('T_COMP') . "' ";
  $queryst.="   AND N_COMP    =  '" . $object->getProperty('N_COMP') . "' ";
  $queryst.="   AND COD_PROVEE = '" . $object->getProperty('COD_PROVEE') . "' ";
  
  $Std::Config::debugging_digikol->ShowOnDebug('Existe esta OP ??? : ' . $queryst . " --- "  . '<br>');
  my $existe_rec       = $query->queryrecord($queryst);
  
  return $existe_rec->{'existe'} ;
  
}  

sub getNcomp_in_COP {
  my $object  = shift;

  ###$Std::Config::debugging_digikol->ShowOnDebug(' + getNcomp_in_COP  ' . '<br>');
  
  my $queryst     = "SELECT max(NCOMP_IN_C)  + 1 as NCOMP_IN_C ";
  $queryst        .= "FROM " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobantescpa . " ";
  $queryst        .= "WHERE T_COMP = 'O/P'";
  my $queryncomp    = Std::Query->new($object->{'CONEXION'});
  my $ncomp_rec     = $queryncomp->queryrecord($queryst);

  ###$Std::Config::debugging_digikol->ShowOnDebug('NCOMP_IN_C: ' .  $ncomp_rec->{'NCOMP_IN_C'} . " --- "  . '<br>');    

  
  return $ncomp_rec->{'NCOMP_IN_C'};
  
}

sub getNcomp_in_C {
  my $object      = shift;

  $Std::Config::debugging_digikol->ShowOnDebug(' + getNcomp_in_C  ' . '<br>');

  # De esta forma se actualiza y se recupera el valor actualizado.
  # esto junto con el inicio de la transaccion aseguran la generacion del ultimo nro.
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
       $queryst  = 'SELECT NCOMP_IN_C ';
	   $queryst .= 'FROM  ' . $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobantescpa . ' ';
	   $queryst .= 'WHERE  NCOMP_IN_C = ' .  $prox_n_int;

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
    if ($prox_n_int > $ncomp_rec->{'PROX_N_INT'} ) {
	   if ( $object->getProperty('id_sucursal') eq 1 || $object->getProperty('id_sucursal') eq 7 || $object->getProperty('id_sucursal') eq 8  )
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
  $Std::Config::debugging_digikol->ShowOnDebug(' - getNcomp_in_C result: ' . $result . '<br>');
  return ($prox_n_int ,   $result );
  
#DECLARE @vnint table (
#    PROX_N_INT nvarchar(max));
#UPDATE cpa10 
#SET   PROX_N_INT = PROX_N_INT + 1
#OUTPUT inserted.PROX_N_INT INTO @vnint  ; 
#SELECT PROX_N_INT 
#FROM @vnint;
  
}

sub getNextNroComprobanteOP {
    my $object  = shift;
    my $query	= shift;
	
	#=======================================
	# Obtengo Ultimo Nro de Orden de OP - CPA56
	#=======================================
	my $result = "";
		
	my $txtconsulta = "";
	$txtconsulta .= "SELECT " . $Tango::Config::nro_talonario . ", " . $Tango::Config::camproximonro_oc . ", " . $Tango::Config::sucursal_oc ;
	$txtconsulta .= "  FROM " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablatalonarios_oc;
	$txtconsulta .= "   WHERE TIPO_COMP = 'P' ";

	$Std::Config::debugging_digikol->ShowOnDebug(' getNextNroComprobanteOP ---  <br>: ' . $txtconsulta . " --- "  . '<br>');
	my $id_rec       = $query->queryrecord($txtconsulta);
	my $id_op		 = $id_rec->{$Tango::Config::camproximonro_oc};
	my $sucursal_op	 = $id_rec->{$Tango::Config::sucursal_oc};
	my $nro_talonario= $id_rec->{$Tango::Config::nro_talonario};

	if ( !$id_op) {
		$id_op=1;
	}
	
	
    my $numero_op = Std::Numero->new($id_op);
	my $numero_suc = Std::Numero->new($sucursal_op);
	$object->setProperty('TALONARIO', $nro_talonario);
	$object->setProperty('N_COMP', " " . $numero_suc->CerosIzquierda(5) . $numero_op->CerosIzquierda(8));

	my $proximo_numero = Std::Numero->new($id_op + 1);

	#=======================================
	# Grabo la Cabecera de la Operacion
	#=======================================
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE " .$object->getProperty('sucursal_dblink') . $Tango::Config::tablatalonarios_oc;
	$txtconsulta .= "  SET " . $Tango::Config::camproximonro_oc . " = '"  . $proximo_numero->CerosIzquierda(8) . "' ";
	$txtconsulta .= "   WHERE TIPO_COMP = '" . $Tango::Config::tipo_comp_op . "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('getNextNroComprobanteOP ---  <br> : ' . $txtconsulta . " --- "  . '<br>');

	$result = $query->ejecutatran($txtconsulta);
	
	return $result;

}

sub getNextNroCotizacionComprobantesSB {
    my $object  = shift;
    
    my $queryncomp    = Std::Query->new($object->{'CONEXION'});

    # Obtengo el ultimo numero de la ID_COMPROBANTE_COTIZACION_SB
    my $queryst  = ' ';
    $queryst .= 'DECLARE @vnint table ( '; 
    $queryst .= '     ultimoid nvarchar(max)); '; 
    $queryst .= ' UPDATE ' . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaproviderid;
    $queryst .= ' SET ultimoid = ultimoid + 1';
    $queryst .= ' OUTPUT inserted.ultimoid INTO @vnint '; 
    $queryst .= ' WHERE tabla = \'COMPROBANTE_COTIZACION_SB\'; ';
    $queryst .= ' SELECT ultimoid as ID_COMPROBANTE_COTIZACION_SB FROM @vnint; ';
	

    # Obtengo el ultimo numero utilizado 
    my $ncomp_rec 	= $queryncomp->queryrecord($queryst); 

    $Std::Config::debugging_digikol->ShowOnDebug('ID_COMPROBANTE_COTIZACION_SB: ' .  $ncomp_rec->{'ID_COMPROBANTE_COTIZACION_SB'} . " --- "  . '<br>');  
    return ($ncomp_rec->{'ID_COMPROBANTE_COTIZACION_SB'});

}

sub updateCCProveedor {
  my $object  = shift;
  
  $Std::Config::debugging_digikol->ShowOnDebug('PROVEEDOR A ACTUALIZAR: ' . $object->getProperty('COD_PROVEE') . " --- "  . '<br>');
  my $queryst     = " UPDATE " . $object->getProperty('sucursal_dblink') . $Tango::Config::tablaproveedores . 
						" SET [SALDO_CC] 			= [SALDO_CC] + " 			.  $object->getProperty('IMPORTE_TO') .
						"	 ,[SALDO_CC_UNIDADES] 	= [SALDO_CC_UNIDADES] + " 	.  $object->getProperty('UNIDADES') .
              " WHERE COD_PROVEE ='" . $object->getProperty('COD_PROVEE') . "' ";
  $Std::Config::debugging_digikol->ShowOnDebug('update proveedor: ' . $queryst . " --- "  . '<br>');
  my $queryncomp    = Std::Query->new($object->{'CONEXION'});
      
  return $queryncomp->ejecutatran($queryst);
}

sub getBotonera() {
  my $object       = shift;
  my $tipo      = shift;
  

  my $txt_botonera  = "";
  my $id_imagen     = "";
  
  $id_imagen = $object->getImagen();

  ### Seteo imagen para el boton Ver o Consultar
  my $tagimgview  = Std::HTMLObject->new();
  $tagimgview->setproperty('tipo','img');
  $tagimgview->setproperty('name','img_view');
  $tagimgview->setproperty('alt','Ver Imagen');
  
  ### Seteo imagen para el boton Ver Inhabilitado
  my $tagimgviewinhab   = Std::HTMLObject->new();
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
      $tagimgview->setproperty('src',    $Std::Theme::botonfacturaasociadaOC);
      $tagimgviewinhab->setproperty('src',$Std::Theme::botonfacturaasociadaOCinhab);
    }

  $tagimgview->setproperty('atributos',$atributos);
  $tagimgviewinhab->setproperty('atributos',$atributos);

  $txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
  $txt_botonera.="  <tr>\n";

  # Armo celda de Visualizacion
  my $linktag = Std::HTMLObject->new();
  $linktag->setproperty('tipo', 'link');
  $linktag->setproperty('name', 'linkview');
  $linktag->setproperty('href',  $Ope::Config::dirimagenes . "/" . $id_imagen . "." . $Ope::Config::ext_img ) ;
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
  

  $txt_botonera.="  </tr>\n";
  $txt_botonera.="</table>\n";

  return $txt_botonera;
}

sub equal {
    my ($A, $B, $dp) = @_;

    return sprintf("%.${dp}g", $A) eq sprintf("%.${dp}g", $B);
}

sub getFormaDePago () {

  my $object    = shift;
  
  my $sucursal_aux = Ope::Sucursal->new( $object->{'CONEXION'}, $object->getProperty('id_sucursal'));
    
  my $queryst="";
  my $query      = Std::Query->new( $object->{'CONEXION'} );
  my $result = "";

  ### Tabla de cuentas de tesorería - SBA01
  $queryst.=" SELECT ctas.COD_CTA, cast(ctas.COD_CTA as varchar) as cuenta_cast "; 
  $queryst.="      , ctas.DESCRIPCIO "; 
  $queryst.="      , ctas.MONEDA_EX  MONEDA"; 
  $queryst.="      , CASE WHEN ctas.MONEDA_EX = 1 THEN 'DOLARES' WHEN ctas.MONEDA_EX = 0 THEN 'PESOS' END MONEDA_CTA ";
  $queryst.=" FROM " . $sucursal_aux->getProperty('dblink')  . $Tango::Config::tablates_cuentas . "  ctas ";
  $queryst.=" WHERE ctas.FONDO = 1 ";
  $queryst.="  AND ctas.COD_CTA <> '111301' ";
  if ( $object->getProperty('id_sucursal') eq 2 )
  {
	 $queryst.="  AND ctas.COD_CTA  in ('111417', '111418') ";
  } else { 
	 $queryst.="  AND ctas.COD_CTA <> '111301' ";
  }	 
  $Std::Config::debugging_digikol->ShowOnDebug('Cuentas Bancarias --> : ' . $queryst . " --- "  . '<br>');
  $query->querymultiple($queryst);
  my $arregloretenciones  = $query->getfilas();       
  my $cantretenciones    = $query->getcantfilas();
  
  return ($arregloretenciones, $cantretenciones) ;

}

sub getRetencionesProveedor () {

  my $object    = shift;
  my $tipo    = shift;
  my $cod_reten  = shift;
  
    
  my $queryst="";
  my $query      = Std::Query->new( $object->{'CONEXION'} );
  my $result = "";

  $queryst.=" SELECT pret.COD_PROVEE, pret.COD_RETEN, pret.TIPO_RETEN,  ";
  $queryst.="    CASE pret.TIPO_RETEN "; 
  $queryst.="       WHEN 'G' THEN  'Ganancias' ";
  $queryst.="       WHEN 'I' THEN  'I.V.A.' ";
  $queryst.="       WHEN 'B' THEN  'I. Brutos' ";
  $queryst.="       WHEN 'O' THEN  'Otras' ";
  $queryst.="    END  TIPO_RETEN_DESC, ";
  $queryst.="    ret.DESCRIPCIO, "; 
  $queryst.="    ret.COD_ANEXO, ";
  $queryst.="    ret.CUE_FONDOS, ret.MINIMO, ret.NO_IMPONIB, ret.PORCE_RET, ";
  $queryst.="    ret.DES_TRA, ret.HAS_TRA, ret.IMP_FIJO ";
  $queryst.=" FROM "  	. $object->getProperty('sucursal_dblink')  . $Tango::Config::tablaretxproveedor . " pret, " 
						. $object->getProperty('sucursal_dblink')  . $Tango::Config::tablaretenciones . "  ret ";
  $queryst.=" WHERE pret.COD_PROVEE  = '" .   $object->getProperty('COD_PROVEE') . "' ";
  $queryst.="   AND pret.COD_RETEN   = ret.COD_RETEN ";
  $queryst.="   AND pret.TIPO_RETEN   = ret.TIPO_RETEN ";
  if ( $tipo ){
    $queryst.="   AND pret.TIPO_RETEN   = '" . $tipo . "' ";
  }
  if ( $cod_reten ){
    $queryst.="   AND pret.COD_RETEN   = '" . $cod_reten . "' ";
  }
  $queryst.=" ORDER BY pret.TIPO_RETEN, pret.COD_RETEN ";
  
  $Std::Config::debugging_digikol->ShowOnDebug('Existen retenciones ??? : ' . $queryst . " --- "  . '<br>');
  $query->querymultiple($queryst);
  my $arregloretenciones  = $query->getfilas();       
  my $cantretenciones    = $query->getcantfilas();
  
  return ($arregloretenciones, $cantretenciones) ;
  
}

sub getRetencion () {

  my $object    = shift;
  my $tipo    = shift;
  my $cod_reten  = shift;
  
    
  my $queryst="";
  my $query      = Std::Query->new( $object->{'CONEXION'} );
  my $result = "";

  $queryst.=" SELECT ret.COD_RETEN, ret.TIPO_RETEN,  ";
  $queryst.="    CASE ret.TIPO_RETEN "; 
  $queryst.="       WHEN 'G' THEN  'Ganancias' ";
  $queryst.="       WHEN 'I' THEN  'I.V.A.' ";
  $queryst.="       WHEN 'B' THEN  'I. Brutos' ";
  $queryst.="       WHEN 'O' THEN  'Otras' ";
  $queryst.="    END  TIPO_RETEN_DESC, ";
  $queryst.="    ret.DESCRIPCIO, "; 
  $queryst.="    ret.COD_ANEXO, ";
  $queryst.="    ret.CUE_FONDOS, ret.MINIMO, ret.NO_IMPONIB, ret.PORCE_RET, ";
  $queryst.="    ret.DES_TRA, ret.HAS_TRA, ret.IMP_FIJO ";
  $queryst.=" FROM " .   $object->getProperty('sucursal_dblink')  . $Tango::Config::tablaretenciones . "  ret ";
  $queryst.=" WHERE ret.TIPO_RETEN  = '" . $tipo . "' ";
  $queryst.="   AND ret.COD_RETEN   = '" . $cod_reten . "' ";
  $queryst.=" ORDER BY ret.TIPO_RETEN, ret.COD_RETEN ";
  
  $Std::Config::debugging_digikol->ShowOnDebug('Existen retenciones  en getretencion ??? : ' . $queryst . " --- "  . '<br>');
  $query->querymultiple($queryst);
  my $arregloretenciones  = $query->getfilas();       
  my $cantretenciones    = $query->getcantfilas();
  
  return ($arregloretenciones, $cantretenciones) ;
  
}

sub getRetencionAcumulada () {
  my $object     	= shift;
  my $tipo_reten 	= shift;
  my $cod_reten		= shift;
  my $cod_prove  	= shift;
  my $pay_date   	= shift;  
    
  $Std::Config::debugging_digikol->ShowOnDebug('+ getRetencionAcumulada '  . '<br>');
  my $queryst ="";
  my $query   = Std::Query->new( $object->{'CONEXION'} );
  my $result  = "";

  $queryst .=" SELECT SUM(ret.IMP_PAGO)  IMP_PAGO, ";
  $queryst .="        SUM(ret.IMP_RETEN) IMP_RETEN, "; 
  $queryst .="        ret.TIPO_RETEN, "; 
  $queryst .="        ret.COD_PROVEE "; 
  $queryst .=" FROM   " .   $object->getProperty('sucursal_dblink')  . $Tango::Config::tablaretacumuladas  . "  ret ";
  $queryst .=" WHERE ret.TIPO_RETEN      = '" . $tipo_reten . "' ";
  $queryst .="   AND ret.COD_PROVEE     = '" . $cod_prove . "' ";
  $queryst .="   AND ret.COD_RETEN     = '" . $cod_reten . "' ";
  $queryst .="   AND YEAR (ret.FEC_RET) = YEAR  ('" . $pay_date  . "') ";
  $queryst .="   AND MONTH(ret.FEC_RET) = MONTH ('" . $pay_date  . "') ";
  $queryst .=" GROUP BY ret.COD_PROVEE, ret.TIPO_RETEN ";
  
  $Std::Config::debugging_digikol->ShowOnDebug('Existen retenciones ??? : ' . $queryst . " --- "  . '<br>');
  my $reten_acum_rec  =  $query->queryrecord($queryst);
  
  $Std::Config::debugging_digikol->ShowOnDebug('IMP_PAGO : ' . $reten_acum_rec->{'IMP_PAGO'} . " --- "  . '<br>');
  $Std::Config::debugging_digikol->ShowOnDebug('IMP_RETEN : ' . $reten_acum_rec->{'IMP_RETEN'} . " --- "  . '<br>');
  $Std::Config::debugging_digikol->ShowOnDebug('- getRetencionAcumulada '  . '<br>');
  return ($reten_acum_rec) ;
  
}

1;
