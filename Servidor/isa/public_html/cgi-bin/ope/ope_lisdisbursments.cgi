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
use MIME::QuotedPrint;
use MIME::Base64;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="lisdisburments";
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
	
	if ($action eq "filtros")
		{
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formlisdisbursments);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
		
			my $v_combo_listado		= &armocombolistado('tipolistado',$forminput->getfield('tipolistado'));			
			my $v_combo_salida		= &armocombosalida('salida',    $forminput->getfield('salida'));
			##$camposform->{'tipolistado'}    = $v_combo_listado->gethtml();
			$camposform->{'tipolistado'}      =  $v_combo_listado->gethtml('N', '', 'value', 'asc');
			$camposform->{'salida'}    		= $v_combo_salida->gethtml();
						
			#==== year_from 
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','year_from');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='10';
			$atributos->{'maxlength'}='4';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','natural');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'year_from'}	= $campoaux->gethtml();
			#==== year_to 
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','year_to');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='10';
			$atributos->{'maxlength'}='4';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','natural');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'year_to'}	= $campoaux->gethtml();
			
			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Operaciones');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgilisdisbursments . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "listar")
		{			
		     $Std::Config::debugging_digikol->ShowOnDebug('Tipo Listado : ' . $forminput->getfield('tipolistado') . '  <br>');   
			 ($arreglooperaciones, $cantoperaciones) = ObtengoInfoCabOperacion($forminput);	
			if ($forminput->getfield('tipolistado') eq "ITEMXCLI" ){
					# Listado  - Listado items MOO, RPA, RPL y TOW para Norden. Vtas.
					#		Orden | Operacion |  Vessel | Sailed | MOO | RPA | RPL | TOW
					#
					
					if ( !$forminput->getfield('year_from') or !$forminput->getfield('year_to'))
					{
						$pantalla= "Se debe cargar el año desde y hasta. Vuelva a intentar...<br>";
					} else {
						my $resultado =&listoItemsxCliente($arreglooperaciones, $cantoperaciones,$forminput->getfield('salida'));	
						if ( $forminput->getfield('salida') eq 'EX')
							{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
						else	
							{$pantalla=$resultado;}
					}		
			} elsif ($forminput->getfield('tipolistado') eq "HOAYCTM" ){
					# Listado  - Listado items HOLDS y CTM Costos y refacturación a Norden.
					#		Orden | Operacion |  Vessel | Sailed | costos | norden
					#
					if ( !$forminput->getfield('year_from') or !$forminput->getfield('year_to'))
					{
						$pantalla= "Se debe cargar el año desde y hasta. Vuelva a intentar...<br>";
					} else {				
						my $resultado =&listoHOAYCTM($arreglooperaciones, $cantoperaciones,$forminput->getfield('salida'));	
						if ( $forminput->getfield('salida') eq 'EX')
							{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
						else	
							{$pantalla=$resultado;}
					}		
			} 
			
			
	}		
	else
		{ $pantalla = "Acción Inválida";}
	

	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
    $mensaje->setusuario($usuario);
   	$mensaje->settitulo('Listados de Operaciones');
   	$mensaje->setcuerpo($pantalla);
   	$mensaje->mostrar();

  return 1;
}

sub armocombolistado{
	my $tipolistado     	= shift;
	my $listado_selected 	= shift;
	
	if (!$listado_selected)
		{$listado_selected = "ITEMXCLI";}
	
	my $combolistado= Std::ComboOpciones->new($tipolistado,$listado_selected);
	
	$combolistado->addopcion('ITEMXCLI'     ,'ITEMS X CLIENTE');
	$combolistado->addopcion('HOAYCTM'      ,'HOLDS&CTM REFACTURADOS');
	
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



sub ObtengoInfoCabOperacion(){

    my $forminput   	= shift;
	 
    my $queryst = "";
    $queryst.="SELECT isa_operaciones_cab.*, isa_buques.nombre ";
	$queryst.="FROM isa_operaciones_cab, ";
	$queryst.=" 	isa_buques, ";
	$queryst.=" 	isa_operaciones_evolucion  ";
	$queryst.="WHERE 1=1 ";
	$queryst.="  AND isa_operaciones_cab.id_buque = isa_buques.id_buque ";
	$queryst.="  AND isa_operaciones_cab.tipo = 'NORMAL' ";
	$queryst.="  AND isa_operaciones_cab.id_operacion	= isa_operaciones_evolucion.id_operacion ";
	$queryst.="  AND isa_operaciones_evolucion.fecha = (SELECT MAX(fecha) ";
	$queryst.="  										  FROM isa_operaciones_evolucion evo ";
	$queryst.="  										  WHERE isa_operaciones_cab.id_operacion = evo.id_operacion) ";
	$queryst.="  AND  isa_operaciones_evolucion.id_estado  in ('SB', 'CE') ";
	# Filtros
	if ($forminput->getfield('year_from') ne "") {
		$queryst.="  AND '20' + substring( isa_operaciones_cab.nro_ext_operacion, 5,2) >= '" . $forminput->getfield('year_from') . "'";
    }

	if ($forminput->getfield('year_to') ne "") {
		$queryst.="  AND '20' + substring( isa_operaciones_cab.nro_ext_operacion, 5,2) <= '" . $forminput->getfield('year_to') . "'";
    }
	$queryst.=" ORDER BY   substring( isa_operaciones_cab.nro_ext_operacion, 5,2) + substring(nro_ext_operacion, 1,4) ASC ";
			
	$Std::Config::debugging_digikol->ShowOnDebug('Listado Gestion query Operaciones del año: ' . $queryst . '  <br>');                         
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones		= $queryoperaciones->getcantfilas();
	
	
	return ($arreglooperaciones, $cantoperaciones);  
}     
# Fin ObtengoInfoCabOperacion
        	 

sub listoItemsxCliente_titulos
{
		
		my $listado_html = "";

		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		
		#==== Header de la Columna Orden
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nro_secuencia');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Orden');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Nro. Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nro_ext_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','OPER');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			
			
		#==== Header de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_buque');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','VESSEL');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Puerto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_puerto');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','PORT');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Sailed
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_item');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','SAILED');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna RPL Bloque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_invoices_RPL');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','INVOICES MOO');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna RPL Bloque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_credit_RPL');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','CREDIT MOO');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna RPL Bloque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_net_RPL');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','NET MOO');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna RPA Bloque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_invoices_RPA');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','INVOICES RPA');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna RPA Bloque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_credit_RPA');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','CREDIT RPA');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna RPL Bloque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_net_RPA');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','NET RPA');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna MOO Bloque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_invoices_MOO');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','INVOICES RPL');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna MOO Bloque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_credit_MOO');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','CREDIT RPL');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna MOO Bloque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_net_MOO');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','NET RPL');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna MOO Bloque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_invoices_TOW');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','INVOICES TOW');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna TOW Bloque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_credit_TOW');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','CREDIT  TOW');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna MOO Bloque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_net_TOW');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','NET  TOW');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		return $listado_html;

}

sub listoItemsxCliente {


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
	my $salida				= shift;
	
    
	my $listado_html		="";	
    my $ncs_provee_tot    	= 0;	
    my $facts_provee_tot    = 0;
    my $facts_vta_facts_tot = 0;
	my $ncs_vta_tot			= 0;

	if ( $salida ne 'EX')
		{ $listado_html .= &listoItemsxCliente_titulos();}	
	
	my $numero              = "";
	my $saldo               = 0;
	my $operacion_fee		= 0;
	my $arreglo_listado;
	my $f_diferencia		= 0;
	my $operacionaux;
	my $queryst = "";
	
	my $ind_ope	= 1;
	### Ciclo de operaciones del año
	my $x_ops = 0;
	for (my $x_ops=0; $x_ops<$cantoperaciones; $x_ops++)
	{
		
		$Std::Config::debugging_digikol->ShowOnDebug(' OPERACION  ===========' . $arreglooperaciones->[$x_ops]{'nro_ext_operacion'} .  ' =================<br>');
		$Std::Config::debugging_digikol->ShowOnDebug(' ARTICULOS  =========== RPL, RPA, MOO, TOW , FEE =================<br>');
		$queryst =" SELECT  * ";
		$queryst.=" FROM dbo.ComprobantesVtaAR() ";
		$queryst.=" WHERE COD_CLASIF = '" .$arreglooperaciones->[$x_ops]{'nro_ext_operacion'} . "' " ;
		$queryst.="   AND COD_ARTICU in ('RPL', 'RPA','MOO','TOW', 'FEE') " ;
		$queryst.="   AND COD_CLIENT IN ('103307' , '101160') " ;
		$queryst.=" ORDER BY COD_VENDED  " ;
		
		$Std::Config::debugging_digikol->ShowOnDebug(' CONSULTA DE COMPROBANTES X OPERACION Y CLIENTE ' . $queryst .  '<br>');
		my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
		$queryoperaciones->querymultiple($queryst);
		my $arregloproveedores	= $queryoperaciones->getfilas();		   
		my $cantoproveedores	= $queryoperaciones->getcantfilas();  
		
		my $puertoant = -1;
				
		### Ciclo de items específicos para la operación.
		for (my $x_items=0; $x_items<$cantoproveedores; $x_items++)
		{
		
			if ( $puertoant eq -1 )
			{
				$puertoant = $arregloproveedores->[$x_items]{'COD_VENDED'};
				
			}
						
			if ( $arregloproveedores->[$x_items]{'COD_VENDED'} ne $puertoant)
			{
			
				$Std::Config::debugging_digikol->ShowOnDebug(' CAMBIO DE PUERTO -- <br>');
				$operacionaux = Ope::Operacion->new( $conexionbd->conexion(), $arreglooperaciones->[$x_ops]{'id_operacion'});
				
				(my $arreglo_puertos, my $cant_puertos, $txt_errores) = $operacionaux->GetDatosPuertosOperacion();
				
				my $fecha_salida = "";
				my $puerto		 = "";
				
				for (my $x_puertos=0; $x_puertos<$cant_puertos; $x_puertos++)
				{
					if (  $arregloproveedores->[$x_items - 1]{'COD_VENDED'} eq $arreglo_puertos->[$x_puertos]{'puerto_tango'})
					{
						$puerto 		= $arreglo_puertos->[$x_puertos]{'puerto'};
						$fecha_salida 	= $arreglo_puertos->[$x_puertos]{'salida_real'};
					}
				
				}
				
				if ( !$puerto)
				{
				## Puerto no cargado en la operacion o con diferencias de codigo.
				$puerto = $arregloproveedores->[$x_items-1]{'COD_VENDED'};
				
				}
		
				## Puerto nuevo
				if ( $salida eq 'EX')
				{
					$arreglo_listado->[$ind_ope]{'orden'}				= $ind_ope;
					$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}	= $operacionaux->getProperty('nro_ext_operacion');
					$arreglo_listado->[$ind_ope]{'nombre_buque'} 		= $arreglooperaciones->[$x_ops]{'nombre'};
					$arreglo_listado->[$ind_ope]{'puerto'}				= $puerto;
					$arreglo_listado->[$ind_ope]{'sailed'}				= $fecha_salida;
			
				} else {
					#==== Detalle de la Columna Orden
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','orden_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
					$tag->setproperty('content',$ind_ope);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
								
					#==== Detalle de la Columna Nro de Operacion
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','nroop_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
					$tag->setproperty('content',$operacionaux->getProperty('nro_ext_operacion'));
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
										
										
					#==== Detalle de la Columna Buque
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','buque_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$arreglooperaciones->[$x_ops]{'nombre'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
										
					#==== Detalle de la Columna Puerto
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','puerto_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $puerto);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();

					#==== Detalle de la Columna Fecha partida
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','sailed_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $fecha_salida);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
							
					#==== Detalle de la Columna Fecha partida
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','invoice_moo_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_fac_moo'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Fecha partida
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','credit_moo_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_nc_moo'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Fecha partida
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','net_moo_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_fac_moo'} + $arreglo_listado->[$ind_ope]{'importe_nc_moo'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Fecha partida
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','invoice_rpa_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_fac_rpa'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Fecha partida
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','credit_rpa_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_nc_rpa'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Fecha partida
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','net_rpa_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_fac_rpa'} + $arreglo_listado->[$ind_ope]{'importe_nc_rpa'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Fecha partida
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','invoice_rpl_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_fac_rpl'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Fecha partida
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','credit_rpl_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_nc_rpl'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Fecha partida
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','net_rpl_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_fac_rpl'} + $arreglo_listado->[$ind_ope]{'importe_nc_rpl'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Fecha partida
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','invoice_tow_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_fac_tow'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Fecha partida
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','credit_tow_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_nc_tow'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Fecha partida
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','net_tow_' . $x_ops);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_fac_tow'} + $arreglo_listado->[$ind_ope]{'importe_nc_tow'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
								
										
					$listado_html .= "</tr>\n";
								
					
				}	 ## fin titulos puerto.
				$ind_ope 		= $ind_ope + 1;
				$puertoant 		= $arregloproveedores->[$x_items]{'COD_VENDED'};	
				$operacion_fee 	= 0;
				
				
			} ## Fin puerto distinto.
			$Std::Config::debugging_digikol->ShowOnDebug('Puerto :   '  . $arregloproveedores->[$x_items]{'COD_VENDED'} . ': ....' 
																			. $arregloproveedores->[$x_items]{'COD_ARTICU'} . '  --> '
																			. $arregloproveedores->[$x_items]{'importe'} . ' <br>');
				if ( $arregloproveedores->[$x_items]{'COD_ARTICU'} eq 'MOO')
				{
					if ($arregloproveedores->[$x_items]{'T_COMP'} eq 'FAC')
						{$arreglo_listado->[$ind_ope]{'importe_fac_moo'} = $arregloproveedores->[$x_items]{'importe'};}
					
					if ($arregloproveedores->[$x_items]{'T_COMP'} eq 'N/C')
						{$arreglo_listado->[$ind_ope]{'importe_nc_moo'}	= $arregloproveedores->[$x_items]{'importe'};}					
								
				}
				
				if ( $arregloproveedores->[$x_items]{'COD_ARTICU'} eq 'RPA')
				{
					if ($arregloproveedores->[$x_items]{'T_COMP'} eq 'FAC')
						{$arreglo_listado->[$ind_ope]{'importe_fac_rpa'}	= $arregloproveedores->[$x_items]{'importe'};}
					
					if ($arregloproveedores->[$x_items]{'T_COMP'} eq 'N/C')
						{$arreglo_listado->[$ind_ope]{'importe_nc_rpa'}	= $arregloproveedores->[$x_items]{'importe'};}					
								
				}
				if ( $arregloproveedores->[$x_items]{'COD_ARTICU'} eq 'RPL')
				{
					if ($arregloproveedores->[$x_items]{'T_COMP'} eq 'FAC')
						{$arreglo_listado->[$ind_ope]{'importe_fac_rpl'}	= $arregloproveedores->[$x_items]{'importe'};}
					
					if ($arregloproveedores->[$x_items]{'T_COMP'} eq 'N/C')
						{$arreglo_listado->[$ind_ope]{'importe_nc_rpl'}	= $arregloproveedores->[$x_items]{'importe'};}					
								
				}

				if ( $arregloproveedores->[$x_items]{'COD_ARTICU'} eq 'TOW')
				{
					if ($arregloproveedores->[$x_items]{'T_COMP'} eq 'FAC')
						{$arreglo_listado->[$ind_ope]{'importe_fac_tow'}	= $arregloproveedores->[$x_items]{'importe'};}
					
					if ($arregloproveedores->[$x_items]{'T_COMP'} eq 'N/C')
						{$arreglo_listado->[$ind_ope]{'importe_nc_tow'}	= $arregloproveedores->[$x_items]{'importe'};}					
								
				}
				
				if ( $arregloproveedores->[$x_items]{'COD_ARTICU'} eq 'FEE')
				{
					$operacion_fee = 1;
					if ($arregloproveedores->[$x_items]{'T_COMP'} eq 'FAC')
						{$arreglo_listado->[$ind_ope]{'importe_fac_fee'} = $arregloproveedores->[$x_items]{'importe'};}
					
					if ($arregloproveedores->[$x_items]{'T_COMP'} eq 'N/C')
						{$arreglo_listado->[$ind_ope]{'importe_nc_fee'}	= $arregloproveedores->[$x_items]{'importe'};}					
								
				}
				$Std::Config::debugging_digikol->ShowOnDebug(' INDICE : ' . $ind_ope . '-- <br>');
				
		
		
		} ## Fin for items x puerto.
		
		## ultimo registro de items.
		if ( $arreglo_listado->[$ind_ope]{'importe_fac_moo'} or $arreglo_listado->[$ind_ope]{'importe_nc_moo'} or
			 $arreglo_listado->[$ind_ope]{'importe_fac_rpa'} or $arreglo_listado->[$ind_ope]{'importe_nc_rpa'} or
			 $arreglo_listado->[$ind_ope]{'importe_fac_rpl'} or $arreglo_listado->[$ind_ope]{'importe_nc_rpl'} or
			 $arreglo_listado->[$ind_ope]{'importe_fac_tow'} or $arreglo_listado->[$ind_ope]{'importe_nc_tow'} or 
			 $operacion_fee 
			)
		{
		
			$operacionaux = Ope::Operacion->new( $conexionbd->conexion(), $arreglooperaciones->[$x_ops]{'id_operacion'});
			
			(my $arreglo_puertos, my $cant_puertos, $txt_errores) = $operacionaux->GetDatosPuertosOperacion();
				
			my $fecha_salida = "";
			my $puerto		 = "";
			
			$Std::Config::debugging_digikol->ShowOnDebug(' VENDEDOR  : ' .  $arregloproveedores->[$cantoproveedores-1]{'COD_VENDED'} . '-- <br>');
				
			for (my $x_puertos=0; $x_puertos<$cant_puertos; $x_puertos++)
			{
				$Std::Config::debugging_digikol->ShowOnDebug(' VENDEDOR  : ' .  $arregloproveedores->[$cantoproveedores-1]{'COD_VENDED'} . '-- <br>');
				$Std::Config::debugging_digikol->ShowOnDebug(' Puerto ISA TANGO  : ' .  $arreglo_puertos->[$x_puertos]{'puerto_tango'} . '-- <br>');
				if (  $arregloproveedores->[$cantoproveedores-1]{'COD_VENDED'} eq $arreglo_puertos->[$x_puertos]{'puerto_tango'})
				{
					$Std::Config::debugging_digikol->ShowOnDebug(' Puerto ISA  : ' .  $arreglo_puertos->[$x_puertos]{'puerto'} . '-- <br>');
					$puerto 		= $arreglo_puertos->[$x_puertos]{'puerto'};
					$fecha_salida 	= $arreglo_puertos->[$x_puertos]{'salida_real'};
				}
			
			}
			
			if ( !$puerto)
			{
				## Puerto no cargado en la operacion o con diferencias de codigo.
				$puerto = $arregloproveedores->[$cantoproveedores-1]{'COD_VENDED'};
				
			}
			## Puerto nuevo
			if ( $salida eq 'EX')
			{
				$arreglo_listado->[$ind_ope]{'orden'}				= $ind_ope;
				$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}	= $operacionaux->getProperty('nro_ext_operacion');
				$arreglo_listado->[$ind_ope]{'nombre_buque'} 		= $arreglooperaciones->[$x_ops]{'nombre'};
				$arreglo_listado->[$ind_ope]{'puerto'}				= $puerto;
				$arreglo_listado->[$ind_ope]{'sailed'}				= $fecha_salida;
			
			} else {
				$listado_html .= "<tr>\n";
					
				#==== Detalle de la Columna Orden
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','orden_' . $x_ops);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				$tag->setproperty('content',$ind_ope);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
							
				#==== Detalle de la Columna Nro de Operacion
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','nroop_' . $x_ops);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				$tag->setproperty('content',$operacionaux->getProperty('nro_ext_operacion'));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
									
									
				#==== Detalle de la Columna Buque
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','buque_' . $x_ops);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$arreglooperaciones->[$x_ops]{'nombre'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
									
				#==== Detalle de la Columna Puerto
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','puerto_' . $x_ops);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $puerto);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Fecha partida
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','sailed_' . $x_ops);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$fecha_salida);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
						
				#==== Detalle de la Columna Fecha partida
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','invoice_moo_' . $x_ops);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_fac_moo'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Fecha partida
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','credit_moo_' . $x_ops);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_nc_moo'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Fecha partida
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','net_moo_' . $x_ops);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_fac_moo'} + $arreglo_listado->[$ind_ope]{'importe_nc_moo'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Fecha partida
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','invoice_rpa_' . $x_ops);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_fac_rpa'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Fecha partida
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','credit_rpa_' . $x_ops);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_nc_rpa'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Fecha partida
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','net_rpa_' . $x_ops);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_fac_rpa'} + $arreglo_listado->[$ind_ope]{'importe_nc_rpa'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Fecha partida
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','invoice_rpl_' . $x_ops);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_fac_rpl'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Fecha partida
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','credit_rpl_' . $x_ops);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_nc_rpl'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Fecha partida
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','net_rpl_' . $x_ops);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_fac_rpl'} + $arreglo_listado->[$ind_ope]{'importe_nc_rpl'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Fecha partida
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','invoice_tow_' . $x_ops);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_fac_tow'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Fecha partida
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','credit_tow_' . $x_ops);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_nc_tow'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Fecha partida
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','net_tow_' . $x_ops);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $arreglo_listado->[$ind_ope]{'importe_fac_tow'} + $arreglo_listado->[$ind_ope]{'importe_nc_tow'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
							
									
				$listado_html .= "</tr>\n";
				
			}
			$ind_ope 		= $ind_ope + 1;
			$operacion_fee 	= 0;
		}
		
				
	} ## Fin for x operaciones
	
	$Std::Config::debugging_digikol->ShowOnDebug('Cant operaciones con items :   '  . $ind_ope . ' <br>'); 
	if ( $salida eq 'EX')
		{ $listado_html = imprimoItemsxClientesExcel($arreglo_listado, $ind_ope);}
	else 
		{$listado_html .= "</table>\n";}	
	
	
			
	return $listado_html;
    
} 

sub imprimoItemsxClientesExcel()
{

	my $arreglo_listado  = shift;
	my $cant_operaciones = shift;
	
	my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "ReporteItemsxcliente" . $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('Cantidad operaciones : ' . $cant_operaciones . ' <br>'); 
	open F_LOG, "> ../../log/ReporteItemsxcliente.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
		$worksheet->set_column(0, 0, 6);  # Orden
	    $worksheet->set_column(1, 1, 8);  # Oper
		$worksheet->set_column(2, 2, 35); # Vessel
		$worksheet->set_column(3, 3, 35);  # Port
		$worksheet->set_column(4, 4, 15); # Sailed
		$worksheet->set_column(5, 5, 20); # invoice art1
		$worksheet->set_column(6, 6, 20); # credit art1
		$worksheet->set_column(7, 7, 20); # net art1
		$worksheet->set_column(8, 8, 20); # invoice art2
		$worksheet->set_column(9, 9, 20); # credit art2
		$worksheet->set_column(10, 10, 20); # net art2
		$worksheet->set_column(11, 11, 20); # invoice art3
		$worksheet->set_column(12, 12, 20); # credit art3
		$worksheet->set_column(13, 13, 20); # net art3
		$worksheet->set_column(14, 14, 20); # invoice art4
		$worksheet->set_column(15, 15, 20); # credit art4
		$worksheet->set_column(16, 16, 20); # net art4

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');
		
		 my $header2 = $workbook->add_format();
	    $header2->set_bold();
	    $header2->set_size(12);
		$header2->set_border(2);
		$header2->set_border_color('black');
		$header2->set_bg_color('yellow');
		
		 my $header3 = $workbook->add_format();
	    $header3->set_bold();
	    $header3->set_size(12);
		$header3->set_border(2);
		$header3->set_border_color('black');
		$header3->set_bg_color('green');
		
		my $header4 = $workbook->add_format();
	    $header4->set_bold();
	    $header4->set_size(12);
		$header4->set_border(2);
		$header4->set_border_color('black');
		$header4->set_bg_color('blue');
		
		my $header5 = $workbook->add_format();
	    $header5->set_bold();
	    $header5->set_size(12);
		$header5->set_border(2);
		$header5->set_border_color('black');
		$header5->set_bg_color('brown');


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
		$worksheet->write($head_line, 0, '', 			$header);
	    $worksheet->write($head_line, 1, '', 			$header);
		$worksheet->write($head_line, 2, '', 			$header);
	    $worksheet->write($head_line, 3, '',			$header);
		$worksheet->write($head_line, 4, '',			$header);
		$worksheet->write($head_line, 5, 'RIVER PLATE PILOTAGE',			$header2);
		$worksheet->write($head_line, 6, '',			$header2);
		$worksheet->write($head_line, 7, '',			$header2);
		$worksheet->write($head_line, 8, 'RIVER PARANA PILOTAGE',			$header3);
		$worksheet->write($head_line, 9, '',	$header3);
		$worksheet->write($head_line, 10, '',			$header3);
		$worksheet->write($head_line, 11, 'MOORING/UNMOORING',			$header4);
		$worksheet->write($head_line, 12, '',	$header4);
		$worksheet->write($head_line, 13, '',			$header4);
		$worksheet->write($head_line, 14, 'TOWAGE SERVICES',			$header5);
		$worksheet->write($head_line, 15, '',$header5);
		$worksheet->write($head_line, 16, '',			$header5);
		$head_line = $head_line + 1;
		$worksheet->write($head_line, 0, 'ORDER', 			$header);
	    $worksheet->write($head_line, 1, 'OPER', 			$header);
		$worksheet->write($head_line, 2, 'VESSEL', 			$header);
	    $worksheet->write($head_line, 3, 'PORT',			$header);
		$worksheet->write($head_line, 4, 'SAILED',			$header);
		$worksheet->write($head_line, 5, 'INVOICE',		$header);
		$worksheet->write($head_line, 6, 'CREDIT',		$header);
		$worksheet->write($head_line, 7, 'NET',			$header);
		$worksheet->write($head_line, 8, 'INVOICE',		$header);
		$worksheet->write($head_line, 9, 'CREDIT',		$header);
		$worksheet->write($head_line, 10, 'NET',		$header);
		$worksheet->write($head_line, 11, 'INVOICE',	$header);
		$worksheet->write($head_line, 12, 'CREDIT',		$header);
		$worksheet->write($head_line, 13, 'NET',		$header);
		$worksheet->write($head_line, 14, 'INVOICE',	$header);
		$worksheet->write($head_line, 15, 'CREDIT',		$header);
		$worksheet->write($head_line, 16, 'NET',		$header);
				
		
		
	my $rec_line = $head_line + 1;	
	for (my $x_operaciones=1; $x_operaciones < $cant_operaciones; $x_operaciones++)
	{
		# Armo Linea
				
		my $net_moo = $arreglo_listado->[$x_operaciones]{'importe_fac_moo'} + $arreglo_listado->[$x_operaciones]{'importe_nc_moo'};
		my $net_rpa = $arreglo_listado->[$x_operaciones]{'importe_fac_rpa'} + $arreglo_listado->[$x_operaciones]{'importe_nc_rpa'};
		my $net_rpl = $arreglo_listado->[$x_operaciones]{'importe_fac_rpl'} + $arreglo_listado->[$x_operaciones]{'importe_nc_rpl'};
		my $net_tow = $arreglo_listado->[$x_operaciones]{'importe_fac_tow'} + $arreglo_listado->[$x_operaciones]{'importe_nc_tow'};
		
		if ( !$arreglo_listado->[$x_operaciones]{'importe_fac_moo'})
			{ $arreglo_listado->[$x_operaciones]{'importe_fac_moo'} = 0.00;	}
			
		if ( !$arreglo_listado->[$x_operaciones]{'importe_nc_moo'})
			{ $arreglo_listado->[$x_operaciones]{'importe_nc_moo'} = 0.00;	}
			
		if ( !$arreglo_listado->[$x_operaciones]{'importe_fac_rpa'})
			{ $arreglo_listado->[$x_operaciones]{'importe_fac_rpa'} = 0.00;	}
			
		if ( !$arreglo_listado->[$x_operaciones]{'importe_nc_rpa'})
			{ $arreglo_listado->[$x_operaciones]{'importe_nc_rpa'} = 0.00;	}	
			
		if ( !$arreglo_listado->[$x_operaciones]{'importe_fac_rpl'})
			{ $arreglo_listado->[$x_operaciones]{'importe_fac_rpl'} = 0.00;	}
			
		if ( !$arreglo_listado->[$x_operaciones]{'importe_nc_rpl'})
			{ $arreglo_listado->[$x_operaciones]{'importe_nc_rpl'} = 0.00;	}
			
		if ( !$arreglo_listado->[$x_operaciones]{'importe_fac_tow'})
			{ $arreglo_listado->[$x_operaciones]{'importe_fac_tow'} = 0.00;	}	

		if ( !$arreglo_listado->[$x_operaciones]{'importe_nc_tow'})
			{ $arreglo_listado->[$x_operaciones]{'importe_nc_tow'} = 0.00;	}				
		
	    $worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'orden'} 			, 	$f_text);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'}	, 	$f_text);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'nombre_buque'}		,   $f_text);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'puerto'}			, 	$f_text);
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'sailed'}			,  	$f_date);
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'importe_fac_rpl'}	,  	$f_price);
		$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'importe_nc_rpl'}	,  	$f_price);
		$worksheet->write($rec_line, 7, $net_rpl												,  	$f_price);
		$worksheet->write($rec_line, 8, $arreglo_listado->[$x_operaciones]{'importe_fac_rpa'}	,  	$f_price);
		$worksheet->write($rec_line, 9, $arreglo_listado->[$x_operaciones]{'importe_nc_rpa'}	,  	$f_price);
		$worksheet->write($rec_line, 10, $net_rpa												,  	$f_price);
		$worksheet->write($rec_line, 11, $arreglo_listado->[$x_operaciones]{'importe_fac_moo'}	,  	$f_price);
		$worksheet->write($rec_line, 12, $arreglo_listado->[$x_operaciones]{'importe_nc_moo'}	,  	$f_price);
		$worksheet->write($rec_line, 13, $net_moo												,  	$f_price);
		$worksheet->write($rec_line, 14, $arreglo_listado->[$x_operaciones]{'importe_fac_tow'}	,  	$f_price);
		$worksheet->write($rec_line, 15, $arreglo_listado->[$x_operaciones]{'importe_nc_tow'}	,  	$f_price);
		$worksheet->write($rec_line, 16, $net_tow												,  	$f_price);
		
		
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
 } # Fin imprimo

 
sub listoHOAYCTM_titulos
{

my $listado_html = "";

		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		
		#==== Header de la Columna Orden
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nro_secuencia');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Orden');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Nro. Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nro_ext_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','OPER');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			
			
		#==== Header de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_buque');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','VESSEL');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Puerto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_puerto');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','PORT');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Sailed
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_item');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','SAILED');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna TOTAL
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_total');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','TOTAL');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Norden
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_Norden');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','NORDEN');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		$listado_html .= "</tr>\n";
		
		return $listado_html;
}


sub listoHOAYCTM 
{


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
	my $salida				= shift;
	
    
	my $listado_html		="";	
    my $ncs_provee_tot    	= 0;	
    my $facts_provee_tot    = 0;
    my $facts_vta_facts_tot = 0;
	my $ncs_vta_tot			= 0;

	if ( $salida ne 'EX')
		{ $listado_html .= &listoHOAYCTM_titulos();}	
	
	my $numero              = "";
	my $saldo               = 0;
	my $arreglo_listado;
	my $f_diferencia		= 0;
	my $operacionaux;
	my $queryst = "";
	my $tot_costos = 0.00;
	
	my $ind_ope	= 0;
	### Ciclo de operaciones del año
	for (my $x_ops=0; $x_ops<$cantoperaciones; $x_ops++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug(' OPERACION  ===========' . $arreglooperaciones->[$x_ops]{'nro_ext_operacion'} .  ' =================<br>');
		$Std::Config::debugging_digikol->ShowOnDebug(' =========== BUSCO COSTOS =================<br>');
		## Estos Artículos son generales, así que no están asociados a ningún puerto.
		$queryst =" SELECT  * ";
		$queryst.=" FROM dbo.ComprobantesFACsProveexOpe('" .$arreglooperaciones->[$x_ops]{'id_operacion'} . "') ";
		$queryst.=" WHERE 1=1 " ;
		$queryst.="   AND descripcion IN ('HOLDS ALLOWANCE', 'CASH TO MASTER') " ;
		$queryst.="   AND id_sucursal = 1 " ; ## Solo para sucursal AR
		$queryst.=" ORDER BY descripcion  " ;
		
		$Std::Config::debugging_digikol->ShowOnDebug(' CONSULTA DE COMPROBANTES COMPRAS X OPE Y ARTICULOS ' . $queryst .  '<br>');
		my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
		$queryoperaciones->querymultiple($queryst);
		my $arregloproveedores	= $queryoperaciones->getfilas();		   
		my $cantoproveedores	= $queryoperaciones->getcantfilas();  
		
		my $total_costos_ope = 0;
		## Ciclo de items específicos para la operación.
		for (my $x_items=0; $x_items<$cantoproveedores; $x_items++)
		{
		
			if ( $arregloproveedores->[$x_items]{'T_COMP'} eq 'N/C')
				{ $arregloproveedores->[$x_items]{'total_factura'} = $arregloproveedores->[$x_items]{'total_factura'} * (-1);}
				
			$total_costos_ope = $total_costos_ope + $arregloproveedores->[$x_items]{'total_factura'};
		}
		
		$Std::Config::debugging_digikol->ShowOnDebug(' =========== TOTAL COSTOS --> ' . $total_costos_ope .  ' =============<br>');
		
		
		if ( $total_costos_ope)
		{
			
			$Std::Config::debugging_digikol->ShowOnDebug(' =========== BUSCO VENTAS =================<br>');
			$operacionaux = Ope::Operacion->new($conexionbd->conexion(), $arreglooperaciones->[$x_ops]{'id_operacion'});
		
			(my $arreglopuertos, my $cant_puertos, $txt_errores) = $operacionaux->GetDatosPuertosOperacion();
			my $puertos = "";
			my $firstP	= 1;
			for ( my $x_puertos=0; $x_puertos< $cant_puertos; $x_puertos++)
			{
			
				$Std::Config::debugging_digikol->ShowOnDebug(' =========== PUERTO:  ' . $arreglopuertos->[$x_puertos]{'puerto_tango'} . '<br>');
				if($arreglopuertos->[$x_puertos]{'puerto_tango'}  )
				{
					if ( !$firstP) 
					{
						$puertos .= ", '" . $arreglopuertos->[$x_puertos]{'puerto_tango'} . "' ";	
					}else{
						$puertos .= "'" . $arreglopuertos->[$x_puertos]{'puerto_tango'} . "' "; 
						$firstP = 0;	
					}
				}	
					
					$ind_ope = $ind_ope + 1;
					$tot_costos = 0.00;
					$queryst =" SELECT  * ";
					$queryst.=" FROM dbo.ComprobantesVtaAR() ";
					$queryst.=" WHERE COD_CLASIF = '" .$arreglooperaciones->[$x_ops]{'nro_ext_operacion'} . "' " ;
					$queryst.="   AND COD_VENDED = '" . $arreglopuertos->[$x_puertos]{'puerto_tango'} . "' " ;
					$queryst.="   AND COD_ARTICU in ('HOA', 'CTM') " ;
					$queryst.="   AND COD_CLIENT IN ('103307' , '101160') " ;
					$queryst.=" ORDER BY COD_VENDED " ;
					
					$Std::Config::debugging_digikol->ShowOnDebug(' CONSULTA DE VENTAS X OPE Y ARTICULOS Y PUERTOS ' . $queryst .  '<br>');
					my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
					$queryoperaciones->querymultiple($queryst);
					my $arregloventas	= $queryoperaciones->getfilas();		   
					my $cantventas		= $queryoperaciones->getcantfilas();  
			
			
					my $total_ventas_ope = 0;
					## Ciclo de items específicos para la operación.
					for (my $x_items=0; $x_items<$cantventas; $x_items++)
					{
				
						$total_ventas_ope = $total_ventas_ope + $arregloventas->[$x_items]{'importe'};
				
					}
					
					$Std::Config::debugging_digikol->ShowOnDebug(' x_puertos ' . $x_puertos .  '<br>');
					if ( $x_puertos == 0)
						{ $tot_costos = $total_costos_ope;}
					
					
					if ( $salida ne 'EX')
					{
						$listado_html .= "<tr>\n";
					
						#==== Detalle de la Columna Orden
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','orden_' . $x_ops);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
						$tag->setproperty('content',$ind_ope);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
										
						#==== Detalle de la Columna Nro de Operacion
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','nroop_' . $x_ops);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
						$tag->setproperty('content',$arreglooperaciones->[$x_ops]{'nro_ext_operacion'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
													
													
						##==== Detalle de la Columna Buque
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','buque_' . $x_ops);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$arreglooperaciones->[$x_ops]{'nombre'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
												
						#==== Detalle de la Columna Puerto
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','puerto_' . $x_ops);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $arreglopuertos->[$x_puertos]{'puerto'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						#==== Detalle de la Columna Fecha partida
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','sailed_' . $x_ops);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $arreglopuertos->[$x_puertos]{'salida_real'} );
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
										
						#==== Detalle de la Columna Costos
						
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','costos_' . $x_ops);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $tot_costos);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
							
						#==== Detalle de la Columna Refacturo
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','venta_' . $x_ops);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$total_ventas_ope);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
								
						$listado_html .= "</tr>\n";
					}else 
					{
						$arreglo_listado->[$ind_ope]{'orden'}				= $ind_ope;
						$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}	= $operacionaux->getProperty('nro_ext_operacion');
						$arreglo_listado->[$ind_ope]{'nombre_buque'} 		= $arreglooperaciones->[$x_ops]{'nombre'};
						$arreglo_listado->[$ind_ope]{'puerto'}				= $arreglopuertos->[$x_puertos]{'puerto'};
						$arreglo_listado->[$ind_ope]{'sailed'}				= $arreglopuertos->[$x_puertos]{'salida_real'};
						$arreglo_listado->[$ind_ope]{'total_costos_ope'}	= $tot_costos;
						$arreglo_listado->[$ind_ope]{'total_ventas_ope'}	= $total_ventas_ope;
					
					
					}	
					
			}  ## Fin For puertos
			$Std::Config::debugging_digikol->ShowOnDebug(' TERMINE LOS PUERTOS STANDARD REVISO SI HAY MAS EN VENTAS<br>');
			## Hay que traer las ventas que no están asociadas a un puerto cargado.
			if ( $puertos )
			{
				$queryst =" SELECT  * ";
				$queryst.=" FROM dbo.ComprobantesVtaAR() ";
				$queryst.=" WHERE COD_CLASIF = '" .$arreglooperaciones->[$x_ops]{'nro_ext_operacion'} . "' " ;
				$queryst.="   AND COD_VENDED not in (" . $puertos . ") " ;
				$queryst.="   AND COD_ARTICU in ('HOA', 'CTM') " ;
				$queryst.="   AND COD_CLIENT IN ('103307' , '101160') " ;
				$queryst.=" ORDER BY COD_VENDED " ;
					
				$Std::Config::debugging_digikol->ShowOnDebug(' VENTAS X OPE Y ARTICULOS Y PUERTOS SIN PUERTOS' . $queryst .  '<br>');
				my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
				$queryoperaciones->querymultiple($queryst);
				my $arregloventas	= $queryoperaciones->getfilas();		   
				my $cantventas		= $queryoperaciones->getcantfilas();  
				
				if ( $cantventas > 0)
				{
					my $total_ventas_ope = 0;
					my $puertoant = -1;
					$ind_ope = $ind_ope + 1;
					## Ciclo de items específicos para la operación.
					for (my $x_items=0; $x_items<$cantventas; $x_items++)
					{
					
						if ( $puertoant eq -1 )
							{$puertoant = $arregloventas->[$x_items]{'COD_VENDED'};	}
								
						if ( $arregloproveedores->[$x_items]{'COD_VENDED'} eq $puertoant)
						{	$total_ventas_ope = $total_ventas_ope + $arregloventas->[$x_items]{'importe'};	}
						else 
						{
							if ( !$ind_ope)
							{
								if ( $x_items == 0)
								{
									$tot_costos = $total_costos_ope;
								} else {
									$tot_costos = 0;
								}
							}	
							## No son iguales
							if ( $salida ne 'EX')
							{
								$listado_html .= "<tr>\n";
							
								#==== Detalle de la Columna Orden
								my $tag = Std::HTMLObject->new();	
								$tag->setproperty('tipo','celda');
								$tag->setproperty('name','orden_' . $x_ops);
								$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
								$tag->setproperty('content',$ind_ope);
								my $atributos=undef;
								$tag->setproperty('atributos',$atributos);
								$listado_html.=$tag->gethtml();
											
								#==== Detalle de la Columna Nro de Operacion
								my $tag = Std::HTMLObject->new();	
								$tag->setproperty('tipo','celda');
								$tag->setproperty('name','nroop_' . $x_ops);
								$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
								$tag->setproperty('content',$arreglooperaciones->[$x_ops]{'nro_ext_operacion'});
								my $atributos=undef;
								$tag->setproperty('atributos',$atributos);
								$listado_html.=$tag->gethtml();
														
														
								##==== Detalle de la Columna Buque
								my $tag = Std::HTMLObject->new();	
								$tag->setproperty('tipo','celda');
								$tag->setproperty('name','buque_' . $x_ops);
								$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
								$tag->setproperty('content',$arreglooperaciones->[$x_ops]{'nombre'});
								my $atributos=undef;
								$tag->setproperty('atributos',$atributos);
								$listado_html.=$tag->gethtml();
													
								#==== Detalle de la Columna Puerto
								my $tag = Std::HTMLObject->new();	
								$tag->setproperty('tipo','celda');
								$tag->setproperty('name','puerto_' . $x_ops);
								$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
								$tag->setproperty('content', $arregloproveedores->[$x_items - 1]{'NOM_VENDED'});
								my $atributos=undef;
								$tag->setproperty('atributos',$atributos);
								$listado_html.=$tag->gethtml();

								#==== Detalle de la Columna Fecha partida
								my $tag = Std::HTMLObject->new();	
								$tag->setproperty('tipo','celda');
								$tag->setproperty('name','sailed_' . $x_ops);
								$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
								$tag->setproperty('content', '' );
								my $atributos=undef;
								$tag->setproperty('atributos',$atributos);
								$listado_html.=$tag->gethtml();
												
								#==== Detalle de la Columna Costos
								my $tag = Std::HTMLObject->new();	
								$tag->setproperty('tipo','celda');
								$tag->setproperty('name','costos_' . $x_ops);
								$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
								$tag->setproperty('content', $tot_costos);
								my $atributos=undef;
								$tag->setproperty('atributos',$atributos);
								$listado_html.=$tag->gethtml();
								
								#==== Detalle de la Columna Refacturo
								my $tag = Std::HTMLObject->new();	
								$tag->setproperty('tipo','celda');
								$tag->setproperty('name','venta_' . $x_ops);
								$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
								$tag->setproperty('content',$total_ventas_ope);
								my $atributos=undef;
								$tag->setproperty('atributos',$atributos);
								$listado_html.=$tag->gethtml();
									
								$listado_html .= "</tr>\n";
							
							}else {
								$arreglo_listado->[$ind_ope]{'orden'}				= $ind_ope;
								$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}	= $operacionaux->getProperty('nro_ext_operacion');
								$arreglo_listado->[$ind_ope]{'nombre_buque'} 		= $arreglooperaciones->[$x_ops]{'nombre'};
								$arreglo_listado->[$ind_ope]{'puerto'}				= $arregloproveedores->[$x_items - 1]{'NOM_VENDED'};
								$arreglo_listado->[$ind_ope]{'sailed'}				= '';
								$arreglo_listado->[$ind_ope]{'total_costos_ope'}	= $tot_costos;
								$arreglo_listado->[$ind_ope]{'total_ventas_ope'}	= $total_ventas_ope;
							
							}

							$total_ventas_ope = 0;	
						}	### fin if.
					
					} ## Fin for de vtas sin puertos proformados.
				}	 ## Fin if de puertos no cargados
			}	
		} ## Fin if existen costos. Si no existen costos no se muestra nada.	
										
						
	} ## Fin for x operaciones
	
	# $Std::Config::debugging_digikol->ShowOnDebug('Cant operaciones con items :   '  . $ind_ope . ' <br>'); 
	 if ( $salida eq 'EX')
		 { 
				$listado_html = imprimoIHoldsandCTMxClientesExcel($arreglo_listado, $ind_ope);
		 }
	else 
		 {$listado_html .= "</table>\n";}	
	
	
			
	return $listado_html;
    
} 

sub imprimoIHoldsandCTMxClientesExcel()
{

	my $arreglo_listado  = shift;
	my $cant_operaciones = shift;
	
	my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "ReporteHoldsandCTM" . $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('Cantidad operaciones : ' . $cant_operaciones . ' <br>'); 
	open F_LOG, "> ../../log/ReporteHoldsandCTM.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
		$worksheet->set_column(0, 0, 6);  # Orden
	    $worksheet->set_column(1, 1, 8);  # Oper
		$worksheet->set_column(2, 2, 35); # Vessel
		$worksheet->set_column(3, 3, 35);  # Port
		$worksheet->set_column(4, 4, 15); # Sailed
		$worksheet->set_column(5, 5, 20); # Total
		$worksheet->set_column(6, 6, 20); # Norden
		

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');
		
		 my $header2 = $workbook->add_format();
	    $header2->set_bold();
	    $header2->set_size(12);
		$header2->set_border(2);
		$header2->set_border_color('black');
		$header2->set_bg_color('yellow');
		
		 my $header3 = $workbook->add_format();
	    $header3->set_bold();
	    $header3->set_size(12);
		$header3->set_border(2);
		$header3->set_border_color('black');
		$header3->set_bg_color('green');
		
		my $header4 = $workbook->add_format();
	    $header4->set_bold();
	    $header4->set_size(12);
		$header4->set_border(2);
		$header4->set_border_color('black');
		$header4->set_bg_color('blue');
		
		my $header5 = $workbook->add_format();
	    $header5->set_bold();
	    $header5->set_size(12);
		$header5->set_border(2);
		$header5->set_border_color('black');
		$header5->set_bg_color('brown');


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
		
		$head_line = $head_line + 1;
		$worksheet->write($head_line, 0, 'ORDER', 			$header);
	    $worksheet->write($head_line, 1, 'OPER', 			$header);
		$worksheet->write($head_line, 2, 'VESSEL', 			$header);
	    $worksheet->write($head_line, 3, 'PORT',			$header);
		$worksheet->write($head_line, 4, 'SAILED',			$header);
		$worksheet->write($head_line, 5, 'TOTAL',			$header);
		$worksheet->write($head_line, 6, 'PAID BY NORDEN',	$header);
		
		
		
	my $rec_line = $head_line + 1;	
	for (my $x_operaciones=1; $x_operaciones < $cant_operaciones; $x_operaciones++)
	{
		# Armo Linea
				
		$worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'orden'} 			, 	$f_text);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'}	, 	$f_text);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'nombre_buque'}		,   $f_text);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'puerto'}			, 	$f_text);
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'sailed'}			,  	$f_date);
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'total_costos_ope'}	,  	$f_price);
		$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'total_ventas_ope'}	,  	$f_price);
		
		
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lisdisbursment.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin imprimo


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





1;
