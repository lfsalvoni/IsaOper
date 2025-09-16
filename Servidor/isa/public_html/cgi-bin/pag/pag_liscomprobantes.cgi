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
use MIME::QuotedPrint;
use MIME::Base64;
use Date::Simple('date','today','ymd');

my $conexionbd = Std::BD->conecto(); 
my $varonload = "";

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="liscomp_pago";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $action				= $param->getparam("action");
my $tipo_input			= $param->getparam("tipo");
my $tipocomp_input		= $param->getparam("tipocomp");
my $nro_input			= $param->getparam("nro");
my $linea_input			= $param->getparam("linea");
my $tipocomp_pago       = $param->getparam("tipocomp_pago");
my $kind_input			= $param->getparam("kind");
my $fac_input			= $param->getparam("fac");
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
 {
	$id_sucursal_input 	= $forminput->getfield('id_sucursal');
	
}	
 
my $sucursal_aux_input = Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal_input); 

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
			
			$tempform->setruta($Pag::Config::formfiltroscomppend);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
					
			#==== Tipo de Comprobante

			my $v_combo_comprobantes	= &ArmoComboComprobantes();
			$camposform->{'tipocomp'}	= $v_combo_comprobantes->gethtml('N');
			
			my $v_combo_rangofechas		= &ArmoComboRangoFechas();
			$camposform->{'fecha_rango'}= $v_combo_rangofechas->gethtml('N');
			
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
            $camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Comprobantes');
			$camposform->{'boton'} 	= $campoaux->gethtml();


			#==== Fecha Desde 
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_desde');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_desde'} = $campoaux->gethtml();

			#==== Fecha Hasta
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_hasta');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_hasta'} = $campoaux->gethtml();
			
			my $v_combo_salida		= &armocombosalida('salida',    $forminput->getfield('salida'));
			$camposform->{'salida'}    		= $v_combo_salida->gethtml();
			
			
			$camposform->{'action_form'}	= $Pag::Config::cgiliscomp_pago . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
		}
	elsif ($action eq "listar")
		
		{
			
			if ( $id_sucursal_input eq "1" || $id_sucursal_input eq "2" || $id_sucursal_input eq "7" || $id_sucursal_input eq "10")
			{
				my $resultado =&listoComprobantesPendientes($id_sucursal_input);	
				if ( $forminput->getfield('salida') eq 'EX')
				{
					$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";

				}else
				{

						my $tempform = Std::Template->new();
						$tempform->setruta($Pag::Config::formgenerar_op);
						$tempform->setheaderhtml(0);
					
						my $camposform;
						#==== Texto de Errores
						$camposform->{'txt_errores'}	= "";
						my $validaciones = "";

						#==== Campo de Cotización
						my $numero = Std::Numero->new(0);
						my $content	= $numero->FormatoNumero('NUMERO');

						my $campoaux = Std::HTMLObject->new();	
						$campoaux->setproperty('tipo','text');
						$campoaux->setproperty('name','cotizacion');
						$campoaux->setproperty('value',$content);
						my $atributos=undef;
						$campoaux->setproperty('atributos',$atributos);
						$campoaux->setproperty('validacion','decimal');
						$campoaux->setproperty('nulos','N');
						$camposform->{'cotizacion'} 	= $campoaux->gethtml();	
						$validaciones.= $campoaux->getvalidacionsubmit();			
						
						
						$camposform->{'LISTADO_GENERICO'} =$resultado;
						
						#==== Boton Submit
						my $campoaux = Std::HTMLObject->new();	
						$campoaux->setproperty('tipo','submit');
						$campoaux->setproperty('name','boton');
						$campoaux->setproperty('value','Seleccionar');

						## Defino un hidden con el id_sucursal 
						#==== Campo hidden operacion
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','hidden');
						$tag->setproperty('name','hid_id_sucursal');
						$tag->setproperty('value', $forminput->getfield('id_sucursal'));
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						my $b_volver = "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
						$camposform->{'boton'} 	= $campoaux->gethtml() . $tag->gethtml() . '	' .  $b_volver;
					
					
						#==== Boton Check
						my $campoaux = Std::HTMLObject->new();	
						$campoaux->setproperty('tipo','button');
						$campoaux->setproperty('name','boton_check');
						$campoaux->setproperty('value','Check All');
						my $atributos=undef;
						$atributos->{'onclick'} ='checkAll(document.generarop.selectcomp); ';
						$campoaux->setproperty('atributos',$atributos);
						$camposform->{'boton_check'} 	= $campoaux->gethtml();
						
						#==== Boton Unckeck
						my $campoaux = Std::HTMLObject->new();	
						$campoaux->setproperty('tipo','button');
						$campoaux->setproperty('name','boton_uncheck');
						$campoaux->setproperty('value','UnCheck All');
						$atributos->{'onclick'} ='uncheckAll(document.generarop.selectcomp); ';
						$campoaux->setproperty('atributos',$atributos);
						$camposform->{'boton_uncheck'} 	= $campoaux->gethtml();

						
						$camposform->{'action_form'}	= $Pag::Config::cgiliscomp_pago . "?action=cargarinfo&"
														. "id_sucursal=" . $id_sucursal_input;
							
									
						$tempform->setcampos($camposform);
						$pantalla = $tempform->parsear();
						
					}
				}
				else{
				   $pantalla= "No se pueden realizar pagos para la empresa seleccionada! ";
				} 
			
	}
	elsif ($action eq "cargarinfo")
		{
		
			my $nombre_provee = ""; 
			my $cod_provee = ""; 
			my $moneda = ""; 
			
			
			($txt_errores, $cod_provee, $nombre_provee, $moneda) = &validoSeleccion($id_sucursal_input);
			
			$Std::Config::debugging_digikol->ShowOnDebug('cargarinfo  --Moneda:  ' . $moneda .  ' y proveedor  : ' .  $cod_provee . '<br>');	
			
			if ($cod_provee)
			{
				$Std::Config::debugging_digikol->ShowOnDebug('cargarinfo  --Entro en el if. <br>');
				my $proveedoraux	= Ope::Prestador->new($conexionbd->conexion());
				$proveedoraux->getDatosFromCod($id_sucursal_input, $cod_provee);
				my $rec_provee_tango	= $proveedoraux->getDatosPrestadorTango();
				
				
				$Std::Config::debugging_digikol->ShowOnDebug('cargarinfo  --Moneda:  ' . $moneda .  ' y clausula : ' .  $proveedoraux->getProperty('clausula') . '<br>');	 
				# Usuario clausula pero pago en pesos. La cotización del pago y de los comprobantes debe ser la misma.
				if (($moneda eq "1" and $proveedoraux->getProperty('clausula') eq "1") or 
					($moneda eq "0" and $proveedoraux->getProperty('clausula') eq "0"))
				{
					my $selectcomp = $forminput->getfield('selectcomp');
					
					my @ids = split(',', $selectcomp); 
					
					my $primer_valor;
					my $cotiz_distinta = 0;
					my $cotizacion_ref = $forminput->getfield('cotizacion');  

					##$Std::Config::debugging_digikol->ShowOnDebug('cargarinfo  --Cotizacion ref:  ' . $cotizacion_ref .  '<br>');	 
					foreach my $x_registro (@ids) {
						my $cotiz_cbte = $forminput->getfield('hid_cotizacion_' . $x_registro);
						##$Std::Config::debugging_digikol->ShowOnDebug('cargarinfo  --Cotizacion comproba:  ' . $cotiz_cbte .  '<br>');
						if ( $cotiz_cbte != $cotizacion_ref ) {
							$Std::Config::debugging_digikol->ShowOnDebug('cargarinfo  --son distintos cot cbte: ' .$cotiz_cbte . ' cotiz op: ' . $cotizacion_ref . '<br>');							
							if ( $proveedoraux->getProperty('clausula') eq "0")
								{ $txt_errores .= "El proveedor No es  CLAUSULA y la OP es en dolares.";}
							else 	
								{ $txt_errores .= "El proveedor es CLAUSULA y la OP es en pesos."; }
							$txt_errores .= "<br> Todos los comprobantes deben tener la misma cotización que la OP a generar.";  
							last; 
						}
					}
				
				} # Fin  - Condiciones clausulas
				
			}		
			if ($txt_errores) {
					$txt_errores = "<br>" . $txt_errores . "<br>" ;

					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\"><br>" . $txt_errores . "<br>" ;
					$pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			} else {
							
					my $tempform = Std::Template->new();
					$tempform->setruta($Pag::Config::formgenerar_op2);
					$tempform->setheaderhtml(0);
				
					my $camposform;
					my $validaciones="";
					
					#==== Texto de Errores
					$camposform->{'txt_errores'}	= $txt_errores;
					
					#==== Campo de Cotización
					my $numero = Std::Numero->new($forminput->getfield('cotizacion'));
					my $content	= $numero->FormatoNumero('NUMERO',3);

					my $campoaux = Std::HTMLObject->new();	
					$campoaux->setproperty('tipo','hidden');
					$campoaux->setproperty('name','cotizacion');
					$campoaux->setproperty('value',$content);
					$campoaux->setproperty('validacion','decimal');
					$validaciones.= $campoaux->getvalidacionsubmit();
					my $atributos=undef;
					$campoaux->setproperty('atributos',$atributos);

					$camposform->{'cotizacion'} 	= $content . $campoaux->gethtml();	
					
					#==== Campo Fecha O/P
					my $dia = today->day;
					my $mes = today->month;
					if (length($mes)  == 1) {$mes = "0$mes";}
					if (length($dia) == 1) {$dia = "0$dia";}

					my $fecha_op 		= Std::Fecha->new($dia. '-' . $mes . '-' . today->year);
					my $campoaux = Std::HTMLObject->new();	
					$campoaux->setproperty('tipo','text');
					$campoaux->setproperty('name','fecha_op');
					$campoaux->setproperty('value', $fecha_op->getFecha());
					my $atributos=undef;
					$atributos->{'size'}='12';
					$atributos->{'maxlength'}='10';
					$campoaux->setproperty('atributos',$atributos);
					$campoaux->setproperty('validacion','fecha');
					$campoaux->setproperty('helper','calendario');
					$campoaux->setproperty('nulos','S');
					$validaciones.= $campoaux->getvalidacionsubmit();
					$camposform->{'fecha_op'} = $campoaux->gethtml();
				
					#==== Campo Provee
					#==== Campo hidden cod_prove
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','hidden');
					$tag->setproperty('name','h_cod_provee');
					$tag->setproperty('value', $cod_provee);
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					
					#==== Campo hidden nombre_prove
					my $tag_np = Std::HTMLObject->new();	
					$tag_np->setproperty('tipo','hidden');
					$tag_np->setproperty('name','h_nombre_provee');
					$tag_np->setproperty('value', $nombre_provee);
					my $atributos=undef;
					$tag_np->setproperty('atributos',$atributos);
					
					
					$camposform->{'provee'} 	= $nombre_provee . '(' .  $cod_provee . ')' . $tag_np->gethtml() . $tag->gethtml();
					
					#==== Campo de Moneda
					# MMQT Se Respeta la moneda de los cbtes				
					my $monedad_desc = ""; 
					if ($moneda eq '0') {
					  $monedad_desc = "DOLARES"; 
					} else {
					  $monedad_desc = "PESOS"; 
					} 

					#==== Campo hidden moneda
					my $tag_mon_h = Std::HTMLObject->new();	
					$tag_mon_h->setproperty('tipo','hidden');
					$tag_mon_h->setproperty('name','moneda');
					$tag_mon_h->setproperty('value', $moneda);
					my $atributos=undef;
					$tag_mon_h->setproperty('atributos',$atributos);

					$camposform->{'moneda'} 	= $monedad_desc . " " . $tag_mon_h->gethtml();

					#==== Tabla de Retenciones
					if ( $id_sucursal_input eq "1" ||  $id_sucursal_input eq "7"  ||  $id_sucursal_input eq "10" )
					{
					
						$camposform->{'retenciones'} = &listoRetencionesDefault($cod_provee, $sucursal_aux_input->getProperty('dblink'));
					} else {
						$camposform->{'retenciones'} = "";
					}	
					#==== Descuentos comerciales
					$camposform->{'tit_dc'} = "DC (USD): ";
										
					my $numero = Std::Numero->new(0);
					my $content	= $numero->FormatoNumero('NUMERO');
						
					$campoaux = Std::HTMLObject->new();	
					$campoaux->setproperty('tipo','text');
					$campoaux->setproperty('name','desc_comercial');
					$campoaux->setproperty('value',$content);
					my $atributos=undef;
					$campoaux->setproperty('atributos',$atributos);
					$campoaux->setproperty('validacion','decimal');
					$camposform->{'desc_comercial'} 	= $campoaux->gethtml();	
					$validaciones.= $campoaux->getvalidacionsubmit();		

					#==== Tabla de Comprobantes
					my $total_op       = 0.0; 
					my $total_pesos_op = 0.0; 
					($camposform->{'comprobantes_elegidos'}, $total_op, $total_pesos_op) = &procesoSeleccion($cod_provee);
					
					$Std::Config::debugging_digikol->ShowOnDebug('En cargarinfo - UNIDADES OP o $$ según cbtes: ' . $total_op . '<br>');
					$Std::Config::debugging_digikol->ShowOnDebug('En cargarinfo - IMPORTE_TO OP : ' . $total_pesos_op . '<br>');
					
					#==== Campo Provee
					$camposform->{'total_a_pagar'} 	= &listoTotalAPagar($total_op , $total_pesos_op );
					
					#==== Boton Submit
					my $campoaux = Std::HTMLObject->new();	
					$campoaux->setproperty('tipo','submit');
					$campoaux->setproperty('name','boton');
					$campoaux->setproperty('value','Continuar');
					my $b_volver = "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
					$camposform->{'boton'} 	= $campoaux->gethtml() . '	' .  $b_volver;
					
					my $campoaux = Std::HTMLObject->new();
					$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
					
					$camposform->{'action_form'}	= $Pag::Config::cgiliscomp_pago . "?action=cargarinfoimpos"
														. "&id_sucursal=" . $id_sucursal_input;
						
									
					$tempform->setcampos($camposform);
					$pantalla = $tempform->parsear();
				}	
			
			
		}
	elsif ($action eq "cargarinfoimpos")
		{
			$txt_errores = ""; 
			if ( $id_sucursal_input eq "1" || $id_sucursal_input eq "7" || $id_sucursal_input eq "10")
			{
				$txt_errores .= &validoRetencionesOP();	
				$txt_errores .= &validoRetencionesAgip();	
			}	
			$txt_errores .= &validoCargaInfo();

			if ($txt_errores) {
				$txt_errores = "<br>" . $txt_errores . "<br>" ;

				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\"><br>" . $txt_errores . "<br>" ;
				$pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			} else 
			{
				my $tempform = Std::Template->new();
				$tempform->setruta($Pag::Config::formgenerar_op3);
				$tempform->setheaderhtml(0);
			
				my $camposform;
				my $validaciones="";
				
				my $total_retenciones        = 0.0;
				my $total_retenciones_mon_op = 0.0;
				
				#==== Campo hidden cotizacion
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','h_cotizacion');
				$tag->setproperty('value',$forminput->getfield('cotizacion'));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				#==== Campo de Cotización
				$camposform->{'cotizacion'} 	= $forminput->getfield('cotizacion') . "   " . $tag->gethtml() . "\n" ;;
				
				#==== Campo hidden fecha_op
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','h_fecha_op');
				$tag->setproperty('value',$forminput->getfield('fecha_op'));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
					
				#==== Campo Fecha O/P
				$camposform->{'fecha_op'} = $forminput->getfield('fecha_op') . "   " . $tag->gethtml() . "\n" ;	
				
				#==== Campo hidden cod_provee
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_cod_provee');
				$tag->setproperty('value',$forminput->getfield('h_cod_provee'));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);

				$camposform->{'provee'} 	=   # Campo HIDDEN  
												$tag->gethtml() . "\n"
												# TEXTO Nombre PROVEEDOR
				                               . $forminput->getfield('h_nombre_provee') . "   " 
											   . "(" . $forminput->getfield('h_cod_provee') . ")" . "\n" ;	
						
				#==== Campo de Moneda
				my $v_moneda = ""; 
				if  ($forminput->getfield('moneda') eq '1')  {
					$v_moneda = 'PESOS'; 
				} else  { 	
					$v_moneda = 'DOLARES'; 
				}			
				
				#==== Campo hidden moneda
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','h_moneda');
				$tag->setproperty('value',$forminput->getfield('moneda'));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				
				$camposform->{'moneda'}	    =  $v_moneda . "  " . $tag->gethtml() . "\n" ;;
			
				##$v_combo_moneda->gethtml('N','', 'value', 'asc');
				$camposform->{'tit_obs'}		    = ""; 
				$camposform->{'observaciones'}	    = ""; 
				
				#==== Tabla de Comprobantes
				my $importe_imponible_pago 			= 0.00;
				my $importe_imponible_pago_pesos 	= 0.00;
				my $importe_imponible_ib_pago_pesos = 0.00;
				my $total_general_cbte				= 0.00;
				my $total_general_op 				= 0.00;
				my $total_dolares_op				= 0.00;
				($camposform->{'comprobantes_elegidos'}
				      , $importe_imponible_ib_pago_pesos
				      , $importe_imponible_pago_pesos
					  , $importe_imponible_pago
					  , $total_general_cbte
					  , $total_general_op
					  , $total_dolares_op) = &listoComprobantesElegidos();
							
					  
				
				#==== Tabla de retenciones calculadas
				my $fecha_emision 		= Std::Fecha->new($forminput->getfield('fecha_op'));
				my $fecha_pago          = $fecha_emision->getFecha('DB'); 
				
				if ( $id_sucursal_input eq "1" || $id_sucursal_input eq "7" || $id_sucursal_input eq "10"  )
				{
					(  $camposform->{'retenciones_calculadas'}
					, $total_retenciones
					, $total_retenciones_mon_op) = &CalculoRetenciones($importe_imponible_ib_pago_pesos
															      , $importe_imponible_pago_pesos
															      , $fecha_pago
																  , $forminput->getfield('desc_comercial')
																  , $sucursal_aux_input->getProperty('dblink'));
				} else {
					$camposform->{'retenciones_calculadas'} = "";
				}
							
				##$v_combo_moneda->gethtml('N','', 'value', 'asc');
				$camposform->{'tit_obs'}		    = ""; 
				$camposform->{'observaciones'}	    = ""; 
						
				my $diferencias = 0.000; 
				$Std::Config::debugging_digikol->ShowOnDebug('cargarinfoimpos - total_general_cbte $$$: ' . $total_general_cbte . '<br>');	  
				$Std::Config::debugging_digikol->ShowOnDebug('cargarinfoimpos - total_general_op USD o $$: '   . $total_general_op . '<br>');
				$Std::Config::debugging_digikol->ShowOnDebug('cargarinfoimpos - cotizacion : '   . $forminput->getfield('cotizacion') . '<br>');
				$Std::Config::debugging_digikol->ShowOnDebug('cargarinfoimpos - total suma dolares : '   . $total_dolares_op . '<br>');
				if ($forminput->getfield('moneda') eq "0") 
				{ 
					# dolares  la diferencia entre el total de USD * Cotizacion - TOTAL sumatoria de Comprobatnes en Pesos
					###$total_general_cbte = int($total_general_cbte*100)/100;
					my $op_pesificada = sprintf("%.2f", ($total_general_op * $forminput->getfield('cotizacion') ));
					$Std::Config::debugging_digikol->ShowOnDebug('cargarinfoimpos - op_pesificada: '   . $op_pesificada . '<br>');
					$diferencias = $op_pesificada - $total_general_cbte; 
				} else {
					##OP en pesos
					my $op_pesificada = sprintf("%.2f", ($total_dolares_op * $forminput->getfield('cotizacion') ));
					$Std::Config::debugging_digikol->ShowOnDebug('cargarinfoimpos - op_pesificada: '   . $op_pesificada . '<br>');
					$diferencias = $op_pesificada - $total_general_cbte; 
					$Std::Config::debugging_digikol->ShowOnDebug('cargarinfoimpos ... como el pago es en $$ no tengo diferencias... <br>');
					$diferencias = 0; 

				}	

				$Std::Config::debugging_digikol->ShowOnDebug('cargarinfoimpos - diferencias: '   . $diferencias . '<br>');
				
				#==== Tabla de TOTAL a PAGAR
				$camposform->{'total_a_pagar'} = &listoTotalAPagarCbtes(  $total_general_cbte - $total_retenciones
																	   , $total_general_op - $total_retenciones_mon_op 
																	   , $diferencias);
				
				#==== Tabla de formaPago
				$camposform->{'formapago'} = &listoFormaPago($id_sucursal_input, $forminput->getfield('h_cod_provee'));

						
				
				#==== Boton Submit
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','submit');
				$campoaux->setproperty('name','boton');
				$campoaux->setproperty('value','Continuar');
				
				my $b_volver = "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
				$camposform->{'boton'} 	= $campoaux->gethtml() . '	' .  $b_volver;
				
				$camposform->{'action_form'}	= $Pag::Config::cgiliscomp_pago . "?action=graboOP"
														. "&id_sucursal=" . $id_sucursal_input;
				$tempform->setcampos($camposform);
				$pantalla = $tempform->parsear();
				
				

			}	
		}
	elsif ($action eq "graboOP")
		{			
		
			
		    my $result  		= "";
			##my $error   		= 'N';
			my $txt_errores		= "";
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal_input);
			#my $importe			= 0.00;
			#$Std::Config::debugging_digikol->ShowOnDebug('En GraboOP<br>');
			#($txt_errores, $importe) = &validoImporteOP();	
			($txt_errores) = &validoImporteOP();	

			$txt_errores .= &validoDatosOP($id_sucursal_input);	

			$txt_errores .= &validoCbtesOPImputados($id_sucursal_input);	
						
			$txt_errores .= &validoDatosFondosOP($id_sucursal_input); 
			
			$Std::Config::debugging_digikol->ShowOnDebug('ERRORES: ' . $txt_errores . '<br>');
						
			my $opaux		= Tango::OP->new($conexionbd->conexion());
			
			if ($txt_errores) {
				$txt_errores = "<br>" . $txt_errores . "<br>" ;

				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\"><br>" . $txt_errores . "<br>" ;
				$pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			} else {
				
				
				my $fecha_emision 		= Std::Fecha->new($forminput->getfield('h_fecha_op'));
				$Std::Config::debugging_digikol->ShowOnDebug('fecha_emision_get_fecha : ' . $fecha_emision->getFecha('DB') . " --- "  . '<br>');
				my $proveedoraux	= Ope::Prestador->new($conexionbd->conexion());
				$opaux->setProperty('COD_PROVEE', 		$forminput->getfield('hid_cod_provee'));
				$proveedoraux->getDatosFromCod($id_sucursal_input, $opaux->getProperty('COD_PROVEE'));
				my $rec_provee_tango	= $proveedoraux->getDatosPrestadorTango();
				$opaux->setProperty('id_sucursal', 		$id_sucursal_input);
				$opaux->setProperty('sucursal_dblink', $sucursal_aux->getProperty('dblink'));
				$opaux->setProperty('CAT_IVA', 			$rec_provee_tango->{'cond_iva'});
				$opaux->setProperty('D_CITI_OPERA', 	$rec_provee_tango->{'citi_opera'});
				$opaux->setProperty('D_CITI_TIPO', 		$rec_provee_tango->{'citi_tipo'});
				$opaux->setProperty('CAT_IVA', 			$rec_provee_tango->{'cond_iva'});
				$opaux->setProperty('CUIT', 			$rec_provee_tango->{'n_cuit'});
				$opaux->setProperty('NOMBRE_PROVEE', 	$rec_provee_tango->{'nom_provee'});
				$opaux->setProperty('PROVEE_N_ING_BRUT',$rec_provee_tango->{'n_ing_brut'});
				$opaux->setProperty('PROVEE_DOMICILIO', $rec_provee_tango->{'domicilio'});
				$opaux->setProperty('PROVEE_LOCALIDAD', $rec_provee_tango->{'localidad'});
				$opaux->setProperty('PROVEE_C_POSTAL', 	$rec_provee_tango->{'c_postal'});
				
				if ( $opaux->getProperty('id_sucursal') eq 2)
				{
					$opaux->setProperty('CERRADO', 	0);
					$opaux->setProperty('TMC_CN_ASTOR','S');
					$opaux->setProperty('TMC_GENERA_ASIENTO', 'S');
				}
				
				if ( $opaux->getProperty('id_sucursal') eq 7 or $opaux->getProperty('id_sucursal') eq 10)
					{	$opaux->setProperty('TMC_ID_SBA02', 	46); }
				
				$opaux->setProperty('CLAUSULA_PROVEE', 	$rec_provee_tango->{'clausula'});
				$opaux->setProperty('COTIZACION', 		$forminput->getfield('h_cotizacion'));
				$opaux->setProperty('FECHA_EMIS', 		$fecha_emision->getFecha('DB'));
				$opaux->setProperty('TOTAL_IMPONIBLE', 	$forminput->getfield('hid_total_imponible'));
				$opaux->setProperty('TOTAL_IMPONIBLE_PESOS'   , 	$forminput->getfield('hid_total_imponible_pesos'));
				$opaux->setProperty('TOTAL_IMPONIBLE_PESOS_IB', 	$forminput->getfield('hid_total_imponible_pesos_ib'));
				
				## Cargo en el objeto los datos de los comprobantes asociados al pago.
				($txt_errores, $opaux) = cargoDocumentosAImputarOP($forminput, $opaux);
				## Cargo los datos asociados con las retenciones
				my $importe_reten =0.00;
				my $importe_reten_mon_op =0.00;
				($txt_errores, $opaux,$importe_reten ,$importe_reten_mon_op) = cargoRetencionesOP($forminput, $opaux);
				
				my $importe_fondos =0.00;
				($txt_errores, $opaux,$importe_fondos) = cargoFormasPagoOP($forminput, $opaux);

				$Std::Config::debugging_digikol->ShowOnDebug('GRABOOP: importe_reten : ' 				. $importe_reten . " --- "  . '<br>');
				$Std::Config::debugging_digikol->ShowOnDebug('GRABOOP: importe_fondos : ' 				. $importe_fondos . " --- "  . '<br>');
				$Std::Config::debugging_digikol->ShowOnDebug('GRABOOP: TOTAL_IMPONIBLE_PESOS : ' 		. $opaux->getProperty('TOTAL_IMPONIBLE_PESOS')  		. " --- "  . '<br>');
				$Std::Config::debugging_digikol->ShowOnDebug('GRABOOP: hid_total_imponible_pesos : ' 	. $forminput->getfield('hid_total_imponible_pesos')  	. " --- "  . '<br>');
				$Std::Config::debugging_digikol->ShowOnDebug('GRABOOP: hid_total_imponible : ' 			. $forminput->getfield('hid_total_imponible')  			. " --- "  . '<br>');
				$Std::Config::debugging_digikol->ShowOnDebug('GRABOOP: total_general_pesos : ' 			. $forminput->getfield('total_general_pesos')   		. " --- "  . '<br>');
				$Std::Config::debugging_digikol->ShowOnDebug('GRABOOP: total_general_op : ' 			. $forminput->getfield('total_general_op')   			. " --- "  . '<br>');
				$Std::Config::debugging_digikol->ShowOnDebug('GRABOOP: hid_total_general_dolares : ' 	. $forminput->getfield('hid_total_general_dolares')   	. " --- "  . '<br>');

				
				my $importe_en_pesos    = 0.0;	
				my $importe_en_unidades = 0.0;	
				if ( $forminput->getfield('h_moneda') eq '0') 
				{ #  CERO => LA OP ESTA EN DOLARES 
#						$importe_en_pesos = sprintf("%.2f", $importe * $forminput->getfield('h_cotizacion'));
#						$importe_en_pesos    = $importe_en_pesos + $importe_reten;
# 13-09-08 
						$Std::Config::debugging_digikol->ShowOnDebug('PESOS PARA IMPORTE_TO de OP  : ' . $forminput->getfield('total_general_pesos') . " --- "  . '<br>');
						$importe_en_pesos 		= sprintf("%.2f", $forminput->getfield('total_general_pesos'));
#						$importe_en_unidades 	= sprintf("%.2f", $forminput->getfield('total_general_op')); 
						$importe_en_unidades 	= sprintf("%.2f", $forminput->getfield('total_general_op')); 
						###$importe_en_pesos 		= sprintf("%.2f", $importe_en_unidades * $forminput->getfield('h_cotizacion'));
						###$importe_en_pesos 		= int($importe_en_unidades * $forminput->getfield('h_cotizacion')*100/100);

						($txt_errores) = cargoDiferenciaOP($opaux, $importe_reten, $importe_fondos, $importe_en_pesos);
						
						$opaux->setProperty('IMPORTE_TO', $importe_en_pesos );	
						$opaux->setProperty('IMPORTE_NE', $importe_en_pesos );	
						$opaux->setProperty('UNIDADES'  , $importe_en_unidades);										 
						
						
				} 
				else 
				{
					## PESOS
						if ( $opaux->getProperty('CLAUSULA_PROVEE'))
						{
							$importe_en_pesos 		= sprintf("%.2f", $forminput->getfield('hid_total_general_dolares') * 
																			$forminput->getfield('h_cotizacion'));
							$importe_en_unidades 	= sprintf("%.2f", $forminput->getfield('hid_total_general_dolares')); 
							
							($txt_errores) = cargoDiferenciaOP($opaux, $importe_reten, $importe_fondos, $importe_en_pesos);
						} 
						else {
							$importe_en_pesos 		= sprintf("%.2f", $forminput->getfield('total_general_pesos'));
							###$importe_en_unidades 	= sprintf("%.2f", $forminput->getfield('hid_total_general_dolares')); 
							$importe_en_unidades 	= sprintf("%.2f", $forminput->getfield('total_general_pesos')/ 
																		$forminput->getfield('h_cotizacion'));
						}
						
						$opaux->setProperty('IMPORTE_TO', $importe_en_pesos);
						$opaux->setProperty('IMPORTE_NE', $importe_en_pesos);
						$opaux->setProperty('UNIDADES'  , $importe_en_unidades );					
				}
				
				
				
				$opaux->setProperty('MON_CTE',    $forminput->getfield('h_moneda'));	
				
				
			
				my $n_ord_pago = "";
				
			
				my $sufijo = "";
				my ($chequera, $proxnro, $importech, $fechaCheq) = split('_', $forminput->getfield('chequera_0'));
				if ($chequera eq '90') {
					$sufijo = '_T';
				}
				elsif ($chequera eq '80') {
					$sufijo = '_E';
				}

				$opaux->setProperty('CHEQUERA',    $chequera);

				if ( !$txt_errores ){
						(my $v_ncomp_in_c, $n_ord_pago , $result )= $opaux->insert(); 
				}
				if ( $result || $txt_errores) { 
						$txt_errores ="<br>La Orden de Pago no pudo ser creada por los siguientes errores<br>" .$txt_errores ;
						$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
						$pantalla .= "<br><br>Para ir a la pantalla de listado de comprobantes <a href=\"" 
									. $Ope::Config::cgiliscomprobantes . "\">Click Aquí</a>";			
				}else{							
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">O/P " . $n_ord_pago . " Creada ! <br><br>" ;
					
				
					my $archivo = 'OP_' . $opaux->getProperty('N_COMP') . '_' . $opaux->getProperty('COD_PROVEE') . $sufijo. '.pdf';
					
					my $link_dir = $Ope::Config::dirarchivosimpresionesops;
					if ( $opaux->getProperty('id_sucursal') eq 2)
					{
						$link_dir = $Ope::Config::dirarchivosimpresionesops_uk;
					}elsif ( $opaux->getProperty('id_sucursal') eq 7)
					{ 
						$link_dir = $Ope::Config::dirarchivosimpresionesops_nav;
					}
					elsif ( $opaux->getProperty('id_sucursal') eq 10)
					{ 
						$link_dir = $Ope::Config::dirarchivosimpresionesops_ush;
					}
					$pantalla .= "<br> Archivo Generado! Para verlo haga <a target=_blank href=\"" . $link_dir  
										. $archivo . "\">Click Aquí</a>.";
					$pantalla .= "<br><br>Para ir a la pantalla de listado de comprobantes <a href=\"" 
									. $Ope::Config::cgiliscomprobantes . "\">Click Aquí</a>";
				}					
			}					
	}
	else
		{my $pantalla = "Acción Inválida";}
		

	          #===== ARMO PANTALLA

    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
    if ($tipo_input eq "popup")
			{$mensaje->settemplate($Std::Config::templatehelppopup);}
	    	
    $mensaje->setusuario($usuario);
	$mensaje->settitulo('Generar Ordenes de Pago');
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


sub cargoDiferenciaOP 
{ 
	my $opaux			= shift;
	my $importe_reten	= shift;
	my $importe_fondos	= shift;
	my $importe_Cbtes	= shift;

	my $txt_errores 	= "";
	my $cod_cuenta      = "522109";

    my ($tipo_cuenta, $id_banco, $desc_cuenta, $desc_banco, $moneda, $id_cuenta) = $opaux->getTipoCuenta( $cod_cuenta);

	my $importe_pesos = sprintf("%.2f",  $importe_Cbtes - ( $importe_reten + $importe_fondos ) ); 
    my $unidades      = sprintf("%.2f", $importe_pesos / $opaux->getProperty('COTIZACION')); 
	  
	my $renglon_emi = 0; 
	if ( $importe_pesos > -5.00 || $importe_pesos < 5.00) {
		$Std::Config::debugging_digikol->ShowOnDebug('.     cargoDiferenciaOP Cuenta de Diferencia $ '  . $importe_pesos  .  " <br>");
		if ( $importe_pesos > 0.00 || $importe_pesos < 0.00 )
		{
			( $renglon_emi ) = $opaux->addLineImputaCuenta($cod_cuenta, $desc_cuenta, $importe_pesos, 'DIFERENCIA', $unidades, $moneda, $id_cuenta);
		}
		return;	
	}
	if ( $importe_pesos > 5.00 || $importe_pesos < -5.00 )
	{
		$txt_errores = "No puede generarse la OP porque la diferencia de redondeo es demasiado ALTA : " . $importe_pesos;
	}	
	return ($txt_errores);
}	

sub cargoDocumentosAImputarOP { 

	my $forminput	= shift;
	my $opaux		= shift;

	my $txt_errores = "";
	my $v_cantcomp = $forminput->getfield('hid_cant_comprobantes');
    $Std::Config::debugging_digikol->ShowOnDebug('Cantidad de comprobantes ' .  $v_cantcomp .  " <br>");
	
    for ( my $x_registro=1; $x_registro<= $v_cantcomp; $x_registro++ ) {
		my ( $tcomp_apli, $ncomp_apli ) = split('_', $forminput->getfield('hid_cbte_aplicado_' . $x_registro));
		my $importe_to_apli = 0;
					
		$opaux->addLine(
							  $forminput->getfield('hid_t_comp3_' 			. $x_registro) 
							, $forminput->getfield('hid_n_comp3_' 			. $x_registro) 
							, $forminput->getfield('hid_cod_provee') 
							, $forminput->getfield('hid_unidades3_' 		. $x_registro)
							, $forminput->getfield('hid_total3_' 			. $x_registro)
							, $forminput->getfield('hid_importene3_' 		. $x_registro)
							, $forminput->getfield('hid_importeex3_' 		. $x_registro)
							, $forminput->getfield('hid_moneda3_' 			. $x_registro)
							, $forminput->getfield('hid_cotizacion3_' 		. $x_registro)
							, $forminput->getfield('hid_fecha_emis3_' 		. $x_registro)
							, $forminput->getfield('hid_cod_sector3_' 		. $x_registro)
							, $forminput->getfield('hid_fecha_vto3_' 		. $x_registro)
							, $tcomp_apli
							, $ncomp_apli
							, $importe_to_apli							
				)
							
	} # fin for comprobantes
		
	return ($txt_errores, $opaux);
}	



sub cargoRetencionesOP { 

	my $forminput	= shift;
	my $opaux		= shift;

	my $txt_errores 	= "";
	my $importe_reten 			= 0.00;
	my $importe_reten_mon_op 	= 0.00;
	my $v_cantcomp = $forminput->getfield('h_cant_retenciones');
	$Std::Config::debugging_digikol->ShowOnDebug('Cant. retenciones' .  $v_cantcomp .  " <br>");
	for ( my $x_registro=1; $x_registro<= $v_cantcomp; $x_registro++ ) {
			
		$opaux->addLineRet(
							  $forminput->getfield('h_tipo_reten' . $x_registro) 
							, $forminput->getfield('h_cod_reten'  . $x_registro) 
							, $forminput->getfield('retencion_'   . $x_registro) 
						);
		$importe_reten = $importe_reten + $forminput->getfield('retencion_'   . $x_registro);								
		$importe_reten_mon_op = $importe_reten_mon_op + $forminput->getfield('retencion_mon_op_'   . $x_registro);		
	}
		
	return ($txt_errores, $opaux, $importe_reten, $importe_reten_mon_op);
}	

sub cargoFormasPagoOP { 

	my $forminput	= shift;
	my $opaux		= shift;

	my $txt_errores = "";
	my $chequera = "";
	my $proxnro = "";
	my $importech = 0.0;
	my $fechaCheq = "";
	my $banco_cta = ""; 
	my $banco_cta_mon = ""; 
	
	my $importe_pesos	= 0.00;
	my $flag = 0;
	for (my $i = 0; $i < 5; $i++)
	{
		my $importe_pesos_fondo = 0.0; 
	$Std::Config::debugging_digikol->ShowOnDebug('Chequera'       . $forminput->getfield('chequera_' . $i)  .  " <br>");
	$Std::Config::debugging_digikol->ShowOnDebug('Nro. Cheque'    . $forminput->getfield('nro_cheque_' . $i)  .  " <br>");
	$Std::Config::debugging_digikol->ShowOnDebug('Nro. Interno; ' . $forminput->getfield('n_internoCheque_' . $i)  .  " <br>");
		if ( $forminput->getfield('banco_' . $i) != 0 )
		{
				$flag = 1;	
				($chequera, $proxnro, $importech, $fechaCheq) = split('_', $forminput->getfield('chequera_' . $i)); 
				$Std::Config::debugging_digikol->ShowOnDebug('Fecha Cheque:'       . $fechaCheq  .  " <br>");
				my $fecha_cheque= Std::Fecha->new($fechaCheq );
				$Std::Config::debugging_digikol->ShowOnDebug('CHEQUERA -->  ' . $chequera  .  " <br>");
				
				# Separo el nro de cuenta de la moneda de la cta 
				($banco_cta,$banco_cta_mon) = split('_', $forminput->getfield('banco_' . $i) );
				
				($importe_pesos_fondo) = $opaux->addLineFondos(
							  $banco_cta 
							, $chequera
							, $forminput->getfield('nro_cheque_' . $i) 
							, $forminput->getfield('importe_cheque_mon_cta_' . $i) 
							, $forminput->getfield('orden_cheque_' . $i)
							, $forminput->getfield('n_internoCheque_' . $i)
							, $fecha_cheque
						 );
				$importe_pesos = $importe_pesos + $importe_pesos_fondo;
		  }			 
	}	# Fin del while			 
		
	if ( $flag eq 0 )
	{
		$txt_errores = "No se marcó una forma de pago...";
	}	
			
	return ($txt_errores, $opaux, $importe_pesos );
}	

# NO SE UTILIZA MAS 
# Se muestra la moneda de los Cbtes Seleccionados
sub ArmoComboMonedas{
	my $mon_cte	     	= shift;
	my $tipo_selected	= shift;
	
	if (!$tipo_selected)
		{$tipo_selected = '0';}
		
	my $combotipomoneda	= Std::ComboOpciones->new($mon_cte,$tipo_selected);
	
	$combotipomoneda->addopcion('0'   ,'DOLARES');
	$combotipomoneda->addopcion('1'  ,'PESOS');
	
	return $combotipomoneda;
}


sub ArmoComboFormasDePago {
	my $cuentaSelected		= shift;
	my $chequeraSelected	= shift;
	my $indice				= shift;
	my $campoCuenta			= shift;
	my $campoChequera		= shift;
	my $orden				= shift;
	my $arregloCuenta		= shift;
	my $cantCuenta			= shift;	
	my $campoNroCheque		= shift;	
	my $op					= shift;
	

	my $sucursal_aux = Ope::Sucursal->new( $op->{'CONEXION'}, $op->getProperty('id_sucursal'));
	my $txt_combocuenta="";
	my $txt_java="";
	#my $txt_java_cheque="";
	my $txt_combochequera="";
	$Std::Config::debugging_digikol->ShowOnDebug('ORDEN EN EL COMBO: ' . $orden .'<br>');
	##===== Inicializo Combos
	$txt_combocuenta.="<SELECT name=\"". $campoCuenta     . "\" onChange=\"redirect_" . $indice . "(this.options.selectedIndex)\">\n";
	$txt_combochequera.="<SELECT name=\"". $campoChequera . "\" onChange=\"redirectNroCheque_" . $indice . "(this.options.selectedIndex)\">\n";
	##$txt_combochequera.="<SELECT name=\"". $campoChequera . "\">\n";
	
	##===== Inicializo Script

	$txt_java.="<SCRIPT>\n";
	$txt_java.="    <!--\n";
	$txt_java.="    var groups" . $indice . "=document.generarop3." . $campoCuenta . ".options.length\n";
	$txt_java.="    var group" . $indice . "=new Array(groups" . $indice . ")\n";
	#$txt_java.="    var groupCheque" . $indice . "=new Array(groups" . $indice . ")\n";
	$txt_java.="    for (i=0; i<groups" . $indice . "; i++) {\n";
	$txt_java.="         group" . $indice . "[i]=new Array()\n";
	#$txt_java.="         groupCheque" . $indice . "[i]=new Array()\n";
	$txt_java.="    }\n";
	
	if (!$cuentaSelected)
		{$txt_combocuenta.="<option value=\"0\" selected >Elegir Cuenta</option>\n";}
	else
		{$txt_combocuenta.="<option value=\"0\">Elegir Cuenta</option>\n";}
	
	#my $indiceGlobal=0;
    for (my $indiceCuenta=0; $indiceCuenta<$cantCuenta; $indiceCuenta++) {
   			
   			if ($arregloCuenta->[$indiceCuenta]{'cuenta_cast'} eq $cuentaSelected) {
   					$txt_combocuenta.="<option value=\"" . $arregloCuenta->[$indiceCuenta]{'cuenta_cast'} 
										   . "_" . $arregloCuenta->[$indiceCuenta]{'MONEDA'} 
										   . "\" selected> "
					                       . $arregloCuenta->[$indiceCuenta]{'cuenta_cast'} 
										   . " - " . $arregloCuenta->[$indiceCuenta]{'DESCRIPCIO'} 
										   . " - " . $arregloCuenta->[$indiceCuenta]{'MONEDA_CTA'} 
										   . "</option>\n";
		
					if (!$chequeraSelected)
		   			 	{$txt_combochequera.="<option value=\"0___\" selected >Elegir Chequera</option>\n";}
		  			else
		       			{$txt_combochequera.="<option value=\"0___\">Elegir Chequera</option>\n";}
   			}
   			else {
	   			$txt_combocuenta.="<option value=\"" . $arregloCuenta->[$indiceCuenta]{'cuenta_cast'}
                                           . "_" . $arregloCuenta->[$indiceCuenta]{'MONEDA'} 
										   . "\"> "
				                    . $arregloCuenta->[$indiceCuenta]{'cuenta_cast'} 
									. " - " . $arregloCuenta->[$indiceCuenta]{'DESCRIPCIO'} 
									. " - " . $arregloCuenta->[$indiceCuenta]{'MONEDA_CTA'} 
									. "</option>\n";
			}

				
		    my $query = Std::Query->new($conexionbd->conexion());
			my $fechaaux	= Std::Fecha->new();
			
			my $query_stmt  = "";
			
			if ( $arregloCuenta->[$indiceCuenta]{'cuenta_cast'} eq '111301') {  ## 111301 - VALORES A DEPOSITAR
				$query_stmt   = "SELECT CAST(N_CHEQUE as int ) N_CHEQUERA, N_CHEQUE PROXIMO_NR, cast(IMPORTE_CH as decimal (10,3)) as IMPORTE_CH , ";
				$query_stmt   .= $fechaaux->getSqlServerSelect('FECHA_CHEQ', 'FECHA_CHEQ') . ", N_INTERNO "; 
				$query_stmt   .= " FROM  isa_tesoreria_cheques_terceros  "; 
				$query_stmt   .= " WHERE ESTADO = 'C' "; 
				$query_stmt   .= " ORDER BY N_CHEQUE  ";
			} 
			else {
				$query_stmt   = "SELECT ch.N_CHEQUERA, ch.PROXIMO_NR, null IMPORTE_CH, null FECHA_CHEQ , null N_INTERNO"; 
				$query_stmt   .= " FROM  " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablates_chequeras . " ch "; 
				$query_stmt   .= " WHERE ch.COD_CUENTA = '" . $arregloCuenta->[$indiceCuenta]{'cuenta_cast'} . "' "; 
				$query_stmt   .= " AND ch.PROXIMO_NR between ch.DESDE_HAB and ch.HASTA_HAB "; 
				$query_stmt   .= " ORDER BY PROXIMO_NR ";
			}

			#$Std::Config::debugging_digikol->ShowOnDebug('Chequera STMT: ' . $query_stmt .'<br>');
			
		    $query->querymultiple($query_stmt);
		        
		    my $arregloChequeras=$query->getfilas();
		    my $cantChequeras=$query->getcantfilas();
            my $seleccionado ="";
		 	$txt_java.="    group" . $indice . "[$indiceCuenta+1][0]=new Option(\"Elegir Chequera\",\"0___\")\n";
			#$indiceGlobal++;			
		    for (my $indiceChequera=0; $indiceChequera<$cantChequeras; $indiceChequera++) {

				###$Std::Config::debugging_digikol->ShowOnDebug('Chequera : ' . $indiceChequera . ' ' . $arregloChequeras->[$indiceChequera]{'N_CHEQUERA'}  . '<br>');
			
	   			if ($arregloCuenta->[$indiceCuenta]{'cuenta_cast'} eq $cuentaSelected)
    	    		{
    	    		 $Std::Config::debugging_digikol->ShowOnDebug('Query Chequeras: ' . $arregloChequeras->[$indiceChequera]{'N_CHEQUERA'} . " eq " . $chequeraSelected  . "<br>");
    	    			
					 if ($arregloChequeras->[$indiceChequera]{'N_CHEQUERA'} eq $chequeraSelected) {
                          $seleccionado = "selected";
        			 } else {
                          $seleccionado = "";
                     }
					 $txt_combochequera.="<option value=\"" 
					                  . $arregloChequeras->[$indiceChequera]{'N_CHEQUERA'} . "_" 
					                  . $arregloChequeras->[$indiceChequera]{'PROXIMO_NR'} . "\" " . $seleccionado . ">"
                                      . $arregloChequeras->[$indiceChequera]{'N_CHEQUERA'} . " " 
									  . $arregloChequeras->[$indiceChequera]{'IMPORTE_CH'} . " " 
									  . $arregloChequeras->[$indiceChequera]{'FECHA_CHEQ'} . " " 
									  . $arregloChequeras->[$indiceChequera]{'N_INTERNO'}  
									  . "</option>\n";
                }
	#			$txt_java_cheque.="    groupCheque". $indice . "[$indiceGlobal][0+1]=new Option(\"$arregloChequeras->[$indiceChequera]{'PROXIMO_NR'}\",\"$arregloChequeras->[$indiceChequera]{'PROXIMO_NR'}\")\n"; 
			 	$txt_java       .="    group" . $indice . "[$indiceCuenta+1][$indiceChequera+1]=new Option(\""
				                      . $arregloChequeras->[$indiceChequera]{'N_CHEQUERA'} . " " 
				                      . $arregloChequeras->[$indiceChequera]{'IMPORTE_CH'} . " " 
				                      . $arregloChequeras->[$indiceChequera]{'FECHA_CHEQ'} . " " 
									  . "\",\""
									  . $arregloChequeras->[$indiceChequera]{'N_CHEQUERA'} . "_" 
									  . $arregloChequeras->[$indiceChequera]{'PROXIMO_NR'} . "_" 
									  . $arregloChequeras->[$indiceChequera]{'IMPORTE_CH'} . "_" 
									  . $arregloChequeras->[$indiceChequera]{'FECHA_CHEQ'} . "_" 
									  . $arregloChequeras->[$indiceChequera]{'N_INTERNO'}  
									  . "\")\n";
	#			$indiceGlobal++;
			}
    }

	$txt_combocuenta.="</SELECT>\n";
	$txt_combochequera.="</SELECT>\n";
	#$txt_java.="	   \n";
	#$txt_java.= $txt_java_cheque . "\n"; 
	#$txt_java.="	   \n";
	
	#$txt_java.="    var tempNroCheque_" . $indice . "=document.generarop3.nro_cheque_" . $indice . "\n";
	$txt_java.="	function redirect_" . $indice . "(x){\n";
	#$txt_java.="		alert ( \"Valor de x:\" + x ) \n";
	$txt_java.="	   var temp_" . $indice . "=document.generarop3.". $campoChequera . "\n";
	$txt_java.="	   var temp_NroCheque_" . $indice . "=document.generarop3.". $campoNroCheque . "\n";
	$txt_java.="	   for (m=temp_" . $indice . ".options.length-1;m>0;m--){\n";
	$txt_java.="	   	   temp_" . $indice . ".options[m]=null\n";
	$txt_java.="	   }\n";
	$txt_java.="	   for (i=0;i<group" . $indice . "[x].length;i++){\n";
	$txt_java.="	   	   temp_" . $indice . ".options[i]=new Option(group" . $indice . "[x][i].text,group" . $indice . "[x][i].value)\n";
	#$txt_java.="	   	   tempNroCheque_" . $indice . " =hola";	
	$txt_java.="	   }\n";
	$txt_java.="	   temp_" . $indice . ".options[0].selected=true\n";
	$txt_java.="	   temp_NroCheque_" . $indice . ".value=''";
	$txt_java.="	}\n";
	$txt_java.="	//-->\n";
	
	
	$txt_java.="	function redirectNroCheque_"  . $indice . "(x){\n";
	$txt_java.="	   var tempChequera_"         . $indice . "=document.generarop3."                 . $campoChequera . " ;\n";
	$txt_java.="	   var tempNroCheque_"        . $indice . "=document.generarop3.nro_cheque_"      . $indice .  "; \n";
	$txt_java.="	   var tempOrden_"            . $indice . "=document.generarop3.orden_cheque_"    . $indice .  "; \n";
	$txt_java.="	   var tempImporteCheque_"    . $indice . "=document.generarop3.importe_cheque_mon_cta_"  . $indice .  "; \n";
	$txt_java.="	   var tempNroInternoCheque_" . $indice . "=document.generarop3.n_internoCheque_" . $indice .  "; \n";
	$txt_java.="	   a=tempChequera_"           . $indice . ".options[x].value;\n";
	$txt_java.="	   b=a.split('_') \n";
	$txt_java.="	   c=b[1].split('.') \n";
	$txt_java.="	   tempNroCheque_"        . $indice . ".value=c[0]; \n"; 
	$txt_java.="	   tempOrden_"            . $indice . ".value='" . $orden . "'; \n"; 
	$txt_java.="	   tempImporteCheque_"    . $indice . ".value=b[2] \n"; 
	#$txt_java.="		alert ( \"Valor de b[4]:\" + b[4] ) \n";
	$txt_java.="	   tempNroInternoCheque_" . $indice. ".value=b[4] \n"; 
	$txt_java.="	}\n";
	$txt_java.="	//-->\n";
	$txt_java.="</SCRIPT> \n";

	return ($txt_combocuenta, $txt_combochequera,  $txt_java);
}

sub ArmoScriptImporteRetencion{
	my $idx		= shift;
	
	my $txt_java = "";

	$Std::Config::debugging_digikol->ShowOnDebug('ArmoScriptImporteRetencion: ' . $idx .'<br>');
	
	##===== Inicializo Script

	$txt_java.="\n";
	$txt_java.="<SCRIPT TYPE=\"text/javascript\">\n";
	$txt_java.="<!--\n";
	$txt_java.="	function calculateImporteRetencion (){\n";
#	$txt_java.="	   alert ( \"Valor de x:\" + x ); \n";
	for(my $i=1; $i<=$idx; $i++) {
		$txt_java.="	   var tempImpRetencion_" . $i . "      =document.generarop3.retencion_" . $i . "; \n";
		$txt_java.="	   var tempImpRetencionOP_" . $i . "    =document.generarop3.retencion_mon_op_" . $i . "; \n";
		$txt_java.="	   var tempImpRetencionPESOS_" . $i . " =document.generarop3.retencion_" . $i . "; \n";
	} 
	
	$txt_java.="	   var tempImpRetencionTotalOP    " . "=document.generarop3.retencion_total_mon_op; \n";
	$txt_java.="	   var tempImpRetencionTotalPESOS " . "=document.generarop3.retencion_total_pesos; \n";

	
#	$txt_java.="	   alert ( \"Valor de tempImporteChequeCta_:\" + tempImporteChequeCta_" . $indice . ".value ); \n";
	$txt_java.="		var tempMonedaOP          = document.generarop3.h_moneda; \n";
	$txt_java.="		var tempCotizacion        = document.generarop3.h_cotizacion; \n";

	$txt_java.="		var tempTotalGeneralOP    = document.generarop3.total_general_op; \n";
	$txt_java.="		var tempTotalGeneralPESOS = document.generarop3.total_general_pesos; \n";
	$txt_java.="		var tempTotalAPagarOP     = document.generarop3.total_a_pagar_op; \n";
	$txt_java.="		var tempTotalAPagarPESOS  = document.generarop3.total_a_pagar_pesos; \n";
	
#	$txt_java.="	   alert ( \"Valor de b:\" + b ); \n";

	# Recalculo Montos retencion moneda OP
	$txt_java.="		if (tempMonedaOP.value == 1) \n";  # Moneda OP   1 = PESOS
	$txt_java.="			{  \n";
	for(my $i=1; $i<=$idx; $i++) {
		$txt_java.="				tempImpRetencionOP_" .$i . ".value      =parseFloat(tempImpRetencion_" .$i . ".value).toFixed(2); \n";
		$txt_java.="				tempImpRetencion_"   .$i . ".value      =parseFloat(tempImpRetencion_" .$i . ".value).toFixed(2); \n";
		$txt_java.="				tempImpRetencionPESOS_"   .$i . ".value =parseFloat(tempImpRetencion_" .$i . ".value).toFixed(2); \n";
	}
	$txt_java.="			} \n";
	$txt_java.="		else \n";
	$txt_java.="			{\n";
	for(my $i=1; $i<=$idx; $i++) {
		$txt_java.="				tempImpRetencionOP_" .$i . ".value=parseFloat(tempImpRetencion_" .$i . ".value / tempCotizacion.value).toFixed(2); \n";
		$txt_java.="				tempImpRetencion_"   .$i . ".value=parseFloat(tempImpRetencion_" .$i . ".value).toFixed(2); \n";
		$txt_java.="				tempImpRetencionPESOS_"   .$i . ".value=parseFloat(tempImpRetencion_" .$i . ".value).toFixed(2); \n";
	}
	$txt_java.="			}\n";

	# Monto Total Moneda OP
	$txt_java.="		tempImpRetencionTotalOP.value = parseFloat( parseFloat(tempImpRetencionOP_1.value) \n";
	for(my $i=2; $i<=$idx; $i++) {
		$txt_java.="									+ parseFloat(tempImpRetencionOP_" . $i . ".value) \n";
	}
	$txt_java.="									).toFixed(2); \n";

	# Monto Total Moneda PESOS
	$txt_java.="		tempImpRetencionTotalPESOS.value = parseFloat( parseFloat(tempImpRetencionPESOS_1.value) \n";
	for(my $i=2; $i<=$idx; $i++) {
		$txt_java.="									+ parseFloat(tempImpRetencionPESOS_" . $i . ".value) \n";
	}
	$txt_java.="									).toFixed(2); \n";

#	$txt_java.="	   alert ( \"Valor de tempTotalGeneralOP:\" + tempTotalGeneralOP.value ); \n";
#	$txt_java.="	   alert ( \"Valor de tempImpRetencionTotalOP:\" + tempImpRetencionTotalOP.value ); \n";
#	$txt_java.="	   alert ( \"Valor de tempTotalAPagarOP:\" + tempTotalAPagarOP.value ); \n";

	# Monto Total A Pagar OP
	$txt_java.="		tempTotalAPagarOP.value =  parseFloat(parseFloat(tempTotalGeneralOP.value)  \n"; 
	$txt_java.="                                            - parseFloat(tempImpRetencionTotalOP.value)).toFixed(2) \n"; 
	
	# Monto Total A Pagar OP
	$txt_java.="		tempTotalAPagarPESOS.value =  parseFloat(parseFloat(tempTotalGeneralPESOS.value)  \n"; 
	$txt_java.="                                            - parseFloat(tempImpRetencionTotalPESOS.value)).toFixed(2) \n"; 

	$txt_java.="        if ( tempTotalAPagarOP.value < 0 ) {\n"; 
	$txt_java.="            alert ( \"ERROR: La modificacion de las retenciones provoco que el importe de la OP sea menor a Cero\" );  \n"; 
	$txt_java.="        }  \n"; 

	$txt_java.="	}\n";
	$txt_java.="//-->\n";
	$txt_java.="</SCRIPT> \n";

	return ($txt_java);
}

# SE DEJO DE UTILIZAR
# sub ArmoScriptImporteMonCta {
	# my $indice				= shift;
	# my $campoCuenta			= shift;
	

	# my $txt_java="";

	# $Std::Config::debugging_digikol->ShowOnDebug('ArmoScriptImporteMonCta: ' . $indice .'<br>');
	
	# ##===== Inicializo Script

	# $txt_java.="<SCRIPT TYPE=\"text/javascript\">\n";
	# $txt_java.="<!--\n";
	# $txt_java.="	function calculateImporteMonCta_"  . $indice . "(x){\n";
# #	$txt_java.="	   alert ( \"Valor de x:\" + x ); \n";
	# $txt_java.="	   var tempCuenta_" . $indice . "             = document.generarop3."                 . $campoCuenta . " ;\n";
	# $txt_java.="	   var tempImporteCheque_" . $indice . "      = document.generarop3.importe_cheque_"  . $indice .  "; \n";
	# $txt_java.="	   var tempImporteChequeCta_" . $indice . "   = document.generarop3.importe_cheque_mon_cta_" . $indice .  "; \n";
	# $txt_java.="	   var tempImporteChequePesos_" . $indice . " = document.generarop3.importe_cheque_pesos_" . $indice .  "; \n";
	# $txt_java.="	   var tempTotalAPagarPESOS                   = document.generarop3.total_a_pagar_pesos; \n";
# #	$txt_java.="	   var diferencia                             = 0; \n";

	# for(my $i=0; $i<5; $i++) {
	   # $txt_java.="	   var tempSumChequePesos_" . $i . "      =document.generarop3.importe_cheque_pesos_" . $i . "; \n";
	# } 
	
	# #	$txt_java.="	   alert ( \"Valor de tempImporteChequeCta_:\" + tempImporteChequeCta_" . $indice . ".value ); \n";
	# $txt_java.="	   var tempMonedaOP=document.generarop3.h_moneda; \n";
	# $txt_java.="	   var tempCotizacion=document.generarop3.h_cotizacion; \n";
	# $txt_java.="	   a=tempCuenta_"             . $indice . ".value;\n";
	# $txt_java.="	   b=a.split('_'); \n";
# #	$txt_java.="	   alert ( \"Valor de b:\" + b ); \n";
	# $txt_java.="	   tempMonedaCta=b[1]; \n";
	# $txt_java.="	   if (tempMonedaCta == 0 ) {  \n"; # Moneda Cta    0 = PESOS
	# $txt_java.="			if (tempMonedaOP.value == 1) \n";  # Moneda OP   1 = PESOS
	# $txt_java.="				{ tempImporteChequeCta_"     . $indice . ".value=parseFloat( tempImporteCheque_" . $indice .".value).toFixed(2);  \n";
	# $txt_java.="				  tempImporteChequePesos_"   . $indice . ".value=parseFloat( tempImporteCheque_" . $indice .".value).toFixed(2);  \n";
	# $txt_java.="				} \n";
	# $txt_java.="			else \n";
	# $txt_java.="				{ tempImporteChequeCta_"     . $indice . ".value=parseFloat( tempImporteCheque_" . $indice .".value * tempCotizacion.value).toFixed(2); \n";
	# $txt_java.="				  tempImporteChequePesos_"   . $indice . ".value=parseFloat( tempImporteCheque_" . $indice .".value * tempCotizacion.value).toFixed(2);  \n";
	# $txt_java.="				} \n";
	# $txt_java.="		}else { \n"; # Moneda Cta    <>  PESOS
	# $txt_java.="			if (tempMonedaOP.value == 1) \n";  # Moneda OP   1 = PESOS
	# $txt_java.="				{ tempImporteChequeCta_"     . $indice . ".value=parseFloat( tempImporteCheque_" . $indice .".value / tempCotizacion.value).toFixed(2); \n";
	# $txt_java.="				  tempImporteChequePesos_"   . $indice . ".value=parseFloat( tempImporteCheque_" . $indice .".value).toFixed(2);  \n";
	# $txt_java.="				} \n";
	# $txt_java.="			else \n";
	# $txt_java.="				{ tempImporteChequeCta_"     . $indice . ".value=parseFloat( tempImporteCheque_" . $indice .".value).toFixed(2); \n";
	# $txt_java.="				  tempImporteChequePesos_"   . $indice . ".value=parseFloat( tempImporteCheque_" . $indice .".value * tempCotizacion.value).toFixed(2); \n";
	# $txt_java.="				} \n";
	# $txt_java.="		}	\n";	

# #  DESDE ACA MMQT 2013 AGO  25	
# #	$txt_java.="      if (tempMonedaCta == 0 ) {  \n"; # Moneda Cta    0 = PESOS
# #	$txt_java.="         if (tempMonedaOP.value != 1) { \n";  # Moneda OP   1 = PESOS
# #	$txt_java.="		    diferencia  = (tempTotalAPagarPESOS.value - \n";  # Moneda OP   1 = PESOS
# #	$txt_java.="		             parseFloat( parseFloat(tempSumChequePesos_0.value) \n";
# ##		$txt_java.="									+ parseFloat(tempSumChequePesos_" . $i . ".value) \n";
# #	}
# #	$txt_java.="									).toFixed(2)); \n";
# #	$txt_java.="	   alert ( \"Valor de diferencia:\" + diferencia ); \n";
# #	$txt_java.="	   alert ( \"Valor de tempPESOS:\" + tempTotalAPagarPESOS.value  ); \n";
# #	$txt_java.="	   alert ( \"Valor de tempPESOScheques:\" + parseFloat( parseFloat(tempSumChequePesos_0.value) \n";
# #	for(my $i=1; $i<5; $i++) {
# #		$txt_java.="									+ parseFloat(tempSumChequePesos_" . $i . ".value) \n";
# #	}
# #	$txt_java.="									).toFixed(2) ); \n";
# #	$txt_java.="         if (diferencia < 0.05 || diferencia > -0.05  ) { \n";  # Moneda OP   1 = PESOS
# #	$txt_java.="				 tempImporteChequeCta_"     . $indice . ".value=parseFloat( tempImporteChequeCta_"     . $indice . ".value - diferencia).toFixed(2); \n";
# #	$txt_java.="		    }	\n";	
# #	$txt_java.="         }	\n";	
# #  HASTA ACA MMQT 2013 AGO  25	
# #	$txt_java.="      }	\n";	
	
	# $txt_java.="	}\n";
	# $txt_java.="//-->\n";
	# $txt_java.="</SCRIPT> \n";

	# return ($txt_java);
# }

sub ArmoComboTiposRetencion{
	my $campo	     	= shift;
	my $tipo_selected	= shift;
	my $schema			= shift;
	my $queryst="";

	$queryst.=" SELECT DISTINCT ret.TIPO_RETEN,  ";
	$queryst.="    CASE ret.TIPO_RETEN "; 
	$queryst.="       WHEN 'G' THEN  'Ganancias' ";
	$queryst.="       WHEN 'I' THEN  'I.V.A.' ";
	$queryst.="       WHEN 'B' THEN  'I. Brutos' ";
	$queryst.="       WHEN 'O' THEN  'Otras' ";
	$queryst.="    END  TIPO_RETEN_DESC , ";
	$queryst.="    ret.COD_RETEN ,  "; 
	$queryst.="    ret.DESCRIPCIO ,  "; 
	$queryst.="    ret.COD_ANEXO  ";
	$queryst.=" FROM " . $schema . $Tango::Config::tablaretenciones . "  ret ";
	
	$queryst.=" WHERE TIPO_RETEN IN ( 'G', 'B') or  (TIPO_RETEN = 'O' and COD_ANEXO = '29') ";
	
	$queryst.=" ORDER BY ret.TIPO_RETEN, ret.COD_RETEN ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('LISTADO DE RETENCIONES ****: ' . $queryst . " **** "  . '<br>');
					
	my $query	= Std::Query->new($conexionbd->conexion());
	$query->querymultiple($queryst);
	my $arreglo	= $query->getfilas();		   
	my $cant	= $query->getcantfilas();
	
	if (!$tipo_selected)
		{$tipo_selected = ' ';}

	my $combo	= Std::ComboOpciones->new($campo,$tipo_selected);

    for (my $ite=0; $ite<$cant; $ite++) {
		$combo->addopcion($arreglo->[$ite]{'TIPO_RETEN'} . '_' . $arreglo->[$ite]{'COD_RETEN'} 
		                 ,        	$arreglo->[$ite]{'TIPO_RETEN_DESC'} 
						  . ' - ' . $arreglo->[$ite]{'COD_RETEN'} 
						  . ' - ' . $arreglo->[$ite]{'DESCRIPCIO'} 
						  . ' - ' . $arreglo->[$ite]{'COD_ANEXO'} 
						 );
	}

	$combo->addopcion(' ', ' ');

	return $combo;
}

sub listoFormaPago(){

	my $id_sucursal	= shift;
	my $cod_provee	= shift;
	
	my $listado_html = "";
	my $validaciones = "";
	
    $listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";

    # REGISTRO TITULO
    $listado_html .= "<tr>\n";		
	#==== Header de la Columna Tipo Comprobante
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_tipo_reten');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Forma de Pago');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml() . "\n";
	
	#==== Header de la Columna Chequera
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_chequera');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Chequera');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml() . "\n";

	#==== Header de la Columna Nro. Cheque
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_cheque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nro.Cheque');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml() . "\n";
	
	#==== Header de la Columna Importe
# 130908
#	my $tag = Std::HTMLObject->new();	
#	$tag->setproperty('tipo','celda');
#	$tag->setproperty('name','tit_Importe_cheque');
#	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
#	$tag->setproperty('content','Importe M/O');
#	my $atributos=undef;
#	$tag->setproperty('atributos',$atributos);
#	$listado_html.=$tag->gethtml() . "\n";	

	#==== Header de la Columna Importe Moneda Cuenta
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_Importe_cheque_mon_cta');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Importe Mon. Cta.');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml() . "\n";	
	
	
	#==== Header de la Columna A la orden de
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_orden_cheque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Orden de');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml() . "\n";	

		
    $listado_html .= "</tr>\n";
	
	my $op = Tango::OP->new($conexionbd->conexion());
	$Std::Config::debugging_digikol->ShowOnDebug('SUCURSAL OP FORMA DE PAGO : ' . $id_sucursal .'<br>');
	$op->setProperty('id_sucursal', $id_sucursal);
	my $arregloFormaPago;
	my $cantFormaPago= 0;
	
	## debo recorrer las facturas y calcular esto por cada una.
	
	($arregloFormaPago, $cantFormaPago) = $op->getFormaDePago();
	my $v_GlobalJavaScript 	= "";	
	
	my $proveedoraux	= Ope::Prestador->new($conexionbd->conexion());
	$proveedoraux->getDatosFromCod($id_sucursal, $cod_provee);
	my $rec_provee_tango	= $proveedoraux->getDatosPrestadorTango();
	
	$Std::Config::debugging_digikol->ShowOnDebug('Orden : ' . $rec_provee_tango->{'orden'} .'<br>');
	for (my $iret = 0; $iret < 5; $iret++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('COD CTA : ' . $arregloFormaPago->[$iret]{'COD_CTA'} . " --- " 
													. 'DESCRIPCION:' . $arregloFormaPago->[$iret]{'DESCRIPCIO'} .'<br>');
													
		

		# REGISTRO DETALLE
		$listado_html .= "<tr>\n";
								   
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name', 'banco_'. $iret);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);

		#==== Campo de Tipo Retencion
		my $v_comboBanco  		= "";
		my $v_comboChequera  	= "";
		my $v_txtJavaScript 	= "";
		$Std::Config::debugging_digikol->ShowOnDebug('indice : ' . $iret .'<br>');
		($v_comboBanco, $v_comboChequera, $v_txtJavaScript) = &ArmoComboFormasDePago( ""
		                                        , ""
												, $iret
												, 'banco_'. $iret
												, 'chequera_'. $iret
												, $rec_provee_tango->{'orden'}
												, $arregloFormaPago
												, $cantFormaPago
												, 'nro_cheque_'. $iret
												, $op
												);
												
		$tag->setproperty('content', $v_comboBanco );
		#$tag->setproperty('content', " ");
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#$v_GlobalJavaScript 	.= $v_txtJavaScript;
		
		##$Std::Config::debugging_digikol->ShowOnDebug('JAVA TXT: ' . $v_GlobalJavaScript .'<br>');
				
		#==== Detalle Cargar importe factura al renglon
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','chequera_' . $iret);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		#$tag->setproperty('value','');
		$tag->setproperty('content', $v_comboChequera);
		my $atributos=undef;
		$atributos->{'size'}='13';
		$atributos->{'maxlength'}='13';
		$tag->setproperty('atributos',$atributos);
		$tag->setproperty('validacion','decimal');
		$tag->setproperty('nulos','N');
		$validaciones.= $tag->getvalidacionsubmit();
		$listado_html.=$tag->gethtml() . " " . $v_txtJavaScript;
		
		
		#==== Detalle Cargar Nro Cheque
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','text');
		$tag->setproperty('name','nro_cheque_' . $iret);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('value','');
		my $atributos=undef;
		$atributos->{'size'}='13';
		$atributos->{'maxlength'}='13';
		$atributos->{'readonly'} = 'readonly';
		$tag->setproperty('atributos',$atributos);
		$tag->setproperty('validacion','decimal');
		$tag->setproperty('nulos','N');
		$validaciones.= $tag->getvalidacionsubmit();
		$listado_html .= "<td>\n" ; 
        $listado_html.=$tag->gethtml();
		$listado_html .= "</td>\n" ; 
		
		
#130908 		
#		$v_txtJavaScript = ""; 
#		($v_txtJavaScript) = &ArmoScriptImporteMonCta( $iret
#		                                              ,'banco_'. $iret);
#		
#		#==== Detalle Cargar importe factura al renglon
#		my $tag = Std::HTMLObject->new();
#		$tag->setproperty('tipo','text');
#		$tag->setproperty('name','importe_cheque_' . $iret);
#		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
#		$tag->setproperty('value','');
#		my $atributos=undef;
#		$atributos->{'size'}='13';
#		$atributos->{'maxlength'}='13';
#		$atributos->{'onChange'}="calculateImporteMonCta_" . $iret . "(this.value);";
#		$atributos->{'readonly'}='readonly';
#		$tag->setproperty('atributos',$atributos);
#		#$tag->setproperty('validacion','decimal');
#		$tag->setproperty('nulos','N');
#		$validaciones.= $tag->getvalidacionsubmit();
#		$listado_html .= "<td>\n" ; 
 #       $listado_html.=$tag->gethtml() . "\n";		
#	$listado_html .= "</td>\n" 
#     #                   . $v_txtJavaScript
#						. "\n"; 

		#==== Detalle Cargar importe Moneda Cuenta
		my $itag = Std::HTMLObject->new();	
		$itag->setproperty('tipo','text');
		$itag->setproperty('name','importe_cheque_mon_cta_' . $iret );
		$itag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$itag->setproperty('content', ' ');
		my $atributos=undef;
		$itag->setproperty('atributos',$atributos);
		#$listado_html.=$tag->gethtml();
		
		#==== Detalle Cargar importe Moneda Cuenta
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','imon_cta_' . $iret );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $itag->gethtml());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		
		#==== Detalle Cargar orden del cheque
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','text');
		$tag->setproperty('name','orden_cheque_' . $iret);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('value','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$tag->setproperty('nulos','N');
		$validaciones.= $tag->getvalidacionsubmit();
		$listado_html .= "<td>\n" ; 
        $listado_html.=$tag->gethtml();
		$listado_html .= "</td>\n" ; 
		
		#==== Detalle Cargar orden del cheque
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','n_internoCheque_' . $iret);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('value','');
		$listado_html .= "   " . $tag->gethtml() . "\n" ;
		                                        
		# #==== Detalle Cargar orden del cheque
		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','hidden');
		# $tag->setproperty('name','importe_cheque_pesos_' . $iret);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		# $tag->setproperty('value','');
		# $listado_html .= "   " . $tag->gethtml() . "\n" ;
		                                        

		#==== FIN DEL RENGLON
		$listado_html .= "</tr>\n";
		
		
	} # termina for de retenciones

    $listado_html .= "</table>\n";
    $listado_html .= $v_GlobalJavaScript;
	
	return $listado_html;
}	

 
sub CalculoRetenciones(){
	my $total_imponible_ib 	= shift;
	my $total_imponible    	= shift;
	my $pay_date           	= shift;
	my $desc_comercial		= shift;
	my $schema				= shift;
	
	my $tipo 		= "";
	my $codigo_ret 	= "";
	my $listado_html = "";
	
	
	$listado_html .= "\n";
	$listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";

    # REGISTRO TITULO
    $listado_html .= "   " . "<tr>\n";		
	#==== Header de la Columna Tipo Comprobante
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_tipo_reten');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Retención');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml() . "\n"; 
	
	#==== Header de la Columna Importe Moneda OP
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_ret_importe_op');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe M/O');
	my $atributos=undef;
	$atributos->{'width'} = '120';
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml() . "\n"; 

	#==== Header de la Columna Tipo Comprobante
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_ret_importe_pesos');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe Pesificado');
	my $atributos=undef;
	$atributos->{'width'} = '120';
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml() . "\n"; 
	
	$listado_html.= "   " . "</tr>" . "\n"; 	
	
	my $op = Tango::OP->new($conexionbd->conexion());
	$op->setProperty('COD_PROVEE', $forminput->getfield('h_cod_provee'));
	$op->setProperty('sucursal_dblink', $schema);
	

	my $total_retenciones         = 0.0;
	my $total_retenciones_mon_op  = 0.0;
	my $retencion                 = 0.0;
	my $retencion_mon_op          = 0.0; 
	my $diferencia                = 0.0;
	my $imp_porc                  = 0.0;
	my $cant_retenciones          = 0;

	for ( my $i=0; $i < 3; $i++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('TOTAL IMPONIBLE : ' . $total_imponible . '<br>');
		($tipo,$codigo_ret) = split('_', $forminput->getfield('tipo_reten_' . $i));
		if ( $tipo eq 'G' || $tipo eq 'B' || $tipo eq 'I' || $tipo eq 'O')
		{
			#hay retención
			$listado_html.= "   " . "<tr>" . "\n";

			
			$Std::Config::debugging_digikol->ShowOnDebug('COD RETEN en calculo retenciones : ' . $codigo_ret . '<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('TIPO  en calculo retenciones: '      . $tipo . '<br>');
			
			(my $arregloretenciones, my $cantretenciones) = $op->getRetencion($tipo, $codigo_ret);

			$Std::Config::debugging_digikol->ShowOnDebug('Monto NO_IMPONIB: ' 
					                    . $arregloretenciones->[0]{'NO_IMPONIB'} . '<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('Monto PORCE_RET: ' 
					                    . $arregloretenciones->[0]{'PORCE_RET'} . '<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('Monto MINIMO: ' 
					                    . $arregloretenciones->[0]{'MINIMO'} . '<br>');
			
			my  $impRetenAcum = 0;
			my  $impPagoAcum  = 0;
			my 	$retAcumRec   = ""; 
			if ($tipo eq 'G') {
				($retAcumRec) = $op->getRetencionAcumulada(  $tipo
															  , $codigo_ret	
				                                              , $op->getProperty('COD_PROVEE')
															  , $pay_date);
				if ( $retAcumRec->{'IMP_PAGO'}) {
					$impPagoAcum  = $retAcumRec->{'IMP_PAGO'};
				}
				if ( $retAcumRec->{'IMP_RETEN'}) {
					$impRetenAcum  = $retAcumRec->{'IMP_RETEN'};
				}

				$Std::Config::debugging_digikol->ShowOnDebug('Cantidad de retenciones: ' . $cantretenciones . '<br>');
		        # Ganancias
				if ( $cantretenciones > 1 )
				{
					#retenciones con distintos porcentajes según rango. Ver después.
				}else{
					$Std::Config::debugging_digikol->ShowOnDebug('/*****CALCULO RET GANANCIA*******/<br>');
					$Std::Config::debugging_digikol->ShowOnDebug('impPagoAcum: ' . $impPagoAcum . '<br>');
					$Std::Config::debugging_digikol->ShowOnDebug('total_imponible: ' . $total_imponible . '<br>');
				    # sumo el monto pagado anterior
                    $total_imponible = $total_imponible + $impPagoAcum; 

					
					$Std::Config::debugging_digikol->ShowOnDebug('Minimo no imponible: ' . $arregloretenciones->[0]{'NO_IMPONIB'} . '<br>');
				    if ( $total_imponible > $arregloretenciones->[0]{'NO_IMPONIB'})
					{
						$Std::Config::debugging_digikol->ShowOnDebug('Nuevo total_imponible: ' . $total_imponible . '<br>');
						# Resto el monto no imponible
						$diferencia = $total_imponible - $arregloretenciones->[0]{'NO_IMPONIB'};

						$Std::Config::debugging_digikol->ShowOnDebug('Importe diferencia en el que se aplica % ' . $diferencia . '<br>');

						# Resto el monto no imponible
						$imp_porc = $diferencia * $arregloretenciones->[0]{'PORCE_RET'} / 100;

						$Std::Config::debugging_digikol->ShowOnDebug('IMP PORC: ' . $imp_porc . '<br>');	
						
						$imp_porc = $imp_porc -  $impRetenAcum; ; 
						if ( $imp_porc > $arregloretenciones->[0]{'MINIMO'} ) {
								# Finalmente retengo.
								$retencion = $imp_porc ;
								$Std::Config::debugging_digikol->ShowOnDebug('RETENCION: ' . $retencion . '<br>');
						}
						else{
							$retencion = 0;
						}	
					}else{
						$retencion = 0;
					}
					
				}		
			} elsif ( $tipo eq 'B') {
					# Ingresos Brutos
					$Std::Config::debugging_digikol->ShowOnDebug('IMP PORC INGRESOS BRUTOS: ' . $imp_porc . '<br>');	
					if ( $total_imponible_ib >= $arregloretenciones->[0]{'MINIMO'} ) {
							$imp_porc = $total_imponible_ib * $arregloretenciones->[0]{'PORCE_RET'} / 100;
							# Finalmente retengo.
							$retencion = $imp_porc ;
							$Std::Config::debugging_digikol->ShowOnDebug('RETENCION: ' . $retencion . '<br>');
						
					} else {
							$retencion        = 0;
					}	
					
			} elsif ( $tipo eq 'O') 
			{
					# AGIP
					$Std::Config::debugging_digikol->ShowOnDebug('IMP PORC AGIP: ' . $imp_porc . '<br>');	
					if ( $total_imponible_ib > $arregloretenciones->[0]{'NO_IMPONIB'} ) {
							$imp_porc = ($total_imponible_ib - $arregloretenciones->[0]{'NO_IMPONIB'}) * $arregloretenciones->[0]{'PORCE_RET'} / 100;
							# Finalmente retengo.
							$retencion = $imp_porc ;
							$Std::Config::debugging_digikol->ShowOnDebug('RETENCION: ' . $retencion . '<br>');
						
					} else {
							$retencion        = 0;
					}	
					
			}
			$Std::Config::debugging_digikol->ShowOnDebug('IMP RETENCION ANTES: ' . $retencion . '<br>');	
			$retencion = sprintf("%.2f", $retencion) ; 
			$Std::Config::debugging_digikol->ShowOnDebug('IMP RETENCION DESPUES: ' . $retencion . '<br>');	
			
			#==== Campo hidden retencion Moneda OP
			if ( $forminput->getfield('moneda') ne '1' ) { # dolares
			   $retencion_mon_op = sprintf("%.2f", $retencion / $forminput->getfield('cotizacion')); 
			} else { 
			   $retencion_mon_op = $retencion; 
			}
			$Std::Config::debugging_digikol->ShowOnDebug('IMP PORC MON OP: ' . $retencion_mon_op . '<br>');	
			
			$cant_retenciones ++;

			#==== Campo hidden tipo de retencion.,
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','h_tipo_reten' . $cant_retenciones);
			$tag->setproperty('value', $tipo);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html .=  "      " . $tag->gethtml() . "\n" ;	

			#==== Campo hidden cod de retencion
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','h_cod_reten' . $cant_retenciones);
			$tag->setproperty('value', $codigo_ret);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html .=  "      " . $tag->gethtml() . "\n" ;										 

			#==== Campo hidden CUE_FONDOS
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','h_cue_fondos' . $cant_retenciones);
			$tag->setproperty('value', $arregloretenciones->[0]{'CUE_FONDOS'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html .= "      " . $tag->gethtml() . "\n" ;	

			#==== Campo hidden retencion
# SE PERMITE MODIFICAR EL MONTO DE RETENCION
#			my $tag = Std::HTMLObject->new();	
#			$tag->setproperty('tipo','hidden');
#			$tag->setproperty('name','h_retencion' . $cant_retenciones);
#			my $atributos=undef;
#			$tag->setproperty('value', $retencion);
#			$tag->setproperty('atributos',$atributos);
#			$listado_html .= "   " . $tag->gethtml() . "\n";		


			#==== Campo hidden retencion en moneda OP
#			my $tag = Std::HTMLObject->new();	
#			$tag->setproperty('tipo','hidden');
#			$tag->setproperty('name','h_retencion_mon_op' . $cant_retenciones);
#			$tag->setproperty('value', $retencion_mon_op);
#			my $atributos=undef;
#			$tag->setproperty('atributos',$atributos);
#			$listado_html .= "   " . $tag->gethtml() . "\n" ;		
# FIN SE PERMITE MODIFICAR EL MONTO DE RETENCION
							 							 
			#==== Detalle de la columna retenciones
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','descripcio_' . $cant_retenciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content', $arregloretenciones->[0]{'DESCRIPCIO'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.= "      " . $tag->gethtml() . "\n";
			
			#==== Detalle de la columna retenciones moneda OP
			my $content="";
			my $numero = Std::Numero->new($retencion_mon_op);
			$content=$numero->FormatoNumero('NUMERO', 2);

			my $ftag = Std::HTMLObject->new();	
			$ftag->setproperty('tipo','text');
			$ftag->setproperty('name','retencion_mon_op_' . $cant_retenciones);
			$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$ftag->setproperty('value', $content);
			my $atributos=undef;
		    $atributos->{'readonly'}='readonly';
			$ftag->setproperty('atributos',$atributos);

			#==== Celda de la  columna retenciones moneda OP
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_retencion_mon_op_' . $cant_retenciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content', $ftag->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);			
			$listado_html.= "      " . $tag->gethtml() . "\n";

			#==== Detalle de la columna retenciones PESOS
			my $content="";
			my $numero = Std::Numero->new($retencion);
			$content=$numero->FormatoNumero('NUMERO', 2);
			
			my $ftag = Std::HTMLObject->new();	
			$ftag->setproperty('tipo','text');
			$ftag->setproperty('name','retencion_' . $cant_retenciones);
			$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$ftag->setproperty('value', $content);
			my $atributos=undef;
		    $atributos->{'onChange'}="calculateImporteRetencion();";
			$atributos->{'readonly'}='readonly';
			$ftag->setproperty('atributos',$atributos);
			
			#==== Celda de la  columna retenciones en pesos
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_retencion_' . $cant_retenciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content', $ftag->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);		
			$listado_html.= "      " . $tag->gethtml() . "\n";
					
			$total_retenciones 			= $total_retenciones        + $retencion;
			$total_retenciones_mon_op	= $total_retenciones_mon_op + $retencion_mon_op;
			
		} # if <> de vacio.
		$listado_html.= "   " . "</tr>" . "\n"; 
	} # iteración por tipos de retencion.
	### Me fijo si hay un desc. comercial y lo agrego como línea de retención.
	if ( $desc_comercial ) 
	{
		$listado_html.= "   " . "<tr>" . "\n" ; 
		my $dc_mon_op = 0.00;
		## Si hay descuento. Debe cargarse en DOLARES.
		my $dc 		= sprintf("%.2f", $desc_comercial) ; 
		my $dc_pesos= sprintf("%.2f", $desc_comercial *  $forminput->getfield('cotizacion')) ; 
		$Std::Config::debugging_digikol->ShowOnDebug('DESC. COMERCIAL: ' . $dc . '<br>');	
			
			#==== Campo hidden retencion Moneda OP
			if ( $forminput->getfield('moneda') ne '0' ) { # Pesos
			   $dc_mon_op = sprintf("%.2f", $dc * $forminput->getfield('cotizacion')); 
			} else { 
			   $dc_mon_op = $dc; 
			}
			$Std::Config::debugging_digikol->ShowOnDebug('DESC. COMERCIAL MON OP: ' . $dc_mon_op . '<br>');	
			
			$cant_retenciones ++;

			#==== Campo hidden tipo de retencion.,
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','h_tipo_reten' . $cant_retenciones);
			$tag->setproperty('value', $Pag::Config::tipo_reten_dc);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html .=  "      " . $tag->gethtml() . "\n" ;	

			#==== Campo hidden cod de retencion
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','h_cod_reten' . $cant_retenciones);
			$tag->setproperty('value', $Pag::Config::cod_reten_dc);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html .=  "      " . $tag->gethtml() . "\n" ;										 

			#==== Campo hidden CUE_FONDOS
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','h_cue_fondos' . $cant_retenciones);
			$tag->setproperty('value', $Pag::Config::cuenta_dc);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html .= "      " . $tag->gethtml() . "\n" ;	

							 							 
			#==== Detalle de la columna retenciones
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','descripcio_' . $cant_retenciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content', 'DC');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.= "      " . $tag->gethtml() . "\n";
			
			#==== Detalle de la columna retenciones moneda OP
			my $content="";
			my $numero = Std::Numero->new($dc_mon_op);
			$content=$numero->FormatoNumero('NUMERO', 2);

			my $ftag = Std::HTMLObject->new();	
			$ftag->setproperty('tipo','text');
			$ftag->setproperty('name','retencion_mon_op_' . $cant_retenciones);
			$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$ftag->setproperty('value', $content);
			my $atributos=undef;
		    $atributos->{'readonly'}='readonly';
			$ftag->setproperty('atributos',$atributos);

			#==== Celda de la  columna retenciones moneda OP
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_retencion_mon_op_' . $cant_retenciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content', $ftag->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);			
			$listado_html.= "      " . $tag->gethtml() . "\n";

			#==== Detalle de la columna retenciones PESOS
			my $content="";
			my $numero = Std::Numero->new($dc_pesos);
			$content=$numero->FormatoNumero('NUMERO', 2);
			
			my $ftag = Std::HTMLObject->new();	
			$ftag->setproperty('tipo','text');
			$ftag->setproperty('name','retencion_' . $cant_retenciones);
			$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$ftag->setproperty('value', $content);
			my $atributos=undef;
		    $atributos->{'onChange'}="calculateImporteRetencion();";
			$atributos->{'readonly'}='readonly';
			$ftag->setproperty('atributos',$atributos);
			
			#==== Celda de la  columna retenciones en pesos
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_retencion_' . $cant_retenciones);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content', $ftag->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);		
			$listado_html.= "      " . $tag->gethtml() . "\n";
					
			$total_retenciones 			= $total_retenciones        + $dc_pesos;
			$total_retenciones_mon_op	= $total_retenciones_mon_op + $dc_mon_op;
			
			$listado_html.= "   " . "</tr>" . "\n"; 
		
		
	} 	
	$listado_html.= "   " . "<tr>" . "\n" ; 
	#==== Detalle de la columna retenciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_total' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content', 'TOTAL RETENCIONES');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml();
	
	#==== Campo hidden cantidad de retenciones del pago.
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_cant_retenciones');
	$tag->setproperty('value', $cant_retenciones);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html .= "      " . $tag->gethtml() . "\n" ;	

    # ===================================================================
	# DETALLE TOTAL columna retenciones moneda OP
    # ===================================================================
	my $content="";
	my $numero = Std::Numero->new($total_retenciones_mon_op);
	$content=$numero->FormatoNumero('NUMERO', 2);

	my $ftag = Std::HTMLObject->new();	
	$ftag->setproperty('tipo','text');
	$ftag->setproperty('name','retencion_total_mon_op' );
	$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$ftag->setproperty('value', $content);
	my $atributos=undef;
	$atributos->{'width'} = '120';
	$atributos->{'readonly'} = 'readonly';
	$ftag->setproperty('atributos',$atributos);

	#==== Celda de la columna retenciones moneda op
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','celda_retencion_total_mon_op' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $ftag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);			
	$listado_html.= "      " . $tag->gethtml() . "\n" ;

    # ===================================================================
	# DETALLE TOTAL columna retenciones PESOS
    # ===================================================================
	my $content="";
	my $numero = Std::Numero->new($total_retenciones);
	$content=$numero->FormatoNumero('NUMERO', 2);

	my $ftag = Std::HTMLObject->new();	
	$ftag->setproperty('tipo','text');
	$ftag->setproperty('name','retencion_total_pesos' );
	$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$ftag->setproperty('value', $content);
	my $atributos=undef;
	$atributos->{'width'}    = '120';
	$atributos->{'readonly'} = 'readonly';
	$ftag->setproperty('atributos',$atributos);

	#==== Celda de la columna retenciones moneda op
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','celda_retencion_total_pesos' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $ftag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);			
	$listado_html.= "      " . $tag->gethtml() . "\n" ;
	
	$listado_html.= "   " . "</tr>" . "\n" ;
	
	$listado_html .= "</table>\n";
	
	my $v_txtJavaScript =""; 
	$v_txtJavaScript = &ArmoScriptImporteRetencion ( $cant_retenciones ); 

	
	return ($v_txtJavaScript . $listado_html, $total_retenciones, $total_retenciones_mon_op);
}

sub validoDatosFondosOP () {

	my $id_sucursal		= shift;
	
	
	my $txt_errores   = ""; 
	my $nro_cheque    = ""; 
	my $cod_cuenta    = ""; 
	my $banco_cta_mon = ""; 
	my $chequera      = ""; 
	my $proxnro       = ""; 
	my $importech     = ""; 
	my $fechaCheq     = ""; 
	my $txtconsulta   = "";
	my $queryrec      = Std::Query->new( $conexionbd->conexion() );
	my $sucursal_aux = Ope::Sucursal->new( $conexionbd->conexion(), $id_sucursal);

	
    for ( my $i=0; $i < 5; $i++)
	{
		$nro_cheque =  ""; 
		$cod_cuenta =  ""; 
		$chequera   =  ""; 
		
		($cod_cuenta,$banco_cta_mon) = split('_', $forminput->getfield('banco_' . $i) );	
		($chequera, $proxnro, $importech, $fechaCheq) = split('_', $forminput->getfield('chequera_' . $i)); 
		$nro_cheque    = $forminput->getfield('nro_cheque_'. $i);

		if ( $nro_cheque ne ""  and ($cod_cuenta eq "" 
	                             or $chequera   eq "" 
								 or $cod_cuenta eq "0" 
								 or $chequera   eq "0") ) {
			$txt_errores  = 'El Numero de Cuenta o La chequera no puede estar vacios '
							. ' si se selecciono un numero de cheque. '
							. 'Vuelva a seleccionar los datos.<br>';
		}
		my $cuenta_rec   = "";
		
		if ( $cod_cuenta ne "" and $cod_cuenta ne "0") {
			$txtconsulta =" SELECT  itc.tipo tipo_cuenta,   itc.descripcio desc_cuenta" ;
			$txtconsulta.="       , itc.id_banco, ibt.desc_banco" ;
			$txtconsulta.="       , itc.moneda_ex  moneda" ;
			$txtconsulta.=" FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablates_cuentas . " itc ";
			$txtconsulta.="   LEFT JOIN " . 
									$sucursal_aux->getProperty('dblink') . $Tango::Config::tablates_bancos . 
									"  ibt on itc.ID_BANCO = ibt.ID_BANCO";
			$txtconsulta.=" WHERE itc.COD_CTA = '" . $cod_cuenta . "' ";
			
			$Std::Config::debugging_digikol->ShowOnDebug('getTipoCuenta : ' . $txtconsulta . " --- "  . '<br>');
			$cuenta_rec       = $queryrec->queryrecord($txtconsulta);
		}
		
		if ($cuenta_rec ne "" and $cuenta_rec->{'tipo_cuenta'} eq 'B' ) 
		{
			# ----------------------------------------------------------------
			# Solo valido el la chequera si los datos son validos
			# ----------------------------------------------------------------
			if ($nro_cheque ne ""  and $chequera ne "" and $chequera ne "0" ) 
			{


				$Std::Config::debugging_digikol->ShowOnDebug('Sigo....validoDatosFondosOP <br>' 
							. '    ---> Cuenta: '     . $cod_cuenta . '<br>'
							. '    ---> Chequera: '   . $chequera   . '<br>'
							. '    ---> Nro Cheque: ' . $nro_cheque . '<br>'
							);
		  
				#=======================================
				# Valido Numero de Cheque Disponible
				#=======================================

				# SBA13
				$txtconsulta   = " SELECT  PROXIMO_NR "; 
				$txtconsulta  .= " FROM    " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablates_chequeras . "  "; 
				$txtconsulta  .= " WHERE COD_CUENTA = '" . $cod_cuenta . "' ";
				$txtconsulta  .= " AND   N_CHEQUERA = '" . $chequera   . "' ";

				my $tes_rec  = $queryrec->queryrecord($txtconsulta);

				$Std::Config::debugging_digikol->ShowOnDebug('Sigo....Valido datos <br>' 
							. '    ---> PROXIMO_NR: ' . $tes_rec->{'PROXIMO_NR'} 
							);
							
				if ( $tes_rec->{'PROXIMO_NR'}  !=  $nro_cheque) {
				  $txt_errores .= 'El numero '
							. $nro_cheque
							. ' no es el último numero utilizado para la chequera'
							. ' Refresque la página y seleccione la cuenta nuevamente.';
				}
			  
				#=======================================
				# Valido que el nro. no esté siendo usado por TANGO ( SBA90)
				#=======================================
				$txtconsulta   = " SELECT  1 as existe "; 
				$txtconsulta  .= " FROM     " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablates_loqueos  . " "; 
				$txtconsulta  .= " WHERE R15_N_CHEQ = '" . $nro_cheque . "' ";
				$txtconsulta  .= " AND   R15_N_CHRA = '" . $chequera   . "' ";
			  
				$Std::Config::debugging_digikol->ShowOnDebug('Sigo..ValidoDatosCheque. Loqueo : ' . $txtconsulta . ' <br>');
				my $lock_rec  = $queryrec->queryrecord($txtconsulta);

				$Std::Config::debugging_digikol->ShowOnDebug('Sigo....Valido datos <br>' 
							. '    ---> Está loqueado: ' . $lock_rec->{'existe'} );
							
				if ( $lock_rec->{'existe'} ) {
					 $txt_errores .= 'El cheque ' . $chequera . '-' . $nro_cheque . ' está siendo usado. <br>';
					 $txt_errores .= 'Espere y vuelva a seleccionar los datos.<br>';
				}
			}
		} elsif ($cuenta_rec ne "" and $cuenta_rec->{'tipo_cuenta'} eq 'O' ) 
		{
			if ($nro_cheque ne ""  and  ($chequera ne "" or $chequera ne "0")) 
			{
				$txt_errores .= 'La cuenta seleccionada no admite datos de chequera ni de numero de cheque.<br>';
			}		
		}

	}
	return ( $txt_errores); 
}

sub validoImporteOP () { 
		
	my $x_registro = -1;
    	
    my $comps_paraop    = "";
    my $txt_errores     = "";
	
	#my $importe_op    	= 0.00;
	my $importe_mon_cta = 0.00;
	my $moneda_cta 		= "";
	# ================================================================
	# SUMO importe de los medios de pago
	# ================================================================
    for ( my $i=0; $i < 5; $i++)
	{
	
		#$Std::Config::debugging_digikol->ShowOnDebug(' Importe cheque : ' . $forminput->getfield('importe_cheque_'. $i) 
		#											    					. '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug(' importe_cheque_mon_cta : ' . 
													$forminput->getfield('importe_cheque_mon_cta_'. $i) 
													    					. '<br>');
		#$importe_op    = $importe_op    + $forminput->getfield('importe_cheque_'. $i);
#			$importe_pesos = $importe_pesos + $forminput->getfield('importe_cheque_pesos_'. $i);		
		$importe_mon_cta = $importe_mon_cta + $forminput->getfield('importe_cheque_mon_cta_'. $i);
		my ($banco_cta,$banco_cta_mon) = split('_', $forminput->getfield('banco_' . $i) );
		
		if ( $moneda_cta eq "" ) {
			$moneda_cta = $banco_cta_mon;
		}
		$Std::Config::debugging_digikol->ShowOnDebug(' banco_cta_mon : ' . $banco_cta_mon 
													   .' moneda_cta : ' . $moneda_cta 
														. '<br>');

		if ($banco_cta_mon && $moneda_cta ne $banco_cta_mon) {
				$txt_errores .="<br> Las cuentas seleccionadas son de distinta moneda  <br>";
				$Std::Config::debugging_digikol->ShowOnDebug(' banco_cta_mon : ERROR <br>');
		}
		
	}	

    #my $nro_importe_op = Std::Numero->new($importe_op);
	#my $importe_op_fmt = $nro_importe_op->FormatoNumero('DECIMAL', 2);
    my $nro_importe_mon_cta = Std::Numero->new($importe_mon_cta);
	my $importe_mon_cta_fmt = $nro_importe_mon_cta->FormatoNumero('DECIMAL', 2);

	
	$Std::Config::debugging_digikol->ShowOnDebug(' Moneda_cta : ' . $moneda_cta . '<br>');
	#$Std::Config::debugging_digikol->ShowOnDebug(' Importe calculado : ' . $importe_op . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' Importe Pesos calculado : ' . $importe_mon_cta . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' Importe a pagar H: ' . $forminput->getfield('h_total_a_pagar') . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' Importe a pagar Pesos H: ' . $forminput->getfield('h_total_a_pagar_pesos') . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' Importe a pagar : ' . $forminput->getfield('total_a_pagar_op') . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug(' Importe a pagar Pesos: ' . $forminput->getfield('total_a_pagar_pesos') . '<br>');
	
# SOLO UTILIZO EL Importe en moneda de la cuenta
#	if (  $forminput->getfield('total_a_pagar_op') ne $importe_op_fmt)
#	{
#			$txt_errores .="<br> El importe de las cuentas " . $importe_op_fmt 
#			             . " no es igual al total a pagar "  .  $forminput->getfield('total_a_pagar_op') . " <br>";
#	}

	# ==============================================================================
	# En principio se deja que pase esta diferencia, ya que se resuelve con el cbte de dif. cambio
	# ==============================================================================
#MMQT 27-AGO-2013

	if ( $moneda_cta eq "1" ) { # USD
		if (   $forminput->getfield('total_a_pagar_op') - $importe_mon_cta_fmt ne 0)
		{
				$txt_errores .="<br> El importe de las cuentas en Dolares " . $importe_mon_cta_fmt 
							 . " no es igual al total a pagar "  .  $forminput->getfield('total_a_pagar_op') . " <br>";
		}
	} else {
		if (   $forminput->getfield('total_a_pagar_pesos') - $importe_mon_cta_fmt ne 0)
		{
				$txt_errores .="<br> El importe de las cuentas en Pesos " . $importe_mon_cta_fmt 
							 . " no es igual al total a pagar "  .  $forminput->getfield('total_a_pagar_pesos') . " <br>";
		}
	}
	# ==============================================================================
	# Valido que la diferencia entre el total de cbtes en pesos y el total de USD pro Cotizacion
	# ==============================================================================
    my $dm_importe = Std::Numero->new($forminput->getfield('dm_total_a_pagar_pesos'));
	my $dm_importe_fmt = $dm_importe->FormatoNumero('DECIMAL', 2);

	###if (  $dm_importe_fmt < -0.0 || $dm_importe_fmt > 0.07  )
	if (  $dm_importe_fmt < -0.50 || $dm_importe_fmt > 0.50  )
	{
			$txt_errores .="<br> El importe de las diferencias menores  " . $dm_importe_fmt
			             . "  supera en valor absoluto 0.50 " . " <br>";
	}

			
	if (  $forminput->getfield('total_a_pagar_op') < 0.0)
	{
			$txt_errores .="<br> El importe total de la OP no puede ser menor a cero <br>";
	}

	#return ( $txt_errores, $importe_op_fmt);
	return ( $txt_errores);

}

sub validoRetencionesOP () 
{ 
		
    my $txt_errores     = "";
	
	# ================================================================
	# Valido se ingreso el banco
	# ================================================================
    for ( my $i=0; $i < 3 && ! $txt_errores ; $i++) 
	{
		my ($tipo_reten,$cod_reten) = split( '_', $forminput->getfield('tipo_reten_'. $i));
		
		# si no es un registro vacio
		# if ($tipo_reten eq 'B' || $tipo_reten eq 'G' || $tipo_reten eq 'I' || $tipo_reten eq 'O' ) { 
		if ($tipo_reten ne ' ') 
		{ 
			$Std::Config::debugging_digikol->ShowOnDebug('tipo_reten : (' . $tipo_reten . ")<br>");
			# recorro nuevamente las retenciones seleccionadas 
			# e valido que no haya otra igual 
			for ( my $j=0; $j < 3; $j++) {
				my ($tipo_reten2,$cod_reten2) = split( '_', $forminput->getfield('tipo_reten_'. $j));
				$Std::Config::debugging_digikol->ShowOnDebug('-      tipo_reten2 : (' . $tipo_reten2 . ")<br>");
				# solo valido para aquellos registros que son diferentes al que esto recorriendo en el primer for.
				if ($i ne $j) {
					if ( $tipo_reten2 ne ' ' &&
						 $tipo_reten eq $tipo_reten2 ) {
						$txt_errores .= "<br>No se pueden repetir los tipos de retenciones.<br>";
					}
				}
			}
		}
	}

	return  $txt_errores;
}


sub validoRetencionesAgip () 
{ 
		
    my $txt_errores     = "";
	my $b;
	my $g;
	my $o;
	# ================================================================
	# Valido se ingreso el banco
	# ================================================================
    for ( my $i=0; $i < 3 && ! $txt_errores ; $i++) 
	{
		
		
		my ($tipo_reten,$cod_reten) = split( '_', $forminput->getfield('tipo_reten_'. $i));
		
		if ($tipo_reten eq 'B'){
			$b = 1;
		}
		
		if ($tipo_reten eq 'G'){
			$g = 1;
		}
		
		if ($tipo_reten eq 'O'){
			$o = 1;
		}
		
		

	}
	
	if ($b and $o){
		$txt_errores .= "<br>No puede haber seleccionadas retenciones de ingresos brutos de provincia y de AGIP a la vez.<br>";

	}

	return  $txt_errores;
}



sub validoDatosOP () { 
		
	my $id_sucursal	= shift;
	
	my $x_registro = -1;
    	
    my $txt_errores     = "";
    my $hay_cuenta       = "N";
	my $cod_cuenta		= "";
	my $banco_cta_mon	= "";
	my $txtconsulta		= "";
	
	my $queryrec      = Std::Query->new( $conexionbd->conexion() );
	
	my $sucursal_aux	= Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal);
	
	$Std::Config::debugging_digikol->ShowOnDebug('En validoDatosOP ' );
	# ================================================================
	# Valido se ingreso el banco
	# ================================================================
    for ( my $i=0; $i < 5; $i++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('chequera_ : ' . $forminput->getfield('chequera_'. $i));
		$Std::Config::debugging_digikol->ShowOnDebug('chequera_sinjs : ' . $forminput->getfield('chequera_'));
		$Std::Config::debugging_digikol->ShowOnDebug('banco_ : '    . $forminput->getfield('banco_'. $i));
		if ( $forminput->getfield('banco_'. $i) ne '0' ) 
		{
		  
			$hay_cuenta = "Y";
			($cod_cuenta,$banco_cta_mon) = split('_', $forminput->getfield('banco_' . $i) );
		  
			$txtconsulta =" SELECT  itc.tipo tipo_cuenta,   itc.descripcio desc_cuenta" ;
			$txtconsulta.="       , itc.id_banco, ibt.desc_banco" ;
			$txtconsulta.="       , itc.moneda_ex  moneda" ;
			$txtconsulta.=" FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablates_cuentas  . " itc ";
			$txtconsulta.="   LEFT JOIN " . $sucursal_aux->getProperty('dblink') 
							. $Tango::Config::tablates_bancos  . " ibt on itc.ID_BANCO = ibt.ID_BANCO";
			$txtconsulta.=" WHERE itc.COD_CTA = '" . $cod_cuenta . "' ";
  
			$Std::Config::debugging_digikol->ShowOnDebug('getTipoCuenta : ' . $txtconsulta . " --- "  . '<br>');
			my $cuenta_rec       = $queryrec->queryrecord($txtconsulta);
  
			if ($cuenta_rec->{'tipo_cuenta'} eq 'B' ) 
			{
			    # Cuando se hace un volver desde la pagina con error
				# queda sin subindice el campo chequerea
				if( $forminput->getfield('chequera_'. $i) eq '0' or !$forminput->getfield('chequera_'. $i))
				{
					$Std::Config::debugging_digikol->ShowOnDebug('VALIDO DATOS - No hay chequera seleccionada. <br>');
					$txt_errores .= "<br>Debe ingresar la chequera para los bancos seleccionados <br>";
				}
			}
		} # fin del if x cuenta vacía

		if ( $forminput->getfield('importe_cheque_mon_cta_'. $i) && $forminput->getfield('banco_'. $i) eq '0' ) {
			$txt_errores .= "<br>Debe ingresar el banco en todas las lineas que ingreso importes <br>";
		}
	}
	if( $hay_cuenta eq 'N' ) {
		$txt_errores .="<br>Debe ingresar al menos una cuenta <br>";
	}

	return  $txt_errores;

}


sub validoCbtesOPImputados () { 

	my $id_sucursal	= shift;
		
	my $query   = Std::Query->new( $conexionbd->conexion() );
	my $queryst = "";

	my $r_cbtes		= ""; 
	my $cantcbtes	= ""; 
	my $sucursal_aux	= Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal);
	
   	my $cantcompsel = $forminput->getfield('hid_cant_comprobantes');

	# ================================================================
	# Valido se ingreso el banco
	# ================================================================
    for ( my $x_registro=1; $x_registro<= $cantcompsel && !$txt_errores; $x_registro++ ) {
		
		
        $queryst    = " SELECT distinct ESTADO_VTO AS ESTADO_VTO " ;
		$queryst   .= " FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacuoasfacturacpa;
        $queryst   .= " WHERE T_COMP     	= '" 	. $forminput->getfield('hid_t_comp3_' . $x_registro)   . "' "
					. " AND   N_COMP     	= '"   	. $forminput->getfield('hid_n_comp3_' . $x_registro)   . "' "
					. " AND   COD_PROVEE   	= '"   	. $forminput->getfield('hid_cod_provee')  . "' ";

		$query->querymultiple($queryst);
		$r_cbtes	= $query->getfilas();		   
		$cantcbtes	= $query->getcantfilas();

		for ( my $ridx; $ridx< $cantcbtes; $ridx++) {
			if ($r_cbtes->[$ridx]{'ESTADO_VTO'} eq 'PAG'){
				$txt_errores .="<br>El comprobantes: ". $forminput->getfield('hid_n_comp3_' . $x_registro) 
				              . " ya se encuentra cancelado.<br>";
			}
		}
		
	}
	
	return  $txt_errores;

}

sub ArmoCamposHiddenComprobantesElegidos()
{
	my $listado_html = shift;
	my $forminput	 = shift;
	my $i			 = shift;
	
	
	
		return $listado_html;

}



sub listoComprobantesElegidos()
{

	my $total_imponible 		= 0.00;
	my $total_imponible_ib 		= 0.00;
	my $total_imponible_pesos   = 0.00;
	my $total_imponible_ib_pesos= 0.00;
	my $total_general			= 0.00;
	my $total_general_pesos 	= 0.00;
	my $total_general_dolares 	= 0.00;
	my $moneda 			= "PESOS";
	my $listado_html = "\n";
	
	 $listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";
	
	$listado_html .= "   " . "<tr>\n";
	
	#==== Header de la Columna Tipo Comprobante
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_t_comp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Tipo');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml() . "\n";

	#==== Header de la Columna Numero
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_n_comp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nro.');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml() . "\n";
	
	#==== Header de la Columna Aplica
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cbte');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Aplica');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml() . "\n";

	#==== Header de la Columna Moneda
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_moneda');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Moneda');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml() . "\n";
	
	#==== Header de la Columna Importe Total en m/o
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_op');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe M/O');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml() . "\n";

	#==== Header de la Columna Importe Total en m/o
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_cbte_pesos');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe Pesificado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml() . "\n";
	
    $listado_html .= "   " . "</tr>\n";
		
	for ( my $i=1; $i<=$forminput->getfield('hid_cant_comp'); $i++)
	{
		my $content_pesos        = 0.00;
		my $content_pesos_mon_op = 0.00;
		my $content_dol          = 0.00;
		my $numero;
		my $signo = 1;
		my $local_imp			= 0.00; 
		my $imp_imp_pesos		= 0.00; 
	
		$listado_html .= "<tr>\n";
		#==== Detalle de la Columna Tipo
	    my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name', 'tipo_cbte' . $i);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content', $forminput->getfield('hid_t_comp2_' . $i));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= "   " . $tag->gethtml();
		
		#==== Detalle de la Columna Nro.
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_cbte'. $i);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$forminput->getfield('hid_n_comp2_' . $i));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= "   " . $tag->gethtml();
		
		#==== Detalle de la Columna Cbte Aplicado
		my $content = "";
		if ( !$forminput->getfield('cbte_aplicado_' . $i))
			{ $content = "&nbsp";}
		else
			{$content = $forminput->getfield('cbte_aplicado_' . $i);}
			
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','Aplica'. $i);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= "   " . $tag->gethtml();
		
		#==== Detalle de la Columna Moneda
		# 0 = DOLARES
		# 1 = PESOS
		# ===================================
		if ( $forminput->getfield('hid_moneda2_' . $i) eq '0' )
			{ $moneda = "DOLARES";}
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','moneda_cbte'. $i);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$moneda);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= "   "  . $tag->gethtml();
		
		## UNIDADES CBTE
		$numero = Std::Numero->new($forminput->getfield('hid_unidades2_' . $i));
		$content_dol = $numero->FormatoNumero('NUMERO', 2);
		## IMPORTE_TO CBTE
		$numero = Std::Numero->new($forminput->getfield('hid_total2_' . $i));
		$content_pesos = $numero->FormatoNumero('NUMERO', 2);

		#==== Detalle de la Columna Importe a pagar
		if ( $forminput->getfield('moneda') eq '1' ) # Pesos
		{
					$content 			  = $content_pesos;
					$content_pesos_mon_op = $content_pesos;
		}else { 
					$content = $content_dol;
					# $numero = Std::Numero->new(sprintf("%.2f", $forminput->getfield('hid_unidades2_' . $i) 
															 # * $forminput->getfield('cotizacion')));
					$numero = Std::Numero->new( $forminput->getfield('hid_unidades2_' . $i) 
															 * $forminput->getfield('cotizacion'));										 
					$content_pesos_mon_op = $numero->FormatoNumero('NUMERO', 2);
		}		
		### Columna unidades ....se ven pesos si la factura es en pesos.
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','unidades_cbte_op'. $i);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= "   " . $tag->gethtml();

		# ==============================================================
		# DETALLE de la Columna PESOS
		# ==============================================================
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','unidades_cbte'. $i);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $content_pesos_mon_op);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= "   "  . $tag->gethtml();
		
		#==== Campo hidden tipo de comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','hid_t_comp3_' . $i);
		$tag->setproperty('value', $forminput->getfield('hid_t_comp2_' . $i));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html .= "   " . $tag->gethtml() . "\n" ;

		#==== Campo hidden nro de comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','hid_n_comp3_' . $i);
		$tag->setproperty('value', $forminput->getfield('hid_n_comp2_' . $i));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden nro de comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','hid_cbte_aplicado_' . $i);
		$tag->setproperty('value', $forminput->getfield('cbte_aplicado_' . $i));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden importe
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_unidades3_' . $i);
    	$tag->setproperty('value', $forminput->getfield('hid_unidades2_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden importe total
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_total3_' . $i);
    	$tag->setproperty('value', $forminput->getfield('hid_total2_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden importe neto
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_importene3_' . $i);
    	$tag->setproperty('value', $forminput->getfield('hid_importene2_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden importe exento
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_importeex3_' . $i);
    	$tag->setproperty('value', $forminput->getfield('hid_importeex2_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden moneda
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_moneda3_' . $i);
    	$tag->setproperty('value', $forminput->getfield('hid_moneda2_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden cotización comprobante.
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_cotizacion3_' . $i);
    	$tag->setproperty('value', $forminput->getfield('hid_cotizacion2_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden fecha_emis
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_fecha_emis3_' . $i);
    	$tag->setproperty('value', $forminput->getfield('hid_fecha_emis2_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden cod_sector
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_cod_sector3_' . $i);
    	$tag->setproperty('value', $forminput->getfield('hid_cod_sector2_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden cod_sector
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_fecha_vto3_' . $i);
    	$tag->setproperty('value', $forminput->getfield('hid_fecha_vto2_' . $i));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		## debo verificar el signo del comprobante para poder calcular lo que total imponibe..
		if (  $forminput->getfield('hid_t_comp2_' . $i) eq 'N/C' or $forminput->getfield('hid_t_comp2_' . $i) eq 'NCI') 
			{ $signo = -1; }
		$total_imponible = $total_imponible + $signo * ( $forminput->getfield('hid_importene2_' . $i) 
															+  	$forminput->getfield('hid_importeex2_' . $i));
		
		if ( $forminput->getfield('hid_moneda2_' . $i)  eq '0'  ) 
		{ 
			# DOLARES
			$local_imp = ($signo * sprintf("%.2f", ( $forminput->getfield('hid_importene2_' . $i) 
									               +  $forminput->getfield('hid_importeex2_' . $i))
												   * $forminput->getfield('cotizacion')) ); 
			$total_imponible_pesos  = $total_imponible_pesos + $local_imp; 
			$imp_imp_pesos = ($signo * sprintf("%.2f", ( $forminput->getfield('importe_imponible_ib2_' . $i) )
						                            * $forminput->getfield('cotizacion') )
						  ); 
			$total_imponible_ib_pesos  =  $total_imponible_ib_pesos	+ $imp_imp_pesos; 
	    } else 
		{ 
			$local_imp = $signo 
					    * (    $forminput->getfield('hid_importene2_' . $i) 
						    +  $forminput->getfield('hid_importeex2_' . $i)); 

			$total_imponible_pesos  = $total_imponible_pesos + $local_imp; 

			$imp_imp_pesos = $signo * ( $forminput->getfield('importe_imponible_ib2_' . $i) ); 
			$total_imponible_ib_pesos  = $total_imponible_ib_pesos	+ $imp_imp_pesos; 
		}
	   
		if ( $forminput->getfield('moneda') eq 1 ) 
		{
		    $total_general_pesos 	= $total_general_pesos 	 + ($forminput->getfield('hid_total2_' . $i) * $signo);
			$total_general_dolares  = $total_general_dolares  + 
											( $signo * (sprintf("%.2f", $forminput->getfield('hid_total2_' . $i)/ 
																		$forminput->getfield('cotizacion'))));
		} else 
		{
			$total_general_pesos 	= $total_general_pesos 	 + ($signo * sprintf("%.2f", ($forminput->getfield('hid_unidades2_' . $i)
																                      * $forminput->getfield('cotizacion')
																					  )
																	 ));
			##$total_general_pesos 	= $total_general_pesos 	 + ($signo * ($forminput->getfield('hid_unidades2_' . $i)
			##													                    * $forminput->getfield('cotizacion')));														
			
			$total_general_dolares 	= $total_general_dolares + ($signo * $forminput->getfield('hid_unidades2_' . $i));																		
		}
												

		$listado_html .= "</tr>\n";
		
	} #### FIN FOR	 
	 $Std::Config::debugging_digikol->ShowOnDebug('TOTAL total_genera_pesos  -->' 	.  $total_general_pesos 		.  " <br>");
	 $Std::Config::debugging_digikol->ShowOnDebug('TOTAL Imponible PESOS -->' 		.  $total_imponible_pesos 		.  " <br>");
	 $Std::Config::debugging_digikol->ShowOnDebug('TOTAL Imponible IB -->' 			.  $total_imponible_ib_pesos 	.  " <br>");
	 $Std::Config::debugging_digikol->ShowOnDebug('TOTAL total_general_dolares -->'	.  $total_general_dolares 		.  " <br>");
	 
	 
	#==== Campo hidden cant_comprobantes
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','hidden');
    $tag->setproperty('name','hid_cant_comprobantes' );
    $tag->setproperty('value', $forminput->getfield('hid_cant_comp'));
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $listado_html .= "   " . $tag->gethtml() . "\n" ;

	#==== Campo hidden cant_comprobantes
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','hidden');
    $tag->setproperty('name','hid_total_imponible' );
    $tag->setproperty('value', $total_imponible);
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $listado_html .= "   " . $tag->gethtml() . "\n" ;
	
	#==== Campo hidden cant_comprobantes
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','hidden');
    $tag->setproperty('name','hid_total_imponible_pesos' );
    $tag->setproperty('value', $total_imponible_pesos);
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $listado_html .= "   " . $tag->gethtml() . "\n" ;
	
	#==== Campo hidden cant_comprobantes
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','hidden');
    $tag->setproperty('name','hid_total_imponible_pesos_ib' );
    $tag->setproperty('value', $total_imponible_ib_pesos);
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $listado_html .= "   " . $tag->gethtml() . "\n" ;
	
	# ===========================================================================
	# ZONA TOTAL COMPROBANTES
	# ===========================================================================
	$listado_html.="<tr>\n"; 

	#==== Detalle TOTAL COMPROBANTES
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_total' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content', 'TOTAL COMPROBANTES');

	my $atributos = undef;
    $atributos->{'colspan'} = '4';
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "   " . $tag->gethtml();
	
	# ============================================================
	# DETALLE de la columna TOTAL MONEDA OP
	# ============================================================	

	my $total_general_op = 0.00;
	if ( $forminput->getfield('moneda') eq '1' ) # 1 = PESOS
	{
			$total_general_op = $total_general_pesos;
	}else{
			$total_general_op = $total_general_dolares;
	}
	
	###$total_general_op = int($total_general_op*100)/100; 
	$Std::Config::debugging_digikol->ShowOnDebug('TOTAL GENERAL OP EN PESOS -->'	.  $total_general_op 	.  " <br>");
	my $numero = Std::Numero->new($total_general_op);
	my $content = "";
	$content=$numero->FormatoNumero('NUMERO', 2);

	my $ftag = Std::HTMLObject->new();	
	$ftag->setproperty('tipo','text');
	$ftag->setproperty('name','total_general_op' );
	$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$ftag->setproperty('value', $content);
	my $atributos=undef;
	$atributos->{'width'}    = '120';
	$atributos->{'readonly'} = 'readonly';
	$ftag->setproperty('atributos',$atributos);
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','celda_total_general_op' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $ftag->gethtml());
	my $atributos=undef;
	$atributos->{'width'} = '120';
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "   " . $tag->gethtml();

	#==== Campo hidden cant_comprobantes
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','hidden');
    $tag->setproperty('name','hid_total_general_dolares' );
    $tag->setproperty('value', $total_general_dolares);
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $listado_html .= "   " . $tag->gethtml() . "\n" ;
	
	# ============================================================
	# DETALLE de la columna TOTAL PESOS
	# ============================================================
	$total_general = $total_general_pesos;

	###$total_general = int($total_general*100)/100; 
	
	$Std::Config::debugging_digikol->ShowOnDebug('TOTAL GENERAL EN PESOS -->'	.  $total_general 	.  " <br>");
	my $content="";	
	my $numero = Std::Numero->new($total_general);
	$content=$numero->FormatoNumero('NUMERO', 2);

	my $ftag = Std::HTMLObject->new();	
	$ftag->setproperty('tipo','text');
	$ftag->setproperty('name','total_general_pesos' );
	$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$ftag->setproperty('value', $content);
	my $atributos=undef;
	$atributos->{'width'}    = '120';
	$atributos->{'readonly'} = 'readonly';
	$ftag->setproperty('atributos',$atributos);
		
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','celda_total_general_pesos' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $ftag->gethtml());
	my $atributos=undef;
	$atributos->{'width'} = '120';
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "   " . $tag->gethtml();

	
	$listado_html.="</tr>\n";
	
	$listado_html .= "</table>\n";
	
	$Std::Config::debugging_digikol->ShowOnDebug('TOTAL total_general_dolares en compr elegidos -->'	.  $total_general_dolares 		.  " <br>");
		
	return $listado_html, $total_imponible_ib_pesos, $total_imponible_pesos, $total_imponible, $total_general, $total_general_op, 
						$total_general_dolares;
} #listoComprobantesElegidos
							   
	
sub listoTotalAPagarCbtes() {
		my  $total_general      = shift; 
		my  $total_general_op 	= shift; 
		my  $diferencias      	= shift; 


	$Std::Config::debugging_digikol->ShowOnDebug('TOTAL_GENERAL  ' .  $total_general .  " <br>");
	$Std::Config::debugging_digikol->ShowOnDebug('TOTAL GENERAL OP ' .  $total_general_op .  " <br>");
	$Std::Config::debugging_digikol->ShowOnDebug('TOTAL DIFIERENCIAS' .  $diferencias .  " <br>");
	
	my $listado_html = "";
	
    $listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";
	
	# ================================================================================
	# DIFERENCIAS MENORES
	# ================================================================================
	if ( $diferencias > 0.00 || $diferencias < 0.00) 
	{
		$listado_html .= "   " . "<tr>\n";
		#==== Detalle de la columna retenciones

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','celda_dm_fin_total' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content', 'Diferencias Menores');
		my $atributos = undef;
		$atributos->{'colspan'} = '5';
		$tag->setproperty('atributos',$atributos);
		$listado_html.= "      " . $tag->gethtml(). "\n";
		
		# ======================================================================
		#==== Detalle de la columna MONEDA OP
		# ======================================================================

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','celda_dm_total_a_pagar_op' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', '&nbsp'). "\n";
		my $atributos=undef;
		$atributos->{'width'} = '110';
		$tag->setproperty('atributos',$atributos);
		$listado_html.= "      " . $tag->gethtml(). "\n";
		
		# ======================================================================
		#==== Detalle de la columna IMPORTE MONEDA PESOS
		# ======================================================================
		my $content="";
		my $numero = Std::Numero->new($diferencias);
		$content=$numero->FormatoNumero('NUMERO', 2);

		my $ftag = Std::HTMLObject->new();	
		$ftag->setproperty('tipo','text');
		$ftag->setproperty('name','dm_total_a_pagar_pesos' );
		$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$ftag->setproperty('value', $content);
		my $atributos=undef;
		$atributos->{'readonly'} = 'readonly';
		$ftag->setproperty('atributos',$atributos);

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','celda_dm_total_a_pagar_pesos' );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $ftag->gethtml()). "\n";
		my $atributos=undef;
		$atributos->{'width'} = '110';
		$tag->setproperty('atributos',$atributos);
		$listado_html.= "      " . $tag->gethtml(). "\n";

		$listado_html .= "   " . "</tr>" . "\n";
	}
	
	# ================================================================================
	# TOTAL A PAGAR
	# ================================================================================

	$listado_html .= "   " . "<tr>\n";
	#==== Detalle de la columna retenciones

	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_total' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
	$tag->setproperty('content', 'TOTAL A PAGAR');

	my $atributos = undef;
	$atributos->{'colspan'} = '5';
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml(). "\n";
	
	my $numero_op;
	my $content="";

	# ======================================================================
	#==== Detalle de la columna MONEDA OP
	# ======================================================================
	my $numero_op = Std::Numero->new($total_general_op);
	$content=$numero_op->FormatoNumero('NUMERO', 2);

	my $ftag = Std::HTMLObject->new();	
	$ftag->setproperty('tipo','text');
	$ftag->setproperty('name','total_a_pagar_op' );
	$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$ftag->setproperty('value', $content);
	my $atributos=undef;
	$atributos->{'readonly'} = 'readonly';
	$ftag->setproperty('atributos',$atributos);
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','celda_total_a_pagar_op' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $ftag->gethtml()). "\n";
	my $atributos=undef;
	$atributos->{'width'} = '110';
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml(). "\n";
	
	# ======================================================================
	#==== Detalle de la columna IMPORTE MONEDA PESOS
	# ======================================================================
	$content="";
	
	# if ( $diferencias < 0.00 )
		# { $diferencias = 0.00; }
	###my $num_total_general = Std::Numero->new($total_general + $diferencias);
	my $num_total_general = Std::Numero->new($total_general );
	$content=$num_total_general->FormatoNumero('NUMERO', 2);

	my $ftag = Std::HTMLObject->new();	
	$ftag->setproperty('tipo','text');
	$ftag->setproperty('name','total_a_pagar_pesos' );
	$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$ftag->setproperty('value', $content);
	my $atributos=undef;
	$atributos->{'readonly'} = 'readonly';
	$ftag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','celda_total_a_pagar_pesos' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $ftag->gethtml()). "\n";
	my $atributos=undef;
	$atributos->{'width'} = '110';
	$tag->setproperty('atributos',$atributos);
	$listado_html.= "      " . $tag->gethtml(). "\n";

	## hidden total a pagar
	my $nro_total="";
	if ($total_general_op){
		$nro_total= $numero_op->FormatoNumero('DECIMAL',2);
		$Std::Config::debugging_digikol->ShowOnDebug('TOTAL ' .  $nro_total .  " <br>");
	}
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_total_a_pagar' );
	$tag->setproperty('value', $nro_total);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html .=  "      " . $tag->gethtml() . "\n";
	
	$listado_html .= "   " . "</tr>" . "\n";

	my $nro_total="";
	if ($total_general){
		$nro_total= $num_total_general->FormatoNumero('DECIMAL',2);
		$Std::Config::debugging_digikol->ShowOnDebug('TOTAL ' .  $nro_total .  " <br>");
	}
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_total_a_pagar_pesos' );
	$tag->setproperty('value', $nro_total);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html .=  "      " . $tag->gethtml() . "\n";
	
	$listado_html .= "   " . "</tr>" . "\n";
	
	$listado_html .= "</table>\n";
	return $listado_html;
}

sub listoTotalAPagar() {
		my  $total_a_pagar_op 		= shift; 
		my  $total_a_pagar      	= shift; 


	###  total_a_pagar_op : Monto en $$ o dolares según la moneda de la OP
    ###	 total_a_pagar : Monto pesificado de la OP	
	my $listado_html = "";
	
    $listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";
	$listado_html .= "<tr>\n";

	# =========================================================
	# Detalle de la columna Titulo
	# =========================================================
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_total' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
	$tag->setproperty('content', 'TOTAL A PAGAR');
	my $atributos=undef;
	$atributos->{'colspan'} = '5';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	# =========================================================
	# Detalle de la columna Total EN DOL O PESOS SUMA COMPROBANTES
	# =========================================================
	my $numero_op = Std::Numero->new($total_a_pagar_op);
	my $content=$numero_op->FormatoNumero('NUMERO', 2);
		
	my $ftag = Std::HTMLObject->new();	
	$ftag->setproperty('tipo','text');
	$ftag->setproperty('name','total_a_pagar_op' );
	$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$ftag->setproperty('value', $content);
	my $atributos=undef;
	$atributos->{'readonly'} = 'readonly';
	$ftag->setproperty('atributos',$atributos);
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','celda_total_a_pagar_op' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $ftag->gethtml());
	my $atributos=undef;
	$atributos->{'width'} = '110';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml(). "\n";
		
	# =========================================================
	# Detalle de la columna Total $$ de la OP en cotización de la OP
	# =========================================================
	my $numero = Std::Numero->new($total_a_pagar);
	$content=$numero->FormatoNumero('NUMERO', 2);

	my $ftag = Std::HTMLObject->new();	
	$ftag->setproperty('tipo','text');
	$ftag->setproperty('name','total_a_pagar_pesos' );
	$ftag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$ftag->setproperty('value', $content);
	my $atributos=undef;
	$atributos->{'readonly'} = 'readonly';
	$ftag->setproperty('atributos',$atributos);
	
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','celda_total_a_pagar_pesos' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $ftag->gethtml()) ;
	my $atributos=undef;
	$atributos->{'width'} = '110';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml(). "\n";
		
	## hidden total a pagar
	my $nro_total="";
	if ($total_a_pagar_op)
	{
		$nro_total= $numero_op->FormatoNumero('DECIMAL',2);
		$Std::Config::debugging_digikol->ShowOnDebug('TOTAL ' .  $nro_total .  " <br>");
	}
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_total_a_pagar' );
	$tag->setproperty('value', $nro_total);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= " " . $tag->gethtml() . "\n";
	
	## hidden total a pagar
	if ($total_a_pagar)
	{
		$nro_total= $numero->FormatoNumero('DECIMAL',2);
		$Std::Config::debugging_digikol->ShowOnDebug('TOTAL ' .  $nro_total .  " <br>");
	}
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_total_a_pagar_pesos' );
	$tag->setproperty('value', $nro_total);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= " " . $tag->gethtml() . "\n";
	$listado_html.="</tr>". "\n";
	$listado_html .= "</table>\n";
	
	
	return $listado_html;
}
	
sub listoRetencionesDefault() {
		
	my  $cod_provee = shift; 
	my  $schema		= shift;
		
		
	my $listado_html = "";
	
    $listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";

    # REGISTRO TITULO
    $listado_html .= "<tr>\n";		
		#==== Header de la Columna Tipo Comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_tipo_reten');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		
		$tag->setproperty('content','Retenciones');

		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		

		
    $listado_html .= "</tr>\n";
	
	my $op = Tango::OP->new($conexionbd->conexion());
	my $arregloretenciones;
	my $cantretenciones = 0;
	$op->setProperty('COD_PROVEE', $cod_provee);
	$op->setProperty('sucursal_dblink', $schema);

	## debo recorrer las facturas y calcular esto por cada una.
	
	($arregloretenciones, $cantretenciones) = $op->getRetencionesProveedor();
	my $iret = 0; 
	for ($iret = 0; $iret < $cantretenciones; $iret++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('COD RETEN : ' . $arregloretenciones->[$iret]{'COD_RETEN'} . " --- " 
													. 'TIPO:' . $arregloretenciones->[$iret]{'TIPO_RETEN'} .'<br>');

		# REGISTRO DETALLE
		$listado_html .= "<tr>\n";
								   
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name', 'tipo_reten_'. $iret);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);

		#==== Campo de Tipo Retencion
		my $v_combo		= &ArmoComboTiposRetencion('tipo_reten_'. $iret
												, $arregloretenciones->[$iret]{'TIPO_RETEN'}
												 .'_' . $arregloretenciones->[$iret]{'COD_RETEN'}
												 , $schema);

		$tag->setproperty('content', $v_combo->gethtml('N','', 'value', 'asc'));
		#$tag->setproperty('content', " ");
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		

		$listado_html .= "</tr>\n";
	
	} # termina for de retenciones

	for (; $iret < 3; $iret++)
	{
		# REGISTRO DETALLE
		$listado_html .= "<tr>\n";
								   
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name', 'tipo_reten_'. $iret);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		#==== Campo de Tipo Retencion
		my $v_combo		= &ArmoComboTiposRetencion('tipo_reten_'. $iret, "", $schema);

		$tag->setproperty('content', $v_combo->gethtml('N','', 'value', 'asc'));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		

		$listado_html .= "</tr>\n";

	}
	


    $listado_html .= "</table>\n";
	
	return $listado_html;
}	


sub ArmoCargaImpositiva() {

	my $forminput	= shift;
	
	my $listado_html = "";
	my $op = Tango::OP->new($conexionbd->conexion());
	my $arregloretenciones;
	my $cantretenciones = 0;
	$op->setProperty('COD_PROVEE', $forminput->getfield('h_cod_provee'));
	## debo recorrer las facturas y calcular esto por cada una.
	my $importe_fact = $forminput->getfield('hid_importene2_0') + $forminput->getfield('hid_importeex2_0');
	my $diferencia = 0;
	my $imp_porc = 0;
	my $retencion = 0;
	
	($arregloretenciones, $cantretenciones) = $op->getRetencionesProveedor();
	
	
	for ( my $iret = 0; $iret < $cantretenciones; $iret++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug('COD RETEN : ' . $arregloretenciones->[$iret]{'COD_RETEN'} . " --- " 
													. 'TIPO:' . $arregloretenciones->[$iret]{'TIPO_RETEN'} .'<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('IMPORTE FACTURA : ' . $importe_fact . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('IMPORTE fIJO: ' . 	$arregloretenciones->[$iret]{'IMP_FIJO'} . '<br>');
		$Std::Config::debugging_digikol->ShowOnDebug('NO_IMPONIB : ' . $arregloretenciones->[$iret]{'NO_IMPONIB'} . " --- " 
													. 'PORCE_RET:' . $arregloretenciones->[$iret]{'PORCE_RET'} .'<br>');
		if ( 	$arregloretenciones->[$iret]{'TIPO_RETEN'} eq 'G' )
		{
				## Aplica Retenciones de Ganancias.
				if ( $arregloretenciones->[$iret]{'IMP_FIJO'} eq '.0000000' )
				{
					## El importe de retención es uno solo. 
					if ( $importe_fact > $arregloretenciones->[$iret]{'NO_IMPONIB'})
					{
						$diferencia = $importe_fact - $arregloretenciones->[$iret]{'NO_IMPONIB'};
						$imp_porc = $diferencia * $arregloretenciones->[$iret]{'PORCE_RET'} / 100;
						$Std::Config::debugging_digikol->ShowOnDebug('IMP PORC: ' . $imp_porc . '<br>');	
						
						if ( $imp_porc > $arregloretenciones->[$iret]{'MINIMO'} )
						{
								# Finalmente retengo.
								$retencion = $imp_porc - $arregloretenciones->[$iret]{'MINIMO'};
								$Std::Config::debugging_digikol->ShowOnDebug('RETENCION: ' . $retencion . '<br>');
								
						}else{
							$listado_html = "El importe a retener es inferior al mínimo.";
						}	
				    }else{
						$listado_html = "No se aplican retenciones a este proveedor";
					}
				} else {
					$listado_html = "Calculo por rango - No provisto todavía.";	
				}
		}else {
					$listado_html = "Retenciones de ingresos brutos. No provisto todavía.";	
		}	
	} # termina for de retenciones
	
	if ( $cantretenciones eq 0 ){
		$listado_html = "No se aplican retenciones a este proveedor";
	}
	
	return $listado_html;
}	

sub procesoSeleccion() {

	my $cod_provee	= shift;
	
	my $x_registro = -1;
    	
    my $comps_paraop    = "";
    my $tipo_cbte	    = "";
    my $nro_cbte	    = "";
    my $importe         = "";
    my $moneda          = "";
    my $fecha_emisio    = "";
    my $cotiz_cbte      = ""; 
    my $operacion       = "";
	my $estado			= "";
	
	my $listado_html	="";

    $listado_html .= "\n"; 
    $listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";
    $listado_html .= "   <tr>\n";
	
	#==== Header de la Columna Tipo Comprobante
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_t_comp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Tipo');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Numero
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_n_comp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nro.');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna  Comprobante Aplicado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_comp_aplicado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Aplica Cbte');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	if ( $id_sucursal_input eq "1")
	{
		#==== Header de la Columna  Aplica Ret IB 
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_aplica_ret_ib');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Importe Aplica IB');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}	

	#==== Header de la Columna Moneda
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_moneda');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Moneda');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Importe Total
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe M/O');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Importe Total Pesos
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe Pesificado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	
    $listado_html .= "   </tr>\n";
	
	my $signo 			= 1;
	my $total_pesos 	= 0;
	my $total_pesos_op 	= 0;
	my $total_dolares 	= 0;
	my $cant_comp 		= 0;
	my $moneda 			= "PESOS";
	my $cotizacion 		= sprintf("%.3f", $forminput->getfield('cotizacion')); 
    
    $comps_paraop =  $forminput->getfield('selectcomp');
	
    foreach $x_registro (split(',', $comps_paraop)) 
	{
        		
		$listado_html .= "   <tr>\n";
        		
	    $cant_comp ++;	
	    #==== Detalle de la Columna Tipo
	    my $vtipo_cbte = $forminput->getfield('hid_t_comp_' . $x_registro);
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name', 'tipo_cbte_' . $cant_comp);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content', $vtipo_cbte);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.="      " . $tag->gethtml();
		
		#==== Detalle de la Columna Nro.
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_cbte_' . $cant_comp);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$forminput->getfield('hid_n_comp_' . $x_registro));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.="      " . $tag->gethtml();

		#==== Detalle de la Columna Comprobante Aplicado.
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','cbte_aplicado_' . $cant_comp);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		
		my $comp_aplicado = ""; 
		if ($vtipo_cbte eq 'N/C' or $vtipo_cbte eq 'NCI' or $vtipo_cbte eq 'N/D') {
			my $v_combo_cbte_aplic  = &armoComboCbtesAplicar('cbte_aplicado_' . $cant_comp, $comps_paraop);
			$comp_aplicado	    = $v_combo_cbte_aplic->gethtml('N','', 'value', 'asc');

		} else {
			$comp_aplicado = "&nbsp"; 
		}
		$tag->setproperty('content',$comp_aplicado);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.="      " . $tag->gethtml();
		
		### Solo sirve esto para la sucursal de Argentina.
		if ( $id_sucursal_input eq "1")
		{
			my $numero = Std::Numero->new($forminput->getfield('hid_importene_' . $x_registro) 
										+ $forminput->getfield('hid_importeex_' . $x_registro));
			my $content	= $numero->FormatoNumero('NUMERO');
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','importe_imponible_ib2_' . $cant_comp); 
			$campoaux->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$campoaux->setproperty('value',$content);
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			# Armo la Celda para el importe imponible
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','celda_imp_imponible_ib2_' . $cant_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content', $campoaux->gethtml());	
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.="      " . $tag->gethtml();
		}
		#==== Detalle de la Columna Moneda
		# 0 = DOLARES
		# 1 = PESOS
		# ===================================
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','moneda_cbte');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$moneda);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.="      " . $tag->gethtml();
		
		my $numero;
		my $imp_pesos;
		if ( $forminput->getfield('hid_moneda_' . $x_registro) eq '0' )
		{
			$moneda    = "DOLARES";
			$numero    = Std::Numero->new($forminput->getfield('hid_unidades_' . $x_registro));
			$imp_pesos = Std::Numero->new($forminput->getfield('hid_unidades_' . $x_registro)
			                           * $cotizacion);
		}else{
			$numero    = Std::Numero->new($forminput->getfield('hid_total_' . $x_registro));
			$imp_pesos = Std::Numero->new($forminput->getfield('hid_total_' . $x_registro));
		}	
		
		#==== Detalle de la Columna Importe ( si son dolares muestra dolares, si son pesos muestra pesos. Confuso pero real!. 
		my $content = $numero->FormatoNumero('MONEDA');
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','unidades_cbte');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$atributos->{'width'} = '110';
		$tag->setproperty('atributos',$atributos);
		$listado_html.="      " . $tag->gethtml();

		#==== Detalle de la Columna Importe. EN PESOS, siempre!!!!. 
		my $content="";
		$content=$imp_pesos->FormatoNumero('MONEDA');
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','unidades_pesos');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$atributos->{'width'} = '110';
		$tag->setproperty('atributos',$atributos);
		$listado_html.="      " . $tag->gethtml();
	
		#
		# SIGNO CBTE
		# 
		if ( $vtipo_cbte eq 'N/C' or $vtipo_cbte eq 'NCI') 
			{$signo = -1;}
		else
			{$signo = 1;}
			
		### Esta suma de pesos es a la cotización del comprobante. 	
        $total_pesos 	= $total_pesos 		+ ( $forminput->getfield('hid_total_' . $x_registro) * $signo);
		
		$total_dolares 	= $total_dolares 	+ ( $forminput->getfield('hid_unidades_' . $x_registro) * $signo);

		###total_pesos_op es la suma en Pesos pero a la cotización de la op en el caso de que la moneda sea dólares. 
		### Esto será lo que será usado para saber los pesos (IMPORTE_TO) de la OP.
		if ( $forminput->getfield('hid_moneda_' . $x_registro) eq '0' ) 
		{ 
			# DOLARES
			$total_pesos_op = $total_pesos_op 	+ ( sprintf("%.2f",  $forminput->getfield('hid_unidades_' . $x_registro) 
															    * $signo
															    * $cotizacion) );
		} else { 
			$total_pesos_op = $total_pesos_op 	+ ( $forminput->getfield('hid_total_' . $x_registro) * $signo); 
		}
		
		
		#==== Campo hidden tipo de comprobante
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_t_comp2_' . $cant_comp);
    	$tag->setproperty('value', $vtipo_cbte);
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;

		#==== Campo hidden nro de comprobante
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_n_comp2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_n_comp_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden importe
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_unidades2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_unidades_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden importe total
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_total2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_total_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden importe neto
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_importene2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_importene_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden importe exento
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_importeex2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_importeex_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden moneda
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_moneda2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_moneda_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden cotiz. comprobante.
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_cotizacion2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_cotizacion_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden fecha_emis
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_fecha_emis2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_fecha_emis_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		#==== Campo hidden cod_sector
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_cod_sector2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_cod_sector_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;

		#==== Campo hidden fecha_vto
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','hidden');
    	$tag->setproperty('name','hid_fecha_vto2_' . $cant_comp);
    	$tag->setproperty('value', $forminput->getfield('hid_fecha_vto_' . $x_registro));
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    	$listado_html .= "      " . $tag->gethtml() . "\n" ;
		
		$listado_html .= "   </tr>\n";		
	}	 
	$listado_html.="   <tr>"; 
	#==== Detalle de la columna retenciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_total' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content', 'TOTAL COMPROBANTES');

	my $atributos = undef;
	if ( $id_sucursal_input eq "1")
	{
		$atributos->{'colspan'} = '5';
	} else {
		$atributos->{'colspan'} = '4';
		}
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Detalle de la columna retenciones
	my $content="";
	my $total          = 0.00;
	if ( $moneda eq 'PESOS')
	{
		$total = $total_pesos;
	}else{
		$total = $total_dolares;
	}	
	
	###$total = int($total*100)/100;
	my $numero = Std::Numero->new($total);
	$content=$numero->FormatoNumero('MONEDA');
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','total' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $content);
	my $atributos=undef;
	$atributos->{'width'} = '120';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	###$total_pesos_op = int($total_pesos_op*100)/100;
	my $numero = Std::Numero->new($total_pesos_op);
	$content=$numero->FormatoNumero('MONEDA');
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','total_pesos_op' );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('content', $content);
	my $atributos=undef;
	$atributos->{'width'} = '120';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	$listado_html.="   </tr>";
	
	$listado_html .= "</table>\n";

	#==== Campo hidden cantidad de comprobantes elegidos.
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','hidden');
    $tag->setproperty('name','hid_cant_comp' );
    $tag->setproperty('value', $cant_comp);
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $listado_html .= "   " . $tag->gethtml() . "\n" ;

	### total es el importe en pesos según comprbantes o importe en dolares según la moneda del pago. 
    ### total_pesos_op es el total del importe pesificado de todos los comprobantes que será el valor en PESOS de la OP. 
	return ($listado_html, $total, $total_pesos_op) ;
	 
}
 # A - Recorrer Cbtes <> a N/C  y llenar array con montos de facturas
    # B - Recorrecte Cbtes = a N/C y realizar las validaciones
		# 1 NC no puede tener el campo Cbte Aplicar vacio
		# 2 NC el monto no puede ser mayor que el Cbte Aplicar
		# 3 Restar el monto de la NC en el comprobante aplicado
		# 4 el monto remanente del comprobante aplicado no puede ser menor a cero 

    # Ej. 
    #        FAC_1 = $100
    #        FAC_3 = $405
    #        N/C_13 = $400   Aplica FAC_1
    #        N/C_19 = $240   Aplica FAC_3
    #        N/C_25 = $190   Aplica FAC_3

    #    Array    
    #        FAC_1 = $100
    #        FAC_3 = $405

    # Recorro  N/C 
    #  	$400 (N/C_13)  > $100 (FAC_1) 
	#                  Error El monto de FAC_1 (valor remanente$100)  esta siendo sobre aplicado por N/C_13 ($400)  
    #  	$240 (N/C_19)  < $405 (FAC_3)
    #                  disminuyo monto disponible FAC_3    =   $405 - $240 = $165	
    #  	$190 (N/C_125)  < $165 (FAC_3)
	#                  Error El monto de FAC_3 (valor remanente  $165)  esta siendo sobre aplicado por N/C_125 ($190)  

sub validoCargaInfo() {
   
	my $cant_comp    = "";
    my $txt_errores  = "";
	
	###$Std::Config::debugging_digikol->ShowOnDebug('Valor cant_comp: ' .  $forminput->getfield('hid_cant_comp') .  " <br>");
    $cant_comp =  $forminput->getfield('hid_cant_comp');
	
	# A - Recorrer Cbtes <> a N/C	
	my $t_comp = ""; 
	my $nro_comp = ""; 
	my $clave_comp = ""; 
	my $clave_comp_aplicado = ""; 
	my $arrayComp; 
    ##$Std::Config::debugging_digikol->ShowOnDebug("Valido CargoInfo array cbtes.<br>");
    for (my $x_registro=1; $x_registro<=$cant_comp; $x_registro++) {
		$t_comp  = $forminput->getfield('hid_t_comp2_' . $x_registro); 
		$nro_comp  = $forminput->getfield('hid_n_comp2_' . $x_registro); 
		$clave_comp = $t_comp . "_" . $nro_comp ; 
		###$Std::Config::debugging_digikol->ShowOnDebug("TCOMP: " . $t_comp . "<br>");
		if ($t_comp ne 'N/C' or $t_comp ne 'NCI' ) {
				$arrayComp->{$clave_comp} = $forminput->getfield('hid_total2_' . $x_registro); 
		}
	}	 
	
    ###$Std::Config::debugging_digikol->ShowOnDebug("Valido CargoInfo . recorro N/C.<br>");
	$txt_errores  = ""; 
	my $rec_error = ""; 
    for (my $x_registro=1; $x_registro<=$cant_comp; $x_registro++) {
        $rec_error = ""; 
		##$Std::Config::debugging_digikol->ShowOnDebug('Valor CargoInfo reg: ' .  $x_registro .  " <br>");
		$t_comp  = $forminput->getfield('hid_t_comp2_' . $x_registro); 
		$nro_comp  = $forminput->getfield('hid_n_comp2_' . $x_registro); 		
		if ($t_comp eq 'N/C' or $t_comp eq 'NCI' or $t_comp eq 'N/D'){
			$clave_comp_aplicado = $forminput->getfield('cbte_aplicado_' . $x_registro); 

			##$Std::Config::debugging_digikol->ShowOnDebug('Valor CargoInfo clave_comp_aplicado: ' .  $clave_comp_aplicado  .  " <br>");
			##$Std::Config::debugging_digikol->ShowOnDebug('Valor CargoInfo Valor clave_comp_aplicado: ' .  $arrayComp->{$clave_comp_aplicado}  .  " <br>");

			# Valido que no este vacio el campo aplicar
			if ( ! $clave_comp_aplicado  ) {
				$rec_error  .= "No se selecciono un comprobante a aplicar para :" 
				             . $nro_comp 
							 . "<br>"; 
			}
			 
			if ( ! $rec_error ) {
			if ($t_comp eq 'N/C' or $t_comp eq 'NCI')
				{
					# Resto el remanente del array de la transaccion
					$arrayComp->{$clave_comp_aplicado} = $arrayComp->{$clave_comp_aplicado} 
											  - $forminput->getfield('hid_total2_' . $x_registro); 

					# Valido que no sea mayor que la transaccion
					if ( $arrayComp->{$clave_comp_aplicado} < 0 ) {
						$rec_error .= "El monto de " . $clave_comp_aplicado 
									  . " (valor remanente " . $arrayComp->{$clave_comp_aplicado}
									  . " )  esta siendo sobre aplicado por " . $t_comp . " " . $nro_comp  
									  . "<br>"
									 ;
					}
				}	
			}
			$txt_errores .= $rec_error; 
		}
		
		if ( $id_sucursal_input eq "1" or  $id_sucursal_input eq "7") 
		{
			# VALIDO LA BASE IMPONIBLE DE IB
			my $importene = $forminput->getfield('hid_importene2_' . $x_registro) ; 
			my $importeex = $forminput->getfield('hid_importeex2_' . $x_registro) ; 
			my $importeib = $forminput->getfield('importe_imponible_ib2_' . $x_registro); 
				
			if ( (  sprintf("%.2f", $importene + $importeex )) < $importeib) { 
				$txt_errores .= "El monto imponible de IB " . $importeib 
									  . " no debe superar el importe imponible de comprobante " . ( $importene + $importeex )
									  . "<br>"; 		
			} 
		}	
		
	}	 

	if (  !$forminput->getfield('cotizacion') || $forminput->getfield('cotizacion') eq '0.00')
	{
			$txt_errores .="<br> Se debe cargar la cotización. <br>";
	}
	return ( $txt_errores);
	 
}


sub validoSeleccion() {

	my $id_sucursal = shift;

	my $cod_provee 		= "";
	my $nombre_provee 	= "";
	my $moneda			= "";
	
	my $x_registro = -1;
    	
    my $comps_paraop    = "";
    my $txt_errores     = "";
	
	###$Std::Config::debugging_digikol->ShowOnDebug('Valor SELECTCOMP: ' .  $forminput->getfield('selectcomp') .  " <br>");
    $comps_paraop =  $forminput->getfield('selectcomp');
	
	## Valida que se haya seleccionado al menos un comprobante.
	if ( $comps_paraop eq '')
	{
		$txt_errores = "No se ha seleccionado ningún comprobante.";
		return $txt_errores; 
	}		
	## Valido de la selección realizada.
    foreach $x_registro (split(',', $comps_paraop)) {
       
		if ( ! $cod_provee ) 
		{
			$cod_provee         = $forminput->getfield('hid_cod_provee_' . $x_registro);
			$nombre_provee      = $forminput->getfield('hid_nombre_provee_' . $x_registro);
		}
		# 2013-10-08 Error de validacion de moneda estaba ! moneda  
		# y como 0 = dolar daba como valida volvia a pisarlo
		if ( $moneda eq "" ) {
			$moneda         	= $forminput->getfield('hid_moneda_' . $x_registro);
		}
		# Valido que los comprobantes sean del mismo proveedor.
		if ( $cod_provee ne $forminput->getfield('hid_cod_provee_' . $x_registro) ) {
			$txt_errores = "Se seleccionaron comprobantes de mas de un proveedor.";
			return $txt_errores; 
		}
		
		# Valido que los comprobantes sean de la misma moneda
		if ( $moneda ne $forminput->getfield('hid_moneda_' . $x_registro) ) {
			$txt_errores = "Se seleccionaron comprobantes de distinta moneda.";
			return $txt_errores; 
		}
		if ( 	$forminput->getfield('hid_t_comp_' . $x_registro) eq 'PRO' || 
				$forminput->getfield('hid_t_comp_' . $x_registro) eq 'PRC' ||
				$forminput->getfield('hid_t_comp_' . $x_registro) eq 'O/P' )
		{
			$txt_errores = "El comprobante " . $forminput->getfield('hid_t_comp_' . $x_registro) . " no puede ser asociado a una O/P";
			return $txt_errores; 
		}
	}	 
	
	if (  !$forminput->getfield('cotizacion') || $forminput->getfield('cotizacion') eq '0.00')
	{
			$txt_errores .="<br> Se debe cargar la cotización. <br>";
	}
	$Std::Config::debugging_digikol->ShowOnDebug('Sucursa en valido seleccion: ' .  $id_sucursal.  " <br>");
	$Std::Config::debugging_digikol->ShowOnDebug('cotizacion en valido seleccion: ' .  $forminput->getfield('cotizacion') .  " <br>");
	if (  $id_sucursal eq 2 && 
			($forminput->getfield('cotizacion') > 1.00 || $forminput->getfield('cotizacion') < 1.00))
	{
			$txt_errores .="<br> Para la empresa UK la cotización debe ser 1. <br>";
	}
	
	
	return ( $txt_errores, $cod_provee , $nombre_provee , $moneda);
	 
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


sub armoComboCbtesAplicar{
	my $campo     		= shift;
	my $comps_paraop     = shift;
	
	my $comboCompo= Std::ComboOpciones->new($campo,'');
	
	$comboCompo->addopcion(''  ,'');

    my $reg = -1; 
    foreach $reg (split(',', $comps_paraop)) {
        ###$Std::Config::debugging_digikol->ShowOnDebug('Valor Registro Checkbox ' .  $reg .  " <br>");
		
	     ##if ( $forminput->getfield('hid_t_comp_' . $reg) ne "N/C" and $forminput->getfield('hid_t_comp_' . $reg) ne "NCI") {
		if ( $forminput->getfield('hid_t_comp_' . $reg) eq "FAC") {											 
			$comboCompo->addopcion($forminput->getfield('hid_t_comp_' . $reg) . "_" . 
                                   $forminput->getfield('hid_n_comp_' . $reg)  
		                     ,$forminput->getfield('hid_t_comp_' . $reg) . "-" . 
		                      $forminput->getfield('hid_n_comp_' . $reg));
		}
	}
	return $comboCompo;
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

sub listoComprobantesPendientes {

	my $id_sucursal	= shift;
	
	my $pantalla = ""; 
			
	my $fechaaux = Std::Fecha->new();
	
	my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal);
	
	
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" comp.T_COMP, ";
	$queryst.=" comp.N_COMP, ";
	$queryst.=" comp.COD_PROVEE, ";
	$queryst.= $fechaaux->getSqlServerSelect('comp.FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.=" comp.COD_SECTOR, ";
	$queryst.=" comp.COD_CLASIF, ";
	$queryst.=" comp.ESTADO, ";
	$queryst.=" comp.Estado_aut, ";
	$queryst.=" comp.UNIDADES, ";
	$queryst.=" comp.IMPORTE_TO as total, ";
	$queryst.=" comp.IMPORTE_NE as neto, ";
	$queryst.=" comp.IMPORTE_EX as exento, ";
	$queryst.=" comp.MON_CTE, ";
	$queryst.=" comp.COTIZACION, ";
	$queryst.= $fechaaux->getSqlServerSelect('cp54.FECHA_VTO', 'FECHA_VTO') . ", ";
	$queryst.=" ipt.NOM_PROVEE ";
	$queryst.="FROM ";
	$queryst.= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacomprobantescpa . " comp " ;
	$queryst.= "  		LEFT JOIN "; 
	$queryst.= "  		"  . $sucursal_aux->getProperty('dblink') . 
							 $Tango::Config::tablacuoasfacturacpa . "  cp54 ON ( comp.T_COMP = cp54.T_COMP ";
	$queryst.= "  													AND comp.N_COMP = cp54.N_COMP ";
	$queryst.= "  													AND comp.COD_PROVEE = cp54.COD_PROVEE ), ";
	$queryst.= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaproveedores . " ipt ";
	$queryst.="WHERE comp.COD_PROVEE		= ipt.COD_PROVEE ";
	$queryst.="AND	(comp.ESTADO = 'PEN' OR comp.ESTADO = 'CTA' ) ";
    
     if ($forminput->getfield('proveedor') ne "" and $forminput->getfield('proveedor') ne "0")
	 {
		 $queryst.="  AND ipt.id_cpa01 = '" . $forminput->getfield('proveedor') . "' ";
	 }

     if ($forminput->getfield('tipocomp') ne " ")
	 {
		if ( $forminput->getfield('tipocomp') eq 'N/C' )
			{ $queryst.="  AND comp.T_COMP IN ('N/C', 'NCI') ";}
		else 
			{ $queryst.="  AND comp.T_COMP = '" . $forminput->getfield('tipocomp') . "' ";}
	 }

	# if ($forminput->getfield('nro') ne "")
		# {
			# my $numero_actual = Std::Numero->new($forminput->getfield('nro'));
			# $queryst.="  AND isa_oc_cab_tango.N_ORDEN_CO = '" . " " . $numero_actual->CerosIzquierda(12) . "' ";
		# }
    if ( $forminput->getfield('fecha_rango') ne "")
	 {
			$queryst.=&ArmoQueryRangoFechas($forminput->getfield('fecha_rango'));
	 }
	 if ($forminput->getfield('fecha_desde') ne "")
		 {
			  my $fecha_desde= Std::Fecha->new($forminput->getfield('fecha_desde'));
			  if ($fecha_desde->esValida())
				 	 {$queryst.="  AND comp.FECHA_EMIS >= '" . $fecha_desde->getFecha('DB') . "' ";}			
		 }

	 if ($forminput->getfield('fecha_hasta') ne "")
		 {
			  my $fecha_hasta= Std::Fecha->new($forminput->getfield('fecha_hasta'));
			  if ($fecha_hasta->esValida())
				 	 {$queryst.="  AND comp.FECHA_EMIS <= '" . $fecha_hasta->getFecha('DB') . "' ";}			
		 }

	$queryst.=" ORDER BY comp.COD_CLASIF, comp.T_COMP, comp.COD_PROVEE, comp.FECHA_EMIS desc ";
	
	## saqué el sector del orden porque era quedaban desordenados los comprobantes.
	$Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst .  " <br>");	
	my $querycomprobantes	= Std::Query->new($conexionbd->conexion());
	$querycomprobantes->querymultiple($queryst);
	my $arreglocomprobantes	= $querycomprobantes->getfilas();		   
	my $cantcomprobantes		= $querycomprobantes->getcantfilas();

	my $listado_html	="";
	if ( $forminput->getfield('salida') eq 'PT')
	{

		$listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";
		$listado_html .= "<tr>\n";
		
		#==== Header de la Columna Nombre Proveedor
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_seleccion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Seleccionar');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Nombre Proveedor
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nombre_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Nombre Provee.');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Proveedor
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cod_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Proveedor');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Tipo Comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_t_comp');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Tipo');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Numero
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_n_comp');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Nro.');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		#==== Header de la Columna Fecha Emisión
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_emisio');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fec.Emisión');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		#==== Header de la Columna Operación
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Operación');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		#==== Header de la Columna Estado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_estado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Estado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Moneda
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_moneda');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Moneda');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Unidades
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_unidades');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Total en USD');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Importe_to
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_importe_to');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Total en $');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Importe_ne
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_importe_ne');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Neto Gravado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Importe_ex
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_importe_ex');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','No grabado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Cotización
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cotizacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Cotización');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		$listado_html .= "</tr>\n";
	}
	my $arreglo_listado; 
	my $ind_ope = 0;
    for (my $x_comprobantes=0; $x_comprobantes<$cantcomprobantes; $x_comprobantes++)
	 {

		if ( 	$arreglocomprobantes->[$x_comprobantes]{'T_COMP'} eq 'PRO' ||  
				$arreglocomprobantes->[$x_comprobantes]{'T_COMP'} eq 'PRC' || 
				$arreglocomprobantes->[$x_comprobantes]{'Estado_aut'} ne 'A' 
				)
			{ next; }
		####
		if ( $forminput->getfield('salida') eq 'EX')
		{
						$arreglo_listado->[$ind_ope]{'NOM_PROVEE'}	 	= $arreglocomprobantes->[$x_comprobantes]{'NOM_PROVEE'};
						$arreglo_listado->[$ind_ope]{'COD_PROVEE'}		= $arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'};
						$arreglo_listado->[$ind_ope]{'T_COMP'} 			= $arreglocomprobantes->[$x_comprobantes]{'T_COMP'};
						$arreglo_listado->[$ind_ope]{'N_COMP'} 			= $arreglocomprobantes->[$x_comprobantes]{'N_COMP'};
						$arreglo_listado->[$ind_ope]{'FECHA_EMIS'}		= $arreglocomprobantes->[$x_comprobantes]{'FECHA_EMIS'};
						###$arreglo_listado->[$ind_ope]{'COD_SECTOR'}		= $arreglocomprobantes->[$x_comprobantes]{'COD_SECTOR'};
						$arreglo_listado->[$ind_ope]{'COD_CLASIF'}		= $arreglocomprobantes->[$x_comprobantes]{'COD_CLASIF'};
						$arreglo_listado->[$ind_ope]{'ESTADO'}			=$arreglocomprobantes->[$x_comprobantes]{'ESTADO'};
						$arreglo_listado->[$ind_ope]{'MON_CTE'}			=$arreglocomprobantes->[$x_comprobantes]{'MON_CTE'};
						$arreglo_listado->[$ind_ope]{'UNIDADES'}		=$arreglocomprobantes->[$x_comprobantes]{'UNIDADES'};
						$arreglo_listado->[$ind_ope]{'total'}			=$arreglocomprobantes->[$x_comprobantes]{'total'};
						$arreglo_listado->[$ind_ope]{'neto'}			=$arreglocomprobantes->[$x_comprobantes]{'neto'};
						$arreglo_listado->[$ind_ope]{'exento'}			=$arreglocomprobantes->[$x_comprobantes]{'exento'};
						$arreglo_listado->[$ind_ope]{'COTIZACION'}		=$arreglocomprobantes->[$x_comprobantes]{'COTIZACION'};
						
						$ind_ope++;
		}else {
			$listado_html .= "<tr>\n";
		
				#==== Checkbox para imprimir	
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','checkbox');
				$tag->setproperty('name','selectcomp');
				$tag->setproperty('value',$x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				my $atributos=undef;
				$atributos->{'maxlength'}='10';
				#$atributos->{'checked'}= 1;
				 
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "<td>\n" ; 
				$listado_html .=$tag->gethtml();
				$listado_html .= "</td>\n" ; 
							   
				#==== Detalle de la Columna Nombre Proveedor
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','nombre_provee_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'NOM_PROVEE'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			
				#==== Proveedor
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cod_provee' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
						
				#==== Detalle de la Columna Tipo
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','tipo_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'T_COMP'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Nro.
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','nro_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'N_COMP'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();


				#==== Detalle de la Columna Fecha Emisión
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fecha_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'FECHA_EMIS'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Operacion
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','operacio_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'COD_CLASIF'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Fecha Estado
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','estado_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'ESTADO'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Moneda
				my $moneda = "PESOS";
				if ( $arreglocomprobantes->[$x_comprobantes]{'MON_CTE'} eq '0' )
				{
					$moneda = "DOLARES";
				}
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','moneda_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$moneda);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Unidades
				my $content="";
				my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'UNIDADES'});
				$content=$numero->FormatoNumero('MONEDA');
			
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','unidades_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna total
				my $content="";
				my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'total'});
				$content=$numero->FormatoNumero('MONEDA');
			
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','importeto_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna neto
				my $content="";
				my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'neto'});
				$content=$numero->FormatoNumero('MONEDA');
			
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','importene_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna exento
				my $content="";
				my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'exento'});
				$content=$numero->FormatoNumero('MONEDA');
			
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','importeex_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Cotización
				my $content="";
				my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'COTIZACION'});
				$content=$numero->FormatoNumero('MONEDA',3);
				
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cotizacion_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Campo hidden cod_prove
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_nombre_provee_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'NOM_PROVEE'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden fecha_vto_comprobante
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_fecha_vto_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'FECHA_VTO'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden cod_prove
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_cod_provee_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden tipo de comprobante
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_t_comp_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'T_COMP'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;

				#==== Campo hidden nro de comprobante
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_n_comp_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'N_COMP'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden importe
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_unidades_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'UNIDADES'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden importe total
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_total_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'total'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				$Std::Config::debugging_digikol->ShowOnDebug('HIDDEN IMPORTE TO: ' . $arreglocomprobantes->[$x_comprobantes]{'total'} .  " <br>");
				
				#==== Campo hidden importe neto
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_importene_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'neto'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden importe exento
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_importeex_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'exento'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden moneda
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_moneda_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'MON_CTE'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden fecha_emis
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_fecha_emis_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'FECHA_EMIS'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden operacion
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_cod_sector_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'COD_CLASIF'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden operacion
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_estado_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'ESTADO'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden operacion
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_cotizacion_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'COTIZACION'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				##$listado_html .= "</tr>\n";
		}		
	 } ## For de comprobantes.

    

	if ($cantcomprobantes == 0)
		{$pantalla = "No hay comprobantes.";}
	else
		{
			if ( $forminput->getfield('salida') eq 'EX' ) {
				$pantalla = imprimoListadoCompPendExcel($arreglo_listado, $ind_ope);
			}else{	
				$listado_html .= "</table>\n";
				$pantalla = $listado_html;
			}
		}	

	return $pantalla;
}

sub imprimoListadoCompPendExcel {

	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "ComprobantesPendientes_" . $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/ComprobantesPendientes.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();
		
		
	    # Set the column width for columns 1, 2, 3 and 4
		$worksheet->set_column(0, 0, 25);
	    $worksheet->set_column(1, 1, 12);
		$worksheet->set_column(2, 2, 8);
		$worksheet->set_column(3, 3, 18);
		$worksheet->set_column(4, 4, 15);
	    $worksheet->set_column(5, 5, 10);
		$worksheet->set_column(6, 6, 10);
	    $worksheet->set_column(7, 7, 10);
		$worksheet->set_column(8, 8, 12);
		$worksheet->set_column(9, 9, 14);
		$worksheet->set_column(10, 10, 14);
		$worksheet->set_column(11, 11, 14);
		$worksheet->set_column(12, 12, 12);
		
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
		

		$worksheet->write($head_line, 0, 'NOMBRE PROVEE', 	$header);
	    $worksheet->write($head_line, 1, 'COD_PROVEE', 		$header);
		$worksheet->write($head_line, 2, 'T_COMP',			$header);
		$worksheet->write($head_line, 3, 'N_COMP' , 		$header);
	    $worksheet->write($head_line, 4, 'FECHA_EMIS', 		$header);
		$worksheet->write($head_line, 5, 'OPERACION', 		$header);
		$worksheet->write($head_line, 6, 'ESTADO', 			$header);	
		$worksheet->write($head_line, 7, 'MONEDA',			$header);		
		$worksheet->write($head_line, 8, 'UNIDADES',		$f_price_head);		
		$worksheet->write($head_line, 9, 'TOTAL',			$f_price_head);		
		$worksheet->write($head_line, 10, 'NETO',			$f_price_head);		
		$worksheet->write($head_line, 11, 'EXENTO',			$f_price_head);		
		$worksheet->write($head_line, 12, 'COTIZACION',		$f_price_head);		
		
				
		
		
	my $rec_line = $head_line + 1;	
	my $moneda = ""; 
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		# Armo Linea
		
		$worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'NOM_PROVEE'} , 	$f_text);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'COD_PROVEE'}, 	$f_text);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'T_COMP'}, 	  	$f_text);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'N_COMP'},    	$f_text);
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'FECHA_EMIS'},  	$f_date);
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'COD_CLASIF'},   $f_text); 
		$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'ESTADO'}, 		$f_text); 
		$moneda = "PESOS"; 
		if ($arreglo_listado->[$x_operaciones]{'MON_CTE'} eq "0" ) {
			$moneda = "DORALES"; 
		}		
		$worksheet->write($rec_line, 7, $moneda, 	  										$f_text); 
		$worksheet->write($rec_line, 8, $arreglo_listado->[$x_operaciones]{'UNIDADES'}, 	$f_price); 
		$worksheet->write($rec_line, 9, $arreglo_listado->[$x_operaciones]{'total'}, 	  	$f_price); 
		$worksheet->write($rec_line, 10, $arreglo_listado->[$x_operaciones]{'neto'}, 	  	$f_price); 
		$worksheet->write($rec_line, 11, $arreglo_listado->[$x_operaciones]{'exento'}, 	  	$f_price); 
		$worksheet->write($rec_line, 12, $arreglo_listado->[$x_operaciones]{'COTIZACION'}, 	$f_price); 
	
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lisgerenciales.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;

}

sub ArmoQueryRangoFechas {
	my $opcion_rango = shift;
	
	my $result = "";
	
	if ( $opcion_rango eq 1 )
	{
		#mayor a 7 Días
		$result = " AND DATEDIFF(DAY,comp.FECHA_EMIS, GETDATE()) > 7 ";
	} elsif ( $opcion_rango eq 2 )	
		{
			#mayor a 21 Días
			$result = " AND DATEDIFF(DAY,comp.FECHA_EMIS, GETDATE()) > 21 ";
	} elsif ( $opcion_rango eq 3 )	
		{
			#mayor a 28 Días
			$result = " AND DATEDIFF(DAY,comp.FECHA_EMIS, GETDATE()) > 28 ";
	} elsif ( $opcion_rango eq 4 )	
		{
			#mayor a 90 Días
			$result = " AND DATEDIFF(DAY,comp.FECHA_EMIS, GETDATE()) > 90 ";
		}
		
	return $result;	
}




sub ArmoComboComprobantes {
	my $combotipo= Std::ComboOpciones->new('tipocomp',''); 

	$combotipo->addopcion(' ','Todas');
	$combotipo->addopcion('FAC','Facturas');
	$combotipo->addopcion('N/C','Notas de Crédito');
	
	return $combotipo;
}

sub ArmoComboRangoFechas {
	my $combotipo= Std::ComboOpciones->new('fecha_rango',''); 

	
	$combotipo->addopcion('0','Sin rango');
	$combotipo->addopcion('1','mayor a 7 días');
	$combotipo->addopcion('2','mayor a 21 días');
	$combotipo->addopcion('3','mayor a 28 días');
	$combotipo->addopcion('4','mayor a 90 días');
	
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
