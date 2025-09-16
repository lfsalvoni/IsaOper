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
			
			$tempform->setruta($Pag::Config::formfiltroscred);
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
            
			
			my $date  = today('dd-mm-yyyy');
 			my $year  = $date->year;
			my $month = $date->month; 

            my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_desde');
			$campoaux->setproperty('value', '01-'.$month.'-'.$year.' ');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_desde'} = $campoaux->gethtml();
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_hasta');
			$campoaux->setproperty('value', '');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_hasta'} = $campoaux->gethtml();

			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Comprobantes');
			$camposform->{'boton'} 	= $campoaux->gethtml();


			my $v_combo_salida		= &armocombosalida('salida',    $forminput->getfield('salida'));
			$camposform->{'salida'}    		= $v_combo_salida->gethtml();
			
			
			$camposform->{'action_form'}	= $Pag::Config::cgiliscompcreditos . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
	}
	elsif ($action eq "listar")
		
			{
			
			$Std::Config::debugging_digikol->ShowOnDebug('En listar - sucursal : ' . $forminput->getfield('id_sucursal') . '<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('En listar - proveedor : ' . $forminput->getfield('proveedor') . '<br>');
			
			if ( $id_sucursal_input eq "1" || $id_sucursal_input eq "2" || $id_sucursal_input eq "7" || $id_sucursal_input eq "10")
			{
				my $resultado =&listoComprobantesCreditos($id_sucursal_input);	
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
	$mensaje->settitulo('Listado Comprobantes CPA');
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

sub listoComprobantesCreditos {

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
	
	
	my $queryst="";
	$queryst = "SELECT T_COMP, N_COMP, c.COD_CLASIF, c.COD_PROVEE, p.NOM_PROVEE, p.N_CUIT, UNIDADES, COTIZACION, IMPORTE_TO, 
				c.RG_3685_COMPROBANTE_COMPRAS, ".$fechaaux->getSqlServerSelect('c.FECHA_EMIS', 'FECHA_EMIS').", ".$fechaaux->getSqlServerSelect('FECHA_INGRESO', 'FECHA_INGRESO')." , USUARIO_INGRESO, ESTADO, c.INF_IVA, case when c.MON_CTE = 0 then 'DOLARES' ELSE 'PESOS' END AS MONEDA
				from " .$sucursal_aux->getProperty('dblink') . $Tango::Config::tablacomprobantescpa ." c , " .$sucursal_aux->getProperty('dblink') . $Tango::Config::tablaproveedores ." p
				where T_COMP in ( 'FAC', 'N/C', 'N/D')
				and c.COD_PROVEE = p.COD_PROVEE ";


     if ($forminput->getfield('proveedor') ne "" and $forminput->getfield('proveedor') ne "0")
	 {
		 $queryst.="  AND p.id_cpa01 = '" . $forminput->getfield('proveedor') . "' ";
	 }

     if ($forminput->getfield('tipocomp') ne " ")
	 {
		if ( $forminput->getfield('tipocomp') eq 'N/C' )
			{ $queryst.="  AND c.T_COMP IN ('N/C', 'NCI') ";}
		else 
			{ $queryst.="  AND c.T_COMP = '" . $forminput->getfield('tipocomp') . "' ";}
	 }

    if ($forminput->getfield('fecha_desde') and $forminput->getfield('fecha_hasta')) {
		$queryst.="  AND c.fecha_emis BETWEEN '".$forminput->getfield('fecha_desde')."' AND '".$forminput->getfield('fecha_hasta')."' ";
	} elsif ( $forminput->getfield('fecha_desde') ) {
		$queryst.="  AND c.fecha_emis >= '".$forminput->getfield('fecha_desde') ."' ";
	} elsif ( $forminput->getfield('fecha_hasta') ) {
		$queryst.="  AND c.fecha_emis < '".$forminput->getfield('fecha_hasta') ."' ";
	} 

	$queryst.="	order by c.FECHA_EMIS";
	
	$Std::Config::debugging_digikol->ShowOnDebug(' <br> <br> <br>LISTADO DE COMPROBANTES CREDITO -->  ' . $queryst .  " <br>");	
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
		$tag->setproperty('name','tit_t_comp');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','T_COMP');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_n_comp');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','N_COMP');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_n_comp');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','NRO_OPE');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cod_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','COD_PROVEE');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','NOM_PROVEE');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cuit');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','CUIT');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();


		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_monto_usd');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','UNIDADES');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cotizacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','COTIZACION');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_monto_pesos');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','IMPORTE_TO');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_comp_compras');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','COD_AFIP');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_emis');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','FECHA_EMIS');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_ingreso');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','FECHA_INGRESO');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_usuario');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','USUARIO_INGRESO');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_estado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','ESTADO');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_inf_iva');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','INF_IVA?');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_moneda');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','MONEDA');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		$listado_html .= "</tr>\n";
	}
	my $arreglo_listado; 
	my $ind = 0;
	##my $primerfact = 1;
	##my $factant = "";
	##my $totalusd 	= 0.00;
	##my $totalpesos 	= 0.00;
	
    for (my $x_comprobantes=0; $x_comprobantes<$cantcomprobantes; $x_comprobantes++)
	 {

		### Me fijo si es el primer registro
		####
	
##		if ( $primerfact )
##		{
##			$totalusd 		+= $arreglocomprobantes->[$x_comprobantes]{'UNIDADES'};
##			$totalpesos 	+= $arreglocomprobantes->[$x_comprobantes]{'IMPORTE_TO'};
##			$primerfact = 0;
##			$factant = $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} . '-' . $arreglocomprobantes->[$x_comprobantes]{'N_COMP'} ;
##		}
##		if ( $factant ne $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} . '-' . $arreglocomprobantes->[$x_comprobantes]{'N_COMP'} )
##		{
##			$totalusd 		+= $arreglocomprobantes->[$x_comprobantes]{'UNIDADES'};
##			$totalpesos 	+= $arreglocomprobantes->[$x_comprobantes]{'IMPORTE_TO'};
			
			if ( $forminput->getfield('salida') eq 'EX')
			{
						$arreglo_listado->[$ind]{'T_COMP'}	 					= $arreglocomprobantes->[$x_comprobantes]{'T_COMP'};
						$arreglo_listado->[$ind]{'N_COMP'}						= $arreglocomprobantes->[$x_comprobantes]{'N_COMP'};
						$arreglo_listado->[$ind]{'COD_CLASIF'}					= $arreglocomprobantes->[$x_comprobantes]{'COD_CLASIF'};
						$arreglo_listado->[$ind]{'COD_PROVEE'} 					= $arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'};
						$arreglo_listado->[$ind]{'NOM_PROVEE'} 					= $arreglocomprobantes->[$x_comprobantes]{'NOM_PROVEE'};
						$arreglo_listado->[$ind]{'N_CUIT'}						= $arreglocomprobantes->[$x_comprobantes]{'N_CUIT'};
						$arreglo_listado->[$ind]{'UNIDADES'}					= $arreglocomprobantes->[$x_comprobantes]{'UNIDADES'};
						$arreglo_listado->[$ind]{'COTIZACION'}					= $arreglocomprobantes->[$x_comprobantes]{'COTIZACION'};
						$arreglo_listado->[$ind]{'IMPORTE_TO'}					= $arreglocomprobantes->[$x_comprobantes]{'IMPORTE_TO'};
						$arreglo_listado->[$ind]{'RG_3685_COMPROBANTE_COMPRAS'}	= $arreglocomprobantes->[$x_comprobantes]{'RG_3685_COMPROBANTE_COMPRAS'};
						$arreglo_listado->[$ind]{'FECHA_EMIS'}					= $arreglocomprobantes->[$x_comprobantes]{'FECHA_EMIS'};
						$arreglo_listado->[$ind]{'FECHA_INGRESO'}				= $arreglocomprobantes->[$x_comprobantes]{'FECHA_INGRESO'};
						$arreglo_listado->[$ind]{'USUARIO_INGRESO'}				= $arreglocomprobantes->[$x_comprobantes]{'USUARIO_INGRESO'};
						$arreglo_listado->[$ind]{'ESTADO'}						= $arreglocomprobantes->[$x_comprobantes]{'ESTADO'};
						$arreglo_listado->[$ind]{'INF_IVA'}						= $arreglocomprobantes->[$x_comprobantes]{'INF_IVA'};
						$arreglo_listado->[$ind]{'MONEDA'}						= $arreglocomprobantes->[$x_comprobantes]{'MONEDA'};

						$ind++;
			}else 
			{
				$listado_html .= "<tr>\n";
		
				#==== Detalle de laa Columnaa
				
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','T_COMP' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'T_COMP'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','N_COMP' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'N_COMP'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','N_COMP' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'COD_CLASIF'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','COD_PROVEE' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','NOM_PROVEE' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'NOM_PROVEE'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','N_CUIT' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'N_CUIT'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				my $content="";
				my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'UNIDADES'});
				$content=$numero->FormatoNumero('MONEDA');
				
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','UNIDADES' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				my $content="";
				my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'COTIZACION'});
				$content=$numero->FormatoNumero('MONEDA');

				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','COTIZACION' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
						
				my $content="";
				my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'IMPORTE_TO'});
				$content=$numero->FormatoNumero('MONEDA');
				
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','IMPORTE_TO' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','RG_3685_COMPROBANTE_COMPRAS' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'RG_3685_COMPROBANTE_COMPRAS'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','FECHA_EMIS' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'FECHA_EMIS'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','FECHA_INGRESO' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'FECHA_INGRESO'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','USUARIO_INGRESO' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'USUARIO_INGRESO'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','ESTADO' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'ESTADO'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','INF_IVA' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'INF_IVA'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();			

				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','MONEDA' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'MONEDA'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
			
				
				$listado_html .= "</tr>\n";
			} ## Fin impresión en pantalla.
			##$factant = $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} . '-' . $arreglocomprobantes->[$x_comprobantes]{'N_COMP'};
		##} 
		
		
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
	$tag->setproperty('name','tit_cod_clasif_fin');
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
	$tag->setproperty('content', '');
	my $atributos=undef; 
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_comp_compras_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha_emis_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha_ingreso_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_usuario_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_estado_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_inf_iva_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();	
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_moneda_fin');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
	if ($cantcomprobantes == 0)
		{$pantalla = "No hay comprobantes.";}
	else
		{
			if ( $forminput->getfield('salida') eq 'EX' ) {
				$pantalla = imprimoListadoCompCredExcel($arreglo_listado, $ind);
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
	my $file_name = "ComprobantesCreditos_" . $$ . ".xlsx";
	open F_LOG, "> ../../log/ComprobantesCreditos_.log ";
	
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;
	
	my $workbook  = Excel::Writer::XLSX->new($archivo);
	my $worksheet = $workbook->add_worksheet();

	$worksheet->set_column(0, 0, 12); # T_COMP	 					
	$worksheet->set_column(1, 1, 20); # N_COMP						
	$worksheet->set_column(2, 2, 10); #COD_CLASIF 					
	$worksheet->set_column(3, 3, 20);  #COD_PROVEE 					
	$worksheet->set_column(4, 4, 40);  #NOM_PROVEE 					
	$worksheet->set_column(5, 5, 20);  # N_CUIT						
	$worksheet->set_column(6, 6, 15);  # UNIDADES					
	$worksheet->set_column(7, 7, 15);  # COTIZACION					
	$worksheet->set_column(8, 8, 15);  # IMPORTE_TO						
	$worksheet->set_column(9, 9, 15);  # RG_3685_COMPROBANTE_COMPRAS		
	$worksheet->set_column(10,10, 15);  # FECHA_EMIS					
	$worksheet->set_column(11, 11, 15); # FECHA_INGRESO					
	$worksheet->set_column(12, 12, 10); # USUARIO_INGRESO					
	$worksheet->set_column(13, 13, 15); # ESTADO							
	$worksheet->set_column(14, 14, 15); # INF_IVA							
	$worksheet->set_column(15, 15, 15); # MONEDA							
	                                 					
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
		
		$worksheet->write($head_line, 0,  'T_COMP',		$header);
		$worksheet->write($head_line, 1,  'N_COMP',		$header);
		$worksheet->write($head_line, 2,  'COD_CLASIF',	$header);
	   	$worksheet->write($head_line, 3,  'COD_PROVEE',	$header);
		$worksheet->write($head_line, 4,  'NOM_PROVEE',	$header);
		$worksheet->write($head_line, 5,  'CUIT',		$header);
		$worksheet->write($head_line, 6,  'UNIDADES',	$f_price_head);
		$worksheet->write($head_line, 7,  'COTIZACION',	$f_price_head);
		$worksheet->write($head_line, 8,  'IMPORTE_TO',	$f_price_head);
		$worksheet->write($head_line, 9,  'COD_AFIP',	$header);	
		$worksheet->write($head_line, 10, 'FECHA_EMIS',	$header);		
		$worksheet->write($head_line, 11, 'FECHA_INGRESO',	$header);	
		$worksheet->write($head_line, 12, 'USUARIO_INGRESO',	$header);	
		$worksheet->write($head_line, 13, 'ESTADO',		$header);			
		$worksheet->write($head_line, 14, 'INF_IVA?',	$header);
		$worksheet->write($head_line, 15, 'MONEDA',	$header);

		
	my $rec_line = $head_line + 1;	
	my $moneda = ""; 
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		# Armo Linea
		
		$worksheet->write($rec_line, 0,  $arreglo_listado->[$x_operaciones]{'T_COMP'},	 						$f_text);
		$worksheet->write($rec_line, 1,  $arreglo_listado->[$x_operaciones]{'N_COMP'},							$f_text);
		$worksheet->write($rec_line, 2,  $arreglo_listado->[$x_operaciones]{'COD_CLASIF'},						$f_text);
		$worksheet->write($rec_line, 3,  $arreglo_listado->[$x_operaciones]{'COD_PROVEE'}, 						$f_text);
		$worksheet->write($rec_line, 4,  $arreglo_listado->[$x_operaciones]{'NOM_PROVEE'}, 						$f_text);
		$worksheet->write($rec_line, 5,  $arreglo_listado->[$x_operaciones]{'N_CUIT'},							$f_text);
		$worksheet->write($rec_line, 6,  $arreglo_listado->[$x_operaciones]{'UNIDADES'},						$f_price);
		$worksheet->write($rec_line, 7,  $arreglo_listado->[$x_operaciones]{'COTIZACION'},						$f_price);
		$worksheet->write($rec_line, 8,  $arreglo_listado->[$x_operaciones]{'IMPORTE_TO'},						$f_price);
		$worksheet->write($rec_line, 9,  $arreglo_listado->[$x_operaciones]{'RG_3685_COMPROBANTE_COMPRAS'},		$f_text); 
		$worksheet->write($rec_line, 10,  $arreglo_listado->[$x_operaciones]{'FECHA_EMIS'},						$f_date); 
		$worksheet->write($rec_line, 11, $arreglo_listado->[$x_operaciones]{'FECHA_INGRESO'},					$f_date); 
		$worksheet->write($rec_line, 12, $arreglo_listado->[$x_operaciones]{'USUARIO_INGRESO'},					$f_text); 
		$worksheet->write($rec_line, 13, $arreglo_listado->[$x_operaciones]{'ESTADO'},						 	$f_text); 
		$worksheet->write($rec_line, 14, $arreglo_listado->[$x_operaciones]{'INF_IVA'},							$f_text);
		$worksheet->write($rec_line, 15, $arreglo_listado->[$x_operaciones]{'MONEDA'},							$f_text);
			
	
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
		
##		$worksheet->write($rec_line, 0, 'Total General ' , 	$header);
##
##		$worksheet->write($rec_line, 1, ' ' , 	$header);
##		$worksheet->write($rec_line, 2, ' ' , 	$header);
##		$worksheet->write($rec_line, 3, ' ' , 	$header);
##		$worksheet->write($rec_line, 4, ' ' , 	$header);
##		$worksheet->write($rec_line, 5,	$totalusd, 	$f_price_head);
##		$worksheet->write($rec_line, 6, ' ' , 	$header);
##		$worksheet->write($rec_line, 7,	$totalpesos,$f_price_head);
##		$worksheet->write($rec_line, 8,	' ' , 	$header);
##		$worksheet->write($rec_line, 9, ' ' , 	$header);
##		$worksheet->write($rec_line, 10,' ' , 	$header);
##		$worksheet->write($rec_line, 11, ' ' , 	$header);
##		$worksheet->write($rec_line, 12, ' ' , 	$header);
##		$worksheet->write($rec_line, 13, ' ' , 	$header);
		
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
