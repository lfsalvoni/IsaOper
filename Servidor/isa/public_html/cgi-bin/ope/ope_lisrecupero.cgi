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
use Spreadsheet::WriteExcel;
use Excel::Writer::XLSX;
use MIME::QuotedPrint;
use MIME::Base64;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="lisrecupero";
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
			
			$tempform->setruta($Ope::Config::formlisrecupero);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
					
			#==== Nro Operacion
			# my $campoaux = Std::HTMLObject->new();	
			# $campoaux->setproperty('tipo','text');
			# $campoaux->setproperty('name','nro_ext_operacion');
			# $campoaux->setproperty('value','');
			# my $atributos=undef;
			# $atributos->{'size'}='10';
			# $atributos->{'maxlength'}='10';
			# $campoaux->setproperty('atributos',$atributos);
			# ##$campoaux->setproperty('validacion','natural');
			# $campoaux->setproperty('nulos','S');
			# $validaciones.= $campoaux->getvalidacionsubmit();
			# $camposform->{'nro_ext_operacion'}	= $campoaux->gethtml();


			#==== Tipo de Comprobante
			my $v_combo_operacion		    = &ArmoComboOperaciones();
			$camposform->{'nro_ext_operacion'}	= $v_combo_operacion->gethtml('Y', '');						
			my $v_combo_salida		= &armocombosalida('salida',    $forminput->getfield('salida'));
			
			###$camposform->{'nro_ext_operacion'}	        = $v_combo_buques->gethtml('Y');
			
			##$camposform->{'buque'}	        = $v_combo_buques->gethtml('Y');
			$camposform->{'salida'}    		= $v_combo_salida->gethtml();
			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Operaciones');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgiadministrativos . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "listar")
	{			
		     
				
			($arreglooperaciones, $cantoperaciones) = ObtengoInfoCabOperacion($forminput);
			
            my $resultado =&listoOperacionesPuertos($arreglooperaciones, $cantoperaciones, $forminput->getfield('salida'));	
			if ( $forminput->getfield('salida') eq 'EX')
				 {$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
			 else	
				{$pantalla=$resultado;}
			
	}		
	else
		{ $pantalla = "Acción Inválida";}
	
	
   	#===== ARMO PANTALLA

    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

    $mensaje->setusuario($usuario);
   	$mensaje->settitulo('Listado Recupero');
   	$mensaje->setcuerpo($pantalla);
   	$mensaje->mostrar();

  return 1;
}

sub armocombolistado{
	my $tipolistado     	= shift;
	my $listado_selected 	= shift;
	
	if (!$listado_selected)
		{$listado_selected = "BUQ";}
	
	my $combolistado= Std::ComboOpciones->new($tipolistado,$listado_selected);
	
	$combolistado->addopcion('BUQ'    ,'BUQUES');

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


sub ArmoComboOperaciones {

	#====================================================================================
	# Traigo Operaciones que estén Nominadas, Con Ordenes de Compra Emitidas o Abiertas.
	#====================================================================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" COD_CLASIF,  ";
	$queryst.=" DESCRIP ";
	$queryst.="FROM isa_2005_solo_informes.dbo.GVA81 ";
	$queryst.=" ORDER BY substring( COD_CLASIF, 5,2) + substring(COD_CLASIF, 1,4) DESC ";
								

     ##$Std::Config::debugging_digikol->ShowOnDebug('Combo Operaciones -> ' . $queryst . "<br> ");            
	my $queryoperacion	= Std::Query->new($conexionbd->conexion());
	$queryoperacion->querymultiple($queryst);
	my $arreglooperacion	= $queryoperacion->getfilas();
	my $cantoperacion   	= $queryoperacion->getcantfilas();

	my $combotipo= Std::ComboOpciones->new('nro_ext_operacion');

    for (my $x_operacion=0; $x_operacion<$cantoperacion; $x_operacion++)
	 {
		$combotipo->addopcion(	$arreglooperacion->[$x_operacion]{'COD_CLASIF'} , 
								$arreglooperacion->[$x_operacion]{'COD_CLASIF'}  . " - " .  $arreglooperacion->[$x_operacion]{'DESCRIP'} );
	 }

	return $combotipo;
}

sub ObtengoInfoCabOperacion()
{
     my $forminput   	= shift;
	 
     
     my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
    
	$queryst.=" SELECT 'VTAS' as modulo  , COD_CLASIF, importe_pesos_vta as importe_pesos, importe_unidades_vta as importe_unidades
					FROM dbo.ImporteModVtaxOpeAR()  WHERE 1 = 1 " ;
					
	if ($forminput->getfield('nro_ext_operacion') ne "")
		{$queryst.="  AND COD_CLASIF = '" . $forminput->getfield('nro_ext_operacion') . "' ";}	
		
	$queryst.=" UNION ALL
				SELECT  'CPA' as modulo  , COD_CLASIF, importe_pesos_cpa as importe_pesos, importe_unidades_cpa as importe_unidades
					FROM dbo.ImporteModCPAxOpeAR() 
				WHERE 1=1 "	
					;
	if ($forminput->getfield('nro_ext_operacion') ne "")
		{$queryst.="  AND COD_CLASIF = '" . $forminput->getfield('nro_ext_operacion') . "' ";}
					
	$queryst.=" ORDER BY  COD_CLASIF ";

			
	$Std::Config::debugging_digikol->ShowOnDebug('Listado Gestion query: ' . $queryst . '  <br>');                         
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones		= $queryoperaciones->getcantfilas();
	
	return ($arreglooperaciones, $cantoperaciones);  
}


###########################################
# Listado de Operaciones con detalle de puertos
###########################################
sub listoOperacionesPuertos(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
	my $salida				= shift;
	my $filtro_fecha		= shift;
    
	my $listado_html	="";		
	if ( $salida ne 'EX'){
    
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
			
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
		
		#==== Header de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_estado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Estado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_vtas_pesos');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Vtas $$');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cpa_pesos');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Cpas $$');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cpa_pesos');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Diferencia $$');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		#==== Header de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_vtas_usd');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Ventas USD');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		
		#==== Header de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cpa_usd');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Cpas USD');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cpa_pesos');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Diferencia USD');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
	}	
	
	my $fecha_partida       = "";
	my $op_totales          = "";
	my $numero              = "";
	my $saldo               = 0;
	my $tot_proformado      = 0;
	my $tot_ajustado        = 0;
	my $tot_fact_provee     = 0;
	my $tot_adel_cli        = 0;
	my $tot_subtotal        = 0;
	my $tot_saldo           = 0;
	my $tot_fact_cliente	= 0;
	
	my $opeant		= 0;
	my $arreglo_listado;
	my $operacionaux = Ope::Operacion->new($conexionbd->conexion());
	
	my $ind_ope	= 0;
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
	     
		if ( !$opeant)	
		{ 
				$opeant 					=  $arreglooperaciones->[$x_operaciones]{'COD_CLASIF'}; 
				
				my $queryst 				=" SELECT DESCRIP as buque 	FROM isa_2005_solo_informes.dbo." . $Tango::Config::tablaoperaciones . "  WHERE COD_CLASIF = '" . $opeant . "' ";
				my $query					= Std::Query->new($conexionbd->conexion());
				my $codclasif_descrip_rec	= $query->queryrecord($queryst);
				$Std::Config::debugging_digikol->ShowOnDebug('Listado Gestion query: ' . $queryst . '  <br>'); 
				$Std::Config::debugging_digikol->ShowOnDebug('ind_ope: ' . $ind_ope . '  <br>'); 				
				$arreglo_listado->[$ind_ope]{'buque'}  				= $codclasif_descrip_rec->{'buque'};
				$arreglo_listado->[$ind_ope]{'nro_ext_operacion'} 	= $arreglooperaciones->[$x_operaciones]{'COD_CLASIF'};
				$operacionaux->getIdfromNroExterno($arreglooperaciones->[$x_operaciones]{'COD_CLASIF'});
				
				$operacionaux->getEstadoActualOperacion();
				$arreglo_listado->[$ind_ope]{'estado'} 	= $operacionaux->getProperty('desc_estado_actual');
		}
			
				
		if ( $opeant eq $arreglooperaciones->[$x_operaciones]{'COD_CLASIF'} )
		{
			
				$Std::Config::debugging_digikol->ShowOnDebug('Modulo : ' . $arreglooperaciones->[$x_operaciones]{'modulo'} . '  <br>'); 
				$Std::Config::debugging_digikol->ShowOnDebug('Ope : ' .$arreglo_listado->[$ind_ope]{'nro_ext_operacion'} . '  <br>'); 
								
				if (  $arreglooperaciones->[$x_operaciones]{'modulo'} eq 'VTAS')
				{
					$arreglo_listado->[$ind_ope]{'ventas_pesos'}		= $arreglooperaciones->[$x_operaciones]{'importe_pesos'};
					$arreglo_listado->[$ind_ope]{'ventas_usd'} 			= $arreglooperaciones->[$x_operaciones]{'importe_unidades'};
					
					$Std::Config::debugging_digikol->ShowOnDebug('VTAS pesos : ' 	. $arreglo_listado->[$ind_ope]{'ventas_pesos'} 	. '  <br>'); 
					$Std::Config::debugging_digikol->ShowOnDebug('VTAS unidades : ' . $arreglo_listado->[$ind_ope]{'ventas_usd'} 	. '  <br>'); 
				}
				if (  $arreglooperaciones->[$x_operaciones]{'modulo'} eq 'CPA')
				{
					$arreglo_listado->[$ind_ope]{'cpa_pesos'}		= $arreglooperaciones->[$x_operaciones]{'importe_pesos'};
					$arreglo_listado->[$ind_ope]{'cpa_usd'} 		= $arreglooperaciones->[$x_operaciones]{'importe_unidades'};
					
					$Std::Config::debugging_digikol->ShowOnDebug('CPA pesos : ' . $arreglo_listado->[$ind_ope]{'cpa_pesos'} . '  <br>'); 
					$Std::Config::debugging_digikol->ShowOnDebug('CPA unidades : ' . $arreglo_listado->[$ind_ope]{'cpa_usd'} . '  <br>'); 
				}
				
				 
		}		
		else 
		{
				$ind_ope++;
				$opeant 					=  $arreglooperaciones->[$x_operaciones]{'COD_CLASIF'}; 
				my $queryst 				=" SELECT DESCRIP as buque 	FROM isa_2005_solo_informes.dbo." . $Tango::Config::tablaoperaciones . "  WHERE COD_CLASIF = '" . $opeant . "' ";
				my $query					= Std::Query->new($conexionbd->conexion());
				my $codclasif_descrip_rec	= $query->queryrecord($queryst);
				$Std::Config::debugging_digikol->ShowOnDebug('Listado Gestion query: ' . $queryst . '  <br>');  
				$arreglo_listado->[$ind_ope]{'buque'}  				= $codclasif_descrip_rec->{'buque'};
				$arreglo_listado->[$ind_ope]{'nro_ext_operacion'} 	= $arreglooperaciones->[$x_operaciones]{'COD_CLASIF'};
				$operacionaux->getIdfromNroExterno($arreglooperaciones->[$x_operaciones]{'COD_CLASIF'});
				$operacionaux->getEstadoActualOperacion();
				$arreglo_listado->[$ind_ope]{'estado'} 	= $operacionaux->getProperty( 'desc_estado_actual');
			
				
				if (  $arreglooperaciones->[$x_operaciones]{'modulo'} eq 'VTAS')
				{
					$arreglo_listado->[$ind_ope]{'ventas_pesos'}		= $arreglooperaciones->[$x_operaciones]{'importe_pesos'};
					$arreglo_listado->[$ind_ope]{'ventas_usd'} 			= $arreglooperaciones->[$x_operaciones]{'importe_unidades'};
					
					$Std::Config::debugging_digikol->ShowOnDebug('VTAS pesos : ' 	. $arreglo_listado->[$ind_ope]{'ventas_pesos'} 	. '  <br>'); 
					$Std::Config::debugging_digikol->ShowOnDebug('VTAS unidades : ' . $arreglo_listado->[$ind_ope]{'ventas_usd'} 	. '  <br>'); 
				}
				if (  $arreglooperaciones->[$x_operaciones]{'modulo'} eq 'CPA')
				{
					$arreglo_listado->[$ind_ope]{'cpa_pesos'}		= $arreglooperaciones->[$x_operaciones]{'importe_pesos'};
					$arreglo_listado->[$ind_ope]{'cpa_usd'} 		= $arreglooperaciones->[$x_operaciones]{'importe_unidades'};
					
					$Std::Config::debugging_digikol->ShowOnDebug('CPA pesos : ' . $arreglo_listado->[$ind_ope]{'cpa_pesos'} . '  <br>'); 
					$Std::Config::debugging_digikol->ShowOnDebug('CPA unidades : ' . $arreglo_listado->[$ind_ope]{'cpa_usd'} . '  <br>'); 
				}
				
		}	
		
		
	} # Fin del for de operaciones		
	
	if ($cantoperaciones == 0)
	    {$listado_html = "No hay Operaciones.";}
    else
	 { 	
	 	 
		if ( $salida eq 'EX' ) {
			$listado_html = imprimoListadoPuertosExcel($arreglo_listado, $ind_ope + 1);
		}else{	
        
			$listado_html .= "<tr>\n";
			$listado_html .= imprimoListadoPuertos($arreglo_listado, $ind_ope);
			
			
			
			
		}
	}		
	return $listado_html;
    
}



sub imprimoListadoPuertos
{

	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
	my $tot_cpas_pesos 		= 0;
	my $tot_ventas_pesos 	= 0;
	my $tot_cpas_usd 		= 0;
	my $tot_ventas_usd 		= 0;
	my $tot_dif_pesos		= 0;
	my $tot_dif_usd			= 0;
	
	
	my $listado_html = "<tr>";
    
    for (my $x_operaciones=0; $x_operaciones <= $cantoperaciones; $x_operaciones++)
	{
	
		
		#==== Detalle de la Columna Nro de Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglo_listado->[$x_operaciones]{'nro_ext_operacion'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','buque_' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglo_listado->[$x_operaciones]{'buque'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Buque
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','estado_' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglo_listado->[$x_operaciones]{'estado'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		#==== Detalle de la Columna Ventas pesos
		$tot_ventas_pesos = $tot_ventas_pesos + $arreglo_listado->[$x_operaciones]{'ventas_pesos'};
		my $numero = Std::Numero->new($arreglo_listado->[$x_operaciones]{'ventas_pesos'});
		my $content	= $numero->FormatoNumero('MONEDA');
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_venta_pesos_' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		if ($content) 
		{
			$tag->setproperty('content', $content);
		} else { 
			$tag->setproperty('content',"&nbsp");
		}
		
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna compras pesos
		$tot_cpas_pesos = $tot_cpas_pesos + $arreglo_listado->[$x_operaciones]{'cpa_pesos'};
		$numero = Std::Numero->new($arreglo_listado->[$x_operaciones]{'cpa_pesos'});
		$content	= $numero->FormatoNumero('MONEDA');
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_cpa_pesos_' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		if ($content) 
		{
			$tag->setproperty('content', $content);
		} else { 
			$tag->setproperty('content',"&nbsp");
		}
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna compras pesos
		my $dif_pesos = $arreglo_listado->[$x_operaciones]{'ventas_pesos'} - $arreglo_listado->[$x_operaciones]{'cpa_pesos'};
		$tot_dif_pesos = $tot_dif_pesos + $dif_pesos;
		$numero = Std::Numero->new($dif_pesos);
		$content	= $numero->FormatoNumero('MONEDA');
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','dif_pesos_' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		if ($content) 
		{
			$tag->setproperty('content', $content);
		} else { 
			$tag->setproperty('content',"&nbsp");
		}
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Ventas unidades
		$tot_ventas_usd = $tot_ventas_usd + $arreglo_listado->[$x_operaciones]{'ventas_usd'};
		$numero = Std::Numero->new($arreglo_listado->[$x_operaciones]{'ventas_usd'});
		$content	= $numero->FormatoNumero('MONEDA');
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_venta_usd_' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		if ($content) 
		{
			$tag->setproperty('content', $content);
		} else { 
			$tag->setproperty('content',"&nbsp");
		}
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
	
		
		#==== Detalle de la Columna compras pesos
		$tot_cpas_usd = $tot_cpas_usd + $arreglo_listado->[$x_operaciones]{'cpa_usd'};
		$numero = Std::Numero->new($arreglo_listado->[$x_operaciones]{'cpa_usd'});
		$content	= $numero->FormatoNumero('MONEDA');
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','total_cpa_usd_' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		if ($content) 
		{
			$tag->setproperty('content', $content);
		} else { 
			$tag->setproperty('content',"&nbsp");
		}
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna compras pesos
		my $dif_usd = $arreglo_listado->[$x_operaciones]{'ventas_usd'} - $arreglo_listado->[$x_operaciones]{'cpa_usd'};
		$tot_dif_usd = $tot_dif_usd + $dif_usd;
		$numero = Std::Numero->new($dif_usd);
		$content	= $numero->FormatoNumero('MONEDA');
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','dif_pesos_' . $x_operaciones);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		if ($content) 
		{
			$tag->setproperty('content', $content);
		} else { 
			$tag->setproperty('content',"&nbsp");
		}
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		$listado_html.="</tr>";
			
	} # Fin del detalle de movimientos

	$listado_html .= "<tr>";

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
	
	#==== Pie de la Columna Buque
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
	my $numero = Std::Numero->new($tot_ventas_pesos);
	$content=$numero->FormatoNumero('MONEDA');
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_vtas_pesos');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
	$tag->setproperty('content',$content);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Pie de la Columna Ajustado
	my $content="";
	my $numero = Std::Numero->new($tot_cpas_pesos);
	$content=$numero->FormatoNumero('MONEDA');
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_cpas_pesos');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
	$tag->setproperty('content',$content);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Pie de la Columna Ajustado
	my $content="";
	my $numero = Std::Numero->new($tot_dif_pesos);
	$content=$numero->FormatoNumero('MONEDA');
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_dif_pesos');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
	$tag->setproperty('content',$content);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Pie de la Columna Ajustado
	my $content="";
	my $numero = Std::Numero->new($tot_ventas_usd);
	$content=$numero->FormatoNumero('MONEDA');
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_vtas_usd');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
	$tag->setproperty('content',$content);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();


	#==== Pie de la Columna Ajustado
	my $content="";
	my $numero = Std::Numero->new($tot_cpas_usd);
	$content=$numero->FormatoNumero('MONEDA');
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_cpas_usd');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
	$tag->setproperty('content',$content);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Pie de la Columna Ajustado
	my $content="";
	my $numero = Std::Numero->new($tot_dif_usd);
	$content=$numero->FormatoNumero('MONEDA');
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_dif_usd');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
	$tag->setproperty('content',$content);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
	$listado_html .= "</table>\n";	
	
	return $listado_html;
	
}	
sub imprimoListadoPuertosExcel{

	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $file_name = "OperacionesRecupero_" . $$ . ".xlsx";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/generarOperacionesRecupero.log ";
		
	# Creo el Archivo Excel  
	# Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;
	my $workbook  = Excel::Writer::XLSX->new($archivo);
	my $worksheet = $workbook->add_worksheet();

	# Set the column width for columns 1, 2, 3 and 4
	#                            set_codum (  FROM COLUMN, TO COLUMN ,   WIDTH  )
	$worksheet->set_column(0, 0, 15);
	$worksheet->set_column(1, 1, 35);
	$worksheet->set_column(2, 2, 18);
	$worksheet->set_column(2, 10, 18);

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
	
	# Create a format for the stock price
    my $f_date_head = $workbook->add_format();
    $f_date_head->set_bold();
    $f_date_head->set_size(12);
    $f_date_head->set_align('left');
    $f_date_head->set_num_format('dd.mm.yyyy');
	$f_date_head->set_border(2);
	$f_date_head->set_border_color('black');
	$f_date_head->set_bg_color('silver');
	
	# Create a format for the stock price
	my $f_price = $workbook->add_format();
	$f_price->set_size(12);
	$f_price->set_align('right');
	##$f_price->set_num_format('0.00');
	$f_price->set_num_format('#,##0.00');
	$f_price->set_border(1);
	$f_price->set_border_color('black');

	# Create a format for the stock price
	my $f_price_bold = $workbook->add_format();
	$f_price_bold->set_bold();
	$f_price_bold->set_size(12);
	$f_price_bold->set_align('right');
	##$f_price->set_num_format('0.00');
	$f_price_bold->set_num_format('#,##0.00');
	$f_price_bold->set_border(2);
	$f_price_bold->set_border_color('black');
	$f_price_bold->set_bg_color('silver');
		
		
	my $head_line = 0;
		
	$worksheet->write($head_line, 0, 'FECHA: '	   , $header);
	$worksheet->write($head_line, 1,  today->day . '-'. today->month . '-' . today->year  , $f_date_head);
	$worksheet->write($head_line, 2,  ""  , $header);

	$head_line += 1;
		
	$worksheet->write($head_line, 0, 'OPERACION',	$header);
	$worksheet->write($head_line, 1, 'BUQUE', 		$header);
	$worksheet->write($head_line, 2, 'ESTADO ISA',	$header);
	$worksheet->write($head_line, 3, 'VENTAS $$',	$header);
	$worksheet->write($head_line, 4, 'COMPRAS $$',	$header);
	$worksheet->write($head_line, 5, 'DIF $$',		$header);
	$worksheet->write($head_line, 6, 'VENTAS USD',	$header);
	$worksheet->write($head_line, 7, 'COMPRAS USD',	$header);
	$worksheet->write($head_line, 8, 'DIF USD',		$header);
			

    my $tot_ventas_pesos 	= 0;
	my $tot_cpas_pesos     	= 0;
	my $tot_cpas_usd     	= 0;
	my $tot_ventas_usd     	= 0;
	my $tot_dif_pesos     	= 0;
	my $tot_dif_usd 	   	= 0;
	
    $head_line += 1;	
	
	$Std::Config::debugging_digikol->ShowOnDebug('  CANTOPERACIONES ' . $cantoperaciones . '<br>');
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
			# Armo Linea
			$worksheet->write($head_line, 0, $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'} , 	$f_text);
			$worksheet->write($head_line, 1, $arreglo_listado->[$x_operaciones]{'buque'}, 	  			$f_text);
			$worksheet->write($head_line, 2, $arreglo_listado->[$x_operaciones]{'estado'}, 	  			$f_text);
			$worksheet->write($head_line, 3, $arreglo_listado->[$x_operaciones]{'ventas_pesos'}, 	    $f_price);
			$worksheet->write($head_line, 4, $arreglo_listado->[$x_operaciones]{'cpa_pesos'}, 	    	$f_price);
			$worksheet->write($head_line, 5, $arreglo_listado->[$x_operaciones]{'ventas_pesos'} 
												- $arreglo_listado->[$x_operaciones]{'cpa_pesos'} 	,    $f_price);
			$worksheet->write($head_line, 6, $arreglo_listado->[$x_operaciones]{'ventas_usd'}, 	    	$f_price);
			$worksheet->write($head_line, 7, $arreglo_listado->[$x_operaciones]{'cpa_usd'}, 	    	$f_price);
			$worksheet->write($head_line, 8, $arreglo_listado->[$x_operaciones]{'ventas_usd'} 
												- $arreglo_listado->[$x_operaciones]{'cpa_usd'} ,	    $f_price);
												
			$Std::Config::debugging_digikol->ShowOnDebug('  Ventas Pesos :  ' .  $arreglo_listado->[$x_operaciones]{'ventas_pesos'} . '<br>');
			$tot_ventas_pesos 	= $tot_ventas_pesos + $arreglo_listado->[$x_operaciones]{'ventas_pesos'};
			$tot_cpas_pesos 	= $tot_cpas_pesos 	+ $arreglo_listado->[$x_operaciones]{'cpa_pesos'};
			$tot_dif_pesos		= $tot_dif_pesos 	+ ($arreglo_listado->[$x_operaciones]{'ventas_pesos'} - $arreglo_listado->[$x_operaciones]{'cpa_pesos'});
			$tot_ventas_usd 	= $tot_ventas_usd 	+ $arreglo_listado->[$x_operaciones]{'ventas_usd'};
			$tot_cpas_usd 		= $tot_cpas_usd 	+ $arreglo_listado->[$x_operaciones]{'cpa_usd'};
			$tot_dif_usd 		= $tot_dif_usd 		+ ($arreglo_listado->[$x_operaciones]{'ventas_usd'} - $arreglo_listado->[$x_operaciones]{'cpa_usd'});
			
			$head_line += 1;
	
	} # Fin del detalle de movimientos
	# por el corte de control imprimo el ultimo registro
	
	    	
	$worksheet->write($head_line, 0, 'TOTALES	',	$header);
	$worksheet->write($head_line, 1, '', 			$header);
	$worksheet->write($head_line, 2, '', 			$header);
	$worksheet->write($head_line, 3, $tot_ventas_pesos,	$f_price_bold);
	$worksheet->write($head_line, 4, $tot_cpas_pesos,	$f_price_bold);
	$worksheet->write($head_line, 5, $tot_dif_pesos,	$f_price_bold);
	$worksheet->write($head_line, 6, $tot_ventas_usd,	$f_price_bold);
	$worksheet->write($head_line, 7, $tot_cpas_usd,		$f_price_bold);
	$worksheet->write($head_line, 8, $tot_dif_usd ,		$f_price_bold);

	$head_line += 1;
	    
	# Cierro el Archivo Excel 
	$workbook->close();	
		
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lisAdministrativos.cgi - listado Puertos\n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin Funcion  Movimientos
		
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
