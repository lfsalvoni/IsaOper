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

my $id_programa="liscontgerenciales";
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
			
			$tempform->setruta($Cnt::Config::formliscontgerenciales);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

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
			
			my $v_combo_listado		= &armocombolistado('tipolistado',$forminput->getfield('tipolistado'));		
			$camposform->{'tipolistado'}    = $v_combo_listado->gethtml();
			
			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Contenedores');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Cnt::Config::cgiliscontgerenciales . "?action=listar";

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
				##my $file_name = &ImprimoListadoContenedores($arreglocontenedores, $cantcontenedores); 
				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Función deshabilitada temporalmente para este reporte...<br><br>";
			    $pantalla .= "<br><br><a href=\"" . $Cnt::Config::cgiliscontgerenciales . "\">Click Aquí</a> para volver al listado ";
							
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
    	$mensaje->settitulo('Listados de Contenedores Gerenciales');
    	$mensaje->setcuerpo($pantalla);
    	$mensaje->mostrar();
    }
  return 1;
}

sub armocombolistado{
	my $tipolistado     	= shift;
	my $listado_selected 	= shift;
	
	if (!$listado_selected)
		{$listado_selected = "DET";}
		
	my $combolistado= Std::ComboOpciones->new($tipolistado,$listado_selected);
	
	$combolistado->addopcion('DET'   ,'RESUMEN');
	
	return $combolistado;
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

sub ImprimoLisGerencialContenedores()
{
	my $arregloitems  = shift;
    my $cantitems     = shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "lisgerencial_containers.xls";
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
	    $worksheet->write($head_line, 0, 'TIPO', 		$header);
		$worksheet->write($head_line, 1, 'CARGA', 		$header);
		$worksheet->write($head_line, 2, 'ESTADO', 		$header);
		$worksheet->write($head_line, 3, 'CANTIDAD', 	$header);
	    
		
		
	my $rec_line = $head_line + 1;	
	for (my $x_contenedores=0; $x_contenedores < $cantitems; $x_contenedores++)
	{
		
		my $contenedor	= Cnt::Container->new($conexionbd->conexion());
				
		
		# Armo Linea
	    $worksheet->write($rec_line, 0, $arregloitems->[$x_contenedores]->{'type_code'} ,  		$f_text);
		$worksheet->write($rec_line, 1, $arregloitems->[$x_contenedores]->{'tz_cargo_code'}, 	$f_text);
		$worksheet->write($rec_line, 2, $contenedor->getDescripcionEstado($arregloitems->[$x_contenedores]{'estado'}),    $f_text); 
		$worksheet->write($rec_line, 3, $arregloitems->[$x_contenedores]{'cant_contenedores'}, $f_text);
		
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


sub ObtengoInfoContenedor(){
     my $forminput   	= shift;
	 my $tipo_mov_input	= shift;
	 my $tipo			= shift;
	 
     
     my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
    
    $queryst.=" SELECT cct.type_code ";	 
	$queryst.=" , ccc.tz_cargo_code  ";
	$queryst.=" , cc.act_estado  estado";
	$queryst.=" , count(*) cant_contenedores ";
	$queryst.=" FROM cnt_containers cc 	LEFT JOIN cnt_containers_cargo ccc ON ( cc.act_cargo = ccc.id_cargo ) ";
	$queryst.=" 						LEFT JOIN cnt_containers_types  cct ON ( cc.id_type = cct.id_type) ";
	$queryst.=" 	, cnt_cod_movimientos ccod ";
	$queryst.=" WHERE 1 = 1  ";
	$queryst.=" 	 AND cc.act_mov = ccod.tipo_mov ";
	if ($forminput->getfield('type_code') ne "")
		{$queryst.="  AND cct.type_code = '" . $forminput->getfield('type_code') . "' ";}
		
	if ($forminput->getfield('id_cargo') ne "")
		{$queryst.="  AND cc.act_cargo = '" . $forminput->getfield('id_cargo') . "' ";}
	
	if ($forminput->getfield('id_estado') ne "")
		{$queryst.="  AND cc.act_estado = " . $forminput->getfield('id_estado') . " ";}	
	
	if (($forminput->getfield('disponible') ne " ") and ($tipo ne 'popup'))
		{$queryst.="   AND ccod.mov_mode = " . $forminput->getfield('disponible') . " ";}	
	
	$queryst.=" group by cct.type_code, ccc.tz_cargo_code, cc.act_estado	";
	
			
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
	$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
	$listado_html .= "<tr>\n";
	
	my $id_tipocont_ant    = -1;
	my $first_round = 1;
	my $cant_tipo	= 0;
	my $cant_total	= 0;
	
	for (my $x_index=0; $x_index<$cantcontenedores; $x_index++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('codigo ' .  $arreglooperaciones->[$x_index]{'type_code'} . '  <br>');  
		$Std::Config::debugging_digikol->ShowOnDebug('codigoant ' . $id_tipocont_ant  . '  <br>');  

		if ($id_tipocont_ant ne $arreglooperaciones->[$x_index]{'type_code'}) 
		{
			$Std::Config::debugging_digikol->ShowOnDebug('Entro por distinto:  <br>');    
			$listado_html .= "</tr>\n";
			$listado_html .= "<tr>\n";
			if ( $first_round != 1 ) 
			{
				#==== Header de la Columna Id
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','tit_id_type' . $x_index);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
				$tag->setproperty('content','Total Tipo : ' . $cant_tipo);
				my $atributos=undef;
				$atributos->{'colspan'}='3';
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				$listado_html .= "</tr>\n";
				$listado_html .= "<tr>\n";
				
				$cant_total = $cant_total + $cant_tipo;
				$cant_tipo = 0;
								
			}else{
				$first_round = 0;
			}	
			
			#==== Header de la Columna Id
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_id_type' . $x_index);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Tipo : ' . $arreglooperaciones->[$x_index]{'type_code'});
			my $atributos=undef;
			$atributos->{'colspan'}='3';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
			$id_tipocont_ant = $arreglooperaciones->[$x_index]{'type_code'}; 
			$listado_html .= "</tr>\n";
			$listado_html .= "<tr>\n";
			
			#==== Header de la Columna Carga
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_id_carga' . $x_index);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Carga');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
			#==== Header de la Columna Estado
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_estado' . $x_index);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Estado');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
			#==== Header de la Columna Cantidad
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_cantidad_' . $x_index);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content','Cantidad ');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
			$listado_html .= "</tr>\n";
			$listado_html .= "<tr>\n";
		}else{
			$listado_html .= "</tr>\n";
			$listado_html .= "<tr>\n";
		}	
		
		#==== Detalle de la Columna Carga
		my $content = $arreglooperaciones->[$x_index]{'tz_cargo_code'};
		if ( !$content){
			$content = "N/I";
		}	
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','carga_' . $x_index);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

				
		#==== Detalle de la Columna Estado
		my $containeraux	= Cnt::Container->new($conexionbd->conexion());
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','estadocont_' . $x_index);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$containeraux->getDescripcionEstado($arreglooperaciones->[$x_index]{'estado'}));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Cantidad
		$cant_tipo = $cant_tipo + $arreglooperaciones->[$x_index]{'cant_contenedores'};
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','cantcont_' . $x_index);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
		$tag->setproperty('content',  $arreglooperaciones->[$x_index]{'cant_contenedores'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			    
		
	 }

				$listado_html .= "</tr>\n";
				$listado_html .= "<tr>\n";
				#====Total Grupo
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','tit_id_type_ultimo');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
				$tag->setproperty('content','Total Tipo : ' . $cant_tipo);
				my $atributos=undef;
				$atributos->{'colspan'}='3';
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				$cant_total = $cant_total + $cant_tipo;
				
				$listado_html .= "</tr>\n";
				$listado_html .= "<tr>\n";
				#==== Total General
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','tit_id_type_ultimo');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
				$tag->setproperty('content','Total General : ' . $cant_total);
				my $atributos=undef;
				$atributos->{'colspan'}='3';
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

 				$listado_html .= "</tr>\n";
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
