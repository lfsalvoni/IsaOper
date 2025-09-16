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
			my $v_combo_type 		= &armocomboTipoContenedor('type_code',$forminput->getfield('type_code'));
			$camposform->{'type_code'}	= $v_combo_type->gethtml('Y');

			my $v_combo_cargo 		= &armocomboTipoCarga('id_cargo',$forminput->getfield('id_cargo'));
			$camposform->{'id_cargo'}	= $v_combo_cargo->gethtml('Y');

			#==== Campo Tipo Owner
			#my $v_combo_tipo_owner 		= &armocomboTipoOwner('tipo_owner',$forminput->getfield('tipo_owner'));
			#$camposform->{'tipo_owner'}	= $v_combo_tipo_owner->gethtml();
			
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
			my $v_combo_estado 			= Std::ComboTabla->new($conexionbd->conexion(),'id_estado', 'cnt_estados_containers', 'id_estado', 'desc_estado');
			$camposform->{'id_estado'}	= $v_combo_estado->gethtml('Y');

			my $v_combo_lugar			= &armocombolugar('disponible',    $forminput->getfield('disponible'));			
			$camposform->{'disponible'} = $v_combo_lugar->gethtml();
			
			my $v_combo_salida		= &armocombosalida('salida',    $forminput->getfield('salida'));			
			$camposform->{'salida'} = $v_combo_salida->gethtml();
			
			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Contenedores');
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
	$queryst.="SELECT DISTINCT ";
	$queryst.="  type_code				 	as type_code, ";
	$queryst.="  type_name				 	as type_desc ";
	$queryst.=" FROM cnt_containers_types ";
	
	my $queryarticulos	= Std::Query->new($conexionbd->conexion());
	$queryarticulos->querymultiple($queryst);		
	my $arregloarticulos	= $queryarticulos->getfilas();		   
	my $cantarticulos   	= $queryarticulos->getcantfilas();

	my $combotipo= Std::ComboOpciones->new($campo_tipo); 
	
	$combotipo->addopcion('','');
    for (my $x_articulos=0; $x_articulos<$cantarticulos; $x_articulos++)
	 {
		$combotipo->addopcion($arregloarticulos->[$x_articulos]{'type_code'},$arregloarticulos->[$x_articulos]{'type_desc'});
	 }
	 
	return $combotipo;
}

sub armocomboTipoCarga {
	my $campo_tipo		= shift;
	my $tipo_selected 	= shift;
	

	#===========================================
	# Traigo Tipos de contenedor
	#===========================================
	my $queryst="";
	$queryst.="SELECT  ";
	$queryst.="  id_cargo				 	as id_cargo, ";
	$queryst.="  cargo_code				 	as cargo_code, ";
	$queryst.="  tz_cargo_code				as tz_cargo_code ";
	$queryst.=" FROM cnt_containers_cargo ";
	
	my $queryarticulos	= Std::Query->new($conexionbd->conexion());
	$queryarticulos->querymultiple($queryst);		
	my $arregloarticulos	= $queryarticulos->getfilas();		   
	my $cantarticulos   	= $queryarticulos->getcantfilas();

	my $combotipo= Std::ComboOpciones->new($campo_tipo); 
	
	$combotipo->addopcion('','');
    for (my $x_articulos=0; $x_articulos<$cantarticulos; $x_articulos++)
	 {
		$combotipo->addopcion($arregloarticulos->[$x_articulos]{'id_cargo'}, $arregloarticulos->[$x_articulos]{'tz_cargo_code'} . ' - ' . $arregloarticulos->[$x_articulos]{'cargo_code'});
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
	
	$combosalida->addopcion(' '   	,' ');
	$combosalida->addopcion('1'   	,'Disponible en Terminal');
	$combosalida->addopcion('2'   	,'Lleno en Terminal');
	$combosalida->addopcion('0'  	,'No disponible');
	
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
	    $worksheet->set_column(0, 1, 20);
	    #$worksheet->set_column(1, 1, 20);
	    $worksheet->set_column(2, 2, 12);
		$worksheet->set_column(3, 4, 20);
		$worksheet->set_column(5, 5, 25);
		$worksheet->set_column(6, 6, 50);
		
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
		$worksheet->write($head_line, 2, 'ESTADO', 		$header);
		$worksheet->write($head_line, 3, 'FECHA_INGRESO', 		$header);
		$worksheet->write($head_line, 4, 'ULT. MOVIMIENTO', 		$header);
		$worksheet->write($head_line, 5, 'CODIGO REPARACION', 	$header);
	    $worksheet->write($head_line, 6, 'CARGA'  , 		$header);
		
		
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
		(my $ult_mov, my $ult_mov_code, my $nro_mov) = $contenedor->ObtengoUltimoMovGeneral();
		my $content_codrep = "";
		$Std::Config::debugging_digikol->ShowOnDebug('NRO_MOV: ' . $nro_mov . '<br>');
		if ( $ult_mov_code eq 'RPA' or  $ult_mov_code eq 'RIN') {
			# es un movimiento de autorización de reparacion . Traigo el codigo de reparacioon 
			my $movimientoaux = Cnt::Movimiento->new($conexionbd->conexion(), $nro_mov);
			(my $arreglomov, my $cantitems, my $errores)	= $movimientoaux->getDatosContainersMovimiento($contenedor->getProperty('id_container'));
			$content_codrep = $arreglomov->[0]{'cod_autorizacion'};
		}
		
		if ( $ult_mov_code eq 'RPD' ){
					#Muestro el último código de reparación.
					(my $l_tipo_mov,
					 my $l_mov_code,
					 my $l_nro_mov,
					 my $l_fecha_mov,
					 $content_codrep) = $contenedor->ObtengoUltimoMovGeneral('DAM_AUTORIZ');
				}			
		# Armo Linea
	    $worksheet->write($rec_line, 0, $arregloitems->[$x_contenedores]->{'id_container'} ,   	$f_text);
		$worksheet->write($rec_line, 1, $arregloitems->[$x_contenedores]->{'type_name'}, 		$f_text);
		$worksheet->write($rec_line, 2, $arregloitems->[$x_contenedores]->{'desc_estado'}, 		$f_text);
		$worksheet->write($rec_line, 3, $fecha_ingr,    $f_date); 
		$worksheet->write($rec_line, 4, $ult_mov_code, $f_text);
		$worksheet->write($rec_line, 5, $content_codrep, $f_text);
		$worksheet->write($rec_line, 6, $arregloitems->[$x_contenedores]->{'cargo_name'},    $f_text); 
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
	$queryst.=" 	, ccc.tz_cargo_code  ";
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
	
	if ($forminput->getfield('type_code') ne "")
		{$queryst.="  AND cc.id_type = cct.id_type AND cct.type_code = '" . $forminput->getfield('type_code') . "' ";}
		
	if ($forminput->getfield('id_cargo') ne "")
		{$queryst.="  AND cc.act_cargo = '" . $forminput->getfield('id_cargo') . "' ";}

	##if ($forminput->getfield('id_owner') ne "")
	##	{$queryst.="  AND cc.id_owner = '" . $forminput->getfield('id_owner') . "' ";}
	
	if ($forminput->getfield('id_estado') ne "")
		{$queryst.="  AND cc.act_estado = " . $forminput->getfield('id_estado') . " ";}	
	
	if (($forminput->getfield('disponible') ne " ") and ($tipo ne 'popup'))
		{$queryst.="   AND ccod.mov_mode = " . $forminput->getfield('disponible') . " ";}	
		
	if ( $tipo_mov_input eq 'DAM_PEDAUT' )
		{
			# Deberían estar en B1 o B2 y dañados pero el movimiento anterior no debería ser ni un RIN ni un RPA
			$queryst.="  AND (cc.act_estado in (2,3) OR cc.act_cargo in ( 4,5 )) ";
			$queryst.="  AND NOT EXISTS ( select 1 
													FROM cnt_mov_containers_det d1, 
														cnt_mov_containers_cab mc1 
													WHERE (mc1.tipo_mov = 'DAM_AUTORIZ' 
													     or mc1.tipo_mov = 'DAM_PEDAUT' )
													AND mc1.nro_mov = d1.nro_mov 
													AND d1.id_container = cc.id_container
													AND mc1.nro_mov  = (select max(mc2.nro_mov) 
													                   from cnt_mov_containers_det d2, 
																			cnt_mov_containers_cab mc2
																	   where d2.id_container = cc.id_container
																		AND mc2.nro_mov = d2.nro_mov 
																		)
										) " ;
		}

	if ( $tipo_mov_input eq 'DAM_AUTORIZ' )
		{	
			$queryst.="  and  exists  ( SELECT 1 
										FROM cnt_mov_containers_det d, cnt_mov_containers_cab mc
										WHERE mc.tipo_mov = 'DAM_PEDAUT' 
										AND mc.nro_mov = d.nro_mov
										AND d.id_container = cc.id_container
										AND NOT EXISTS ( select 1 
													FROM cnt_mov_containers_det d1, 
														cnt_mov_containers_cab mc1 
													WHERE mc1.tipo_mov = 'DAM_AUTORIZ' 
													AND mc1.nro_mov = d1.nro_mov 
													AND d1.id_container = cc.id_container
													AND mc.nro_mov < mc1.nro_mov  )
										
									) ";
		}	
	if ( $tipo_mov_input eq 'MOV_LEAS' )
		{	
			$queryst.="  and  exists  ( SELECT 1 
										FROM cnt_mov_containers_det d, cnt_mov_containers_cab mc
										WHERE mc.tipo_mov = 'RTN_LEAS' 
										AND mc.nro_mov = d.nro_mov
										AND d.id_container = cc.id_container
										AND NOT EXISTS ( select 1 
													FROM cnt_mov_containers_det d1, 
														cnt_mov_containers_cab mc1 
													WHERE mc1.tipo_mov = 'MOV_LEADS' 
													AND mc1.nro_mov = d1.nro_mov 
													AND d1.id_container = cc.id_container
													AND mc.nro_mov < mc1.nro_mov  )
										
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

				(my $ult_mov, my $ult_mov_code, my $nro_mov) = $contenedor->ObtengoUltimoMovGeneral();
				my $content_codrep = "";
				my $arreglomov;
				$Std::Config::debugging_digikol->ShowOnDebug('NRO_MOV: ' . $nro_mov . '<br>');
				if ( $ult_mov_code eq 'RPA' or  $ult_mov_code eq 'RIN') {
					# es un movimiento de autorización de reparacion . Traigo el codigo de reparacioon 
					my $movimientoaux = Cnt::Movimiento->new($conexionbd->conexion(), $nro_mov);
					($arreglomov, my $cantitems, my $errores)	= $movimientoaux->getDatosContainersMovimiento($contenedor->getProperty('id_container'));
					$content_codrep = $arreglomov->[0]{'cod_autorizacion'};
				}
				if ( $ult_mov_code eq 'RPD' ){
					#Muestro el último código de reparación.
					(my $l_tipo_mov,
					 my $l_mov_code,
					 my $l_nro_mov,
					 my $l_fecha_mov,
					 $content_codrep) = $contenedor->ObtengoUltimoMovGeneral('DAM_AUTORIZ');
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
				my $content	= 	$arreglocontenedores->[$x_index]{'type_name'} ;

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
				$tag->setproperty('content',$arreglocontenedores->[$x_index]{'cargo_name'} . "(" . 
								$arreglocontenedores->[$x_index]{'tz_cargo_code'} . ")");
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
