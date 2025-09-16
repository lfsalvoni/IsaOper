#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use Date::Simple('date','today','ymd');
use CGI;
use Std::Config;
use Tango::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Ope::Config;
use Ope::Operacion;
use Std::HTMLObject;
use Tango::Recibo;
use Ope::OpeListado;
use Spreadsheet::WriteExcel;
use Excel::Writer::XLSX;
use MIME::QuotedPrint;
use MIME::Base64;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="lisfinancieros";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_operacion_input	= $param->getparam("id");
my $id_puerto_input		= $param->getparam("puerto");
my $action				= $param->getparam("action");

if (!($action))
	{$action = "filtros";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";
my $arreglooperaciones ;
my $cantoperaciones = 0;

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);

&PresentoPantalla($action, $txt_errores);
	
exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";
	my $mov_clie_flag = "N";
	if ($action eq "filtros")
		{
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formlisfinancieros);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
		
			my $v_combo_listado		= &armocombolistado('tipolistado',$forminput->getfield('tipolistado'));			
			my $v_combo_salida		= &armocombosalida('salida',    $forminput->getfield('salida'));
			##$camposform->{'tipolistado'}    = $v_combo_listado->gethtml();
			$camposform->{'tipolistado'}      =  $v_combo_listado->gethtml('N', '', 'value', 'asc');
			$camposform->{'salida'}    		= $v_combo_salida->gethtml();
						
			#==== fecha_desde 
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_desde');
			$campoaux->setproperty('value',$forminput->getfield('fecha_desde'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_desde'}	= $campoaux->gethtml();
			#==== fecha_hasta 
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_hasta');
			$campoaux->setproperty('value',$forminput->getfield('fecha_hasta'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_hasta'}	= $campoaux->gethtml();
			
			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgilisfinancieros . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "listar")
		{			
		     $Std::Config::debugging_digikol->ShowOnDebug('Tipo Listado : ' . $forminput->getfield('tipolistado') . '  <br>');   
			if ($forminput->getfield('tipolistado') eq "CAJA" ){
					# Listado CAJA - Listado resumen de movimientos económicos por día
					#		Fecha | FDA |  Cancel | Total FDA | Total Cancel
					#
					($arreglooperaciones, $cantoperaciones) = ObtengoInfoCabOperacionCAJA($forminput);					
					my $resultado =&listoOperacionesCAJA($arreglooperaciones, $cantoperaciones, 
														$forminput->getfield('salida'), $forminput->getfield('fecha_desde'),
														$forminput->getfield('fecha_hasta'));	
					if ( $forminput->getfield('salida') eq 'EX')
						{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
					else	
						{$pantalla=$resultado;}
			} elsif ($forminput->getfield('tipolistado') eq "REC" ){
					# Listado CAJA - Listado resumen de movimientos económicos por día
					#		Fecha | FDA |  Cancel | Total FDA | Total Cancel
					#
					
					($arreglooperaciones, $cantoperaciones) = ObtengoInfoREC($forminput);					
					my $resultado =&listoRecibos($arreglooperaciones, $cantoperaciones, $forminput->getfield('salida'));	
					if ( $forminput->getfield('salida') eq 'EX')
						{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
					else	
						{$pantalla=$resultado;}
			}  elsif ($forminput->getfield('tipolistado') eq "RECNAVI" ){
					# Listado CAJA - Listado resumen de movimientos económicos por día
					#		Fecha | FDA |  Cancel | Total FDA | Total Cancel
					#
					
					($arreglooperaciones, $cantoperaciones) = ObtengoInfoRECNAVI($forminput);					
					my $resultado =&listoRecibos($arreglooperaciones, $cantoperaciones, $forminput->getfield('salida'));	
					if ( $forminput->getfield('salida') eq 'EX')
						{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
					else	
						{$pantalla=$resultado;}
			} elsif ($forminput->getfield('tipolistado') eq "RECCUSA" ){
					
					
					($arreglooperaciones, $cantoperaciones) = ObtengoInfoRECCUSA($forminput);					
					my $resultado =&listoRecibos($arreglooperaciones, $cantoperaciones, $forminput->getfield('salida'));	
					if ( $forminput->getfield('salida') eq 'EX')
						{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
					else	
						{$pantalla=$resultado;}
			} elsif ($forminput->getfield('tipolistado') eq "REVOP" ){
					
					
					($arreglooperaciones, $cantoperaciones) = ObtengoInfoOpesFaltantes($forminput);					
					my $resultado =&listoOpesFaltantes($arreglooperaciones, $cantoperaciones, $forminput->getfield('salida'));	
					# if ( $forminput->getfield('salida') eq 'EX')
						# {$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
					# else	
					{$pantalla=$resultado;}
			} 
			
	}		
	else
		{ $pantalla = "Acción Inválida";}
	

	#===== ARMO PANTALLA

	 my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	    $mensaje->setusuario($usuario);
    	$mensaje->settitulo('Listados Financieros');
    	$mensaje->setcuerpo($pantalla);
    	$mensaje->mostrar();
    
  return 1;
}

sub armocombolistado{
	my $tipolistado     	= shift;
	my $listado_selected 	= shift;
	
	if (!$listado_selected)
		{$listado_selected = "REC";}
	
	my $combolistado= Std::ComboOpciones->new($tipolistado. "\" onChange=\"hideDate(this.options[this.options.selectedIndex].value)",$listado_selected);
	
	###$combolistado->addopcion('CAJA'     ,'RESUMEN FINANCIERO');
	$combolistado->addopcion('REC'      ,'RECIBOS ISA_AR');
	$combolistado->addopcion('RECNAVI'  ,'RECIBOS NAVI');
	$combolistado->addopcion('RECCUSA'  ,'RECIBOS CUSA');
	$combolistado->addopcion('REVOP'  ,'REVISION OPERACIONES FALTANTES TANGO');
	
	return $combolistado;

}


sub armocombosalida{
	my $salida     	= shift;
	my $salida_selected 	= shift;
	
	if (!$salida_selected)
		{$salida_selected = "PT";}
		
	my $combosalida= Std::ComboOpciones->new($salida,$salida_selected);
	
	$combosalida->addopcion('PT'   ,'PANTALLA');
	$combosalida->addopcion('EX'  ,'EXCEL');
	
	return $combosalida;
}


sub ImprimoListadoOperaciones(){
    
    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
    my $tipo_listado        = shift;
 
    my $txt_listado     = "";
    my $numero          = "";
    my $fecha_partida   = "";
    my $saldo           = 0;
    my $op_totales      = "";
    my $sep_campo		= "\t";
	my $sep_registro	= "\n";
	my $tot_proformado      = 0;
	my $tot_desc_inv_cotiz  = 0;
	my $tot_ajustado        = 0;
	my $tot_desc_inv_real   = 0;
	my $tot_fact_provee     = 0;
	my $importe_adelantado_tot = 0;
	my $tot_adel_cli        = 0;
	my $tot_subtotal        = 0;
	my $tot_liquidado       = 0;
	my $tot_saldo           = 0;
	my $tot_pagado          = 0;
	my $tot_ncnd            = 0;
	
	
    $txt_listado    .= armoEncabezadoExcel($sep_campo, $sep_registro, $tipo_listado);
	$txt_listado    .= $sep_registro;
	
	for (my $x_operacion=0; $x_operacion<$cantoperaciones; $x_operacion++)
	 { 	
		my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglooperaciones->[$x_operacion]{'id_operacion'});
		
		my $queryst = "";
        $queryst.=" SELECT  * ";
	    $queryst.=" FROM isa_totales_operaciones";
	    $queryst.=" WHERE 1=1 ";
	    $queryst.=" AND id_operacion = " . $operacionaux->getProperty('id_operacion') ;
	            
	    my $query		= Std::Query->new($conexionbd->conexion());
		my $totales_opeaux	= $query->queryrecord($queryst);
		
	    $fecha_partida      = $operacionaux->getFechaPartida();
	        
	            
		$txt_listado	.= $operacionaux->getProperty('nro_ext_operacion')              . $sep_campo;
    	$txt_listado	.= $arreglooperaciones->[$x_operacion]{'nombre_buque'}          . $sep_campo;
    	$txt_listado	.= $arreglooperaciones->[$x_operacion]{'nombre_cliente'}        . $sep_campo;
    	$txt_listado	.= $fecha_partida                                               . $sep_campo;
    		
    	#Total Proformado
    		$tot_proformado = $tot_proformado + $totales_opeaux->{'tot_proformado'};
		    $numero = Std::Numero->new($totales_opeaux->{'tot_proformado'});
		    my $t_proform	= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.= $t_proform                                   . $sep_campo;
    		
    		
    	#Total Ajustado
    		$tot_ajustado = $tot_ajustado + $totales_opeaux->{'tot_ajustado'};
		    $numero = Std::Numero->new($totales_opeaux->{'tot_ajustado'});
		    my $t_total_real	= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.= $t_total_real                                . $sep_campo;
    		
    	#Total Facturas de proveedor
    		$tot_fact_provee = $tot_fact_provee + $totales_opeaux->{'tot_proveedores'};
		    $numero = Std::Numero->new($totales_opeaux->{'tot_proveedores'});
		    my $t_fact_provee	= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.= $t_fact_provee                              . $sep_campo;
    		
    	#Total Pro-Prc
    		$importe_adelantado_tot = $importe_adelantado_tot + $totales_opeaux->{'tot_adel_prov'};
		    $numero = Std::Numero->new($totales_opeaux->{'tot_adel_prov'});
		    my $t_pro_prc	= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.= $t_pro_prc                              . $sep_campo;
    		
    	#Total Adelantado Cliente
            $tot_adel_cli = $tot_adel_cli + $totales_opeaux->{'tot_adel_cli'};
            $numero = Std::Numero->new($totales_opeaux->{'tot_adel_cli'});
    		my $adel_cli= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.=  $adel_cli                                   . $sep_campo;
    		
   		#Total Pagado
    		$tot_pagado += $totales_opeaux->{'tot_ops'};
            $numero = Std::Numero->new($totales_opeaux->{'tot_ops'});
    		my $t_pag= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.=  $t_pag                                       . $sep_campo;
	            
       #Total Creditos/Debitos
    		$tot_ncnd += $totales_opeaux->{'tot_ncs'};
            $numero = Std::Numero->new($totales_opeaux->{'tot_ncs'} );
    		my $t_ncnd= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.=  $t_ncnd                                       . $sep_campo;

    		
    	#Total Saldo
    		
		##$saldo = $op_totales->{'total_real'} - $imp_adel_cli
    		$saldo = $totales_opeaux->{'tot_adel_cli'}  - $totales_opeaux->{'tot_proveedores'}
    		                        - $totales_opeaux->{'tot_adel_prov'};
    		$Std::Config::debugging_digikol->ShowOnDebug('Saldo: ' . $saldo . '  <br>');                         
            $tot_saldo= $tot_saldo + $saldo;
            $numero = Std::Numero->new($saldo);
    		my $t_saldo= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.=  $t_saldo                                     . $sep_campo;
    		$txt_listado	.= $sep_registro;
        }
  
   	
   $txt_listado	.= $sep_registro;	
   
            $txt_listado	    .= 'TOTALES OPERACIONES '           . $sep_campo;
            $txt_listado	    .= ' '           . $sep_campo;  # Buque
            $txt_listado	    .= ' '           . $sep_campo;  # Cliente
            $txt_listado	    .= ' '           . $sep_campo;  # Fecha Partida
            # Total General Proformado
            $numero = Std::Numero->new($tot_proformado);
    		my $tg_proformado= $numero->FormatoNumero('MONEDA');
            $txt_listado	    .= $tg_proformado           . $sep_campo;
            
            #Total Ajustado
    		$numero = Std::Numero->new($tot_ajustado);
		    my $tg_total_real	= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.= $tg_total_real                                . $sep_campo;
    		
    		
    		#Total Facturas de proveedor
    		$numero = Std::Numero->new($tot_fact_provee);
		    my $tg_fact_provee	= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.= $tg_fact_provee                              . $sep_campo;
    		
    		#Total PRO-PRC
    		$numero = Std::Numero->new($importe_adelantado_tot);
		    my $tg_pro_prc	= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.= $tg_pro_prc                              . $sep_campo;
    		
    		#Total Adelantado Cliente
            $numero = Std::Numero->new($tot_adel_cli);
    		my $tg_adel_cli= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.=  $tg_adel_cli                                   . $sep_campo;
    		
    		
    		#Total Pagado
            $numero = Std::Numero->new($tot_pagado);
    		my $tg_pag= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.=  $tg_pag                                       . $sep_campo;

    		#Total Creditos / Debitos
            $numero       = Std::Numero->new($tot_ncnd);
    		my $tg_ncnd   = $numero->FormatoNumero('MONEDA');
    		$txt_listado	.=  $tg_ncnd                                       . $sep_campo;

    		   		
    		#Total Saldo
    		$numero = Std::Numero->new($tot_saldo);
    		my $tg_saldo= $numero->FormatoNumero('MONEDA');
    		$txt_listado	.=  $tg_saldo                                     . $sep_campo;
    		
       return $txt_listado;
}

sub armoEncabezadoExcel {
	my $p_sep_campo     =    shift;
	my $p_sep_registro  =    shift;
	my $tipo_listado    =    shift;
	

	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	$txt_encabezado .= "Content-Disposition: attachment;filename=operaciones.xls\n\n";

    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_campo . "OPERACIONES"   . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= "Nro Operación"	            . $p_sep_campo ;
    $txt_encabezado .= "Buque"	                    . $p_sep_campo ;
	$txt_encabezado .= "Cliente"                	. $p_sep_campo ;
	$txt_encabezado .= "Fecha Partida"	        	. $p_sep_campo ;
	$txt_encabezado .= "Total Proformado"	        . $p_sep_campo ;
	$txt_encabezado .= "Total Ajustado"	        	. $p_sep_campo ;
	$txt_encabezado .= "Facturas de Proveedores"	. $p_sep_campo ;
	$txt_encabezado .= "PRO-PRC"                	. $p_sep_campo ;
	$txt_encabezado .= "Adelanto de Clientes"      	. $p_sep_campo ;
	$txt_encabezado .= "Pagos Realizados"     	    . $p_sep_campo ;
	$txt_encabezado .= "N/Cs"            	       	. $p_sep_campo ;
	$txt_encabezado .= "Saldo"	                	. $p_sep_campo ;
 
	return $txt_encabezado;		
}

sub armoEncabezadoReporteMovimientoCompletoExcel() {
	
	my $p_sep_campo     =    shift;
	my $p_sep_registro  =    shift;
	my $tipo_listado 	= 	 shift;
	
	

	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	if ( $tipo_listado  eq 'RES') {
		$txt_encabezado .= "Content-Disposition: attachment;filename=movimientosresumen.xls\n\n";
	}else{
		$txt_encabezado .= "Content-Disposition: attachment;filename=movimientoscompleto.xls\n\n";
	}	
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_campo . "MOVIMIENTOS"   . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= "Nro Operación"	            . $p_sep_campo ;
    $txt_encabezado .= "Buque"	                    . $p_sep_campo ;
	$txt_encabezado .= "Cliente"                	. $p_sep_campo ;
	if ( $tipo_listado  eq 'FULL') {
		$txt_encabezado .= "Comprobantes"		      	. $p_sep_campo ;
		$txt_encabezado .= "Fecha"				      	. $p_sep_campo ;
	}	
	$txt_encabezado .= "Dolares"           		    . $p_sep_campo ;
	
	if ( $tipo_listado  eq 'FULL') {
		$txt_encabezado .= "Pesos"           		    . $p_sep_campo ;
	}else{
		$txt_encabezado .= "Estado"           		    . $p_sep_campo ;
		$txt_encabezado .= "Fecha DA"          		    . $p_sep_campo ;
		$txt_encabezado .= "Courier"           		    . $p_sep_campo ;
	}
	return $txt_encabezado;		
}

sub armoEncabezadoReporteClienteMovimientoResumenExcel() {
	
	my $p_sep_campo     =    shift;
	my $p_sep_registro  =    shift;

	
	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	$txt_encabezado .= "Content-Disposition: attachment;filename=movimientosclienteresumen.xls\n\n";
		
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_campo . "RESUMEN DE MOVIMIENTOS POR CLIENTE "   . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
	$txt_encabezado .= "Cliente"                	. $p_sep_campo ;
    $txt_encabezado .= "Nro Operación"	            . $p_sep_campo ;
    $txt_encabezado .= "Buque"	                    . $p_sep_campo ;
	$txt_encabezado .= "Dolares"           		    . $p_sep_campo ;
	
	return $txt_encabezado;		
} # Fin armoEncabezadoReporteClienteMovimientoResumenExcel


sub armoEncabezadoReporteLiquidadoExcel() {
	
	my $p_sep_campo     =    shift;
	my $p_sep_registro  =    shift;
	
	

	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	$txt_encabezado .= "Content-Disposition: attachment;filename=liquidadas.xls\n\n";

    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_campo . "LIQUIDACIONES"   . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= "Nro Operación"	            . $p_sep_campo ;
    $txt_encabezado .= "Buque"	                    . $p_sep_campo ;
	$txt_encabezado .= "Cliente"                	. $p_sep_campo ;
	$txt_encabezado .= "Adelanto de Clientes"      	. $p_sep_campo ;
	$txt_encabezado .= "Liquidado"           	    . $p_sep_campo ;
	
	
	return $txt_encabezado;		
}


sub ObtengoInfoCabOperacionCAJA(){
     my $forminput   	= shift;
	 
	     
	my $f_today;
	my $fecha_desde 		= Std::Fecha->new($forminput->getfield('fecha_desde'));
	$Std::Config::debugging_digikol->ShowOnDebug('Fecha Desde: ' . $fecha_desde->getFecha('DB')  . '  <br>');
	my $fecha_hasta 		= Std::Fecha->new($forminput->getfield('fecha_hasta'));
	$Std::Config::debugging_digikol->ShowOnDebug('Fecha Hasta: ' . $fecha_hasta->getFecha('DB')  . '  <br>');
	 
     
     my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
    
    $queryst.="SELECT ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_evolucion.fecha', 'fecha') . ", ";
	$queryst.=" isa_operaciones_cab.id_operacion, ";
	$queryst.=" isa_operaciones_cab.nro_ext_operacion, ";
	$queryst.=" isa_operaciones_cab.id_cliente, ";
	$queryst.=" isa_operaciones_cab.id_buque ";
	$queryst.="FROM isa_operaciones_cab, ";
	$queryst.=" 	isa_operaciones_evolucion ";
	$queryst.="WHERE isa_operaciones_cab.id_operacion	= isa_operaciones_evolucion.id_operacion ";
	$queryst.="  AND isa_operaciones_evolucion.fecha = (SELECT MAX(fecha) ";
	$queryst.="  										  FROM isa_operaciones_evolucion evo ";
	$queryst.="  										  WHERE isa_operaciones_cab.id_operacion = evo.id_operacion) ";
	$queryst.="  AND  isa_operaciones_evolucion.id_estado = 'SB' ";
	# Filtros
	if ($forminput->getfield('fecha_desde') ne "" )
		{$queryst.="  AND convert(date,isa_operaciones_evolucion.fecha, 105)  >= '" . $fecha_desde->getFecha('DB') . "' ";}
	
	if ($forminput->getfield('fecha_hasta') ne "" ) 
		{$queryst.="  AND convert(date,isa_operaciones_evolucion.fecha, 105) <= '" . $fecha_hasta->getFecha('DB') . "' ";}
	
	$queryst.=" UNION ";
    $queryst.=" SELECT ";
	$queryst.=  $fechaaux->getSqlServerSelect('a.fecha', 'fecha') . ", ";
   	$queryst.=" null id_operacion,";
	$queryst.=" null nro_ext_operacion, ";
	$queryst.=" null id_cliente,";
	$queryst.=" null id_buque ";
	$queryst.="FROM   (SELECT  dateadd(DAY";
	$queryst.="                        , ROW_NUMBER() OVER(ORDER BY id_operacion )";
	$queryst.="                        , GETDATE()- 100) fecha  ";
	$queryst.="		FROM isa_operaciones_cab";
	$queryst.="		) a";
	$queryst.=" WHERE not exists ( SELECT 1";
	$queryst.="                  FROM isa_operaciones_evolucion ioe";
	$queryst.="                  WHERE convert(  DATE";
	$queryst.="								, ioe.fecha"; 
	$queryst.="								, 105)= a.fecha";
	$queryst.="                 )";
	
	# Filtros
	if ($forminput->getfield('fecha_desde') ne "" )
		{$queryst.="  AND convert(date,a.fecha, 105)  >= '" . $fecha_desde->getFecha('DB') . "' ";}
	
	if ($forminput->getfield('fecha_hasta') ne "" ) 
		{$queryst.="  AND convert(date,a.fecha, 105) <= '" . $fecha_hasta->getFecha('DB') . "' ";}
	
	$queryst.=" ORDER BY 1 ASC "; 
			
	$Std::Config::debugging_digikol->ShowOnDebug('Listado Gestion query CAJA: ' . $queryst . '  <br>');                         
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones		= $queryoperaciones->getcantfilas();
	
	
	return ($arreglooperaciones, $cantoperaciones);  
}     
# Fin ObtengoInfoCabOperacionCAJA
    

sub ObtengoInfoREC(){
     my $forminput   	= shift;
	 
	     
	my $f_today;
	my $fecha_desde 		= Std::Fecha->new($forminput->getfield('fecha_desde'));
	$Std::Config::debugging_digikol->ShowOnDebug('Fecha Desde: ' . $fecha_desde->getFecha('DB')  . '  <br>');
	my $fecha_hasta 		= Std::Fecha->new($forminput->getfield('fecha_hasta'));
	$Std::Config::debugging_digikol->ShowOnDebug('Fecha Hasta: ' . $fecha_hasta->getFecha('DB')  . '  <br>');
	 
     
     my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
	$queryst.="SELECT COD_CLIENT, RAZON_SOCI, ";
	$queryst.= $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.=" T_COMP, N_COMP, UNIDADES, COD_CTA, COD_CLASIF, ";
	$queryst.=" CA_973_RECIBO_DE_CANCELACION as tipo_recibo , ";
	$queryst.=" COD_ARTICU, importe_fee ";
	$queryst.=" FROM dbo.RecibosARxcta() ";
	$queryst.=" WHERE 1=1 ";
	# Filtros
	if ($forminput->getfield('fecha_desde') ne "" )
		{$queryst.="  AND convert(date, FECHA_EMIS, 105)  >= '" . $fecha_desde->getFecha('DB') . "' ";}
	
	if ($forminput->getfield('fecha_hasta') ne "" ) 
		{$queryst.="  AND convert(date,FECHA_EMIS, 105) <= '" . $fecha_hasta->getFecha('DB') . "' ";}
	
	$queryst.="  ORDER BY substring( COD_CLASIF, 5,2) + substring(COD_CLASIF, 1,4) DESC, COD_CLIENT "; 
			
	$Std::Config::debugging_digikol->ShowOnDebug('Listado Gestion query REC: ' . $queryst . '  <br>');                         
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones		= $queryoperaciones->getcantfilas();
	return ($arreglooperaciones, $cantoperaciones);  
}     
# Fin ObtengoInfoREC

sub ObtengoInfoRECNAVI(){
     my $forminput   	= shift;
	 
	     
	my $f_today;
	my $fecha_desde 		= Std::Fecha->new($forminput->getfield('fecha_desde'));
	$Std::Config::debugging_digikol->ShowOnDebug('Fecha Desde: ' . $fecha_desde->getFecha('DB')  . '  <br>');
	my $fecha_hasta 		= Std::Fecha->new($forminput->getfield('fecha_hasta'));
	$Std::Config::debugging_digikol->ShowOnDebug('Fecha Hasta: ' . $fecha_hasta->getFecha('DB')  . '  <br>');
	 
     
     my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
	$queryst.="SELECT COD_CLIENT, RAZON_SOCI, ";
	$queryst.= $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.=" T_COMP, N_COMP, UNIDADES, COD_CTA, COD_CLASIF, ";
	$queryst.=" CA_973_RECIBO_DE_CANCELACION as tipo_recibo , ";
	$queryst.=" COD_ARTICU, importe_fee ";
	$queryst.=" FROM dbo.RecibosARxctaNAVI() ";
	$queryst.=" WHERE 1=1 ";
	# Filtros
	if ($forminput->getfield('fecha_desde') ne "" )
		{$queryst.="  AND convert(date, FECHA_EMIS, 105)  >= '" . $fecha_desde->getFecha('DB') . "' ";}
	
	if ($forminput->getfield('fecha_hasta') ne "" ) 
		{$queryst.="  AND convert(date,FECHA_EMIS, 105) <= '" . $fecha_hasta->getFecha('DB') . "' ";}
	
	$queryst.="  ORDER BY substring( COD_CLASIF, 5,2) + substring(COD_CLASIF, 1,4) DESC, COD_CLIENT "; 
			
	$Std::Config::debugging_digikol->ShowOnDebug('Listado Gestion query REC: ' . $queryst . '  <br>');                         
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones		= $queryoperaciones->getcantfilas();
	return ($arreglooperaciones, $cantoperaciones);  
}     
# Fin ObtengoInfoREC    

sub ObtengoInfoRECCUSA(){
     my $forminput   	= shift;
	 
	     
	my $f_today;
	my $fecha_desde 		= Std::Fecha->new($forminput->getfield('fecha_desde'));
	$Std::Config::debugging_digikol->ShowOnDebug('Fecha Desde: ' . $fecha_desde->getFecha('DB')  . '  <br>');
	my $fecha_hasta 		= Std::Fecha->new($forminput->getfield('fecha_hasta'));
	$Std::Config::debugging_digikol->ShowOnDebug('Fecha Hasta: ' . $fecha_hasta->getFecha('DB')  . '  <br>');
	 
     
     my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
	$queryst.="SELECT COD_CLIENT, RAZON_SOCI, ";
	$queryst.= $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.=" T_COMP, N_COMP, UNIDADES, COD_CTA, COD_CLASIF, ";
	$queryst.=" CA_973_RECIBO_DE_CANCELACION as tipo_recibo , ";
	$queryst.=" COD_ARTICU, importe_fee ";
	$queryst.=" FROM dbo.RecibosARxctaCUSA() ";
	$queryst.=" WHERE 1=1 ";
	# Filtros
	if ($forminput->getfield('fecha_desde') ne "" )
		{$queryst.="  AND convert(date, FECHA_EMIS, 105)  >= '" . $fecha_desde->getFecha('DB') . "' ";}
	
	if ($forminput->getfield('fecha_hasta') ne "" ) 
		{$queryst.="  AND convert(date,FECHA_EMIS, 105) <= '" . $fecha_hasta->getFecha('DB') . "' ";}
	
	$queryst.="  ORDER BY substring( COD_CLASIF, 5,2) + substring(COD_CLASIF, 1,4) DESC, COD_CLIENT "; 
			
	$Std::Config::debugging_digikol->ShowOnDebug('Listado Gestion query REC: ' . $queryst . '  <br>');                         
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones		= $queryoperaciones->getcantfilas();
	return ($arreglooperaciones, $cantoperaciones);  
}     
# Fin ObtengoInfoREC   
	
sub ObtengoInfoOpesFaltantes(){
     my $forminput   	= shift;
	 
	my $queryst = " ";
	$queryst.="	SELECT NominationNumber, v.Name as vessel , n.name as NominationType, o.CreatedOn, u.UserName 
				FROM ISAPRODB01.dbo.Operation o 
							LEFT JOIN ISAPRODB01.dbo.NominationTypes n ON ( o.IdNominationType = n.id) , 
					 ISAPRODB01.dbo.Vessel v, 
					 ISAPRODB01.dbo.users u 
				WHERE NOT EXISTS ( SELECT 1 FROM isa_2005_solo_informes.dbo.GVA81 WHERE cod_clasif = nominationNumber COLLATE Modern_Spanish_CI_AS ) 
				   AND o.IdOperationStatus <> 3 
				   AND o.IdVessel = v.id 
				   AND o.IdUserCreatedBy = u.id 
				ORDER BY substring( NominationNumber, 5,2) + substring(NominationNumber, 1,4) DESC " ;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Listado Gestion query Opes Faltantes: ' . $queryst . '  <br>');                         
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones		= $queryoperaciones->getcantfilas();
	return ($arreglooperaciones, $cantoperaciones);  
}     
# Fin  	ObtengoInfoOpesFaltantes

###########################################
# Listado de las Operaciones Consolidades por moviento de Caja - Listado CAJA
###########################################
sub listoRecibos(){

    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
	my $salida				= shift;
	
	
   
	my $listado_html	="";		
	if ( $salida ne 'EX'){
    
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
			
		#==== Header de la Columna F
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_Codclasif');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Operación');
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

		#==== Header de la Columna FECHA_EMIS
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_Cancel');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha Emisión');
		##$tag->setproperty('content','ETS');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_comprobante');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Comprobante');
		##$tag->setproperty('content','ETS');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Importe
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_unidades');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','USD');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		#==== Header de la Columna Cuenta
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cod_cuenta');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Cuenta');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna tipo recibo
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_tiporec');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Cancela?');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Importe Fee
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_impfee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Importe Fee');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
	}	
	
	my $arreglo_listado;
	my $total_unidades	= 0;
	my $total_fee		= 0;
	
	my $ind_ope	= 0;
	
	
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
		
			
		if ( $salida eq 'EX')
		{
			$arreglo_listado->[$ind_ope]{'cod_clasif'}	= $arreglooperaciones->[$x_operaciones]{'COD_CLASIF'};
			$arreglo_listado->[$ind_ope]{'cliente'}		= $arreglooperaciones->[$x_operaciones]{'RAZON_SOCI'}  . " (" . $arreglooperaciones->[$x_operaciones]{'COD_CLIENT'} . ") ";
			$arreglo_listado->[$ind_ope]{'fecha'} 		= $arreglooperaciones->[$x_operaciones]{'FECHA_EMIS'};
			$arreglo_listado->[$ind_ope]{'comprobante'}	= $arreglooperaciones->[$x_operaciones]{'T_COMP'} 	   . "."  . $arreglooperaciones->[$x_operaciones]{'N_COMP'};
			$arreglo_listado->[$ind_ope]{'unidades'}	= $arreglooperaciones->[$x_operaciones]{'UNIDADES'} ;
			$arreglo_listado->[$ind_ope]{'cod_cta'}		= $arreglooperaciones->[$x_operaciones]{'COD_CTA'} ;
			$arreglo_listado->[$ind_ope]{'tipo_rec'}	= $arreglooperaciones->[$x_operaciones]{'tipo_recibo'} ;
			$arreglo_listado->[$ind_ope]{'importe_fee'}	= $arreglooperaciones->[$x_operaciones]{'importe_fee'} ;
			$ind_ope++;
		}else{
			### Imprimo línea
			$listado_html .= "<tr>\n";
			 #==== Detalle de la Columna cod clasif
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cod_clasif' . $ind_ope);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content', $arreglooperaciones->[$x_operaciones]{'COD_CLASIF'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna cliente
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','Cliente_' . $ind_ope);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'RAZON_SOCI'}  . " (" . $arreglooperaciones->[$x_operaciones]{'COD_CLIENT'} . ") ");
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna fecha
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fecha_' . $ind_ope);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content', $arreglooperaciones->[$x_operaciones]{'FECHA_EMIS'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna Total FDA
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','comprobante_' . $ind_ope);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'T_COMP'} 	   . "."  . $arreglooperaciones->[$x_operaciones]{'N_COMP'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			
			#==== Detalle de la Columna Unidades
			my $numero = Std::Numero->new($arreglooperaciones->[$x_operaciones]{'UNIDADES'} );
			my $content	= $numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','unidades_' . $ind_ope);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content', $content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Unidades
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','unidades_' . $ind_ope);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'COD_CTA'} );
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna tipo_recibo
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','unidades_' . $ind_ope);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'tipo_recibo'} );
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna importe fee
			my $numero = Std::Numero->new($arreglooperaciones->[$x_operaciones]{'importe_fee'} );
			my $content	= $numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','unidades_' . $ind_ope);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content', $content );
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		}
		$total_unidades  =  $total_unidades + $arreglooperaciones->[$x_operaciones]{'UNIDADES'};
		$total_fee		 =  $total_fee 		+ $arreglooperaciones->[$x_operaciones]{'importe_fee'};
}	
	
if ($cantoperaciones == 0)
	    {$listado_html = "No hay Recibos.";}
else
 { 	
	 if ( $salida eq 'EX' ) {
			$listado_html = imprimoListadoRecibosExcel($arreglo_listado, $ind_ope);
	}else{	
        
		$listado_html .= "<tr>\n";

			#==== Pie de la Columna Fecha
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_cod_clasif');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        #==== Pie de la Columna FDA
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_cliente');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna Cancel
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_fecha_emision');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna TotalFDA
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_comprobante');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna TotalCancel
			my $numero = Std::Numero->new($total_unidades);
			my $content	= $numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_unidades');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content', $content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna TotalCancel
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_cod_cta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna TotalCancel
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_tipoRecibo');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna TotalCancel
			my $numero = Std::Numero->new($total_fee);
			my $content	= $numero->FormatoNumero('MONEDA');
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_impfee');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content', $content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			$listado_html .= "</table>\n";		
		}	
	}
			
	return $listado_html;
    
}
## Fin listoOperacionesCAJA

sub listoOpesFaltantes(){

    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
	my $salida				= shift;
	
	
   
	my $listado_html	="";	

	if 	( $salida eq 'EX')
	{
		$listado_html .= " No tiene salida a excel";
	}else
	{	
	# if ( $salida ne 'EX')
	# {
    
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
			
		#==== Header de la Columna Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_Codclasif');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Operación');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Vessel
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_vessel');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Vessel');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Tipo Nominacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_Cancel');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Tipo de Nominacion');
		##$tag->setproperty('content','ETS');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Fecha de creación
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_creacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Creado');
		##$tag->setproperty('content','ETS');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Importe
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_usuario');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Operador');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
	
	}	
	
	my $arreglo_listado;
	my $total_unidades	= 0;
	my $total_fee		= 0;
	
	my $ind_ope	= 0;
	
	
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
		
			
		if ( $salida eq 'EX')
		{
			$arreglo_listado->[$ind_ope]{'cod_clasif'}	= $arreglooperaciones->[$x_operaciones]{'NominationNumber'};
			$arreglo_listado->[$ind_ope]{'vessel'}		= $arreglooperaciones->[$x_operaciones]{'vessel'};
			$arreglo_listado->[$ind_ope]{'fecha'} 		= $arreglooperaciones->[$x_operaciones]{'NominationType'};
			$arreglo_listado->[$ind_ope]{'creado'}		= $arreglooperaciones->[$x_operaciones]{'CreatedOn'};
			$arreglo_listado->[$ind_ope]{'operador'}	= $arreglooperaciones->[$x_operaciones]{'UserName'} ;

			$ind_ope++;
		}else
		{
			### Imprimo línea
			$listado_html .= "<tr>\n";
			 #==== Detalle de la Columna cod clasif
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cod_clasif' . $ind_ope);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content', $arreglooperaciones->[$x_operaciones]{'NominationNumber'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna Vessel
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','Vessel_' . $ind_ope);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'vessel'} );
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna fecha
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fecha_' . $ind_ope);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content', $arreglooperaciones->[$x_operaciones]{'NominationType'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna Total FDA
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','comprobante_' . $ind_ope);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'CreatedOn'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			
			
			#==== Detalle de la Columna Unidades
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','unidades_' . $ind_ope);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'UserName'} );
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			
		}
	
}	
	
if ($cantoperaciones == 0)
	    {$listado_html = "No hay Operaciones sin cargar en Tango.";}
else
 { 	
	 # if ( $salida eq 'EX' ) {
			# $listado_html = imprimoListadoRecibosExcel($arreglo_listado, $ind_ope);
	# }else{	
        
			$listado_html .= "<tr>\n";

			#==== Pie de la Columna Clasif
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_cod_clasif');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        #==== Pie de la Columna Vessel
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_Vessel');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna tipo nominacion
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_nominationtype');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna fecha creacion
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_creado');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Operador
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_operador');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content', '');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				
			
			$listado_html .= "</table>\n";		
		#}	
	}
			
	return $listado_html;
    
}
## Fin listoOperacionesFaltantes


###########################################
# Listado de las Operaciones Consolidades por moviento de Caja - Listado CAJA
###########################################
sub listoOperacionesCAJA(){

    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
	my $salida				= shift;
	my $fecha_desde			= shift;
	my $fecha_hasta			= shift;
	
   
	my $listado_html	="";		
	if ( $salida ne 'EX'){
    
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
			
		#==== Header de la Columna Fecha
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_Fecha');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Fecha');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna FDA
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_FDA');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','FDA');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Cancel
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_Cancel');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Cancel');
		##$tag->setproperty('content','ETS');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Total FDA
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_totalFDA');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Total FDA');
		##$tag->setproperty('content','ETS');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Total Cancel
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_totalCancel');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Total Cancel');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
	}	
	
	my $arreglo_listado;
	my $f_diferencia		= 0;
	my $corte_control		= -1;
	my $total_dol_x_dia 	= 0;
	my $total_cancel_x_dia		= 0;
	my $total_dol_acum	 	= 0;
	my $total_cancel_acum	= 0;
	
	my $ind_ope	= 0;
	
	my $fd	= Std::Fecha->new($fecha_desde);
	my $fh	= Std::Fecha->new($fecha_hasta);
	
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
		### Acá tengo que hacer un corte de control por fecha
		if ( $corte_control eq '-1' ) {
		    $corte_control = $arreglooperaciones->[$x_operaciones]{'fecha'}; 
				$Std::Config::debugging_digikol->ShowOnDebug('Primer Dia: ' . $corte_control . '  <br>');  	
		}
		
		
	    $Std::Config::debugging_digikol->ShowOnDebug('Dia: ' . $corte_control . '  <br>'); 
		if ($corte_control ne $arreglooperaciones->[$x_operaciones]{'fecha'})
		{
			## Debo sumar el total de recibos y ncis que tienen fecha igual fecha del rango.
			my $queryst = "";
			$queryst.=" SELECT sum(unidades) dolares_recibos ";
			$queryst.=" FROM ComprobantesCanceladosxOpeyFecha( '" .  $corte_control . "' )"; 
			$Std::Config::debugging_digikol->ShowOnDebug('ConsultaCancelados: ' . $queryst . '  <br>'); 
			
			my $query			= Std::Query->new($conexionbd->conexion());
			my $totalcancelsxope	= $query->queryrecord($queryst);	
		
		    $total_cancel_x_dia 	= $total_cancel_x_dia + $totalcancelsxope->{'dolares_recibos'};
			
			$total_dol_acum	= $total_dol_acum + $total_dol_x_dia;
			$total_cancel_acum = $total_cancel_acum + $total_cancel_x_dia;
			
			if ( $salida eq 'EX')
			{
						$arreglo_listado->[$ind_ope]{'fecha'} 	= $corte_control;
						$arreglo_listado->[$ind_ope]{'fda'}		= $total_dol_x_dia;
						$arreglo_listado->[$ind_ope]{'cancel'} 	= $total_cancel_x_dia;
						$arreglo_listado->[$ind_ope]{'totalfda'} = $total_dol_acum;
						$arreglo_listado->[$ind_ope]{'totalcancel'}	= $total_cancel_acum;
						
						
						$ind_ope++;
			}else{		
			
				### Imprimo línea
				$listado_html .= "<tr>\n";
				 #==== Detalle de la Columna Fecha
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fecha_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$corte_control);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna FDA
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','FDA_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				$tag->setproperty('content',$total_dol_x_dia);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
							
				#==== Detalle de la Columna Cancel
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','Cancel_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				$tag->setproperty('content', $total_cancel_x_dia);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
							
				#==== Detalle de la Columna Total FDA
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','TotalFDA_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				$tag->setproperty('content',$total_dol_acum);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
							
				#==== Detalle de la Columna Total Cancel
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','TotalCancel_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				$tag->setproperty('content', $total_cancel_acum);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

			}	
			$total_dol_x_dia 	= 0;
			$total_cancel_x_dia	= 0;
			$corte_control = $arreglooperaciones->[$x_operaciones]{'fecha'}; 
			$Std::Config::debugging_digikol->ShowOnDebug('Día nuevo: ' . $corte_control . '  <br>');  	

		}
				
		## Debo sumar el total de movimientos por fecha
		if ($arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'} ) {
			my $queryst = "";
			$queryst.=" SELECT  leyenda, sum(unidades) dolares ";
			$queryst.=" FROM ComprobantesEmitidosxOpe( '" . $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'} . "' )"; 
			$queryst.=" GROUP BY leyenda"; 				
				
			 my $query		= Std::Query->new($conexionbd->conexion());
			 my $totalxope	= $query->queryrecord($queryst);	
			
			 $Std::Config::debugging_digikol->ShowOnDebug('Dolaresope: ' . $totalxope->{'dolares'} . '  <br>');  	
			 $total_dol_x_dia 	= $total_dol_x_dia + $totalxope->{'dolares'};
		
		} else {
			 $total_dol_x_dia 	= $total_dol_x_dia + 0;		
		}

		
		
} # Fin del for de operaciones	
if ( $corte_control != -1)
{

		## Debo sumar el total de recibos y ncis que tienen fecha igual fecha del rango.
		my $queryst = "";
		$queryst.=" SELECT  sum(unidades) dolares_recibos ";
		$queryst.=" FROM ComprobantesCanceladosxOpeyFecha( '" .  $corte_control . "' )"; 
					
			
		my $query			= Std::Query->new($conexionbd->conexion());
		my $totalcancelsxope	= $query->queryrecord($queryst);	
		
		$total_cancel_x_dia 	= $total_cancel_x_dia + $totalcancelsxope->{'dolares_recibos'};
		
		$total_dol_acum	= $total_dol_acum + $total_dol_x_dia;
		$total_cancel_acum = $total_cancel_acum + $total_cancel_x_dia;
			
		if ( $salida eq 'EX')
		{
			$arreglo_listado->[$ind_ope]{'fecha'} 	= $corte_control;
			$arreglo_listado->[$ind_ope]{'fda'}		= $total_dol_x_dia;
			$arreglo_listado->[$ind_ope]{'cancel'} 	= $total_cancel_x_dia;
			$arreglo_listado->[$ind_ope]{'totalfda'} = $total_dol_acum;
			$arreglo_listado->[$ind_ope]{'totalcancel'}	= $total_cancel_acum;
			$ind_ope++;
		}else{
			### Imprimo línea
			$listado_html .= "<tr>\n";
			 #==== Detalle de la Columna Fecha
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fecha_' . $ind_ope);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$corte_control);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna FDA
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','FDA_' . $ind_ope);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
			$tag->setproperty('content',$total_dol_x_dia);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna Cancel
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','Cancel_' . $ind_ope);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
			$tag->setproperty('content', $total_cancel_x_dia);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna Total FDA
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','TotalFDA_' . $ind_ope);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
			$tag->setproperty('content',$total_dol_acum);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna Total Cancel
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','TotalCancel_' . $ind_ope);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
			$tag->setproperty('content', $total_cancel_acum);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		}
}	
	
if ($cantoperaciones == 0)
	    {$listado_html = "No hay Operaciones.";}
else
 { 	
	 if ( $salida eq 'EX' ) {
			$listado_html = imprimoListadoCAJAExcel($arreglo_listado, $ind_ope);
	}else{	
        
		$listado_html .= "<tr>\n";

			#==== Pie de la Columna Fecha
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_fecha');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        #==== Pie de la Columna FDA
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_FDA');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna Cancel
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_Cancel');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna TotalFDA
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_TotalFDA');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna TotalCancel
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_TotalCancel');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			
			$listado_html .= "</table>\n";		
		}	
	}
			
	return $listado_html;
    
}
## Fin listoOperacionesCAJA
sub imprimoListadoRecibosExcel{


	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
  
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "RecibosAR_" . $$ . ".xlsx";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/generarRecibosAR.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Excel::Writer::XLSX->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
	    $worksheet->set_column(0, 0, 12);
		$worksheet->set_column(1, 1, 60);
		$worksheet->set_column(2, 2, 15);
	    $worksheet->set_column(3, 3, 20);
		$worksheet->set_column(4, 4, 15);
		$worksheet->set_column(5, 5, 10);
		$worksheet->set_column(6, 6, 10);
		$worksheet->set_column(7, 7, 15);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('right');
	    $f_price_head->set_num_format('#,##0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    $f_price->set_num_format('#,##0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
		
	 	$worksheet->write($head_line, 0, 'OPERACION', 		$header);
	    $worksheet->write($head_line, 1, 'CLIENTE', 		$header);
		$worksheet->write($head_line, 2, 'FECHA_EMISION',	$header);
		$worksheet->write($head_line, 3, 'COMPROBANTE',		$header);
		$worksheet->write($head_line, 4, 'USD' , 			$header);
	    $worksheet->write($head_line, 5, 'CUENTA', 			$header);
		$worksheet->write($head_line, 6, 'CANCELA?', 		$header);
		$worksheet->write($head_line, 7, 'IMPORTE_FEE', 	$header);
				
	my $rec_line = $head_line + 1;	
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		# Armo Linea
		$worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'cod_clasif'} , 	$f_text);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'cliente'}, 	  	$f_text);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'fecha'}, 		$f_date);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'comprobante'}, 	$f_text);
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'unidades'},    	$f_price);
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'cod_cta'},    	$f_text); 				
		$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'tipo_rec'},  	$f_text); 				
		$worksheet->write($rec_line, 7, $arreglo_listado->[$x_operaciones]{'importe_fee'},  $f_price); 
					
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_financieros.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin



sub imprimoListadoCAJAExcel{


	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "ResumenFinanciero" . $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/Resumenfinanciero.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
		$worksheet->set_column(0, 0, 14); # Fecha
	    $worksheet->set_column(1, 1, 20); # FDA
		$worksheet->set_column(2, 3, 20); # Cancel
		$worksheet->set_column(4, 4, 20); # TotalFDA
		$worksheet->set_column(5, 5, 20); # TotalCancel

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('right');
	    $f_price_head->set_num_format('0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    $f_price->set_num_format('0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
		$worksheet->write($head_line, 0, 'FECHA', 		$header);
	    $worksheet->write($head_line, 1, 'FDA', 		$header);
		$worksheet->write($head_line, 2, 'CANCEL' , 	$header);
	    $worksheet->write($head_line, 3, 'TOTAL FDA',	$header);
		$worksheet->write($head_line, 4, 'TOTAL CANCEL',$header);
				
		
		
	my $rec_line = $head_line + 1;	
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		# Armo Linea
	    $worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'fecha'} , 	$f_date);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'fda'}, 	  	$f_price);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'cancel'},    	$f_price);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'totalfda'}, 	  	$f_price);
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'totalcancel'},  		  	$f_price);
		
		
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lisfinancieros.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin imprimoListadoCAJAExcel

sub imprimoListadoBQLExcel{


	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "Buques_a_liquidar.xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/Buques_a_liquidar.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
		$worksheet->set_column(0, 0, 14);
	    $worksheet->set_column(1, 1, 35);
		$worksheet->set_column(2, 2, 20);
		$worksheet->set_column(3, 3, 12);
	    $worksheet->set_column(4, 4, 6);
	    $worksheet->set_column(5, 5, 80);
		$worksheet->set_column(6, 8, 90);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('right');
	    $f_price_head->set_num_format('0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    $f_price->set_num_format('0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
		$worksheet->write($head_line, 0, 'OPERACION', 		$header);
	    $worksheet->write($head_line, 1, 'BUQUE', 			$header);
		$worksheet->write($head_line, 2, 'OPERA',			$header);
		$worksheet->write($head_line, 3, 'ETS' , 			$header);
	    $worksheet->write($head_line, 4, 'Q', 				$header);
		$worksheet->write($head_line, 5, 'COMMENTS', 		$header);
		$worksheet->write($head_line, 6, 'PENDINGS', 		$header);		
		
				
		
		
	my $rec_line = $head_line + 1;	
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		# Armo Linea
	    $worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'} , 	$f_text);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'nombre_buque'}, 	  	$f_text);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'id_usuario_ope'}, 	  	$f_text);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'fecha_partida'},    	$f_date);
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'cant_dias'},  		  	$f_text);
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'nombre_cliente'},   	$f_text); 
		$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'pendings'}, 		  	$f_text); 		
		
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lisgerenciales.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin imprimoListadoBQLExcel

 
 sub imprimoListadoBLIQExcel{


	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "Buques_Liquidados.xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/Buques_Liquidados.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
		$worksheet->set_column(0, 0, 14); # ope
	    $worksheet->set_column(1, 1, 35); # Buque
		$worksheet->set_column(2, 3, 14);
		$worksheet->set_column(4, 4, 15);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('right');
	    $f_price_head->set_num_format('0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    $f_price->set_num_format('0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
		$worksheet->write($head_line, 0, 'OPERACION', 		$header);
	    $worksheet->write($head_line, 1, 'BUQUE', 			$header);
		$worksheet->write($head_line, 2, 'ETS' , 			$header);
	    $worksheet->write($head_line, 3, 'SUBMITTED',		$header);
		$worksheet->write($head_line, 4, 'DIFERENCIA', 		$header);
				
		
		
	my $rec_line = $head_line + 1;	
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		# Armo Linea
	    $worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'} , 	$f_text);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'nombre_buque'}, 	  	$f_text);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'fecha_partida'},    	$f_date);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'fecha_submitted'}, 	  	$f_date);
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'cant_dias'},  		  	$f_text);
		
		
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lisgerenciales.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin imprimoListadoBLIQExcel

sub imprimoListadoResumenExcel{


	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "ResumenFinanciero.xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/generarResumenFinanciero.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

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
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('right');
	    $f_price_head->set_num_format('0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    $f_price->set_num_format('0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
	 		
		 $worksheet->write($head_line, 0, 'OPERACION', 		$header);
	    $worksheet->write($head_line, 1, 'BUQUE', 			$header);
		$worksheet->write($head_line, 2, 'CLIENTE',			$header);
		$worksheet->write($head_line, 3, 'AJUSTE',			$header);
		$worksheet->write($head_line, 4, 'FECHA_AJUSTE',			$header);
		$worksheet->write($head_line, 5, 'OPERADOR',			$header);
		$worksheet->write($head_line, 6, 'ETS' , 			$header);
	    $worksheet->write($head_line, 7, 'PROFORMADO', 		$header);
		$worksheet->write($head_line, 8, 'AJUSTADO', 		$header);
		$worksheet->write($head_line, 9, 'FONDOS', 			$header);
		$worksheet->write($head_line, 10, 'SALDO', 			$header);
		$worksheet->write($head_line, 11, '% RECIBIDO', 	$header);
	    $worksheet->write($head_line, 12, 'ESTADO', 			$header);
	    $worksheet->write($head_line, 13, 'FACT_PROVEEDORES', $header);
		$worksheet->write($head_line, 14, 'FACTURADO ISA', 	$header);
		$worksheet->write($head_line, 15, 'OBSERVACIONES', 	$header);
		
	my $rec_line = $head_line + 1;	
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		# Armo Linea
	      $worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'} , 	$f_text);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'nombre_buque'}, 	  	$f_text);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'nombre_cliente'}, 	  	$f_text);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'prof_ajustado'}, 		  	$f_text);
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'fecha_ajustado'}, 	  	$f_date);
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'id_usuario_ope'}, 		  		$f_text);
		$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'fecha_partida'},    		$f_date);
		$worksheet->write($rec_line, 7, $arreglo_listado->[$x_operaciones]{'tot_proformado'},    	$f_price);
		$worksheet->write($rec_line, 8, $arreglo_listado->[$x_operaciones]{'tot_ajustado'},    		$f_price); 				
		$worksheet->write($rec_line, 9, $arreglo_listado->[$x_operaciones]{'tot_adel_cli'},    			$f_price); 				
		$worksheet->write($rec_line, 10, $arreglo_listado->[$x_operaciones]{'saldo'},    				$f_price); 
		$worksheet->write($rec_line,11, $arreglo_listado->[$x_operaciones]{'porrec'},    				$f_price); 
		$worksheet->write($rec_line, 12, $arreglo_listado->[$x_operaciones]{'estado_operac'}, 	  	$f_text);
		$worksheet->write($rec_line, 13, $arreglo_listado->[$x_operaciones]{'tot_proveedores'},    $f_price); 				
		$worksheet->write($rec_line, 14, $arreglo_listado->[$x_operaciones]{'tot_facturadoacli'},    $f_price); 
		$worksheet->write($rec_line, 15, $arreglo_listado->[$x_operaciones]{'observaciones'},    	$f_text); 
		
		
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

sub imprimoListadoPuertosExcel{

	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $file_name = "OperacionesPuertos.xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/generarOperacionesPuertos.log ";
		
	# Creo el Archivo Excel  
	# Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	my $worksheet = $workbook->add_worksheet();

	# Set the column width for columns 1, 2, 3 and 4
	$worksheet->set_column(0, 0, 32);
	$worksheet->set_column(1, 1, 68);
	$worksheet->set_column(2, 4, 15);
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

	# Create a format for the stock price
    my $formato_texto = $workbook->add_format();
	$formato_texto->set_bold();
    $formato_texto->set_size(12);
    $formato_texto->set_align('left');
	$formato_texto->set_border(1);
	$formato_texto->set_border_color('black');

    # Create a format for the stock volume
    my $f_date = $workbook->add_format();
    $f_date->set_size(12);
    $f_date->set_align('left');
    $f_date->set_num_format('dd.mm.yyyy');
	$f_date->set_border(1);
	$f_date->set_border_color('black');
		
		# Create a format for the stock price
    my $f_date_head = $workbook->add_format();
    $f_date_head->set_bold();
    $f_date_head->set_size(12);
    $f_date_head->set_align('left');
    $f_date_head->set_num_format('dd.mm.yyyy');
	$f_date_head->set_border(2);
	$f_date_head->set_border_color('black');
	$f_date_head->set_bg_color('silver');
		
	## Inserto logo de ISA
	$worksheet->insert_image('A1', 'c:/Servidor/isa/public_html/share/grafs/logoisa.jpg',30,0);
	my $cliente_ant = -1;
	my $head_line = 7;
		
	$worksheet->write($head_line, 0, 'DATE: '	   , $header);
	$worksheet->write($head_line, 1,  today->day . '-'. today->month . '-' . today->year  , $f_date_head);
	$worksheet->write($head_line, 2,  ""  , $header);
	$worksheet->write($head_line, 3,  ""  , $header);
	$worksheet->write($head_line, 4,  ""  , $header);
	
	$head_line += 2;	
	my $v_estado = "";
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		if ( $cliente_ant ne $arreglo_listado->[$x_operaciones]{'nombre_cliente'} ){
			if ( $cliente_ant ne -1){
				$head_line = $head_line + 2;
			}	
			$worksheet->write($head_line, 0, 'CLIENT: '						   ,$header);
			$worksheet->write($head_line, 1, $arreglo_listado->[$x_operaciones]{'nombre_cliente'}  ,$header);
			$worksheet->write($head_line, 2, " "  ,$header);
			$worksheet->write($head_line, 3, " "  ,$header);
			$worksheet->write($head_line, 4, " "  ,$header);
						
			$head_line = $head_line + 1;
		
			$worksheet->write($head_line, 0, 'VESSEL',		$header);
			$worksheet->write($head_line, 1, 'PORTS', 		$header);
			$worksheet->write($head_line, 2, 'STATUS',		$header);
			$worksheet->write($head_line, 3, 'ARRIVAL' ,	$header);
			$worksheet->write($head_line, 4, 'DEPARTURE' ,	$header);
	    
			$cliente_ant = $arreglo_listado->[$x_operaciones]{'nombre_cliente'};
			$head_line = $head_line + 1;	
		}
		# Armo Linea
		$Std::Config::debugging_digikol->ShowOnDebug('  Buque.... ' . $arreglo_listado->[$x_operaciones]{'buque'} .  '<br>');
		$worksheet->write($head_line, 0, $arreglo_listado->[$x_operaciones]{'nombre_buque'}, 	  	$f_text);
		$worksheet->write($head_line, 1, $arreglo_listado->[$x_operaciones]{'puerto'}, 	  			$f_text);
		if ( $arreglo_listado->[$x_operaciones]{'estado_operac'} eq 'Submitted' )
		{
			$v_estado ="FDA SENT";
		}else{
			$v_estado ="IN PROCESS";
		}	
		$worksheet->write($head_line, 2, $v_estado, 	  	$f_text);
		$worksheet->write($head_line, 3, $arreglo_listado->[$x_operaciones]{'fecha_desde'}, 	 	 	$f_date);
		$worksheet->write($head_line, 4, $arreglo_listado->[$x_operaciones]{'fecha_hasta'}, 	  		$f_date);
		
		$head_line += 1;
		} # Fin del detalle de movimientos
		
	$head_line += 1;
	    
	# Cierro el Archivo Excel 
	$workbook->close();	
		
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lisGerenciales.cgi - listado Puertos\n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin Funcion  Movimientos

sub armoEncabezadoTablaProfits{

	my $listado_html	= shift;
	
	#==== Header de la Columna Nro. Operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_ext_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Nro. Operacion');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Buque
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_buque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Buque');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Facturación de Proveedores
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fact_provee');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fact.Proveedores');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Facturación a clientes
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fact_clientes');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fact.Clientes');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Profit Estimado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_Profit_estimado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Profit Estimado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	
    #==== Header de la Columna Profit Real
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_profit_real');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Profit Real');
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

	return $listado_html;
	
}

sub armoEncabezadoTablaFinanciero{

	my $listado_html	= shift;
	
	#==== Header de la Columna Nro. Operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_ext_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Nro. Operacion');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Buque
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_buque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Buque');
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
	
	#==== Header de la Columna Cliente
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fechap');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha.Partida');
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
	
	#==== Header de la Columna Proforma Ajustada
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_prof_ajustada');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Ajustado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Profit Estimado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_Profit_estimado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Profit Estimado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	
	#==== Header de la Columna Adelanto a clientes
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_adel_clientes');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Adel de Clientes');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Pagos Realizados
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_pagos_realizados');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Pagos Realizados');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Pagos Realizados
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_pagos_realizados_a_cta');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Pagos a Cta');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Crédito
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_credito');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Crédito');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Deuda
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_deuda');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Deuda');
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

	return $listado_html;
	
}

sub armoEncabezadoTablaGanancias{

	my $listado_html	= shift;
	
	#==== Header de la Columna Nro. Operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_creditos_provee');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Creditos Proveedores');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	
	return $listado_html;
	
}

sub armoEncabezadoReporteProfitsExcel{

	my $p_sep_campo     =    shift;
	my $p_sep_registro  =    shift;
	my $tipo_listado    =    shift;
	

	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	$txt_encabezado .= "Content-Disposition: attachment;filename=profits.xls\n\n";

    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_campo . " PROFITS POR OPERACION "   . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= "Nro Operación"	            . $p_sep_campo ;
    $txt_encabezado .= "Buque"	                    . $p_sep_campo ;
	$txt_encabezado .= "Facturación Proveedores"   	. $p_sep_campo ;
	$txt_encabezado .= "Facturación Clientes"      	. $p_sep_campo ;
	$txt_encabezado .= "Total Profit Estimado"      . $p_sep_campo ;
	$txt_encabezado .= "Total Profit Real"        	. $p_sep_campo ;
	
	return $txt_encabezado;		
}

sub armoEncabezadoReporteFinancieroExcel{

	my $p_sep_campo     =    shift;
	my $p_sep_registro  =    shift;
	my $tipo_listado    =    shift;
	

	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	$txt_encabezado .= "Content-Disposition: attachment;filename=financiero.xls\n\n";

    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_campo . " REPORTE FINANCIERO "   . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= "Nro Operación"	            . $p_sep_campo ;
    $txt_encabezado .= "Buque"	                    . $p_sep_campo ;
	$txt_encabezado .= "Cliente"	                . $p_sep_campo ;
	$txt_encabezado .= "Fecha Partida"	            . $p_sep_campo ;
	$txt_encabezado .= "Estado"	                    . $p_sep_campo ;
	$txt_encabezado .= "Proforma Ajustada"   	. $p_sep_campo ;
	$txt_encabezado .= "Total Profit Estimado"	    . $p_sep_campo ;
	$txt_encabezado .= "Adelanto Clientes"      	. $p_sep_campo ;
	$txt_encabezado .= "Pagos Realizados"      		. $p_sep_campo ;
	$txt_encabezado .= "Pagos a Cuenta"      		. $p_sep_campo ;
	$txt_encabezado .= "Crédito"      		. $p_sep_campo ;
	$txt_encabezado .= "Deuda"      		. $p_sep_campo ;
	
	return $txt_encabezado;		
# Fin armoEncabezadoReporteFinancieroExcel	
}


sub listoOperacionesGanancias(){

    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
    
	my $listado_html 	= "";
	my $numero          = "";
	
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
	    
		my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglooperaciones->[$x_operaciones]{'id_operacion'});        
		$listado_html .= "<table cellpadding=\"0\" cellspacing=\"0\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		
		#==== Header de la Columna Nro. Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Operación: ' . $operacionaux->getProperty('nro_ext_operacion'));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		$listado_html .= "</tr><tr>\n";
		
		#==== Header de la Columna Creditos
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_creditos_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Creditos Proveedores');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		$listado_html .= "</tr><tr><td>\n";
			
		$listado_html .= $operacionaux->VerNCS($arreglooperaciones->[$x_operaciones]{'id_operacion'});
		
		# Calculo importe total de NCS a proveedores
		my $queryst = "";
		$queryst.=" SELECT dbo.FGetImporteNCSxOperacion(" . $arreglooperaciones->[$x_operaciones]{'id_operacion'} . ") as total_ncs ";
		
		my $queryncs	= Std::Query->new($conexionbd->conexion());
		my $ncs_importe	= $queryncs->queryrecord($queryst);
		
		# Calculo el total de NCs no imputadas
		
		my $queryst = "";
		$queryst.=" SELECT dbo.FGetImporteNCSinImputarxOperacion(" . $arreglooperaciones->[$x_operaciones]{'id_operacion'} . ") as total_ncsinimp ";
		my $queryncs				= Std::Query->new($conexionbd->conexion());
		my $ncsinimputar_importe	= $queryncs->queryrecord($queryst);
		
		
		$listado_html .= "</td></tr><tr><td>\n";
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"100%\">\n";
		$listado_html .= "<tr>\n";
		
		# Calculo el fee liquidado a clientes....
		my $importe_fee_liquidado_clientes = $operacionaux->GetImporteFeeLiquidado($arreglooperaciones->[$x_operaciones]{'id_operacion'});
		
		# Calculo el fee de los proveedores.....
		my $queryst = "";
		$queryst.=" SELECT dbo.FGetImporteFeeProveexOperacion(" . $arreglooperaciones->[$x_operaciones]{'id_operacion'} . ") as total_factura ";
		
		my $queryfees	= Std::Query->new($conexionbd->conexion());
		my $fee_importe	= $queryfees->queryrecord($queryst);
		
		$listado_html .= "<tr>\n";
		
		#==== Header de la Columna Fee a clientes
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fee_clientes');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fee Liquidado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Fee proveedores
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fee_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fee Proveedores');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Fee Ganancia
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fee_gan');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fee Ganancia');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		$listado_html .= "</tr><tr>\n";
		$numero = Std::Numero->new($importe_fee_liquidado_clientes);
		my $content	= $numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_fee_a_clientes' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		
		$numero = Std::Numero->new($fee_importe->{'total_factura'});
		my $content	= $numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_fee_provee' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		my $dif_fee	= $importe_fee_liquidado_clientes - $fee_importe->{'total_factura'};
		$numero = Std::Numero->new($dif_fee);
		my $content	= $numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_fee_ganancia' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		$listado_html .= "</tr></td>\n";
		$listado_html .= "</table>\n";
		
		
		$listado_html .= "</tr><tr><td>\n";
		
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"100%\">\n";
		$listado_html .= "<tr>\n";
		
		# Calculo el miscelaneous liquidado a clientes....
		my $importe_misc_liquidado_clientes = $operacionaux->GetImporteMiscLiquidado($arreglooperaciones->[$x_operaciones]{'id_operacion'});
		
		# Calculo el miscelaneous de los proveedores.....
		my $queryst = "";
		$queryst.=" SELECT dbo.FGetImporteMiscProveexOperacion(" . $arreglooperaciones->[$x_operaciones]{'id_operacion'} . ") as total_misc";
		
		my $querymisc	= Std::Query->new($conexionbd->conexion());
		my $misc_importe	= $querymisc->queryrecord($queryst);
		
		#==== Header de la Columna Misc a clientes
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_misc_clientes');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Miscelaneous Liquidado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Misc proveedores
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_misc_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Miscelaneous Proveedores');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Fee Ganancia
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_misc_gan');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Miscelaneous Ganancia');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		$listado_html .= "</tr><tr>\n";
		$numero = Std::Numero->new($importe_misc_liquidado_clientes);
		my $content	= $numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_misc_a_clientes' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		
		$numero = Std::Numero->new($misc_importe->{'total_misc'});
		my $content	= $numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_misc_provee' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		my $dif_miscelaneous = $importe_misc_liquidado_clientes - $misc_importe->{'total_misc'};
		$numero = Std::Numero->new($dif_miscelaneous);
		my $content	= $numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_misc_ganancia' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		$listado_html .= "</tr></td>\n";
		$listado_html .= "</table>\n";
		$listado_html .= "</tr><tr><td>\n";
		
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"100%\">\n";
		$listado_html .= "<tr>\n";
		
		#==== Header de la Columna Subtotal
		 my $tag = Std::HTMLObject->new();	
		 $tag->setproperty('tipo','celda');
		 $tag->setproperty('name','tit_subtotal');
		 $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		 $tag->setproperty('content','Subtotal');
		 my $atributos=undef;
		 $tag->setproperty('atributos',$atributos);
		 $listado_html.=$tag->gethtml();
		 
		 my $subtotal	= $ncs_importe->{'total_ncs'} + $ncsinimputar_importe->{'total_ncsinimp'} +$dif_miscelaneous + $dif_fee;
		 $numero = Std::Numero->new($subtotal);
		 my $content	= $numero->FormatoNumero('MONEDA');

		 my $tag = Std::HTMLObject->new();	
		 $tag->setproperty('tipo','celda');
		 $tag->setproperty('name','tit_importe_subtotal');
		 $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		 $tag->setproperty('content',$content);
		 my $atributos=undef;
		 $tag->setproperty('atributos',$atributos);
		 $listado_html.=$tag->gethtml();
		
		$listado_html .= "</tr></td>\n";
		$listado_html .= "</table>\n";
		
		$listado_html .= "</tr><tr>\n";
		
		#==== Header de la Columna Creditos
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_creditos_clientes');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Creditos Clientes');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		$listado_html .= "</tr><tr><td>\n";
			
		$listado_html 			.= $operacionaux->VerNCClientes();
		my $total_ncs_cliente	= $operacionaux->GetImporteNCClientes();
		$listado_html .= "</td>\n";
		
		$listado_html .= "</tr><tr><td>\n";
		
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"100%\">\n";
		$listado_html .= "<tr>\n";
		
		#==== Header de la Columna Subtotal
		 my $tag = Std::HTMLObject->new();	
		 $tag->setproperty('tipo','celda');
		 $tag->setproperty('name','tit_total');
		 $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		 $tag->setproperty('content','TOTAL PROFIT FINAL');
		 my $atributos=undef;
		 $tag->setproperty('atributos',$atributos);
		 $listado_html.=$tag->gethtml();
		 
		 my $total = $subtotal - $total_ncs_cliente;
		  $numero = Std::Numero->new($total);
		 my $content	= $numero->FormatoNumero('MONEDA');

		 my $tag = Std::HTMLObject->new();	
		 $tag->setproperty('tipo','celda');
		 $tag->setproperty('name','tit_importe_total');
		 $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		 $tag->setproperty('content',$content);
		 my $atributos=undef;
		 $tag->setproperty('atributos',$atributos);
		 $listado_html.=$tag->gethtml();
		
		$listado_html .= "</tr></td>\n";
		$listado_html .= "</table>\n";
		
		$listado_html .= "</tr>\n";
	}
# Ciclo de operaciones
		

	# Subtotal Para el Ultimo Cliente de la Ultima Operacion
	 $listado_html .= "<tr>\n";	
		
	
	if ($cantoperaciones == 0)
		{$listado_html = "No hay Operaciones.";}
	else
		{$listado_html .= "<tr>\n";}
	
	$listado_html .= "</table>\n";		
	return $listado_html;
    
# Fin listoOperacionesGanancias    
}
sub listoOperacionesFinanciero(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
    
	my $sep_campo		    = "\t";
	my $sep_registro	    = "\n";
	my $listado_html		="";		
    
    if ( $forminput->getfield('salida') eq 'EX'){
	    # Imprime el header al excel
	    $listado_html = &armoEncabezadoReporteFinancieroExcel($sep_campo, $sep_registro );
	}    
    else { 
        # Imprime el tabla en pantalla
		$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		$listado_html .= armoEncabezadoTablaFinanciero($listado_html);
	}    
	
    
	my $op_totales          	= "";
	my $numero              	= "";
	my $tot_profits_estimados   	= 0;
	my $tot_pagos_realizados    	= 0;
	my $tot_pagos_realizados_a_cta		= 0;
	my $importe_adelantado_tot	= 0;
	my $tot_ajustado		= 0;
	my $tot_adel_clientes		= 0;
	my $tot_creditos		= 0;
	my $tot_deuda			= 0;
	
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
	            
		my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglooperaciones->[$x_operaciones]{'id_operacion'});
		my $fecha_partida      	= $operacionaux->getFechaPartida();
		my $estado_operacion	= $operacionaux->getDescEstadoOperacion($arreglooperaciones->[$x_operaciones]{'estado'});
				
	        my $queryst = "";
                $queryst.=" SELECT  * ";
	        $queryst.=" FROM isa_totales_operaciones";
	        $queryst.=" WHERE 1=1 ";
	        $queryst.=" AND id_operacion = " . $operacionaux->getProperty('id_operacion') ;
	            
	        my $query		= Std::Query->new($conexionbd->conexion());
		my $totales_opeaux	= $query->queryrecord($queryst);

		my $totalAjustado 		= $totales_opeaux->{'tot_ajustado'}; 
		my $profitEstimado 		= $operacionaux->getProperty('profit_estimado');
		my $adel_clientes		= $totales_opeaux->{'tot_adel_cli'};
		my $pagos_realizados	= $totales_opeaux->{'tot_ops'};
		my $pagos_a_cta			= $totales_opeaux->{'tot_opsacta'};
		my $credito				= $totalAjustado - $adel_clientes;
		my $deuda				= $pagos_realizados + $pagos_a_cta + $profitEstimado - $totalAjustado;
					
				
		# Acumuladores ...
		$tot_ajustado 				= $tot_ajustado + $totalAjustado; 
		$tot_adel_clientes 			= $tot_adel_clientes + $adel_clientes; 
		$tot_profits_estimados 		= $tot_profits_estimados + $profitEstimado; 
		$tot_pagos_realizados 		= $tot_pagos_realizados + $pagos_realizados; 
		$tot_pagos_realizados_a_cta = $tot_pagos_realizados_a_cta + $pagos_a_cta; 
		$tot_creditos 				= $tot_creditos + $credito;
		$tot_deuda					= $tot_deuda	+ $deuda;
		
		if ( $forminput->getfield('salida') eq 'EX' ){
			$listado_html .= &imprimoDetalleFinancieroExcel( $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'},
									 $arreglooperaciones->[$x_operaciones]{'nombre_buque'} ,
									 $arreglooperaciones->[$x_operaciones]{'nombre_cliente'},
									 $fecha_partida,
									 $estado_operacion,
									 $totalAjustado,
									 $profitEstimado,
									 $adel_clientes,
									 $pagos_realizados,
									 $pagos_a_cta,
									 $credito,
									 $deuda,	
									 $sep_campo,
									 $sep_registro );
		}else{									 
			 $listado_html .= "<tr>\n";
			#==== Detalle de la Columna Nro de Operacion
			my $content	= $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'};
			if (!$content)
				{$content	= "Sin asignar";}
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','nro_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna Buque
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','buque_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_buque'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		    
			#==== Detalle de la Columna Cliente
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cliente_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_cliente'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna Fecha Partida
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fechap_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$fecha_partida);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna Estado
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','estado_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$estado_operacion);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
					
	               #==== Detalle de la Columna Total Proforma Ajustada
		        $numero = Std::Numero->new($totalAjustado);
		        my $content	= $numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','total_ajustado' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		        
		        #==== Detalle de la Columna Total Profit estimado
		        $numero = Std::Numero->new($profitEstimado);
			my $content	= $numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','total_profit_estimado' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Total Factura de Clientes
			$numero = Std::Numero->new($adel_clientes);
			my $content	= $numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','total_adel_clientes' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				        
			#==== Detalle de la Columna Total OPS
			$numero = Std::Numero->new($pagos_realizados);
			my $content	= $numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','total_pagos_a_prov' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Total OPS a CTA
			$numero = Std::Numero->new($pagos_a_cta);
			my $content	= $numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','total_a_ctaprov_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna Créditos
			$numero = Std::Numero->new($credito);
			my $content	= $numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','total_creditos' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Créditos
			$numero = Std::Numero->new($deuda);
			my $content	= $numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','total_deuda' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				        
										
		        #==== Detalle de la Columna Acciones
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','acciones_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$operacionaux->getBotonera());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();			 	
		}

	}	

	# Subtotal Para el Ultimo Cliente de la Ultima Operacion
	 if ( $forminput->getfield('salida') eq 'EX'){
        $listado_html .= $sep_registro;
     }else{   
		$listado_html .= "<tr>\n";	
		
	
		if ($cantoperaciones == 0)
			{$listado_html = "No hay Operaciones.";}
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
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        #==== Pie de la Columna Buque
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_buque');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Cliente
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_cliente');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna fecha_partida
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_fechap');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Estado
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_estado');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        	#==== Pie de la Columna Ajustado
			my $content="";
			my $numero = Std::Numero->new($tot_ajustado);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_ajustado');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Profit Estimado
			my $content="";
			my $numero = Std::Numero->new($tot_profits_estimados);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_profits_estimados');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        	#==== Pie de la Columna Adel de Clientes
			my $content="";
			my $numero = Std::Numero->new($tot_adel_clientes);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_adel_clientes');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Pagos Realizados
			my $content="";
			my $numero = Std::Numero->new($tot_pagos_realizados);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_adel_pagos_realizados');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Pagos Realizados a cta
			my $content="";
			my $numero = Std::Numero->new($tot_pagos_realizados_a_cta);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_pagos_realizados_a_cta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        	#==== Pie de la Columna Creditos
			my $content="";
			my $numero = Std::Numero->new($tot_creditos);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_credito');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna Deuda
			my $content="";
			my $numero = Std::Numero->new($tot_deuda);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_deuda');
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
	}	
	return $listado_html;
    
# Fin listoOperacionesFinanciero    
}

sub listoOperacionesProfits(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
    
	my $sep_campo		    = "\t";
	my $sep_registro	    = "\n";
	my $listado_html		="";		
    
    if ( $forminput->getfield('salida') eq 'EX'){
	    # Imprime el header al excel
	    $listado_html = &armoEncabezadoReporteProfitsExcel($sep_campo, $sep_registro );
	}    
    else { 
        # Imprime el tabla en pantalla
		$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		$listado_html .= armoEncabezadoTablaProfits($listado_html);
	}    
	
    
	my $op_totales          	= "";
	my $numero              	= "";
	my $tot_profits_estimados   = 0;
	my $tot_profits_reales	    = 0;
	my $importe_adelantado_tot 	= 0;
	my $tot_fact_provee			= 0;
	my $tot_fact_clientes		= 0;
	
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
	            
				my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglooperaciones->[$x_operaciones]{'id_operacion'});
	
	            my $queryst = "";
                $queryst.=" SELECT  * ";
	            $queryst.=" FROM isa_totales_operaciones";
	            $queryst.=" WHERE 1=1 ";
	            $queryst.=" AND id_operacion = " . $operacionaux->getProperty('id_operacion') ;
	            
	            my $query		= Std::Query->new($conexionbd->conexion());
			    my $totales_opeaux	= $query->queryrecord($queryst);

		        my $totalFacturasxOpe = $totales_opeaux->{'tot_proveedores'} - $totales_opeaux->{'tot_ncs'};				
				my $preliqaux = Tango::Preliquidacion->new($conexionbd->conexion());
				# No voy a tomar más los commprobantes a clientes de lo aplicado a las preliquidaciones, los voy a tomar directamente de tango  a pedido del cliente
				#my $totalFacturadoClientes	= $preliqaux->getImporteComprobantesAplicados($operacionaux->getProperty('id_operacion'));
				
				$queryst =" SELECT  dbo.FGetImporteComprobantesEmitidosxOpe('" . 
								 $operacionaux->getProperty('nro_ext_operacion') . 
								 "') as total_facturado ";
				my $facturadoaux			= $query->queryrecord($queryst);
				my $totalFacturadoClientes 	= $facturadoaux->{'total_facturado'};
			
				#my $totalFacturadoClientes = $preliqaux->getImporteComprobantesAplicadosenTango(
				#					$operacionaux->getProperty('nro_ext_operacion'));
				
				my $profitEstimado = $operacionaux->getProperty('profit_estimado');
				my $profitReal =  $totalFacturadoClientes - $totalFacturasxOpe;
				
				# Acumuladores ...
				$tot_fact_provee = $tot_fact_provee + $totalFacturasxOpe; 
				$tot_fact_clientes = $tot_fact_clientes + $totalFacturadoClientes; 
				$tot_profits_estimados = $tot_profits_estimados + $profitEstimado; 
				$tot_profits_reales = $tot_profits_reales + $profitReal; 
				
				if ( $forminput->getfield('salida') eq 'EX' ){
						$listado_html .= &imprimoDetalleProfitsExcel( $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'},
													 $arreglooperaciones->[$x_operaciones]{'nombre_buque'} ,
													 $totalFacturasxOpe,
													 $totalFacturadoClientes,
													 $profitEstimado,
													 $profitReal,
													 $sep_campo,
													 $sep_registro );
				}else{									 
						 $listado_html .= "<tr>\n";
						#==== Detalle de la Columna Nro de Operacion
						my $content	= $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'};
						if (!$content)
							{$content	= "Sin asignar";}
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','nro_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
						$tag->setproperty('content',$content);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						#==== Detalle de la Columna Buque
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','buque_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_buque'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
		    
		               #==== Detalle de la Columna Total Factura de proveedores
				        $numero = Std::Numero->new($totalFacturasxOpe);
				        my $content	= $numero->FormatoNumero('MONEDA');

				        my $tag = Std::HTMLObject->new();	
				        $tag->setproperty('tipo','celda');
				        $tag->setproperty('name','total_facturas_provee' . $x_operaciones);
				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				        $tag->setproperty('content',$content);
				        my $atributos=undef;
				        $tag->setproperty('atributos',$atributos);
				        $listado_html.=$tag->gethtml();
		        
						#==== Detalle de la Columna Total Factura de Clientes
				        $numero = Std::Numero->new($totalFacturadoClientes);
				        my $content	= $numero->FormatoNumero('MONEDA');

				        my $tag = Std::HTMLObject->new();	
				        $tag->setproperty('tipo','celda');
				        $tag->setproperty('name','total_facturas_clientes' . $x_operaciones);
				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				        $tag->setproperty('content',$content);
				        my $atributos=undef;
				        $tag->setproperty('atributos',$atributos);
				        $listado_html.=$tag->gethtml();
				        
						#==== Detalle de la Columna Total Profit estimado
		                $numero = Std::Numero->new($profitEstimado);
				        my $content	= $numero->FormatoNumero('MONEDA');

				        my $tag = Std::HTMLObject->new();	
				        $tag->setproperty('tipo','celda');
				        $tag->setproperty('name','total_profit_estimado' . $x_operaciones);
				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				        $tag->setproperty('content',$content);
				        my $atributos=undef;
				        $tag->setproperty('atributos',$atributos);
				        $listado_html.=$tag->gethtml();
				        
						#==== Detalle de la Columna Total Profit Real
		                $numero = Std::Numero->new($profitReal);
				        my $content	= $numero->FormatoNumero('MONEDA');

				        my $tag = Std::HTMLObject->new();	
				        $tag->setproperty('tipo','celda');
				        $tag->setproperty('name','total_profit_real' . $x_operaciones);
				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				        $tag->setproperty('content',$content);
				        my $atributos=undef;
				        $tag->setproperty('atributos',$atributos);
				        $listado_html.=$tag->gethtml();
				        				
		        		#==== Detalle de la Columna Acciones
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','acciones_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$operacionaux->getBotonera());
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();			 	
					}

	}	

	# Subtotal Para el Ultimo Cliente de la Ultima Operacion
	 if ( $forminput->getfield('salida') eq 'EX'){
        $listado_html .= $sep_registro;
     }else{   
		$listado_html .= "<tr>\n";	
		
	
		if ($cantoperaciones == 0)
			{$listado_html = "No hay Operaciones.";}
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
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        #==== Pie de la Columna Buque
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_buque');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			
	        #==== Pie de la Columna Facturas de Proveedores
			my $content="";
			my $numero = Std::Numero->new($tot_fact_provee);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_fact_provee');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();


	        #==== Pie de la Columna Facturas de Clientes
			my $content="";
			my $numero = Std::Numero->new($tot_fact_clientes);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_fact_clientes');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        #==== Pie de la Columna Profit Estimado
			my $content="";
			my $numero = Std::Numero->new($tot_profits_estimados);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_profits_estimados');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        
	        #==== Pie de la Columna Profit Real
			my $content="";
			my $numero = Std::Numero->new($tot_profits_reales);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_profits_reales');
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
	}	
	return $listado_html;
    
    
}

sub imprimoDetalleProfitsExcel(){
		my $nro_operacion	= shift;
		my $nombre_buque	= shift;
		my $totalfacturasProve	= shift;
		my $totalfacturascliente	= shift;
		my $profitEstimado		= shift;
		my $profitReal			= shift;
		my $sep_campo			= shift;
		my $sep_registro		= shift;

		my $txt_detalle = "";

		my $numero = Std::Numero->new($totalfacturasProve);
		my $t_facturasProve = $numero->FormatoNumero('decimal');    

		$numero = Std::Numero->new($totalfacturascliente);
		my $t_facturasCliente = $numero->FormatoNumero('decimal'); 	  

		$numero = Std::Numero->new($profitEstimado);
		my $t_profitestimado = $numero->FormatoNumero('decimal'); 	  
		
		$numero = Std::Numero->new($profitReal);
		my $t_profitreal = $numero->FormatoNumero('decimal'); 	  


		$txt_detalle   .= $sep_registro;
		 
   	    $txt_detalle	.= $nro_operacion     . $sep_campo;
   	    $txt_detalle	.= $nombre_buque          . $sep_campo;
   	  	
		$txt_detalle	.= $t_facturasProve        . $sep_campo;
		$txt_detalle	.= $t_facturasCliente      . $sep_campo;
		$txt_detalle	.= $t_profitestimado       . $sep_campo;
		$txt_detalle	.= $t_profitreal           . $sep_campo;
    	
    return $txt_detalle;
													
}

sub imprimoDetalleFinancieroExcel(){
		my $nro_operacion		= shift;
		my $nombre_buque		= shift;
		my $cliente_inicial		= shift;
		my $fecha_partida		= shift;
		my $estado_operacion		= shift;
		my $totalAjustado		= shift;
		my $profitEstimado		= shift;
		my $totaladelcliente		= shift;
		my $pagosrealizados		= shift;
		my $pagos_a_cta		= shift;
		my $credito			= shift;
		my $deuda			= shift;
		my $sep_campo			= shift;
		my $sep_registro		= shift;

		my $txt_detalle = "";

		my $numero = Std::Numero->new($totalAjustado);
		my $t_ajustado = $numero->FormatoNumero('decimal');    

		$numero = Std::Numero->new($totaladelcliente);
		my $t_adelcliente = $numero->FormatoNumero('decimal'); 	  

		$numero = Std::Numero->new($pagosrealizados);
		my $t_pagosrealizados = $numero->FormatoNumero('decimal'); 	  

		$numero = Std::Numero->new($pagos_a_cta);
		my $t_pagosrealizados_a_cta = $numero->FormatoNumero('decimal'); 	  
	
		$numero = Std::Numero->new($profitEstimado);
		my $t_profitestimado = $numero->FormatoNumero('decimal'); 	  
		
		$numero = Std::Numero->new($credito);
		my $t_credito = $numero->FormatoNumero('decimal'); 	  
		
		$numero = Std::Numero->new($deuda);
		my $t_deuda = $numero->FormatoNumero('decimal'); 	  
		
		
		$txt_detalle   .= $sep_registro;
		 
   	    $txt_detalle	.= $nro_operacion  		   		. $sep_campo;
   	    $txt_detalle	.= $nombre_buque        	  	. $sep_campo;
   	  	$txt_detalle	.= $cliente_inicial        	  	. $sep_campo;
		$txt_detalle	.= $fecha_partida        	  	. $sep_campo;
		$txt_detalle	.= $estado_operacion          	. $sep_campo;
		
		$txt_detalle	.= $t_ajustado        		. $sep_campo;
		$txt_detalle	.= $t_profitestimado           	. $sep_campo;
		$txt_detalle	.= $t_adelcliente      			. $sep_campo;
		$txt_detalle	.= $t_pagosrealizados       	. $sep_campo;
		$txt_detalle	.= $t_pagosrealizados_a_cta    	. $sep_campo;
		$txt_detalle	.= $t_credito       	. $sep_campo;
		$txt_detalle	.= $t_deuda       	. $sep_campo;
    	
    return $txt_detalle;
													
}

###########################################
# Listado Completo de las Operaciones
###########################################
sub listoOperacionesconliquidaciones(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
    my $tipo_salida         = shift;
    
    my $sep_campo		    = "\t";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    
    if ( $tipo_salida eq 'EX'){
	    # Imprime el header al excel
	    $listado_html = &armoEncabezadoReporteLiquidadoExcel($sep_campo, $sep_registro);
	}    
	else {    
	    # Imprime el tabla en pantalla
	    $listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
	    $listado_html .= "<tr>\n";
		$listado_html .= armoEncabezadoTablaLiquidado($listado_html);
	}
	    
	my $numero              = "";
	my $tot_adel_cli        = 0;
	my $tot_liquidado       = 0;
	
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
				my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglooperaciones->[$x_operaciones]{'id_operacion'});
	
				
                # ABRO CURSOR DE LIQUIDACIONES
                my $queryst = "";
                $queryst.=" SELECT  pc.id_cliente , cli.desc_cliente descripcion";
	            $queryst.=" 	   , sum (( CASE ft.t_comp WHEN 'N/C' THEN ft.unidades *(-1) ELSE ft.unidades END ) ) monto "; 
	            $queryst.=" FROM isa_recibos_tango   ft "; 
	            $queryst.="     ,isa_preliquidaciones_comprobantes pcbtes "; 
	            $queryst.="     ,isa_preliquidaciones_cab pc "; 
	            $queryst.="     ,isa_clientes_tango cli "; 
	            $queryst.=" WHERE 1=1 "; 
	            $queryst.=" AND ft.t_comp  = pcbtes.tipo_comp COLLATE Latin1_General_BIN "; 
	            $queryst.=" AND ft.n_comp  = pcbtes.nro_comp COLLATE Latin1_General_BIN "; 
	            $queryst.=" AND pcbtes.id_preliquidacion = pc.id_preliquidacion "; 
	            $queryst.=" AND pc.id_operacion = " . $operacionaux->getProperty('id_operacion') ;
	            $queryst.=" AND pc.id_cliente   = cli." . $Tango::Config::campo_id_cliente . " " ; 
                $queryst.=" GROUP BY id_cliente , cli.desc_cliente "; 
		        $queryst.=" ORDER BY id_cliente  "; 
	
		        $Std::Config::debugging_digikol->ShowOnDebug('Query liq : ' . $queryst . '  <br>');                             
	            my $query		= Std::Query->new($conexionbd->conexion());
	            $query->querymultiple($queryst);
			    my $arregloliqxope	= $query->getfilas();		   
	            my $cantliqxope		= $query->getcantfilas();
	
                # ABRO CURSOR DE ANTICIPOS
                $queryst = "";
                $queryst.=" SELECT  cli." . $Tango::Config::campo_id_cliente . " id_cliente, cli.desc_cliente descripcion"; 
                $queryst.=" 	   , sum(ft.unidades ) monto "; 
                $queryst.=" FROM isa_recibos_tango   ft "; 
                $queryst.="     ,isa_comprobantes_aplicados pcbtes ";
                $queryst.="     ,isa_clientes_tango cli "; 
                $queryst.=" WHERE 1=1 "; 
                $queryst.=" AND ft.t_comp  = pcbtes.t_comp COLLATE Latin1_General_BIN ";
                $queryst.=" AND ft.n_comp  = pcbtes.nro_comp COLLATE Latin1_General_BIN ";
                $queryst.=" AND pcbtes.id_operacion = " . $operacionaux->getProperty('id_operacion') ;
                $queryst.=" AND ft.cod_client   = cli.cod_client "; 
                $queryst.=" GROUP BY cli." . $Tango::Config::campo_id_cliente . " , cli.desc_cliente";
                $queryst.=" ORDER BY id_cliente  ";
		            
	            $Std::Config::debugging_digikol->ShowOnDebug('Query ant : ' . $queryst . '  <br>');                             
	            $query->querymultiple($queryst);
			    my $arregloantxope	= $query->getfilas();		   
	            my $cantantxope		= $query->getcantfilas();

                $Std::Config::debugging_digikol->ShowOnDebug('Cantliqxope : ' . $cantliqxope . '  <br>');                         
                $Std::Config::debugging_digikol->ShowOnDebug('Cantantxope : ' . $cantantxope . '  <br>');                         
	
	            my $primer_ciclo = 1;
	            my $x_antxope=0;
	            my $x_liqxope=0;
	            my $ant_id_cliente = "";
	            my $liq_id_cliente = "";

	            my $monto_ant = 0;
	            my $monto_liq = 0;
	            my $fin       = 1; 
	            my $desc_cliente = "";
	            for (my $i=0; 1 eq $fin ; $i++ )
	            {
    	        	$Std::Config::debugging_digikol->ShowOnDebug('ITERACION : ' . $i . '  <br>');                         
    	        	
	                # Seteo variables de cliente actual
	                $ant_id_cliente = $arregloantxope->[$x_antxope]{'id_cliente'};
	                $liq_id_cliente = $arregloliqxope->[$x_liqxope]{'id_cliente'};
                    
                    $Std::Config::debugging_digikol->ShowOnDebug('ANT ID CLI : ' . $ant_id_cliente . '  <br>');                         
    	        	$Std::Config::debugging_digikol->ShowOnDebug('LIQ ID CLI : ' . $liq_id_cliente . '  <br>');                         
       
	                    
                    # Obtengo los valores de Monto Liquidado y Monto Anticipo
                    
                    if ($ant_id_cliente eq $liq_id_cliente ) {
	                    $monto_ant = $arregloantxope->[$x_antxope]{'monto'};
	                    $monto_liq = $arregloliqxope->[$x_liqxope]{'monto'};
	                    $desc_cliente = $arregloantxope->[$x_antxope]{'descripcion'}; 
	                    # Avanzo mientras no sea el ultimo
	                    if ($x_liqxope < $cantliqxope) {
	                        $x_liqxope++;
	                    }
	                    if ($x_antxope < $cantantxope) {
	                        $x_antxope++;
	                    }
	                    
	                    $Std::Config::debugging_digikol->ShowOnDebug('Cliente : ' . $arregloantxope->[$x_antxope]{'descripcion'} . '  <br>');	                
	                    
                    } elsif ($ant_id_cliente > $liq_id_cliente ) {
                        $Std::Config::debugging_digikol->ShowOnDebug('Entro por anticipo > a liquidado  <br>');	  
                        if (!$liq_id_cliente){              
                            $Std::Config::debugging_digikol->ShowOnDebug('No existe cliente...  <br>');
                            $monto_ant = $arregloantxope->[$x_antxope]{'monto'};
	                        $monto_liq = 0;
	                        $desc_cliente = $arregloantxope->[$x_antxope]{'descripcion'}; 
	                        # Avanzo mientras no sea el ultimo
	                        if ($x_antxope < $cantantxope) {
	                            $x_antxope++;
	                        }
	                    }else{       	  
	                        $monto_ant = 0;
	                        $monto_liq = $arregloliqxope->[$x_liqxope]{'monto'};
	                        $desc_cliente = $arregloliqxope->[$x_liqxope]{'descripcion'}; 
	                        # Avanzo mientras no sea el ultimo
	                        if ($x_liqxope < $cantliqxope) {
	                            $x_liqxope++;
	                        }
                        }
	                    
                    } elsif ($ant_id_cliente < $liq_id_cliente ) {
							if (!$ant_id_cliente){              
                            	$Std::Config::debugging_digikol->ShowOnDebug('No existe cliente de anticipo...  <br>');
                            	$monto_liq = $arregloliqxope->[$x_liqxope]{'monto'};
	                        $monto_ant = 0;
	                        $desc_cliente = $arregloliqxope->[$x_liqxope]{'descripcion'}; 
	                        # Avanzo mientras no sea el ultimo
	                        if ($x_liqxope < $cantliqxope) {
	                            $x_liqxope++;
	                        }
			    }else{	
		                    $monto_ant = $arregloantxope->[$x_antxope]{'monto'};
		                    $monto_liq = 0;
	        	            $desc_cliente = $arregloantxope->[$x_antxope]{'descripcion'}; 
	                	    # Avanzo mientras no sea el ultimo
	                    		if ($x_antxope < $cantantxope) {
	                        	$x_antxope++;
	                    		}
                    		}
	                    
                    }
                    
                    if ( $tipo_salida eq 'EX' ){
                        $listado_html .= & armoDetalleLiquidaciones(  $sep_campo, $sep_registro, $i,
                                                                    $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'}, 
                                                                    $arreglooperaciones->[$x_operaciones]{'nombre_buque'},
                                                                    $desc_cliente,
                                                                    $monto_ant,
                                                                    $monto_liq );
                    }else{                                                                  
                        # Armo la linea e imprimo. 
    	                $listado_html .= "<tr>\n";
    
                            #==== Detalle de la Columna Nro de Operacion
    				        my $content_nro_ope	= $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'};
    				        if (!$content_nro_ope)
    				            {$content_nro_ope	= "Sin asignar";}
    
                            my $content_buque = $arreglooperaciones->[$x_operaciones]{'nombre_buque'};
                            my $content_acciones = "&nbsp";
                        
                            if ( $i  ne 0 ){
    		                        $content_nro_ope = "&nbsp";
    		                         $content_buque   = "&nbsp";
    		                }           
    				        my $tag = Std::HTMLObject->new();	
    				        $tag->setproperty('tipo','celda');
    				        $tag->setproperty('name','nro_' . $x_operaciones);
    				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
    				        $tag->setproperty('content',$content_nro_ope);
    				        my $atributos=undef;
    				        $tag->setproperty('atributos',$atributos);
    				        $listado_html.=$tag->gethtml();
    
    				        #==== Detalle de la Columna Buque
    				        my $tag = Std::HTMLObject->new();	
    				        $tag->setproperty('tipo','celda');
    				        $tag->setproperty('name','buque_' . $x_operaciones);
    				        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
    				        $tag->setproperty('content',$content_buque);
    				        my $atributos=undef;
    				        $tag->setproperty('atributos',$atributos);
    				        $listado_html.=$tag->gethtml();    
    				                
    				        $Std::Config::debugging_digikol->ShowOnDebug('Cliente : ' . $desc_cliente . '  <br>');	                
				            #==== Detalle de la Columna Cliente
				            my $tag = Std::HTMLObject->new();	
				            $tag->setproperty('tipo','celda');
				            $tag->setproperty('name','cliente_' . $i);
				            $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				            $tag->setproperty('content',$desc_cliente);
				            my $atributos=undef;
				            $tag->setproperty('atributos',$atributos);
				            $listado_html.=$tag->gethtml();

			                #==== Detalle de la Columna Total Adelantado Cliente
		                    $numero = Std::Numero->new($monto_ant);
		                    my $content	= $numero->FormatoNumero('MONEDA');

		                    my $tag = Std::HTMLObject->new();	
		                    $tag->setproperty('tipo','celda');
		                    $tag->setproperty('name','adelantado_cliente_' . $i);
		                    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		                    $tag->setproperty('content',$content);
		                    my $atributos=undef;
		                    $tag->setproperty('atributos',$atributos);
		                    $listado_html.=$tag->gethtml();
		            
		            
		                    #==== Detalle de la Columna Total Liquidado
		                    $numero = Std::Numero->new($monto_liq);
		                    my $content	= $numero->FormatoNumero('MONEDA');
    
	        	            my $tag = Std::HTMLObject->new();	
		                    $tag->setproperty('tipo','celda');
		                    $tag->setproperty('name','total_liquidado_' . $i);
		                    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		                    $tag->setproperty('content',$content);
		                    my $atributos=undef;
		                    $tag->setproperty('atributos',$atributos);
		                    $listado_html.=$tag->gethtml();
        
		                    if ( $i  eq 0 ){
		                        $content_acciones = $operacionaux->getBotonera();
		                    }        
		        	
		        	        #==== Detalle de la Columna Acciones
		        	     
        			        my $tag = Std::HTMLObject->new();	
				            $tag->setproperty('tipo','celda');
				            $tag->setproperty('name','acciones_' . $i); 
				            $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				            $tag->setproperty('content',$content_acciones);
				            my $atributos=undef;
				            $tag->setproperty('atributos',$atributos);
				            $listado_html.=$tag->gethtml();			 	
				          
                    
    	                    $listado_html .= "</tr>\n";
                    
                    }
                    # SI LOS DOS CURSORES SE AGOTARON SALGO
	                if (($x_liqxope eq $cantliqxope ) and   ( $x_antxope eq $cantantxope )) {
	                    $fin = 0;
	                }
                    $Std::Config::debugging_digikol->ShowOnDebug('fin : ' . $fin . '  <br>');	                

		        }
		        

	}		

    if ( $tipo_salida eq 'EX'){
        $listado_html .= $sep_registro;
    }else{    
	    $listado_html .= "<tr>\n";
	

        if ($cantoperaciones == 0)
	        {$listado_html = "No hay Operaciones.";}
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
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna Buque
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_buque');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
    		#==== Pie de la Columna Cliente
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_cliente');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna Adelando  de Cliente
    		
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_adel_cli');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    		       
            #==== Pie de la Columna Ajustado
    		
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_ajustado');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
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
    }	 
	return $listado_html;
    
    
}

###########################################
# Listado Completo de Movimientos x operacion
###########################################
sub listoOperacionesMovimientos(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
    my $forminput	        = shift;
    
    my $sep_campo		    = "\t";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";	
	my $opelistaux;
	
    
    if ( $forminput->getfield('salida') eq 'EX'){
	    # Imprime el header al excel
	    $listado_html = &armoEncabezadoReporteMovimientoCompletoExcel($sep_campo, $sep_registro, 'FULL');
	}    
    else { 
        # Imprime el tabla en pantalla
		$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		$listado_html .= armoEncabezadoTablaMovimientos($listado_html, 'FULL');
	}    
	my $numero          = "";
	my $total_gen_dol_x_ope	= 0;
	my $total_gen_pes_x_ope	= 0;
	my $content_nro_ope = "";
	my $content_buque 	= "";
	my $content_cliente = "";
	my $content_dolares = 0;
	my $content_pesos	= 0;
	my $content_fecha	= "";
	my $content_cbte	= "";
	my $curr_rec		= 0; 
	my $x_movs			= 0; 
	my $content_acciones = "";
	my $x_operaciones	= 0; 
	
	my $cliente_filtro ;
	if ( $forminput->getfield('cliente') ne ""){
		my $query		= Std::Query->new($conexionbd->conexion());
		$cliente_filtro = $query->queryrecord(" SELECT COD_CLIENT from isa_clientes_tango WHERE id_gva14 = " . $forminput->getfield('cliente') );
	 }
	$Std::Config::debugging_digikol->ShowOnDebug('Cliente_filtro : ' . $cliente_filtro->{'COD_CLIENT'} . '  <br>');    
	$Std::Config::debugging_digikol->ShowOnDebug('Cantidad de operaciones : ' . $cantoperaciones . '  <br>');    
	for ($x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
				my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglooperaciones->[$x_operaciones]{'id_operacion'});
				my $fechaaux = Std::Fecha->new();
	            # ABRO CURSOR DE MOVIMIENTOS
                my $queryst = "";
				
				$Std::Config::debugging_digikol->ShowOnDebug('Operacion : ' . $operacionaux->getProperty('nro_ext_operacion') . '  <br>');    
				
                $queryst.=" SELECT  leyenda, COD_CLIENT, desc_cliente, T_COMP, N_COMP, " . 
							$fechaaux->getSqlServerSelect('fecha_emis', 'fecha_emis') . " , unidades, pesos ";
	            $queryst.=" FROM ComprobantesEmitidosxOpe( '" . $operacionaux->getProperty('nro_ext_operacion') . "' )"; 
				if ( $forminput->getfield('cliente') ne "" ){
					 $queryst.=" WHERE COD_CLIENT = '" . $cliente_filtro->{'COD_CLIENT'} . "' " ;
				 }			
	            $queryst.=" ORDER BY COD_CLIENT  "; 
	
		        $Std::Config::debugging_digikol->ShowOnDebug('Query Mov : ' . $queryst . '  <br>');                             
	            my $query		= Std::Query->new($conexionbd->conexion());
	            $query->querymultiple($queryst);
			    my $arreglomovxope	= $query->getfilas();		   
	            my $cantmovxope		= $query->getcantfilas();
	
                my $clienteant="";
				my $imp_dol_x_cli 	= 0;
				my $imp_pes_x_cli	= 0;
				my $imprimo_subtotal	= 0;
				my $total_dol_x_ope 	= 0; 
				my $total_pes_x_ope		= 0; 
				
				## Ciclo los movimientos
				$content_acciones 	= $operacionaux->getBotonera();
				$content_nro_ope	= $operacionaux->getProperty('nro_ext_operacion');
				$content_buque 		= $arreglooperaciones->[$x_operaciones]{'nombre_buque'};

				for ($x_movs=0; $x_movs<$cantmovxope; )
				{
					if ( $forminput->getfield('salida') eq 'EX'){
						$listado_html .= $sep_registro;
					}else{
						$listado_html .= "<tr>\n";
					}	
					my $desc_cliente="";
			        # ---------------------------------------------------------
					# SI CAMBIO DE CLIENTE ARMO EL ENCABEZADO
					# --------------------------------------------------------
					if ($arreglomovxope->[$x_movs]{'COD_CLIENT'} ne $clienteant)
					{
						$Std::Config::debugging_digikol->ShowOnDebug('Imprimo cliente nuevo ' . $x_movs . '<br>');
						
						# SOLO Imprimo Subtotal despues del primer Registro
						if ( $imprimo_subtotal ne 0 )
						{
								# Tengo que Imprime el Subtotal para ello creo un Registro Nuevo en la Tabla
								# Imprimo linea de totales
								$content_cliente  		= "SubTotal";
								$content_cbte			= "&nbsp";
								$content_fecha			= "&nbsp";
								$content_dolares		= $imp_dol_x_cli;
								$content_pesos			= $imp_pes_x_cli;
								# En la proxima ejecucion no debo imprimir el Subtotal
								$imprimo_subtotal = 0;
								$imp_dol_x_cli 	= 0;
								$imp_pes_x_cli	= 0;

								
						} else {

							$clienteant    			= $arreglomovxope->[$x_movs]{'COD_CLIENT'};
							$content_cliente  		= $arreglomovxope->[$x_movs]{'desc_cliente'};
							$content_cbte			= $arreglomovxope->[$x_movs]{'T_COMP'} . "." . $arreglomovxope->[$x_movs]{'N_COMP'};
							$content_fecha			= $arreglomovxope->[$x_movs]{'fecha_emis'} ;
							$content_dolares		= $arreglomovxope->[$x_movs]{'unidades'};
							$content_pesos			= $arreglomovxope->[$x_movs]{'pesos'};

						}
						
					}else {
						$content_cliente  		= "&nbsp";
						$content_cbte			= $arreglomovxope->[$x_movs]{'T_COMP'} . "." . $arreglomovxope->[$x_movs]{'N_COMP'};
						$content_fecha			= $arreglomovxope->[$x_movs]{'fecha_emis'} ;
						$content_dolares		= $arreglomovxope->[$x_movs]{'unidades'};
						$content_pesos			= $arreglomovxope->[$x_movs]{'pesos'};
						
					}
					
					$listado_html .= imprimoDetalleMovimientos ( 
											  $x_movs 
											, $x_operaciones 
											, $content_nro_ope 
											, $content_buque
											, $content_cliente
											, $content_cbte
											, $content_fecha
											, $content_dolares	
											, $content_pesos	
											, $content_acciones
											, $forminput->getfield('salida')
											,$sep_campo
											, $sep_registro); 
		
                    ##}
					$Std::Config::debugging_digikol->ShowOnDebug('Imprimo cliente nuevo ' . $content_nro_ope . '<br>');
					if ($content_cliente ne "SubTotal") {
						$imp_dol_x_cli = $imp_dol_x_cli + $arreglomovxope->[$x_movs]{'unidades'};
						$imp_pes_x_cli = $imp_pes_x_cli + $arreglomovxope->[$x_movs]{'pesos'};
						$total_dol_x_ope = $total_dol_x_ope + $arreglomovxope->[$x_movs]{'unidades'};
						$total_pes_x_ope = $total_pes_x_ope + $arreglomovxope->[$x_movs]{'pesos'};
						$total_gen_dol_x_ope = $total_gen_dol_x_ope + $arreglomovxope->[$x_movs]{'unidades'};
						$total_gen_pes_x_ope = $total_gen_pes_x_ope + $arreglomovxope->[$x_movs]{'pesos'};
						$x_movs++;
						$imprimo_subtotal = 1;
					}
					
					$content_acciones 	= "&nbsp";
					$content_nro_ope	= "&nbsp";
					$content_buque 		= "&nbsp";
					
		        } ## Fin del ciclo de los comprobantes por operacion
				# Subtotal Para el Ultimo Cliente de la Operacion
				if ($cantmovxope) {
					# Imprimo linea de totales
					$content_nro_ope		= "&nbsp";
					$content_cliente  		= "SubTotal";
					$content_buque 			= "&nbsp";
					$content_cbte			= "&nbsp";
					$content_fecha			= "&nbsp";
					$content_dolares		= $imp_dol_x_cli;
					$content_pesos			= $imp_pes_x_cli;
				
					$listado_html .= imprimoDetalleMovimientos ( 
											  $x_movs 
											, $x_operaciones 
											, $content_nro_ope 
											, $content_buque
											, $content_cliente
											, $content_cbte
											, $content_fecha
											, $content_dolares	
											, $content_pesos	
											, $content_acciones
											, $forminput->getfield('salida')
											,$sep_campo
											, $sep_registro); 
		 		        


					# Imprimo linea de totales
					$content_nro_ope		= "Total";
					$content_cliente  		= "&nbsp";
					$content_buque 			= "&nbsp";
					$content_cbte			= "&nbsp";
					$content_fecha			= "&nbsp";
					$content_dolares		= $total_dol_x_ope;
					$content_pesos			= $total_pes_x_ope;
					
				
					# Mando saldo por mail de todas las operaciones seleccionadas.
					if ( $forminput->getfield('cb_saldo') eq 'Y' )
					{
						$opelistaux	= Ope::OpeListado->new($conexionbd->conexion(), $arreglooperaciones->[$x_operaciones]{'id_operacion'}, 'Y');
						$opelistaux->ArmoArchivos();
					}	
					$listado_html .= imprimoDetalleMovimientos ( 
											  $x_movs 
											, $x_operaciones 
											, $content_nro_ope 
											, $content_buque
											, $content_cliente
											, $content_cbte
											, $content_fecha
											, $content_dolares	
											, $content_pesos	
											, $content_acciones
											, $forminput->getfield('salida')
											,$sep_campo
											, $sep_registro); 
		 
				}
	}	## Fin del ciclo de las operaciones	
	# Subtotal Para el Ultimo Cliente de la Ultima Operacion
	 if ( $forminput->getfield('salida') eq 'EX'){
        $listado_html .= $sep_registro;
     }else{   
		$listado_html .= "<tr>\n";
		
		if ($cantoperaciones == 0)
		{
			$listado_html = "No hay Operaciones.";
		} else
		{ 	
			$listado_html .= "<tr>\n";

    		#==== Pie de la Columna Nro
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_nro');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna Buque
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_buque');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
    		#==== Pie de la Columna Cliente
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_cliente');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna Comprobante
    		
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_comprobante');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    		       
            #==== Pie de la Columna Fecha
    		
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_fecha');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
			my $content_money ="";
			my $numero = Std::Numero->new($total_gen_dol_x_ope);
			$content_money =$numero->FormatoNumero('MONEDA');
            #==== Pie de la Columna Dolares
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_dolares');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content',$content_money);
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
			my $numero = Std::Numero->new($total_gen_pes_x_ope);
			$content_money =$numero->FormatoNumero('MONEDA');
            
			#==== Pie de la Columna Pesos
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_pesos');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content',$content_money);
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
    	} 
		return $listado_html;
  } # Fin Funcion  Movimientos

  ###########################################
# Listado Completo de Movimientos x Nuevo
###########################################
sub listoOperacionesMovimientosPorCliente()
{
    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
    my $forminput	        = shift;

		
    my $listado_html	="";	
	my $opelistaux;
	my $sep_campo		    = "\t";
	my $sep_registro	    = "\n";
	
	
	if ( $forminput->getfield('salida') ne 'EX'){
    
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		$listado_html .= armoEncabezadoTablaMovimientos($listado_html, 'FULL');
	}    
	my $numero          = "";
	my $total_gen_dol_x_ope	= 0;
	my $total_gen_pes_x_ope	= 0;
	my $content_nro_ope = "";
	my $content_buque 	= "";
	my $content_cliente = "";
	my $content_tcomp	= "";
	my $content_dolares = 0;
	my $content_pesos	= 0;
	my $content_fecha	= "";
	my $content_cbte	= "";
	my $curr_rec		= 0; 
	my $x_movs			= 0; 
	my $content_acciones = "";
	my $x_operaciones	= 0; 
	my $x_ope_excel	= 0; 
	my $arreglo_listado	;
	
	my $cliente_filtro ;
	if ( $forminput->getfield('cliente') ne ""){
		my $query		= Std::Query->new($conexionbd->conexion());
		$cliente_filtro = $query->queryrecord(" SELECT COD_CLIENT from isa_clientes_tango WHERE id_gva14 = " . $forminput->getfield('cliente') );
	 }
	$Std::Config::debugging_digikol->ShowOnDebug('Cliente_filtro : ' . $cliente_filtro->{'COD_CLIENT'} . '  <br>');    
	$Std::Config::debugging_digikol->ShowOnDebug('Cantidad de operaciones : ' . $cantoperaciones . '  <br>');    
	for ($x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
				my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglooperaciones->[$x_operaciones]{'id_operacion'});
				my $fechaaux = Std::Fecha->new();
	            # ABRO CURSOR DE MOVIMIENTOS
                my $queryst = "";
				
				$Std::Config::debugging_digikol->ShowOnDebug('Operacion : ' . $operacionaux->getProperty('nro_ext_operacion') . '  <br>');    
				
                $queryst.=" SELECT  leyenda, COD_CLIENT, desc_cliente, T_COMP, N_COMP, " . 
							$fechaaux->getSqlServerSelect('fecha_emis', 'fecha_emis') . " , unidades, pesos ";
	            $queryst.=" FROM ComprobantesEmitidosxOpe( '" . $operacionaux->getProperty('nro_ext_operacion') . "' )"; 
				if ( $forminput->getfield('cliente') ne "" ){
					 $queryst.=" WHERE COD_CLIENT = '" . $cliente_filtro->{'COD_CLIENT'} . "' " ;
				 }			
	            $queryst.=" ORDER BY COD_CLIENT  "; 
	
		        $Std::Config::debugging_digikol->ShowOnDebug('Query Mov : ' . $queryst . '  <br>');                             
	            my $query		= Std::Query->new($conexionbd->conexion());
	            $query->querymultiple($queryst);
			    my $arreglomovxope	= $query->getfilas();		   
	            my $cantmovxope		= $query->getcantfilas();
	
                my $clienteant="";
				my $imp_dol_x_cli 	= 0;
				my $imp_pes_x_cli	= 0;
				my $imprimo_subtotal	= 0;
				my $total_dol_x_ope 	= 0; 
				my $total_pes_x_ope		= 0; 
				
				## Ciclo los movimientos
				$content_acciones 	= $operacionaux->getBotonera();
				$content_nro_ope	= $operacionaux->getProperty('nro_ext_operacion');
				$content_buque 		= $arreglooperaciones->[$x_operaciones]{'nombre_buque'};

				for ($x_movs=0; $x_movs<$cantmovxope; )
				{
					if ( $forminput->getfield('salida') ne 'EX')
						{$listado_html .= "<tr>\n";}	
						
					my $desc_cliente="";
					
					$content_tcomp		= $arreglomovxope->[$x_movs]{'T_COMP'};
					
					if ( ($content_tcomp eq 'REC' ) or ($content_tcomp eq 'NCI' )) {
						$content_tcomp = 'ADV';
					} elsif ($content_tcomp eq 'N/C' ) {
						$content_tcomp = 'C/N';
					} elsif 	($content_tcomp eq 'FAC' ) {
						$content_tcomp = 'INV';
					}
					
			        # ---------------------------------------------------------
					# SI CAMBIO DE CLIENTE ARMO EL ENCABEZADO
					# --------------------------------------------------------
					if ($arreglomovxope->[$x_movs]{'COD_CLIENT'} ne $clienteant)
					{
						$Std::Config::debugging_digikol->ShowOnDebug('Imprimo cliente nuevo ' . $x_movs . '<br>');
						
						# SOLO Imprimo Subtotal despues del primer Registro
						if ( $imprimo_subtotal ne 0 )
						{
								# Tengo que Imprime el Subtotal para ello creo un Registro Nuevo en la Tabla
								# Imprimo linea de totales
								$content_cliente  		= "SubTotal";
								$content_cbte			= "&nbsp";
								$content_fecha			= "&nbsp";
								$content_dolares		= $imp_dol_x_cli;
								$content_pesos			= $imp_pes_x_cli;
								# En la proxima ejecucion no debo imprimir el Subtotal
								$imprimo_subtotal = 0;
								$imp_dol_x_cli 	= 0;
								$imp_pes_x_cli	= 0;

								
						} else {

							$clienteant    			= $arreglomovxope->[$x_movs]{'COD_CLIENT'};
							$content_cliente  		= $arreglomovxope->[$x_movs]{'desc_cliente'};
							$content_cbte			= $content_tcomp . "." . $arreglomovxope->[$x_movs]{'N_COMP'};
							$content_fecha			= $arreglomovxope->[$x_movs]{'fecha_emis'} ;
							$content_dolares		= $arreglomovxope->[$x_movs]{'unidades'};
						}
						
					}else {
						$content_cliente  		= "&nbsp";
						$content_cbte			= $content_tcomp . "." . $arreglomovxope->[$x_movs]{'N_COMP'};
						$content_fecha			= $arreglomovxope->[$x_movs]{'fecha_emis'} ;
						$content_dolares		= $arreglomovxope->[$x_movs]{'unidades'};
											
					}
					
					$listado_html .= imprimoDetalleMovimientos ( 
											  $x_movs 
											, $x_operaciones 
											, $content_nro_ope 
											, $content_buque
											, $content_cliente
											, $content_cbte
											, $content_fecha
											, $content_dolares	
											, $content_pesos	
											, $content_acciones
											, $forminput->getfield('salida')
											, $sep_campo
											, $sep_registro); 
					$Std::Config::debugging_digikol->ShowOnDebug('Comprobante: ' . $content_cbte. '  <br>');			
					# Agrego Datos al Arreglo

					if ( $forminput->getfield('salida') eq 'EX') {
						$arreglo_listado->[$x_ope_excel]{'nro_ext_operacion'}	= $content_nro_ope;
						if ( $content_buque eq "&nbsp" ) {
							$arreglo_listado->[$x_ope_excel]{'buque'} 			= "";
						} else {
							$arreglo_listado->[$x_ope_excel]{'buque'} 			= $content_buque;
						}
						$arreglo_listado->[$x_ope_excel]{'cliente'}			= $content_cliente;
						$arreglo_listado->[$x_ope_excel]{'comprobante'}		= $content_cbte;
						$arreglo_listado->[$x_ope_excel]{'fecha_emis'}		= $content_fecha;
						$arreglo_listado->[$x_ope_excel]{'amount'}			= $content_dolares;
						$Std::Config::debugging_digikol->ShowOnDebug('Buque en seteo MOV: ' . $arreglo_listado->[$x_ope_excel]{'buque'}. '  <br>');
						$x_ope_excel++;
						
					}
                    ##}
					$Std::Config::debugging_digikol->ShowOnDebug('Imprimo cliente nuevo ' . $content_nro_ope . '<br>');
					if ($content_cliente ne "SubTotal") {
						$imp_dol_x_cli = $imp_dol_x_cli + $arreglomovxope->[$x_movs]{'unidades'};
						$imp_pes_x_cli = $imp_pes_x_cli + $arreglomovxope->[$x_movs]{'pesos'};
						$total_dol_x_ope = $total_dol_x_ope + $arreglomovxope->[$x_movs]{'unidades'};
						$total_pes_x_ope = $total_pes_x_ope + $arreglomovxope->[$x_movs]{'pesos'};
						$total_gen_dol_x_ope = $total_gen_dol_x_ope + $arreglomovxope->[$x_movs]{'unidades'};
						$total_gen_pes_x_ope = $total_gen_pes_x_ope + $arreglomovxope->[$x_movs]{'pesos'};
						$x_movs++;
						$imprimo_subtotal = 1;
					}
					
					$content_acciones 	= "&nbsp";
					$content_nro_ope	= "&nbsp";
					$content_buque 		= "&nbsp";
					
		        } ## Fin del ciclo de los comprobantes por operacion
				# Subtotal Para el Ultimo Cliente de la Operacion
				if ($cantmovxope) {
					# Imprimo linea de totales
					$content_nro_ope		= "&nbsp";
					$content_cliente  		= "SubTotal";
					$content_buque 			= "&nbsp";
					$content_cbte			= "&nbsp";
					$content_fecha			= "&nbsp";
					$content_dolares		= $imp_dol_x_cli;
					$content_pesos			= $imp_pes_x_cli;
				
					$listado_html .= imprimoDetalleMovimientos ( 
											  $x_movs 
											, $x_operaciones 
											, $content_nro_ope 
											, $content_buque
											, $content_cliente
											, $content_cbte
											, $content_fecha
											, $content_dolares	
											, $content_pesos	
											, $content_acciones
											, $forminput->getfield('salida')
											,$sep_campo
											, $sep_registro); 


					# Imprimo linea de totales
					$content_nro_ope		= "Total";
					$content_cliente  		= "&nbsp";
					$content_buque 			= "&nbsp";
					$content_cbte			= "&nbsp";
					$content_fecha			= "&nbsp";
					$content_dolares		= $total_dol_x_ope;
					$content_pesos			= $total_pes_x_ope;
					
				
					# Mando saldo por mail de todas las operaciones seleccionadas.
					if ( $forminput->getfield('cb_saldo') eq 'Y' )
					{
						$opelistaux	= Ope::OpeListado->new($conexionbd->conexion(), $arreglooperaciones->[$x_operaciones]{'id_operacion'}, 'Y');
						$opelistaux->ArmoArchivos();
					}	
					$listado_html .= imprimoDetalleMovimientos ( 
											  $x_movs 
											, $x_operaciones 
											, $content_nro_ope 
											, $content_buque
											, $content_cliente
											, $content_cbte
											, $content_fecha
											, $content_dolares	
											, $content_pesos	
											, $content_acciones
											, $forminput->getfield('salida')
											,$sep_campo
											, $sep_registro
											); 
		
					# Agrego Datos al Arreglo

					if ( $forminput->getfield('salida') eq 'EX') {
						$arreglo_listado->[$x_ope_excel]{'nro_ext_operacion'}	= "";
						$arreglo_listado->[$x_ope_excel]{'buque'} 			= "Total";
						$arreglo_listado->[$x_ope_excel]{'cliente'}			= "";
						$arreglo_listado->[$x_ope_excel]{'comprobante'}		= "";
						$arreglo_listado->[$x_ope_excel]{'fecha_emis'}		= "";
						$arreglo_listado->[$x_ope_excel]{'amount'}			= $content_dolares;
						$Std::Config::debugging_digikol->ShowOnDebug('Buque en seteo OPE: ' . $content_buque. '  <br>');
						$Std::Config::debugging_digikol->ShowOnDebug('Buque en seteo OPE: ' . $arreglo_listado->[$x_ope_excel]{'buque'}. '  <br>');
						$x_ope_excel++;
					}
		
		 
				}
	}	## Fin del ciclo de las operaciones	
	# Subtotal Para el Ultimo Cliente de la Ultima Operacion
	 if ( $forminput->getfield('salida') eq 'EX' ) {
			$Std::Config::debugging_digikol->ShowOnDebug('Total x cliente: ' . $total_gen_dol_x_ope. '  <br>');
			$Std::Config::debugging_digikol->ShowOnDebug('indice: ' . $x_ope_excel. '  <br>');
			$arreglo_listado->[$x_ope_excel]{'nro_ext_operacion'}	= "";
			$arreglo_listado->[$x_ope_excel]{'buque'} 			= "Total General";
			$arreglo_listado->[$x_ope_excel]{'cliente'}			= "";
			$arreglo_listado->[$x_ope_excel]{'comprobante'}		= "";
			$arreglo_listado->[$x_ope_excel]{'fecha_emis'}		= "";
			$arreglo_listado->[$x_ope_excel]{'amount'}			= $total_gen_dol_x_ope;
			$listado_html = imprimoListadoMovimientosExcelxCliente($arreglo_listado, $x_ope_excel);
	 } else {	   
		$listado_html .= "<tr>\n";
		
		if ($cantoperaciones == 0)
		{
			$listado_html = "No hay Operaciones.";
		} else
		{ 	
			$listado_html .= "<tr>\n";

    		#==== Pie de la Columna Nro
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_nro');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna Buque
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_buque');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
    		#==== Pie de la Columna Cliente
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_cliente');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna Comprobante
    		
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_comprobante');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    		       
            #==== Pie de la Columna Fecha
    		
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_fecha');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
			my $content_money ="";
			my $numero = Std::Numero->new($total_gen_dol_x_ope);
			$content_money =$numero->FormatoNumero('MONEDA');
            #==== Pie de la Columna Dolares
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_dolares');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content',$content_money);
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
			my $numero = Std::Numero->new($total_gen_pes_x_ope);
			$content_money =$numero->FormatoNumero('MONEDA');
            
			#==== Pie de la Columna Pesos
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_pesos');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content',$content_money);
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
    	} 
		return $listado_html;
  } # Fin Funcion  Movimientos x Cliente
  
 
sub imprimoListadoMovimientosExcelxCliente{

	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $file_name = "MovimientosCliente.xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  Genero archivo excel..... ' . $cantoperaciones .  '<br>');
	
	open F_LOG, "> ../../log/MovimientosCliente.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
	    $worksheet->set_column(0, 0, 32);
		 $worksheet->set_column(1, 1, 68);
		$worksheet->set_column(2, 4, 15);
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
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('left');
	    $f_price_head->set_num_format('#,##0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

		# Create a format for the stock price
	    my $formato_texto = $workbook->add_format();
		$formato_texto->set_bold();
	    $formato_texto->set_size(12);
	    $formato_texto->set_align('left');
		$formato_texto->set_border(1);
		$formato_texto->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    ##$f_price->set_num_format('0.00');
		$f_price->set_num_format('#,##0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 	# Create a format for the stock price
	    my $formato_price = $workbook->add_format();
		$formato_price->set_bold();
	    $formato_price->set_size(12);
	    $formato_price->set_align('right');
	    ##$f_price->set_num_format('0.00');
		$formato_price->set_num_format('#,##0.00');
		$formato_price->set_border(1);
		$formato_price->set_border_color('black');
	
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		# Create a format for the stock price
	    my $f_date_head = $workbook->add_format();
	    $f_date_head->set_bold();
	    $f_date_head->set_size(12);
	    $f_date_head->set_align('left');
	    $f_date_head->set_num_format('dd.mm.yyyy');
		$f_date_head->set_border(2);
		$f_date_head->set_border_color('black');
		$f_date_head->set_bg_color('silver');
		
		## Inserto logo de ISA
		
		#$worksheet->insert_image('C1', 'c:/Servidor/isa/public_html/share/grafs/logoisa.jpg',30,0);
		$worksheet->insert_image('C1', '//isa-agents/datos/SERVIDOR_APACHE/Isa/public_html/share/grafs/logoisa.jpg',30,0);
		
		my $head_line = 1;
		$worksheet->write($head_line, 0, 'DATE: '	   , $header);
		$worksheet->write($head_line, 1,  today->day . '-'. today->month . '-' . today->year  , $f_date_head);
		$head_line += 1;
		$worksheet->write($head_line, 0, 'CLIENT: '						   ,$header);
	    $worksheet->write($head_line, 1, $arreglo_listado->[0]{'cliente'}  ,$header);
		$head_line += 1;
		$worksheet->write($head_line, 0, 'TOTAL AMOUNT: '		   ,$header);
		$worksheet->write($head_line, 1, $arreglo_listado->[$cantoperaciones]{'amount'}  ,$f_price_head);
		
		
		
				
		$head_line = $head_line + 4;
		
	    $worksheet->write($head_line, 0, 'VESSEL', 							$header);
	    $worksheet->write($head_line, 1, 'INVOICES/ CREDITS / ADVANCES', 	$header);
		$worksheet->write($head_line, 2, 'DATE',							$header);
		$worksheet->write($head_line, 3, 'AMOUNT' , 						$header);
	    
		
		my $rec_line = $head_line + 1;	
		for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
		{
			# Armo Linea
			$Std::Config::debugging_digikol->ShowOnDebug('  Buque.... ' . $arreglo_listado->[$x_operaciones]{'buque'} .  '<br>');
			if ( $arreglo_listado->[$x_operaciones]{'buque'} eq 'Total'){
				$worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'buque'},		$formato_texto);
				$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'amount'},   	$formato_price); 
			}else{	
				$worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'buque'},		$f_text);
				$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'amount'},   	$f_price); 
			}	
			$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'comprobante'}, 	$f_text);
			$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'fecha_emis'},  	$f_date);
			
		
			$rec_line += 1;
		} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
		print F_LOG "============================================================================================\n"; 
		print F_LOG "Fin ImprimoMovimientosxCliente \n"; 
		print F_LOG "============================================================================================\n"; 
		close F_LOG;
		return $file_name;
 } # Fin Funcion  Movimientos
 
  ###########################################
# Listado Completo de Movimientos x operacion
###########################################
sub listoOperacionesResumenMovimientos(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
    my $forminput	        = shift;
    
    my $sep_campo		    = "\t";
	my $sep_registro	    = "\n";
	my $listado_html		= "";		
    
	## GENERO ENCABEZADO
    if ( $forminput->getfield('salida') eq 'EX'){
	    # Imprime el header al excel
	    $listado_html = &armoEncabezadoReporteMovimientoCompletoExcel($sep_campo, $sep_registro, 'RES');
	}    
	else { 
        # Imprime el tabla en pantalla
		$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		$listado_html .= armoEncabezadoTablaMovimientos($listado_html, 'RES');
	}    
	
	## GENERO DETALLE
	my $numero          = "";
	my $total_gen_dol_x_ope	= 0;
	my $content_nro_ope = "";
	my $content_buque 	= "";
	my $content_cliente = "";
	my $content_dolares = 0;
	my $content_estado	= "";
	my $content_fecha	= "";
	my $content_courier	= "";
	my $curr_rec		= 0; 
	my $content_acciones = "";
	my $x_operaciones	= 0; 
	
	my $cliente_filtro ;
	 if ( $forminput->getfield('cliente') ne ""){
		 my $query		= Std::Query->new($conexionbd->conexion());
		 $cliente_filtro = $query->queryrecord(" SELECT COD_CLIENT from isa_clientes_tango WHERE id_gva14 = " . $forminput->getfield('cliente') );
	 }
	$Std::Config::debugging_digikol->ShowOnDebug('Cliente_filtro : ' . $cliente_filtro->{'COD_CLIENT'} . '  <br>');    
	for ($x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
		{
				my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglooperaciones->[$x_operaciones]{'id_operacion'});
				my $fechaaux = Std::Fecha->new();
				
				$content_acciones 	= $operacionaux->getBotonera();
				$content_nro_ope	= $operacionaux->getProperty('nro_ext_operacion');
				$content_buque 		= $arreglooperaciones->[$x_operaciones]{'nombre_buque'};
				$content_estado		= $operacionaux->getDescEstadoOperacion($arreglooperaciones->[$x_operaciones]{'estado'});
				
				
				
				if ( $arreglooperaciones->[$x_operaciones]{'estado'} eq 'SB' ){
					# Tomo la información de Tango
					# ABRO CURSOR DE MOVIMIENTOS
					my $queryst = "";
				
					$Std::Config::debugging_digikol->ShowOnDebug('Operacion : ' . $operacionaux->getProperty('nro_ext_operacion') . '  <br>');    
				
					$queryst.=" SELECT  leyenda, COD_CLIENT, desc_cliente, sum(unidades) dolares ";
					$queryst.=" FROM ComprobantesEmitidosxOpe( '" . $operacionaux->getProperty('nro_ext_operacion') . "' )"; 
					if ( $forminput->getfield('cliente') ne "" ){
						$queryst.=" WHERE COD_CLIENT = '" . $cliente_filtro->{'COD_CLIENT'} . "' " ;
					}	
					$queryst.=" GROUP BY leyenda, COD_CLIENT, desc_cliente  "; 				
					$queryst.=" ORDER BY COD_CLIENT  "; 
		
					$Std::Config::debugging_digikol->ShowOnDebug('Query Mov : ' . $queryst . '  <br>');                             
		            my $query		= Std::Query->new($conexionbd->conexion());
		            $query->querymultiple($queryst);
				    my $arreglomovxope	= $query->getfilas();		   
		            my $cantmovxope		= $query->getcantfilas();
		
	              	my $total_dol_x_ope 	= 0; 
							
					## Ciclo los movimientos
					if ( $cantmovxope){
						$Std::Config::debugging_digikol->ShowOnDebug('Hay mov. para  : ' . $operacionaux->getProperty('nro_ext_operacion') . '  <br>');
						$content_acciones 	= $operacionaux->getBotonera();
						$content_nro_ope	= $operacionaux->getProperty('nro_ext_operacion');
						$content_buque 		= $arreglooperaciones->[$x_operaciones]{'nombre_buque'};
						$content_estado		= $operacionaux->getDescEstadoOperacion($arreglooperaciones->[$x_operaciones]{'estado'});
						if ( $arreglooperaciones->[$x_operaciones]{'estado'} eq 'SB')
						{
							$content_fecha		= $arreglooperaciones->[$x_operaciones]{'fmt_fecha_da_sent'};
							$content_courier	= $operacionaux->getProperty('nro_courier');
						}
						else{
							$content_fecha		= "&nbsp";
							$content_courier	= "&nbsp";
						}


						for (my $x_movs=0; $x_movs<$cantmovxope; $x_movs++ )
						{
							$Std::Config::debugging_digikol->ShowOnDebug('x_movs : ' . $x_movs . '  <br>');    
							if ( $forminput->getfield('salida') eq 'EX'){
								$listado_html .= $sep_registro;
							}else{
								$listado_html .= "<tr>\n";
							}	
							$content_cliente  		= $arreglomovxope->[$x_movs]{'desc_cliente'};
							$content_dolares		= $arreglomovxope->[$x_movs]{'dolares'};
					
							$listado_html .= imprimoDetalleMovimientosResumen ( 
											  $x_movs 
											, $x_operaciones 
											, $content_nro_ope 
											, $content_buque
											, $content_cliente
											, $content_dolares
											, $content_estado
											, $content_fecha
											, $content_courier	
											, $content_acciones
											, $forminput->getfield('salida')
											,$sep_campo
											, $sep_registro); 
		
                  
							$Std::Config::debugging_digikol->ShowOnDebug('Imprimo cliente nuevo ' . $content_nro_ope . '<br>');
							$total_dol_x_ope = $total_dol_x_ope + $arreglomovxope->[$x_movs]{'dolares'};
							$total_gen_dol_x_ope = $total_gen_dol_x_ope + $arreglomovxope->[$x_movs]{'dolares'};
					
							if ( $forminput->getfield('salida') eq 'PT') {
								$content_acciones 	= "&nbsp";
								$content_nro_ope	= "&nbsp";
								$content_buque 		= "&nbsp";
								$content_fecha 		= "&nbsp";
								$content_courier	= "&nbsp";
							}
						
						} ## Fin del ciclo de los movientos por cliente de una  operacion
						# Imprimo linea de totales
						if ( $forminput->getfield('salida') eq 'PT') {
							$content_nro_ope		= "&nbsp";
							$content_cliente  		= "Total";
							$content_buque 			= "&nbsp";
							$content_dolares		= $total_dol_x_ope;
					
							$listado_html .= imprimoDetalleMovimientosResumen ( 
										  $cantmovxope + 1
										, $x_operaciones 
										, $content_nro_ope 
										, $content_buque
										, $content_cliente
										, $content_dolares
										, $content_estado
										, $content_fecha
										, $content_courier	
										, $content_acciones
										, $forminput->getfield('salida')
										,$sep_campo
										, $sep_registro); 
						}
					
				
					}
				}else{ # Estado distinto a SB
					if ( $forminput->getfield('salida') eq 'EX'){
							$listado_html .= $sep_registro;
					}else{
							$listado_html .= "<tr>\n";
					}	
					my $queryst = "";
					$queryst.=" SELECT  * ";
					$queryst.=" FROM isa_totales_operaciones";
					$queryst.=" WHERE 1=1 ";
					$queryst.=" AND id_operacion = " . $operacionaux->getProperty('id_operacion') ;
	            
					my $query		= Std::Query->new($conexionbd->conexion());
					my $totales_opeaux	= $query->queryrecord($queryst);
					
					$content_fecha		= "&nbsp";
					$content_courier	= "&nbsp";
					$content_dolares = $totales_opeaux->{'tot_adel_cli'} - $totales_opeaux->{'tot_adel_prov'} - $totales_opeaux->{'tot_proveedores'};
										
					$listado_html .= imprimoDetalleMovimientosResumen ( 
										 $x_operaciones		
										, $x_operaciones 
										, $content_nro_ope 
										, $content_buque
										, $arreglooperaciones->[$x_operaciones]{'nombre_cliente'}
										, $content_dolares
										, $content_estado
										, $content_fecha
										, $content_courier	
										, $content_acciones
										, $forminput->getfield('salida')
										,$sep_campo
										, $sep_registro); 
					
				}
				
		}	## Fin del ciclo de las operaciones	
	# Subtotal Para el Ultimo Cliente de la Ultima Operacion
	 if ( $forminput->getfield('salida') eq 'EX'){
        $listado_html .= $sep_registro;
     }else{   
		$listado_html .= "<tr>\n";
		
		if ($cantoperaciones == 0)
		{
			$listado_html = "No hay Operaciones.";
		} else
		{ 	
			$listado_html .= "<tr>\n";

    		#==== Pie de la Columna Nro
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_nro');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna Buque
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_buque');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
    		#==== Pie de la Columna Cliente
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_cliente');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            my $content_money ="";
			my $numero = Std::Numero->new($total_gen_dol_x_ope);
			$content_money =$numero->FormatoNumero('MONEDA');
            #==== Pie de la Columna Dolares
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_dolares');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content',$content_money);
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna Estado
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_estado_op');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna Fecha DA
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_fecha_da');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna nro_courier
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_nro_courier');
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
    	} 
		return $listado_html;
  } # Fin Funcion  Movimientos Resumen
  
###########################################
# Listado Cliente Resumen Movimientos
###########################################
sub listoClientesResumenMovimientos(){

    my $forminput	        = shift;
    
    my $sep_campo		    = "\t";
	my $sep_registro	    = "\n";
	my $listado_html		= "";		
    
	## GENERO ENCABEZADO
    if ( $forminput->getfield('salida') eq 'EX'){
	    # Imprime el header al excel
	    $listado_html = &armoEncabezadoReporteClienteMovimientoResumenExcel($sep_campo, $sep_registro);
	}    
	else { 
        # Imprime el tabla en pantalla
		$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		$listado_html .= armoEncabezadoTablaClientesMovimientosResumen($listado_html);
	}    
	
	## GENERO DETALLE
	my $numero          = "";
	my $total_gen_dol_x_ope	= 0;
	my $content_nro_ope = "";
	my $content_buque 	= "";
	my $content_cliente = "";
	my $content_dolares = 0;
	my $curr_rec		= 0; 
	my $content_acciones = "";
	my $x_operaciones	= 0; 
	
	my $cliente_filtro ;
	 if ( $forminput->getfield('cliente') ne ""){
		 my $query		= Std::Query->new($conexionbd->conexion());
		 $cliente_filtro = $query->queryrecord(" SELECT COD_CLIENT from isa_clientes_tango WHERE id_gva14 = " . $forminput->getfield('cliente') );
	 }
	$Std::Config::debugging_digikol->ShowOnDebug('Cliente_filtro : ' . $cliente_filtro->{'COD_CLIENT'} . '  <br>');    
	
	# ABRO CURSOR DE MOVIMIENTOS
    my $queryst = "";
				
	# 'CLIENTE' resumen por cliente 
	$queryst.=" SELECT  COD_CLIENT, desc_cliente, leyenda, id_operacion , nombre_buque, sum(unidades) dolares ";
	$queryst.=" FROM ComprobantesEmitidos()";
	$queryst.=" WHERE 1=1 " ;
	if ( $forminput->getfield('cliente') ne "" )
		{$queryst.=" AND COD_CLIENT = '" . $cliente_filtro->{'COD_CLIENT'} . "' " ;}	
	if ($forminput->getfield('id_operacion') ne "")
		{$queryst.="  AND id_operacion = " . $forminput->getfield('id_operacion');}
	if ($forminput->getfield('nro_ext_operacion') ne "")
		{$queryst.="  AND leyenda = '" . $forminput->getfield('nro_ext_operacion') . "' ";}
	if ($forminput->getfield('buque') ne "")
		{$queryst.="  AND id_buque = " . $forminput->getfield('buque');}
	$queryst.=" GROUP BY COD_CLIENT, desc_cliente, leyenda, id_operacion, nombre_buque  "; 				
	$queryst.=" ORDER BY COD_CLIENT, leyenda  "; 
	
	$Std::Config::debugging_digikol->ShowOnDebug('Query Cli Mov : ' . $queryst . '  <br>');                             
    my $query		= Std::Query->new($conexionbd->conexion());
    $query->querymultiple($queryst);
    my $arreglomovxope	= $query->getfilas();		   
    my $cantmovxope		= $query->getcantfilas();
	
    my $total_dol_x_ope 	= 0; 

	for (my $x_movs=0; $x_movs<$cantmovxope; $x_movs++ )
	{
		
		if ( $forminput->getfield('salida') eq 'EX'){
			$listado_html .= $sep_registro;
		}else{
			$listado_html .= "<tr>\n";
		}	
								
		$content_nro_ope		= $arreglomovxope->[$x_movs]{'leyenda'};
		$content_buque 		= $arreglomovxope->[$x_movs]{'nombre_buque'};
		$content_cliente  		= $arreglomovxope->[$x_movs]{'desc_cliente'};
		$content_dolares		= $arreglomovxope->[$x_movs]{'dolares'};
		
		$Std::Config::debugging_digikol->ShowOnDebug('Operacion : ' . $arreglomovxope->[$x_movs]{'id_operacion'}. '<br>');    
		my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglomovxope->[$x_movs]{'id_operacion'});
		$content_acciones 	= $operacionaux->getBotonera();
							
		$listado_html .=imprimoDetalleMovimientosClienteResumen ( 
											  $x_movs 
											, $content_nro_ope 
											, $content_buque
											, $content_cliente
											, $content_dolares	
											, $content_acciones
											, $forminput->getfield('salida')
											,$sep_campo
											, $sep_registro); 
		
                  
		$Std::Config::debugging_digikol->ShowOnDebug('Imprimo cliente nuevo ' . $content_nro_ope . '<br>');
		$total_dol_x_ope = $total_dol_x_ope + $arreglomovxope->[$x_movs]{'dolares'};
		$total_gen_dol_x_ope = $total_gen_dol_x_ope + $arreglomovxope->[$x_movs]{'dolares'};
					
				
	} ## Fin del ciclo de los movientos por cliente de una  operacion
				# Imprimo linea de totales
				# $content_nro_ope		= "Total";
				# $content_cliente  		= "&nbsp";
				# $content_buque 			= "&nbsp";
				# $content_dolares		= $total_dol_x_ope;
			
					
				# $listado_html .= imprimoDetalleMovimientosClienteResumen ( 
										  # $cantmovxope + 1
										# , $content_nro_ope 
										# , $content_buque
										# , $content_cliente
										# , $content_dolares	
										# , $content_acciones
										# , $forminput->getfield('salida')
										# ,$sep_campo
										# , $sep_registro); 
		 
				
		
	# Subtotal Para el Ultimo Cliente de la Ultima Operacion
	 if ( $forminput->getfield('salida') eq 'EX'){
        $listado_html .= $sep_registro;
     }else{   
		$listado_html .= "<tr>\n";
		
		if ($cantmovxope == 0)
		{
			$listado_html = "No hay Operaciones.";
		} else
		{ 	
			$listado_html .= "<tr>\n";

    		#==== Pie de la Columna Nro
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_nro');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            #==== Pie de la Columna Buque
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_buque');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
    		#==== Pie de la Columna Cliente
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_cliente');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
    		$tag->setproperty('content','');
    		my $atributos=undef;
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    
            my $content_money ="";
			my $numero = Std::Numero->new($total_gen_dol_x_ope);
			$content_money =$numero->FormatoNumero('MONEDA');
            #==== Pie de la Columna Dolares
    		my $tag = Std::HTMLObject->new();
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','fin_dolares');
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
    		$tag->setproperty('content',$content_money);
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
    	} 
		return $listado_html;
  } # Fin Funcion  Cliente Movimientos Resumen
  
sub imprimoDetalleMovimientos () {
		my $x_movs = shift; 
		my $x_operaciones = shift; 
		my $content_nro_ope = shift ;
		my $content_buque 	= shift; 
		my $content_cliente	= shift; 
		my $content_cbte	= shift;  #$arreglomovxope->[$x_movs]{'T_COMP'} . " - " . $arreglomovxope->[$x_movs]{'N_COMP'}
		my $content_fecha	= shift;  # $content_fecha $arreglomovxope->[$x_movs]{'fecha_emis'} 
		my $content_dolares	= shift; 
		my $content_pesos	= shift;
		my $content_acciones = shift; 
		my $tipo_salida		= shift;
		my $sep_campo		= shift;
		my $sep_registro	= shift;
		
		
		my $listado_html = ""; 
		my $numero		 = "";
		my $estiloCelda	= $Std::Theme::EstiloCeldaTexto;
		my $estiloCeldaResaltado = $Std::Theme::EstiloCeldaTextoResaltado;
		my $estiloCeldaNumero		= $Std::Theme::EstiloCeldaNumero;
		
		if ( $content_nro_ope eq "Total"){
			$estiloCelda 			= $Std::Theme::EstiloCeldaTotalTexto;
			$estiloCeldaResaltado 	= $Std::Theme::EstiloCeldaTotalTexto;
			$estiloCeldaNumero		= $Std::Theme::EstiloCeldaTotalNumero;
		}
		
		if ( $tipo_salida eq 'PT' ) {
					#==== Detalle de la Columna Operacion
    				my $tag = Std::HTMLObject->new();	
    				$tag->setproperty('tipo','celda');
    				$tag->setproperty('name','nro_' . $x_operaciones);
    				$tag->setproperty('clasecss',$estiloCeldaResaltado);
    				$tag->setproperty('content', $content_nro_ope );
    				my $atributos=undef;
    				$tag->setproperty('atributos',$atributos);
    				$listado_html.=$tag->gethtml();
    
    				#==== Detalle de la Columna Buque
    				my $tag = Std::HTMLObject->new();	
    				$tag->setproperty('tipo','celda');
    				$tag->setproperty('name','buque_' . $x_operaciones);
    				$tag->setproperty('clasecss',$estiloCeldaResaltado);
    				$tag->setproperty('content', $content_buque );
    				my $atributos=undef;
    				$tag->setproperty('atributos',$atributos);
    				$listado_html.=$tag->gethtml();    
    				   				        
				    #==== Detalle de la Columna Cliente
				    my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','cliente_' . $x_movs);
					if ( $content_cliente eq "SubTotal" ){
							$tag->setproperty('clasecss',$estiloCelda);
					}else{		
							$tag->setproperty('clasecss',$estiloCeldaResaltado);
					}		
				    $tag->setproperty('content',$content_cliente);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();

                    #==== Detalle de la Columna Comprobante
				    my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','comprobante_' . $x_movs);
				    $tag->setproperty('clasecss',$estiloCelda);
				    $tag->setproperty('content', $content_cbte);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();

					#==== Detalle de la Columna Fecha
				    my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','fecha_emis_' . $x_movs);
				    $tag->setproperty('clasecss',$estiloCelda);
				    $tag->setproperty('content', $content_fecha );
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();
	
			        #==== Detalle de la Columna Monto en dolares
		            $numero = Std::Numero->new($content_dolares);
		            my $content	= $numero->FormatoNumero('MONEDA');
                    my $tag = Std::HTMLObject->new();	
                    $tag->setproperty('tipo','celda');
                    $tag->setproperty('name','dolares_' . $x_movs);
                    $tag->setproperty('clasecss',$estiloCeldaNumero);
                    $tag->setproperty('content',$content);
                    my $atributos=undef;
                    $tag->setproperty('atributos',$atributos);
                    $listado_html.=$tag->gethtml();
		            
		            
		            #==== Detalle de la Columna Monto en Pesos
		            $numero = Std::Numero->new($content_pesos);
		            my $content	= $numero->FormatoNumero('MONEDA');
    
	        	    my $tag = Std::HTMLObject->new();	
		            $tag->setproperty('tipo','celda');
		            $tag->setproperty('name','pesos_' . $x_movs );
		            $tag->setproperty('clasecss',$estiloCeldaNumero);
		            $tag->setproperty('content',$content);
		            my $atributos=undef;
		            $tag->setproperty('atributos',$atributos);
		            $listado_html.=$tag->gethtml();
        
		            #==== Detalle de la Columna Acciones
		        	     
        			my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','acciones_' . $x_movs); 
				    $tag->setproperty('clasecss',$estiloCelda);
				    $tag->setproperty('content',$content_acciones);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();			 	
				     
    	            $listado_html .= "</tr>\n";
			} else {
						# Impresión en excel
				
				$listado_html   .= $sep_registro;
				if ( $content_nro_ope eq "&nbsp" ) {
						$content_nro_ope = " ";
				}
				if ( $content_buque eq "&nbsp" ) {
						$content_buque = " ";
				}
				if ( $content_cliente eq "&nbsp" ) {
						$content_cliente = " ";
				}
				if ( $content_cbte eq "&nbsp" ) {
						$content_cbte = " ";
				}			
				if ( $content_fecha eq "&nbsp" ) {
						$content_fecha = " ";
				}
				if ( $content_dolares eq "&nbsp" ) {
						$content_dolares = " ";
				}
				if ( $content_pesos eq "&nbsp" ) {
						$content_pesos = " ";
				}	
				$listado_html	.= $content_nro_ope     . $sep_campo;
				$listado_html	.= $content_buque         . $sep_campo;
				$listado_html	.= $content_cliente       . $sep_campo;
				$listado_html	.= $content_cbte          . $sep_campo;
				$listado_html	.= $content_fecha         . $sep_campo;
				$numero = Std::Numero->new($content_dolares);
		        my $contentd = $numero->FormatoNumero('decimal');				
				$listado_html	.= $contentd        . $sep_campo;
				$numero = Std::Numero->new($content_pesos);
		        my $contentp = $numero->FormatoNumero('decimal');				
				$listado_html	.= $contentp 		  . $sep_campo;
			}			
        return $listado_html; 
		
}

sub imprimoDetalleMovimientosResumen () {
		my $x_movs = shift; 
		my $x_operaciones = shift; 
		my $content_nro_ope = shift ;
		my $content_buque 	= shift; 
		my $content_cliente	= shift; 
		my $content_dolares	= shift; 
		my $content_estado	= shift;
		my $content_fecha	= shift;
		my $content_courier	= shift;
		my $content_acciones 	= shift; 
		my $tipo_salida		= shift;
		my $sep_campo		= shift;
		my $sep_registro	= shift;
		
		
		my $listado_html = ""; 
		my $numero		 = "";
		my $estiloCelda				= $Std::Theme::EstiloCeldaTexto;
		my $estiloCeldaResaltadoSimple 	= $Std::Theme::EstiloCeldaTextoResaltado;
		my $estiloCeldaResaltado 	= $Std::Theme::EstiloCeldaTextoResaltado;
		my $estiloCeldaNumero		= $Std::Theme::EstiloCeldaNumero;
		
		if ( $content_cliente eq "Total"){
			$estiloCelda 			= $Std::Theme::EstiloCeldaTotalTexto;
			$estiloCeldaResaltado 	= $Std::Theme::EstiloCeldaTotalTexto;
			$estiloCeldaNumero		= $Std::Theme::EstiloCeldaTotalNumero;
		}
		
		if ( $tipo_salida eq 'PT' ) {
					#==== Detalle de la Columna Operacion
    				my $tag = Std::HTMLObject->new();	
    				$tag->setproperty('tipo','celda');
    				$tag->setproperty('name','nro_' . $x_operaciones);
    				$tag->setproperty('clasecss',$estiloCeldaResaltadoSimple);
    				$tag->setproperty('content', $content_nro_ope );
    				my $atributos=undef;
    				$tag->setproperty('atributos',$atributos);
    				$listado_html.=$tag->gethtml();
    
    				#==== Detalle de la Columna Buque
    				my $tag = Std::HTMLObject->new();	
    				$tag->setproperty('tipo','celda');
    				$tag->setproperty('name','buque_' . $x_operaciones);
    				$tag->setproperty('clasecss',$estiloCeldaResaltado);
    				$tag->setproperty('content', $content_buque );
    				my $atributos=undef;
    				$tag->setproperty('atributos',$atributos);
    				$listado_html.=$tag->gethtml();    
    				   				        
				    #==== Detalle de la Columna Cliente
				    my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','cliente_' . $x_movs);
					$tag->setproperty('clasecss',$estiloCelda);
					$tag->setproperty('content',$content_cliente);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();

        	        #==== Detalle de la Columna Monto en dolares
		            $numero = Std::Numero->new($content_dolares);
		            my $content	= $numero->FormatoNumero('MONEDA');
                    my $tag = Std::HTMLObject->new();	
                    $tag->setproperty('tipo','celda');
                    $tag->setproperty('name','dolares_' . $x_movs);
                    $tag->setproperty('clasecss',$estiloCeldaNumero);
                    $tag->setproperty('content',$content);
                    my $atributos=undef;
                    $tag->setproperty('atributos',$atributos);
                    $listado_html.=$tag->gethtml();
		            

			    #==== Detalle de la Columna Estado
			    my $tag = Std::HTMLObject->new();	
			    $tag->setproperty('tipo','celda');
			    $tag->setproperty('name','estado_' . $x_movs);
				$tag->setproperty('clasecss',$estiloCelda);
				$tag->setproperty('content',$content_estado);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

		
			    #==== Detalle de la Columna fecha_da
			    my $tag = Std::HTMLObject->new();	
			    $tag->setproperty('tipo','celda');
			    $tag->setproperty('name','fecha_da_' . $x_movs);
				$tag->setproperty('clasecss',$estiloCelda);
				$tag->setproperty('content',$content_fecha);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

			    #==== Detalle de la Columna courier
			    my $tag = Std::HTMLObject->new();	
			    $tag->setproperty('tipo','celda');
			    $tag->setproperty('name','courier_' . $x_movs);
				$tag->setproperty('clasecss',$estiloCelda);
				$tag->setproperty('content',$content_courier);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

			            
		            #==== Detalle de la Columna Acciones
		        	     
        			my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','acciones_' . $x_movs); 
				    $tag->setproperty('clasecss',$estiloCelda);
				    $tag->setproperty('content',$content_acciones);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();			 	
				     
    	            $listado_html .= "</tr>\n";
			} else {
						# Impresión en excel
				
				#$listado_html   .= $sep_registro;
				if ( $content_nro_ope eq "&nbsp" ) {
						$content_nro_ope = " ";
				}
				if ( $content_buque eq "&nbsp" ) {
						$content_buque = " ";
				}
				if ( $content_cliente eq "&nbsp" ) {
						$content_cliente = " ";
				}
				if ( $content_dolares eq "&nbsp" ) {
						$content_dolares = " ";
				}
				if ( $content_fecha eq "&nbsp" ) {
						$content_fecha = " ";
				}
				if ( $content_courier eq "&nbsp" ) {
						$content_courier = " ";
				}

				$listado_html	.= $content_nro_ope     . $sep_campo;
				$listado_html	.= $content_buque         . $sep_campo;
				$listado_html	.= $content_cliente       . $sep_campo;
				$numero = Std::Numero->new($content_dolares);
		        my $contentd = $numero->FormatoNumero('decimal');				
				$listado_html	.= $contentd        . $sep_campo;
				$listado_html	.= $content_estado       . $sep_campo;
				$listado_html	.= $content_fecha       . $sep_campo;
				$listado_html	.= $content_courier       . $sep_campo;
			}			
        return $listado_html; 
		
}

sub imprimoDetalleMovimientosClienteResumen () {
		my $x_movs = shift; 
		my $content_nro_ope = shift ;
		my $content_buque 	= shift; 
		my $content_cliente	= shift; 
		my $content_dolares	= shift; 
		my $content_acciones = shift; 
		my $tipo_salida		= shift;
		my $sep_campo		= shift;
		my $sep_registro	= shift;
		
		
		my $listado_html = ""; 
		my $numero		 = "";
		my $estiloCelda				= $Std::Theme::EstiloCeldaTexto;
		my $estiloCeldaResaltado 	= $Std::Theme::EstiloCeldaTextoResaltado;
		my $estiloCeldaNumero		= $Std::Theme::EstiloCeldaNumero;
		
		if ( $content_nro_ope eq "Total"){
			$estiloCelda 			= $Std::Theme::EstiloCeldaTotalTexto;
			$estiloCeldaResaltado 	= $Std::Theme::EstiloCeldaTotalTexto;
			$estiloCeldaNumero		= $Std::Theme::EstiloCeldaTotalNumero;
		}
		
		if ( $tipo_salida eq 'PT' ) {
		
					#==== Detalle de la Columna Cliente
				    my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','cliente_' . $x_movs);
					$tag->setproperty('clasecss',$estiloCelda);
					$tag->setproperty('content',$content_cliente);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();

					#==== Detalle de la Columna Operacion
    				my $tag = Std::HTMLObject->new();	
    				$tag->setproperty('tipo','celda');
    				$tag->setproperty('name','nro_' . $x_movs);
    				$tag->setproperty('clasecss',$estiloCeldaResaltado);
    				$tag->setproperty('content', $content_nro_ope );
    				my $atributos=undef;
    				$tag->setproperty('atributos',$atributos);
    				$listado_html.=$tag->gethtml();
    
    				#==== Detalle de la Columna Buque
    				my $tag = Std::HTMLObject->new();	
    				$tag->setproperty('tipo','celda');
    				$tag->setproperty('name','buque_' . $x_movs);
    				$tag->setproperty('clasecss',$estiloCeldaResaltado);
    				$tag->setproperty('content', $content_buque );
    				my $atributos=undef;
    				$tag->setproperty('atributos',$atributos);
    				$listado_html.=$tag->gethtml();    
    				   				        
				    #==== Detalle de la Columna Monto en dolares
		            $numero = Std::Numero->new($content_dolares);
		            my $content	= $numero->FormatoNumero('MONEDA');
                    my $tag = Std::HTMLObject->new();	
                    $tag->setproperty('tipo','celda');
                    $tag->setproperty('name','dolares_' . $x_movs);
                    $tag->setproperty('clasecss',$estiloCeldaNumero);
                    $tag->setproperty('content',$content);
                    my $atributos=undef;
                    $tag->setproperty('atributos',$atributos);
                    $listado_html.=$tag->gethtml();
		            
		            
		            #==== Detalle de la Columna Acciones
		        	     
        			my $tag = Std::HTMLObject->new();	
				    $tag->setproperty('tipo','celda');
				    $tag->setproperty('name','acciones_' . $x_movs); 
				    $tag->setproperty('clasecss',$estiloCelda);
				    $tag->setproperty('content',$content_acciones);
				    my $atributos=undef;
				    $tag->setproperty('atributos',$atributos);
				    $listado_html.=$tag->gethtml();			 	
				     
    	            $listado_html .= "</tr>\n";
			} else {
						# Impresión en excel
				
				#$listado_html   .= $sep_registro;
				if ( $content_nro_ope eq "&nbsp" ) {
						$content_nro_ope = " ";
				}
				if ( $content_buque eq "&nbsp" ) {
						$content_buque = " ";
				}
				if ( $content_cliente eq "&nbsp" ) {
						$content_cliente = " ";
				}
				if ( $content_dolares eq "&nbsp" ) {
						$content_dolares = " ";
				}
				$listado_html	.= $content_cliente       . $sep_campo;
				$listado_html	.= $content_nro_ope     . $sep_campo;
				$listado_html	.= $content_buque         . $sep_campo;
				
				$numero = Std::Numero->new($content_dolares);
		        my $contentd = $numero->FormatoNumero('decimal');				
				$listado_html	.= $contentd        . $sep_campo;
			}			
        return $listado_html; 
		
}
sub armoDetalleLiquidaciones(){
    
    my $sep_campo           = shift;
	my $sep_registro        = shift;
	my $iteracion           = shift;
	my $nro_ext_operacion   = shift;
    my $nombre_buque        = shift;
    my $nombre_cliente      = shift;
    my $monto_ant           = shift;
    my $monto_liq           = shift;
    
    my $txt_detalle = "";

    my $numero = Std::Numero->new($monto_ant);
    my $t_monto_ant = $numero->FormatoNumero('decimal');    

    $numero = Std::Numero->new($monto_liq);
    my $t_monto_liq = $numero->FormatoNumero('decimal');    

    $txt_detalle   .= $sep_registro;
    if ( $iteracion ne 0 ){
        $txt_detalle	.= " "     . $sep_campo;
        $txt_detalle	.= " "     . $sep_campo;
    }else{    
   	    $txt_detalle	.= $nro_ext_operacion     . $sep_campo;
   	    $txt_detalle	.= $nombre_buque          . $sep_campo;
   	}    
   	
   	$txt_detalle	.= $nombre_cliente        . $sep_campo;
   	$txt_detalle	.= $t_monto_ant             . $sep_campo;
   	$txt_detalle	.= $t_monto_liq             . $sep_campo;
    	
    return $txt_detalle;
    
}    	
sub armoEncabezadoTablaLiquidado() {
    
    my $listado_html   = shift;
    	
    #==== Header de la Columna Nro. Operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_ext_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Nro. Operacion');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Buque
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_buque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Buque');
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

	#==== Header de la Columna Cobrado de Clientes
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_recibos');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Adelantado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	#==== Header de la Columna Liquidado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_ncs');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Liquidado');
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

    return $listado_html;
    
 }   	
				
sub armoEncabezadoTablaMovimientos() {
    
    my $listado_html   		= shift;
	my $tipo_lis_movimiento = shift;
    	
    #==== Header de la Columna Nro. Operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_ext_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Nro. Operacion');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Buque
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_buque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Buque');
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

	if ( $tipo_lis_movimiento eq 'FULL' ) {
		#==== Header de la Columna Comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_comprobante');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Comprobante');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
	
		#==== Header de la Columna Fecha Emisión
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha.Emisión');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}
	#==== Header de la Columna Fecha Dolares
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_dolares');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Importe.en.Dolares');
	my $atributos=undef;            
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	if ( $tipo_lis_movimiento eq 'FULL' ) {	
		#==== Header de la Columna Fecha Pesos
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_pesos');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Importe.en.Pesos');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}else{
		#==== Header de la Columna Estado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_estado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Estado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Fecha DA
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fechada');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha.DA.Sent');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Courier
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nro_courier');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Nro. Courier');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}
		
	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

    return $listado_html;
    
 }   	
 
 sub armoEncabezadoTablaClientesMovimientosResumen() {
    
    my $listado_html   		= shift;
	
    
	#==== Header de la Columna Cliente
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cliente');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Cliente');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
    #==== Header de la Columna Nro. Operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_ext_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Nro. Operacion');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Buque
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_buque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Buque');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Fecha Dolares
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_dolares');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Importe.en.Dolares');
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

    return $listado_html;
    
 } # armoEncabezadoTablaClientesMovimientosResumen
 
sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;

	my $txt_errores="";
	
	if ($nextaction eq "alta")
		{
		 $nextaction = 'alta';
		 return $action, $txt_errores;
		}

   return $nextaction, $txt_errores;
}


sub ArmoComboEstados {
	my $estado		= shift;
	my $rec_selected 	= shift;
	
	#if (!$rec_selected)
	#	{$rec_selected = "OC";}
		
	my $combotipo= Std::ComboOpciones->new($estado,$rec_selected);
	
	my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());

	$combotipo->addopcion('','');
	$combotipo->addopcion('BO',$operacionaux->getDescEstadoOperacion('BO'));
	$combotipo->addopcion('PR',$operacionaux->getDescEstadoOperacion('PR'));
	$combotipo->addopcion('NO',$operacionaux->getDescEstadoOperacion('NO'));
	$combotipo->addopcion('OC',$operacionaux->getDescEstadoOperacion('OC'));
	$combotipo->addopcion('DE',$operacionaux->getDescEstadoOperacion('DE'));
	$combotipo->addopcion('SB',$operacionaux->getDescEstadoOperacion('SB'));
##	$combotipo->addopcion('CU',$operacionaux->getDescEstadoOperacion('CU'));
##	$combotipo->addopcion('CE',$operacionaux->getDescEstadoOperacion('CE'));

	return $combotipo;
}


1;
