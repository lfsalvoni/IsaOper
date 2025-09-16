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
use Std::Hora;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Ope::Articulo;
use Ope::Cliente;
use Ope::Config;
use Ope::Operacion;
use Std::HTMLObject;
use Spreadsheet::WriteExcel;
use MIME::QuotedPrint;
use MIME::Base64;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="profit_operaciones";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				    = Std::Parametros->new();
my $action				    = $param->getparam("action");
my $id_operacion		    = $param->getparam("id_operacion");




if (!($action)){
	    $action = "filtros";
}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action, $param);


$Std::Config::debugging_digikol->ShowOnDebug('ACTION .......: ' . $action);
&PresentoPantalla($action, $txt_errores);
	
exit 1;

# -- --------------------------------------
# -- Funciones
# -- --------------------------------------

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	
	
	#===== ARMO FORMULARIO
	my $pantalla = "";
       
	if ($action eq "filtros")
		{
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formlisadm);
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
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion()); 
			($camposform->{'id_sucursal'},$camposform->{'cliente'},$camposform->{'script_combos'})= $sucursal_aux->armoComboSucursalesClientes(
																						 $forminput->getfield('id_sucursal')
																						,$forminput->getfield('cliente'),
																						'id_sucursal', 'cliente', 'profit_operaciones',
																						$usuario->getProperty('id_usuario'));

			my $v_combo_buques 		= Std::ComboTabla->new($conexionbd->conexion(),'buque', 'isa_buques' , 'id_buque', 'nombre', $forminput->getfield('buque'),'','');
					
			my $v_combo_salida		= &armocombosalida('salida',    $forminput->getfield('salida'));
					
			
			$camposform->{'buque'}	        = $v_combo_buques->gethtml('Y');
			$camposform->{'salida'}    		= $v_combo_salida->gethtml();
			
			
			#==== fecha_desde 
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_desde');
			$campoaux->setproperty('value',$forminput->getfield('fecha_desde'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			#$atributos->{'disabled'}='true';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_desde'}	= $campoaux->gethtml();
			
						#==== fecha_hasta 
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_hasta');
			$campoaux->setproperty('value',$forminput->getfield('fecha_hasta'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			#$atributos->{'disabled'}='true';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_hasta'}	= $campoaux->gethtml();
			
			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Operaciones');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgiprofitoperacion . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
	}		
    elsif ($action eq "listar")
	{

            # -- --------------------------------------
            # -- listar : Muestro todas las operaciones con sus respectivos profits
            # -- --------------------------------------
			$Std::Config::debugging_digikol->ShowOnDebug('Salida: ' . $forminput->getfield('salida') . '  <br>');
    
            my $resultado=&listoOperaciones($forminput);
			
			if ( $forminput->getfield('salida') eq 'EX')
				{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
			else	
				{$pantalla=$resultado;}			
    
    }else
		{	$pantalla = "Acción Inválida";}
		
	#===== ARMO PANTALLA
	
	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

		$mensaje->setusuario($usuario);
		$mensaje->settitulo("Listado Profits de Operaciones");
		$mensaje->setcuerpo($pantalla);
		$mensaje->mostrar();
	

	return 1;
}

sub armocombosalida{
	my $salida     	= shift;
	my $salida_selected 	= shift;
	
	if (!$salida_selected)
		{$salida_selected = "PT";}
		
	my $combosalida= Std::ComboOpciones->new($salida,$salida_selected);
	
	$combosalida->addopcion('PT'  ,'PANTALLA');
	$combosalida->addopcion('EX'  ,'EXCEL');
		
	return $combosalida;
}
    
sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;
	my $param           = shift;

	my $txt_errores="";
	
	if ($nextaction eq "listar")
		{
		 $action = 'listar';
		 return $action, $txt_errores;
		}
      
   return $nextaction, $txt_errores;
}


sub listoOperaciones {
    
	my $forminput	= shift;
	my $pantalla = ""; 
	
	$Std::Config::debugging_digikol->ShowOnDebug('ope_profits.cgi: listoOperaciones.....  <br>');
	
	
	my $fecha_desde 		= Std::Fecha->new($forminput->getfield('fecha_desde'));
	$Std::Config::debugging_digikol->ShowOnDebug('Fecha Desde: ' . $fecha_desde->getFecha('DB')  . '  <br>');
	my $fecha_hasta 		= Std::Fecha->new($forminput->getfield('fecha_hasta'));
	$Std::Config::debugging_digikol->ShowOnDebug('Fecha Hasta: ' . $fecha_hasta->getFecha('DB')  . '  <br>');
	 
	 my $fechaaux = Std::Fecha->new();
	 
	my $queryst = "";
	
	$queryst.=" SELECT ";
	$queryst.=" isa_operaciones_evolucion.id_estado as estado, ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_evolucion.fecha', 'fecha') . ", ";
	$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_cab.fecha_da_sent', 'fmt_fecha_da_sent') . " , ";
	$queryst.=" isa_buques.id_buque 			as codigo_buque, ";
	$queryst.=" isa_buques.nombre 				as nombre_buque, ";
	$queryst.=" isa_sucursales.id_sucursal 		as id_sucursal, ";
	$queryst.=" isa_sucursales.nombre_sucursal	as nombre_sucursal, ";
	$queryst.=" isa_operaciones_cab.id_operacion,  ";
	$queryst.=" isa_operaciones_cab.nro_ext_operacion, ";
	$queryst.=" isa_operaciones_cab.id_cliente, ";
	$queryst.=" isa_operaciones_cab.profit_estimado ";
	$queryst.=" FROM isa_operaciones_cab, ";
	$queryst.="		isa_buques, ";
	$queryst.="		isa_sucursales, ";
	$queryst.=" 	isa_operaciones_evolucion ";
	$queryst.=" WHERE 1=1" ;
	$queryst.="  AND isa_operaciones_cab.id_buque			= isa_buques.id_buque ";
	$queryst.="  AND isa_operaciones_cab.id_sucursal		= isa_sucursales.id_sucursal ";
	$queryst.="  AND isa_operaciones_cab.id_operacion		= isa_operaciones_evolucion.id_operacion ";
	$queryst.="  AND (isa_operaciones_evolucion.id_estado	= 'CE' ) ";
	$queryst.="  AND isa_operaciones_evolucion.fecha = (SELECT MAX(fecha) ";
	$queryst.="  										  FROM isa_operaciones_evolucion evo ";
	$queryst.="  										  WHERE isa_operaciones_cab.id_operacion = evo.id_operacion) ";
   
	if ($forminput->getfield('id_operacion') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_operacion = " . $forminput->getfield('id_operacion');}
		
	if ($forminput->getfield('id_sucursal') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_sucursal = " . $forminput->getfield('id_sucursal');}	

	if ($forminput->getfield('nro_ext_operacion') ne "")
		{$queryst.="  AND isa_operaciones_cab.nro_ext_operacion = '" . $forminput->getfield('nro_ext_operacion') . "' ";}
					
	if ($forminput->getfield('buque') ne "")
		{$queryst.="  AND isa_operaciones_cab.id_buque = " . $forminput->getfield('buque');}

	if ($forminput->getfield('cliente') ne ""  and $forminput->getfield('cliente') ne "0") 
		{$queryst.="  AND isa_operaciones_cab.id_cliente = " . $forminput->getfield('cliente');}
	
	if ($forminput->getfield('fecha_desde') ne "" ) 
		{$queryst.=" AND convert(date,isa_operaciones_evolucion.fecha, 105) >= '" . $fecha_desde->getFecha('DB') . "' ";}
	
	if ($forminput->getfield('fecha_hasta') ne "" ) 
		{$queryst.="  AND convert(date,isa_operaciones_evolucion.fecha, 105) <= '" . $fecha_hasta->getFecha('DB') . "' ";}
		
	$queryst.=" ORDER BY substring( isa_operaciones_cab.nro_ext_operacion, 5,2) + substring(nro_ext_operacion, 1,4) DESC ";
	
			
	$Std::Config::debugging_digikol->ShowOnDebug('Listado PROFIT query: ' . $queryst . '  <br>');                         
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones		= $queryoperaciones->getcantfilas();

    my $listado_html	="";
	
	if ( $forminput->getfield('salida') eq 'PT')
	{

		$listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";
		$listado_html .= "<tr>\n";
    
		#==== Header de la Columna Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_operacion');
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
		
		#==== Header de la Columna Sucursal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_sucursal');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Sucursal');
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
		$atributos->{'colspan'}='10';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Estado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_estado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Estado.Actual');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Profit
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_profit');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Profit.Estimado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Campo Cantidad de Cbte Hidden
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','cant_operaciones' );
		$tag->setproperty('value', $cantoperaciones );
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html .= "   " . $tag->gethtml() . "\n" ;	
				
		
		$listado_html .= "</tr>\n";
	}	
	my $ind_ope = 0;
	my $arreglo_listado;
	my $operacionaux;
	my $total_profit = 0;
		
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	 {
	    
		$operacionaux = Ope::Operacion->new($conexionbd->conexion(), $arreglooperaciones->[$x_operaciones]{'id_operacion'});
		my $cliente_aux = Ope::Cliente->new($conexionbd->conexion(), 
										$arreglooperaciones->[$x_operaciones]{'id_sucursal'},
										$arreglooperaciones->[$x_operaciones]{'id_cliente'});
		if ( $forminput->getfield('salida') eq 'PT')
		{
			$listado_html .= "<tr>\n";
			#==== Detalle  Nro Ext de Operacion
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','id_operacion_' . $x_operaciones);
			$tag->setproperty('value', $arreglooperaciones->[$x_operaciones]{'id_operacion'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html .= "   " . $tag->gethtml() . "\n" ;
			
			#==== Detalle  Nro Ext de Operacion
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','nro_ext_operacion_' . $x_operaciones);
			$tag->setproperty('value', $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html .= "   " . $tag->gethtml() . "\n" ;
			
			#==== Detalle  Nro Ext de Operacion
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','nro_ext_operacion' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
						
			#==== Detalle de la Columna buque
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','buque_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_buque'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Sucursal
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','buque_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_sucursal'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			
				
			#==== Detalle de la Columna Cliente
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cliente_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content', $cliente_aux->getProperty('descripcion'));
			my $atributos=undef;
			$atributos->{'colspan'}='10';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna Estado
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','estado_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content', $operacionaux->getDescEstadoOperacion($arreglooperaciones->[$x_operaciones]{'estado'})  . " (" . $operacionaux->getProperty('fecha_estado_actual') . ")");
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		
			#==== Detalle de la Columna Importe
			my $numero      = Std::Numero->new($arreglooperaciones->[$x_operaciones]{'profit_estimado'});
			my $content	    = $numero->FormatoNumero('DECIMAL');
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','importe_profit_' . $x_operaciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			

			$listado_html .= "</tr>\n" ; 
		} else {

			$arreglo_listado->[$ind_ope]{'id_operacion'}		= $arreglooperaciones->[$x_operaciones]{'id_operacion'};
			$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}	= $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'};
			$arreglo_listado->[$ind_ope]{'nombre_sucursal'} 	= $arreglooperaciones->[$x_operaciones]{'nombre_sucursal'};
			$arreglo_listado->[$ind_ope]{'id_sucursal'} 		= $arreglooperaciones->[$x_operaciones]{'id_sucursal'};
			$arreglo_listado->[$ind_ope]{'cliente'}				= $cliente_aux->getProperty('descripcion');
			$arreglo_listado->[$ind_ope]{'buque'}				= $arreglooperaciones->[$x_operaciones]{'nombre_buque'};
			$arreglo_listado->[$ind_ope]{'estado'}				= $operacionaux->getProperty('desc_estado_actual') . " (" . $operacionaux->getProperty('fecha_estado_actual') . ")";
			$arreglo_listado->[$ind_ope]{'profit_estimado'}		= $arreglooperaciones->[$x_operaciones]{'profit_estimado'};
			$total_profit = $total_profit + $arreglooperaciones->[$x_operaciones]{'profit_estimado'};
			$ind_ope++;
		}
	} ## Cierre for operaciones
	
	if ( $forminput->getfield('salida') eq 'EX' ) {
		
		$arreglo_listado->[$ind_ope]{'id_operacion'}		= '';		
		$arreglo_listado->[$ind_ope]{'nro_ext_operacion'}	= '';
		$arreglo_listado->[$ind_ope]{'nombre_sucursal'} 	= '';
		$arreglo_listado->[$ind_ope]{'id_sucursal'} 		= '';
		$arreglo_listado->[$ind_ope]{'cliente'} 			= '';
		$arreglo_listado->[$ind_ope]{'buque'} 				= '';
		$arreglo_listado->[$ind_ope]{'estado'}				= 'PROFIT total';
		$arreglo_listado->[$ind_ope]{'importe'}				=  $total_profit; 
					
		$listado_html = imprimoListadoProfits($arreglo_listado, $ind_ope);
	} else{

		$listado_html .= "</table>\n";
	}	

	if ($cantoperaciones == 0)
		{$pantalla = "No hay operaciones.";}
	else
		{$pantalla = $listado_html;	}

	return $pantalla;
}


sub imprimoListadoProfits{

	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $file_name = "ProfitxOperacion_" . $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/listarprofits.log ";
		
	# Creo el Archivo Excel  
	# Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	my $worksheet = $workbook->add_worksheet();

	# Set the column width for columns 1, 2, 3 and 4
	$worksheet->set_column(0, 0, 12);
	$worksheet->set_column(1, 1, 40);
	$worksheet->set_column(2, 2, 15);
	$worksheet->set_column(3, 3, 75);
	$worksheet->set_column(4, 4, 20);
	$worksheet->set_column(5, 5, 10);
	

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

    # Create a format for the stock volume
    my $f_date = $workbook->add_format();
    $f_date->set_size(12);
    $f_date->set_align('left');
    $f_date->set_num_format('dd.mm.yyyy');
	$f_date->set_border(1);
	$f_date->set_border_color('black');
	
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
	$f_price_bold->set_border(1);
	$f_price_bold->set_border_color('black');
		
	# Create a format for the stock price
    my $f_date_head = $workbook->add_format();
    $f_date_head->set_bold();
    $f_date_head->set_size(12);
    $f_date_head->set_align('left');
    $f_date_head->set_num_format('dd.mm.yyyy');
	$f_date_head->set_border(2);
	$f_date_head->set_border_color('black');
	$f_date_head->set_bg_color('silver');
		
	
	my $operacion_ant = -1;
	my $head_line = 1;
		
	
	my $v_estado = "";
	my $fmto = "";
	my $fmto_ppal = "";
	
	$worksheet->write($head_line, 0, 'Operación ',	$header);
	$worksheet->write($head_line, 1, 'Buque',		$header);
	$worksheet->write($head_line, 2, 'Sucursal',	$header);
	$worksheet->write($head_line, 3, 'Cliente',		$header);
	$worksheet->write($head_line, 4, 'Estado' ,		$header);
	$worksheet->write($head_line, 5, 'Profit',		$header);
	$head_line = $head_line + 1;

	for (my $x_operaciones=0; $x_operaciones <= $cantoperaciones; $x_operaciones++)
	{
			
		$worksheet->write($head_line, 0, $arreglo_listado->[$x_operaciones]{'nro_ext_operacion'}, 	$f_text);
		$worksheet->write($head_line, 1, $arreglo_listado->[$x_operaciones]{'buque'}, 				$f_text);
		$worksheet->write($head_line, 2, $arreglo_listado->[$x_operaciones]{'nombre_sucursal'}, 	$f_text);
		$worksheet->write($head_line, 3, $arreglo_listado->[$x_operaciones]{'cliente'}, 	  		$f_text);
		$worksheet->write($head_line, 4, $arreglo_listado->[$x_operaciones]{'estado'}, 	 	 		$f_text);
		$worksheet->write($head_line, 5, $arreglo_listado->[$x_operaciones]{'profit_estimado'},  	$f_price);
	
		
		$head_line += 1;
	}
		
	
	$head_line += 1;
	    
	# Cierro el Archivo Excel 
	$workbook->close();	
		
	print F_LOG "============================================================================================\n"; 
	print F_LOG " imprimoListadoProfits \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	
	return $file_name;
 } # imprimoListadoProfits
 



1;
