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
use Ope::Cliente;
use Ope::Buque;
use Ope::Operacion;
use Ope::Sucursal;
use Ope::Calculos;
use Std::HTMLObject;
use Ope::OpeListado;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="cambiarestados";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_operacion_input	= $param->getparam("id");
my $action				= $param->getparam("action");

my $forminput	= Std::Forms->new();

if ( !$action)
{
	$action = 'cambio';
}

$Std::Config::debugging_digikol->ShowOnDebug('Action -> ' . $action . '<br>');
# Valido permisos


if (!tienePermisos($permisos, $action )) { 
	# No tiene Permisos...
	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	 
	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Cotización de Operaciones');
	$mensaje->setcuerpo("<br> Usted no tiene permisos para realizar esta acción. <br> ");
	$mensaje->mostrar();

}




my $txt_errores = "";



($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);
$Std::Config::debugging_digikol->ShowOnDebug('Action -> ' . $action . '<br>');
$Std::Config::debugging_digikol->ShowOnDebug('txt_errores -> ' . $txt_errores . '<br>');


&PresentoPantalla($action, $txt_errores);
	
exit 1;


sub tienePermisos () {
	my $permisos	    = shift;
	my $action	        = shift;

	my $tienePermiso = 0;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Action -> ' . $action . '<br>');

	if ($action eq 'proformar' or $action eq 'prenominar' or $action eq 'nominar' or $action eq 'generaroc') # Nueva cotizacion
	{
		$tienePermiso = $permisos->tienepermiso('alta');
	} elsif ($action eq 'presubmitted' or $action eq 'submitted' ) {
	    $Std::Config::debugging_digikol->ShowOnDebug( 'Tengo permisos de modificación....');
		$tienePermiso = $permisos->tienepermiso('especial1');
	}elsif ($action eq 'precerrar' or $action eq 'cerrar' ) {
	    $Std::Config::debugging_digikol->ShowOnDebug( 'Tengo permisos de modificación....');
		$tienePermiso = $permisos->tienepermiso('especial3');	
	} elsif ($action eq 'cambio-estado' or $action eq 'cambioaoc' or $action eq 'cambio') {
	    $Std::Config::debugging_digikol->ShowOnDebug( 'Tengo permisos especiales....');
		$tienePermiso = $permisos->tienepermiso('especial2');
	} elsif ($action eq 'descartar') {
		$tienePermiso = $permisos->tienepermiso('baja');
	} elsif ($action eq 'blank') {	
		$tienePermiso = 1;
	}
	return $tienePermiso ;
	
}

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";

	if ($action eq "proformar")
		{			
			my $operacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			$operacion->setProperty('usuario_isa', $usuario->getProperty('id_usuario'));
			my $errores.=$operacion->Proformar();

			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al proformar la operación:<br><br>" . $errores;
				 $pantalla .= "<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";
				}
			else
				{$pantalla = "La Operación se ha proformado exitosamente.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";}
		}
	elsif ($action eq "prenominar")
		{
			my $camposform;
			my $validaciones="";

			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			
			
			my $tempform = Std::Template->new();
			$tempform->setruta($Ope::Config::formnominar);
			$tempform->setheaderhtml(0);


			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'tabla'}			= "";

			if (!$txt_errores)
				{
					#$forminput->setfield('nro_ext_operacion',	$cotizacion->getNextNumeroExterno());
					$forminput->setfield('nro_ext_operacion',	'');
					$forminput->setfield('genera',	    'S');
				}

			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$cotizacion->getProperty('id_sucursal'));
			$camposform->{'id_operacion'}	= $cotizacion->getProperty('id_operacion');
			$camposform->{'id_sucursal'}	= $sucursal_aux->getProperty('nombre_sucursal');

			my $obj_buque	= Ope::Buque->new($conexionbd->conexion(),$cotizacion->getProperty('id_buque'));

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
			
			my $linkref ="";
			if ( $cotizacion->getProperty('id_buque') eq 0 )
			{
				$obj_buque->getDatosBuqueCotizacion($cotizacion->getProperty('id_operacion'));
				$linkref ="javascript:abroventana('" . $Ope::Config::cgicotizar . 
																		"?action=view_buque_op&tipo=popup&id=" . 
																		$cotizacion->getProperty('id_operacion') .  "');";
			} else {
				$linkref ="javascript:AbroPopupViewEntidad('buques','" . $cotizacion->getProperty('id_buque') . "');";
			}

			my $linktag = Std::HTMLObject->new();	
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkinfobuque');
			$linktag->setproperty('href', $linkref);
			$linktag->setproperty('content',$tagimghelp->gethtml());
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);

			$camposform->{'buque'}	= $obj_buque->getProperty('nombre') . " - Coeficiente Fiscal: " . $obj_buque->getProperty('coeficiente_fiscal') . " " . $linktag->gethtml();;
			
			my $obj_cliente 	= Ope::Cliente->new($conexionbd->conexion(),$cotizacion->getProperty('id_sucursal'), $cotizacion->getProperty('id_cliente'));
			$camposform->{'cliente'}	= $obj_cliente->getProperty('descripcion');
			
			if ( $cotizacion->getProperty('id_buque') eq 0 )
			{
				### Habilito el combo de buque
				$camposform->{'titulo_buque'}	= " Seleccione un buque:";
				my $v_combo_buques 		= Std::ComboTabla->new($conexionbd->conexion(),
											'buque_nuevo', 'isa_buques' , 
											'id_buque', 'nombre', '','','');
				$camposform->{'buque_nuevo'}	= $v_combo_buques->gethtml('Y');
			}else {
				$camposform->{'titulo_buque'}	= "";
				$camposform->{'buque_nuevo'}	= "";
			
			}
			
			if ( $cotizacion->getProperty('id_cliente') eq $Ope::Config::cliente_generico_ar)
			{
			
				### Habilito el combo de buque
				$camposform->{'titulo_cliente'}	= " Seleccione un Cliente:";
				my $v_combo_cliente 		= Std::ComboTabla->new($conexionbd->conexion(),
											'cliente_nuevo', $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaclientes ,  $Tango::Config::campo_id_cliente
											, $Tango::Config::campo_desc_cliente_solo);
											
				 # Std::ComboTabla->new($conexionbd->conexion(),'cliente', $tabla . $Tango::Config::tablaclientes , $Tango::Config::campo_id_cliente , 
																										# $Tango::Config::campo_desc_cliente_solo,
																										# $forminput->getfield('cliente'));							
				$camposform->{'cliente_nuevo'}	= $v_combo_cliente->gethtml();
			}else {
				$camposform->{'titulo_cliente'}	= "";
				$camposform->{'cliente_nuevo'}	= "";
			
			}
			
			#==== Generar Ordenes de Compra
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','checkbox');
			$campoaux->setproperty('name','genera');
			$campoaux->setproperty('value','S');
			my $atributos=undef;

			if ($forminput->getfield('genera') eq "S")
				{$campoaux->setproperty('checked',1);}
				
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'genera'}	= $campoaux->gethtml();

			$camposform->{'txt_errores'}	= $txt_errores;

			#==== Campo idsucursal hidden
			my $campoauxh = Std::HTMLObject->new();	
			$campoauxh->setproperty('tipo','hidden');
			$campoauxh->setproperty('name','h_id_sucursal');
			$campoauxh->setproperty('value', $cotizacion->getProperty('id_sucursal'));
			my $atributos=undef;
			$campoauxh->setproperty('atributos',$atributos);
			
			#==== Campo Nro Externo Operación
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nro_ext_operacion');
			$campoaux->setproperty('value',$forminput->getfield('nro_ext_operacion'));
			my $atributos=undef;
			$atributos->{'size'}='6';
			$atributos->{'maxlength'}='6';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			##$campoaux->setproperty('validacion','operacion');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'nro_ext_operacion'} 	= $campoaux->gethtml() . '' . $campoauxh->gethtml();
			
			#==== Campo tipo_buque Oculto
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','h_id_buque');
			$tag->setproperty('value',$cotizacion->getProperty('id_buque'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			
			#==== Campo tipo_buque Oculto
			my $tag1 = Std::HTMLObject->new();	
			$tag1->setproperty('tipo','hidden');
			$tag1->setproperty('name','h_id_cliente');
			$tag1->setproperty('value',$cotizacion->getProperty('id_cliente'));
			my $atributos=undef;
			$tag1->setproperty('atributos',$atributos);
			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Nominar');
			$camposform->{'boton'} 	= $campoaux->gethtml() . " " . $tag->gethtml() . " " . $tag1->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgicambiarestado . "?action=nominar&id=" . $id_operacion_input;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
					
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "presubmitted")
		{
			my $camposform;
			my $validaciones="";

			my $tempform = Std::Template->new();
			$tempform->setruta($Ope::Config::formsubmitted);
			$tempform->setheaderhtml(0);

			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			
			$camposform->{'txt_errores'}	= $txt_errores;
			
			$camposform->{'nro_ext_operacion'}	= $cotizacion->getProperty('nro_ext_operacion');

			my $obj_buque	= Ope::Buque->new($conexionbd->conexion(),$cotizacion->getProperty('id_buque'));

			$camposform->{'buque'}	= $obj_buque->getProperty('nombre') ;
			
			my $obj_cliente 	= Ope::Cliente->new($conexionbd->conexion(),
										$cotizacion->getProperty('id_sucursal'),
										$cotizacion->getProperty('id_cliente'));
			$camposform->{'cliente'}	= $obj_cliente->getProperty('descripcion');

			#==== Campo Fecha DA Sent
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_da');
			$campoaux->setproperty('value',$cotizacion->getProperty('fecha_da_sent'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_da'}	= $campoaux->gethtml();
			
			#==== Campo nro de courier
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','courier');
			$campoaux->setproperty('value',$cotizacion->getProperty('nro_courier'));
			my $atributos=undef;
			$atributos->{'size'}='14';
			$atributos->{'maxlength'}='12';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','natural');
			$campoaux->setproperty('nulos','N');
			$camposform->{'courier'} 	= $campoaux->gethtml();
			
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Submitted');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgicambiarestado . "?action=submitted&id=" . $id_operacion_input;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
					
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}		
	elsif ($action eq "submitted")
		{			
			my $operacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			$operacion->setProperty('usuario_isa', $usuario->getProperty('id_usuario'));
			my $errores.=$operacion->Submitted($forminput->getfield('fecha_da'), $forminput->getfield('courier'));

			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al submitir la operación:<br><br>" . $errores;
				 $pantalla .= "<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";
				}
			else
				{
					### Incorporo llamada para mandar mail....
					my $opelistaux	= Ope::OpeListado->new($conexionbd->conexion(), $operacion->getProperty('id_operacion'));
					$opelistaux->ArmoArchivos();
					
					$pantalla = "Operación submitted exitosamente.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";							
					
				}
		}
	elsif ($action eq "cambio-estado")
		{
			my $camposform;
			my $validaciones="";
			
			$Std::Config::debugging_digikol->ShowOnDebug('En cambio-estado. Operacion =>>>>' . $id_operacion_input . ' <br>');
			
			if ( !$id_operacion_input)
				{ $id_operacion_input = $forminput->getfield('id_operacion');}

			my $tempform = Std::Template->new();
			$tempform->setruta($Ope::Config::formscambioestado);
			$tempform->setheaderhtml(0);

			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			
			$camposform->{'txt_errores'}	= "";
			
			$camposform->{'nro_ext_operacion'}	= $cotizacion->getProperty('nro_ext_operacion');

			my $obj_buque	= Ope::Buque->new($conexionbd->conexion(),$cotizacion->getProperty('id_buque'));

			$camposform->{'buque'}	= $obj_buque->getProperty('nombre') ;
			
			my $obj_cliente 	= Ope::Cliente->new($conexionbd->conexion(),
										$cotizacion->getProperty('id_sucursal'),
										$cotizacion->getProperty('id_cliente'));
			$camposform->{'cliente'}			= $obj_cliente->getProperty('descripcion');
			
			$Std::Config::debugging_digikol->ShowOnDebug('En cambio-estado. Cliente =>>>>' . $obj_cliente->getProperty('descripcion') . ' <br>');
			
			$camposform->{'estado_actual'}		= $cotizacion->getProperty('desc_estado_actual');
			
			$Std::Config::debugging_digikol->ShowOnDebug('En cambio-estado. Estado =>>>>' .  $cotizacion->getProperty('desc_estado_actual') . ' <br>');
			
			$camposform->{'tabla_evolucion'}	= $cotizacion->getTablaEvolucion();
			
			$Std::Config::debugging_digikol->ShowOnDebug('En cambio-estado. Evolucion =>>>>' .  $cotizacion->getTablaEvolucion() . ' <br>');
			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
						
			if (  $cotizacion->getProperty('id_estado_actual') eq 'CE')
			{
				## Vuelvo a submitted
				$Std::Config::debugging_digikol->ShowOnDebug('En cambio-estado. Estado =>>>>Cerrado <br>');
				$campoaux->setproperty('value','Volver a Submitted');
				$camposform->{'action_form'}	= $Ope::Config::cgicambiarestado . "?action=presubmitted&id=" . $id_operacion_input;
				$camposform->{'boton'} 	= $campoaux->gethtml();
				
			
				
			} elsif (  $cotizacion->getProperty('id_estado_actual') eq 'SB')
			{
				$Std::Config::debugging_digikol->ShowOnDebug('En cambio-estado. Estado =>>>>Submitted <br>');
				## Vuelvo a submitted
				$campoaux->setproperty('value','Volver a OC emitidas');
				$camposform->{'action_form'}	= $Ope::Config::cgicambiarestado . "?action=cambioaoc&id=" . $id_operacion_input;
				$camposform->{'boton'} 	= $campoaux->gethtml();
			} else {
					
					$Std::Config::debugging_digikol->ShowOnDebug('En cambio-estado. Estado =>>>>Otro <br>');
			 
					$camposform->{'txt_errores'}	.= " Desde este programa no es posible cambiar a otro estado. ";
					$camposform->{'boton'} 			 =   "";
					
			}
						
			$Std::Config::debugging_digikol->ShowOnDebug('Termino estado');
			$Std::Config::debugging_digikol->ShowOnDebug('En cambio-estado. Action Form  =>>>>' . $camposform->{'action_form'}  . '<br>');
					
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	if ($action eq "cambio")
		{
		    # -- --------------------------------------
            # -- buscar : Acción de Selección de la operación a preliquidar
            # -- --------------------------------------
    
			my $tempform = Std::Template->new();

			$tempform->setruta($Ope::Config::formscambioestado1);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			
			my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());
					
			#==== Tipo de Comprobante
			my $v_combo_operacion		    = $operacionaux->ArmoComboOperacionesUlt();
			$camposform->{'id_operacion'}	= $v_combo_operacion->gethtml('Y', '', 'value', 'asc');

            

			#==== Boton Submit
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Cambiar Estado');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Ope::Config::cgicambiarestado . "?action=cambio-estado";

			#my $campoaux = Std::HTMLObject->new();
			#$camposform->{'validaciones'}	=  $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "cambioaoc")
		{			
			my $operacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			$operacion->setProperty('usuario_isa', $usuario->getProperty('id_usuario'));
			my $errores.=$operacion->CambioEstadoOc();

			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al volver la operación a OC emitidas:<br><br>" . $errores;
				 $pantalla .= "<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";
				}
			else
				{
					$pantalla = " Cambio de estado exitoso.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";							
					
				}	
		}	
	elsif ($action eq "precerrar")
		{
			my $camposform;
			my $validaciones="";

			my $tempform = Std::Template->new();
			$tempform->setruta($Ope::Config::formcerrada);
			$tempform->setheaderhtml(0);

			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			
			$camposform->{'txt_errores'}	= $txt_errores;
			
			$camposform->{'nro_ext_operacion'}	= $cotizacion->getProperty('nro_ext_operacion');

			my $obj_buque	= Ope::Buque->new($conexionbd->conexion(),$cotizacion->getProperty('id_buque'));

			$camposform->{'buque'}	= $obj_buque->getProperty('nombre') ;
			
			my $obj_cliente 	= Ope::Cliente->new($conexionbd->conexion(),
										$cotizacion->getProperty('id_sucursal'),
										$cotizacion->getProperty('id_cliente'));
			$camposform->{'cliente'}	= $obj_cliente->getProperty('descripcion');

						
			#==== Campo nro de profit
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','profit');
			$campoaux->setproperty('value',$forminput->getfield('profit'));
			my $atributos=undef;
			$atributos->{'size'}='14';
			$atributos->{'maxlength'}='12';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal_negpos');
			$campoaux->setproperty('nulos','N');
			$camposform->{'profit'} 	= $campoaux->gethtml();
			
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Cerrar');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgicambiarestado . "?action=cerrar&id=" . $id_operacion_input;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'CERRAR');
					
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}		
	elsif ($action eq "cerrar")
		{			
			my $operacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			$operacion->setProperty('usuario_isa', $usuario->getProperty('id_usuario'));
			my $errores.=$operacion->Cerrar( $forminput->getfield('profit'));

			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al cerrar la operación:<br><br>" . $errores;
				 $pantalla .= "<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";
				}
			else
				{
					$pantalla = "Operación Cerrada exitosamente.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";							
					
				}
		}	
	elsif ($action eq "nominar")
		{			
			my $operacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			$Std::Config::debugging_digikol->ShowOnDebug('Nominar--h_id_cliente : >' .  $forminput->getfield('h_id_cliente') . 'x' );
			$Std::Config::debugging_digikol->ShowOnDebug('Nominar--cliente_nuevo : >' .  $forminput->getfield('cliente_nuevo') . 'x' );
			$operacion->setProperty('usuario_isa', $usuario->getProperty('id_usuario'));
			my $errores = "";
			if ($forminput->getfield('cliente_nuevo')){
			
				##A la funcion checkReglaCliente le paso 1, que es el id del acuerdo cofco
				my $cofco = &checkReglaCliente(1, $forminput->getfield('cliente_nuevo'));
				
				if ($cofco){
					$operacion->setProperty('cofco', $cofco);
				}
			}

			if ( $forminput->getfield('h_id_buque') eq 0 || $forminput->getfield('h_id_cliente') eq $Ope::Config::cliente_generico_ar )
			{ 
				if ( $forminput->getfield('h_id_buque') eq 0 )
					{$operacion->setProperty('id_buque', $forminput->getfield('buque_nuevo'));}
					
				if ( $forminput->getfield('h_id_cliente') eq  $Ope::Config::cliente_generico_ar )
				{
					if ( $forminput->getfield('cliente_nuevo') ne 	$Ope::Config::cliente_generico_ar )
					{
						$operacion->setProperty('id_cliente', $forminput->getfield('cliente_nuevo'));
					}else {
						$errores = "No se puede nominar con el cliente genérico!!. Seleccione otro. ";
					}	
				}
				if ( !$errores)	
					{$operacion->actualizoCabeceraCotizacionNominacion('S'); }
								
			}
				
			if ( !$errores)	
			{
				$errores.=$operacion->Nominar($forminput->getfield('nro_ext_operacion'));
			}
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al nominar la operación:<br><br>" . $errores;
				 $pantalla .= "<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";
				}
			else
				{
					if ($forminput->getfield('genera') eq "S")
						{										
						   $operacion->getEstadoActualOperacion();
						   $pantalla = "La Operación se ha nominado exitosamente.<br><br>";

							my $errores.=$operacion->GenerarOC();
							if ($errores)
								{
								 $pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al generar las órdenes de compra:<br><br>" . $errores;
								 $pantalla .= "<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";
								}
							else
								{$pantalla .= "Las Ordenes de Compra se han generado exitósamente.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";}
						}
					else
						{$pantalla = "La Operación se ha nominado exitosamente.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";}							
				}
		}	
	elsif ($action eq "descartar")	
		{			
			my $operacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			$operacion->setProperty('usuario_isa', $usuario->getProperty('id_usuario'));
			my $errores.=$operacion->Descartar();

			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al descartar la operación:<br><br>" . $errores;
				 $pantalla .= "<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";
				}
			else
				{$pantalla = "La Operación se ha descartado exitosamente.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";}
		}
	elsif ($action eq "generaroc")
		{			
			my $operacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			$operacion->setProperty('usuario_isa', $usuario->getProperty('id_usuario'));
			my $errores.=$operacion->GenerarOC();

			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al generar las órdenes de compra:<br><br>" . $errores;
				 $pantalla .= "<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";
				}
			else
				{$pantalla = "Las Ordenes de Compra se han generado exitósamente.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";}
		}
	#else
	#	{$pantalla = "Para continuar seleccione una Operación haciendo <a href=\"" . $Ope::Config::cgilisoperaciones . "\">Click Aquí</a>.";}
		
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Cambio de Estado de Operaciones');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}

sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;

	my $txt_errores="";
	
	if ($nextaction eq "proformar")
		{
		 $nextaction = 'proformar';
		 return $action, $txt_errores;
		}

	if ($nextaction eq "nominar")
		{

			 if (!($forminput->getfield('nro_ext_operacion')))
			 	{
				 $txt_errores .= "Debe ingresar el Nro de la Operación.<br>\n";
				 $nextaction = 'prenominar';

				 return $action, $txt_errores;
			 	}
			 if (($forminput->getfield('h_id_buque') eq 0 ))
			 	{
					if (!$forminput->getfield('buque_nuevo'))
					{
						$Std::Config::debugging_digikol->ShowOnDebug('Nominar--buque_nuevo en if 2  : >' . $forminput->getfield('buque_nuevo') . 'x' );
						$txt_errores .= "No se puede nominar una operación sin buque. Asigne un buque.<br>\n";
						$nextaction = 'prenominar';
						$Std::Config::debugging_digikol->ShowOnDebug('txt_errores  : >' . $txt_errores );
						##return $action, $txt_errores;
					}	
			 	}

			if ( $forminput->getfield('h_id_cliente') eq $Ope::Config::cliente_generico_ar)
			 	{
					if (!$forminput->getfield('cliente_nuevo'))
					{
						$Std::Config::debugging_digikol->ShowOnDebug('Nominar--buque_nuevo en if 2  : >' . $forminput->getfield('cliente_nuevo') . 'x' );
						$txt_errores .= " No se puede nominar una operación sin cliente. Asigne un cliente  <br>\n";
						$nextaction = 'prenominar';
					}	
				 ##return $action, $txt_errores;
			 	}			
				
			#=== Cargo el Array de Puertos
			my $query= Std::Query->new($conexiondb);
			my $registro=$query->queryrecord("SELECT * FROM isa_operaciones_cab WHERE nro_ext_operacion = '" . $forminput->getfield('nro_ext_operacion') . "' ");		
			##my $registro=$query->queryrecord("SELECT * FROM isa_operaciones_cab WHERE nro_ext_operacion = '" . $forminput->getfield('nro_ext_operacion') 
				##			  . "' and id_sucursal = " . $forminput->getfield('h_id_sucursal')) ;		

			if ($registro->{'nro_ext_operacion'})
			 	{
				 $txt_errores .= "Ya existe una Operación con el Nro " . $registro->{'nro_ext_operacion'} . "<br>\n";
				 $nextaction = 'prenominar';

				 ##return $action, $txt_errores;
			 	}
			

		}

   return $nextaction, $txt_errores;
}

sub checkReglaCliente() {
	my $id_regla	= shift;
	my $id_cliente	= shift;
		
	my $query	= Std::Query->new($conexionbd->conexion());
	
	my $queryst="";
	$queryst.=" SELECT 'O' as existe ";
	$queryst.=" FROM  isa_ac_clientes" ;
	$queryst.=" WHERE id_regla 					= '" . $id_regla . "' ";
	$queryst.=" AND id_cliente 					= '" . $id_cliente . "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('regla comercial/cliente existe ---> ' . $queryst . ' <br>');
	my $query_rec = $query->queryrecord($queryst);
	
	return $query_rec->{'existe'};

}
1;