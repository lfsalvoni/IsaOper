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

my $id_programa="cotizacion_ponderada";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $action				= $param->getparam("action");
my $tipo_input			= $param->getparam("tipo");

if (!($action))
	{$action = "filtros";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";
my $varonload = "";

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
			
			
			$tempform->setruta($Pag::Config::formcotizacion);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion()); 
			#==== combo sucursal
			my $v_sucursal = $sucursal_aux->armoComboSucursales($usuario->getProperty('id_usuario'), '(1,7)');
			$camposform->{'id_sucursal'} .= $v_sucursal->gethtml();
			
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
			

			my $v_txtJavaScript 	= "";

			
			my $v_salida	= &armocombosalida('cb_salida');
			$camposform->{'cb_salida'}= $v_salida->gethtml() . " " .  $v_txtJavaScript ;
					

			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value',' Siguiente');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Pag::Config::cgicotizacion . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
		}		
	elsif ($action eq "listar")
		{		
			my $validaciones="";
			my $l_sucursal 		= $forminput->getfield('id_sucursal');
			my $l_fecha_desde	= $forminput->getfield('fecha_desde');
			my $l_fecha_hasta	= $forminput->getfield('fecha_hasta');
			my $l_salida		= $forminput->getfield('cb_salida');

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
			
			my $procedure;
			if ( $l_sucursal eq 1) {
				$procedure = "CompOPFDeTransLiq";
			}elsif ($l_sucursal eq 7){
				$procedure = "CompOPFDeTransLiqNavi";
			}
			my $queryst="";
			$queryst.=" SELECT ";
			$queryst.=" 	prompon ";
			$queryst.=" FROM ".$procedure."(" . $fd . " , " . $fh . ") " ;
			
			$Std::Config::debugging_digikol->ShowOnDebug('Query Proveedor Tango : ' . $queryst . '<br>');
			
			my $query_rec 		= $queryprovee->queryrecord($queryst);
			my $cotiz_propon 	= $query_rec->{'prompon'};
 
 			my $numero = Std::Numero->new($cotiz_propon );
			my $cotiz_propon_formateada = $numero->FormatoNumero('MONEDA',3);
			
			if ( $l_salida eq 'EX'){
				if ($cotiz_propon){
					my $resultado = &imprimoListadoTransacciones($fd_fmt, $fh_fmt, $cotiz_propon_formateada);
					$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";
					$pantalla .= "<br><br><input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton_volver\" value=\"Volver\" class=\"botonform\">";
				}else{
					$pantalla  = "No se ha podido calcular la cotizaci&oacute;n.";
					$pantalla .= "<br><br><input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton_volver\" value=\"Volver\" class=\"botonform\">";

				}
			}else{
				my $tempform = Std::Template->new();
				$tempform->setruta($Pag::Config::formcotizacion2);
				$tempform->setheaderhtml(0);
		
				my $camposform;
				
				if ($cotiz_propon){
					$camposform->{'fechas'}	.= '<td  class="celdatextoresaltado">Rango de Fechas: </td>
												<td  class="celdatextoresaltado">';
					$camposform->{'fechas'}	.= $fd_fmt . " al " . $fh_fmt ;
					$camposform->{'fechas'}	.= '</td>';
					
					$camposform->{'cotiz_propon'}	.= '<td  class="celdatextoresaltado">Cotizaci&oacute;n Liquidaci&oacute;n: </td>
												<td  class="celdatextoresaltado">';
					$camposform->{'cotiz_propon'}	.=  $cotiz_propon_formateada;
					$camposform->{'cotiz_propon'}	.= '</td>';
					$camposform->{'txt_errores'} 	= "";

				}else{
					$camposform->{'fechas'}			= '';
					$camposform->{'cotiz_propon'} 	= '';
					$camposform->{'txt_errores'} 	= "No se ha podido calcular la cotizaci&oacute;n.";

				}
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
    $mensaje->settitulo('Cotizaci&oacute;n');
	$mensaje->setonload($varonload);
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
	
	$combosalida->addopcion('PT'   ,'PANTALLA');
	$combosalida->addopcion('EX'  ,'EXCEL');
	
	return $combosalida;
}
 
sub imprimoListadoTransacciones() 
{
	
	my $fd				= shift;
	my $fh				= shift;
	my $cotiz_propon	= shift;

   
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "cotizacion_" . $$ . ".xlsx";
	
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
		
		
	my $head_line = 0;
	
	$worksheet->write($head_line, 0, 'FECHAS DE REFERENCIA: '	, 	$header);
	$worksheet->write($head_line, 1,  $fd . ' al ' . $fh	, 	$header);	
	
	$head_line = 1;
	
	$worksheet->write($head_line, 0,  'COTIZACION LIQ.'	, 	$header);	
	$worksheet->write($head_line, 1,  $cotiz_propon	, 	$f_price_head);	

	# Cierro el Archivo Excel 
	$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución pag_lisTransferencias.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;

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
