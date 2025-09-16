#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Tango::Config;
use Tango::OC;
use Tango::Factura;
use Tango::NC;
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
use Ope::Sucursal;
use Tango::Preliquidacion;
use Spreadsheet::WriteExcel;
use Excel::Writer::XLSX;
use MIME::QuotedPrint;
use MIME::Base64;
use Std::HTMLObject;
use Pag::Config;
use File::Copy;
use Number::Format;
use Date::Simple('date','today','ymd');


my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="listransferencias";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $action				= $param->getparam("action");
my $tipo_input			= $param->getparam("tipo");
my $tipocomp_input		= $param->getparam("tipocomp");
my $nro_input			= $param->getparam("nro");
my $linea_input			= $param->getparam("linea");
my $tipocomp_pago       = $param->getparam("tipocomp_pago");

if (!($action))
	{$action = "filtros";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";
my $varonload = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action, $forminput);
 $Std::Config::debugging_digikol->ShowOnDebug('Accion: ' . $action . '<br>');
 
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
			my $tempform = Std::Template->new();
			
			
			$tempform->setruta($Pag::Config::formlistrans1);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			
			
			# my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),
										# $forminput->getfield('id_sucursal')); 
		
			# my $v_sucursal	= Std::ComboTabla->new($conexionbd->conexion(),'id_sucursal', 'isa_sucursales' , 'id_sucursal' , 
																						# 'nombre_sucursal', $forminput->getfield('id_sucursal')
																						# ,'','', 'Y');
			# $camposform->{'id_sucursal'}= $v_sucursal->getdescripcion(0);	
			
			# #==== Campo hidden sucursal
			# my $tag = Std::HTMLObject->new();	
			# $tag->setproperty('tipo','hidden');
			# $tag->setproperty('name','h_id_sucursal');
			# $tag->setproperty('value', $v_sucursal->getcodigo(0));
			# my $atributos=undef;
			# $tag->setproperty('atributos',$atributos);
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion()); 
			#==== Campo sucursal
			($camposform->{'id_sucursal'},$camposform->{'proveedor'},$camposform->{'script_combos'})= 
										$sucursal_aux->armoComboSucursalesProveedores($forminput->getfield('id_sucursal'),
										$forminput->getfield('proveedor'),
										'id_sucursal', 
										'proveedor', 
										'filtrostrans',
										$usuario->getProperty('id_usuario'));
		
			#==== Entrada al Puerto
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
			$camposform->{'fecha_desde'}	= $campoaux->gethtml() ;
			
			#==== Entrada al Puerto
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
			
			my $op = Tango::OP->new($conexionbd->conexion());

			$op->setProperty('id_sucursal',1);
			my $arregloFormaPago;
			my $cantFormaPago= 0;
		
			($arregloFormaPago, $cantFormaPago) = $op->getCuentasBanco();
			my $v_txtJavaScript 	= "";
			($camposform->{'banco'}, $camposform->{'chequera'} , $v_txtJavaScript) = &ArmoComboFormasDePago( 
												1
												, 'banco'
												, 'chequera'
												, $arregloFormaPago
												, $cantFormaPago
												, $op
												);
	
			
			my $v_salida	= &armocombosalida('cb_salida');
			$camposform->{'cb_salida'}= $v_salida->gethtml() . " " .  $v_txtJavaScript ;
					

			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value',' Siguiente');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Pag::Config::cgilistransferencias . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
		}		
	elsif ($action eq "listar")
		{		
			my $validaciones="";
			my $l_sucursal 		= $forminput->getfield('id_sucursal');
			my $l_proveedor		= $forminput->getfield('proveedor');
			my $l_fecha_desde	= $forminput->getfield('fecha_desde');
			my $l_fecha_hasta	= $forminput->getfield('fecha_hasta');
			my $l_banco			= $forminput->getfield('banco');
			my $l_chequera		= $forminput->getfield('chequera');
			my $l_salida		= $forminput->getfield('cb_salida');
			
			my $proveedoraux	= "";
			my $txt_errores		= "";
			my $cantcomprobantes = 0;
			my $resultado		= "";
			my $cotiz_propon	= 0.00;
			
			(my $cod_cuenta, my $banco_cta_mon) = split('_', $l_banco );	
			(my $chequera, my $proxnro, my $importech, my $fechaCheq) = split('_', $l_chequera); 
			$Std::Config::debugging_digikol->ShowOnDebug('pag_lisTransferencias.cgi --> chequera: ' . $chequera . ' <br>');
				
			my $fechaaux_desde ;
			my $fechaaux_hasta ;
			my $fd_fmt = today() - 7;
			my $fh_fmt = today();
				
			$Std::Config::debugging_digikol->ShowOnDebug('pag_lisTransferencias.cgi --> fd_fmt 1: ' . $fd_fmt . ' <br>');
			$Std::Config::debugging_digikol->ShowOnDebug('pag_lisTransferencias.cgi --> fh_fmt 1: '  . $fh_fmt . ' <br>');
				
			my $fd = 'getdate()-7';
			my $fh = 'getdate()';
			my $fechaaux_fd_fmt = Std::Fecha->new($fd_fmt, "%Y-%m-%d");
			my $fechaaux_fh_fmt = Std::Fecha->new($fh_fmt, "%Y-%m-%d");
			$fd_fmt = $fechaaux_fd_fmt->getFecha();
			$fh_fmt = $fechaaux_fh_fmt->getFecha();
			$Std::Config::debugging_digikol->ShowOnDebug('pag_lisTransferencias.cgi --> fd_fmt 2: ' . $fd_fmt . ' <br>');
			$Std::Config::debugging_digikol->ShowOnDebug('pag_lisTransferencias.cgi --> fh_fmt 2: '  . $fh_fmt . ' <br>');
			
			if ( $l_sucursal eq 1)
			{
				if ( $l_fecha_desde )
				{ 
						$fechaaux_desde = Std::Fecha->new($l_fecha_desde);
						$fd = "'" . $fechaaux_desde->getFecha() . "' ";
						$fd_fmt = $fechaaux_desde->getFecha();
						
				}
				if ( $l_fecha_hasta )
				{ 
					$fechaaux_hasta = Std::Fecha->new($l_fecha_hasta);	
					$fh = "'" . $fechaaux_hasta->getFecha() . "' ";
					$fh_fmt = $fechaaux_hasta->getFecha();
				}

				my $queryprovee	= Std::Query->new($conexionbd->conexion());
			
				my $queryst="";
				$queryst.=" SELECT ";
				$queryst.=" 	prompon ";
				$queryst.=" FROM CompOPFDeTransLiq(" . $fd . " , " . $fh . ") " ;
				
				$Std::Config::debugging_digikol->ShowOnDebug('Query Proveedor Tango : ' . $queryst . '<br>');

				my $query_rec 		= $queryprovee->queryrecord($queryst);
				my $cotiz_propon 	= $query_rec->{'prompon'};
					
					
				my $queryst="";
			
				my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),	$l_sucursal); 
				
				my $fechaaux = Std::Fecha->new();

				$queryst.="	SELECT cp.MON_CTE, c.DESCRIPCIO, c.tipo tipo_cuenta, td.COD_CTA, td.COD_COMP, td.N_COMP, chp.N_CHEQUERA, chp.N_CHEQUE, CANT_MONE, td.MONTO, td.UNIDADES, td.COD_CPA01, ".$fechaaux->getSqlServerSelect('tc.FECHA_EMIS', 'FECHA_EMIS') . ",
									tc.CONCEPTO, tc.COTIZACION, tc.TOTAL_IMPORTE_CTE, tc.TOTAL_IMPORTE_EXT as IMP_USD_CBTE , chp.ORDEN  ";
				$queryst.="	FROM " 	. $sucursal_aux->getProperty('dblink') . "SBA01 c, " 
									. $sucursal_aux->getProperty('dblink') . "SBA04 tc   
											LEFT JOIN " . $sucursal_aux->getProperty('dblink') . "CPA04 cp on ( COD_COMP = T_COMP AND tc.N_COMP = cp.N_COMP ), "
									. $sucursal_aux->getProperty('dblink') . "SBA05 td , " 
									. $sucursal_aux->getProperty('dblink') . "SBA15 chp ";
				$queryst.="	WHERE td.cod_comp in ( 'O/P', 'OPF', 'REV') ";
				$queryst.="		AND td.fecha >=" . $fd . " AND td.fecha <=" . $fh ;
				$queryst.="		AND td.clase in ( 2,4 ) ";
				$queryst.="		AND td.COD_COMP = tc.COD_COMP ";
				$queryst.="		AND td.N_COMP = tc.N_COMP ";
				$queryst.="		AND td.D_H = 'H' ";
				$queryst.="		AND c.COD_CTA = td.COD_CTA ";
				$queryst.="		AND c.FONDO = 1 ";
				$queryst.="		AND  td.COD_COMP = chp.ULT_T_COMP ";
				$queryst.="		AND td.N_COMP = chp.ULT_N_COMP "; 
				$queryst.="		AND td.COD_CTA = chp.CTA_BANCO ";
				if ( $l_proveedor )
				{
					$proveedoraux = Ope::Prestador->new($conexionbd->conexion(), $l_sucursal, $l_proveedor);
					$queryst.="		AND td.COD_CPA01 = '" . $proveedoraux->getProperty('cod_ext_proveedor') . "' ";
				}
				if ( $cod_cuenta )
					 { 	$queryst.="   AND td.COD_CTA = '" . $cod_cuenta . "'  "; }
				if ( $chequera )
					 { 	$queryst.="   AND chp.N_CHEQUERA = '" . $chequera . "'  "; }	 
				$queryst.="  ORDER BY COD_CTA, N_CHEQUERA, N_CHEQUE ";
				
				$Std::Config::debugging_digikol->ShowOnDebug('pag_lisTransferencias.cgi --> consulta OPS: ' . $queryst . ' <br>');
			
				$queryprovee->querymultiple($queryst);
				my $arregloproveedores		= $queryprovee->getfilas();		   
				my $cantproveedores			= $queryprovee->getcantfilas();
		
				( $cantcomprobantes, $resultado ) = &listoTransferencias($arregloproveedores, $cantproveedores, $l_sucursal, $l_salida, $fd_fmt, $fh_fmt, $cotiz_propon);
		
			} else {
				$txt_errores = 'Solo está habilitada ISA_AR';	
			}	
			if ( $cantcomprobantes eq 0  || $txt_errores )
			{
					
					$pantalla = $txt_errores . " ". $resultado;
			} elsif ( $l_salida eq 'EX')
				{
					$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";

			}else{
				my $tempform = Std::Template->new();
				$tempform->setruta($Pag::Config::formlistrans2);
				$tempform->setheaderhtml(0);
		
				my $camposform;
				$camposform->{'txt_errores'} 	= "";
			
				$camposform->{'fechas'}			= $fd_fmt . " al " . $fh_fmt ;
				my $numero3 = Number::Format->new(	-decimal_point   => ',', -decimal_digits => 8);
				$camposform->{'cotiz_propon'}	=  $numero3->format_number($cotiz_propon);
				$camposform->{'tabla'}			= $resultado;

				my $b_volver = "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton_volver\" value=\"Volver\" class=\"botonform\">";
			
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','submit');
				$campoaux->setproperty('name','boton');
				$campoaux->setproperty('value','Volver');
				$camposform->{'boton'} 	=  $b_volver ;

				my $campoaux = Std::HTMLObject->new();
				$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
			
				$tempform->setcampos($camposform);
				$pantalla = $tempform->parsear();
			}	
			
		}
	else
		{ $pantalla = "Acción Inválida";}
		
    #===== ARMO PANTALLA

    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	if ($tipo_input eq "popup")
		{$mensaje->settemplate($Std::Config::templatehelppopup);}
	    	
	$mensaje->setusuario($usuario);
    $mensaje->settitulo('Transferencias');
	$mensaje->setonload($varonload);
	$mensaje->setcuerpo($pantalla);
    $mensaje->mostrar();
   
    return 1;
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

sub getComprobantesdeOP 
{
	my $l_sucursal	= shift;
	my $l_nro		= shift;
	
	my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $l_sucursal);
	my $queryst="";
	
	
	$queryst 	.=" SELECT i.T_COMP_FAC, i.N_COMP_FAC, i.COD_PROVEE, i.T_COMP_CAN, i.N_COMP_CAN, i.IMPORT_CAN, facts.comp_OP ";
	$queryst	.=" FROM " . $sucursal_aux->getProperty('dblink') . "CPA05 i, ";
	$queryst	.=" 	(SELECT T_COMP_FAC, N_COMP_FAC, COD_PROVEE, N_COMP_CAN as comp_OP
							FROM " . $sucursal_aux->getProperty('dblink') . "CPA05 
							WHERE T_COMP_CAN = 'O/P' AND N_COMP_CAN  like '%" . $l_nro . "' 
						) as facts";
	$queryst	.=" WHERE i.T_COMP_FAC	= facts.T_COMP_FAC ";
	$queryst	.=" AND i.N_COMP_FAC	= facts.N_COMP_FAC ";
	$queryst	.=" AND i.COD_PROVEE	= facts.COD_PROVEE";
	$queryst	.=" AND i.T_COMP_CAN not in ( 'DCG', 'DCP' , 'PRO', 'PRC')";
	$queryst	.="  ORDER BY i.N_COMP_FAC, i.COD_PROVEE";

	$Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . ' <br>');
	
	my $querycomprobantes	= Std::Query->new($conexionbd->conexion());
	$querycomprobantes->querymultiple($queryst);
	my $arreglocomprobantes		= $querycomprobantes->getfilas();		   
	my $cantcomprobantes		= $querycomprobantes->getcantfilas();
	
	
	return ($arreglocomprobantes, $cantcomprobantes);

}
 
sub listoComprobantes {
	
	my $l_comprobante	= shift;
	my $l_sucursal		= shift;
	my $l_nro			= shift;
	
	my $pantalla = ""; 
	my $fechaaux = Std::Fecha->new();
	my $operacion_aux= Ope::Operacion->new($conexionbd->conexion());
	
	$Std::Config::debugging_digikol->ShowOnDebug('listoComprobantes --> Sucursal: ' . $l_sucursal 	. ' <br>');
	$Std::Config::debugging_digikol->ShowOnDebug('listoComprobantes --> Nro op: ' 	. $l_nro 		. ' <br>');
	
	(my $arreglocomprobantes, my $cantcomprobantes) = &getComprobantesdeOP($l_sucursal, $l_nro);
	
	$Std::Config::debugging_digikol->ShowOnDebug('listoComprobantes --> Cantcomprobantes: ' 	. $cantcomprobantes 		. ' <br>');
    my $listado_html	="";

    $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width=\"95%\">\n";
    $listado_html .= "<tr>\n";

	#==== Header de la Columna Nro. de Recibo
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_oco');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nro Comprobante');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Nro. de operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Operación');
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

	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

    $listado_html 	.= "</tr>\n";
	my $factant 	= "";
	my $t_comp		= "";
	my $n_comp		= "";
	my $cod_provee	= "";
				
    for (my $x_comprobantes=0; $x_comprobantes<$cantcomprobantes; $x_comprobantes++)
	 {
		$listado_html .= "<tr>\n";
	    
		if ( $factant ne $arreglocomprobantes->[$x_comprobantes]{'N_COMP_FAC'})
		{
			$t_comp 	= $arreglocomprobantes->[$x_comprobantes]{'T_COMP_FAC'};
			$n_comp 	= $arreglocomprobantes->[$x_comprobantes]{'N_COMP_FAC'};
			$factant	= $arreglocomprobantes->[$x_comprobantes]{'N_COMP_FAC'}; 
		} else {
			$t_comp 	= $arreglocomprobantes->[$x_comprobantes]{'T_COMP_CAN'};
			$n_comp 	= $arreglocomprobantes->[$x_comprobantes]{'N_COMP_CAN'};
					
		}
		
		$Std::Config::debugging_digikol->ShowOnDebug('listoComprobantes --> T_comp : ' 	.$arreglocomprobantes->[$x_comprobantes]{'T_COMP_FAC'}		. ' <br>');
		$Std::Config::debugging_digikol->ShowOnDebug('listoComprobantes --> N_comp : ' 	. $arreglocomprobantes->[$x_comprobantes]{'N_COMP_FAC'} 		. ' <br>');
		
		#==== Detalle de la Columna Nro
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$t_comp . "." .$n_comp);
		my $atributos=undef; 
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $comp_aux;
				
		if ( $t_comp eq 'FAC' )
		{
			$comp_aux = Tango::Factura->new($conexionbd->conexion(), $l_sucursal, 'FAC', 
											$n_comp,   $arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
			##Invoco al objeto factura
		} elsif ( $t_comp eq 'N/C' )
		{
			## Invoco al objeto n/c
			$comp_aux = Tango::NC->new($conexionbd->conexion(), $l_sucursal, 'N/C', $n_comp
												, $arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
			
		}
		
		if ( $t_comp eq 'FAC' or $t_comp eq 'N/C' )
		{
		
		
			$operacion_aux->getIdfromNroExterno($comp_aux->getProperty('COD_CLASIF'));
			my $buque_aux = Ope::Buque->new($conexionbd->conexion(), $operacion_aux->getProperty('id_buque'));
			
			#==== Detalle de la Columna Operacion
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','operacion_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$operacion_aux->getProperty('nro_ext_operacion'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Buque
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','buque_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$buque_aux->getProperty('nombre'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Acciones
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','acciones_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$comp_aux->getBotonera('', $permisos, $id_programa));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();	
		} 	

		$listado_html .= "</tr>\n";
	 }

    $listado_html .= "</table>\n";

	if ($cantcomprobantes == 0)
		{$pantalla = "No hay comprobantes.";}
	else
		{$pantalla = $listado_html;}

	return $pantalla;
}


sub listoTransferencias 
{
	
	my $arregloproveedores	= shift;
	my $cantproveedores		= shift;
	my $l_id_sucursal		= shift;
	my $l_salida			= shift;
	my $fd					= shift;
	my $fh					= shift;
	my $cotiz_propon		= shift;
	
	
	my $fechaaux = Std::Fecha->new();
	$Std::Config::debugging_digikol->ShowOnDebug('listoTransferencias --> CantTransferencias: ' 	. $cantproveedores 		. ' <br>');
    my $listado_html	="";
	my $nombre_provee	="";
	my $v_cbu			="";
	my $v_tipo_provee	="";
	my $v_cuit			="";
	
	
	if ( $l_salida eq 'PT')
	{
		
		$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
		$listado_html .= "<tr>\n";

		
		#==== Header de la Columna Banco
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_banco');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Banco');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Proveedor
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Proveedor');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna CUIT
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cuit');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','CUIT');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Proveedor
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cbu');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','CBU');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Proveedor
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_mon_op');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Moneda O/P');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		 
		#==== Header de la Columna OP
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cod_comp');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','T_comp');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna OP
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_op');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','N_comp');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna fecha_emis
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_op');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha_emis');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna 46 d a 60 d
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_chequera');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Chequera');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna 61 a 90 d
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cheque');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Cheque');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna > 90
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_importe');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Importe $');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna > 90
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cotiz');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Cotización');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la importe dolares neto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_dolares_neto');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Imp(USD)-NETO');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna > 90
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_dolares');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Importe (USD)');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna SPREAD
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_spread');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Spread');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		$listado_html 	.= "</tr>\n";
		
	}	
	
	my $sumtotalxcta			= 0.00;
	my $sumtotalxctaUSD			= 0.00;
	my $sumtotalxctaUSD_neto 	= 0.00;
	my $sumtotalpagos			= 0.00;
	my $sumtotalpagosUSD		= 0.00;
	my $sumtotalpagosUSD_neto	= 0.00;
	my $arreglo_listado;
	my $ind_prov			= 0;
	my $cuentaant			= 0;
	my $cuentaDesc			= "";
	my $proveeaux;
	my $cheque_rec;
	my $txt_errores			= "";
	my $spread				= "";
	my $v_moneda			= "";
	
	my $numero2 = Number::Format->new(	-thousands_sep   => '.', -decimal_point   => ',' ,	-decimal_fill	 => 1,	-decimal_digits => 2);
	my $numero3 = Number::Format->new(	-thousands_sep   => '.', -decimal_point   => ',',   -decimal_fill	 => 3,	-decimal_digits => 3);
				
    for (my $x_comprobantes=0; $x_comprobantes<$cantproveedores; $x_comprobantes++)
	{
		 $spread 	= "";
		 my $v_spread	= 0.00;
		if ( $cuentaant ne  $arregloproveedores->[$x_comprobantes]{'COD_CTA'} )
		{
		
			if ( $cuentaant )
			{
				if ( $l_salida eq 'EX' )
				{
						$arreglo_listado->[$ind_prov]{'COD_CTA'}		= $cuentaant;
						$arreglo_listado->[$ind_prov]{'DESC_BANCO'}		= $cuentaDesc;
						$arreglo_listado->[$ind_prov]{'COD_PROVEE'} 	= "";
						$arreglo_listado->[$ind_prov]{'NOM_PROVEE'} 	= "";
						$arreglo_listado->[$ind_prov]{'CUIT'} 			= "";
						$arreglo_listado->[$ind_prov]{'CBU'} 			= "";
						$arreglo_listado->[$ind_prov]{'TIPO_PROVEEDOR'}	= "";
						$arreglo_listado->[$ind_prov]{'MONT_CTE'}		= "";
						$arreglo_listado->[$ind_prov]{'T_COMP'}			= "";
						$arreglo_listado->[$ind_prov]{'N_COMP'}			= "";
						$arreglo_listado->[$ind_prov]{'FECHA_EMIS'}		= "";
						$arreglo_listado->[$ind_prov]{'CHEQUERA'}		= "";
						$arreglo_listado->[$ind_prov]{'CHEQUE'}			= "";
						$arreglo_listado->[$ind_prov]{'IMPORTE'}		= $sumtotalxcta;
						$arreglo_listado->[$ind_prov]{'COTIZACION'}		= "";
						$arreglo_listado->[$ind_prov]{'DOLARIZADO'}		= $sumtotalxctaUSD;
						$arreglo_listado->[$ind_prov]{'DOLARIZADO_NETO'}= $sumtotalxctaUSD_neto;
						$arreglo_listado->[$ind_prov]{'SPREAD'}			= "";
						$ind_prov++;
						
				} 
				else
				{
					#==== Detalle de la Columna Banco
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','banco_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
					$tag->setproperty('content', $cuentaDesc );
					my $atributos=undef; 
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Provee
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','nomprovee_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
					$tag->setproperty('content', "" );
					my $atributos=undef; 
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Provee
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','cuit_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
					$tag->setproperty('content', "" );
					my $atributos=undef; 
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					
					#==== Detalle de la Columna Provee
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','cbu_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
					$tag->setproperty('content', "" );
					my $atributos=undef; 
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Provee
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','mon_cte_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
					$tag->setproperty('content', "");
					my $atributos=undef; 
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Provee
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','cod_comp_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
					$tag->setproperty('content', "" );
					my $atributos=undef; 
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
										
					#==== Detalle de la Columna 
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','comprobante_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
					$tag->setproperty('content', "" );
					my $atributos=undef; 
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna 
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','fecha_emis_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
					$tag->setproperty('content', "" );
					my $atributos=undef; 
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna chequera
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','chequera_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content',"");
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna chequera
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','cheque_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
					$tag->setproperty('content', "");
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					my $content	= $numero2->format_number( $sumtotalxcta);		
					#==== Detalle de la Columna importe
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','importe_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
					$tag->setproperty('content',  $content);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna importe
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','cotiz_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
					$tag->setproperty('content', "");
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					my $content	= $numero2->format_number( $sumtotalxctaUSD_neto);	
					#==== Detalle de la Columna importe
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','dolarizado_neto' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
					$tag->setproperty('content', $content);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					my $content	= $numero2->format_number( $sumtotalxctaUSD);	
					#==== Detalle de la Columna importe
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','dolarizado_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
					$tag->setproperty('content', $content);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna importe
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','spread_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
					$tag->setproperty('content', "");
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					
					$listado_html .= "</tr>\n";
				}
			}	
			$cuentaant 				=  $arregloproveedores->[$x_comprobantes]{'COD_CTA'};
			$cuentaDesc 			=  $arregloproveedores->[$x_comprobantes]{'DESCRIPCIO'};
			$sumtotalpagos			=  $sumtotalpagos + $sumtotalxcta;
			$sumtotalpagosUSD		=  $sumtotalpagosUSD + $sumtotalxctaUSD;
			$sumtotalpagosUSD_neto	=  $sumtotalpagosUSD_neto + $sumtotalxctaUSD;
			$sumtotalxcta		=  0;
			$sumtotalxctaUSD	=  0;
			$sumtotalxctaUSD_neto	=  0;
			
			
		
		}
		
		$proveeaux = Ope::Prestador->new($conexionbd->conexion());
		
		if ( $arregloproveedores->[$x_comprobantes]{'COD_CPA01'} )
		{
			$proveeaux->getDatosFromCod($l_id_sucursal, $arregloproveedores->[$x_comprobantes]{'COD_CPA01'});
			$proveeaux->setProperty('COD_PROVEE',  $arregloproveedores->[$x_comprobantes]{'COD_CPA01'});
			$proveeaux->getDatosPrestadorTango();
			$nombre_provee 	= $proveeaux->getProperty('descripcion');
			$v_cbu			= $proveeaux->getProperty('CBU');
			$v_tipo_provee	= $proveeaux->getProperty('cod_rubro');
			$v_cuit			= $proveeaux->getProperty('n_cuit');
			
		} else {
		
			$nombre_provee	= $arregloproveedores->[$x_comprobantes]{'ORDEN'};

		}	
		
		if (  $arregloproveedores->[$x_comprobantes]{'COD_COMP'} eq 'REV')	
		{
			$Std::Config::debugging_digikol->ShowOnDebug('IMPORTE 1 : ' . $arregloproveedores->[$x_comprobantes]{'IMP_USD_CBTE'}  . '<br>');
			$arregloproveedores->[$x_comprobantes]{'UNIDADES'} = $arregloproveedores->[$x_comprobantes]{'IMP_USD_CBTE'} * (-1);
			$arregloproveedores->[$x_comprobantes]{'IMP_USD_CBTE'} = $arregloproveedores->[$x_comprobantes]{'IMP_USD_CBTE'} * (-1);
			$Std::Config::debugging_digikol->ShowOnDebug('IMPORTE 2 : ' . $arregloproveedores->[$x_comprobantes]{'IMP_USD_CBTE'}  . '<br>');

		}	
		
		if (  $arregloproveedores->[$x_comprobantes]{'MON_CTE'} eq '0')	
			{	$v_moneda = 'DOLARES';	}	
		elsif (  $arregloproveedores->[$x_comprobantes]{'MON_CTE'} eq '1')		
			{	$v_moneda = 'PESOS';}
		else
			{	$v_moneda = '';}
		my $imp_dol 		= "";
		my $imp_dol_neto 	= "";
		if ( $v_tipo_provee ne '01' or &existeProveeAdmIncluido($conexionbd->conexion(),$l_id_sucursal, $proveeaux->getProperty('COD_PROVEE')))
		{		
			if ( $arregloproveedores->[$x_comprobantes]{'COD_COMP'} eq 'O/P' )
			{
				$imp_dol		= $numero2->format_number( $arregloproveedores->[$x_comprobantes]{'IMP_USD_CBTE'});
				$imp_dol_neto	= $numero2->format_number( $arregloproveedores->[$x_comprobantes]{'UNIDADES'});
				$v_spread	= ( $cotiz_propon - $arregloproveedores->[$x_comprobantes]{'COTIZACION'} ) * $arregloproveedores->[$x_comprobantes]{'IMP_USD_CBTE'};
				
				$spread			= $numero3->format_number( $v_spread);
				##if (  $arregloproveedores->[$x_comprobantes]{'COD_COMP'} ne 'REV')
				##	{$spread			= $numero2->format_number( $v_spread);	}
			}
		}	
		
		
		$sumtotalxcta 			= $sumtotalxcta 		+ $arregloproveedores->[$x_comprobantes]{'MONTO'};
		$sumtotalxctaUSD		= $sumtotalxctaUSD 		+ $arregloproveedores->[$x_comprobantes]{'IMP_USD_CBTE'};
		$sumtotalxctaUSD_neto	= $sumtotalxctaUSD_neto + $arregloproveedores->[$x_comprobantes]{'UNIDADES'};
			
			
		
			
		if ( $l_salida eq 'EX' )
		{
					$arreglo_listado->[$ind_prov]{'COD_PROVEE'} 	= $arregloproveedores->[$x_comprobantes]{'COD_CPA01'};
					$arreglo_listado->[$ind_prov]{'NOM_PROVEE'} 	= $nombre_provee;
					$arreglo_listado->[$ind_prov]{'CUIT'} 			= $v_cuit;
					$arreglo_listado->[$ind_prov]{'CBU'} 			= $v_cbu;
					$arreglo_listado->[$ind_prov]{'COD_CTA'}		= $arregloproveedores->[$x_comprobantes]{'COD_CTA'};
					$arreglo_listado->[$ind_prov]{'DESC_BANCO'}		= $arregloproveedores->[$x_comprobantes]{'DESCRIPCIO'};
					$arreglo_listado->[$ind_prov]{'MON_CTE'}		=  $v_moneda;
					$arreglo_listado->[$ind_prov]{'T_COMP'}			= $arregloproveedores->[$x_comprobantes]{'COD_COMP'};
					$arreglo_listado->[$ind_prov]{'N_COMP'}			= $arregloproveedores->[$x_comprobantes]{'N_COMP'};
					$arreglo_listado->[$ind_prov]{'FECHA_EMIS'}		= $arregloproveedores->[$x_comprobantes]{'FECHA_EMIS'};
					$arreglo_listado->[$ind_prov]{'CHEQUERA'}		= $arregloproveedores->[$x_comprobantes]{'N_CHEQUERA'};
					$arreglo_listado->[$ind_prov]{'CHEQUE'}			= $arregloproveedores->[$x_comprobantes]{'N_CHEQUE'};
					$arreglo_listado->[$ind_prov]{'IMPORTE'}		= $arregloproveedores->[$x_comprobantes]{'MONTO'};
					$arreglo_listado->[$ind_prov]{'COTIZACION'}		= $arregloproveedores->[$x_comprobantes]{'COTIZACION'};
					$arreglo_listado->[$ind_prov]{'DOLARIZADO'}		= $arregloproveedores->[$x_comprobantes]{'IMP_USD_CBTE'};
					$arreglo_listado->[$ind_prov]{'DOLARIZADO_NETO'}= $arregloproveedores->[$x_comprobantes]{'UNIDADES'};
					$arreglo_listado->[$ind_prov]{'SPREAD'}			= $v_spread;
					$ind_prov++;
					
		} 
		else
		{
					#==== Detalle de la Columna Banco
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','banco_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $arregloproveedores->[$x_comprobantes]{'DESCRIPCIO'} );
					my $atributos=undef; 
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Provee
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','nomprovee_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $nombre_provee );
					my $atributos=undef; 
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna cuit
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','cuit_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$v_cuit );
					my $atributos=undef; 
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna CBU
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','CBU_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $v_cbu );
					my $atributos=undef; 
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna CBU
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','Moncte_op_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $v_moneda );
					my $atributos=undef; 
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna 
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','comprobante_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $arregloproveedores->[$x_comprobantes]{'COD_COMP'} );
					my $atributos=undef; 
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna 
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','comprobante_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $arregloproveedores->[$x_comprobantes]{'N_COMP'} );
					my $atributos=undef; 
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
									
					#==== Detalle de la Columna 
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','fecha_emis_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $arregloproveedores->[$x_comprobantes]{'FECHA_EMIS'} );
					my $atributos=undef; 
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna chequera
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','chequera_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content',$arregloproveedores->[$x_comprobantes]{'N_CHEQUERA'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					
					my $numero = Number::Format->new(	-decimal_point   => ','	,
													-decimal_fill	 => 0,
													-decimal_digits => 0);
					my $content	= $numero->format_number($arregloproveedores->[$x_comprobantes]{'N_CHEQUE'});
					#==== Detalle de la Columna chequera
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','cheque_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content',$content );
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					
					$content	= $numero2->format_number( $arregloproveedores->[$x_comprobantes]{'MONTO'});								
					#==== Detalle de la Columna importe
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','importe_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content',$content);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					
					my $content	= $numero3->format_number($arregloproveedores->[$x_comprobantes]{'COTIZACION'});							
					#==== Detalle de la Columna importe
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','importe_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content',$content);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna importe USD NETO
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','importeUSDneto_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content',$imp_dol_neto);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
								
					#==== Detalle de la Columna importe
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','importe_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content',$imp_dol);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna spread
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','spread_' . $x_comprobantes);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
					$tag->setproperty('content',$spread);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					
					$listado_html .= "</tr>\n";
		}
	}	### Fin For
	
	if ( $cuentaant && !$txt_errores )
	{
		if ( $l_salida eq 'EX' )
		{
			$arreglo_listado->[$ind_prov]{'COD_CTA'}		= $cuentaant;
			$arreglo_listado->[$ind_prov]{'DESC_BANCO'}		= $cuentaDesc;
			$arreglo_listado->[$ind_prov]{'COD_PROVEE'} 	= "";
			$arreglo_listado->[$ind_prov]{'NOM_PROVEE'} 	= "";
			$arreglo_listado->[$ind_prov]{'CUIT'} 			= "";
			$arreglo_listado->[$ind_prov]{'CBU'} 			= "";
			$arreglo_listado->[$ind_prov]{'MON_CTE'} 		= "";
			$arreglo_listado->[$ind_prov]{'T_COMP'}			= "";
			$arreglo_listado->[$ind_prov]{'N_COMP'}			= "";
			$arreglo_listado->[$ind_prov]{'FECHA_EMIS'}		= "";
			$arreglo_listado->[$ind_prov]{'CHEQUERA'}		= "";
			$arreglo_listado->[$ind_prov]{'CHEQUE'}			= "";
			$arreglo_listado->[$ind_prov]{'IMPORTE'}		= $sumtotalxcta;
			$arreglo_listado->[$ind_prov]{'COTIZACION'}		= "";
			$arreglo_listado->[$ind_prov]{'DOLARIZADO_NETO'}= $sumtotalxctaUSD_neto;
			$arreglo_listado->[$ind_prov]{'DOLARIZADO'}		= $sumtotalxctaUSD;
			$arreglo_listado->[$ind_prov]{'SPREAD'}			= "";
			$ind_prov++;
		} else
		{
			
					
			#==== Detalle de la Columna Banco
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','banco_' . $cantproveedores);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content', $cuentaDesc );
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
					
			#==== Detalle de la Columna Provee
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','nomprovee_' . $cantproveedores);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content', "" );
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna CUIT
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cuit_' . $cantproveedores);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content', "" );
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Provee
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cbu_' . $cantproveedores);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content', "" );
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Provee
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','moncte_op_' . $cantproveedores);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content', "" );
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna 
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cod_comp_' . $cantproveedores);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content', "" );
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna 
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','n_nomp_' . $cantproveedores);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content', "" );
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
					
						
			#==== Detalle de la Columna 
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fecha_emis_' . $cantproveedores);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content', "" );
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
					
			#==== Detalle de la Columna chequera
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','chequera_' . $cantproveedores);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',"");
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
					
			#==== Detalle de la Columna chequera
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cheque_' . $cantproveedores);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content', "");
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
					
			my $content	= $numero2->format_number( $sumtotalxcta);		
			#==== Detalle de la Columna importe
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','importe_' . $cantproveedores);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
			$tag->setproperty('content',  $content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna cotizacion
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cotizacion_' . $cantproveedores);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content', "");
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna cotizacion
			my $content	= $numero2->format_number( $sumtotalxctaUSD_neto);		
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','dolarizado_neto' . $cantproveedores);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
			$tag->setproperty('content', $content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna cotizacion
			my $content	= $numero2->format_number( $sumtotalxctaUSD);		
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','dolarizado_' . $cantproveedores);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
			$tag->setproperty('content', $content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna cotizacion
				
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','spread_' . $cantproveedores);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
			$tag->setproperty('content',"");
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
					
					
			$listado_html .= "</tr>\n";
		}
		$sumtotalpagos			= $sumtotalpagos + $sumtotalxcta;
		$sumtotalpagosUSD		= $sumtotalpagosUSD + $sumtotalxctaUSD;
		$sumtotalpagosUSD_neto	= $sumtotalpagosUSD_neto + $sumtotalxctaUSD_neto;
	}	
	
	
	if ($cantproveedores == 0 || $txt_errores)
	{
		if ( $cantproveedores == 0 )
			{$listado_html = "No hay transferencias para ese rango.<br><br>";}
		else
			{$listado_html =  $txt_errores . "<br><br>";}
	}
    else
	{ 	
	 
		if ( $l_salida  eq 'EX' ) 
		{
			$listado_html = &imprimoListadoTransacciones($arreglo_listado, $ind_prov, $fd, $fh, $cotiz_propon);
		}else
		{	
        
			$listado_html .= "<tr>\n";
				
			
			#==== Detalle de la Columna Nro
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','nomprovee_fin');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content', '');
			my $atributos=undef; 
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				
			
			#==== Detalle de la Columna Banco
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','banco');
			$tag->setproperty('clasecss', $Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna CUIT
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cuit');
			$tag->setproperty('clasecss', $Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna CBU
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cbu');
			$tag->setproperty('clasecss', $Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna CBU
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','monedaop');
			$tag->setproperty('clasecss', $Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			
			#==== Detalle de la Columna OP
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cod_comp');
			$tag->setproperty('clasecss', $Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna OP
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','n_comp');
			$tag->setproperty('clasecss', $Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
						
			#==== Detalle de la Columna OP
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fecha_emis');
			$tag->setproperty('clasecss', $Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna chequera
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','chequera');
			$tag->setproperty('clasecss', $Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna cheque
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cheque');
			$tag->setproperty('clasecss', $Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			my $content	= $numero2->format_number( $sumtotalpagos);			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','totalimp');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content', $content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();	
			
			#==== Detalle de la Columna cheque
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cotizacion');
			$tag->setproperty('clasecss', $Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna cheque
			my $content	= $numero2->format_number( $sumtotalpagosUSD_neto);		
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','dolarizado_neto');
			$tag->setproperty('clasecss', $Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content', $content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna cheque
			my $content	= $numero2->format_number( $sumtotalpagosUSD);		
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','dolarizado');
			$tag->setproperty('clasecss', $Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content', $content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna cheque
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','spread');
			$tag->setproperty('clasecss', $Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			
			$listado_html .= "</tr>\n";
			$listado_html .= "</table>\n";

		}
	}
	
	return ($cantproveedores, $listado_html) ;
}

sub existeProveeAdmIncluido
{
	my $conexiondb		= shift; 
	my $id_sucursal		= shift;
	my $cod_provee		= shift;
	
	
	$Std::Config::debugging_digikol->ShowOnDebug('pag_lisTransferencias: existeProveeAdmIncluido <br>');
	
	#### devuelvo un valor booleano si existen comprobantes revisados para este proveedor y operacion.
	my $query      = Std::Query->new( $conexiondb );
	my $queryst="";
	$queryst.=" 
				SELECT 'Y' existen
					FROM isa_provadm_incl_spread 
					WHERE 	cod_provee 	= '" . $cod_provee . "' 
					AND id_sucursal		= " . $id_sucursal ; 
			  

	$Std::Config::debugging_digikol->ShowOnDebug('pag_lisTransferencias: existeProveeAdmIncluido -> ' . $queryst . '<br>');

	my $query_rec = $query->queryrecord($queryst);
	if ( $query_rec->{'existen'})
		{ return 1;} 
	else 
		{ return 0; }
		

}


sub imprimoListadoTransacciones() 
{
	my $arreglo_listado	= shift;
	my $cantprov 		= shift; 
	my $fd				= shift;
	my $fh				= shift;
	my $cotiz_propon	= shift;

   
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "Transacciones_" . $$ . ".xlsx";
	
	open F_LOG, "> ../../log/Transacciones.log ";
	
	# Creo el Archivo Excel  
	   # Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	my $workbook  = Excel::Writer::XLSX->new($archivo);
	my $worksheet = $workbook->add_worksheet();
		
	$worksheet->set_paper(9);
	$worksheet->set_landscape(); 
	$worksheet->fit_to_pages( 1, 0 );
	$worksheet->set_margin_right(0);
	$worksheet->set_margin_left(0);
	##$worksheet->print_area( 'A:N' );
	
		
	# Set the column width for columns 1, 2, 3 and 4
	$worksheet->set_column(0, 0, 40);
	$worksheet->set_column(1, 1, 60);
	$worksheet->set_column(2, 2, 20);
	$worksheet->set_column(3, 3, 28); # cBU
	$worksheet->set_column(4, 4, 10);  # Moneda
	$worksheet->set_column(5, 5, 9);  # TCOMP
	$worksheet->set_column(6, 6, 15);
	$worksheet->set_column(7, 7, 10);
	$worksheet->set_column(8, 8, 10);
	$worksheet->set_column(9, 9, 10);
	$worksheet->set_column(10, 10, 16);
	$worksheet->set_column(11, 11, 12);
	$worksheet->set_column(12, 12, 16);
	$worksheet->set_column(13, 13, 16);  
	$worksheet->set_column(14, 14, 16);  # spread	
		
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
	$f_price_head->set_num_format('#,##0.000000');
	$f_price_head->set_border(2);
	$f_price_head->set_border_color('black');
	$f_price_head->set_bg_color('silver');
	
	# Create a format for the stock price
	my $f_price_head_red = $workbook->add_format();
	$f_price_head_red->set_bold();
	$f_price_head_red->set_size(12);
	$f_price_head_red->set_align('right');
	$f_price_head_red->set_num_format('#,##0.00000000');
	$f_price_head_red->set_border(2);
	$f_price_head_red->set_border_color('black');
	$f_price_head_red->set_bg_color('silver');
	$f_price_head_red->set_bg_color('red');
		
	# Create a format for the stock price
	my $f_text = $workbook->add_format();
	$f_text->set_size(12);
	$f_text->set_align('left');
	$f_text->set_border(1);
	$f_text->set_border_color('black');
	
	# Create a format for the stock price
	my $f_text_red = $workbook->add_format();
	$f_text_red->set_size(12);
	$f_text_red->set_align('left');
	$f_text_red->set_border(1);
	$f_text_red->set_color('red');

	# Create a format for the stock price
	my $f_price_red = $workbook->add_format();
	$f_price_red->set_size(12);
	$f_price_red->set_align('right');
	$f_price_red->set_num_format('#,##0.00000000');
	$f_price_red->set_border(1);
	$f_price_red->set_border_color('black');
	$f_price_red->set_color('red');
	
	# Create a format for the stock price
	my $f_price = $workbook->add_format();
	$f_price->set_size(12);
	$f_price->set_align('right');
	$f_price->set_num_format('#,##0.000');
	$f_price->set_border(1);
	$f_price->set_border_color('black');

	
	# Create a format for the stock price
	my $f_entero = $workbook->add_format();
	$f_entero->set_size(12);
	$f_entero->set_align('right');
	$f_entero->set_num_format('#,##0');
	$f_entero->set_border(1);
	$f_entero->set_border_color('black');

	 		
	# Create a format for the stock volume
	my $f_date = $workbook->add_format();
	$f_date->set_size(12);
	$f_date->set_align('left');
	$f_date->set_num_format('dd.mm.yyyy');
	$f_date->set_border(1);
	$f_date->set_border_color('black');
		
		
	my $head_line = 3;
	
	$worksheet->write($head_line, 0, 'FECHAS DE REFERENCIA: '	, 	$header);
	$worksheet->write($head_line, 1,  $fd . ' al ' . $fh	, 	$header);	
	$worksheet->write($head_line, 2,  'COTIZACION LIQ.'	, 	$header);	
	$worksheet->write($head_line, 3,  $cotiz_propon	, 	$f_price_head);	

	$head_line = $head_line + 3;	
	
	$worksheet->write($head_line, 0, 'BANCO'	, 	$header);
	$worksheet->write($head_line, 1, 'PROVEEDOR', 	$header);
	$worksheet->write($head_line, 2, 'CUIT', 		$header);
	$worksheet->write($head_line, 3, 'CBU', 		$header);
	$worksheet->write($head_line, 4, 'MONEDA', 		$header);
	$worksheet->write($head_line, 5, 'T_COMP'	,	$header);
	$worksheet->write($head_line, 6, 'N_COMP'	,	$header);
	$worksheet->write($head_line, 7, 'FECHA_EMIS',	$header);
	$worksheet->write($head_line, 8, 'CHEQUERA'	,	$header);
	$worksheet->write($head_line, 9, 'CHEQUE'	, 	$header);
	$worksheet->write($head_line, 10, 'IMPORTE $', 	$header);
	$worksheet->write($head_line, 11, 'COTIZACION', $header);
	$worksheet->write($head_line, 12, 'IMPORTE USD NETO', $header);
	$worksheet->write($head_line, 13, 'IMPORTE USD', $header);
	$worksheet->write($head_line, 14, 'SPREAD'	  , $header);
	
			

	my $rec_line = $head_line + 1;	
	my $format_text = ""; 
	my $format_price = "";
	my $vcbu = "";
	
	for (my $x_operaciones=0; $x_operaciones < $cantprov; $x_operaciones++)
	{
		# Armo Linea
		if ( $arreglo_listado->[$x_operaciones]{'CBU'} )
			{$vcbu =  sprintf("%021s",$arreglo_listado->[$x_operaciones]{'CBU'});}
		else 
			{$vcbu =  "";}
			
		$worksheet->write($rec_line, 0,  $arreglo_listado->[$x_operaciones]{'DESC_BANCO'} , 	$f_text);
		$worksheet->write($rec_line, 1,  $arreglo_listado->[$x_operaciones]{'NOM_PROVEE'}, 	$f_text);
		$worksheet->write($rec_line, 2,  $arreglo_listado->[$x_operaciones]{'CUIT'}, 		$f_text);
		$worksheet->write($rec_line, 3,  ' ' . $vcbu , 	$f_text);
		$worksheet->write($rec_line, 4,  $arreglo_listado->[$x_operaciones]{'MON_CTE'} , $f_text);
		$worksheet->write($rec_line, 5,  $arreglo_listado->[$x_operaciones]{'T_COMP'} , 	$f_text);
		$worksheet->write($rec_line, 6,  $arreglo_listado->[$x_operaciones]{'N_COMP'} , 	$f_text);
		$worksheet->write($rec_line, 7,  $arreglo_listado->[$x_operaciones]{'FECHA_EMIS'} , $f_date);
		$worksheet->write($rec_line, 8,	 $arreglo_listado->[$x_operaciones]{'CHEQUERA'}, $f_entero);	
		$worksheet->write($rec_line, 9,	 $arreglo_listado->[$x_operaciones]{'CHEQUE'}, 	$f_entero);	
		$worksheet->write($rec_line, 10,	 $arreglo_listado->[$x_operaciones]{'IMPORTE'}, 	$f_price);	
		$worksheet->write($rec_line, 11, $arreglo_listado->[$x_operaciones]{'COTIZACION'}, 	$f_price);	
		$worksheet->write($rec_line, 12, $arreglo_listado->[$x_operaciones]{'DOLARIZADO_NETO'}, 	$f_price);	
		$worksheet->write($rec_line, 13, $arreglo_listado->[$x_operaciones]{'DOLARIZADO'}, 	$f_price);	
		$worksheet->write($rec_line, 14, $arreglo_listado->[$x_operaciones]{'SPREAD'}, 	$f_price);	
		
			
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
	$rec_line += 1;
	
	
	# Cierro el Archivo Excel 
	$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución pag_lisTransferencias.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;

}

sub armoEncabezadoPreliquidacionesExcel() {
	
	my $p_sep_campo     	= shift;
	my $p_sep_registro  	= shift;
	my $nro_ext_operacion	= shift;
	
	

	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	$txt_encabezado .= "Content-Disposition: attachment;filename=DetPreliqXOperacion.xls\n\n";

    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_campo . $p_sep_campo .  "Detalle de Comprobantes de preliquidaciones de la operación " . $nro_ext_operacion  . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= "Operacion"		        . $p_sep_campo ;
	$txt_encabezado .= "Preliquidación"	        . $p_sep_campo ;
    $txt_encabezado .= "Cliente"	            . $p_sep_campo ;
	$txt_encabezado .= "Comprobante"           	. $p_sep_campo ;
	$txt_encabezado .= "Item" 			     	. $p_sep_campo ;
	$txt_encabezado .= "Parada"           	    . $p_sep_campo ;
	$txt_encabezado .= "Proveedor"         	    . $p_sep_campo ;
	$txt_encabezado .= "Importe"           	    . $p_sep_campo ;
	
	return $txt_encabezado;		
}

sub armoDetallePreliquidaciones(){
    
    my $sep_campo           = shift;
	my $sep_registro        = shift;
	my $nro_ext_operacion   = shift;
    my $preliquidacion        = shift;
    my $nombre_cliente      = shift;
    my $tipo_comp           = shift;
    my $nro_comp 	        = shift;
	my $item	 	        = shift;
	my $parada	 	        = shift;
	my $provee	 	        = shift;
	my $importe 	        = shift;
    
    my $txt_detalle = "";

    my $numero = Std::Numero->new($importe);
    my $t_importe = $numero->FormatoNumero('decimal');    

	if ( $provee eq '&nbsp' ){
		$provee = "";
	}	
    
    $txt_detalle   .= $sep_registro;
    $txt_detalle	.= $nro_ext_operacion   . $sep_campo;
   	$txt_detalle	.= $preliquidacion      . $sep_campo;
   	$txt_detalle	.= $nombre_cliente      . $sep_campo;
   	$txt_detalle	.= $tipo_comp  . "." . $nro_comp         . $sep_campo;
   	$txt_detalle	.= $item	            . $sep_campo;
	$txt_detalle	.= $parada      	    . $sep_campo;
	$txt_detalle	.= $provee   	        . $sep_campo;
	$txt_detalle	.= $t_importe           . $sep_campo;
	
    return $txt_detalle;
    
}
	



sub armoComboFiltroProvee {
	my $combotipo= Std::ComboOpciones->new('cb_reclamo',''); 

	$combotipo->addopcion('CONRECL','En Reclamo');
	$combotipo->addopcion('SINRECL','Sin Reclamo');
	
	return $combotipo;
}

sub ArmoComboImpresion {
	my $combotipo= Std::ComboOpciones->new('impresion','S'); 

	$combotipo->addopcion('S','Standard');
	$combotipo->addopcion('F','Detallado');
	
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

sub ArmoComboFormasDePago {
	my $id_sucursal			= shift;
	my $campoCuenta			= shift;
	my $campoChequera		= shift;
	my $arregloCuenta		= shift;
	my $cantCuenta			= shift;
	my $op					= shift;
	

	my $sucursal_aux = Ope::Sucursal->new( $op->{'CONEXION'}, $id_sucursal);
	my $txt_combocuenta="";
	my $txt_java="";
	my $txt_combochequera="";
	##===== Inicializo Combos
	$txt_combocuenta	.="<SELECT name=\"". $campoCuenta     . "\" onChange=\"redirect(this.options.selectedIndex)\">\n";
	$txt_combochequera	.="<SELECT name=\"". $campoChequera . "\">\n";
	
	##===== Inicializo Script

	$txt_java.="<SCRIPT>\n";
	$txt_java.="    <!--\n";
	$txt_java.="    var groups=document.filtrostrans." . $campoCuenta . ".options.length\n";
	$txt_java.="    var group=new Array(groups)\n";
	$txt_java.="    for (i=0; i<groups; i++) \n";
	$txt_java.="         group[i]=new Array()\n";
	
	
	$txt_combocuenta.="<option value=\"0\">Elegir Cuenta</option>\n";
	$txt_combochequera.="<option value=\"0\">Elegir Chequera</option>\n";
	
	for (my $indiceCuenta=0; $indiceCuenta<$cantCuenta; $indiceCuenta++) 
	{
   	  	$txt_combocuenta.="<option value=\"" . $arregloCuenta->[$indiceCuenta]{'cuenta_cast'} . "_" . $arregloCuenta->[$indiceCuenta]{'MONEDA'}   . "\"> "
			                    . $arregloCuenta->[$indiceCuenta]{'cuenta_cast'} 
								. " - " . $arregloCuenta->[$indiceCuenta]{'DESCRIPCIO'} 
								. " - " . $arregloCuenta->[$indiceCuenta]{'MONEDA_CTA'} 
							. "</option>\n";
				
		my $query_stmt  = "";
			
		$query_stmt    = "SELECT ch.N_CHEQUERA, ch.PROXIMO_NR, null IMPORTE_CH, null FECHA_CHEQ , null N_INTERNO"; 
		$query_stmt   .= " FROM  " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablates_chequeras . " ch "; 
		$query_stmt   .= " WHERE ch.COD_CUENTA = '" . $arregloCuenta->[$indiceCuenta]{'cuenta_cast'} . "' "; 
		$query_stmt   .= " AND ch.PROXIMO_NR between ch.DESDE_HAB and ch.HASTA_HAB "; 
		$query_stmt   .= " ORDER BY PROXIMO_NR ";
		my $query = Std::Query->new($conexionbd->conexion());
		$query->querymultiple($query_stmt);
		        
		my $arregloChequeras	=$query->getfilas();
		my $cantChequeras		=$query->getcantfilas();
        $txt_java.="    group[$indiceCuenta+1][0]=new Option(\"Elegir Chequera\",\"0___\")\n";
						
		for (my $indiceChequera=0; $indiceChequera<$cantChequeras; $indiceChequera++) 
		{

		 	$txt_java       .="    group[$indiceCuenta+1][$indiceChequera+1]=new Option(\""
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
	
		}
    }

	$txt_combocuenta.="</SELECT>\n";
	$txt_combochequera.="</SELECT>\n";
	
	
	$txt_java.="	function redirect(x){\n";
	$txt_java.="	   var temp=document.filtrostrans.". $campoChequera . "\n";
	$txt_java.="	   for (m=temp.options.length-1;m>0;m--)\n";
	$txt_java.="	   	   temp.options[m]=null\n";
	$txt_java.="		for (i=0;i<group[x].length;i++){\n";
	$txt_java.="			temp.options[i]=new Option(group[x][i].text,group[x][i].value)\n";
	$txt_java.="		}\n";
	$txt_java.="	   }\n";
	
	$txt_java.="	//-->\n";
	$txt_java.="</SCRIPT> \n";

	return ($txt_combocuenta, $txt_combochequera,  $txt_java);
}

1;
