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
use MIME::QuotedPrint;
use MIME::Base64;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="lisadministrativos";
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
			
			$tempform->setruta($Ope::Config::formlisadministrativos);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
					
			#==== Nro Operacion
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nro_ext_operacion');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='10';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			##$campoaux->setproperty('validacion','natural');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'nro_ext_operacion'}	= $campoaux->gethtml();


			my $v_combo_buques 		= Std::ComboTabla->new($conexionbd->conexion(),'buque', 'isa_buques' , 'id_buque', 'nombre', $forminput->getfield('buque'),'','');
			my $v_combo_listado		= &armocombolistado('tipolistado',$forminput->getfield('tipolistado'));			
			my $v_combo_salida		= &armocombosalida('salida',    $forminput->getfield('salida'));
			
			$camposform->{'buque'}	        = $v_combo_buques->gethtml('Y');
			$camposform->{'tipolistado'}    =  $v_combo_listado->gethtml('N', '', 'value', 'asc');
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
			
			$camposform->{'action_form'}	= $Ope::Config::cgiadministrativos . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "listar")
		{			
		     $Std::Config::debugging_digikol->ShowOnDebug('Tipo Listado : ' . $forminput->getfield('tipolistado') . '  <br>');   
			
			($arreglooperaciones, $cantoperaciones) = ObtengoInfoCabOperacion($forminput);
			
            if($forminput->getfield('tipolistado') eq "BUQ" ) {
					# Llamo al listado de Movimientos
					my $resultado =&listoOperacionesPuertos($arreglooperaciones, $cantoperaciones, $forminput->getfield('salida'));	
					if ( $forminput->getfield('salida') eq 'EX')
						{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
					else	
						{$pantalla=$resultado;}
			} 
			
			
	}		
	else
		{ $pantalla = "Acción Inválida";}
	
	
   	#===== ARMO PANTALLA

    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

    $mensaje->setusuario($usuario);
   	$mensaje->settitulo('Listados Administrativos');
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


sub ObtengoInfoCabOperacion(){
     my $forminput   	= shift;
	 
     
     my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
    
    $queryst.=" SELECT ";
	$queryst.=" isa_buques.id_buque 	as codigo_buque, ";
	$queryst.=" isa_buques.nombre 		as nombre_buque, ";
	$queryst.=" isa_operaciones_cab.* ";
	$queryst.=" FROM isa_operaciones_cab, ";
	$queryst.="		isa_buques ";
	$queryst.=" WHERE isa_operaciones_cab.id_buque	= isa_buques.id_buque ";
	$queryst.=" AND isa_operaciones_cab.tipo		= 'NORMAL' ";
	
	if ($forminput->getfield('nro_ext_operacion') ne "")
		{$queryst.="  AND isa_operaciones_cab.nro_ext_operacion = '" . $forminput->getfield('nro_ext_operacion') . "' ";}
					
	if ($forminput->getfield('buque') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_buque = " . $forminput->getfield('buque');}

	if ($forminput->getfield('year_from') ne "") {
		$queryst.="  AND '20' + substring( isa_operaciones_cab.nro_ext_operacion, 5,2) >= '" . $forminput->getfield('year_from') . "'";
    }

	if ($forminput->getfield('year_to') ne "") {
		$queryst.="  AND '20' + substring( isa_operaciones_cab.nro_ext_operacion, 5,2) <= '" . $forminput->getfield('year_to') . "'";
    }
	
	
	##$queryst.="  ORDER BY isa_operaciones_cab.id_operacion  DESC ";
	if ( $forminput->getfield('tipolistado') eq 'BUQ'){
		$queryst.=" ORDER BY   substring( isa_operaciones_cab.nro_ext_operacion, 5,2) + substring(nro_ext_operacion, 1,4) DESC ";
		$queryst.=         " , isa_buques.id_buque DESC ";

		}	
    ##$queryst.=" ORDER BY isa_operaciones_cab.nro_ext_operacion DESC "; 
			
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
		
		#==== Header de la Columna Puerto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_puerto');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Puerto');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();		
		
		#==== Header de la Columna Puerto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_provincia');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Provincia');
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
	my $arreglo_listado;
	
	my $ind_ope	= 0;
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
	            
		my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglooperaciones->[$x_operaciones]{'id_operacion'});
		##$fecha_partida      = $operacionaux->getFechaPartida();
		## Traigo los puertos
		(my $arreglopuertos, my $cantpuertos, my $errores) = $operacionaux->GetDatosPuertosOperacion('','FECHA');
		my $content	= $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'};
		if (!$content)	{$content	= "Sin asignar";}
		# Recorro los puertos
		for ( my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
		{
			if ( $salida eq 'EX')
			{
				$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}		= $content;
				$arreglo_listado->[$ind_ope]{'nombre_buque'} 			= $arreglooperaciones->[$x_operaciones]{'nombre_buque'};
				$arreglo_listado->[$ind_ope]{'puerto'}	 				= $arreglopuertos->[$x_puertos]{'puerto'};
				$arreglo_listado->[$ind_ope]{'provincia'}	 			= $arreglopuertos->[$x_puertos]{'provincia'};
				##$arreglo_listado->[$ind_ope]{'fecha_partida'} 			= $fecha_partida;
				$ind_ope++;
			}else{		
				$listado_html .= "<tr>\n";
				#==== Detalle de la Columna Nro de Operacion
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','nro_' . $x_operaciones . $x_puertos);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				if ($x_puertos eq 0) {
					$tag->setproperty('content',$content);
				} else { 
					$tag->setproperty('content','');
				} 
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Buque
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','buque_' . $x_operaciones . $x_puertos);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				
				if ($x_puertos eq 0) {
					$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_buque'});
				} else { 
					$tag->setproperty('content','');
				} 				
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Puerto
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','puerto_' . $x_operaciones . $x_puertos);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $arreglopuertos->[$x_puertos]{'puerto'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
								
				#==== Detalle de la Columna Provincia
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','provincia_' . $x_operaciones . $x_puertos);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $arreglopuertos->[$x_puertos]{'provincia'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
							
				#==== Detalle de la Columna Acciones
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','acciones_' . $x_operaciones . $x_puertos);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$operacionaux->getBotonera());
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();	
				$listado_html .= "</tr>\n";		
			}        
		} # Fin de puertos	
	} # Fin del for de operaciones		
	
	if ($cantoperaciones == 0)
	    {$listado_html = "No hay Operaciones.";}
    else
	 { 	
	 
		if ( $salida eq 'EX' ) {
			$listado_html = imprimoListadoPuertosExcel($arreglo_listado, $ind_ope);
		}else{	
        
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
			
			#==== Detalle de la Columna Puerto
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna Provincia
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_provincia');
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
		 	
			$listado_html .= "</table>\n";		
		}
	}		
	return $listado_html;
    
}

sub imprimoListadoPuertosExcel{

	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $file_name = "OperacionesPuertos.xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/generarOperacionesPuertosAdmin.log ";
		
	# Creo el Archivo Excel  
	# Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	my $worksheet = $workbook->add_worksheet();

	# Set the column width for columns 1, 2, 3 and 4
	#                            set_codum (  FROM COLUMN, TO COLUMN ,   WIDTH  )
	$worksheet->set_column(0, 0, 15);
	$worksheet->set_column(1, 1, 30);
	$worksheet->set_column(2, 4, 80);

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
		
		
	my $head_line = 0;
		
	$worksheet->write($head_line, 0, 'FECHA: '	   , $header);
	$worksheet->write($head_line, 1,  today->day . '-'. today->month . '-' . today->year  , $f_date_head);
	$worksheet->write($head_line, 2,  ""  , $header);

	$head_line += 1;
		
	$worksheet->write($head_line, 0, 'OPERACION',	$header);
	$worksheet->write($head_line, 1, 'BUQUE', 		$header);
	$worksheet->write($head_line, 2, 'PUERTOS',		$header);
	$worksheet->write($head_line, 3, 'PROVINCIAS',		$header);
			

    my $corte_control = '-1';
	my $puerto        = '';
	my $provincia     = '';
	my $operacion     = '';
	my $buque         = '';
	my $separador     = '';
    $head_line += 2;	
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		if ( $corte_control eq '-1' ) {
		    $corte_control = $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'} . '_' . $arreglo_listado->[$x_operaciones]{'nombre_buque'};
		}
		
		if ($corte_control ne $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'} . '_' . $arreglo_listado->[$x_operaciones]{'nombre_buque'}) {
			# Armo Linea
			$Std::Config::debugging_digikol->ShowOnDebug('  Buque.... ' . $arreglo_listado->[$x_operaciones]{'buque'} .  '<br>');
			$worksheet->write($head_line, 0, " " . $operacion, 	$f_text);
			$worksheet->write($head_line, 1, $buque, 	  	$f_text);
			$worksheet->write($head_line, 2, $puerto, 	    $f_text);
			$worksheet->write($head_line, 3, $provincia,    $f_text);
			$head_line += 1;
			$puerto     = '';
			$provincia     = '';
			$corte_control = $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'} . '_' . $arreglo_listado->[$x_operaciones]{'nombre_buque'};
		}
		$operacion = $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'};
		$buque     = $arreglo_listado->[$x_operaciones]{'nombre_buque'};
        if ($puerto) {
		    $separador = ', ';
		} else {
		    $separador = '';
		}
		$puerto    = $puerto . $separador . $arreglo_listado->[$x_operaciones]{'puerto'};
		
		if ($provincia) {
		    $separador = ', ';
		} else {
		    $separador = '';
		}
		$provincia    = $provincia . $separador . $arreglo_listado->[$x_operaciones]{'provincia'};

	} # Fin del detalle de movimientos
	# por el corte de control imprimo el ultimo registro	
	$worksheet->write($head_line, 0, " " . $operacion, 	$f_text);
	$worksheet->write($head_line, 1, $buque, 	  	$f_text);
	$worksheet->write($head_line, 2, $puerto, 	    $f_text);
	$worksheet->write($head_line, 3, $provincia,    $f_text);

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
