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
use Ope::Config;
use Ope::Operacion;
use Ope::Cliente;
use Ope::Documento;
use Std::HTMLObject;
use Tango::Factura;
use Tango::NC;
use Cmp::Comprobantes;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="addcomprobantes";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_operacion_input	= $param->getparam("id");
my $id_parada_input		= $param->getparam("parada");
my $id_linea_input		= $param->getparam("linea");
my $tipo_comprobante	= $param->getparam("tcomp");
my $tipo_imagen			= $param->getparam("timg");
my $action				= $param->getparam("action");

# if (!($action))
	# {$action = "add";}

$Std::Config::debugging_digikol->ShowOnDebug('Accion  -> ' . $action);	
# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();
my $txt_errores = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);

&PresentoPantalla($action, $txt_errores);
	
exit 1;



sub PresentoPantalla{
	my $action 			= shift;
	my $txt_errores 	= shift;
	my $p_listado		= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";
	# -- --------------------------------------
	# --  Cargo objetos
	# -- --------------------------------------
	my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
	
	
		
	my $camposform;
		
	if ($action eq "add")
		{
			my $tempform = Std::Template->new();
			my $validaciones="";
			my $obj_oc;
			
			# Inicializo objetos
			my $facturaaux		= Tango::Factura->new($conexionbd->conexion());
			my $ncaux			= Tango::NC->new($conexionbd->conexion());
			
			#Traigo datos del item y su proveedor
			my $rec_linea_item	= $operacionaux->GetDatosLinea($action, $id_parada_input, $id_linea_input);	
			my $proveedoraux	= Ope::Prestador->new($conexionbd->conexion(),$rec_linea_item->{'id_proveedor'});
			
			&muestroInfoCabecera( \$camposform, $operacionaux, $proveedoraux, $id_parada_input, $id_linea_input, $rec_linea_item, $tipo_comprobante );

			
			if ( $tipo_comprobante eq 'FAC' )
			{
				$tempform->setruta($Ope::Config::formaddcomprobantes);
				$tempform->setheaderhtml(0);
		
				# Cargo el objeto OC
				$obj_oc		= Tango::OC->new($conexionbd->conexion(),$rec_linea_item->{'id_oc_tango'});
				$obj_oc->setProperty('obj_operacion', $operacionaux);
				$camposform->{'tipo_comp'} 	= 'FAC';
			
			} else {
				$tempform->setruta($Ope::Config::formaddcomprobantesNC);
				$tempform->setheaderhtml(0);
				
				$camposform->{'tipo_comp'} 	= 'NC';
				$camposform->{'proveedor'}= $proveedoraux->getProperty('descripcion');
						
			}
			
			#==== Nro de  comprobante
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','n_comp');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='20';
			$atributos->{'maxlength'}='13';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'n_comp'}	= $campoaux->gethtml();
			
			#==== Fecha de Emisión del comprobante
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_emis');
			$campoaux->setproperty('value',$forminput->getfield('fecha_emis'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_emis'}	= $campoaux->gethtml();
			
			# Tipo de moneda
			my $v_combo_tipo_mon		= &armoComboTipoMoneda('mon_cte',$forminput->getfield('mon_cte'));	
			$camposform->{'mon_cte'} 	= $v_combo_tipo_mon->gethtml();
			
			#==== Campo de Cotización
    		my $numero = Std::Numero->new(0);
    		my $content	= $numero->FormatoNumero('NUMERO');

    		my $campoaux = Std::HTMLObject->new();	
    		$campoaux->setproperty('tipo','text');
    		$campoaux->setproperty('name','cotizacion');
    		$campoaux->setproperty('value',$content);
    		my $atributos=undef;
			$atributos->{'size'}='10';
			$atributos->{'maxlength'}='6';
    		$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
    		$camposform->{'cotizacion'} 	= $campoaux->gethtml();
						
			#==== Importe
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','importe');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='13';
			$atributos->{'maxlength'}='13';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'importe'}	= $campoaux->gethtml();
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','cod_barras');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='13';
			$atributos->{'maxlength'}='13';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'cod_barras'}	= $campoaux->gethtml();
			
		
			# Condición impositiva
			my $v_combo_importe					= $facturaaux->getCuentaCompras('cod_cuenta_ib', 'Ingresos Brutos');
			$camposform->{'cod_cuenta_ib'} 		= $v_combo_importe->gethtml();
			
			
			#==== Importe del impuesto IB
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','importe_ib');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='13';
			$atributos->{'maxlength'}='13';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'importe_ib'}	= $campoaux->gethtml();
			
			my $v_combo_importe						= $facturaaux->getCuentaCompras('cod_cuenta_iva', 'IVA');
			$camposform->{'cod_cuenta_iva'} 		= $v_combo_importe->gethtml();
			
			#==== Importe del impuesto Perc IVA
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','importe_iva_perc');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='13';
			$atributos->{'maxlength'}='13';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'importe_iva_perc'}	= $campoaux->gethtml();
			
			if ( $tipo_comprobante eq 'FAC')
			{
				$camposform->{'tabla_items_oc'} = &armoTablaRenglonesOc( $obj_oc, $rec_linea_item->{'id_linea_oc_tango'} );
			}
			
			
			$camposform->{'txt_errores'}	= $txt_errores;		
			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Siguiente');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
		
			$camposform->{'action_form'}	= $Ope::Config::cgicargarcomprobantes . '?action=agregar&id=' . $id_operacion_input . '&parada='
											. $id_parada_input . '&linea=' . $id_linea_input . '&tcomp=' . $tipo_comprobante;

			
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "agregar")
		{			
		    
		    my $result  		= "";
			my $error   		= 'N';
			my $importe_to_reng	= "";
			my $v_ncomp_in_c	= 0;
			my $v_comprobante_size = 0;
			
			my $facturaaux		= Tango::Factura->new($conexionbd->conexion());
			my $ncaux			= Tango::NC->new($conexionbd->conexion());
			my $rec_linea_item	= $operacionaux->GetDatosLinea($action, $id_parada_input, $id_linea_input);	
			my $proveedoraux	= Ope::Prestador->new($conexionbd->conexion(),$rec_linea_item->{'id_proveedor'});
			my $rec_provee_tango	= $proveedoraux->getDatosPrestadorTango();
			my $documentoaux 	= Ope::Documento->new($conexionbd->conexion(), $forminput->getfield('cod_barras'));
			my $comprobanteaux  = Cmp::Comprobantes->new($conexionbd->conexion());
			my ( $itipo_comp, $inro_comp, $iid_empresa) = $comprobanteaux->GetComprobanteISA($forminput->getfield('cod_barras'));
			
			if ( $documentoaux->existeImagen() )
			{		$error = 'Y';
					$Std::Config::debugging_digikol->ShowOnDebug('VALOR ERROR---> ' . $error . ' <br>');
					$txt_errores .="<br> La imagen ya fue cargada para otro comprobante.. <br>";
			} 
			
			if ( !$documentoaux->existeArchivoImagen($forminput->getfield('cod_barras')))
			{		$error = 'Y';
					$Std::Config::debugging_digikol->ShowOnDebug('VALOR ERROR---> ' . $error . ' <br>');
					$txt_errores .="<br> La imagen no fue escaneada.. <br>";
			} 
			
			$v_comprobante_size = length($forminput->getfield('n_comp'));
			if (  $v_comprobante_size < $Tango::Config::size_comprob )
			{
					$error = 'Y';
					$Std::Config::debugging_digikol->ShowOnDebug('VALOR ERROR---> ' . $error . ' <br>');
					$txt_errores .="<br> El nro. de comprobante debe tener al menos 12 caracteres. <br>";
			}
			if (  !$forminput->getfield('cotizacion') || $forminput->getfield('cotizacion') eq '0.00')
			{
					$error = 'Y';
					$Std::Config::debugging_digikol->ShowOnDebug('VALOR ERROR---> ' . $error . ' <br>');
					$txt_errores .="<br> Se debe cargar la cotización. <br>";
			}
			my $v_tcomp = "";
			if ( $tipo_comprobante eq 'NC')
			{
				$v_tcomp = 'N/C';
			}else{
				$v_tcomp = $tipo_comprobante;
			}		
			if ( ($itipo_comp ne $v_tcomp && $itipo_comp) || ( $inro_comp ne $forminput->getfield('n_comp') && $inro_comp))
			{
					$error = 'Y';
					
					$Std::Config::debugging_digikol->ShowOnDebug('itipo ' . $itipo_comp . ' <br>');
					$Std::Config::debugging_digikol->ShowOnDebug('inro_comp ' . $inro_comp . ' <br>');
					$Std::Config::debugging_digikol->ShowOnDebug('VALOR ERROR---> ' . $error . ' <br>');
					$txt_errores .="<br> La imagen cargada está asociada al comprobante: " . 
										$itipo_comp. " " . $inro_comp . " y quiere cargarse al : " .
										$v_tcomp . " ". $forminput->getfield('n_comp') . " <br>";
			}

			if ($iid_empresa ne '1' && $iid_empresa)
			{
					$error = 'Y';
					
					$Std::Config::debugging_digikol->ShowOnDebug('iid_empresa ' . $iid_empresa . ' <br>');
					$txt_errores .="<br> La imagen cargada está asociada a otra empresa. " 	. " <br>";
			}
									
			if ( $tipo_comprobante eq 'FAC' )
			{
				# VALIDACIONES 
				($importe_to_reng, $facturaaux)	= &calculoImporteRenglonesFac( $forminput , $facturaaux);

				$Std::Config::debugging_digikol->ShowOnDebug('Total Factura segun renglones: ' . $importe_to_reng . ' <br>');
				my $importe_total = 0.0;
				$importe_total = $importe_to_reng  + $forminput->getfield('importe_ib') + $forminput->getfield('importe_iva_perc');
			    my $importe_factura = 0.0; 
				$importe_factura = $forminput->getfield('importe');
				$Std::Config::debugging_digikol->ShowOnDebug('Total Factura reng: (' . $importe_total . ') <br>');
				$Std::Config::debugging_digikol->ShowOnDebug('Fecha Emision Fact: (' . $forminput->getfield('fecha_emis') . ') <br>');
				if ( ! equal($importe_total, $importe_factura , 10) ) #: returns true if NUM1 and NUM2 are equal to ACCURACY number of decimal places
		
				{
					$error = 'Y';
					$txt_errores .="<br> El importe total de la factura no coincide con el total de los renglones <br>";
				}
				$Std::Config::debugging_digikol->ShowOnDebug('categoria iva proveedor : ' . $rec_provee_tango->{'cond_iva'} . ' <br>');
				
				## AGREGADO EL 10/12/2013
				#$facturaaux->setProperty('FECHA_EMIS', $forminput->getfield('fecha_emis'));
				my $fecha_emision 		= Std::Fecha->new($forminput->getfield('fecha_emis'));
				$facturaaux->setProperty('FECHA_EMIS', 		$fecha_emision->getFecha('DB'));
				### AGREGADO  EL 10/12/2013
				$facturaaux->setProperty('LOG_USUARIO', 	$usuario->getcampo('id_usuario'));
				$facturaaux->setProperty('COD_PROVEE', $proveedoraux->getProperty('cod_ext_proveedor'));
				$facturaaux->setProperty('CAT_IVA', $rec_provee_tango->{'cond_iva'});
				$facturaaux->setProperty('COD_SECTOR', $operacionaux->getProperty('nro_ext_operacion'));
				$facturaaux->setProperty('COTIZACION', $forminput->getfield('cotizacion'));
				### Acá esta mal ....se les debe restar a los importes exentos los importes de las percepciones
				### corregido el 17/10/2014
				my $total_exento = $forminput->getfield('importe') - ( $forminput->getfield('importe_ib') + $forminput->getfield('importe_iva_perc'));
				###$facturaaux->setProperty('IMPORTE_EX', $forminput->getfield('importe'));	
				###$facturaaux->setProperty('SUBT_EXENT', $forminput->getfield('importe'));	
				$facturaaux->setProperty('IMPORTE_EX', $total_exento);	
				$facturaaux->setProperty('SUBT_EXENT', $total_exento);	
				
				### Fin de modificacion
				## Importes para generar el asiento contable
				$facturaaux->setProperty('A_COD_CUENTA_PERC', $forminput->getfield('cod_cuenta_ib'));
				$facturaaux->setProperty('A_IMPORTE_IB', 	$forminput->getfield('importe_ib'));
				$facturaaux->setProperty('A_COD_CUENTA_IVA_PERC', $forminput->getfield('cod_cuenta_iva'));
				$facturaaux->setProperty('A_IMPORTE_IVA_PERC', 	$forminput->getfield('importe_iva_perc'));
				## Adjunto Id de imagen a la factura, la grabo en tango en el campo leyenda
				$facturaaux->setProperty('LEYENDA', 	$forminput->getfield('cod_barras'));
				
				
				

				if ( $forminput->getfield('mon_cte') eq '0') {
					$facturaaux->setProperty('IMPORTE_TO',  sprintf("%.2f",$forminput->getfield('importe')
					                                                     * $forminput->getfield('cotizacion')));	
					$facturaaux->setProperty('UNIDADES',   $forminput->getfield('importe'));										 
				} else {
					$facturaaux->setProperty('IMPORTE_TO', $forminput->getfield('importe'));
					$facturaaux->setProperty('UNIDADES',   sprintf("%.2f",$forminput->getfield('importe') 
															            / $forminput->getfield('cotizacion')));					
				}
				
				$facturaaux->setProperty('MON_CTE',    $forminput->getfield('mon_cte'));	
				$facturaaux->setProperty('N_COMP',     $forminput->getfield('n_comp'));	
				
				if ( $facturaaux->existeFactura() )
				{
					$txt_errores.="<br>La factura ya existe en Tango<br>";
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la carga del comprobante:<br><br>" . $txt_errores;
					$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
											. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input . 
											"&vista=ctacte \">Click Aquí</a>";
				}else{	
					# Inicio el insert del comprobante
					if ( $error eq 'N' ){
						($v_ncomp_in_c , $result )= $facturaaux->insert(); 
					}	
					if ( $result || $error eq 'Y') { 
						$txt_errores ="<br>La factura no pudo ser creada por los siguientes errores<br>" .$txt_errores ;
						$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
						$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicargarcomprobantes . "?action=add&id="
											. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input .  "&linea=" . $id_linea_input .
											"&tcomp=FAC \">Click Aquí</a>";
					}else{	
						if ( $v_ncomp_in_c ) {
							# Grabo relacion codigo de barras con factura.
							##$facturaaux->graboCodBarras($forminput->getfield('cod_barras'), $operacionaux, $usuario->getcampo('id_usuario'));
							$documentoaux->setProperty('id_imagen',			$forminput->getfield('cod_barras'));
							$documentoaux->setProperty('id_operacion', 	  	$operacionaux->getProperty('id_operacion') );
							$documentoaux->setProperty('tipo_imagen', 	  	'COMPROBANTE' );
							$documentoaux->setProperty('parada', 			0 );
							$documentoaux->setProperty('linea', 			0 );
							$documentoaux->setProperty('id_item', 			0 );
							$documentoaux->setProperty('t_comp',  			$facturaaux->getProperty('T_COMP') );
							$documentoaux->setProperty('n_comp', 	 		$facturaaux->getProperty('N_COMP'));
							$documentoaux->setProperty('cod_provee',		$facturaaux->getProperty('COD_PROVEE') );
							$documentoaux->setProperty('usuario_attached', 	$usuario->getcampo('id_usuario'));
							$documentoaux->setProperty('observaciones', 	'FACTURA PROVEEDOR' );
							
							$documentoaux->insert_imagen();
							
							$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Factura Creada ! <br><br>" ;
							$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
											. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input . 
											"&vista=ctacte \">Click Aquí</a>";
							
						}	
						
					}	
				}
			} # Fin if facturas.
			else{
				## Estoy en una N/C
				$ncaux->setProperty('CAT_IVA', 		$rec_provee_tango->{'cond_iva'});
				$ncaux->setProperty('LOG_USUARIO', 	$usuario->getcampo('id_usuario'));
				$ncaux->setProperty('COD_PROVEE', 	$proveedoraux->getProperty('cod_ext_proveedor'));
				$ncaux->setProperty('COD_SECTOR', 	$operacionaux->getProperty('nro_ext_operacion'));
				$ncaux->setProperty('COTIZACION', 	$forminput->getfield('cotizacion'));
				$ncaux->setProperty('FECHA_EMIS', 	$forminput->getfield('fecha_emis'));
				
				### Acá esta mal ....se les debe restar a los importes exentos los importes de las percepciones
				### corregido el 17/10/2014
				my $total_exento = $forminput->getfield('importe') - ( $forminput->getfield('importe_ib') + $forminput->getfield('importe_iva_perc'));
				#$ncaux->setProperty('IMPORTE_EX', 	$forminput->getfield('importe'));	
				#$ncaux->setProperty('SUBT_EXENT', 	$forminput->getfield('importe'));
				$ncaux->setProperty('IMPORTE_EX', 	$total_exento);	
				$ncaux->setProperty('SUBT_EXENT', 	$total_exento);				
				## Importes para generar el asiento contable
				$ncaux->setProperty('A_COD_CUENTA_PERC', 	$forminput->getfield('cod_cuenta_ib'));
				$ncaux->setProperty('A_IMPORTE_IB', 		$forminput->getfield('importe_ib'));
				$ncaux->setProperty('A_COD_CUENTA_IVA_PERC',$forminput->getfield('cod_cuenta_iva'));
				$ncaux->setProperty('A_IMPORTE_IVA_PERC', 	$forminput->getfield('importe_iva_perc'));
				$ncaux->setProperty('LEYENDA', 				$forminput->getfield('cod_barras'));
				
				if ( $forminput->getfield('mon_cte') eq '0') {
					$ncaux->setProperty('IMPORTE_TO',  sprintf("%.2f",$forminput->getfield('importe')
					                                     * $forminput->getfield('cotizacion')));	
					$ncaux->setProperty('UNIDADES',   $forminput->getfield('importe'));										 
				} else {
					$ncaux->setProperty('IMPORTE_TO', $forminput->getfield('importe'));
					$ncaux->setProperty('UNIDADES',    sprintf("%.2f",$forminput->getfield('importe') / $forminput->getfield('cotizacion')));					
				}
				$ncaux->setProperty('MON_CTE',    $forminput->getfield('mon_cte'));	
				$ncaux->setProperty('N_COMP',     $forminput->getfield('n_comp'));	
				
				if ( $ncaux->existeNotaCredito() )
				{
					$txt_errores.="<br>La nota de crédito ya existe en Tango<br>";
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la carga del comprobante:<br><br>" . $txt_errores;
					$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
											. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input . 
											"&vista=ctacte \">Click Aquí</a>";
				}else{	
					# Inicio el insert del comprobante
					if ( $error eq 'N' ){
						($v_ncomp_in_c , $result )= $ncaux->insert(); 
					}	
					if ( $result || $error eq 'Y') { 
						$txt_errores ="<br>La nota de credito no pudo ser creada por los siguientes errores<br>" .$txt_errores ;
						$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
						$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
											. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input . 
											"&vista=ctacte \">Click Aquí</a>";
					}else{	
						if ( $v_ncomp_in_c ) {
							# Grabo relacion codigo de barras con factura.
							##$ncaux->graboCodBarras($forminput->getfield('cod_barras'), $operacionaux, $usuario->getcampo('id_usuario'));
							$documentoaux->setProperty('id_imagen',			$forminput->getfield('cod_barras'));
							$documentoaux->setProperty('id_operacion', 	  	$operacionaux->getProperty('id_operacion') );
							$documentoaux->setProperty('tipo_imagen', 	  	'COMPROBANTE' );
							$documentoaux->setProperty('parada', 			0 );
							$documentoaux->setProperty('linea', 			0 );
							$documentoaux->setProperty('id_item', 			0 );
							$documentoaux->setProperty('t_comp',  			$ncaux->getProperty('T_COMP') );
							$documentoaux->setProperty('n_comp', 	 		$ncaux->getProperty('N_COMP'));
							$documentoaux->setProperty('cod_provee',		$ncaux->getProperty('COD_PROVEE') );
							$documentoaux->setProperty('usuario_attached', 	$usuario->getcampo('id_usuario'));
							$documentoaux->setProperty('observaciones', 	'N/C AL PROVEEDOR' );
							
							$documentoaux->insert_imagen();
							
							$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Nota de Crédito Creada ! <br><br>" ;
							$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
											. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input . 
											"&vista=ctacte \">Click Aquí</a>";
						}	
						
					}	
				}
			}	
		} elsif ($action eq "view")
		{			
		    my $tempform = Std::Template->new();
			my $validaciones="";
			
			$tempform->setruta($Ope::Config::formadddocumentos);
			$tempform->setheaderhtml(0);
			
			my $documentoaux 	= Ope::Documento->new($conexionbd->conexion());
			$documentoaux->setProperty('id_operacion', $operacionaux->getProperty('id_operacion'));
			$documentoaux->setProperty('tipo_imagen', $tipo_imagen);
			
			&muestroInfoCabecera( \$camposform, $operacionaux );
			
			$Std::Config::debugging_digikol->ShowOnDebug('html:' . $tipo_imagen  . ' <br>');
			
			if ( $tipo_imagen eq 'PUERTO' ){
				my $rec_parada	= $operacionaux->GetDatosParada($action, $id_parada_input);	
				$documentoaux->setProperty('parada', $id_parada_input);
				
				$camposform->{'tit_parada'} 		= " Puerto: ";
				$camposform->{'parada'} 			= $rec_parada->{'desc_puerto'};
			}else{
				$camposform->{'tit_parada'} 		= "";
				$camposform->{'parada'} 			= "";
			}	
			($camposform->{'tabla_documentos'}, $validaciones) 	= $documentoaux->GetTablaDocumentos();
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','id_imagen');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='13';
			$atributos->{'maxlength'}='13';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'id_imagen'}	= $campoaux->gethtml();
			
			#==== Campo Observaciones
			my $observaciones=$forminput->getfield('observaciones');
			$observaciones =~ s/<br>/\n/ig;
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','observaciones');
			$campoaux->setproperty('content','');
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'observaciones'} 	= $campoaux->gethtml();
			
			$camposform->{'txt_errores'}	= $txt_errores;		
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Grabar nuevo documento');
			my $b_volver = "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			$camposform->{'boton'} 	= $campoaux->gethtml() . '	' .  $b_volver;
			
		
			$camposform->{'action_form'}	= $Ope::Config::cgicargarcomprobantes . '?action=agregar_doc&id=' . $id_operacion_input . '&parada='
											. $id_parada_input . '&timg=' . $tipo_imagen;
		
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		
		
		 		
		}elsif ($action eq "agregar_doc")
		{			
		    
		    my $result  		= "";
			my $error   		= 'N';
			
			my $documentoaux 	= Ope::Documento->new($conexionbd->conexion());
			$documentoaux->setProperty('id_operacion', $operacionaux->getProperty('id_operacion'));
			$documentoaux->setProperty('tipo_imagen', $tipo_imagen);
			if ( $tipo_imagen eq 'PUERTO' ){
				$documentoaux->setProperty('parada', $id_parada_input);
			}else{
				$documentoaux->setProperty('parada', 0);
			}	
			$documentoaux->setProperty('id_imagen', 	$forminput->getfield('id_imagen'));
			$documentoaux->setProperty('observaciones', $forminput->getfield('observaciones'));
			$documentoaux->setProperty('usuario_attached', $usuario->getcampo('id_usuario'));
			
			# Verifico haber que la imagen ya no haya sido grabada.	
			if ( $documentoaux->existeImagen() )
			{
					$txt_errores.="<br>La Imagen ya fue cargada<br>";
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la carga del documento:<br><br>" . $txt_errores;
					$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgilisoperaciones . "\">Click Aquí</a>";
			}else{	
					# Inicio el insert del comprobante
					$result = $documentoaux->insert_imagen(); 
					if ( $result ) { 
						$txt_errores ="<br>La Imagen no pudo ser creada por los siguientes errores<br>" .$txt_errores ;
						$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
						$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
											. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input . 
											"&vista=ctacte \">Click Aquí</a>";
						
					}else{	
						$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Imagen Adjunta! <br><br>" ;
						$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id="
											. $operacionaux->getProperty('id_operacion') . "&parada=" . $id_parada_input . 
											"&vista=ctacte \">Click Aquí</a>";
						
					}	
			}
			
				
		}	
		else
		{ $pantalla = "Acción Inválida";}
	
	 #===== ARMO PANTALLA

	 my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
    $mensaje->setusuario($usuario);
   	$mensaje->settitulo('Carga de Comprobantes');
   	$mensaje->setcuerpo($pantalla);
   	$mensaje->mostrar();
    
  return 1;
}

sub equal {
    my ($A, $B, $dp) = @_;

    return sprintf("%.${dp}g", $A) eq sprintf("%.${dp}g", $B);
  }

sub calculoImporteRenglonesFac { 

	my $forminput	= shift;
	my $facturaaux	= shift;

	my $importe_renglon	= 0.0;
	my $v_cantrenglones = $forminput->getfield('h_cantrenglones');
    $Std::Config::debugging_digikol->ShowOnDebug('Cantidad de renglones ' .  $v_cantrenglones .  " <br>");
    for ( my $x_registro=0; $x_registro< $v_cantrenglones; $x_registro++ ) {
			
		$Std::Config::debugging_digikol->ShowOnDebug('Valor Registro importe ' .  $forminput->getfield('importe_fact_' . $x_registro) .  " <br>");
		$Std::Config::debugging_digikol->ShowOnDebug('indice ' .  $x_registro .  " <br>");
        $importe_renglon = $importe_renglon + $forminput->getfield('importe_fact_' . $x_registro);
		
		$Std::Config::debugging_digikol->ShowOnDebug('Articulo ' .  $forminput->getfield('h_cod_articu_' . $x_registro) .  " <br>");
		$Std::Config::debugging_digikol->ShowOnDebug('OC ' .  $forminput->getfield('h_n_orden_co_' . $x_registro) .  " <br>");
		$Std::Config::debugging_digikol->ShowOnDebug('Renglon OC  ' .  $forminput->getfield('h_n_rengl_oc_' . $x_registro) .  " <br>");
		
		if ( $forminput->getfield('importe_fact_' . $x_registro) ){
			$facturaaux->addLine(
							$forminput->getfield('h_cod_articu_' . $x_registro) # $cod_articu
							, $forminput->getfield('importe_fact_' . $x_registro) # $importe
							, $forminput->getfield('h_n_orden_co_' . $x_registro)# $oc_nro
							, $forminput->getfield('h_n_rengl_oc_' . $x_registro)# $oc_rengl
							)
		}					
	}
		
	$Std::Config::debugging_digikol->ShowOnDebug('Importe total reglones en funcion (' .  $importe_renglon .  ") <br>");
	return ($importe_renglon, $facturaaux);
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

sub muestroInfoCabecera {

	my $camposform			= shift;
	my $operacionaux		= shift;
	my $proveedoraux		= shift;
	my $id_parada_input		= shift;
	my $id_linea_input		= shift;
	my $rec_linea_item		= shift;
	my $tipo_comprobante	= shift;
		
	# Cargo la operacion actual		
	$$camposform->{'nro_ext_operacion'}	= $operacionaux->getProperty('nro_ext_operacion');
	# Cargo información buque
	my $obj_buque	= Ope::Buque->new($conexionbd->conexion(),$operacionaux->getProperty('id_buque'));
			
	### Seteo imagen para el boton de Ayuda de Buques
	my $tagimghelp	= Std::HTMLObject->new();	
	$tagimghelp->setproperty('tipo','img');
	$tagimghelp->setproperty('name','img_help');
	$tagimghelp->setproperty('alt','Ver más información del Buque');
	my $atributos=undef;
	$atributos->{'height'}='20';
	$atributos->{'border'}='0';
	$tagimghelp->setproperty('src',$Std::Theme::botonhelp);
	$tagimghelp->setproperty('atributos',$atributos);

	my $linktag = Std::HTMLObject->new();	
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkinfobuque');
	$linktag->setproperty('href', "javascript:AbroPopupViewEntidad('buques','" . $operacionaux->getProperty('id_buque') . "');");
	$linktag->setproperty('content',$tagimghelp->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	$$camposform->{'buque'}	= $obj_buque->getProperty('nombre') . " - Coeficiente Fiscal: " . $obj_buque->getProperty('coeficiente_fiscal') . " " . $linktag->gethtml();;
		
	# Cargo Cliente
	my $obj_cliente 			= Ope::Cliente->new($conexionbd->conexion(),$operacionaux->getProperty('id_cliente'));
	$$camposform->{'cliente'}	= $obj_cliente->getProperty('descripcion');
	# Cargo Status operacion
	$$camposform->{'desc_estado_actual'}	= $operacionaux->getProperty('desc_estado_actual') . " (" . $operacionaux->getProperty('fecha_estado_actual') . ")";
	
	if ( $tipo_comprobante eq 'FAC')
	{
			#Obtengo los datos de la parada.
			my $rec_parada			= $operacionaux->GetDatosParada($action, $id_parada_input);	
			$$camposform->{'puerto'} = $rec_parada->{'desc_puerto'};
			#Cargo item y proveedor
			$$camposform->{'proveedor'} 	= $proveedoraux->getProperty('descripcion');
					
			my $articulo_aux		= Ope::Articulo->new($conexionbd->conexion(),$rec_linea_item->{'id_item'});
			$$camposform->{'item'} 	= $articulo_aux->getProperty('descripcion') . " (" . $rec_linea_item->{'id_item'} . ")";
					
			#Cargo OC y Renglon
			$$camposform->{'oc'} 		= $rec_linea_item->{'id_oc_tango'};
			$$camposform->{'renglon_oc'} = $rec_linea_item->{'id_linea_oc_tango'};
	}		

	return;
}

sub armoTablaRenglonesOc {

	my $obj_oc		= shift;
	my $linea_oc	= shift;
	
	my $listado_html = "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";

	#==== Header de la Columna oc
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_renglon');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Renglon');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Artículo
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_articulo');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Artículo');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Total
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_precio');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Total');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna importe de la factura
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_precio_fact');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Importe Factura');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	(my $arreglorenglones, my $cantrenglones) = $obj_oc->GetDatosLineaOC();
	my $tot_importe_pedido 	= 0;
	my $validaciones		= "";
	
	for (my $x_reng=0; $x_reng<$cantrenglones; $x_reng++)
	{
		$listado_html .= "<tr>\n";
		my $content="";
		my $txt_botonera=""; # Para armar el campo seleccion

		my $importe_pedido = $arreglorenglones->[$x_reng]{'CAN_PEDIDA'} * $arreglorenglones->[$x_reng]{'PRECIO'};
		#==== Acumulo Totalizadores
		$tot_importe_pedido += $importe_pedido;
					
		#==== Detalle de la Columna NRO RENGLON
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_' . $x_reng);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglorenglones->[$x_reng]{'N_ORDEN_CO'} . "." . $arreglorenglones->[$x_reng]{'N_RENGL_OC'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Campo tipocomp Oculto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','h_n_orden_co_' . $x_reng);
		$tag->setproperty('value',$arreglorenglones->[$x_reng]{'N_ORDEN_CO'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= $tag->gethtml();

		#==== Campo tipocomp Oculto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','h_n_rengl_oc_' . $x_reng);
		$tag->setproperty('value',$arreglorenglones->[$x_reng]{'N_RENGL_OC'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= $tag->gethtml();

		#==== Detalle de la Columna Nro Articulo
		my $obj_articulo = Ope::Articulo->new($obj_oc->{'CONEXION'});
		$obj_articulo->getDatosArticuloFromTango($arreglorenglones->[$x_reng]{'COD_ARTICU'});
		my $id_puerto = $obj_oc->GetPuertoLineaOC($arreglorenglones->[$x_reng]{'N_RENGL_OC'});
		my $content="";
		$content=$obj_articulo->getProperty('descripcion') . " (" . $id_puerto . ") ";
		
		my $existe_fact = $obj_oc->GetDatosLineaOC_confact($arreglorenglones->[$x_reng]{'N_RENGL_OC'});
		$Std::Config::debugging_digikol->ShowOnDebug("Existe? : " . $existe_fact . "<br>");
		if ( $existe_fact eq 'Y')
		{	
			my $tagimghelp	= Std::HTMLObject->new();	
			$tagimghelp->setproperty('tipo','img');
			$tagimghelp->setproperty('name','img_help_fact' . $x_reng);
			$tagimghelp->setproperty('alt','Ver más información de las Facturas');
			my $atributos=undef;
			$atributos->{'height'}='16';
			$atributos->{'border'}='0';
			$tagimghelp->setproperty('src',$Std::Theme::botonhelp);
			$tagimghelp->setproperty('atributos',$atributos);
	
			my $linktag = Std::HTMLObject->new();	
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkinfooc' . $x_reng);
			$linktag->setproperty('href', "javascript:abroventana('" . $Ope::Config::cgiliscomprobantes . "?action=viewlinea&tipo=popup&tipocomp=OC&nro=" . $arreglorenglones->[$x_reng]{'N_ORDEN_CO'} . "&linea=" . $arreglorenglones->[$x_reng]{'N_RENGL_OC'} . "');");
			$linktag->setproperty('content',$tagimghelp->gethtml());
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);
			$content .= " " . $linktag->gethtml();
		}

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','cod_articu_' . $x_reng);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Campo tipocomp Oculto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','h_cod_articu_' . $x_reng);
		$tag->setproperty('value',$arreglorenglones->[$x_reng]{'COD_ARTICU'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.= $tag->gethtml();

	
		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($importe_pedido);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe' . $x_reng);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle Cargar importe factura al renglon
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','text');
		$tag->setproperty('name','importe_fact_' . $x_reng);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('value','');
		my $atributos=undef;
		$atributos->{'size'}='13';
		$atributos->{'maxlength'}='13';
		$tag->setproperty('atributos',$atributos);
		$tag->setproperty('validacion','decimal');
		$tag->setproperty('nulos','N');
		$validaciones.= $tag->getvalidacionsubmit();
		$listado_html .= "<td>\n" ; 
        $listado_html.=$tag->gethtml();
        $listado_html .= "</td>\n" ; 
		$listado_html .= "</tr>\n";

	}
	$listado_html .= "</tr>\n";
	#==== Campo tipocomp Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_cantrenglones');
	$tag->setproperty('value', $cantrenglones);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml();
		
	$listado_html .= "</tr>\n" ; 
	$listado_html .= "<tr>\n";

	## Agrego linea final
	
	#====  Pie de la Columna Renglon
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_renglon');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
	$tag->setproperty('content','');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
#	$listado_html.=$tag->gethtml();

	#====  Pie de la Columna Descuento Invisible
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','fin_articulo');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
	$tag->setproperty('content','');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
#	$listado_html.=$tag->gethtml();
	
	#==== Boton Check
   	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','button');
	$tag->setproperty('name','boton_sum_tot');
	$tag->setproperty('value','Calcular Total');
	my $atributos=undef;
	$atributos->{'onclick'} ='sum_importes(this);';
	$tag->setproperty('atributos',$atributos);
	$listado_html .= "<td colspan=\"3\"><div align=\"right\">\n" ; 
	$listado_html.= $tag->gethtml();
	$listado_html .= "</div></td>\n" ;
	
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','text');
	$tag->setproperty('name','importe_factura_ingresado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
	$tag->setproperty('value', '');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html .= "<td>\n" ; 
	$listado_html.=$tag->gethtml();
	$listado_html .= "</td>\n" ; 

	
	$listado_html .= "</table>\n" ;
	return $listado_html;
}

sub armoComboTipoMoneda{
	my $mon_cte	     	= shift;
	my $tipo_selected	= shift;
	
	if (!$tipo_selected)
		{$tipo_selected = '0';}
		
	my $combotipomoneda	= Std::ComboOpciones->new($mon_cte,$tipo_selected);
	
	$combotipomoneda->addopcion('0'   ,'DOLARES');
	$combotipomoneda->addopcion('1'  ,'PESOS');
	
	return $combotipomoneda;
}
