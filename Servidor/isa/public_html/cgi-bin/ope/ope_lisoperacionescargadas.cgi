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
##use Seg::Permisos;
use Ope::Config;
use Ope::OpeListado;
use Ope::Operacion;
use Ope::ProveedorBuque;
use Ope::Sucursal;
use Ope::Cliente;
use Ope::Puerto;
use Std::HTMLObject;
use Tango::Recibo;
use Spreadsheet::WriteExcel;
use Excel::Writer::XLSX;
use MIME::QuotedPrint;
use MIME::Base64;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="lisoperacionescargadas";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_operacion_input	= $param->getparam("id");
my $id_sucursal_input	= $param->getparam("id_sucursal");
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
	my $mov_clie_flag = "N";
	if ($action eq "filtros")
		{
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formlisoperacionescargadas);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
					
			#==== id_cotizacion
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','id_operacion');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='5';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','natural');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'id_operacion'}	= $campoaux->gethtml();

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
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal_input); 
			($camposform->{'id_sucursal'},$camposform->{'cliente'},$camposform->{'script_combos'})= $sucursal_aux->armoComboSucursalesClientes(
																						 $forminput->getfield('id_sucursal')
																						,$forminput->getfield('id_cliente'),
																						'id_sucursal', 'cliente', 'lisoperacionescargadas',
																						$usuario->getProperty('id_usuario'));

			my $v_combo_buques 		= Std::ComboTabla->new($conexionbd->conexion(),'buque', 'isa_buques' , 'id_buque', 'nombre', $forminput->getfield('buque'),'','');
			my $v_combo_anios 		= &armoComboAnio();
			my $v_combo_estados 	= &ArmoComboEstados('id_estado', $forminput->getfield('id_estado'));
			my $v_combo_salida		= &armocombosalida('salida',    $forminput->getfield('salida'));
			
			$camposform->{'buque'}	        = $v_combo_buques->gethtml('Y');
			$camposform->{'anio'}      		= $v_combo_anios->gethtml('', '', 'key', 'desc');
			$camposform->{'id_estado'}      = $v_combo_estados->gethtml('Y');
			$camposform->{'salida'}    		= $v_combo_salida->gethtml();
			$camposform->{'script_campos'}  = &armoJavaScript;
			
			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Operaciones');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgilisoperacionescargadas . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "listar")
		{			
			($arreglooperaciones, $cantoperaciones) = ObtengoInfoCabOperacion($forminput);					
			my $resultado =&listoOperaciones($arreglooperaciones, $cantoperaciones, $forminput->getfield('salida'));	
			if ( $forminput->getfield('salida') eq 'EX')
				{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
			else	
				{$pantalla=$resultado;}
						
	}		
	else
		{ $pantalla = "Acción Inválida";}
	

	# if ($action eq "listar" and $forminput->getfield('salida') eq "EX" ) {
	
	    # print $pantalla ;

	 # } else {
	
    	#===== ARMO PANTALLA

	    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	    $mensaje->setusuario($usuario);
    	$mensaje->settitulo('Listados de Operaciones');
    	$mensaje->setcuerpo($pantalla);
    	$mensaje->mostrar();
    ##}
  return 1;
}

sub armoJavaScript{

	my $txt_java="";

	$txt_java .= "<SCRIPT>\n";
	$txt_java .= "  <!--\n";
	$txt_java .= "    function hideDate(x){\n";
#	$txt_java .= "      alert(x)\n";
	$txt_java .= "      if (x == 'BLIQ'){\n";
#	$txt_java .= "         alert('iguales a BLIQ')\n";
#	Fecha desde 
#	$txt_java .= "        var temp=document.lisoperacionescargadas.fecha_desde\n";
#	$txt_java .= "        var newObject = document.createElement('input');\n";
#	$txt_java .= "                           newObject.type = 'text';\n";
#	$txt_java .= "        if(temp.size)      newObject.size = temp.size;\n";
#	$txt_java .= "        if(temp.value)     newObject.value = temp.value;\n";
#	$txt_java .= "        if(temp.name)      newObject.name = temp.name;\n";
#	$txt_java .= "        if(temp.maxlength) newObject.maxlength = temp.maxlength;\n";
#	$txt_java .= "        if(temp.onKeyUp)   newObject.onKeyUp = temp.onKeyUp;\n";
#	$txt_java .= "        if(temp.id)        newObject.id = temp.id;\n";
#	$txt_java .= "        if(temp.className) newObject.className = temp.className;\n";
#	$txt_java .= "        temp.parentNode.replaceChild(newObject,temp);\n";

#	Fecha desde
	$txt_java .= "        temp=document.lisoperacionescargadas.fecha_desde\n";
	$txt_java .= "        temp.removeAttribute('disabled'); \n";
#	Fecha hasta
	$txt_java .= "        temp=document.lisoperacionescargadas.fecha_hasta\n";
	$txt_java .= "        temp.removeAttribute('disabled'); \n";

#	$txt_java .= "        return newObject;\n";
#	Fecha hasta
	$txt_java .= "      } else {\n";
#	Fecha desde
	$txt_java .= "        temp=document.lisoperacionescargadas.fecha_desde\n";
	$txt_java .= "        temp.setAttribute('disabled'); \n";
	$txt_java .= "        temp.setAttribute('value', ''); \n";
#	Fecha hasta
	$txt_java .= "        temp=document.lisoperacionescargadas.fecha_hasta\n";
	$txt_java .= "        temp.setAttribute('disabled'); \n";
	$txt_java .= "        temp.setAttribute('value', ''); \n";

	$txt_java .= "      }\n";
	$txt_java .= "    }\n";
	$txt_java .= "  //-->\n";
	$txt_java .= "</SCRIPT> \n";	
	
	return $txt_java;

}

sub armoComboAnio {

	#====================================================================================
	# Traigo Operaciones que estén Nominadas, Con Ordenes de Compra Emitidas o Abiertas.
	#====================================================================================
	my $queryst="";
	$queryst.="SELECT  DISTINCT SUBSTRING( CONVERT(varchar,year(fecha), 4), 3,2) as cod_anio, year(fecha) as anio
				FROM 	isa_operaciones_evolucion
				ORDER BY  cod_anio desc ";

     ##$Std::Config::debugging_digikol->ShowOnDebug('Combo Operaciones -> ' . $queryst . "<br> ");            
	my $queryoperacion	= Std::Query->new($conexionbd->conexion());
	$queryoperacion->querymultiple($queryst);
	my $arreglooperacion	= $queryoperacion->getfilas();
	my $cantoperacion   	= $queryoperacion->getcantfilas();

	my $combotipo= Std::ComboOpciones->new('anio');

    for (my $x_operacion=0; $x_operacion<$cantoperacion; $x_operacion++)
	 {
		$combotipo->addopcion($arreglooperacion->[$x_operacion]{'cod_anio'},$arreglooperacion->[$x_operacion]{'anio'} );
	 }

	return $combotipo;
}

	
sub armocombosalida{
	my $salida     	= shift;
	my $salida_selected 	= shift;
	
	if (!$salida_selected)
		{$salida_selected = "PT";}
		
	my $combosalida= Std::ComboOpciones->new($salida,$salida_selected);
	
	$combosalida->addopcion('PT'  ,'PANTALLA');
	$combosalida->addopcion('EX'  ,'EXCEL');
	##$combosalida->addopcion('MA'  ,'MAIL');
	
	return $combosalida;
}

sub ObtengoInfoCabOperacion(){
    my $forminput   	= shift;
    my $fechaaux = Std::Fecha->new();
    my $queryst = "";
    
    $queryst.="SELECT ";
	##$queryst.=" " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_id_cliente . " as codigo_cliente, ";
	##$queryst.=" " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_desc_cliente . " as nombre_cliente, ";
	##$queryst.=" " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_cod_cliente . " as codigo_cliente_tango, ";
	$queryst.=" isa_operaciones_evolucion.id_estado as estado, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_evolucion.fecha', 'fecha') . ", ";
	$queryst.=" isa_buques.id_buque 	as codigo_buque, ";
	$queryst.=" isa_buques.nombre 		as nombre_buque, ";
	$queryst.=" isa_sucursales.id_sucursal 		as id_sucursal, ";
	$queryst.=" isa_sucursales.nombre_sucursal		as nombre_sucursal, ";
	$queryst.=" isa_operaciones_puertos.id_puerto	, ";
	$queryst.=" isa_operaciones_puertos.id_terminal	, ";
	$queryst.=" isa_operaciones_puertos.parada	, ";
	$queryst.=" isa_operaciones_cab.* ";
	$queryst.="FROM isa_operaciones_cab, ";
	##$queryst.="	" . $Tango::Config::tablaclientes . ", ";
	$queryst.="		isa_buques, ";
	$queryst.="		isa_sucursales, ";
	$queryst.=" 	isa_operaciones_evolucion, ";
	$queryst.=" 	isa_operaciones_puertos ";
	$queryst.="WHERE 1 = 1 ";
	##$queryst.=" and isa_operaciones_cab.id_cliente		= " . $Tango::Config::tablaclientes . "." . $Tango::Config::campo_id_cliente;
	$queryst.="  AND isa_operaciones_cab.id_buque		= isa_buques.id_buque ";
	$queryst.="  AND isa_operaciones_cab.tipo			= 'NORMAL' ";
	$queryst.="  AND isa_operaciones_cab.id_sucursal	= isa_sucursales.id_sucursal ";
	$queryst.="  AND isa_operaciones_cab.id_operacion	= isa_operaciones_evolucion.id_operacion ";
	$queryst.="  AND isa_operaciones_cab.id_operacion	= isa_operaciones_puertos.id_operacion ";
	$queryst.="  AND isa_operaciones_evolucion.fecha = (SELECT MAX(fecha) ";
	$queryst.="  										  FROM isa_operaciones_evolucion evo ";
	$queryst.="  										  WHERE isa_operaciones_cab.id_operacion = evo.id_operacion) ";
	
	# Filtros
	if ($forminput->getfield('id_operacion') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_operacion = " . $forminput->getfield('id_operacion');}

	if ($forminput->getfield('id_estado') ne ""){
		$queryst.="  AND isa_operaciones_evolucion.id_estado = '" . $forminput->getfield('id_estado'). " '" ;
	}else{
		$queryst.="  AND  isa_operaciones_evolucion.id_estado in ('OC','SB','CE') ";
	}
	
	if ($forminput->getfield('id_sucursal') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_sucursal = " . $forminput->getfield('id_sucursal');}	

	if ($forminput->getfield('nro_ext_operacion') ne "")
		{$queryst.="  AND isa_operaciones_cab.nro_ext_operacion = '" . $forminput->getfield('nro_ext_operacion') . "' ";}
	else
		{$queryst.="  AND isa_operaciones_cab.nro_ext_operacion not in  ('O99999', 'ILS999' ) 
						AND isa_operaciones_cab.nro_ext_operacion like '%" .$forminput->getfield('anio') . "' " ;}
	if ($forminput->getfield('buque') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_buque = " . $forminput->getfield('buque');}

	if ($forminput->getfield('cliente') ne "" and $forminput->getfield('cliente') ne "0" ) {
		{$queryst.="  AND isa_operaciones_cab.id_cliente = " . $forminput->getfield('cliente');}
	}
	
    $queryst.="ORDER BY substring( isa_operaciones_cab.nro_ext_operacion, 5,2) + substring(nro_ext_operacion, 1,4) DESC "; 
			
	$Std::Config::debugging_digikol->ShowOnDebug('ObtengoInfoCabOperacion Buques a Liquidar: ' . $queryst . '  <br>');                         
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	
 	
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones		= $queryoperaciones->getcantfilas();
	
	
	return ($arreglooperaciones, $cantoperaciones);  
}


###########################################
# Listado de las Operaciones cargadas
###########################################
sub listoOperaciones(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
	my $salida				= shift;
	my $filtro_fecha		= shift;
    
	my $listado_html	="";		
	if ( $salida ne 'EX'){
    
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";
			
			
		# #==== Header de la Columna Sucursal
		# my $tag = Std::HTMLObject->new();	
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','tit_sucursal');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		# $tag->setproperty('content','Sucursal');
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();
 		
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
		
		#==== Header de la Columna Importe inicial
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_importe_ini');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Importe inicial');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Importe ajustado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_importe_ajustado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Importe ajustado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();		

		#==== Header de la Columna Fecha de zarpada
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_zarpada');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha.zarpada');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Operador
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_operador');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Operador');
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

		#==== Header de la Columna terminal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_terminal');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Terminal');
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
		
		#==== Header de la Columna Estado Actual
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_estado_ope');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Estado operación');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
	}	
	
	my $fecha_partida       = "";
	my $arreglo_listado;
	my $ind_ope	= 0;

	my $objProvBuque  = Ope::ProveedorBuque->new($conexionbd->conexion()) ; 
	
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
	            
		my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), 
												$arreglooperaciones->[$x_operaciones]{'id_operacion'});
		
		$fecha_partida      = $operacionaux->getFechaPartida();
		
		my $estado = $operacionaux->getDescEstadoOperacion($operacionaux->getProperty('id_estado_actual'));
	
		##obtengo datos del cliente LFS
		my $cliente_aux = Ope::Cliente->new($conexionbd->conexion(), 
												$operacionaux->getProperty('id_sucursal'),
												$arreglooperaciones->[$x_operaciones]{'id_cliente'});
											
		##obtengo datos del puerto LFS									
		my $puertoaux = Ope::Puerto->new($conexionbd->conexion(), $arreglooperaciones->[$x_operaciones]{'id_puerto'});
		
		##obtengo la terminal LFS
		my $terminal = getTerminal($arreglooperaciones->[$x_operaciones]{'id_puerto'}, $arreglooperaciones->[$x_operaciones]{'id_terminal'});

		##Obtengo los precios inicial y final de cada operacion/parada LFS
		(my $precio_inicial, my $precio_final) = $operacionaux->getPreciosTotales($arreglooperaciones->[$x_operaciones]{'parada'});
		
		my $numero = "";

		if ( $salida eq 'EX')
				{
						##$arreglo_listado->[$ind_ope]{'nombre_sucursal'}= $arreglooperaciones->[$x_operaciones]{'nombre_sucursal'};
						$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}= $operacionaux->getProperty('nro_ext_operacion');
						$arreglo_listado->[$ind_ope]{'nombre_cliente'}	= $cliente_aux->getProperty('descripcion');
						$arreglo_listado->[$ind_ope]{'id_usuario_ope'}	= $arreglooperaciones->[$x_operaciones]{'id_usuario_ope'};
						$arreglo_listado->[$ind_ope]{'nombre_buque'} 	= $arreglooperaciones->[$x_operaciones]{'nombre_buque'};
						$arreglo_listado->[$ind_ope]{'fecha_partida'}	= $fecha_partida;
						$arreglo_listado->[$ind_ope]{'puerto'} 			= $puertoaux->getProperty('descripcion');
						$arreglo_listado->[$ind_ope]{'terminal'}		= $terminal;
						$arreglo_listado->[$ind_ope]{'precio_inicial'}	= $precio_inicial;
						$arreglo_listado->[$ind_ope]{'precio_final'}	= $precio_final;
						$arreglo_listado->[$ind_ope]{'estado_actual'}	= $estado;
						$ind_ope++;
				}else{		
						$listado_html .= "<tr>\n";

						# #==== Detalle de la Columna Sucursal
						# my $tag = Std::HTMLObject->new();	
						# $tag->setproperty('tipo','celda');
						# $tag->setproperty('name','sucursal_' . $x_operaciones);
						# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						# $tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_sucursal'});
						# my $atributos=undef;
						# $tag->setproperty('atributos',$atributos);
						# $listado_html.=$tag->gethtml();
						
				        #==== Detalle de la Columna Nro de Operacion
						my $content = "";
						$content = $operacionaux->getProperty('nro_ext_operacion');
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
						
						
						#precio_inicial formateado
						$numero = Std::Numero->new($precio_inicial);
						my $precio_inicial	= $numero->FormatoNumero('MONEDA');
						
						#precio_final formateado
						$numero = Std::Numero->new($precio_final);
						my $precio_final	= $numero->FormatoNumero('MONEDA');
		
						#==== Detalle de la Columna precio inicial
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','precio_inicial_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
						$tag->setproperty('content', $precio_inicial );
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();						
						
						
						#==== Detalle de la Columna precio final
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','precio_final_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
						$tag->setproperty('content', $precio_final );
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();		
						
						#==== Detalle de la Columna Fecha zarpada final
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','fecha_partida_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $fecha_partida);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						#==== Detalle de la Columna Operador
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','operador_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $arreglooperaciones->[$x_operaciones]{'id_usuario_ope'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						#==== Detalle de la Columna puerto
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','puerto_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $puertoaux->getProperty('descripcion'));
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						#==== Detalle de la Columna terminal
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','terminal_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $terminal );
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();						
												
											
						#==== Detalle de la Columna cliente
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','cliente_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$cliente_aux->getProperty('descripcion'));
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						 
						#==== Detalle de la Columna estado operacion
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','estado_ope_' . $x_operaciones);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $estado );
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();		
						
			           	###==== Detalle de la Columna Acciones
						##my $tag = Std::HTMLObject->new();	
						##$tag->setproperty('tipo','celda');
						##$tag->setproperty('name','acciones_' . $x_operaciones);
						##$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						##$tag->setproperty('content',$operacionaux->getBotonera());
						##my $atributos=undef;
						##$tag->setproperty('atributos',$atributos);
						##$listado_html.=$tag->gethtml();	
						##$listado_html .= "</tr>\n";		
				}
		
	} # Fin del for de operaciones		
	
	

	##if ( $salida eq 'MA') {
	##	# Envio el Mail. 
	##	# la funcion si tiene datos lo envia sino no . 
	##	$Std::Config::debugging_digikol->ShowOnDebug('  envio MAIL : ' . '<br>');
	##	$objProvBuque->mandoMailProveedores(); 
	##}
	
	## 21102013
	
	## Tengo que armar el excel si existen proveedores con prcs pendientes.
	####
	if ($cantoperaciones == 0)
	    {$listado_html = "No hay Operaciones.";}
    else
	 { 	
	 
		if ( $salida eq 'EX' ) {
			$listado_html = imprimoListadoOperacionesExcel($arreglo_listado, $ind_ope);
		}else{	
        
			$listado_html .= "<tr>\n";

			#==== Pie de la Columna Sucursal
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_sucursal');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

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
			
			#==== Pie de la Columna Operador
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_operador');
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

			#==== Pie de la Columna cant dias
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_cant_dias');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna cliente
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_cliente');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna pendings
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_pendings');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna balance
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_balance');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	        
			#==== Pie de la Columna observaciones
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_observaciones');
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


sub imprimoListadoOperacionesExcel{


	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "";
	
	
	$file_name = "Listado_operaciones_cargadas_" . $$ .".xlsx";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/listado_operaciones_cargadas.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Excel::Writer::XLSX->new($archivo);
	    my $worksheet = $workbook->add_worksheet();


	    # Set the column width for columns 1, 2, 3 and 4
		$worksheet->set_column(0, 0, 10); # Operacion
	    $worksheet->set_column(1, 1, 22); # Buque
		$worksheet->set_column(2, 2, 14); # i ini
		$worksheet->set_column(3, 3, 16); # i ajus
	    $worksheet->set_column(4, 4, 12); # Fecha
	    $worksheet->set_column(5, 5, 10); # Operador
		$worksheet->set_column(6, 6, 20); # Puerto
		$worksheet->set_column(7, 7, 14);
		$worksheet->set_column(8, 8, 50);
		$worksheet->set_column(9, 9, 20);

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
		#$worksheet->write($head_line, 0, 'Sucursal', 		$header);
		$worksheet->write($head_line, 0, 'Operacion', 		$header);
		$worksheet->write($head_line, 1, 'Buque', 			$header);
		$worksheet->write($head_line, 2, 'Importe inicial',	$header);
		$worksheet->write($head_line, 3, 'Importe ajustado',$header);
		$worksheet->write($head_line, 4, 'Fecha zarpada',	$header);
		$worksheet->write($head_line, 5, 'Operador',		$header);
		$worksheet->write($head_line, 6, 'Puerto',	 		$header);
		$worksheet->write($head_line, 7, 'Terminal',	 	$header);
		$worksheet->write($head_line, 8, 'Cliente', 		$header);
	   	$worksheet->write($head_line, 9, 'Estado operación',$header);	
		
	my $rec_line = $head_line + 1;	
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		# Armo Linea
		
	    $worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'} , 	$f_text);
	    $worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'nombre_buque'},			$f_text);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'precio_inicial'},  		$f_price);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'precio_final'},   		$f_price); 
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'fecha_partida'}, 		$f_date);
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'id_usuario_ope'}, 		$f_text);
		$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'puerto'}, 	  			$f_text);
		$worksheet->write($rec_line, 7, $arreglo_listado->[$x_operaciones]{'terminal'},    			$f_text);
		$worksheet->write($rec_line, 8, $arreglo_listado->[$x_operaciones]{'nombre_cliente'} , 		$f_text);
		$worksheet->write($rec_line, 9, $arreglo_listado->[$x_operaciones]{'estado_actual'}, 		$f_text); 	
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lisoperacionescargadas.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin imprimoListadoOper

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


sub ArmoComboEstados {
	my $estado		= shift;
	my $rec_selected 	= shift;
	
	#if (!$rec_selected)
	#	{$rec_selected = "OC";}
		
	my $combotipo= Std::ComboOpciones->new($estado,$rec_selected);
	
	my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());

	##$combotipo->addopcion('','');
	##$combotipo->addopcion('BO',$operacionaux->getDescEstadoOperacion('BO'));
	##$combotipo->addopcion('PR',$operacionaux->getDescEstadoOperacion('PR'));
	##$combotipo->addopcion('NO',$operacionaux->getDescEstadoOperacion('NO'));
	$combotipo->addopcion('OC',$operacionaux->getDescEstadoOperacion('OC'));
	##$combotipo->addopcion('DE',$operacionaux->getDescEstadoOperacion('DE'));
	$combotipo->addopcion('SB',$operacionaux->getDescEstadoOperacion('SB'));
##	$combotipo->addopcion('CU',$operacionaux->getDescEstadoOperacion('CU'));
	$combotipo->addopcion('CE',$operacionaux->getDescEstadoOperacion('CE'));

	return $combotipo;
}

##metodo para obtener la terminal LFS
sub   getTerminal {
    my $id_puerto   = shift;
    my $id_terminal = shift;
    
    # Traigo descripcion de la terminal
    my $terminal = "";
    my $queryst="";
    
    if ( $id_terminal eq "0" ){
            $terminal = '';    
    }else{        
	    
	    $queryst.=" SELECT 	descripcion ";
	    $queryst.=" FROM isa_terminales it ";
	    $queryst.=" WHERE it.id_terminal =" . $id_terminal;
	    $queryst.=" AND   it.id_puerto   = '" . $id_puerto . "'";
	
	    my $queryterminal= Std::Query->new($conexionbd->conexion());
	    my $terminal_rec  = $queryterminal->queryrecord($queryst);
	    $terminal = $terminal_rec->{'descripcion'};
	
	}
    
    $Std::Config::debugging_digikol->ShowOnDebug('Termianl: ' . $queryst . '<br>');                         
    
    return $terminal;
	
}    
1;
