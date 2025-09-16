#!C:\perl\bin\perl.exe 
##############################################################################
# Modify by : Luciano Salvoni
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

my $id_programa="liscompcreditos";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $action				= $param->getparam("action");
my $tipo_input			= $param->getparam("tipo");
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
			
			$tempform->setruta($Pag::Config::formfiltroscashflow);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			
			
					
			#==== Sucursal y Proveedor
			$Std::Config::debugging_digikol->ShowOnDebug('filtros sucursal : ' . $id_sucursal_input . '<br>');
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal_input); 
			($camposform->{'id_sucursal'},$camposform->{'proveedor'},
				$camposform->{'script_combos'}, $varonload)= $sucursal_aux->armoComboSucursalesProveedores(
															7
															,$forminput->getfield('proveedor'),
															'id_sucursal', 'proveedor', 
															'pag_cashflow', 
															$usuario->getProperty('id_usuario'));
															
			
			
			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar ');
			$camposform->{'boton'} 	= $campoaux->gethtml();


			my $v_combo_salida		= &armocombosalida('salida',    $forminput->getfield('salida'));
			$camposform->{'salida'}    		= $v_combo_salida->gethtml();
			
			
			$camposform->{'action_form'}	= $Pag::Config::cgiliscashflow . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
	}
	elsif ($action eq "listar")
		
			{
			
			$Std::Config::debugging_digikol->ShowOnDebug('En listar - sucursal : ' . $forminput->getfield('id_sucursal') . '<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('En listar - proveedor : ' . $forminput->getfield('proveedor') . '<br>');
			
			if ( $id_sucursal_input eq "1" || $id_sucursal_input eq "7")
			{
				my $resultado =&listoProformas($id_sucursal_input);	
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
	$mensaje->settitulo('Listado de Cashflow Operaciones');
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
	}
   return $nextaction, $txt_errores;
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

sub listoProformas {

	my $id_sucursal	= shift;
	
	my $pantalla = ""; 
	my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal);

	
	my 	$queryst = " SELECT ioc.id_operacion, ioc.nro_ext_operacion, pu.descripcion as puerto, ii.descripcion as item , 
							p.cod_provee, p.NOM_PROVEE, p.observacio as tipocotiz, cc.A_VENCER as dias_a_vencer,  sum(precio_total_real) as importe_USD
					 FROM isa_operaciones_cab ioc, isa_operaciones_evolucion ioe, isa_operaciones_items ioi, isa_items ii,
							isa_operaciones_puertos iop, isa_puertos pu, " . 
							$sucursal_aux->getProperty('dblink') . $Tango::Config::tablaproveedores ." p, " .
							$sucursal_aux->getProperty('dblink') . $Tango::Config::tablacondcompra . "  cc 
					 WHERE ioc.id_sucursal = " . $id_sucursal . "
						AND ioc.id_operacion = ioe.id_operacion
						AND ioe.fecha = ( SELECT max(fecha) FROM isa_operaciones_evolucion ioe1 WHERE ioe1.id_operacion = ioc.id_operacion)
						AND ioe.id_estado not in  ('CE','BO', 'DE', 'PR') 	
						AND ioc.id_operacion = ioi.id_operacion
						AND ioi.id_proveedor = p.ID_CPA01
						AND p.COND_COMPR = cc.COD_CONDIC
						AND ioi.id_item = ii.id_item
						AND ii.id_sucursal = ioc.id_sucursal
						AND ioi.id_operacion = iop.id_operacion
						AND ioi.parada = iop.parada
						AND iop.id_puerto = pu.id_puerto
						AND ioc.nro_ext_operacion like '%24' ";
					 
	 if ($forminput->getfield('proveedor') ne "" and $forminput->getfield('proveedor') ne "0")
	 {
		 $queryst.="  AND p.id_cpa01 = '" . $forminput->getfield('proveedor') . "' ";
	 }

	 # if ($forminput->getfield('proveedor') ne "" and $forminput->getfield('proveedor') ne "0")
	 # {
		 # $queryst.="  AND p.id_cpa01 = '" . $forminput->getfield('proveedor') . "' ";
	 # }
       
	$queryst.="	GROUP BY ioc.id_operacion, ioc.nro_ext_operacion, pu.descripcion, ii.descripcion, p.cod_provee, p.NOM_PROVEE , p.observacio, cc.A_VENCER
				ORDER BY ioc.id_operacion ";

	$Std::Config::debugging_digikol->ShowOnDebug(' <br> <br> <br>LISTADO DE PROFORMAS -->  ' . $queryst .  " <br>");	
	my $querycomprobantes		= Std::Query->new($conexionbd->conexion());
	$querycomprobantes->querymultiple($queryst);
	my $arreglocomprobantes		= $querycomprobantes->getfilas();		   
	my $cantcomprobantes		= $querycomprobantes->getcantfilas();

	my $listado_html	="";
	if ( $forminput->getfield('salida') eq 'PT')
	{

		$listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"100%\">\n";
		$listado_html .= "<tr>\n";
		
		#==== Headers
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nroope');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','NRO. OPERACION');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_puerto');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','PUERTO');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_part');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','FECHA_SAL');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_servicio');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','SERVICIO');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();


		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cod_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','PROVEEDOR');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_tipocotiz');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','TIPO COTIZ');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_dvencer');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','DIAS_VENCER');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();


		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_monto_usd');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','MONTO USD');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		$listado_html .= "</tr>\n";
	}
	my $arreglo_listado; 
	my $ind = 0;
	my $ope_ant = "";
	my $operacion_aux;
	my $fecha_zarpada = "";
	my $tot_monto_usd = 0.00;
	##my $primerfact = 1;
	##my $factant = "";
	##my $totalusd 	= 0.00;
	##my $totalpesos 	= 0.00;
	
	if (  $forminput->getfield('salida') eq 'PT')
	{
	
		for (my $x_comprobantes=0; $x_comprobantes<$cantcomprobantes; $x_comprobantes++)
		{

			$listado_html .= "<tr>\n";
		
			if ( $ope_ant ne $arreglocomprobantes->[$x_comprobantes]{'id_operacion'} )
			{
				## busco fecha de partida de la operacion
				$operacion_aux = Ope::Operacion->new($conexionbd->conexion(),$arreglocomprobantes->[$x_comprobantes]{'id_operacion'});
				$fecha_zarpada = $operacion_aux->getFechaPartida();
				$ope_ant = $arreglocomprobantes->[$x_comprobantes]{'id_operacion'}; 
			}	
		
			#==== Detalle de laa Columnaa
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','nroope' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'nro_ext_operacion'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'puerto'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fechazarpada' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$fecha_zarpada);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','item' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'item'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cod_provee' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'NOM_PROVEE'} . ' (' . $arreglocomprobantes->[$x_comprobantes]{'cod_provee'} . ') ');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tipocotiz_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'tipocotiz'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','dias_a_vencer_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
			$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'dias_a_vencer'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
					
			my $content="";
			$tot_monto_usd = $tot_monto_usd + $arreglocomprobantes->[$x_comprobantes]{'importe_USD'};
			my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'importe_USD'});
			$content=$numero->FormatoNumero('MONEDA');
					
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','UNIDADES' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				
			
			$listado_html .= "</tr>\n";
			
		 } ## For de comprobantes.
		 
		
		$listado_html .= "<tr>\n";
		my $estilofoo	= "";
		
		my $numero = Number::Format->new(	-thousands_sep   => '.',
												-decimal_point   => ','	,
												-decimal_fill	 => 1,
												-decimal_digits => 2);
		
		#==== Headers
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_total_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_n_comp_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cod_provee_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_provee_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cuit_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','usd_fin');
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
		$tag->setproperty('name','pesos_fin');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content', $tot_monto_usd);
		my $atributos=undef; 
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}
	
	if ($cantcomprobantes == 0)
		{$pantalla = "No hay comprobantes.";}
	else
		{
			if ( $forminput->getfield('salida') eq 'EX' ) {
				$pantalla = imprimoListadoCompCredExcel($arreglocomprobantes, $cantcomprobantes);
			}else{	
				$listado_html .= "</table>\n";
				$pantalla = $listado_html;
			}
		}	

	return $pantalla;
}

sub imprimoListadoCompCredExcel {

	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
##	my $totalusd		= shift;
##	my $totalpesos		= shift;
	
        
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "cashflow_" . $$ . ".xlsx";
	open F_LOG, "> ../../log/cashflow_.log ";
	
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;
	
	my $workbook  = Excel::Writer::XLSX->new($archivo);
	my $worksheet = $workbook->add_worksheet();

	
	
	$worksheet->set_column(0, 0, 8); 	# NRO_OPE	 					
	$worksheet->set_column(1, 1, 20); 	# PUERTO						
	$worksheet->set_column(2, 2, 12);  	# ZAPADA 					
	$worksheet->set_column(3, 3, 60); 	# ITEM 					
	$worksheet->set_column(4, 4, 80);	# PROVEEDOR						
	$worksheet->set_column(5, 5, 20); 	# TIPO COTIZACION					
	$worksheet->set_column(6, 6, 10); 	# DIAS			
	$worksheet->set_column(7, 7, 15); 	# IMPORTE usd					
		
	
		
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
		
	$worksheet->write($head_line, 0,  'NRO_OPERACION',		$header);
	$worksheet->write($head_line, 1,  'PUERTO',				$header);
	$worksheet->write($head_line, 2,  'FECHA ZARPADA',		$f_price_head);
	$worksheet->write($head_line, 3,  'SERVICIO',			$header);
	$worksheet->write($head_line, 4,  'PROVEEDOR',			$header);
	$worksheet->write($head_line, 5,  'TIPO COTIZ',			$header);
	$worksheet->write($head_line, 6,  'DIAS X VENCER',		$header);
	$worksheet->write($head_line, 7,  'MONTO_USD',			$header);
	

		
	my $rec_line = $head_line + 1;	
	my $moneda = ""; 
	my $ope_ant = "";
	my $operacion_aux; 
	my $fecha_zarpada = '';
	
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		# Armo Linea
		if ( $ope_ant ne $arreglo_listado->[$x_operaciones]{'id_operacion'} )
			{
				## busco fecha de partida de la operacion
				$operacion_aux = Ope::Operacion->new($conexionbd->conexion(),$arreglo_listado->[$x_operaciones]{'id_operacion'});
				$fecha_zarpada = $operacion_aux->getFechaPartida();
				$ope_ant = $arreglo_listado->[$x_operaciones]{'id_operacion'}; 
			}
			
		$worksheet->write($rec_line, 0,  $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'},	 			$f_text);
		$worksheet->write($rec_line, 1,  $arreglo_listado->[$x_operaciones]{'puerto'},							$f_text);
		$worksheet->write($rec_line, 2,  $fecha_zarpada,			 											$f_text);
		$worksheet->write($rec_line, 3,  $arreglo_listado->[$x_operaciones]{'item'} ,							$f_text);
		$worksheet->write($rec_line, 4,  $arreglo_listado->[$x_operaciones]{'NOM_PROVEE'} . '(' .  $arreglo_listado->[$x_operaciones]{'cod_provee'} . ') ',	$f_text);
		$worksheet->write($rec_line, 5,  $arreglo_listado->[$x_operaciones]{'tipocotiz'},						$f_text);
		$worksheet->write($rec_line, 6,  $arreglo_listado->[$x_operaciones]{'dias_a_vencer'},					$f_text);
		$worksheet->write($rec_line, 7,  $arreglo_listado->[$x_operaciones]{'importe_USD'},						$f_price);
	
			
	
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
		
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución pag_liscompCPA.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;

}



sub ArmoComboComprobantes {
	my $combotipo= Std::ComboOpciones->new('tipocomp',''); 

	$combotipo->addopcion(' ','Todas');
	$combotipo->addopcion('FAC','Facturas');
	$combotipo->addopcion('N/C','Notas de Crédito');
	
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
