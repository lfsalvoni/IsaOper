#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
# Modify by : Luciano Salvoni - 25-03-2021
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Tango::Config;
use Tango::OC;
use Tango::Recibo;
use Tango::OP;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Hora;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Ope::Config;
use Ope::Operacion;
use Ope::Buque;
use Ope::Cliente;
use Pag::Config;
use Tango::Preliquidacion;
use Std::HTMLObject;
use Spreadsheet::WriteExcel;
use Excel::Writer::XLSX;
use MIME::QuotedPrint;
use MIME::Base64;
use Date::Simple('date','today','ymd');

my $conexionbd = Std::BD->conecto(); 
my $varonload = "";

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="liscomppendientes";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $action				= $param->getparam("action");
my $tipo_input			= $param->getparam("tipo");
my $tipocomp_input		= $param->getparam("tipocomp");
my $nro_input			= $param->getparam("nro");
my $linea_input			= $param->getparam("linea");
my $tipocomp_pago       = $param->getparam("tipocomp_pago");
my $kind_input			= $param->getparam("kind");
my $fac_input			= $param->getparam("fac");
my $id_sucursal_input	= $param->getparam("id_sucursal");

if (!($action))
	{$action = "filtros";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action, $forminput);
 

 if ($forminput->getfield('id_sucursal'))
	{$id_sucursal_input = $forminput->getfield('id_sucursal');}	
 
&PresentoPantalla($action, $txt_errores);
	
exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";

	if ($action eq "filtros")
	{
			# Action que presenta la pantalla de filtros.
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Pag::Config::formfiltrospend);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
					
			#==== Tipo de Comprobante

			my $v_combo_comprobantes	= &ArmoComboComprobantes();
			$camposform->{'tipocomp'}	= $v_combo_comprobantes->gethtml('N');
			
			
			#==== Sucursal y Proveedor
			$Std::Config::debugging_digikol->ShowOnDebug('filtros sucursal : ' . $id_sucursal_input . '<br>');
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal_input); 
			($camposform->{'id_sucursal'},$camposform->{'proveedor'},
				$camposform->{'script_combos'}, $varonload)= $sucursal_aux->armoComboSucursalesProveedores(
															 $forminput->getfield('id_sucursal')
															,$forminput->getfield('proveedor'),
															'id_sucursal', 'proveedor', 
															'pag_comprobantes', 
															$usuario->getProperty('id_usuario'));
            
            my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_estimada_pago');
			$campoaux->setproperty('value', '');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_estimada_pago'} = $campoaux->gethtml();
			

			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Comprobantes');
			$camposform->{'boton'} 	= $campoaux->gethtml();


			my $v_combo_salida		= &armocombosalida('salida',    $forminput->getfield('salida'));
			$camposform->{'salida'}    		= $v_combo_salida->gethtml();
			
			
			$camposform->{'action_form'}	= $Pag::Config::cgiliscomppendientes . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
	}
	elsif ($action eq "listar")
		
			{
			
			$Std::Config::debugging_digikol->ShowOnDebug('En listar - sucursal : ' . $forminput->getfield('id_sucursal') . '<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('En listar - proveedor : ' . $forminput->getfield('proveedor') . '<br>');
			
			if ( $id_sucursal_input eq "1" || $id_sucursal_input eq "2" || $id_sucursal_input eq "7" 
					|| $id_sucursal_input eq "8" || $id_sucursal_input eq "10")
			{
				my $resultado =&listoComprobantesPendientes($id_sucursal_input);	
				if ( $forminput->getfield('salida') eq 'EX')
				{
					$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";

				}else{

						my $tempform = Std::Template->new();
						$tempform->setruta($Pag::Config::formlispagos_gen);
						$tempform->setheaderhtml(0);
					
						my $camposform;
						#==== Texto de Errores
						$camposform->{'txt_errores'}	= "";
						my $validaciones = "";

											
						
						$camposform->{'LISTADO_GENERICO'} =$resultado;
						$camposform->{'HIDDEN'} ='';
						
					
						my $b_volver = "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
						$camposform->{'boton'} 	=  $b_volver;
					
								
						$tempform->setcampos($camposform);
						$pantalla = $tempform->parsear();
						
					}
			}
			else{
				   $pantalla= "No se pueden realizar pagos para la empresa seleccionada! ";
			} 
			
		}
		else
		{	 $pantalla = "Acción Inválida";}
		

	          #===== ARMO PANTALLA

    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
    if ($tipo_input eq "popup")
			{$mensaje->settemplate($Std::Config::templatehelppopup);}
	    	
    $mensaje->setusuario($usuario);
	$mensaje->settitulo('Listado de Comprobantes Pendientes');
	$mensaje->setcuerpo($pantalla);
	$mensaje->setonload($varonload);
    $mensaje->mostrar();
	
    return 1;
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

sub cargoDocumentosAImputarOP { 

	my $forminput	= shift;
	my $opaux		= shift;

	my $txt_errores = "";
	my $v_cantcomp = $forminput->getfield('hid_cant_comprobantes');
    $Std::Config::debugging_digikol->ShowOnDebug('Cantidad de comprobantes ' .  $v_cantcomp .  " <br>");
	
    for ( my $x_registro=1; $x_registro<= $v_cantcomp; $x_registro++ ) {
		my ( $tcomp_apli, $ncomp_apli ) = split('_', $forminput->getfield('hid_cbte_aplicado_' . $x_registro));
		my $importe_to_apli = 0;
					
		$opaux->addLine(
							  $forminput->getfield('hid_t_comp3_' 			. $x_registro) 
							, $forminput->getfield('hid_n_comp3_' 			. $x_registro) 
							, $forminput->getfield('hid_cod_provee') 
							, $forminput->getfield('hid_unidades3_' 		. $x_registro)
							, $forminput->getfield('hid_total3_' 			. $x_registro)
							, $forminput->getfield('hid_importene3_' 		. $x_registro)
							, $forminput->getfield('hid_importeex3_' 		. $x_registro)
							, $forminput->getfield('hid_moneda3_' 			. $x_registro)
							, $forminput->getfield('hid_cotizacion3_' 		. $x_registro)
							, $forminput->getfield('hid_fecha_emis3_' 		. $x_registro)
							, $forminput->getfield('hid_cod_sector3_' 		. $x_registro)
							, $forminput->getfield('hid_fecha_vto3_' 		. $x_registro)
							, $tcomp_apli
							, $ncomp_apli
							, $importe_to_apli							
				)
							
	} # fin for comprobantes
		
	return ($txt_errores, $opaux);
}	


sub cargoDiferenciaOP { 
	my $opaux			= shift;
	my $importe_reten	= shift;
	my $importe_fondos	= shift;
	my $importe_Cbtes	= shift;

	my $txt_errores 	= "";
	my $cod_cuenta      = "522109";

    my ($tipo_cuenta, $id_banco, $desc_cuenta, $desc_banco, $moneda) = $opaux->getTipoCuenta( $cod_cuenta);

	my $importe_pesos = sprintf("%.2f",  $importe_Cbtes - ( $importe_reten + $importe_fondos ) ); 
    my $unidades      = sprintf("%.2f", $importe_pesos / $opaux->getProperty('COTIZACION')); 
	  
	my $renglon_emi = 0; 
	if ( $importe_pesos ne '0.00' && $importe_pesos ne '-0.00') {
		$Std::Config::debugging_digikol->ShowOnDebug('.     cargoDiferenciaOP Cuenta de Diferencia $ '  . $importe_pesos  .  " <br>");

		( $renglon_emi ) = $opaux->addLineImputaCuenta($cod_cuenta, $desc_cuenta, $importe_pesos, 'DIFERENCIA', $unidades, $moneda); 
	}
	
	return ($txt_errores);
}	

sub cargoRetencionesOP { 

	my $forminput	= shift;
	my $opaux		= shift;

	my $txt_errores 	= "";
	my $importe_reten 			= 0.00;
	my $importe_reten_mon_op 	= 0.00;
	my $v_cantcomp = $forminput->getfield('h_cant_retenciones');
	$Std::Config::debugging_digikol->ShowOnDebug('Cant. retenciones' .  $v_cantcomp .  " <br>");
	for ( my $x_registro=1; $x_registro<= $v_cantcomp; $x_registro++ ) {
			
		$opaux->addLineRet(
							  $forminput->getfield('h_tipo_reten' . $x_registro) 
							, $forminput->getfield('h_cod_reten'  . $x_registro) 
							, $forminput->getfield('retencion_'   . $x_registro) 
						);
		$importe_reten = $importe_reten + $forminput->getfield('retencion_'   . $x_registro);								
		$importe_reten_mon_op = $importe_reten_mon_op + $forminput->getfield('retencion_mon_op_'   . $x_registro);		
	}
		
	return ($txt_errores, $opaux, $importe_reten, $importe_reten_mon_op);
}	

sub cargoFormasPagoOP { 

	my $forminput	= shift;
	my $opaux		= shift;

	my $txt_errores = "";
	my $chequera = "";
	my $proxnro = "";
	my $importech = 0.0;
	my $fechaCheq = "";
	my $banco_cta = ""; 
	my $banco_cta_mon = ""; 
	
	my $importe_pesos	= 0.00;
	my $flag = 0;
	for (my $i = 0; $i < 5; $i++)
	{
		my $importe_pesos_fondo = 0.0; 
	$Std::Config::debugging_digikol->ShowOnDebug('Chequera'       . $forminput->getfield('chequera_' . $i)  .  " <br>");
	$Std::Config::debugging_digikol->ShowOnDebug('Nro. Cheque'    . $forminput->getfield('nro_cheque_' . $i)  .  " <br>");
	$Std::Config::debugging_digikol->ShowOnDebug('Nro. Interno; ' . $forminput->getfield('n_internoCheque_' . $i)  .  " <br>");
		if ( $forminput->getfield('banco_' . $i) != 0 )
		{
				$flag = 1;	
				($chequera, $proxnro, $importech, $fechaCheq) = split('_', $forminput->getfield('chequera_' . $i)); 
				$Std::Config::debugging_digikol->ShowOnDebug('Fecha Cheque:'       . $fechaCheq  .  " <br>");
				my $fecha_cheque= Std::Fecha->new($fechaCheq );
				$Std::Config::debugging_digikol->ShowOnDebug('CHEQUERA -->  ' . $chequera  .  " <br>");
				
				# Separo el nro de cuenta de la moneda de la cta 
				($banco_cta,$banco_cta_mon) = split('_', $forminput->getfield('banco_' . $i) );
				
				($importe_pesos_fondo) = $opaux->addLineFondos(
							  $banco_cta 
							, $chequera
							, $forminput->getfield('nro_cheque_' . $i) 
							, $forminput->getfield('importe_cheque_mon_cta_' . $i) 
							, $forminput->getfield('orden_cheque_' . $i)
							, $forminput->getfield('n_internoCheque_' . $i)
							, $fecha_cheque
						 );
				$importe_pesos = $importe_pesos + $importe_pesos_fondo;
		  }			 
	}	# Fin del while			 
		
	if ( $flag eq 0 )
	{
		$txt_errores = "No se marcó una forma de pago...";
	}	
			
	return ($txt_errores, $opaux, $importe_pesos );
}	

# NO SE UTILIZA MAS 
# Se muestra la moneda de los Cbtes Seleccionados
sub ArmoComboMonedas{
	my $mon_cte	     	= shift;
	my $tipo_selected	= shift;
	
	if (!$tipo_selected)
		{$tipo_selected = '0';}
		
	my $combotipomoneda	= Std::ComboOpciones->new($mon_cte,$tipo_selected);
	
	$combotipomoneda->addopcion('0'   ,'DOLARES');
	$combotipomoneda->addopcion('1'  ,'PESOS');
	
	return $combotipomoneda;
}


sub ArmoComboFormasDePago {
	my $cuentaSelected		= shift;
	my $chequeraSelected	= shift;
	my $indice				= shift;
	my $campoCuenta			= shift;
	my $campoChequera		= shift;
	my $orden				= shift;
	my $arregloCuenta		= shift;
	my $cantCuenta			= shift;	
	my $campoNroCheque		= shift;	
	my $op					= shift;
	

	my $sucursal_aux = Ope::Sucursal->new( $op->{'CONEXION'}, $op->getProperty('id_sucursal'));
	my $txt_combocuenta="";
	my $txt_java="";
	#my $txt_java_cheque="";
	my $txt_combochequera="";
	$Std::Config::debugging_digikol->ShowOnDebug('ORDEN EN EL COMBO: ' . $orden .'<br>');
	##===== Inicializo Combos
	$txt_combocuenta.="<SELECT name=\"". $campoCuenta     . "\" onChange=\"redirect_" . $indice . "(this.options.selectedIndex)\">\n";
	$txt_combochequera.="<SELECT name=\"". $campoChequera . "\" onChange=\"redirectNroCheque_" . $indice . "(this.options.selectedIndex)\">\n";
	##$txt_combochequera.="<SELECT name=\"". $campoChequera . "\">\n";
	
	##===== Inicializo Script

	$txt_java.="<SCRIPT>\n";
	$txt_java.="    <!--\n";
	$txt_java.="    var groups" . $indice . "=document.generarop3." . $campoCuenta . ".options.length\n";
	$txt_java.="    var group" . $indice . "=new Array(groups" . $indice . ")\n";
	#$txt_java.="    var groupCheque" . $indice . "=new Array(groups" . $indice . ")\n";
	$txt_java.="    for (i=0; i<groups" . $indice . "; i++) {\n";
	$txt_java.="         group" . $indice . "[i]=new Array()\n";
	#$txt_java.="         groupCheque" . $indice . "[i]=new Array()\n";
	$txt_java.="    }\n";
	
	if (!$cuentaSelected)
		{$txt_combocuenta.="<option value=\"0\" selected >Elegir Cuenta</option>\n";}
	else
		{$txt_combocuenta.="<option value=\"0\">Elegir Cuenta</option>\n";}
	
	#my $indiceGlobal=0;
    for (my $indiceCuenta=0; $indiceCuenta<$cantCuenta; $indiceCuenta++) {
   			
   			if ($arregloCuenta->[$indiceCuenta]{'cuenta_cast'} eq $cuentaSelected) {
   					$txt_combocuenta.="<option value=\"" . $arregloCuenta->[$indiceCuenta]{'cuenta_cast'} 
										   . "_" . $arregloCuenta->[$indiceCuenta]{'MONEDA'} 
										   . "\" selected> "
					                       . $arregloCuenta->[$indiceCuenta]{'cuenta_cast'} 
										   . " - " . $arregloCuenta->[$indiceCuenta]{'DESCRIPCIO'} 
										   . " - " . $arregloCuenta->[$indiceCuenta]{'MONEDA_CTA'} 
										   . "</option>\n";
		
					if (!$chequeraSelected)
		   			 	{$txt_combochequera.="<option value=\"0___\" selected >Elegir Chequera</option>\n";}
		  			else
		       			{$txt_combochequera.="<option value=\"0___\">Elegir Chequera</option>\n";}
   			}
   			else {
	   			$txt_combocuenta.="<option value=\"" . $arregloCuenta->[$indiceCuenta]{'cuenta_cast'}
                                           . "_" . $arregloCuenta->[$indiceCuenta]{'MONEDA'} 
										   . "\"> "
				                    . $arregloCuenta->[$indiceCuenta]{'cuenta_cast'} 
									. " - " . $arregloCuenta->[$indiceCuenta]{'DESCRIPCIO'} 
									. " - " . $arregloCuenta->[$indiceCuenta]{'MONEDA_CTA'} 
									. "</option>\n";
			}

				
		    my $query = Std::Query->new($conexionbd->conexion());
			my $fechaaux	= Std::Fecha->new();
			
			my $query_stmt  = "";
			
			if ( $arregloCuenta->[$indiceCuenta]{'cuenta_cast'} eq '111301') {  ## 111301 - VALORES A DEPOSITAR
				$query_stmt   = "SELECT CAST(N_CHEQUE as int ) N_CHEQUERA, N_CHEQUE PROXIMO_NR, cast(IMPORTE_CH as decimal (10,3)) as IMPORTE_CH , ";
				$query_stmt   .= $fechaaux->getSqlServerSelect('FECHA_CHEQ', 'FECHA_CHEQ') . ", N_INTERNO "; 
				$query_stmt   .= " FROM  isa_tesoreria_cheques_terceros  "; 
				$query_stmt   .= " WHERE ESTADO = 'C' "; 
				$query_stmt   .= " ORDER BY N_CHEQUE  ";
			} 
			else {
				$query_stmt   = "SELECT ch.N_CHEQUERA, ch.PROXIMO_NR, null IMPORTE_CH, null FECHA_CHEQ , null N_INTERNO"; 
				$query_stmt   .= " FROM  " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablates_chequeras . " ch "; 
				$query_stmt   .= " WHERE ch.COD_CUENTA = '" . $arregloCuenta->[$indiceCuenta]{'cuenta_cast'} . "' "; 
				$query_stmt   .= " AND ch.PROXIMO_NR between ch.DESDE_HAB and ch.HASTA_HAB "; 
				$query_stmt   .= " ORDER BY PROXIMO_NR ";
			}

			#$Std::Config::debugging_digikol->ShowOnDebug('Chequera STMT: ' . $query_stmt .'<br>');
			
		    $query->querymultiple($query_stmt);
		        
		    my $arregloChequeras=$query->getfilas();
		    my $cantChequeras=$query->getcantfilas();
            my $seleccionado ="";
		 	$txt_java.="    group" . $indice . "[$indiceCuenta+1][0]=new Option(\"Elegir Chequera\",\"0___\")\n";
			#$indiceGlobal++;			
		    for (my $indiceChequera=0; $indiceChequera<$cantChequeras; $indiceChequera++) {

				$Std::Config::debugging_digikol->ShowOnDebug('Chequera : ' . $indiceChequera . ' ' . $arregloChequeras->[$indiceChequera]{'N_CHEQUERA'}  . '<br>');
			
	   			if ($arregloCuenta->[$indiceCuenta]{'cuenta_cast'} eq $cuentaSelected)
    	    		{
    	    		 $Std::Config::debugging_digikol->ShowOnDebug('Query Chequeras: ' . $arregloChequeras->[$indiceChequera]{'N_CHEQUERA'} . " eq " . $chequeraSelected  . "<br>");
    	    			
					 if ($arregloChequeras->[$indiceChequera]{'N_CHEQUERA'} eq $chequeraSelected) {
                          $seleccionado = "selected";
        			 } else {
                          $seleccionado = "";
                     }
					 $txt_combochequera.="<option value=\"" 
					                  . $arregloChequeras->[$indiceChequera]{'N_CHEQUERA'} . "_" 
					                  . $arregloChequeras->[$indiceChequera]{'PROXIMO_NR'} . "\" " . $seleccionado . ">"
                                      . $arregloChequeras->[$indiceChequera]{'N_CHEQUERA'} . " " 
									  . $arregloChequeras->[$indiceChequera]{'IMPORTE_CH'} . " " 
									  . $arregloChequeras->[$indiceChequera]{'FECHA_CHEQ'} . " " 
									  . $arregloChequeras->[$indiceChequera]{'N_INTERNO'}  
									  . "</option>\n";
                }
	#			$txt_java_cheque.="    groupCheque". $indice . "[$indiceGlobal][0+1]=new Option(\"$arregloChequeras->[$indiceChequera]{'PROXIMO_NR'}\",\"$arregloChequeras->[$indiceChequera]{'PROXIMO_NR'}\")\n"; 
			 	$txt_java       .="    group" . $indice . "[$indiceCuenta+1][$indiceChequera+1]=new Option(\""
				                      . $arregloChequeras->[$indiceChequera]{'N_CHEQUERA'} . " " 
				                      . $arregloChequeras->[$indiceChequera]{'IMPORTE_CH'} . " " 
				                      . $arregloChequeras->[$indiceChequera]{'FECHA_CHEQ'} . " " 
									  . "\",\""
									  . $arregloChequeras->[$indiceChequera]{'N_CHEQUERA'} . "_" 
									  . $arregloChequeras->[$indiceChequera]{'PROXIMO_NR'} . "_" 
									  . $arregloChequeras->[$indiceChequera]{'IMPORTE_CH'} . "_" 
									  . $arregloChequeras->[$indiceChequera]{'FECHA_CHEQ'} . "_" 
									  . $arregloChequeras->[$indiceChequera]{'N_INTERNO'}  
									  . "\")\n";
	#			$indiceGlobal++;
			}
    }

	$txt_combocuenta.="</SELECT>\n";
	$txt_combochequera.="</SELECT>\n";
	#$txt_java.="	   \n";
	#$txt_java.= $txt_java_cheque . "\n"; 
	#$txt_java.="	   \n";
	
	#$txt_java.="    var tempNroCheque_" . $indice . "=document.generarop3.nro_cheque_" . $indice . "\n";
	$txt_java.="	function redirect_" . $indice . "(x){\n";
	#$txt_java.="		alert ( \"Valor de x:\" + x ) \n";
	$txt_java.="	   var temp_" . $indice . "=document.generarop3.". $campoChequera . "\n";
	$txt_java.="	   var temp_NroCheque_" . $indice . "=document.generarop3.". $campoNroCheque . "\n";
	$txt_java.="	   for (m=temp_" . $indice . ".options.length-1;m>0;m--){\n";
	$txt_java.="	   	   temp_" . $indice . ".options[m]=null\n";
	$txt_java.="	   }\n";
	$txt_java.="	   for (i=0;i<group" . $indice . "[x].length;i++){\n";
	$txt_java.="	   	   temp_" . $indice . ".options[i]=new Option(group" . $indice . "[x][i].text,group" . $indice . "[x][i].value)\n";
	#$txt_java.="	   	   tempNroCheque_" . $indice . " =hola";	
	$txt_java.="	   }\n";
	$txt_java.="	   temp_" . $indice . ".options[0].selected=true\n";
	$txt_java.="	   temp_NroCheque_" . $indice . ".value=''";
	$txt_java.="	}\n";
	$txt_java.="	//-->\n";
	
	
	$txt_java.="	function redirectNroCheque_"  . $indice . "(x){\n";
	$txt_java.="	   var tempChequera_"         . $indice . "=document.generarop3."                 . $campoChequera . " ;\n";
	$txt_java.="	   var tempNroCheque_"        . $indice . "=document.generarop3.nro_cheque_"      . $indice .  "; \n";
	$txt_java.="	   var tempOrden_"            . $indice . "=document.generarop3.orden_cheque_"    . $indice .  "; \n";
	$txt_java.="	   var tempImporteCheque_"    . $indice . "=document.generarop3.importe_cheque_mon_cta_"  . $indice .  "; \n";
	$txt_java.="	   var tempNroInternoCheque_" . $indice . "=document.generarop3.n_internoCheque_" . $indice .  "; \n";
	$txt_java.="	   a=tempChequera_"           . $indice . ".options[x].value;\n";
	$txt_java.="	   b=a.split('_') \n";
	$txt_java.="	   c=b[1].split('.') \n";
	$txt_java.="	   tempNroCheque_"        . $indice . ".value=c[0]; \n"; 
	$txt_java.="	   tempOrden_"            . $indice . ".value='" . $orden . "'; \n"; 
	$txt_java.="	   tempImporteCheque_"    . $indice . ".value=b[2] \n"; 
	#$txt_java.="		alert ( \"Valor de b[4]:\" + b[4] ) \n";
	$txt_java.="	   tempNroInternoCheque_" . $indice. ".value=b[4] \n"; 
	$txt_java.="	}\n";
	$txt_java.="	//-->\n";
	$txt_java.="</SCRIPT> \n";

	return ($txt_combocuenta, $txt_combochequera,  $txt_java);
}

sub ArmoScriptImporteRetencion{
	my $idx		= shift;
	
	my $txt_java = "";

	$Std::Config::debugging_digikol->ShowOnDebug('ArmoScriptImporteRetencion: ' . $idx .'<br>');
	
	##===== Inicializo Script

	$txt_java.="\n";
	$txt_java.="<SCRIPT TYPE=\"text/javascript\">\n";
	$txt_java.="<!--\n";
	$txt_java.="	function calculateImporteRetencion (){\n";
#	$txt_java.="	   alert ( \"Valor de x:\" + x ); \n";
	for(my $i=1; $i<=$idx; $i++) {
		$txt_java.="	   var tempImpRetencion_" . $i . "      =document.generarop3.retencion_" . $i . "; \n";
		$txt_java.="	   var tempImpRetencionOP_" . $i . "    =document.generarop3.retencion_mon_op_" . $i . "; \n";
		$txt_java.="	   var tempImpRetencionPESOS_" . $i . " =document.generarop3.retencion_" . $i . "; \n";
	} 
	
	$txt_java.="	   var tempImpRetencionTotalOP    " . "=document.generarop3.retencion_total_mon_op; \n";
	$txt_java.="	   var tempImpRetencionTotalPESOS " . "=document.generarop3.retencion_total_pesos; \n";

	
#	$txt_java.="	   alert ( \"Valor de tempImporteChequeCta_:\" + tempImporteChequeCta_" . $indice . ".value ); \n";
	$txt_java.="		var tempMonedaOP          = document.generarop3.h_moneda; \n";
	$txt_java.="		var tempCotizacion        = document.generarop3.h_cotizacion; \n";

	$txt_java.="		var tempTotalGeneralOP    = document.generarop3.total_general_op; \n";
	$txt_java.="		var tempTotalGeneralPESOS = document.generarop3.total_general_pesos; \n";
	$txt_java.="		var tempTotalAPagarOP     = document.generarop3.total_a_pagar_op; \n";
	$txt_java.="		var tempTotalAPagarPESOS  = document.generarop3.total_a_pagar_pesos; \n";
	
#	$txt_java.="	   alert ( \"Valor de b:\" + b ); \n";

	# Recalculo Montos retencion moneda OP
	$txt_java.="		if (tempMonedaOP.value == 1) \n";  # Moneda OP   1 = PESOS
	$txt_java.="			{  \n";
	for(my $i=1; $i<=$idx; $i++) {
		$txt_java.="				tempImpRetencionOP_" .$i . ".value      =parseFloat(tempImpRetencion_" .$i . ".value).toFixed(2); \n";
		$txt_java.="				tempImpRetencion_"   .$i . ".value      =parseFloat(tempImpRetencion_" .$i . ".value).toFixed(2); \n";
		$txt_java.="				tempImpRetencionPESOS_"   .$i . ".value =parseFloat(tempImpRetencion_" .$i . ".value).toFixed(2); \n";
	}
	$txt_java.="			} \n";
	$txt_java.="		else \n";
	$txt_java.="			{\n";
	for(my $i=1; $i<=$idx; $i++) {
		$txt_java.="				tempImpRetencionOP_" .$i . ".value=parseFloat(tempImpRetencion_" .$i . ".value / tempCotizacion.value).toFixed(2); \n";
		$txt_java.="				tempImpRetencion_"   .$i . ".value=parseFloat(tempImpRetencion_" .$i . ".value).toFixed(2); \n";
		$txt_java.="				tempImpRetencionPESOS_"   .$i . ".value=parseFloat(tempImpRetencion_" .$i . ".value).toFixed(2); \n";
	}
	$txt_java.="			}\n";

	# Monto Total Moneda OP
	$txt_java.="		tempImpRetencionTotalOP.value = parseFloat( parseFloat(tempImpRetencionOP_1.value) \n";
	for(my $i=2; $i<=$idx; $i++) {
		$txt_java.="									+ parseFloat(tempImpRetencionOP_" . $i . ".value) \n";
	}
	$txt_java.="									).toFixed(2); \n";

	# Monto Total Moneda PESOS
	$txt_java.="		tempImpRetencionTotalPESOS.value = parseFloat( parseFloat(tempImpRetencionPESOS_1.value) \n";
	for(my $i=2; $i<=$idx; $i++) {
		$txt_java.="									+ parseFloat(tempImpRetencionPESOS_" . $i . ".value) \n";
	}
	$txt_java.="									).toFixed(2); \n";

#	$txt_java.="	   alert ( \"Valor de tempTotalGeneralOP:\" + tempTotalGeneralOP.value ); \n";
#	$txt_java.="	   alert ( \"Valor de tempImpRetencionTotalOP:\" + tempImpRetencionTotalOP.value ); \n";
#	$txt_java.="	   alert ( \"Valor de tempTotalAPagarOP:\" + tempTotalAPagarOP.value ); \n";

	# Monto Total A Pagar OP
	$txt_java.="		tempTotalAPagarOP.value =  parseFloat(parseFloat(tempTotalGeneralOP.value)  \n"; 
	$txt_java.="                                            - parseFloat(tempImpRetencionTotalOP.value)).toFixed(2) \n"; 
	
	# Monto Total A Pagar OP
	$txt_java.="		tempTotalAPagarPESOS.value =  parseFloat(parseFloat(tempTotalGeneralPESOS.value)  \n"; 
	$txt_java.="                                            - parseFloat(tempImpRetencionTotalPESOS.value)).toFixed(2) \n"; 

	$txt_java.="        if ( tempTotalAPagarOP.value < 0 ) {\n"; 
	$txt_java.="            alert ( \"ERROR: La modificacion de las retenciones provoco que el importe de la OP sea menor a Cero\" );  \n"; 
	$txt_java.="        }  \n"; 

	$txt_java.="	}\n";
	$txt_java.="//-->\n";
	$txt_java.="</SCRIPT> \n";

	return ($txt_java);
}

# SE DEJO DE UTILIZAR
# sub ArmoScriptImporteMonCta {
	# my $indice				= shift;
	# my $campoCuenta			= shift;
	

	# my $txt_java="";

	# $Std::Config::debugging_digikol->ShowOnDebug('ArmoScriptImporteMonCta: ' . $indice .'<br>');
	
	# ##===== Inicializo Script

	# $txt_java.="<SCRIPT TYPE=\"text/javascript\">\n";
	# $txt_java.="<!--\n";
	# $txt_java.="	function calculateImporteMonCta_"  . $indice . "(x){\n";
# #	$txt_java.="	   alert ( \"Valor de x:\" + x ); \n";
	# $txt_java.="	   var tempCuenta_" . $indice . "             = document.generarop3."                 . $campoCuenta . " ;\n";
	# $txt_java.="	   var tempImporteCheque_" . $indice . "      = document.generarop3.importe_cheque_"  . $indice .  "; \n";
	# $txt_java.="	   var tempImporteChequeCta_" . $indice . "   = document.generarop3.importe_cheque_mon_cta_" . $indice .  "; \n";
	# $txt_java.="	   var tempImporteChequePesos_" . $indice . " = document.generarop3.importe_cheque_pesos_" . $indice .  "; \n";
	# $txt_java.="	   var tempTotalAPagarPESOS                   = document.generarop3.total_a_pagar_pesos; \n";
# #	$txt_java.="	   var diferencia                             = 0; \n";

	# for(my $i=0; $i<5; $i++) {
	   # $txt_java.="	   var tempSumChequePesos_" . $i . "      =document.generarop3.importe_cheque_pesos_" . $i . "; \n";
	# } 
	
	# #	$txt_java.="	   alert ( \"Valor de tempImporteChequeCta_:\" + tempImporteChequeCta_" . $indice . ".value ); \n";
	# $txt_java.="	   var tempMonedaOP=document.generarop3.h_moneda; \n";
	# $txt_java.="	   var tempCotizacion=document.generarop3.h_cotizacion; \n";
	# $txt_java.="	   a=tempCuenta_"             . $indice . ".value;\n";
	# $txt_java.="	   b=a.split('_'); \n";
# #	$txt_java.="	   alert ( \"Valor de b:\" + b ); \n";
	# $txt_java.="	   tempMonedaCta=b[1]; \n";
	# $txt_java.="	   if (tempMonedaCta == 0 ) {  \n"; # Moneda Cta    0 = PESOS
	# $txt_java.="			if (tempMonedaOP.value == 1) \n";  # Moneda OP   1 = PESOS
	# $txt_java.="				{ tempImporteChequeCta_"     . $indice . ".value=parseFloat( tempImporteCheque_" . $indice .".value).toFixed(2);  \n";
	# $txt_java.="				  tempImporteChequePesos_"   . $indice . ".value=parseFloat( tempImporteCheque_" . $indice .".value).toFixed(2);  \n";
	# $txt_java.="				} \n";
	# $txt_java.="			else \n";
	# $txt_java.="				{ tempImporteChequeCta_"     . $indice . ".value=parseFloat( tempImporteCheque_" . $indice .".value * tempCotizacion.value).toFixed(2); \n";
	# $txt_java.="				  tempImporteChequePesos_"   . $indice . ".value=parseFloat( tempImporteCheque_" . $indice .".value * tempCotizacion.value).toFixed(2);  \n";
	# $txt_java.="				} \n";
	# $txt_java.="		}else { \n"; # Moneda Cta    <>  PESOS
	# $txt_java.="			if (tempMonedaOP.value == 1) \n";  # Moneda OP   1 = PESOS
	# $txt_java.="				{ tempImporteChequeCta_"     . $indice . ".value=parseFloat( tempImporteCheque_" . $indice .".value / tempCotizacion.value).toFixed(2); \n";
	# $txt_java.="				  tempImporteChequePesos_"   . $indice . ".value=parseFloat( tempImporteCheque_" . $indice .".value).toFixed(2);  \n";
	# $txt_java.="				} \n";
	# $txt_java.="			else \n";
	# $txt_java.="				{ tempImporteChequeCta_"     . $indice . ".value=parseFloat( tempImporteCheque_" . $indice .".value).toFixed(2); \n";
	# $txt_java.="				  tempImporteChequePesos_"   . $indice . ".value=parseFloat( tempImporteCheque_" . $indice .".value * tempCotizacion.value).toFixed(2); \n";
	# $txt_java.="				} \n";
	# $txt_java.="		}	\n";	

# #  DESDE ACA MMQT 2013 AGO  25	
# #	$txt_java.="      if (tempMonedaCta == 0 ) {  \n"; # Moneda Cta    0 = PESOS
# #	$txt_java.="         if (tempMonedaOP.value != 1) { \n";  # Moneda OP   1 = PESOS
# #	$txt_java.="		    diferencia  = (tempTotalAPagarPESOS.value - \n";  # Moneda OP   1 = PESOS
# #	$txt_java.="		             parseFloat( parseFloat(tempSumChequePesos_0.value) \n";
# ##		$txt_java.="									+ parseFloat(tempSumChequePesos_" . $i . ".value) \n";
# #	}
# #	$txt_java.="									).toFixed(2)); \n";
# #	$txt_java.="	   alert ( \"Valor de diferencia:\" + diferencia ); \n";
# #	$txt_java.="	   alert ( \"Valor de tempPESOS:\" + tempTotalAPagarPESOS.value  ); \n";
# #	$txt_java.="	   alert ( \"Valor de tempPESOScheques:\" + parseFloat( parseFloat(tempSumChequePesos_0.value) \n";
# #	for(my $i=1; $i<5; $i++) {
# #		$txt_java.="									+ parseFloat(tempSumChequePesos_" . $i . ".value) \n";
# #	}
# #	$txt_java.="									).toFixed(2) ); \n";
# #	$txt_java.="         if (diferencia < 0.05 || diferencia > -0.05  ) { \n";  # Moneda OP   1 = PESOS
# #	$txt_java.="				 tempImporteChequeCta_"     . $indice . ".value=parseFloat( tempImporteChequeCta_"     . $indice . ".value - diferencia).toFixed(2); \n";
# #	$txt_java.="		    }	\n";	
# #	$txt_java.="         }	\n";	
# #  HASTA ACA MMQT 2013 AGO  25	
# #	$txt_java.="      }	\n";	
	
	# $txt_java.="	}\n";
	# $txt_java.="//-->\n";
	# $txt_java.="</SCRIPT> \n";

	# return ($txt_java);
# }

sub ArmoComboTiposRetencion{
	my $campo	     	= shift;
	my $tipo_selected	= shift;
	
	my $queryst="";

	$queryst.=" SELECT DISTINCT ret.TIPO_RETEN,  ";
	$queryst.="    CASE ret.TIPO_RETEN "; 
	$queryst.="       WHEN 'G' THEN  'Ganancias' ";
	$queryst.="       WHEN 'I' THEN  'I.V.A.' ";
	$queryst.="       WHEN 'B' THEN  'I. Brutos' ";
	$queryst.="       WHEN 'O' THEN  'Otras' ";
	$queryst.="    END  TIPO_RETEN_DESC , ";
	$queryst.="    ret.COD_RETEN ,  "; 
	$queryst.="    ret.DESCRIPCIO ,  "; 
	$queryst.="    ret.COD_ANEXO  ";
	$queryst.=" FROM isa_retenciones ret ";
	$queryst.=" WHERE TIPO_RETEN IN ( 'G', 'B') ";
	$queryst.=" ORDER BY ret.TIPO_RETEN, ret.COD_RETEN ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('LISTADO DE RETENCIONES ****: ' . $queryst . " **** "  . '<br>');
					
	my $query	= Std::Query->new($conexionbd->conexion());
	$query->querymultiple($queryst);
	my $arreglo	= $query->getfilas();		   
	my $cant	= $query->getcantfilas();
	
	if (!$tipo_selected)
		{$tipo_selected = ' ';}

	my $combo	= Std::ComboOpciones->new($campo,$tipo_selected);

    for (my $ite=0; $ite<$cant; $ite++) {
		$combo->addopcion($arreglo->[$ite]{'TIPO_RETEN'} . '_' . $arreglo->[$ite]{'COD_RETEN'} 
		                 ,        	$arreglo->[$ite]{'TIPO_RETEN_DESC'} 
						  . ' - ' . $arreglo->[$ite]{'COD_RETEN'} 
						  . ' - ' . $arreglo->[$ite]{'DESCRIPCIO'} 
						  . ' - ' . $arreglo->[$ite]{'COD_ANEXO'} 
						 );
	}

	$combo->addopcion(' ', ' ');

	return $combo;
}

sub listoFormaPago(){

	my $id_sucursal	= shift;
	my $cod_provee	= shift;
	
	my $listado_html = "";
	my $validaciones = "";
	
    $listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";

    # REGISTRO TITULO
    $listado_html .= "<tr>\n";		
	#==== Header de la Columna Tipo Comprobante
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_tipo_reten');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Forma de Pago');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml() . "\n";
	
	#==== Header de la Columna Chequera
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_chequera');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Chequera');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml() . "\n";

	#==== Header de la Columna Nro. Cheque
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_cheque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nro.Cheque');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml() . "\n";
	
	#==== Header de la Columna Importe
# 130908
#	my $tag = Std::HTMLObject->new();	
#	$tag->setproperty('tipo','celda');
#	$tag->setproperty('name','tit_Importe_cheque');
#	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
#	$tag->setproperty('content','Importe M/O');
#	my $atributos=undef;
#	$tag->setproperty('atributos',$atributos);
#	$listado_html.=$tag->gethtml() . "\n";	

	#==== Header de la Columna Importe Moneda Cuenta
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_Importe_cheque_mon_cta');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Importe Mon. Cta.');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml() . "\n";	
	
	
	#==== Header de la Columna A la orden de
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_orden_cheque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Orden de');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml() . "\n";	

		
    $listado_html .= "</tr>\n";
	
	my $op = Tango::OP->new($conexionbd->conexion());
	$Std::Config::debugging_digikol->ShowOnDebug('SUCURSAL OP FORMA DE PAGO : ' . $id_sucursal .'<br>');
	$op->setProperty('id_sucursal', $id_sucursal);
	my $arregloFormaPago;
	my $cantFormaPago= 0;
	
	## debo recorrer las facturas y calcular esto por cada una.
	
	($arregloFormaPago, $cantFormaPago) = $op->getFormaDePago();
	my $v_GlobalJavaScript 	= "";	
	
	my $proveedoraux	= Ope::Prestador->new($conexionbd->conexion());
	$proveedoraux->getDatosFromCod($id_sucursal, $cod_provee);
	my $rec_provee_tango	= $proveedoraux->getDatosPrestadorTango();
	
	$Std::Config::debugging_digikol->ShowOnDebug('Orden : ' . $rec_provee_tango->{'orden'} .'<br>');
	for (my $iret = 0; $iret < 5; $iret++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('COD CTA : ' . $arregloFormaPago->[$iret]{'COD_CTA'} . " --- " 
													. 'DESCRIPCION:' . $arregloFormaPago->[$iret]{'DESCRIPCIO'} .'<br>');
													
		

		# REGISTRO DETALLE
		$listado_html .= "<tr>\n";
								   
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name', 'banco_'. $iret);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);

		#==== Campo de Tipo Retencion
		my $v_comboBanco  		= "";
		my $v_comboChequera  	= "";
		my $v_txtJavaScript 	= "";
		$Std::Config::debugging_digikol->ShowOnDebug('indice : ' . $iret .'<br>');
		($v_comboBanco, $v_comboChequera, $v_txtJavaScript) = &ArmoComboFormasDePago( ""
		                                        , ""
												, $iret
												, 'banco_'. $iret
												, 'chequera_'. $iret
												, $rec_provee_tango->{'orden'}
												, $arregloFormaPago
												, $cantFormaPago
												, 'nro_cheque_'. $iret
												, $op
												);
												
		$tag->setproperty('content', $v_comboBanco );
		#$tag->setproperty('content', " ");
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#$v_GlobalJavaScript 	.= $v_txtJavaScript;
		
		##$Std::Config::debugging_digikol->ShowOnDebug('JAVA TXT: ' . $v_GlobalJavaScript .'<br>');
				
		#==== Detalle Cargar importe factura al renglon
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','chequera_' . $iret);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		#$tag->setproperty('value','');
		$tag->setproperty('content', $v_comboChequera);
		my $atributos=undef;
		$atributos->{'size'}='13';
		$atributos->{'maxlength'}='13';
		$tag->setproperty('atributos',$atributos);
		$tag->setproperty('validacion','decimal');
		$tag->setproperty('nulos','N');
		$validaciones.= $tag->getvalidacionsubmit();
		$listado_html.=$tag->gethtml() . " " . $v_txtJavaScript;
		
		
		#==== Detalle Cargar Nro Cheque
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','text');
		$tag->setproperty('name','nro_cheque_' . $iret);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('value','');
		my $atributos=undef;
		$atributos->{'size'}='13';
		$atributos->{'maxlength'}='13';
		$atributos->{'readonly'} = 'readonly';
		$tag->setproperty('atributos',$atributos);
		$tag->setproperty('validacion','decimal');
		$tag->setproperty('nulos','N');
		$validaciones.= $tag->getvalidacionsubmit();
		$listado_html .= "<td>\n" ; 
        $listado_html.=$tag->gethtml();
		$listado_html .= "</td>\n" ; 
		
		
#130908 		
#		$v_txtJavaScript = ""; 
#		($v_txtJavaScript) = &ArmoScriptImporteMonCta( $iret
#		                                              ,'banco_'. $iret);
#		
#		#==== Detalle Cargar importe factura al renglon
#		my $tag = Std::HTMLObject->new();
#		$tag->setproperty('tipo','text');
#		$tag->setproperty('name','importe_cheque_' . $iret);
#		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
#		$tag->setproperty('value','');
#		my $atributos=undef;
#		$atributos->{'size'}='13';
#		$atributos->{'maxlength'}='13';
#		$atributos->{'onChange'}="calculateImporteMonCta_" . $iret . "(this.value);";
#		$atributos->{'readonly'}='readonly';
#		$tag->setproperty('atributos',$atributos);
#		#$tag->setproperty('validacion','decimal');
#		$tag->setproperty('nulos','N');
#		$validaciones.= $tag->getvalidacionsubmit();
#		$listado_html .= "<td>\n" ; 
 #       $listado_html.=$tag->gethtml() . "\n";		
#	$listado_html .= "</td>\n" 
#     #                   . $v_txtJavaScript
#						. "\n"; 

		#==== Detalle Cargar importe Moneda Cuenta
		my $itag = Std::HTMLObject->new();	
		$itag->setproperty('tipo','text');
		$itag->setproperty('name','importe_cheque_mon_cta_' . $iret );
		$itag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$itag->setproperty('content', ' ');
		my $atributos=undef;
		$itag->setproperty('atributos',$atributos);
		#$listado_html.=$tag->gethtml();
		
		#==== Detalle Cargar importe Moneda Cuenta
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','imon_cta_' . $iret );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $itag->gethtml());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		
		#==== Detalle Cargar orden del cheque
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','text');
		$tag->setproperty('name','orden_cheque_' . $iret);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('value','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$tag->setproperty('nulos','N');
		$validaciones.= $tag->getvalidacionsubmit();
		$listado_html .= "<td>\n" ; 
        $listado_html.=$tag->gethtml();
		$listado_html .= "</td>\n" ; 
		
		#==== Detalle Cargar orden del cheque
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','n_internoCheque_' . $iret);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('value','');
		$listado_html .= "   " . $tag->gethtml() . "\n" ;
		                                        
		# #==== Detalle Cargar orden del cheque
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','hidden');
		# $tag->setproperty('name','importe_cheque_pesos_' . $iret);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		# $tag->setproperty('value','');
		# $listado_html .= "   " . $tag->gethtml() . "\n" ;
		                                        

		#==== FIN DEL RENGLON
		$listado_html .= "</tr>\n";
		
		
	} # termina for de retenciones

    $listado_html .= "</table>\n";
    $listado_html .= $v_GlobalJavaScript;
	
	return $listado_html;
}	

 
sub CalculoRetenciones(){
	my $total_imponible_ib 	= shift;
	my $total_imponible    	= shift;
	my $pay_date           	= shift;
	my $desc_comercial		= shift;
	
	my $tipo 		= "";
	my $codigo_ret 	= "";
	my $listado_html = "";
	
	
	$listado_html .= "\n";
	$listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";

    # REGISTRO TITULO
    $listado_html .= "   " . "<tr>\n";		
	#==== Header de la Columna Tipo Comprobante
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_tipo_reten');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Retención');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml() . "\n"; 
	
	#==== Header de la Columna Importe Moneda OP
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_ret_importe_op');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe M/O');
	my $atributos=undef;
	$atributos->{'width'} = '120';
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml() . "\n"; 

	#==== Header de la Columna Tipo Comprobante
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_ret_importe_pesos');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe Pesificado');
	my $atributos=undef;
	$atributos->{'width'} = '120';
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml() . "\n"; 
	
	$listado_html.= "   " . "</tr>" . "\n"; 	
	
	my $op = Tango::OP->new($conexionbd->conexion());
	$op->setProperty('COD_PROVEE', $forminput->getfield('h_cod_provee'));

	my $total_retenciones         = 0.0;
	my $total_retenciones_mon_op  = 0.0;
	my $retencion                 = 0.0;
	my $retencion_mon_op          = 0.0; 
	my $diferencia                = 0.0;
	my $imp_porc                  = 0.0;
	my $cant_retenciones          = 0;

	for ( my $i=0; $i < 3; $i++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('TOTAL IMPONIBLE : ' . $total_imponible . '<br>');
		($tipo,$codigo_ret) = split('_', $forminput->getfield('tipo_reten_' . $i));
		if ( $tipo eq 'G' || $tipo eq 'B' || $tipo eq 'I' || $tipo eq 'O')
		{
			#hay retención
			$listado_html.= "   " . "<tr>" . "\n";

			
			$Std::Config::debugging_digikol->ShowOnDebug('COD RETEN en calculo retenciones : ' . $codigo_ret . '<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('TIPO  en calculo retenciones: '      . $tipo . '<br>');
			
			(my $arregloretenciones, my $cantretenciones) = $op->getRetencion($tipo, $codigo_ret);

			$Std::Config::debugging_digikol->ShowOnDebug('Monto NO_IMPONIB: ' 
					                    . $arregloretenciones->[0]{'NO_IMPONIB'} . '<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('Monto PORCE_RET: ' 
					                    . $arregloretenciones->[0]{'PORCE_RET'} . '<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('Monto MINIMO: ' 
					                    . $arregloretenciones->[0]{'MINIMO'} . '<br>');
			
			my  $impRetenAcum = 0;
			my  $impPagoAcum  = 0;
			my 	$retAcumRec   = ""; 
			if ($tipo eq 'G') {
				($retAcumRec) = $op->getRetencionAcumulada(  $tipo
															  , $codigo_ret	
				                                              , $op->getProperty('COD_PROVEE')
															  , $pay_date);
				if ( $retAcumRec->{'IMP_PAGO'}) {
					$impPagoAcum  = $retAcumRec->{'IMP_PAGO'};
				}
				if ( $retAcumRec->{'IMP_RETEN'}) {
					$impRetenAcum  = $retAcumRec->{'IMP_RETEN'};
				}

				$Std::Config::debugging_digikol->ShowOnDebug('Cantidad de retenciones: ' . $cantretenciones . '<br>');
		        # Ganancias
				if ( $cantretenciones > 1 )
				{
					#retenciones con distintos porcentajes según rango. Ver después.
				}else{
					$Std::Config::debugging_digikol->ShowOnDebug('/*****CALCULO RET GANANCIA*******/<br>');
					$Std::Config::debugging_digikol->ShowOnDebug('impPagoAcum: ' . $impPagoAcum . '<br>');
					$Std::Config::debugging_digikol->ShowOnDebug('total_imponible: ' . $total_imponible . '<br>');
				    # sumo el monto pagado anterior
                    $total_imponible = $total_imponible + $impPagoAcum; 

					
					$Std::Config::debugging_digikol->ShowOnDebug('Minimo no imponible: ' . $arregloretenciones->[0]{'NO_IMPONIB'} . '<br>');
				    if ( $total_imponible > $arregloretenciones->[0]{'NO_IMPONIB'})
					{
						$Std::Config::debugging_digikol->ShowOnDebug('Nuevo total_imponible: ' . $total_imponible . '<br>');
						# Resto el monto no imponible
						$diferencia = $total_imponible - $arregloretenciones->[0]{'NO_IMPONIB'};

						$Std::Config::debugging_digikol->ShowOnDebug('Importe diferencia en el que se aplica % ' . $diferencia . '<br>');

						# Resto el monto no imponible
						$imp_porc = $diferencia * $arregloretenciones->[0]{'PORCE_RET'} / 100;

						$Std::Config::debugging_digikol->ShowOnDebug('IMP PORC: ' . $imp_porc . '<br>');	
						
						$imp_porc = $imp_porc -  $impRetenAcum; ; 
						if ( $imp_porc > $arregloretenciones->[0]{'MINIMO'} ) {
								# Finalmente retengo.
								$retencion = $imp_porc ;
								$Std::Config::debugging_digikol->ShowOnDebug('RETENCION: ' . $retencion . '<br>');
						}
						else{
							$retencion = 0;
						}	
					}else{
						$retencion = 0;
					}
					
				}		
			} elsif ( $tipo eq 'B') {
					# Ingresos Brutos
					$Std::Config::debugging_digikol->ShowOnDebug('IMP PORC INGRESOS BRUTOS: ' . $imp_porc . '<br>');	
					if ( $total_imponible_ib >= $arregloretenciones->[0]{'MINIMO'} ) {
							$imp_porc = $total_imponible_ib * $arregloretenciones->[0]{'PORCE_RET'} / 100;
							# Finalmente retengo.
							$retencion = $imp_porc ;
							$Std::Config::debugging_digikol->ShowOnDebug('RETENCION: ' . $retencion . '<br>');
						
					} else {
							$retencion        = 0;
					}	
					
			}
			$Std::Config::debugging_digikol->ShowOnDebug('IMP RETENCION ANTES: ' . $retencion . '<br>');	
			$retencion = sprintf("%.2f", $retencion) ; 
			$Std::Config::debugging_digikol->ShowOnDebug('IMP RETENCION DESPUES: ' . $retencion . '<br>');	
			
			#==== Campo hidden retencion Moneda OP
			if ( $forminput->getfield('moneda') ne '1' ) { # dolares
			   $retencion_mon_op = sprintf("%.2f", $retencion / $forminput->getfield('cotizacion')); 
			} else { 
			   $retencion_mon_op = $retencion; 
			}
			$Std::Config::debugging_digikol->ShowOnDebug('IMP PORC MON OP: ' . $retencion_mon_op . '<br>');	
			
			$cant_retenciones ++;

			#==== Campo hidden tipo de retencion.,
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','h_tipo_reten' . $cant_retenciones);
			$tag->setproperty('value', $tipo);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html .=  "      " . $tag->gethtml() . "\n" ;	

			#==== Campo hidden cod de retencion
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','h_cod_reten' . $cant_retenciones);
			$tag->setproperty('value', $codigo_ret);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html .=  "      " . $tag->gethtml() . "\n" ;										 

			#==== Campo hidden CUE_FONDOS
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','h_cue_fondos' . $cant_retenciones);
			$tag->setproperty('value', $arregloretenciones->[0]{'CUE_FONDOS'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html .= "      " . $tag->gethtml() . "\n" ;	

			#==== Campo hidden retencion
# SE PERMITE MODIFICAR EL MONTO DE RETENCION
#			my $tag = Std::HTMLObject->new();	
#			$tag->setproperty('tipo','hidden');
#			$tag->setproperty('name','h_retencion' . $cant_retenciones);
#			my $atributos=undef;
#			$tag->setproperty('value', $retencion);
#			$tag->setproperty('atributos',$atributos);
#			$listado_html .= "   " . $tag->gethtml() . "\n";		


			#==== Campo hidden retencion en moneda OP
#			my $tag = Std::HTMLObject->new();	
#			$tag->setproperty('tipo','hidden');
#			$tag->setproperty('name','h_retencion_mon_op' . $cant_retenciones);
#			$tag->setproperty('value', $retencion_mon_op);
#			my $atributos=undef;
#			$tag->setproperty('atributos',$atributos);
#			$listado_html .= "   " . $tag->gethtml() . "\n" ;		
# FIN SE PERMITE MODIFICAR EL MONTO DE RETENCION
							 							 
			#==== Detalle de la columna retenciones
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','descripcio_' . $cant_retenciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content', $arregloretenciones->[0]{'DESCRIPCIO'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.= "      " . $tag->gethtml() . "\n";
			
			#==== Detalle de la columna retenciones moneda OP
			my $content="";
			my $numero = Std::Numero->new($retencion_mon_op);
			$content=$numero->FormatoNumero('NUMERO', 2);

			my $ftag = Std::HTMLObject->new();	
			$ftag->setproperty('tipo','text');
			$ftag->setproperty('name','retencion_mon_op_' . $cant_retenciones);
			$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$ftag->setproperty('value', $content);
			my $atributos=undef;
		    $atributos->{'readonly'}='readonly';
			$ftag->setproperty('atributos',$atributos);

			#==== Celda de la  columna retenciones moneda OP
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_retencion_mon_op_' . $cant_retenciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content', $ftag->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);			
			$listado_html.= "      " . $tag->gethtml() . "\n";

			#==== Detalle de la columna retenciones PESOS
			my $content="";
			my $numero = Std::Numero->new($retencion);
			$content=$numero->FormatoNumero('NUMERO', 2);
			
			my $ftag = Std::HTMLObject->new();	
			$ftag->setproperty('tipo','text');
			$ftag->setproperty('name','retencion_' . $cant_retenciones);
			$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$ftag->setproperty('value', $content);
			my $atributos=undef;
		    $atributos->{'onChange'}="calculateImporteRetencion();";
			$atributos->{'readonly'}='readonly';
			$ftag->setproperty('atributos',$atributos);
			
			#==== Celda de la  columna retenciones en pesos
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_retencion_' . $cant_retenciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content', $ftag->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);		
			$listado_html.= "      " . $tag->gethtml() . "\n";
					
			$total_retenciones 			= $total_retenciones        + $retencion;
			$total_retenciones_mon_op	= $total_retenciones_mon_op + $retencion_mon_op;
			
		} # if <> de vacio.
		$listado_html.= "   " . "</tr>" . "\n"; 
	} # iteración por tipos de retencion.
	### Me fijo si hay un desc. comercial y lo agrego como línea de retención.
	if ( $desc_comercial ) 
	{
		$listado_html.= "   " . "<tr>" . "\n" ; 
		my $dc_mon_op = 0.00;
		## Si hay descuento. Debe cargarse en DOLARES.
		my $dc 		= sprintf("%.2f", $desc_comercial) ; 
		my $dc_pesos= sprintf("%.2f", $desc_comercial *  $forminput->getfield('cotizacion')) ; 
		$Std::Config::debugging_digikol->ShowOnDebug('DESC. COMERCIAL: ' . $dc . '<br>');	
			
			#==== Campo hidden retencion Moneda OP
			if ( $forminput->getfield('moneda') ne '0' ) { # Pesos
			   $dc_mon_op = sprintf("%.2f", $dc * $forminput->getfield('cotizacion')); 
			} else { 
			   $dc_mon_op = $dc; 
			}
			$Std::Config::debugging_digikol->ShowOnDebug('DESC. COMERCIAL MON OP: ' . $dc_mon_op . '<br>');	
			
			$cant_retenciones ++;

			#==== Campo hidden tipo de retencion.,
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','h_tipo_reten' . $cant_retenciones);
			$tag->setproperty('value', $Pag::Config::tipo_reten_dc);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html .=  "      " . $tag->gethtml() . "\n" ;	

			#==== Campo hidden cod de retencion
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','h_cod_reten' . $cant_retenciones);
			$tag->setproperty('value', $Pag::Config::cod_reten_dc);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html .=  "      " . $tag->gethtml() . "\n" ;										 

			#==== Campo hidden CUE_FONDOS
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','h_cue_fondos' . $cant_retenciones);
			$tag->setproperty('value', $Pag::Config::cuenta_dc);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html .= "      " . $tag->gethtml() . "\n" ;	

							 							 
			#==== Detalle de la columna retenciones
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','descripcio_' . $cant_retenciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content', 'DC');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.= "      " . $tag->gethtml() . "\n";
			
			#==== Detalle de la columna retenciones moneda OP
			my $content="";
			my $numero = Std::Numero->new($dc_mon_op);
			$content=$numero->FormatoNumero('NUMERO', 2);

			my $ftag = Std::HTMLObject->new();	
			$ftag->setproperty('tipo','text');
			$ftag->setproperty('name','retencion_mon_op_' . $cant_retenciones);
			$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$ftag->setproperty('value', $content);
			my $atributos=undef;
		    $atributos->{'readonly'}='readonly';
			$ftag->setproperty('atributos',$atributos);

			#==== Celda de la  columna retenciones moneda OP
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_retencion_mon_op_' . $cant_retenciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content', $ftag->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);			
			$listado_html.= "      " . $tag->gethtml() . "\n";

			#==== Detalle de la columna retenciones PESOS
			my $content="";
			my $numero = Std::Numero->new($dc_pesos);
			$content=$numero->FormatoNumero('NUMERO', 2);
			
			my $ftag = Std::HTMLObject->new();	
			$ftag->setproperty('tipo','text');
			$ftag->setproperty('name','retencion_' . $cant_retenciones);
			$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$ftag->setproperty('value', $content);
			my $atributos=undef;
		    $atributos->{'onChange'}="calculateImporteRetencion();";
			$atributos->{'readonly'}='readonly';
			$ftag->setproperty('atributos',$atributos);
			
			#==== Celda de la  columna retenciones en pesos
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_retencion_' . $cant_retenciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content', $ftag->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);		
			$listado_html.= "      " . $tag->gethtml() . "\n";
					
			$total_retenciones 			= $total_retenciones        + $dc_pesos;
			$total_retenciones_mon_op	= $total_retenciones_mon_op + $dc_mon_op;
			
			$listado_html.= "   " . "</tr>" . "\n"; 
		
		
	} 	
	$listado_html.= "   " . "<tr>" . "\n" ; 
	#==== Detalle de la columna retenciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_total' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content', 'TOTAL RETENCIONES');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml();
	
	#==== Campo hidden cantidad de retenciones del pago.
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_cant_retenciones');
	$tag->setproperty('value', $cant_retenciones);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html .= "      " . $tag->gethtml() . "\n" ;	

    # ===================================================================
	# DETALLE TOTAL columna retenciones moneda OP
    # ===================================================================
	my $content="";
	my $numero = Std::Numero->new($total_retenciones_mon_op);
	$content=$numero->FormatoNumero('NUMERO', 2);

	my $ftag = Std::HTMLObject->new();	
	$ftag->setproperty('tipo','text');
	$ftag->setproperty('name','retencion_total_mon_op' );
	$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$ftag->setproperty('value', $content);
	my $atributos=undef;
	$atributos->{'width'} = '120';
	$atributos->{'readonly'} = 'readonly';
	$ftag->setproperty('atributos',$atributos);

	#==== Celda de la columna retenciones moneda op
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','celda_retencion_total_mon_op' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $ftag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);			
	$listado_html.= "      " . $tag->gethtml() . "\n" ;

    # ===================================================================
	# DETALLE TOTAL columna retenciones PESOS
    # ===================================================================
	my $content="";
	my $numero = Std::Numero->new($total_retenciones);
	$content=$numero->FormatoNumero('NUMERO', 2);

	my $ftag = Std::HTMLObject->new();	
	$ftag->setproperty('tipo','text');
	$ftag->setproperty('name','retencion_total_pesos' );
	$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$ftag->setproperty('value', $content);
	my $atributos=undef;
	$atributos->{'width'}    = '120';
	$atributos->{'readonly'} = 'readonly';
	$ftag->setproperty('atributos',$atributos);

	#==== Celda de la columna retenciones moneda op
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','celda_retencion_total_pesos' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $ftag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);			
	$listado_html.= "      " . $tag->gethtml() . "\n" ;
	
	$listado_html.= "   " . "</tr>" . "\n" ;
	
	$listado_html .= "</table>\n";
	
	my $v_txtJavaScript =""; 
	$v_txtJavaScript = &ArmoScriptImporteRetencion ( $cant_retenciones ); 

	
	return ($v_txtJavaScript . $listado_html, $total_retenciones, $total_retenciones_mon_op);
}

sub validoDatosFondosOP () {

	my $id_sucursal		= shift;
	
	
	my $txt_errores   = ""; 
	my $nro_cheque    = ""; 
	my $cod_cuenta    = ""; 
	my $banco_cta_mon = ""; 
	my $chequera      = ""; 
	my $proxnro       = ""; 
	my $importech     = ""; 
	my $fechaCheq     = ""; 
	my $txtconsulta   = "";
	my $queryrec      = Std::Query->new( $conexionbd->conexion() );
	my $sucursal_aux = Ope::Sucursal->new( $conexionbd->conexion(), $id_sucursal);

	
    for ( my $i=0; $i < 5; $i++)
	{
		$nro_cheque =  ""; 
		$cod_cuenta =  ""; 
		$chequera   =  ""; 
		
		($cod_cuenta,$banco_cta_mon) = split('_', $forminput->getfield('banco_' . $i) );	
		($chequera, $proxnro, $importech, $fechaCheq) = split('_', $forminput->getfield('chequera_' . $i)); 
		$nro_cheque    = $forminput->getfield('nro_cheque_'. $i);

		if ( $nro_cheque ne ""  and ($cod_cuenta eq "" 
	                             or $chequera   eq "" 
								 or $cod_cuenta eq "0" 
								 or $chequera   eq "0") ) {
			$txt_errores  = 'El Numero de Cuenta o La chequera no puede estar vacios '
							. ' si se selecciono un numero de cheque. '
							. 'Vuelva a seleccionar los datos.<br>';
		}
		my $cuenta_rec   = "";
		
		if ( $cod_cuenta ne "" and $cod_cuenta ne "0") {
			$txtconsulta =" SELECT  itc.tipo tipo_cuenta,   itc.descripcio desc_cuenta" ;
			$txtconsulta.="       , itc.id_banco, ibt.desc_banco" ;
			$txtconsulta.="       , itc.moneda_ex  moneda" ;
			$txtconsulta.=" FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablates_cuentas . " itc ";
			$txtconsulta.="   LEFT JOIN " . 
									$sucursal_aux->getProperty('dblink') . $Tango::Config::tablates_bancos . 
									"  ibt on itc.ID_BANCO = ibt.ID_BANCO";
			$txtconsulta.=" WHERE itc.COD_CTA = '" . $cod_cuenta . "' ";
			
			$Std::Config::debugging_digikol->ShowOnDebug('getTipoCuenta : ' . $txtconsulta . " --- "  . '<br>');
			$cuenta_rec       = $queryrec->queryrecord($txtconsulta);
		}
		
		if ($cuenta_rec ne "" and $cuenta_rec->{'tipo_cuenta'} eq 'B' ) 
		{
			# ----------------------------------------------------------------
			# Solo valido el la chequera si los datos son validos
			# ----------------------------------------------------------------
			if ($nro_cheque ne ""  and $chequera ne "" and $chequera ne "0" ) 
			{


				$Std::Config::debugging_digikol->ShowOnDebug('Sigo....validoDatosFondosOP <br>' 
							. '    ---> Cuenta: '     . $cod_cuenta . '<br>'
							. '    ---> Chequera: '   . $chequera   . '<br>'
							. '    ---> Nro Cheque: ' . $nro_cheque . '<br>'
							);
		  
				#=======================================
				# Valido Numero de Cheque Disponible
				#=======================================

				# SBA13
				$txtconsulta   = " SELECT  PROXIMO_NR "; 
				$txtconsulta  .= " FROM    " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablates_chequeras . "  "; 
				$txtconsulta  .= " WHERE COD_CUENTA = '" . $cod_cuenta . "' ";
				$txtconsulta  .= " AND   N_CHEQUERA = '" . $chequera   . "' ";

				my $tes_rec  = $queryrec->queryrecord($txtconsulta);

				$Std::Config::debugging_digikol->ShowOnDebug('Sigo....Valido datos <br>' 
							. '    ---> PROXIMO_NR: ' . $tes_rec->{'PROXIMO_NR'} 
							);
							
				if ( $tes_rec->{'PROXIMO_NR'}  !=  $nro_cheque) {
				  $txt_errores .= 'El numero '
							. $nro_cheque
							. ' no es el último numero utilizado para la chequera'
							. ' Refresque la página y seleccione la cuenta nuevamente.';
				}
			  
				#=======================================
				# Valido que el nro. no esté siendo usado por TANGO ( SBA90)
				#=======================================
				$txtconsulta   = " SELECT  1 as existe "; 
				$txtconsulta  .= " FROM     " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablates_loqueos  . " "; 
				$txtconsulta  .= " WHERE R15_N_CHEQ = '" . $nro_cheque . "' ";
				$txtconsulta  .= " AND   R15_N_CHRA = '" . $chequera   . "' ";
			  
				$Std::Config::debugging_digikol->ShowOnDebug('Sigo..ValidoDatosCheque. Loqueo : ' . $txtconsulta . ' <br>');
				my $lock_rec  = $queryrec->queryrecord($txtconsulta);

				$Std::Config::debugging_digikol->ShowOnDebug('Sigo....Valido datos <br>' 
							. '    ---> Está loqueado: ' . $lock_rec->{'existe'} );
							
				if ( $lock_rec->{'existe'} ) {
					 $txt_errores .= 'El cheque ' . $chequera . '-' . $nro_cheque . ' está siendo usado. <br>';
					 $txt_errores .= 'Espere y vuelva a seleccionar los datos.<br>';
				}
			}
		} elsif ($cuenta_rec ne "" and $cuenta_rec->{'tipo_cuenta'} eq 'O' ) 
		{
			if ($nro_cheque ne ""  and  ($chequera ne "" or $chequera ne "0")) 
			{
				$txt_errores .= 'La cuenta seleccionada no admite datos de chequera ni de numero de cheque.<br>';
			}		
		}

	}
	return ( $txt_errores); 
}

sub validoImporteOP () { 
		
	my $x_registro = -1;
    	
    my $comps_paraop    = "";
    my $txt_errores     = "";
	
	#my $importe_op    	= 0.00;
	my $importe_mon_cta = 0.00;
	my $moneda_cta 		= "";
	# ================================================================
	# SUMO importe de los medios de pago
	# ================================================================
    for ( my $i=0; $i < 5; $i++)
	{
	
		#$Std::Config::debugging_digikol->ShowOnDebug(' Importe cheque : ' . $forminput->getfield('importe_cheque_'. $i) 
		#											    					. '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug(' importe_cheque_mon_cta : ' . 
													$forminput->getfield('importe_cheque_mon_cta_'. $i) 
													    					. '<br>');
		#$importe_op    = $importe_op    + $forminput->getfield('importe_cheque_'. $i);
#			$importe_pesos = $importe_pesos + $forminput->getfield('importe_cheque_pesos_'. $i);		
		$importe_mon_cta = $importe_mon_cta + $forminput->getfield('importe_cheque_mon_cta_'. $i);
		my ($banco_cta,$banco_cta_mon) = split('_', $forminput->getfield('banco_' . $i) );
		
		if ( $moneda_cta eq "" ) {
			$moneda_cta = $banco_cta_mon;
		}
		$Std::Config::debugging_digikol->ShowOnDebug(' banco_cta_mon : ' . $banco_cta_mon 
													   .' moneda_cta : ' . $moneda_cta 
														. '<br>');

		if ($banco_cta_mon && $moneda_cta ne $banco_cta_mon) {
				$txt_errores .="<br> Las cuentas seleccionadas son de distinta moneda  <br>";
				$Std::Config::debugging_digikol->ShowOnDebug(' banco_cta_mon : ERROR <br>');
		}
		
	}	

    #my $nro_importe_op = Std::Numero->new($importe_op);
	#my $importe_op_fmt = $nro_importe_op->FormatoNumero('DECIMAL', 2);
    my $nro_importe_mon_cta = Std::Numero->new($importe_mon_cta);
	my $importe_mon_cta_fmt = $nro_importe_mon_cta->FormatoNumero('DECIMAL', 2);

	
	$Std::Config::debugging_digikol->ShowOnDebug(' Moneda_cta : ' . $moneda_cta . '<br>');
	#$Std::Config::debugging_digikol->ShowOnDebug(' Importe calculado : ' . $importe_op . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' Importe Pesos calculado : ' . $importe_mon_cta . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' Importe a pagar H: ' . $forminput->getfield('h_total_a_pagar') . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' Importe a pagar Pesos H: ' . $forminput->getfield('h_total_a_pagar_pesos') . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' Importe a pagar : ' . $forminput->getfield('total_a_pagar_op') . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' Importe a pagar Pesos: ' . $forminput->getfield('total_a_pagar_pesos') . '<br>');
	
# SOLO UTILIZO EL Importe en moneda de la cuenta
#	if (  $forminput->getfield('total_a_pagar_op') ne $importe_op_fmt)
#	{
#			$txt_errores .="<br> El importe de las cuentas " . $importe_op_fmt 
#			             . " no es igual al total a pagar "  .  $forminput->getfield('total_a_pagar_op') . " <br>";
#	}

	# ==============================================================================
	# En principio se deja que pase esta diferencia, ya que se resuelve con el cbte de dif. cambio
	# ==============================================================================
#MMQT 27-AGO-2013

	if ( $moneda_cta eq "1" ) { # USD
		if (   $forminput->getfield('total_a_pagar_op') - $importe_mon_cta_fmt ne 0)
		{
				$txt_errores .="<br> El importe de las cuentas en Dolares " . $importe_mon_cta_fmt 
							 . " no es igual al total a pagar "  .  $forminput->getfield('total_a_pagar_op') . " <br>";
		}
	} else {
		if (   $forminput->getfield('total_a_pagar_pesos') - $importe_mon_cta_fmt ne 0)
		{
				$txt_errores .="<br> El importe de las cuentas en Pesos " . $importe_mon_cta_fmt 
							 . " no es igual al total a pagar "  .  $forminput->getfield('total_a_pagar_pesos') . " <br>";
		}
	}
	# ==============================================================================
	# Valido que la diferencia entre el total de cbtes en pesos y el total de USD pro Cotizacion
	# ==============================================================================
    my $dm_importe = Std::Numero->new($forminput->getfield('dm_total_a_pagar_pesos'));
	my $dm_importe_fmt = $dm_importe->FormatoNumero('DECIMAL', 2);

	if (  $dm_importe_fmt < -0.07 || $dm_importe_fmt > 0.07  )
	{
			$txt_errores .="<br> El importe de las diferencias menores  " . $dm_importe_fmt
			             . "  supera en valor absoluto 0.05 " . " <br>";
	}

			
	if (  $forminput->getfield('total_a_pagar_op') < 0.0)
	{
			$txt_errores .="<br> El importe total de la OP no puede ser menor a cero <br>";
	}

	#return ( $txt_errores, $importe_op_fmt);
	return ( $txt_errores);

}

sub validoRetencionesOP () { 
		
    my $txt_errores     = "";
	
	# ================================================================
	# Valido se ingreso el banco
	# ================================================================
    for ( my $i=0; $i < 3 && ! $txt_errores ; $i++) {
		my ($tipo_reten,$cod_reten) = split( '_', $forminput->getfield('tipo_reten_'. $i));
		$Std::Config::debugging_digikol->ShowOnDebug('tipo_reten : (' . $tipo_reten . ")<br>");
		# si no es un registro vacio
#		if ($tipo_reten eq 'B' || $tipo_reten eq 'G' || $tipo_reten eq 'I' || $tipo_reten eq 'O' ) { 
		if ($tipo_reten ne ' ') { 
		# recorro nuevamente las retenciones seleccionadas 
			# e valido que no haya otra igual 
			for ( my $j=0; $j < 3; $j++) {
				my ($tipo_reten2,$cod_reten2) = split( '_', $forminput->getfield('tipo_reten_'. $j));
				$Std::Config::debugging_digikol->ShowOnDebug('-      tipo_reten2 : (' . $tipo_reten2 . ")<br>");
				# solo valido para aquellos registros que son diferentes al que esto recorriendo en el primer for.
				if ($i ne $j) {
					if ( $tipo_reten2 ne ' ' &&
						 $tipo_reten eq $tipo_reten2 ) {
						$txt_errores .= "<br>No se pueden repetir los tipos de retenciones.<br>";
					}
				}
			}
		}
	}

	return  $txt_errores;
}

sub validoDatosOP () { 
		
	my $id_sucursal	= shift;
	
	my $x_registro = -1;
    	
    my $txt_errores     = "";
    my $hay_cuenta       = "N";
	my $cod_cuenta		= "";
	my $banco_cta_mon	= "";
	my $txtconsulta		= "";
	
	my $queryrec      = Std::Query->new( $conexionbd->conexion() );
	
	my $sucursal_aux	= Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal);
	
	$Std::Config::debugging_digikol->ShowOnDebug('En validoDatosOP ' );
	# ================================================================
	# Valido se ingreso el banco
	# ================================================================
    for ( my $i=0; $i < 5; $i++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('chequera_ : ' . $forminput->getfield('chequera_'. $i));
		$Std::Config::debugging_digikol->ShowOnDebug('chequera_sinjs : ' . $forminput->getfield('chequera_'));
		$Std::Config::debugging_digikol->ShowOnDebug('banco_ : '    . $forminput->getfield('banco_'. $i));
		if ( $forminput->getfield('banco_'. $i) ne '0' ) 
		{
		  
			$hay_cuenta = "Y";
			($cod_cuenta,$banco_cta_mon) = split('_', $forminput->getfield('banco_' . $i) );
		  
			$txtconsulta =" SELECT  itc.tipo tipo_cuenta,   itc.descripcio desc_cuenta" ;
			$txtconsulta.="       , itc.id_banco, ibt.desc_banco" ;
			$txtconsulta.="       , itc.moneda_ex  moneda" ;
			$txtconsulta.=" FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablates_cuentas  . " itc ";
			$txtconsulta.="   LEFT JOIN " . $sucursal_aux->getProperty('dblink') 
							. $Tango::Config::tablates_bancos  . " ibt on itc.ID_BANCO = ibt.ID_BANCO";
			$txtconsulta.=" WHERE itc.COD_CTA = '" . $cod_cuenta . "' ";
  
			$Std::Config::debugging_digikol->ShowOnDebug('getTipoCuenta : ' . $txtconsulta . " --- "  . '<br>');
			my $cuenta_rec       = $queryrec->queryrecord($txtconsulta);
  
			if ($cuenta_rec->{'tipo_cuenta'} eq 'B' ) 
			{
			    # Cuando se hace un volver desde la pagina con error
				# queda sin subindice el campo chequerea
				if( $forminput->getfield('chequera_'. $i) eq '0' or !$forminput->getfield('chequera_'. $i))
				{
					$Std::Config::debugging_digikol->ShowOnDebug('VALIDO DATOS - No hay chequera seleccionada. <br>');
					$txt_errores .= "<br>Debe ingresar la chequera para los bancos seleccionados <br>";
				}
			}
		} # fin del if x cuenta vacía

		if ( $forminput->getfield('importe_cheque_mon_cta_'. $i) && $forminput->getfield('banco_'. $i) eq '0' ) {
			$txt_errores .= "<br>Debe ingresar el banco en todas las lineas que ingreso importes <br>";
		}
	}
	if( $hay_cuenta eq 'N' ) {
		$txt_errores .="<br>Debe ingresar al menos una cuenta <br>";
	}

	return  $txt_errores;

}


sub validoCbtesOPImputados () { 

	my $id_sucursal	= shift;
		
	my $query   = Std::Query->new( $conexionbd->conexion() );
	my $queryst = "";

	my $r_cbtes		= ""; 
	my $cantcbtes	= ""; 
	my $sucursal_aux	= Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal);
	
   	my $cantcompsel = $forminput->getfield('hid_cant_comprobantes');

	# ================================================================
	# Valido se ingreso el banco
	# ================================================================
    for ( my $x_registro=1; $x_registro<= $cantcompsel && !$txt_errores; $x_registro++ ) {
		
		
        $queryst    = " SELECT distinct ESTADO_VTO AS ESTADO_VTO " ;
		$queryst   .= " FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacuoasfacturacpa;
        $queryst   .= " WHERE T_COMP     	= '" 	. $forminput->getfield('hid_t_comp3_' . $x_registro)   . "' "
					. " AND   N_COMP     	= '"   	. $forminput->getfield('hid_n_comp3_' . $x_registro)   . "' "
					. " AND   COD_PROVEE   	= '"   	. $forminput->getfield('hid_cod_provee')  . "' ";

		$query->querymultiple($queryst);
		$r_cbtes	= $query->getfilas();		   
		$cantcbtes	= $query->getcantfilas();

		for ( my $ridx; $ridx< $cantcbtes; $ridx++) {
			if ($r_cbtes->[$ridx]{'ESTADO_VTO'} eq 'PAG'){
				$txt_errores .="<br>El comprobantes: ". $forminput->getfield('hid_n_comp3_' . $x_registro) 
				              . " ya se encuentra cancelado.<br>";
			}
		}
		
	}
	
	return  $txt_errores;

}

sub listoComprobantesElegidos(){

	my $listado_html = "\n";
	
    $listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";
	
	$listado_html .= "   " . "<tr>\n";
	
	#==== Header de la Columna Tipo Comprobante
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_t_comp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Tipo');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml() . "\n";

	#==== Header de la Columna Numero
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_n_comp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nro.');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml() . "\n";
	
	#==== Header de la Columna Aplica
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cbte');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Aplica');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml() . "\n";

	#==== Header de la Columna Moneda
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_moneda');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Moneda');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml() . "\n";
	
	#==== Header de la Columna Importe Total en m/o
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_op');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe M/O');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml() . "\n";

	#==== Header de la Columna Importe Total en m/o
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_cbte_pesos');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe Pesificado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml() . "\n";
	
    $listado_html .= "   " . "</tr>\n";
	my $total_imponible 		= 0.00;
	my $total_imponible_ib 		= 0.00;
	my $total_imponible_pesos   = 0.00;
	my $total_imponible_ib_pesos= 0.00;
	my $total_general			= 0.00;
	my $total_general_pesos 	= 0.00;
	my $total_general_dolares 	= 0.00;
	my $moneda 			= "PESOS";
	
	for ( my $i=1; $i<=$forminput->getfield('hid_cant_comp'); $i++)
	{
	
		$listado_html .= "<tr>\n";
		#==== Detalle de la Columna Tipo
	    my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name', 'tipo_cbte' . $i);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content', $forminput->getfield('hid_t_comp2_' . $i));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= "   " . $tag->gethtml();
		
		#==== Detalle de la Columna Nro.
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_cbte'. $i);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$forminput->getfield('hid_n_comp2_' . $i));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= "   " . $tag->gethtml();
		
		#==== Detalle de la Columna Nro.
		#=== Esto se hace porque solo aquellos que tengan que la tabla no se rompa aunque no tenga comprobantes para poder asociar.
		my $content = "";
		if ( !$forminput->getfield('cbte_aplicado_' . $i))
		{
			$content = "&nbsp";
		}else{
			$content = $forminput->getfield('cbte_aplicado_' . $i);
		}
		
	
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','Aplica'. $i);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= "   " . $tag->gethtml();
		
		#==== Detalle de la Columna Moneda
		# 0 = DOLARES
		# 1 = PESOS
		# ===================================
		my $content              = "";
		my $content_pesos        = 0.00;
		my $content_pesos_mon_op = 0.00;
		my $content_dol          = 0.00;
		my $numero;

		if ( $forminput->getfield('hid_moneda2_' . $i) eq '0' )
		{
			$moneda = "DOLARES";
		}
		$numero = Std::Numero->new($forminput->getfield('hid_unidades2_' . $i));
		$content_dol = $numero->FormatoNumero('NUMERO', 2);
		$Std::Config::debugging_digikol->ShowOnDebug('ContentDOL primero:  ' .  $content_dol .  " <br>");
		
		$numero = Std::Numero->new($forminput->getfield('hid_total2_' . $i));
		$content_pesos = $numero->FormatoNumero('NUMERO', 2);

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','moneda_cbte'. $i);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$moneda);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= "   "  . $tag->gethtml();

		#==== Detalle de la Columna Importe a pagar
		my $content = "";
		my $numero;
		if ( $forminput->getfield('moneda') eq '1' ) # Pesos
		{
			$Std::Config::debugging_digikol->ShowOnDebug('Cotizacion:  ' .  $forminput->getfield('cotizacion') .  " <br>");
					# Es en pesos el comprobante. Debería mostrar el monto anterior en pesos. No hago nada más.
					$content 			  = $content_pesos;
					$content_pesos_mon_op = $content_pesos;
		}else { 
					$content = $content_dol;

					$numero = Std::Numero->new(sprintf("%.2f", $forminput->getfield('hid_unidades2_' . $i) 
															 * $forminput->getfield('cotizacion')));
					$content_pesos_mon_op = $numero->FormatoNumero('NUMERO', 2);
		}		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','unidades_cbte_op'. $i);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= "   " . $tag->gethtml();

		# ==============================================================
		# DETALLE de la Columna PESOS
		# ==============================================================
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','unidades_cbte'. $i);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $content_pesos_mon_op);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= "   "  . $tag->gethtml();
		
		### genero campos hidden para continuar....
		
		#==== Campo hidden tipo de comprobante
    	 my $tag = Std::HTMLObject->new();	
    	 $tag->setproperty('tipo','hidden');
    	 $tag->setproperty('name','hid_t_comp3_' . $i);
    	 $tag->setproperty('value', $forminput->getfield('hid_t_comp2_' . $i));
    	 my $atributos=undef;
    	 $tag->setproperty('atributos',$atributos);
    	 $listado_html .= "   " . $tag->gethtml() . "\n" ;

		#==== Campo hidden nro de comprobante
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_n_comp3_' . $i);
    	$tag->setproperty('value', $forminput->getfield('hid_n_comp2_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden nro de comprobante
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_cbte_aplicado_' . $i);
    	$tag->setproperty('value', $forminput->getfield('cbte_aplicado_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden importe
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_unidades3_' . $i);
    	$tag->setproperty('value', $forminput->getfield('hid_unidades2_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden importe total
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_total3_' . $i);
    	$tag->setproperty('value', $forminput->getfield('hid_total2_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden importe neto
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_importene3_' . $i);
    	$tag->setproperty('value', $forminput->getfield('hid_importene2_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden importe exento
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_importeex3_' . $i);
    	$tag->setproperty('value', $forminput->getfield('hid_importeex2_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden moneda
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_moneda3_' . $i);
    	$tag->setproperty('value', $forminput->getfield('hid_moneda2_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden cotización comprobante.
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_cotizacion3_' . $i);
    	$tag->setproperty('value', $forminput->getfield('hid_cotizacion2_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden fecha_emis
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_fecha_emis3_' . $i);
    	$tag->setproperty('value', $forminput->getfield('hid_fecha_emis2_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden cod_sector
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_cod_sector3_' . $i);
    	$tag->setproperty('value', $forminput->getfield('hid_cod_sector2_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden cod_sector
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_fecha_vto3_' . $i);
    	$tag->setproperty('value', $forminput->getfield('hid_fecha_vto2_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		## debo verificar el signo del comprobante para poder calcular lo que total imponibe..
		my $signo = 1;
		if (  $forminput->getfield('hid_t_comp2_' . $i) eq 'N/C' or $forminput->getfield('hid_t_comp2_' . $i) eq 'NCI') {
			$signo = -1;
		}	
		$total_imponible 		= $total_imponible + $signo 
		                  * (    $forminput->getfield('hid_importene2_' . $i) 
		                      +  $forminput->getfield('hid_importeex2_' . $i));
		$total_imponible_ib		= $total_imponible + $signo 
		                  * (    $forminput->getfield('importe_imponible_ib2_' . $i) );


		# ==============================================
		# Debo revisar si este registro debe incluir IB
		# Para ello debo 
		# ==============================================
		my $local_imp		= 0.00; 
		my $imp_imp_pesos	= 0.00; 
		if ( $forminput->getfield('hid_moneda2_' . $i)  eq '0'  ) { # DOLARES
			 $local_imp = ($signo 
								    * sprintf("%.2f", ( $forminput->getfield('hid_importene2_' . $i) 
									                 +  $forminput->getfield('hid_importeex2_' . $i))
						                            * $forminput->getfield('cotizacion'))
						  ); 
			$total_imponible_pesos  = $total_imponible_pesos
									+ $local_imp; 
			$imp_imp_pesos = ($signo
								    * sprintf("%.2f", ( $forminput->getfield('importe_imponible_ib2_' . $i) )
						                            * $forminput->getfield('cotizacion') )
						  ); 
			$total_imponible_ib_pesos  =  $total_imponible_ib_pesos
										+ $imp_imp_pesos; 
	   } else { 
			$local_imp = $signo 
					    * (    $forminput->getfield('hid_importene2_' . $i) 
						    +  $forminput->getfield('hid_importeex2_' . $i)); 

			$total_imponible_pesos  = $total_imponible_pesos 
                               + $local_imp; 

			$imp_imp_pesos = $signo 
					    * (    $forminput->getfield('importe_imponible_ib2_' . $i) ); 
			$total_imponible_ib_pesos  = $total_imponible_ib_pesos
											+ $imp_imp_pesos; 
		}
	    $Std::Config::debugging_digikol->ShowOnDebug('TOTAL Imponible Peos Acum' .  $total_imponible_pesos .  " <br>");
	    $Std::Config::debugging_digikol->ShowOnDebug('TOTAL Imponible IB Peos Acum' .  $total_imponible_ib_pesos .  " <br>");
		
		if ( $forminput->getfield('moneda') eq 1 ) {
		       ## MMQ le agregué que multiplicara por el signo porque no lo estaba haciendo.
			$total_general_pesos 	= $total_general_pesos 	 + ($forminput->getfield('hid_total2_' . $i) * $signo);
		} else {
			$total_general_pesos 	= $total_general_pesos 	 + ($signo * sprintf("%.2f", ($forminput->getfield('hid_unidades2_' . $i)
																                     * $forminput->getfield('cotizacion')
																					 )
																	));
		}
		$total_general_dolares 	= $total_general_dolares + ($signo * $forminput->getfield('hid_unidades2_' . $i));										

		$listado_html .= "</tr>\n";
		
	}	 
	
	#==== Campo hidden cant_comprobantes
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','hidden');
    $tag->setproperty('name','hid_cant_comprobantes' );
    $tag->setproperty('value', $forminput->getfield('hid_cant_comp'));
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $listado_html .= "   " . $tag->gethtml() . "\n" ;

	#==== Campo hidden cant_comprobantes
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','hidden');
    $tag->setproperty('name','hid_total_imponible' );
    $tag->setproperty('value', $total_imponible);
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $listado_html .= "   " . $tag->gethtml() . "\n" ;
	
	#==== Campo hidden cant_comprobantes
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','hidden');
    $tag->setproperty('name','hid_total_imponible_pesos' );
    $tag->setproperty('value', $total_imponible_pesos);
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $listado_html .= "   " . $tag->gethtml() . "\n" ;
	
	#==== Campo hidden cant_comprobantes
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','hidden');
    $tag->setproperty('name','hid_total_imponible_pesos_ib' );
    $tag->setproperty('value', $total_imponible_ib_pesos);
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $listado_html .= "   " . $tag->gethtml() . "\n" ;
	
	# ===========================================================================
	# ZONA TOTAL COMPROBANTES
	# ===========================================================================
	$listado_html.="<tr>\n"; 

	#==== Detalle TOTAL COMPROBANTES
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_total' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content', 'TOTAL COMPROBANTES');

	my $atributos = undef;
    $atributos->{'colspan'} = '4';
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "   " . $tag->gethtml();
	
	# ============================================================
	# DETALLE de la columna TOTAL MONEDA OP
	# ============================================================	

	my $total_general_op = 0.00;
	if ( $forminput->getfield('moneda') eq '1' ) # 1 = PESOS
	{
			$total_general_op = $total_general_pesos;
	}else{
			$total_general_op = $total_general_dolares;
	}
	my $numero = Std::Numero->new($total_general_op);
	my $content = "";
	$content=$numero->FormatoNumero('NUMERO', 2);

	my $ftag = Std::HTMLObject->new();	
	$ftag->setproperty('tipo','text');
	$ftag->setproperty('name','total_general_op' );
	$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$ftag->setproperty('value', $content);
	my $atributos=undef;
	$atributos->{'width'}    = '120';
	$atributos->{'readonly'} = 'readonly';
	$ftag->setproperty('atributos',$atributos);
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','celda_total_general_op' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $ftag->gethtml());
	my $atributos=undef;
	$atributos->{'width'} = '120';
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "   " . $tag->gethtml();

	# ============================================================
	# DETALLE de la columna TOTAL PESOS
	# ============================================================
	$total_general = $total_general_pesos;

	my $content="";	
	my $numero = Std::Numero->new($total_general);
	$content=$numero->FormatoNumero('NUMERO', 2);

	my $ftag = Std::HTMLObject->new();	
	$ftag->setproperty('tipo','text');
	$ftag->setproperty('name','total_general_pesos' );
	$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$ftag->setproperty('value', $content);
	my $atributos=undef;
	$atributos->{'width'}    = '120';
	$atributos->{'readonly'} = 'readonly';
	$ftag->setproperty('atributos',$atributos);
		
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','celda_total_general_pesos' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $ftag->gethtml());
	my $atributos=undef;
	$atributos->{'width'} = '120';
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "   " . $tag->gethtml();

	
	$listado_html.="</tr>\n";
	
	$listado_html .= "</table>\n";
		
	return $listado_html, $total_imponible_ib_pesos, $total_imponible_pesos, $total_imponible, $total_general, $total_general_op;
} #listoComprobantesElegidos
							   
	
sub listoTotalAPagarCbtes() {
		my  $total_general      = shift; 
		my  $total_general_op 	= shift; 
		my  $diferencias      	= shift; 


	my $listado_html = "";
	
    $listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";
	
	# ================================================================================
	# DIFERENCIAS MENORES
	# ================================================================================
	if ( $diferencias ne "0.00" ) {
		$listado_html .= "   " . "<tr>\n";
		#==== Detalle de la columna retenciones

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','celda_dm_fin_total' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content', 'Diferencias Menores');
		my $atributos = undef;
		$atributos->{'colspan'} = '5';
		$tag->setproperty('atributos',$atributos);
		$listado_html.= "      " . $tag->gethtml(). "\n";
		
		# ======================================================================
		#==== Detalle de la columna MONEDA OP
		# ======================================================================

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','celda_dm_total_a_pagar_op' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', '&nbsp'). "\n";
		my $atributos=undef;
		$atributos->{'width'} = '110';
		$tag->setproperty('atributos',$atributos);
		$listado_html.= "      " . $tag->gethtml(). "\n";
		
		# ======================================================================
		#==== Detalle de la columna IMPORTE MONEDA PESOS
		# ======================================================================
		my $content="";
		my $numero = Std::Numero->new($diferencias);
		$content=$numero->FormatoNumero('NUMERO', 2);

		my $ftag = Std::HTMLObject->new();	
		$ftag->setproperty('tipo','text');
		$ftag->setproperty('name','dm_total_a_pagar_pesos' );
		$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$ftag->setproperty('value', $content);
		my $atributos=undef;
		$atributos->{'readonly'} = 'readonly';
		$ftag->setproperty('atributos',$atributos);

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','celda_dm_total_a_pagar_pesos' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $ftag->gethtml()). "\n";
		my $atributos=undef;
		$atributos->{'width'} = '110';
		$tag->setproperty('atributos',$atributos);
		$listado_html.= "      " . $tag->gethtml(). "\n";

		$listado_html .= "   " . "</tr>" . "\n";
	}
	
	# ================================================================================
	# TOTAL A PAGAR
	# ================================================================================

	$listado_html .= "   " . "<tr>\n";
	#==== Detalle de la columna retenciones

	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_total' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
	$tag->setproperty('content', 'TOTAL A PAGAR');

	my $atributos = undef;
	$atributos->{'colspan'} = '5';
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml(). "\n";
	
	my $numero_op;
	my $content="";

	# ======================================================================
	#==== Detalle de la columna MONEDA OP
	# ======================================================================
	my $numero_op = Std::Numero->new($total_general_op);
	$content=$numero_op->FormatoNumero('NUMERO', 2);

	my $ftag = Std::HTMLObject->new();	
	$ftag->setproperty('tipo','text');
	$ftag->setproperty('name','total_a_pagar_op' );
	$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$ftag->setproperty('value', $content);
	my $atributos=undef;
	$atributos->{'readonly'} = 'readonly';
	$ftag->setproperty('atributos',$atributos);
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','celda_total_a_pagar_op' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $ftag->gethtml()). "\n";
	my $atributos=undef;
	$atributos->{'width'} = '110';
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml(). "\n";
	
	# ======================================================================
	#==== Detalle de la columna IMPORTE MONEDA PESOS
	# ======================================================================
	$content="";
	my $num_total_general = Std::Numero->new($total_general + $diferencias );
	$content=$num_total_general->FormatoNumero('NUMERO', 2);

	my $ftag = Std::HTMLObject->new();	
	$ftag->setproperty('tipo','text');
	$ftag->setproperty('name','total_a_pagar_pesos' );
	$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$ftag->setproperty('value', $content);
	my $atributos=undef;
	$atributos->{'readonly'} = 'readonly';
	$ftag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','celda_total_a_pagar_pesos' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $ftag->gethtml()). "\n";
	my $atributos=undef;
	$atributos->{'width'} = '110';
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml(). "\n";

	## hidden total a pagar
	my $nro_total="";
	if ($total_general_op){
		$nro_total= $numero_op->FormatoNumero('DECIMAL',2);
		$Std::Config::debugging_digikol->ShowOnDebug('TOTAL ' .  $nro_total .  " <br>");
	}
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_total_a_pagar' );
	$tag->setproperty('value', $nro_total);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html .=  "      " . $tag->gethtml() . "\n";
	
	$listado_html .= "   " . "</tr>" . "\n";

	my $nro_total="";
	if ($total_general){
		$nro_total= $num_total_general->FormatoNumero('DECIMAL',2);
		$Std::Config::debugging_digikol->ShowOnDebug('TOTAL ' .  $nro_total .  " <br>");
	}
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_total_a_pagar_pesos' );
	$tag->setproperty('value', $nro_total);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html .=  "      " . $tag->gethtml() . "\n";
	
	$listado_html .= "   " . "</tr>" . "\n";
	
	$listado_html .= "</table>\n";
	return $listado_html;
}

sub listoTotalAPagar() {
		my  $total_a_pagar_op 		= shift; 
		my  $total_a_pagar      	= shift; 


	my $listado_html = "";
	
    $listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";
	
	$listado_html .= "<tr>\n";

	# =========================================================
	# Detalle de la columna Titulo
	# =========================================================
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_total' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
	$tag->setproperty('content', 'TOTAL A PAGAR');

	my $atributos=undef;
	$atributos->{'colspan'} = '5';
	
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	# =========================================================
	# Detalle de la columna Total Moneda  OP 
	# =========================================================
	my $numero_op;
	my $content="";
	$numero_op = Std::Numero->new($total_a_pagar_op);

	$content=$numero_op->FormatoNumero('NUMERO', 2);
		
	my $ftag = Std::HTMLObject->new();	
	$ftag->setproperty('tipo','text');
	$ftag->setproperty('name','total_a_pagar_op' );
	$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$ftag->setproperty('value', $content);
	my $atributos=undef;
	$atributos->{'readonly'} = 'readonly';
	$ftag->setproperty('atributos',$atributos);
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','celda_total_a_pagar_op' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $ftag->gethtml());
	my $atributos=undef;
	
	$atributos->{'width'} = '110';
	
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml(). "\n";
	
	# =========================================================
	# Detalle de la columna Total Moneda  OP 
	# =========================================================
	$content="";
	my $numero = Std::Numero->new($total_a_pagar);
	$content=$numero->FormatoNumero('NUMERO', 2);

	my $ftag = Std::HTMLObject->new();	
	$ftag->setproperty('tipo','text');
	$ftag->setproperty('name','total_a_pagar_pesos' );
	$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$ftag->setproperty('value', $content);
	my $atributos=undef;
	$atributos->{'readonly'} = 'readonly';
	$ftag->setproperty('atributos',$atributos);
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','celda_total_a_pagar_pesos' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $ftag->gethtml()) ;
	my $atributos=undef;
	$atributos->{'width'} = '110';
	
	
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml(). "\n";
	
	## hidden total a pagar
	my $nro_total="";
	if ($total_a_pagar_op){
		$nro_total= $numero_op->FormatoNumero('DECIMAL',2);
		$Std::Config::debugging_digikol->ShowOnDebug('TOTAL ' .  $nro_total .  " <br>");
	}
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_total_a_pagar' );
	$tag->setproperty('value', $nro_total);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= " " . $tag->gethtml() . "\n";
	
	## hidden total a pagar
	my $nro_total="";
	if ($total_a_pagar){
		$nro_total= $numero->FormatoNumero('DECIMAL',2);
		$Std::Config::debugging_digikol->ShowOnDebug('TOTAL ' .  $nro_total .  " <br>");
	}
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_total_a_pagar_pesos' );
	$tag->setproperty('value', $nro_total);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= " " . $tag->gethtml() . "\n";
	$listado_html.="</tr>". "\n";
	
	## hidden total a pagar
#	my $nro_total_op= $numero_op->FormatoNumero('DECIMAL',2);
#	$Std::Config::debugging_digikol->ShowOnDebug('TOTAL ' .  $nro_total_op .  " <br>");
#	my $tag = Std::HTMLObject->new();	
#	$tag->setproperty('tipo','hidden');
#	$tag->setproperty('name','h_total_a_pagar_op' );
#	$tag->setproperty('value', $nro_total_op);
#	my $atributos=undef;
#	$tag->setproperty('atributos',$atributos);
#	$listado_html.= " " . $tag->gethtml() . "\n";
	
	$listado_html .= "</table>\n";
	return $listado_html;
}
	
sub listoRetencionesDefault() {
		my  $cod_provee = shift; 
		
	my $listado_html = "";
	
    $listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";

    # REGISTRO TITULO
    $listado_html .= "<tr>\n";		
		#==== Header de la Columna Tipo Comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_tipo_reten');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		
		$tag->setproperty('content','Retenciones');

		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		

		
    $listado_html .= "</tr>\n";
	
	my $op = Tango::OP->new($conexionbd->conexion());
	my $arregloretenciones;
	my $cantretenciones = 0;
	$op->setProperty('COD_PROVEE', $cod_provee);

	## debo recorrer las facturas y calcular esto por cada una.
	
	($arregloretenciones, $cantretenciones) = $op->getRetencionesProveedor();
	my $iret = 0; 
	for ($iret = 0; $iret < $cantretenciones; $iret++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('COD RETEN : ' . $arregloretenciones->[$iret]{'COD_RETEN'} . " --- " 
													. 'TIPO:' . $arregloretenciones->[$iret]{'TIPO_RETEN'} .'<br>');

		# REGISTRO DETALLE
		$listado_html .= "<tr>\n";
								   
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name', 'tipo_reten_'. $iret);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);

		#==== Campo de Tipo Retencion
		my $v_combo		= &ArmoComboTiposRetencion('tipo_reten_'. $iret
												, $arregloretenciones->[$iret]{'TIPO_RETEN'}
												 .'_' . $arregloretenciones->[$iret]{'COD_RETEN'});

		$tag->setproperty('content', $v_combo->gethtml('N','', 'value', 'asc'));
		#$tag->setproperty('content', " ");
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		

		$listado_html .= "</tr>\n";
	
	} # termina for de retenciones

	for (; $iret < 3; $iret++)
	{
		# REGISTRO DETALLE
		$listado_html .= "<tr>\n";
								   
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name', 'tipo_reten_'. $iret);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		#==== Campo de Tipo Retencion
		my $v_combo		= &ArmoComboTiposRetencion('tipo_reten_'. $iret, "");

		$tag->setproperty('content', $v_combo->gethtml('N','', 'value', 'asc'));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		

		$listado_html .= "</tr>\n";

	}

    $listado_html .= "</table>\n";
	
	return $listado_html;
}	


sub ArmoCargaImpositiva() {

	my $forminput	= shift;
	
	my $listado_html = "";
	my $op = Tango::OP->new($conexionbd->conexion());
	my $arregloretenciones;
	my $cantretenciones = 0;
	$op->setProperty('COD_PROVEE', $forminput->getfield('h_cod_provee'));
	## debo recorrer las facturas y calcular esto por cada una.
	my $importe_fact = $forminput->getfield('hid_importene2_0') + $forminput->getfield('hid_importeex2_0');
	my $diferencia = 0;
	my $imp_porc = 0;
	my $retencion = 0;
	
	($arregloretenciones, $cantretenciones) = $op->getRetencionesProveedor();
	
	
	for ( my $iret = 0; $iret < $cantretenciones; $iret++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('COD RETEN : ' . $arregloretenciones->[$iret]{'COD_RETEN'} . " --- " 
													. 'TIPO:' . $arregloretenciones->[$iret]{'TIPO_RETEN'} .'<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('IMPORTE FACTURA : ' . $importe_fact . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('IMPORTE fIJO: ' . 	$arregloretenciones->[$iret]{'IMP_FIJO'} . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('NO_IMPONIB : ' . $arregloretenciones->[$iret]{'NO_IMPONIB'} . " --- " 
													. 'PORCE_RET:' . $arregloretenciones->[$iret]{'PORCE_RET'} .'<br>');
		if ( 	$arregloretenciones->[$iret]{'TIPO_RETEN'} eq 'G' )
		{
				## Aplica Retenciones de Ganancias.
				if ( $arregloretenciones->[$iret]{'IMP_FIJO'} eq '.0000000' )
				{
					## El importe de retención es uno solo. 
					if ( $importe_fact > $arregloretenciones->[$iret]{'NO_IMPONIB'})
					{
						$diferencia = $importe_fact - $arregloretenciones->[$iret]{'NO_IMPONIB'};
						$imp_porc = $diferencia * $arregloretenciones->[$iret]{'PORCE_RET'} / 100;
						$Std::Config::debugging_digikol->ShowOnDebug('IMP PORC: ' . $imp_porc . '<br>');	
						
						if ( $imp_porc > $arregloretenciones->[$iret]{'MINIMO'} )
						{
								# Finalmente retengo.
								$retencion = $imp_porc - $arregloretenciones->[$iret]{'MINIMO'};
								$Std::Config::debugging_digikol->ShowOnDebug('RETENCION: ' . $retencion . '<br>');
								
						}else{
							$listado_html = "El importe a retener es inferior al mínimo.";
						}	
				    }else{
						$listado_html = "No se aplican retenciones a este proveedor";
					}
				} else {
					$listado_html = "Calculo por rango - No provisto todavía.";	
				}
		}else {
					$listado_html = "Retenciones de ingresos brutos. No provisto todavía.";	
		}	
	} # termina for de retenciones
	
	if ( $cantretenciones eq 0 ){
		$listado_html = "No se aplican retenciones a este proveedor";
	}
	
	return $listado_html;
}	

sub procesoSeleccion() {

	my $cod_provee	= shift;
	
	my $x_registro = -1;
    	
    my $comps_paraop    = "";
    my $tipo_cbte	    = "";
    my $nro_cbte	    = "";
    my $importe         = "";
    my $moneda          = "";
    my $fecha_emisio    = "";
    my $cotiz_cbte      = ""; 
    my $operacion       = "";
	my $estado			= "";
	
	my $listado_html	="";

    $listado_html .= "\n"; 
    $listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";
    $listado_html .= "   <tr>\n";
	
	#==== Header de la Columna Tipo Comprobante
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_t_comp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Tipo');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Numero
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_n_comp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nro.');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna  Comprobante Aplicado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_comp_aplicado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Aplica Cbte');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	if ( $id_sucursal_input eq "1")
	{
		#==== Header de la Columna  Aplica Ret IB 
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_aplica_ret_ib');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Importe Aplica IB');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}	

	#==== Header de la Columna Moneda
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_moneda');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Moneda');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Importe Total
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe M/O');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Importe Total Pesos
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe Pesificado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	
    $listado_html .= "   </tr>\n";
	
	my $signo 			= 1;
	my $total_pesos 	= 0;
	my $total_pesos_op 	= 0;
	my $total_dolares 	= 0;
	my $cant_comp 		= 0;
	my $moneda 			= "PESOS";
	my $cotizacion 		= sprintf("%.3f", $forminput->getfield('cotizacion')); 
    
    $comps_paraop =  $forminput->getfield('selectcomp');
	
    foreach $x_registro (split(',', $comps_paraop)) {
        $Std::Config::debugging_digikol->ShowOnDebug('Valor Registro Checkbox ' .  $x_registro .  " <br>");
		
		$listado_html .= "   <tr>\n";
        ##$cod_provee         = $forminput->getfield('hid_cod_provee_' . $x_registro);
        #$fecha_emisio       = $forminput->getfield('hid_fecha_emisio_' . $x_registro);
        #$cotiz_cbte 	    = $forminput->getfield('hid_cotizacion_' . $x_registro);
		
	   $cant_comp ++;	
	   #==== Detalle de la Columna Tipo
	    my $vtipo_cbte = $forminput->getfield('hid_t_comp_' . $x_registro);
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name', 'tipo_cbte_' . $cant_comp);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content', $vtipo_cbte);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.="      " . $tag->gethtml();
		
		#==== Detalle de la Columna Nro.
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_cbte_' . $cant_comp);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$forminput->getfield('hid_n_comp_' . $x_registro));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.="      " . $tag->gethtml();

		#==== Detalle de la Columna Comprobante Aplicado.
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','cbte_aplicado_' . $cant_comp);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		
		my $comp_aplicado = ""; 
		if ($vtipo_cbte eq 'N/C' or $vtipo_cbte eq 'NCI') {
			my $v_combo_cbte_aplic  = &armoComboCbtesAplicar('cbte_aplicado_' . $cant_comp, $comps_paraop);
			$comp_aplicado	    = $v_combo_cbte_aplic->gethtml('N','', 'value', 'asc');

		} else {
			$comp_aplicado = "&nbsp"; 
		}
		$tag->setproperty('content',$comp_aplicado);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.="      " . $tag->gethtml();

		#==== Detalle de la Columna Aplica Ret IB
		#==== Detalle de la Columna Comprobante Aplicado.

		### Solo sirve esto para la sucursal de Argentina.
		if ( $id_sucursal_input eq "1")
		{
   		my $numero = Std::Numero->new($forminput->getfield('hid_importene_' . $x_registro) 
									+ $forminput->getfield('hid_importeex_' . $x_registro));
   		my $content	= $numero->FormatoNumero('NUMERO');
   		my $campoaux = Std::HTMLObject->new();	
   		$campoaux->setproperty('tipo','text');
   		$campoaux->setproperty('name','importe_imponible_ib2_' . $cant_comp); 
		$campoaux->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$campoaux->setproperty('value',$content);
   		my $atributos=undef;
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$campoaux->setproperty('nulos','N');
		# Armo la Celda para el importe imponible
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','celda_imp_imponible_ib2_' . $cant_comp);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $campoaux->gethtml());	
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.="      " . $tag->gethtml();
		}
		#==== Detalle de la Columna Moneda
		# 0 = DOLARES
		# 1 = PESOS
		# ===================================
		my $numero;
		my $imp_pesos;
		if ( $forminput->getfield('hid_moneda_' . $x_registro) eq '0' )
		{
			$moneda    = "DOLARES";
			$numero    = Std::Numero->new($forminput->getfield('hid_unidades_' . $x_registro));
			$imp_pesos = Std::Numero->new($forminput->getfield('hid_unidades_' . $x_registro)
			                           * $cotizacion);
		}else{
			$numero    = Std::Numero->new($forminput->getfield('hid_total_' . $x_registro));
			$imp_pesos = Std::Numero->new($forminput->getfield('hid_total_' . $x_registro));
		}	
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','moneda_cbte');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$moneda);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.="      " . $tag->gethtml();
		
		#==== Detalle de la Columna Importe
		my $content="";
		$content=$numero->FormatoNumero('MONEDA');
	
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','unidades_cbte');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;

		$atributos->{'width'} = '110';
		$tag->setproperty('atributos',$atributos);
		$listado_html.="      " . $tag->gethtml();

		#==== Detalle de la Columna Importe
		my $content="";
		$content=$imp_pesos->FormatoNumero('MONEDA');
	
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','unidades_pesos');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;

		$atributos->{'width'} = '110';
		$tag->setproperty('atributos',$atributos);
		$listado_html.="      " . $tag->gethtml();


		
		#
		# SIGNO CBTE
		# 
		if ( $vtipo_cbte eq 'N/C' or $vtipo_cbte eq 'NCI') 
			{$signo = -1;}
		else
			{$signo = 1;}
        $total_pesos 	= $total_pesos 		+ ( $forminput->getfield('hid_total_' . $x_registro) * $signo);
		$total_dolares 	= $total_dolares 	+ ( $forminput->getfield('hid_unidades_' . $x_registro) * $signo);

		if ( $forminput->getfield('hid_moneda_' . $x_registro) eq '0' ) { # DOLARES
			$total_pesos_op = $total_pesos_op 	+ ( sprintf("%.2f",  $forminput->getfield('hid_unidades_' . $x_registro) 
															   * $signo
															   * $cotizacion) );
		} else { 
			$total_pesos_op = $total_pesos_op 	+ ( $forminput->getfield('hid_total_' . $x_registro) * $signo); 
		}
		### genero campos hidden para continuar....
		
		#==== Campo hidden tipo de comprobante
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_t_comp2_' . $cant_comp);
    	$tag->setproperty('value', $vtipo_cbte);
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;

		#==== Campo hidden nro de comprobante
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_n_comp2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_n_comp_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden importe
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_unidades2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_unidades_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden importe total
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_total2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_total_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden importe neto
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_importene2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_importene_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden importe exento
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_importeex2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_importeex_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden moneda
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_moneda2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_moneda_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden cotiz. comprobante.
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_cotizacion2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_cotizacion_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden fecha_emis
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_fecha_emis2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_fecha_emis_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden cod_sector
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_cod_sector2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_cod_sector_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;

		#==== Campo hidden fecha_vto
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_fecha_vto2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_fecha_vto_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		$listado_html .= "   </tr>\n";		
	}	 
	$listado_html.="   <tr>"; 
	#==== Detalle de la columna retenciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_total' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content', 'TOTAL COMPROBANTES');

	my $atributos = undef;
	if ( $id_sucursal_input eq "1")
	{
		$atributos->{'colspan'} = '5';
	} else {
		$atributos->{'colspan'} = '4';
		}
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Detalle de la columna retenciones
	my $content="";
	my $total          = 0.00;
	if ( $moneda eq 'PESOS')
	{
		$total = $total_pesos;
	}else{
		$total = $total_dolares;
	}	

	my $numero = Std::Numero->new($total);
	$content=$numero->FormatoNumero('MONEDA');
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','total' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $content);
	my $atributos=undef;
	$atributos->{'width'} = '120';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $numero = Std::Numero->new($total_pesos_op);
	$content=$numero->FormatoNumero('MONEDA');
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','total_pesos_op' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $content);
	my $atributos=undef;
	$atributos->{'width'} = '120';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	$listado_html.="   </tr>";
	
	$listado_html .= "</table>\n";

	#==== Campo hidden cantidad de comprobantes elegidos.
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','hidden');
    $tag->setproperty('name','hid_cant_comp' );
    $tag->setproperty('value', $cant_comp);
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $listado_html .= "   " . $tag->gethtml() . "\n" ;
	
	return ($listado_html, $total, $total_pesos_op) ;
	 
}
 # A - Recorrer Cbtes <> a N/C  y llenar array con montos de facturas
    # B - Recorrecte Cbtes = a N/C y realizar las validaciones
		# 1 NC no puede tener el campo Cbte Aplicar vacio
		# 2 NC el monto no puede ser mayor que el Cbte Aplicar
		# 3 Restar el monto de la NC en el comprobante aplicado
		# 4 el monto remanente del comprobante aplicado no puede ser menor a cero 

    # Ej. 
    #        FAC_1 = $100
    #        FAC_3 = $405
    #        N/C_13 = $400   Aplica FAC_1
    #        N/C_19 = $240   Aplica FAC_3
    #        N/C_25 = $190   Aplica FAC_3

    #    Array    
    #        FAC_1 = $100
    #        FAC_3 = $405

    # Recorro  N/C 
    #  	$400 (N/C_13)  > $100 (FAC_1) 
	#                  Error El monto de FAC_1 (valor remanente$100)  esta siendo sobre aplicado por N/C_13 ($400)  
    #  	$240 (N/C_19)  < $405 (FAC_3)
    #                  disminuyo monto disponible FAC_3    =   $405 - $240 = $165	
    #  	$190 (N/C_125)  < $165 (FAC_3)
	#                  Error El monto de FAC_3 (valor remanente  $165)  esta siendo sobre aplicado por N/C_125 ($190)  

sub validoCargaInfo() {
   
	my $cant_comp    = "";
    my $txt_errores  = "";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Valor cant_comp: ' .  $forminput->getfield('hid_cant_comp') .  " <br>");
    $cant_comp =  $forminput->getfield('hid_cant_comp');
	
	# A - Recorrer Cbtes <> a N/C	
	my $t_comp = ""; 
	my $nro_comp = ""; 
	my $clave_comp = ""; 
	my $clave_comp_aplicado = ""; 
	my $arrayComp; 
    $Std::Config::debugging_digikol->ShowOnDebug("Valido CargoInfo array cbtes.<br>");
    for (my $x_registro=1; $x_registro<=$cant_comp; $x_registro++) {
		$t_comp  = $forminput->getfield('hid_t_comp2_' . $x_registro); 
		$nro_comp  = $forminput->getfield('hid_n_comp2_' . $x_registro); 
		$clave_comp = $t_comp . "_" . $nro_comp ; 
		$Std::Config::debugging_digikol->ShowOnDebug("TCOMP: " . $t_comp . "<br>");
		if ($t_comp ne 'N/C' or $t_comp ne 'NCI' ) {
				$arrayComp->{$clave_comp} = $forminput->getfield('hid_total2_' . $x_registro); 
		}
	}	 
	
    $Std::Config::debugging_digikol->ShowOnDebug("Valido CargoInfo . recorro N/C.<br>");
	$txt_errores  = ""; 
	my $rec_error = ""; 
    for (my $x_registro=1; $x_registro<=$cant_comp; $x_registro++) {
        $rec_error = ""; 
		$Std::Config::debugging_digikol->ShowOnDebug('Valor CargoInfo reg: ' .  $x_registro .  " <br>");
		$t_comp  = $forminput->getfield('hid_t_comp2_' . $x_registro); 
		$nro_comp  = $forminput->getfield('hid_n_comp2_' . $x_registro); 		
		if ($t_comp eq 'N/C' or $t_comp eq 'NCI') {
			$clave_comp_aplicado = $forminput->getfield('cbte_aplicado_' . $x_registro); 

			$Std::Config::debugging_digikol->ShowOnDebug('Valor CargoInfo clave_comp_aplicado: ' .  $clave_comp_aplicado  .  " <br>");
			$Std::Config::debugging_digikol->ShowOnDebug('Valor CargoInfo Valor clave_comp_aplicado: ' .  $arrayComp->{$clave_comp_aplicado}  .  " <br>");

			# Valido que no este vacio el campo aplicar
			if ( ! $clave_comp_aplicado  ) {
				$rec_error  .= "No se selecciono un comprobante a aplicar para la N/C:" 
				             . $nro_comp 
							 . "<br>"; 
			}
			 
			if ( ! $rec_error ) {
				# Resto el remanente del array de la transaccion
				$arrayComp->{$clave_comp_aplicado} = $arrayComp->{$clave_comp_aplicado} 
										  - $forminput->getfield('hid_total2_' . $x_registro); 

				# Valido que no sea mayor que la transaccion
				if ( $arrayComp->{$clave_comp_aplicado} < 0 ) {
					$rec_error .= "El monto de " . $clave_comp_aplicado 
								  . " (valor remanente " . $arrayComp->{$clave_comp_aplicado}
								  . " )  esta siendo sobre aplicado por " . $t_comp . " " . $nro_comp  
								  . "<br>"
								 ;
				}
			}
			$txt_errores .= $rec_error; 
		}
		
		if ( $id_sucursal_input eq "1") 
		{
			# VALIDO LA BASE IMPONIBLE DE IB
			my $importene = $forminput->getfield('hid_importene2_' . $x_registro) ; 
			my $importeex = $forminput->getfield('hid_importeex2_' . $x_registro) ; 
			my $importeib = $forminput->getfield('importe_imponible_ib2_' . $x_registro); 
				
			if ( (  sprintf("%.2f", $importene + $importeex )) < $importeib) { 
				$txt_errores .= "El monto imponible de IB " . $importeib 
									  . " no debe superar el importe imponible de comprobante " . ( $importene + $importeex )
									  . "<br>"; 		
			} 
		}	
		
	}	 

	if (  !$forminput->getfield('cotizacion') || $forminput->getfield('cotizacion') eq '0.00')
	{
			$txt_errores .="<br> Se debe cargar la cotización. <br>";
	}
	return ( $txt_errores);
	 
}


sub validoSeleccion() {

	my $id_sucursal = shift;

	my $cod_provee 		= "";
	my $nombre_provee 	= "";
	my $moneda			= "";
	
	my $x_registro = -1;
    	
    my $comps_paraop    = "";
    my $txt_errores     = "";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Valor SELECTCOMP: ' .  $forminput->getfield('selectcomp') .  " <br>");
    $comps_paraop =  $forminput->getfield('selectcomp');
	
	## Valida que se haya seleccionado al menos un comprobante.
	if ( $comps_paraop eq '')
	{
		$txt_errores = "No se ha seleccionado ningún comprobante.";
		return $txt_errores; 
	}		
	## Valido de la selección realizada.
    foreach $x_registro (split(',', $comps_paraop)) {
        $Std::Config::debugging_digikol->ShowOnDebug('Valor Registro Checkbox ' .  $x_registro .  " <br>");
		if ( ! $cod_provee ) {
			$cod_provee         = $forminput->getfield('hid_cod_provee_' . $x_registro);
			$nombre_provee         = $forminput->getfield('hid_nombre_provee_' . $x_registro);
		}
		# 2013-10-08 Error de validacion de moneda estaba ! moneda  
		# y como 0 = dolar daba como valida volvia a pisarlo
		if ( $moneda eq "" ) {
			$moneda         	= $forminput->getfield('hid_moneda_' . $x_registro);
		}
		# Valido que los comprobantes sean del mismo proveedor.
		if ( $cod_provee ne $forminput->getfield('hid_cod_provee_' . $x_registro) ) {
			$txt_errores = "Se seleccionaron comprobantes de mas de un proveedor.";
			return $txt_errores; 
		}
		
		# Valido que los comprobantes sean de la misma moneda
		if ( $moneda ne $forminput->getfield('hid_moneda_' . $x_registro) ) {
			$txt_errores = "Se seleccionaron comprobantes de distinta moneda.";
			return $txt_errores; 
		}
		if ( $forminput->getfield('hid_t_comp_' . $x_registro) eq 'PRO' || 
				$forminput->getfield('hid_t_comp_' . $x_registro) eq 'PRC' ||
				$forminput->getfield('hid_t_comp_' . $x_registro) eq 'O/P' )
		{
			$txt_errores = "El comprobante " . $forminput->getfield('hid_t_comp_' . $x_registro) . " no puede ser asociado a una O/P";
			return $txt_errores; 
		}
	}	 
	
	if (  !$forminput->getfield('cotizacion') || $forminput->getfield('cotizacion') eq '0.00')
	{
			$txt_errores .="<br> Se debe cargar la cotización. <br>";
	}
	$Std::Config::debugging_digikol->ShowOnDebug('Sucursa en valido seleccion: ' .  $id_sucursal.  " <br>");
	$Std::Config::debugging_digikol->ShowOnDebug('cotizacion en valido seleccion: ' .  $forminput->getfield('cotizacion') .  " <br>");
	if (  $id_sucursal eq 2 && 
			($forminput->getfield('cotizacion') > 1.00 || $forminput->getfield('cotizacion') < 1.00))
	{
			$txt_errores .="<br> Para la empresa UK la cotización debe ser 1. <br>";
	}
	
	
	return ( $txt_errores, $cod_provee , $nombre_provee , $moneda);
	 
}


sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;
	my $forminput		= shift;

	 $Std::Config::debugging_digikol->ShowOnDebug('FORMNAME: ' . $forminput->getfield('formname') . '<br>');
	my $txt_errores="";
	
	if ($nextaction eq "alta")
	{
	 $nextaction = 'alta';
	 return $action, $txt_errores;
	}elsif ($nextaction eq "listar")
		{
			if ( $forminput->getfield('tipocomp') eq 'PL' && $forminput->getfield('impresion') eq 'F' && $forminput->getfield('tipo_filtro') ne 'F'){
				$nextaction = 'filtrarops';
				return $nextaction, $txt_errores;
			}	
		}

   return $nextaction, $txt_errores;
}


sub armoComboCbtesAplicar{
	my $campo     		= shift;
	my $comps_paraop     = shift;
	
	my $comboCompo= Std::ComboOpciones->new($campo,'');
	
	$comboCompo->addopcion(''  ,'');

    my $reg = -1; 
    foreach $reg (split(',', $comps_paraop)) {
        $Std::Config::debugging_digikol->ShowOnDebug('Valor Registro Checkbox ' .  $reg .  " <br>");
		
	    if ( $forminput->getfield('hid_t_comp_' . $reg) ne "N/C" and $forminput->getfield('hid_t_comp_' . $reg) ne "NCI") {
			$comboCompo->addopcion($forminput->getfield('hid_t_comp_' . $reg) . "_" . 
                                   $forminput->getfield('hid_n_comp_' . $reg)  
		                     ,$forminput->getfield('hid_t_comp_' . $reg) . "-" . 
		                      $forminput->getfield('hid_n_comp_' . $reg));
		}
	}
	return $comboCompo;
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

sub listoComprobantesPendientes {

	my $id_sucursal	= shift;
	
	my $pantalla = ""; 
			
	my $fechaaux = Std::Fecha->new();
	my $fechap = "";
	
	if ( !$forminput->getfield('fecha_estimada_pago'))
	{
		$fechap = "getdate()";
	}else{
		$fechap = " '" . $forminput->getfield('fecha_estimada_pago') . "' ";
	}
	
	my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal);
	$sucursal_aux->getTablaOCFacturas();
	
	my $charindex = 'FEE';
	
	if ($id_sucursal eq '7' or $id_sucursal eq '8') {
		$charindex = 'AGENCY FEE';
	}
	
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.="		comp.COD_PROVEE,"; 
	$queryst.="		comp.T_COMP, ";
	$queryst.="		comp.N_COMP, ";
	$queryst.=  	$fechaaux->getSqlServerSelect('comp.FECHA_EMIS', 'FECHA_EMIS') . ", " ;
	##$queryst.="		comp.FECHA_EMIS,"; 
	$queryst.="		ipt.NOM_PROVEE,";
	$queryst.="		CASE WHEN (CHARINDEX('".$charindex."', i.descripcion) is not null AND CHARINDEX('".$charindex."', i.descripcion) <> 0 )  THEN	";
	$queryst.="				'CONTIENE FEE' ";
    $queryst.="	    ELSE '' ";
	$queryst.="		END tipo, ";
	$queryst.="		comp.COD_CLASIF, ";
	$queryst.="		comp.LEYENDA, ";
	$queryst.="		g81.DESCRIP buque, ";
	$queryst.="		CASE WHEN comp.T_COMP in ('N/C', 'NCI', 'O/P', 'PRC', 'DCG') 
					THEN comp.UNIDADES * ( -1) ELSE comp.UNIDADES 
					END  UNIDADES, ";
	$queryst.="		CASE WHEN comp.T_COMP in ('N/C', 'NCI', 'O/P', 'PRC', 'DCG') 
					THEN comp.IMPORTE_TO * ( -1) ELSE comp.IMPORTE_TO 
					END  IMPORTE_TO, ";		
	$queryst.="		CASE WHEN comp.MON_CTE = 0  
					THEN 'DOLARES' ELSE 'PESOS'  
					END  MONEDA, ";				
	$queryst.="		comp.COTIZACION, ";
	$queryst.="		comp.Estado_Aut,";
	$queryst.="		r.DESC_RUBRO,";
	$queryst.="		cc.A_VENCER,";
	$queryst.=  	$fechaaux->getSqlServerSelect( " dateadd(day, cc.A_VENCER, comp.FECHA_EMIS)  ", 'fecha_vto') . ", "; 
	$queryst.="		datediff(day, dateadd(day, cc.A_VENCER, comp.FECHA_EMIS), " . $fechap . ") aging,";
	$queryst.="		CASE ";
	$queryst.="			WHEN datediff(day, dateadd(day, cc.A_VENCER, comp.FECHA_EMIS),  " . $fechap . ") > 0 THEN ";
	$queryst.="			'VENCIDO' ";
	$queryst.="		END Estado_pag,	";
	$queryst.="		comp.TCOMP_IN_C, ";
	$queryst.="		comp.RG_3685_COMPROBANTE_COMPRAS as COMP_AFIP, ";
	$queryst.="		ipt.OBSERVACIO as COND_PAGO_TC, ";
	$queryst.="		CASE WHEN oi.parada = 0 THEN 'GENERAL' 
					ELSE pu.descripcion END as puerto ";
	##$queryst.="		i.descripcion as nombre_item ";
	$queryst.="FROM ";
	$queryst.= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacomprobantescpa . " comp " ;
	$queryst.= "  		LEFT JOIN "; 
	$queryst.= "  		isa.dbo." .  
							 $sucursal_aux->getProperty('tabla_relacion_OC_FAC') . "  toc ON 
															( comp.T_COMP 		= toc.T_COMP ";
	$queryst.= "  										  AND comp.N_COMP 		= toc.N_COMP ";
	$queryst.= "  										  AND comp.COD_PROVEE 	= toc.COD_PROVEE )
						LEFT JOIN isa.dbo.isa_operaciones_items oi ON 
									( toc.N_ORDEN_CO 		= oi.id_oc_tango collate latin1_general_bin
									AND toc.N_RENGL_OC 		= oi.id_linea_oc_tango 
									AND oi.id_sucursal		= " . $id_sucursal_input . " )
						LEFT JOIN isa.dbo.isa_items i ON 
									( oi.id_item 			= i.id_item
									AND oi.id_sucursal	 	= i.id_sucursal ) 			
						LEFT JOIN isa.dbo.isa_operaciones_puertos op ON 
									( oi.id_operacion = op.id_operacion
									AND oi.parada = op.parada ) 
						LEFT JOIN isa.dbo.isa_puertos pu ON 
									( op.id_puerto = pu.id_puerto)
						LEFT JOIN " .  $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaoperaciones . " g81  ON 
									( comp.COD_CLASIF = g81.COD_CLASIF)	, " ;
	$queryst.= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaproveedores . " ipt
					LEFT JOIN " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablarubros . " r ON
									( ipt.COD_RUBRO 		= r.COD_RUBRO
									   AND r.AFECTA_CP = 1 )
					LEFT JOIN " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacondcompra . " cc ON
									( ipt.COND_COMPR 		= cc.COD_CONDIC ) ";
											
	$queryst.="WHERE comp.COD_PROVEE		= ipt.COD_PROVEE ";
	$queryst.="AND	(comp.ESTADO = 'PEN' OR comp.ESTADO = 'CTA' ) ";
    
     if ($forminput->getfield('proveedor') ne "" and $forminput->getfield('proveedor') ne "0")
	 {
		 $queryst.="  AND ipt.id_cpa01 = '" . $forminput->getfield('proveedor') . "' ";
	 }

     if ($forminput->getfield('tipocomp') ne " ")
	 {
		if ( $forminput->getfield('tipocomp') eq 'N/C' )
			{ $queryst.="  AND comp.T_COMP IN ('N/C', 'NCI') ";}
		else 
			{ $queryst.="  AND comp.T_COMP = '" . $forminput->getfield('tipocomp') . "' ";}
	 }

	$queryst.=" GROUP BY comp.COD_PROVEE, comp.T_COMP, comp.N_COMP,  ";
	$queryst.=" 	CASE WHEN (CHARINDEX('".$charindex."', i.descripcion) is not null AND CHARINDEX('".$charindex."', i.descripcion) <> 0 )  THEN	";
	$queryst.=" 			'CONTIENE FEE' ";
    $queryst.="     ELSE '' ";
	$queryst.=" 	END, convert(char(10), comp.FECHA_EMIS, 105), ipt.NOM_PROVEE, comp.COD_CLASIF, comp.LEYENDA, g81.DESCRIP , ";
	$queryst.="  CASE WHEN comp.T_COMP in ('N/C', 'NCI', 'O/P', 'PRC', 'DCG') THEN comp.UNIDADES * ( -1) ELSE comp.UNIDADES END, ";
	$queryst.="  CASE WHEN comp.T_COMP in ('N/C', 'NCI', 'O/P', 'PRC', 'DCG') THEN comp.IMPORTE_TO * ( -1) ELSE comp.IMPORTE_TO END, ";
	$queryst.="  CASE WHEN comp.MON_CTE = 0  THEN 'DOLARES' ELSE 'PESOS'  	END, ";	
	$queryst.="  comp.COTIZACION, comp.Estado_Aut,	r.DESC_RUBRO, cc.A_VENCER,convert(char(10), dateadd(day, cc.A_VENCER, comp.FECHA_EMIS) , 105), ";
	$queryst.="  datediff(day, dateadd(day, cc.A_VENCER, comp.FECHA_EMIS), getdate()),	CASE WHEN datediff(day, ";
	$queryst.="  dateadd(day, cc.A_VENCER, comp.FECHA_EMIS), getdate()) > 0 THEN 'VENCIDO' END ,	comp.TCOMP_IN_C, comp.RG_3685_COMPROBANTE_COMPRAS, ipt.OBSERVACIO , ";
	$queryst.="  CASE WHEN oi.parada = 0 THEN 'GENERAL' ELSE pu.descripcion END ";	
	###$queryst.=" ORDER BY comp.COD_PROVEE, comp.T_COMP, comp.N_COMP, aging desc ";
	$queryst.=" ORDER BY ipt.NOM_PROVEE,  comp.COD_CLASIF  , comp.T_COMP, comp.N_COMP ";
	
	## saqué el sector del orden porque era quedaban desordenados los comprobantes.
	$Std::Config::debugging_digikol->ShowOnDebug(' <br> <br> <br>LISTADO DE COMPROBANTES PENDIENTES -->  ' . $queryst .  " <br>");	
	my $querycomprobantes	= Std::Query->new($conexionbd->conexion());
	$querycomprobantes->querymultiple($queryst);
	my $arreglocomprobantes	= $querycomprobantes->getfilas();		   
	my $cantcomprobantes		= $querycomprobantes->getcantfilas();

	my $listado_html	="";
	if ( $forminput->getfield('salida') eq 'PT')
	{

		$listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"100%\">\n";
		$listado_html .= "<tr>\n";
		
		#==== Header de la Columna Proveedor
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cod_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Proveedor');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Tipo Comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_comp');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Comprobante');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Tipo comp AFIP
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_comp_afip');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Comp.AFIP');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna IdImagen
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_id_imagen');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','IdImagen');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		

		#==== Header de la Columna Fecha Emis
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_emis');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha.Emisión');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Operación
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Operación');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Unidades
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_unidades');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Total en USD');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Pesos
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_tot_pesos');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Total en $');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		#==== Header de la Columna Cotización
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cotizacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Cotización');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Moneda
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_moneda');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Moneda');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();


		#==== Header de la Columna 
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_rubro');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Rubro');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		#==== Header de la Columna 
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cond_pagotc');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','COND_PAGO_TC');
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
		
		
	
		
		#==== Header de la Columna Estado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_avencer');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Dias Venc');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Puerto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_puerto');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Puerto');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Articulo
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_articulo');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Articulo');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Fecha Vto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_vto');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha.Venc');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Estado Pago
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_estado_pag');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Estado Pag');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		if ( $id_sucursal_input eq "1"){

			#==== Header de la Columna cod gasto
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_cod_gasto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Cod Gasto');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();		
		
		}	
		$listado_html .= "</tr>\n";
	}
	my $arreglo_listado; 
	my $ind_ope = 0;
	my $primerfact = 1;
	my $factant = "";
	my $puerto = "";
	my $totalusd 	= 0.00;
	my $totalpesos 	= 0.00;
	
    for (my $x_comprobantes=0; $x_comprobantes<=$cantcomprobantes; $x_comprobantes++)
	 {

		### Me fijo si es el primer registro
		####
		
		
		
		
		if ( $primerfact )
		{
			$totalusd 		+= $arreglocomprobantes->[$x_comprobantes]{'UNIDADES'};
			$totalpesos 	+= $arreglocomprobantes->[$x_comprobantes]{'IMPORTE_TO'};														  
			$primerfact = 0;
			$factant = $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} . '-' . $arreglocomprobantes->[$x_comprobantes]{'N_COMP'} ;
			
		}
		if ( $factant ne $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} . '-' . $arreglocomprobantes->[$x_comprobantes]{'N_COMP'} )
		{
			$totalusd 		+= $arreglocomprobantes->[$x_comprobantes]{'UNIDADES'};
			$totalpesos 	+= $arreglocomprobantes->[$x_comprobantes]{'IMPORTE_TO'};
			
			# Obtengo la operacion 
			my $operacionaux = Ope::Operacion->new($conexionbd->conexion());
			$operacionaux->getIdfromNroExterno($arreglocomprobantes->[$x_comprobantes-1]{'COD_CLASIF'});
		
			if ( ($arreglocomprobantes->[$x_comprobantes-1]{'TCOMP_IN_C'} ne 'FS') && $operacionaux->getProperty('id_operacion') )
			{
				$puerto = $operacionaux->getListaPuertos();
			} 
		
			if ( $forminput->getfield('salida') eq 'EX')
			{
						$arreglo_listado->[$ind_ope]{'NOM_PROVEE'}	 	= $arreglocomprobantes->[$x_comprobantes-1]{'NOM_PROVEE'};
						$arreglo_listado->[$ind_ope]{'COD_PROVEE'}		= $arreglocomprobantes->[$x_comprobantes-1]{'COD_PROVEE'};
						$arreglo_listado->[$ind_ope]{'T_COMP'} 				= $arreglocomprobantes->[$x_comprobantes-1]{'T_COMP'};
						$arreglo_listado->[$ind_ope]{'N_COMP'} 			= $arreglocomprobantes->[$x_comprobantes-1]{'N_COMP'};
						$arreglo_listado->[$ind_ope]{'COMP_AFIP'} 		= $arreglocomprobantes->[$x_comprobantes-1]{'COMP_AFIP'};
						$arreglo_listado->[$ind_ope]{'LEYENDA'}			= $arreglocomprobantes->[$x_comprobantes-1]{'LEYENDA'};
						$arreglo_listado->[$ind_ope]{'FECHA_EMIS'}		= $arreglocomprobantes->[$x_comprobantes-1]{'FECHA_EMIS'};
						$arreglo_listado->[$ind_ope]{'fecha_vto'}			= $arreglocomprobantes->[$x_comprobantes-1]{'fecha_vto'};
						$arreglo_listado->[$ind_ope]{'Estado_pag'}		= $arreglocomprobantes->[$x_comprobantes-1]{'Estado_pag'};
						$arreglo_listado->[$ind_ope]{'COD_CLASIF'}		= $arreglocomprobantes->[$x_comprobantes-1]{'COD_CLASIF'};
						$arreglo_listado->[$ind_ope]{'buque'}				= $arreglocomprobantes->[$x_comprobantes-1]{'buque'};
						$arreglo_listado->[$ind_ope]{'Estado_Aut'}			= $arreglocomprobantes->[$x_comprobantes-1]{'Estado_Aut'};
						$arreglo_listado->[$ind_ope]{'DESC_RUBRO'}		= $arreglocomprobantes->[$x_comprobantes-1]{'DESC_RUBRO'};
						$arreglo_listado->[$ind_ope]{'A_VENCER'}			= $arreglocomprobantes->[$x_comprobantes-1]{'A_VENCER'};
						$arreglo_listado->[$ind_ope]{'COND_PAGO_TC'}	= $arreglocomprobantes->[$x_comprobantes-1]{'COND_PAGO_TC'};
						$arreglo_listado->[$ind_ope]{'PUERTO'}				= $puerto;
						$arreglo_listado->[$ind_ope]{'tipo'}					=$arreglocomprobantes->[$x_comprobantes-1]{'tipo'};
						$arreglo_listado->[$ind_ope]{'UNIDADES'}			=$arreglocomprobantes->[$x_comprobantes-1]{'UNIDADES'};
						$arreglo_listado->[$ind_ope]{'IMPORTE_TO'}		=$arreglocomprobantes->[$x_comprobantes-1]{'IMPORTE_TO'};
						$arreglo_listado->[$ind_ope]{'COTIZACION'}		=$arreglocomprobantes->[$x_comprobantes-1]{'COTIZACION'};
						$arreglo_listado->[$ind_ope]{'MONEDA'}				=$arreglocomprobantes->[$x_comprobantes-1]{'MONEDA'};
						
						if ( $id_sucursal_input eq "1"){
							$arreglo_listado->[$ind_ope]{'COD_GASTO'}		 = $operacionaux->getProperty('cofco');
						}			  
						$ind_ope++;
			}else 
			{
				$listado_html .= "<tr>\n";
		
				#==== Detalle de la Columna Nombre Proveedor
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','nombre_provee_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes-1]{'NOM_PROVEE'} . "( ". 
											$arreglocomprobantes->[$x_comprobantes-1]{'COD_PROVEE'} . ")" );
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				#==== Detalle de la Columna Tipo
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','tipo_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes-1]{'T_COMP'} . "." .
											$arreglocomprobantes->[$x_comprobantes-1]{'N_COMP'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna comp afip
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','comp_afip_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes-1]{'COMP_AFIP'});
				my $atributos=undef;
				$atributos->{'width'}="10%";
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Nro.
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','leyenda_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes-1]{'LEYENDA'});
				my $atributos=undef;
				$atributos->{'width'}="10%";
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Nro.
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fecha_emis_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes-1]{'FECHA_EMIS'});
				my $atributos=undef;
				$atributos->{'width'}="10%";
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				
				#==== Detalle de la Columna Operacion
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','operacio_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes-1]{'COD_CLASIF'} . '-' . $arreglocomprobantes->[$x_comprobantes-1]{'buque'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Unidades
				my $content="";
				my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes-1]{'UNIDADES'});
				$content=$numero->FormatoNumero('MONEDA');
			
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','unidades_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Unidades
				my $content="";
				my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes-1]{'IMPORTE_TO'});
				$content=$numero->FormatoNumero('MONEDA');
			
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','importeto_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				
				#==== Detalle de la Columna Cotización
				my $content="";
				my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes-1]{'COTIZACION'});
				$content=$numero->FormatoNumero('MONEDA',3);
				
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cotizacion_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Moneda
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','moneda_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes-1]{'MONEDA'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Rubro
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','rubro_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes-1]{'DESC_RUBRO'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Cond Pago TC
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cond_pago_tc' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes-1]{'COND_PAGO_TC'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Operacion
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','estado_aut_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes-1]{'Estado_Aut'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Operacion
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','dias_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes-1]{'A_VENCER'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				
				#==== Detalle de la Columna Puerto
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','puerto_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $puerto);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Articulo
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','item_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes-1]{'tipo'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				
				#==== Detalle de la Columna fecha vto
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fecha_vto_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes-1]{'fecha_vto'});
				my $atributos=undef;
				$atributos->{'width'}="10%";
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Nro.
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','estado_pag_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes-1]{'Estado_pag'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				if ( $id_sucursal_input eq "1"){

				#==== Detalle de la Cofco
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','cod_gasto' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
					$tag->setproperty('content',$operacionaux->getProperty('cofco'));
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
				}	
				$listado_html .= "</tr>\n";
			} ## Fin impresión en pantalla.
			$factant = $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} . '-' . $arreglocomprobantes->[$x_comprobantes]{'N_COMP'};
			$puerto =  $arreglocomprobantes->[$x_comprobantes]{'puerto'};
		} 
		else 
		{
			$puerto .= " " . $arreglocomprobantes->[$x_comprobantes]{'puerto'};
		}
		
	 } ## For de comprobantes.

    $listado_html .= "<tr>\n";
	my $estilofoo	= "";
	
	my $numero = Number::Format->new(	-thousands_sep   => '.',
											-decimal_point   => ','	,
											-decimal_fill	 => 1,
											-decimal_digits => 2);
	
	#==== Detalle de la Columna Nro
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','nomprovee_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content', 'Total General');
	my $atributos=undef; 
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tipo_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content', '');
	my $atributos=undef; 
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tipo_comp_afip_ fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content', '');
	my $atributos=undef; 
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fecemis_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content', '');
	my $atributos=undef; 
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','leyenda_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content', '');
	my $atributos=undef; 
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fecvenc_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content', '');
	my $atributos=undef; 
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $content="";
	my $numero = Std::Numero->new($totalusd);
	$content=$numero->FormatoNumero('MONEDA');
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','totalusd_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content', $content);
	my $atributos=undef; 
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	if ( $totalusd >= 0)
		{ $estilofoo = $Std::Theme::EstiloCeldaTituloNumero;}
	else	
		{ $estilofoo = $Std::Theme::EstiloCeldaNumeroRojo;}

	my $content="";
	my $numero = Std::Numero->new($totalpesos);
	$content=$numero->FormatoNumero('MONEDA');
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','totalpesos_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content', $content);
	my $atributos=undef; 
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	if ( $totalpesos >= 0)
		{ $estilofoo = $Std::Theme::EstiloCeldaTituloNumero;}
	else	
		{ $estilofoo = $Std::Theme::EstiloCeldaNumeroRojo;}
	
		my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','moneda_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content', '');
	my $atributos=undef; 
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','cotiz_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content', '');
	my $atributos=undef; 
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','estado_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content', '');
	my $atributos=undef; 
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','oper_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content', '');
	my $atributos=undef; 
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','estadoaut_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content', '');
	my $atributos=undef; 
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','diasvenc_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content', '');
	my $atributos=undef; 
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','puerto_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content', '');
	my $atributos=undef; 
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','articulo_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content', '');
	my $atributos=undef; 
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	
	
	
		my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','rubro_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content', '');
	my $atributos=undef; 
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
		my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','condpago_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content', '');
	my $atributos=undef; 
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
		if ( $id_sucursal_input eq "1"){
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','condpago_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content', '');
		my $atributos=undef; 
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}
	
	if ($cantcomprobantes == 0)
		{$pantalla = "No hay comprobantes.";}
	else
		{
			if ( $forminput->getfield('salida') eq 'EX' ) {
				$pantalla = imprimoListadoCompPendExcel($arreglo_listado, $ind_ope, $totalusd, $totalpesos);
			}else{	
				$listado_html .= "</table>\n";
				$pantalla = $listado_html;
			}
		}	

	return $pantalla;
}

sub imprimoListadoCompPendExcel {

	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	my $totalusd				= shift;
	my $totalpesos			= shift;
	
        
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "ComprobantesPendientesConPuerto_" . $$ . ".xlsx";
	open F_LOG, "> ../../log/ComprobantesPendientesConPuerto_.log ";
	
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;
	
	my $workbook  = Excel::Writer::XLSX->new($archivo);
	my $worksheet = $workbook->add_worksheet();

	
	
	$worksheet->set_column(0, 0, 12); # Codigo provee
	$worksheet->set_column(1, 1, 30); # nombre
	$worksheet->set_column(2, 2, 7);
	$worksheet->set_column(3, 3, 16); #n_COMP
	$worksheet->set_column(4, 4, 12); #tipo comp AFIP
	$worksheet->set_column(5, 5, 12); #Leyenda
	$worksheet->set_column(6, 6, 12); #fecha_emis
	$worksheet->set_column(7, 7, 8); # ope
	$worksheet->set_column(8, 8, 25); # buque
	$worksheet->set_column(9, 9, 12); #Unidades
	$worksheet->set_column(10, 10, 20); # Importe to
	$worksheet->set_column(11,11, 6); #Cotiz 
	$worksheet->set_column(12,12, 9); # Moneda
	$worksheet->set_column(13, 13, 18); #Rubro 
	$worksheet->set_column(14, 14, 40); #Cond Pago TC
	$worksheet->set_column(15, 15, 10); #Estado
	$worksheet->set_column(16, 16, 8); #dias a vencer
	$worksheet->set_column(17, 17, 50); #Puerto 
	$worksheet->set_column(18,18, 30); # Articulo 
	$worksheet->set_column(19, 19, 12); #fecha_vto
	$worksheet->set_column(20, 20, 12); # Estado_pag
	
	if ( $id_sucursal_input eq "1"){
		$worksheet->set_column(21, 21, 12); # Cofco
	}
	
		
	# Agrego el Encabezado
	# Create a format for the column headings
	my $header = $workbook->add_format();
	$header->set_bold();
	$header->set_size(12);
	$header->set_border(2);
	$header->set_border_color('black');
	$header->set_bg_color('silver');
	
	# Create a format for the stock price
	my $f_price_head_red = $workbook->add_format();
	$f_price_head_red->set_bold();
	$f_price_head_red->set_size(12);
	$f_price_head_red->set_align('right');
	$f_price_head_red->set_num_format('#,##0.00');
	$f_price_head_red->set_border(2);
	$f_price_head_red->set_border_color('black');
	$f_price_head_red->set_bg_color('silver');
	$f_price_head_red->set_bg_color('red');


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
		
		$worksheet->write($head_line, 0, 'COD_PROVEE', 		$header);
		$worksheet->write($head_line, 1, 'NOMBRE PROVEE', 	$header);
	   	$worksheet->write($head_line, 2, 'T_COMP',			$header);
		$worksheet->write($head_line, 3, 'N_COMP' , 		$header);
		$worksheet->write($head_line, 4, 'COMP_AFIP' , 		$header);
		$worksheet->write($head_line, 5, 'ID_IMAGEN' , 		$header);
		$worksheet->write($head_line, 6, 'FECHA_EMIS' , 	$header);
		$worksheet->write($head_line, 7, 'OPERACION', 		$header);
		$worksheet->write($head_line, 8, 'BUQUE', 			$header);
		$worksheet->write($head_line, 9, 'IMP USD',			$f_price_head);	
		$worksheet->write($head_line, 10, 'IMP. $$',		$f_price_head);		
		$worksheet->write($head_line, 11, 'COTIZ',			$f_price_head);	
		$worksheet->write($head_line, 12, 'MONEDA',			$header);	
		$worksheet->write($head_line, 13, 'RUBRO',			$header);	
		$worksheet->write($head_line, 14, 'COND PAGO TC',	$header);			
		$worksheet->write($head_line, 15, 'ESTADO', 		$header);
		$worksheet->write($head_line, 16, 'A VENCER', 		$header);
		$worksheet->write($head_line, 17, 'PUERTO',			$header);	
		$worksheet->write($head_line, 18, 'TIPO',			$header);		
		$worksheet->write($head_line, 19, 'FECHA_VTO' , 	$header);
		$worksheet->write($head_line, 20, 'ESTADO PAG' , 	$header);
	    
		if ( $id_sucursal_input eq "1"){
			$worksheet->write($head_line, 21, 'COFCO' , 	$header);
		}												 
	my $rec_line = $head_line + 1;	
	my $moneda = ""; 
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		# Armo Linea
		
		$worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'COD_PROVEE'}, 	$f_text);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'NOM_PROVEE'} , 	$f_text);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'T_COMP'}, 	  	$f_text);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'N_COMP'},    	$f_text);
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'COMP_AFIP'},  	$f_text);
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'LEYENDA'},  	$f_text);
		$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'FECHA_EMIS'},  	$f_date);
		$worksheet->write($rec_line, 7, $arreglo_listado->[$x_operaciones]{'COD_CLASIF'},  	$f_text);
		$worksheet->write($rec_line, 8, $arreglo_listado->[$x_operaciones]{'buque'},  		$f_text);
		$worksheet->write($rec_line, 9, $arreglo_listado->[$x_operaciones]{'UNIDADES'}, 	$f_price); 
		$worksheet->write($rec_line, 10, $arreglo_listado->[$x_operaciones]{'IMPORTE_TO'}, 	$f_price); 
		$worksheet->write($rec_line, 11, $arreglo_listado->[$x_operaciones]{'COTIZACION'}, 	$f_price);
		$worksheet->write($rec_line, 12, $arreglo_listado->[$x_operaciones]{'MONEDA'}, 		$f_text); 		
		$worksheet->write($rec_line, 13, $arreglo_listado->[$x_operaciones]{'DESC_RUBRO'}, 	$f_text); 
		$worksheet->write($rec_line, 14, $arreglo_listado->[$x_operaciones]{'COND_PAGO_TC'},$f_text); 
		$worksheet->write($rec_line, 15, $arreglo_listado->[$x_operaciones]{'Estado_Aut'},  $f_text);
		$worksheet->write($rec_line, 16, $arreglo_listado->[$x_operaciones]{'A_VENCER'},  	$f_text);
		$worksheet->write($rec_line, 17, $arreglo_listado->[$x_operaciones]{'PUERTO'},   	$f_text); 
		$worksheet->write($rec_line, 18, $arreglo_listado->[$x_operaciones]{'tipo'},		$f_text); 
		$worksheet->write($rec_line, 19, $arreglo_listado->[$x_operaciones]{'fecha_vto'},  	$f_date);
		$worksheet->write($rec_line, 20, $arreglo_listado->[$x_operaciones]{'Estado_pag'},  $f_text);
	
		if ( $id_sucursal_input eq "1"){
			$worksheet->write($rec_line, 21, $arreglo_listado->[$x_operaciones]{'COD_GASTO'},  		$f_text);
		}
		
	
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
		
		my $format_price_head = "";    
		$worksheet->write($rec_line, 0, 'Total General ' , 	$header);
		if ( $totalusd >= 0 )
			{ $format_price_head = $f_price_head;}	
		else 	
			{ $format_price_head = $f_price_head_red;}
		$worksheet->write($rec_line, 1, ' ' , 	$header);
		$worksheet->write($rec_line, 2, ' ' , 	$header);
		$worksheet->write($rec_line, 3, ' ' , 	$header);
		$worksheet->write($rec_line, 4, ' ' , 	$header);
		$worksheet->write($rec_line, 5, ' ' , 	$header);
		$worksheet->write($rec_line, 6, ' ' , 	$header);
		$worksheet->write($rec_line, 7, ' ' , 	$header);
		$worksheet->write($rec_line, 8, ' ' , 	$header);
		$worksheet->write($rec_line, 9,	$totalusd, 		$format_price_head);
		
		
		if ( $totalpesos >= 0 )
			{ $format_price_head = $f_price_head;}
		else 	
			{ $format_price_head = $f_price_head_red;}
		$worksheet->write($rec_line, 10, $totalpesos, 		$format_price_head);
		$worksheet->write($rec_line, 11, ' ' , 	$header);
		$worksheet->write($rec_line, 12, ' ' , 	$header);
		$worksheet->write($rec_line, 13, ' ' , 	$header);
		$worksheet->write($rec_line, 14, ' ' , 	$header);
		$worksheet->write($rec_line, 15, ' ' , 	$header);	
		
		$worksheet->write($rec_line, 16, ' ' , 	$header);
		$worksheet->write($rec_line, 17, ' ' , 	$header);
		$worksheet->write($rec_line, 18, ' ' , 	$header);	    
		$worksheet->write($rec_line, 19, ' ' , 	$header);
		$worksheet->write($rec_line, 20, ' ' , 	$header);    
		$worksheet->write($rec_line, 21, ' ' , 	$header);    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución pag_liscomppendientes.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;

}

sub ArmoQueryRangoFechas {
	my $opcion_rango = shift;
	
	my $result = "";
	
	if ( $opcion_rango eq 1 )
	{
		#mayor a 7 Días
		$result = " AND DATEDIFF(DAY,comp.FECHA_EMIS, GETDATE()) > 7 ";
	} elsif ( $opcion_rango eq 2 )	
		{
			#mayor a 21 Días
			$result = " AND DATEDIFF(DAY,comp.FECHA_EMIS, GETDATE()) > 21 ";
	} elsif ( $opcion_rango eq 3 )	
		{
			#mayor a 28 Días
			$result = " AND DATEDIFF(DAY,comp.FECHA_EMIS, GETDATE()) > 28 ";
	} elsif ( $opcion_rango eq 4 )	
		{
			#mayor a 90 Días
			$result = " AND DATEDIFF(DAY,comp.FECHA_EMIS, GETDATE()) > 90 ";
		}
		
	return $result;	
}




sub ArmoComboComprobantes {
	my $combotipo= Std::ComboOpciones->new('tipocomp',''); 

	$combotipo->addopcion(' ','Todas');
	$combotipo->addopcion('FAC','Facturas');
	$combotipo->addopcion('N/C','Notas de Crédito');
	
	return $combotipo;
}

sub ArmoComboRangoFechas {
	my $combotipo= Std::ComboOpciones->new('fecha_rango',''); 

	
	$combotipo->addopcion('0','Sin rango');
	$combotipo->addopcion('1','mayor a 7 días');
	$combotipo->addopcion('2','mayor a 21 días');
	$combotipo->addopcion('3','mayor a 28 días');
	$combotipo->addopcion('4','mayor a 90 días');
	
	return $combotipo;
}



sub armoboton {
	my $txtdelboton = shift;
	my $accionespecial = shift;
	
	my $botoncompleto;
	
	if ($accionespecial eq 'BACK')
		{$botoncompleto="<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";}
	elsif ($accionespecial eq 'CLOSE')
		{$botoncompleto="<input type=\"button\" onclick=\"javascript:window.close()\" name=\"boton\" value=\"Cerrar\" class=\"botonform\">";}
	else
		{$botoncompleto="<input type=\"submit\" name=\"boton\" value=\"$txtdelboton\" class=\"botonform\">";}
	
	return $botoncompleto;
}


1;
