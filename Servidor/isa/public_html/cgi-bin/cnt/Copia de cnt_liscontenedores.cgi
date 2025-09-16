#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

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
use Cnt::Config;
use Cnt::Container;
use Cnt::Movimiento;
use Std::HTMLObject;
use Tango::Recibo;
use Spreadsheet::WriteExcel;
use MIME::QuotedPrint;
use MIME::Base64;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="liscontenedores";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_container_input	= $param->getparam("id");
### Tipo: Si es popup no genero encabezado de página.
my $tipo				= $param->getparam("tipo");
my $tipo_mov_input		= $param->getparam("tipomov");
my $action				= $param->getparam("action");

if (!($action))
	{$action = "filtros";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";
my $arreglocontenedores ;
my $cantcontenedores = 0;

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);

&PresentoPantalla($action, $tipo, $txt_errores);
	
exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $tipo		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";

	if ($action eq "filtros")
		{
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Cnt::Config::formliscontenedores);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

			#==== Campo ID CONTAINER
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','id_container');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='13';
			$atributos->{'maxlength'}='13';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'id_container'}	= $campoaux->gethtml();
								
			#==== Campo type_code
			my $v_combo_id_type 		= &armocomboTipoContenedor('id_type',$forminput->getfield('id_type'));
			$camposform->{'id_type'}	= $v_combo_id_type->gethtml('Y');

			#==== Campo Tipo Owner
			my $v_combo_tipo_owner 		= &armocomboTipoOwner('tipo_owner',$forminput->getfield('tipo_owner'));
			$camposform->{'tipo_owner'}	= $v_combo_tipo_owner->gethtml();
			
			#==== Campo id owner
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','id_owner');
			$campoaux->setproperty('value',$forminput->getfield('id_owner'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$camposform->{'id_owner'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Campo Estado Contenedores
			my $v_combo_estado 		= Std::ComboTabla->new($conexionbd->conexion(),'id_estado', 'cnt_estados_containers', 'id_estado', 'desc_estado');
			$camposform->{'id_estado'}	= $v_combo_estado->gethtml('Y');

			my $v_combo_lugar		= &armocombolugar('lugar',    $forminput->getfield('lugar'));			
			$camposform->{'lugar'}    		= $v_combo_lugar->gethtml();
			
			my $v_combo_salida		= &armocombosalida('salida',    $forminput->getfield('salida'));			
			$camposform->{'salida'}    		= $v_combo_salida->gethtml();
			
			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Contendores');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Cnt::Config::cgiliscontenedores . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "listar")
		{	
			my $salida = $forminput->getfield('salida');
			if ( $tipo eq 'popup') {
				$salida = "PT";
			}	
			$Std::Config::debugging_digikol->ShowOnDebug('Salida: ' . $salida . '  <br>');
		    ($arreglocontenedores, $cantcontenedores) = ObtengoInfoContenedor($forminput, $tipo_mov_input, $tipo);
            if ( $salida eq "PT")
				{$pantalla=&listoContenedores($arreglocontenedores, $cantcontenedores, $tipo);}
			else  
			    { 
				my $file_name = &ImprimoListadoContenedores($arreglocontenedores, $cantcontenedores); 
				$pantalla = "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Cnt::Config::dirarchivosexcel  . $file_name .  "\">Click Aquí</a>.";
				}
		}
	else
		{ $pantalla = "Acción Inválida";}
	
	
	if ( $action eq "check"){
	
	    print $pantalla ;

	} else {
	
    	#===== ARMO PANTALLA

	    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

		if ($tipo eq "popup")
    		{$mensaje->settemplate($Std::Config::templatehelppopup);}
	    $mensaje->setusuario($usuario);
    	$mensaje->settitulo('Listados de Contenedores');
    	$mensaje->setcuerpo($pantalla);
    	$mensaje->mostrar();
    }
  return 1;
}


sub armocomboTipoContenedor {
	my $campo_tipo		= shift;
	my $tipo_selected 	= shift;
	

	#===========================================
	# Traigo Tipos de contenedor
	#===========================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.="  id_type				 	as id_type, ";
	$queryst.="  type_code				 	as type_code, ";
	$queryst.="  iso_code				 	as iso_code, ";
	$queryst.="  type_name				 	as type_desc ";
	$queryst.=" FROM cnt_containers_types ";
	
	my $queryarticulos	= Std::Query->new($conexionbd->conexion());
	$queryarticulos->querymultiple($queryst);		
	my $arregloarticulos	= $queryarticulos->getfilas();		   
	my $cantarticulos   	= $queryarticulos->getcantfilas();

	my $combotipo= Std::ComboOpciones->new($campo_tipo); 

    for (my $x_articulos=0; $x_articulos<$cantarticulos; $x_articulos++)
	 {
		$combotipo->addopcion($arregloarticulos->[$x_articulos]{'id_type'},$arregloarticulos->[$x_articulos]{'iso_code'} . ' - ' . 
								$arregloarticulos->[$x_articulos]{'type_code'});
	 }
	 
	return $combotipo;
}


sub armocomboTipoOwner{
	my $campo_owner				= shift;
	my $tipo_owner_selected 	= shift;
	
	if (!$tipo_owner_selected)
		{$tipo_owner_selected = "Todos";}
		
	my $combotowner= Std::ComboOpciones->new($campo_owner,$tipo_owner_selected);
	
	$combotowner->addopcion('','Todos');
	$combotowner->addopcion('LINEA','Línea');
	$combotowner->addopcion('LEASING','Leasing');
	$combotowner->addopcion('OTROS','Otros');

	return $combotowner;
}

sub armocombolistado{
	my $tipolistado     	= shift;
	my $listado_selected 	= shift;
	
	if (!$listado_selected)
		{$listado_selected = "OP";}
		
	my $combolistado= Std::ComboOpciones->new($tipolistado,$listado_selected);
	
	$combolistado->addopcion('OP'   ,'OPERACIONES');
	$combolistado->addopcion('DET'  ,'COMPLETO');
	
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

sub armocombolugar{
	my $salida     	= shift;
	my $salida_selected 	= shift;
	
	if (!$salida_selected)
		{$salida_selected = " ";}
		
	my $combosalida= Std::ComboOpciones->new($salida,$salida_selected);
	
	$combosalida->addopcion(' '   ,' ');
	$combosalida->addopcion('1'   ,'En Terminal');
	$combosalida->addopcion('0'  ,'Afuera');
	
	return $combosalida;
}

sub ImprimoListadoContenedores()
{
	my $arregloitems  = shift;
    my $cantitems     = shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "listado_containers.xls";
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
		
	open F_LOG, "> ../../log/generarListadoContainers.log ";
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Cnt::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
	    $worksheet->set_column(0, 5, 20);
	    $worksheet->set_column(1, 1, 50);
	    $worksheet->set_column(2, 2, 40);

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

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
	    $worksheet->write($head_line, 0, 'CONTAINER', 		$header);
	    $worksheet->write($head_line, 1, 'TIPO', 		$header);
		$worksheet->write($head_line, 2, 'FECHA_INGRESO', 		$header);
		$worksheet->write($head_line, 3, 'ULT. MOVIMIENTO', 		$header);
		$worksheet->write($head_line, 4, 'CODIGO REPARACION', 	$header);
	    $worksheet->write($head_line, 5, 'CARGA'  , 		$header);
		
		
	my $rec_line = $head_line + 1;	
	for (my $x_contenedores=0; $x_contenedores < $cantitems; $x_contenedores++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO recorro id_container ' 
											. $arregloitems->[$x_contenedores]{'id_container'}  . '<br>');
		print F_LOG "=================================================================================================\n";
		print F_LOG " Movimiento : " . $arregloitems->[$x_contenedores]{'tipo_mov'} . 
		            " Linea :   " . $arregloitems->[$x_contenedores]{'nro_linea'} . "\n"; 

		my $contenedor	= Cnt::Container->new($conexionbd->conexion());
		$contenedor->setProperty('id_container',$arregloitems->[$x_contenedores]{'id_container'});
		
		
		my $fecha_ingr = $contenedor->getFechaIngresoPrimerMov();
		(my $ult_mov, my $ult_mov_code, my $nro_mov) = $contenedor->ObtengoUltimoMov();
		my $content_codrep = "";
		$Std::Config::debugging_digikol->ShowOnDebug('NRO_MOV: ' . $nro_mov . '<br>');
		if ( $ult_mov_code eq 'RPA') {
			# es un movimiento de autorización de reparacion . Traigo el codigo de reparacioon 
			my $movimientoaux = Cnt::Movimiento->new($conexionbd->conexion(), $nro_mov);
			(my $arreglomov, my $cantitems, my $errores)	= $movimientoaux->getDatosContainersMovimiento($contenedor->getProperty('id_container'));
			$content_codrep = $arreglomov->[0]{'cod_autorizacion'};
		}
		
					
		# Armo Linea
	    $worksheet->write($rec_line, 0, $arregloitems->[$x_contenedores]->{'id_container'} ,   	$f_text);
		$worksheet->write($rec_line, 1, $arregloitems->[$x_contenedores]->{'type_name'}, 		$f_text);
		$worksheet->write($rec_line, 2, $fecha_ingr,    $f_date); 
		$worksheet->write($rec_line, 3, $ult_mov_code, $f_text);
		$worksheet->write($rec_line, 4, $content_codrep, $f_text);
		$worksheet->write($rec_line, 5, $arregloitems->[$x_contenedores]->{'cargo_name'},    $f_text); 
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
	   			

		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_liscontenedores.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin Funcion  Movimientos

sub armoEncabezadoExcel {
	my $p_sep_campo     =    shift;
	my $p_sep_registro  =    shift;
	
	

	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	$txt_encabezado .= "Content-Disposition: attachment;filename=operaciones.xls\n\n";

    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_campo . "Contenedores"   . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
    
    $txt_encabezado .= "ID"	  		  	.	 $p_sep_campo ;
	$txt_encabezado .= "Tipo"	    	. $p_sep_campo ;
	$txt_encabezado .= "Carga"	        . $p_sep_campo ;
	$txt_encabezado .= "Estado"	        . $p_sep_campo ;
	
	
	return $txt_encabezado;		
}


sub ObtengoInfoContenedor(){
     my $forminput   	= shift;
	 my $tipo_mov_input	= shift;
	 my $tipo			= shift;
	 
     
     my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
    
    $queryst.=" SELECT ";
	$queryst.="       cc.id_container ";
	$queryst.="     , cct.type_code	 ";
	$queryst.=" 	, cct.type_name  ";
	$queryst.=" 	, ccc.cargo_code ";
	$queryst.=" 	, ccc.cargo_name ";
	$queryst.=" 	, cc.tipo_owner ";
	$queryst.=" 	, cc.id_owner ";
	$queryst.=" 	, cc.act_estado ";
	$queryst.=" 	, ce.desc_estado ";
	$queryst.=" FROM cnt_containers cc 	LEFT JOIN cnt_containers_cargo ccc ON ( cc.act_cargo = ccc.id_cargo ) ";
	$queryst.=" 						LEFT JOIN cnt_containers_types  cct ON ( cc.id_type = cct.id_type) ";
	$queryst.=" 						LEFT JOIN cnt_estados_containers  ce ON ( cc.act_estado = ce.id_estado), ";
	$queryst.=" 	cnt_cod_movimientos ccod ";
	$queryst.=" WHERE 1 = 1  ";
	$queryst.=" AND cc.act_mov = ccod.tipo_mov ";
	if ($forminput->getfield('id_container') ne "")
		{$queryst.="  AND cc.id_container like '" . $forminput->getfield('id_container') . "%' " ;}
	
	if ($forminput->getfield('tipo_owner') ne "")
		{$queryst.="  AND cc.tipo_owner = '" . $forminput->getfield('tipo_owner') . "' ";}

	if ($forminput->getfield('id_owner') ne "")
		{$queryst.="  AND cc.id_owner = '" . $forminput->getfield('id_owner') . "' ";}
	
	if ($forminput->getfield('id_estado') ne "")
		{$queryst.="  AND cc.act_estado = " . $forminput->getfield('id_estado') . " ";}	
	
	if (($forminput->getfield('lugar') ne " ") and ($tipo ne 'popup'))
		{$queryst.="   AND ccod.mov_mode = " . $forminput->getfield('lugar') . " ";}	
		
	if ( $tipo_mov_input eq 'DAM_PEDAUT' )
		{$queryst.="  AND cc.act_estado in (2,3) ";}

	if ( $tipo_mov_input eq 'DAM_AUTORIZ' )
		{$queryst.="  and  exists  ( 	SELECT 1 
										FROM cnt_mov_containers_det d, cnt_mov_containers_cab mc
										WHERE mc.tipo_mov = 'DAM_PEDAUT' 
										AND mc.nro_mov = d.nro_mov
										AND d.id_container = cc.id_container
										AND d.id_container = cc.id_container 
										AND NOT EXISTS ( select 1 
													FROM cnt_mov_containers_det d1, 
														cnt_mov_containers_cab mc1 
													WHERE mc1.tipo_mov = 'DAM_AUTORIZ' 
													AND mc1.nro_mov = d1.nro_mov 
													AND d1.id_container = cc.id_container
													AND mc.fecha_mov < mc1.fecha_mov  )
										
									) ";
		}	
	## $queryst.="  ORDER BY id_operacion DESC ";
	##$queryst.=" ORDER BY isa_operaciones_cab.nro_ext_operacion DESC "; 
	## Se agrega este substring para que liste las operaciones por año y numero...sino las va intercalando.
	$queryst.=" ORDER BY cc.id_container ";
    
			
	$Std::Config::debugging_digikol->ShowOnDebug('Listado Gestion query: ' . $queryst . '  <br>');                         
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones		= $queryoperaciones->getcantfilas();
	
	
	return ($arreglooperaciones, $cantoperaciones);  
}     
###########################################
# Listado Completo de las Operaciones
###########################################
sub listoGestionOperaciones(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
    
    my $listado_html	="";		
	$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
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

	#==== Header de la Columna Cliente
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cliente');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Cliente');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Fecha de Partida
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha_partida');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha.Partida');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Total Proformado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_proformado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Proformado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	
    #==== Header de la Columna Total Ajustado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_ajustado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Ajustado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Pagado a proveedores
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_pagado_proveedores');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fact. de proveedores');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna PRO-PRC
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_pro_prc');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','PRO-PRC');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Cobrado de Clientes
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_recibos');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Adel. de Clientes');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna O/Ps
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_ops');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Pagos Realizados');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna N/Cs
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_ncs');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','N/Cs');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	#==== Header de la Columna Liquidado
#	my $tag = Std::HTMLObject->new();	
#	$tag->setproperty('tipo','celda');
#	$tag->setproperty('name','tit_liquidado');
#	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
#	$tag->setproperty('content','Liquidado');
#	my $atributos=undef;
#	$tag->setproperty('atributos',$atributos);
#	$listado_html.=$tag->gethtml();
#	
	#==== Header de la Columna Saldo
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_saldo');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Saldo');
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

	
	my $fecha_partida       = "";
	my $op_totales          = "";
	my $numero              = "";
	my $saldo               = 0;
	my $tot_proformado      = 0;
	my $tot_desc_inv_cotiz  = 0;
	my $tot_ajustado        = 0;
	my $tot_desc_inv_real   = 0;
	my $tot_fact_provee     = 0;
	my $importe_adelantado_tot = 0;
	my $tot_adel_cli        = 0;
	my $tot_subtotal        = 0;
	my $tot_liquidado       = 0;
	my $tot_ops             = 0;
	my $tot_ncs             = 0;
	my $tot_saldo           = 0;
	
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
	            $listado_html .= "<tr>\n";
				my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglooperaciones->[$x_operaciones]{'id_operacion'});
	            $fecha_partida      = $operacionaux->getFechaPartida();
	            
	            $op_totales         = $operacionaux->getTotalImportesOperacion();
	            
	            my $pagado_x_ope    = $operacionaux->GetImportePagadoPorOperacion();
	            
	            my $creditos_x_ope    = $operacionaux->GetImporteNCs();
	            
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
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_cliente'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Fecha Partida
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fecha_partida_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $fecha_partida);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				
		        #==== Detalle de la Columna Total Proformado
		        $tot_proformado = $tot_proformado + $op_totales->{'total_cotiz'};
		        $numero = Std::Numero->new($op_totales->{'total_cotiz'});
		        my $content	= $numero->FormatoNumero('MONEDA');

		        my $tag = Std::HTMLObject->new();	
		        $tag->setproperty('tipo','celda');
		        $tag->setproperty('name','total_cotiz_' . $x_operaciones);
		        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		        $tag->setproperty('content',$content);
		        my $atributos=undef;
		        $tag->setproperty('atributos',$atributos);
		        $listado_html.=$tag->gethtml();

		        
		        #==== Detalle de la Columna Total Ajustado
		        $tot_ajustado = $tot_ajustado + $op_totales->{'total_real'};
		        $numero = Std::Numero->new($op_totales->{'total_real'});
		        my $content	= $numero->FormatoNumero('MONEDA');

		        my $tag = Std::HTMLObject->new();	
		        $tag->setproperty('tipo','celda');
		        $tag->setproperty('name','total_real_' . $x_operaciones);
		        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		        $tag->setproperty('content',$content);
		        my $atributos=undef;
		        $tag->setproperty('atributos',$atributos);
		        $listado_html.=$tag->gethtml();

		        
		        #==== Detalle de la Columna Total Factura de proveedores
		        my $totalFacturasxOpe = $operacionaux->getTotalFacturasxOperacion();
		        $tot_fact_provee = $tot_fact_provee + $totalFacturasxOpe; 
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
		        
		        #==== Detalle de la Columna Total PRO-PRC
		        my $importePROPRC = $operacionaux->getImporteAdelProveeOperacion();
		        $importe_adelantado_tot = $importe_adelantado_tot + $importePROPRC;
            	my $numero = Std::Numero->new($importePROPRC);
	            my $content=$numero->FormatoNumero('MONEDA');

		        my $tag = Std::HTMLObject->new();	
		        $tag->setproperty('tipo','celda');
		        $tag->setproperty('name','total_pro-prc_' . $x_operaciones);
		        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		        $tag->setproperty('content',$content);
		        my $atributos=undef;
		        $tag->setproperty('atributos',$atributos);
		        $listado_html.=$tag->gethtml();
		        
		        my $obj_re= Tango::Recibo->new($conexionbd->conexion());
		        my $imp_adel_cli    = $obj_re->getImporteRecibosAplicados($operacionaux->getProperty('id_operacion'));
		        
		        #==== Detalle de la Columna Total Adelantado Cliente
		        $tot_adel_cli = $tot_adel_cli + $imp_adel_cli;
		        $numero = Std::Numero->new($imp_adel_cli);
		        my $content	= $numero->FormatoNumero('MONEDA');

		        my $tag = Std::HTMLObject->new();	
		        $tag->setproperty('tipo','celda');
		        $tag->setproperty('name','total_adelantado_cliente_' . $x_operaciones);
		        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		        $tag->setproperty('content',$content);
		        my $atributos=undef;
		        $tag->setproperty('atributos',$atributos);
		        $listado_html.=$tag->gethtml();
		        
		        		        
		        #==== Detalle de la Columna O/Ps
		        $tot_ops += $pagado_x_ope;
		        $numero = Std::Numero->new($pagado_x_ope);
		        my $content	= $numero->FormatoNumero('MONEDA');

		        my $tag = Std::HTMLObject->new();	
		        $tag->setproperty('tipo','celda');
		        $tag->setproperty('name','ops_' . $x_operaciones);
		        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		        $tag->setproperty('content',$content);
		        my $atributos=undef;
		        $tag->setproperty('atributos',$atributos);
		        $listado_html.=$tag->gethtml();
		        
		       
		        #==== Detalle de la Columna N/Cs
		        $tot_ncs += $creditos_x_ope;
		        $numero = Std::Numero->new($creditos_x_ope);
		        my $content	= $numero->FormatoNumero('MONEDA');

		        my $tag = Std::HTMLObject->new();	
		        $tag->setproperty('tipo','celda');
		        $tag->setproperty('name','ncs_' . $x_operaciones);
		        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		        $tag->setproperty('content',$content);
		        my $atributos=undef;
		        $tag->setproperty('atributos',$atributos);
		        $listado_html.=$tag->gethtml();
		        
		        
		         #==== Detalle de la Columna Liquidado
#		        my $obj_preliq= Tango::Preliquidacion->new($conexionbd->conexion());
#		        my $imp_liquidado    = $obj_preliq->getImporteComprobantesAplicados($operacionaux->getProperty('id_operacion'));
#		        $tot_liquidado      = $tot_liquidado + $imp_liquidado;
#		        $numero = Std::Numero->new($imp_liquidado);
#		        my $content	= $numero->FormatoNumero('MONEDA');
#
#		        my $tag = Std::HTMLObject->new();	
#		        $tag->setproperty('tipo','celda');
#		        $tag->setproperty('name','liquidado_' . $x_operaciones);
#		        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
#		        $tag->setproperty('content',$content);
#		        my $atributos=undef;
#		        $tag->setproperty('atributos',$atributos);
#		        $listado_html.=$tag->gethtml();
		        
		        #==== Detalle de la Columna Saldo

		        $saldo = $imp_adel_cli - $importePROPRC - $totalFacturasxOpe;
		        $tot_saldo = $tot_saldo + $saldo;
		        $numero = Std::Numero->new($saldo);
		        my $content	= $numero->FormatoNumero('MONEDA');
		        my $nro_estilo = "";
		        if ( $saldo < 0 ){
		            $nro_estilo = $Std::Theme::EstiloCeldaNumeroRojo;
                }else{
                    $nro_estilo = $Std::Theme::EstiloCeldaNumero;
                }    
		        my $tag = Std::HTMLObject->new();	
		        $tag->setproperty('tipo','celda');
		        $tag->setproperty('name','saldo_' . $x_operaciones);
		        $tag->setproperty('clasecss',$nro_estilo);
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
	$listado_html .= "<tr>\n";
	

    if ($cantoperaciones == 0)
	    {$listado_html = "No hay Contenedores.";}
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

        #==== Pie de la Columna Fecha Partida
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_fecha_partida');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Proformado
		my $content="";
		my $numero = Std::Numero->new($tot_proformado);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_proformado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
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


        #==== Pie de la Columna PRO-PRC
		my $content="";
		my $numero = Std::Numero->new($importe_adelantado_tot);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_pro_prc');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

        #==== Pie de la Columna Adelando  de Cliente
		my $content="";
		my $numero = Std::Numero->new($tot_adel_cli);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_adel_cli');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

        
        #==== Pie de la Columna O/Ps
		my $content="";
		my $numero = Std::Numero->new($tot_ops);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_ops');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Pie de la Columna N/Cs
		my $content="";
		my $numero = Std::Numero->new($tot_ncs);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_ncs');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
        #==== Pie de la Columna Liquidado
#		my $content="";
#		my $numero = Std::Numero->new($tot_liquidado);
#		$content=$numero->FormatoNumero('MONEDA');
#
#		my $tag = Std::HTMLObject->new();
#		$tag->setproperty('tipo','celda');
#		$tag->setproperty('name','fin_liquidado');
#		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
#		$tag->setproperty('content',$content);
#		my $atributos=undef;
#		$tag->setproperty('atributos',$atributos);
#		$listado_html.=$tag->gethtml();

        #==== Pie de la Columna Saldo
		my $content="";
		my $numero = Std::Numero->new($tot_saldo);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_saldo');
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
	return $listado_html;
    
    
}
sub listoContenedores(){
    
    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;      
	my $es_popup			= shift;
    
    my $listado_html	="";		
	$listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width=\"95%\">\n";
	$listado_html .= "<tr>\n";
	
	#==== Header de la Columna Contenedor
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cant_container');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Cantidad Total de  contenedores: ' . $cantoperaciones);
	my $atributos=undef;
	$atributos->{'colspan'}='8';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	$listado_html .= "</tr><tr>\n";
	
	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	#==== Header de la Columna Contenedor
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_id_container');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Contenedor');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

    #==== Header de la Columna Id
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_id_type');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Tipo');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Fecha
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha.Ingreso');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Ultimo movimiento
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_ult_mov');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Ult.movimiento');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna cod de reparacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cod_reparacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Cod.Reparación');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	#==== Header de la Columna Carga
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_act_cargo');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Carga');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Estado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_act_estado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Estado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	

	$listado_html .= "</tr>\n";
						
		    for (my $x_index=0; $x_index<$cantcontenedores; $x_index++)
			 {
				my $contenedor	= Cnt::Container->new($conexionbd->conexion());
				$contenedor->setProperty('id_container',$arreglocontenedores->[$x_index]{'id_container'});
				$contenedor->setProperty('act_estado',$arreglocontenedores->[$x_index]{'act_estado'});

				(my $ult_mov, my $ult_mov_code, my $nro_mov) = $contenedor->ObtengoUltimoMov();
				my $content_codrep = "";
				my $arreglomov;
				$Std::Config::debugging_digikol->ShowOnDebug('NRO_MOV: ' . $nro_mov . '<br>');
				if ( $ult_mov_code eq 'RPA' or  $ult_mov_code eq 'RIN') {
					# es un movimiento de autorización de reparacion . Traigo el codigo de reparacioon 
					my $movimientoaux = Cnt::Movimiento->new($conexionbd->conexion(), $nro_mov);
					($arreglomov, my $cantitems, my $errores)	= $movimientoaux->getDatosContainersMovimiento($contenedor->getProperty('id_container'));
					$content_codrep = $arreglomov->[0]{'cod_autorizacion'};
				}
			    $listado_html .= "<tr>\n";
				
				#==== Detalle de la Columna Acciones
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','acciones_' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				if ($ult_mov_code eq 'RIN'){
					$Std::Config::debugging_digikol->ShowOnDebug('tipomov en liscont: ' . $arreglomov->[0]{'tipo_mov'} . '<br>');
					$tag->setproperty('content',$contenedor->getBotonera('',$es_popup, $arreglomov));
				}else{	
					$tag->setproperty('content',$contenedor->getBotonera('',$es_popup));
				}	
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();			 	

				#==== Detalle de la Columna Id
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','id_container_' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				$tag->setproperty('content',$arreglocontenedores->[$x_index]{'id_container'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				
				#==== Detalle de la Columna Id
				my $content	= $arreglocontenedores->[$x_index]{'type_name'};

				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','type_name_' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();


				my $fecha_ingr = $contenedor->getFechaIngresoPrimerMov();
				#==== Detalle de la Columna fecha
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fecha_ingreso_' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$fecha_ingr);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				
				
				#==== Detalle de la Columna Cliente
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','mov_code_' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$ult_mov_code);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Cliente
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cod_rep_' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$content_codrep);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				
				
				#==== Detalle de la Columna Carga
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cargo_' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocontenedores->[$x_index]{'cargo_name'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Cliente
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','act_estado_' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocontenedores->[$x_index]{'desc_estado'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				
			    $listado_html .= "</tr>\n";
			 }

		    $listado_html .= "</table>\n";

			if ($cantoperaciones == 0)
				{$listado_html = "No hay Contenedores.";}
			
	return $listado_html;
		
}
				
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
