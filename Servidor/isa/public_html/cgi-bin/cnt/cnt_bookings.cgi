#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Hora;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Cnt::Config;
use Cnt::Booking;
use Cnt::Container;
use Std::HTMLObject;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="bookings";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $booking_input		= $param->getparam("id");
my $action				= $param->getparam("action");


if (!($action))
	{$action = "alta";}
	
if (!tienePermisos($permisos, $action, $booking_input)) { 
	# No tiene Permisos...
	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	 
	 
	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Bookings');
	$mensaje->setcuerpo("<br> Usted no tiene permisos para realizar esta acción. <br> ");
	$mensaje->mostrar();

}
	
					
# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);

&PresentoPantalla($action, $txt_errores);
	
exit 1;

# -- --------------------------------------
# -- Funciones
# -- --------------------------------------

sub tienePermisos () {
	my $permisos	    = shift;
	my $action	        = shift;
	my $booking    = shift;
	
	my $tienePermiso = 0;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Action -> ' . $action . '<br>');

	if ((($action eq 'alta' or $action eq 'add' ) and $booking eq "") # Nuevo contenedor
	    )
	{
		$tienePermiso = $permisos->tienepermiso('alta');
	} elsif ((($action eq 'edit' or $action eq 'update' ) and $booking ne "") 
	   ) {
	    $Std::Config::debugging_digikol->ShowOnDebug( 'Tengo permisos de modificación....');
		$tienePermiso = $permisos->tienepermiso('modificacion');
	} elsif ($action eq 'view') {
		$tienePermiso = $permisos->tienepermiso('consulta');
	} elsif ($action eq 'delete' ) {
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

	if ($action eq "alta")
		{
		    # -- --------------------------------------
            # -- Nuevo Contenedor
            # -- --------------------------------------

			my $tempform = Std::Template->new();
			
			$tempform->setruta($Cnt::Config::formabmbookings);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'botonera'}	= "";
			
			#==== Campo Booking
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','booking');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='12';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'booking'}	= $campoaux->gethtml();
			
			#==== Campo viaje
			my $v_combo_viajes				= &armoComboViajes('id_viaje');
			$camposform->{'id_viaje'}      =  $v_combo_viajes->gethtml('Y');
			
			#==== Campo shipper
			my $v_combo_depot 		=  Std::ComboTabla->new($conexionbd->conexion(),'id_client', 'cnt_clients', 'id_client', 'descripcion', $forminput->getfield('id_client'),'','');
			$camposform->{'id_client'}	= $v_combo_depot->gethtml('N');
			
			#==== Campo trader
			my $v_combo_trader 		=  Std::ComboTabla->new($conexionbd->conexion(),'id_trader', 'cnt_clients', 'id_client', 'descripcion', $forminput->getfield('id_trader'),'','');
			$camposform->{'id_trader'}	= $v_combo_trader->gethtml('N');
			
			#==== Campo Booking armador
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','booking_ext');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='25';
			$atributos->{'maxlength'}='25';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'booking_ext'}	= $campoaux->gethtml();
			
			#==== Cantidad de contenedores
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','cant_containers');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='4';
			$atributos->{'maxlength'}='4';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'cant_containers'}	= $campoaux->gethtml();
			
			#==== Campo Booking
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','content_descrip');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'content_descrip'}	= $campoaux->gethtml();
			
			
			#==== Campo type_code
			my $containeraux = Cnt::Container->new($conexionbd->conexion());
			my $v_combo_id_type 		= $containeraux->armocomboTipoContenedor('type_code',$forminput->getfield('type_code'));
			$camposform->{'type_code'}	= $v_combo_id_type->gethtml();
			
			#==== Campo cargo
			my $v_combo_cargo 			= $containeraux->armocomboCargaContenedor('cargo_code',$forminput->getfield('cargo_code'));
			$camposform->{'cargo_code'}	= $v_combo_cargo->gethtml();
			
			$camposform->{'tabla_cont'} = "";
			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Crear Booking');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Cnt::Config::cgibookings . "?action=add";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "edit")
		{
			my $camposform;
			my $validaciones="";
			
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Cnt::Config::formabmbookings);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			my $bookingaux = Cnt::Booking->new($conexionbd->conexion(), $booking_input);

			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'botonera'} = $bookingaux->getBotonera('GRANDE');

			#==== Campo ID booking
			$camposform->{'booking'}	= $booking_input;
			
			#==== Campo ID shipper
			my $v_combo_cliente 		=  Std::ComboTabla->new($conexionbd->conexion(),'id_client', 'cnt_clients', 'id_client', 'descripcion', $bookingaux->getProperty('id_client'),'','');
			$camposform->{'id_client'}	= $v_combo_cliente->gethtml('N');
			
			#==== Campo ID trader
			my $v_combo_trader 			=  Std::ComboTabla->new($conexionbd->conexion(),'id_trader', 'cnt_clients', 'id_client', 'descripcion', $bookingaux->getProperty('id_trader'),'','');
			$camposform->{'id_trader'}	= $v_combo_trader->gethtml('N');
			
			#==== Cantidad de contenedores
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','cant_containers');
			$campoaux->setproperty('value',$bookingaux->getProperty('cant_containers'));
			my $atributos=undef;
			$atributos->{'size'}='4';
			$atributos->{'maxlength'}='4';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'cant_containers'}	= $campoaux->gethtml();
			
			
			#==== Campo content_descrip
			$Std::Config::debugging_digikol->ShowOnDebug('content_descrip ' . $bookingaux->getProperty('content_descrip') . ' <br>');
			
			my $content_descrip=$bookingaux->getProperty('content_descrip');
			$content_descrip =~ s/<br>/\n/ig;
			$content_descrip =~ s/,/ /ig;
			$Std::Config::debugging_digikol->ShowOnDebug('content_descrip ' . $content_descrip . ' <br>');
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','content_descrip');
			$campoaux->setproperty('value',$content_descrip);
			my $atributos=undef;
			$atributos->{'cols'}='50';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'content_descrip'}	= $campoaux->gethtml();
			
			#==== Campo type_code
			my $containeraux = Cnt::Container->new($conexionbd->conexion());
			my $v_combo_id_type 		= $containeraux->armocomboTipoContenedor('type_code',$bookingaux->getProperty('type_code'));
			$camposform->{'type_code'}	= $v_combo_id_type->gethtml();
			
			#==== Campo cargo
			my $v_combo_cargo 			= $containeraux->armocomboCargaContenedor('cargo_code',$bookingaux->getProperty('cargo_code'));
			$camposform->{'cargo_code'}	= $v_combo_cargo->gethtml();
						
			#==== Campo Booking armador
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','booking_ext');
			$campoaux->setproperty('value',$bookingaux->getProperty('booking_externo'));
			my $atributos=undef;
			$atributos->{'size'}='25';
			$atributos->{'maxlength'}='25';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'booking_ext'}	= $campoaux->gethtml();
			
			$camposform->{'tabla_cont'}	= $bookingaux->obtengoContenedores();
			
			my $v_combo_viaje 			= &armoComboViajes('id_viaje', $bookingaux->getProperty( 'id_viaje'));
			$camposform->{'id_viaje'}	= $v_combo_viaje->gethtml('Y');
				
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Actualizar Booking');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Cnt::Config::cgibookings . "?action=update&id=" . $booking_input;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
					
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
	
	}elsif ($action eq "update") {	
		{			
			#Actualizo datos de cabecera
			my $bookingaux = Cnt::Booking->new($conexionbd->conexion(), $booking_input);

			
			$bookingaux->setProperty('id_client',		$forminput->getfield('id_client'));
			$bookingaux->setProperty('id_trader',		$forminput->getfield('id_trader'));
			$bookingaux->setProperty('id_viaje',		$forminput->getfield('id_viaje'));
			$bookingaux->setProperty('cant_containers',	$forminput->getfield('cant_containers'));
			$bookingaux->setProperty('type_code',		$forminput->getfield('type_code'));
			$bookingaux->setProperty('cargo_code',		$forminput->getfield('cargo_code'));
			$bookingaux->setProperty('booking_externo',	$forminput->getfield('booking_ext'));
			$bookingaux->setProperty('content_descrip',	$forminput->getfield('content_descrip'));
			
			my $errores="";
			$errores.=$bookingaux->updateBooking();
											   										
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al actualizar la reserva:<br><br>" . $errores;
				 $pantalla .= "<br><br><a href=\"" . $Cnt::Config::cgibookings . "?action=view&id=" . $bookingaux->getProperty('booking') . "\">Click Aquí</a> para volver a la reserva";
				}
			else
				{$pantalla = "La reserva se ha actualizado exitosamente.<br><br><a href=\"" . $Cnt::Config::cgibookings . "?action=view&id=" . $bookingaux->getProperty('booking') . "\">Click Aquí</a> para volver a la reserva";}											   											   
		}
	
	}elsif ($action eq "delete")
		{			
			#Elimino la Parada
			my $errores = "";
			my $bookingaux	= Cnt::Booking->new($conexionbd->conexion(),$booking_input);
			if ( $bookingaux->cantidadBooking() > 0 ){
				$errores .= " No se puede eliminar el booking porque ya contenedores asociados a esta reserva ";
			}else{
				$errores = $bookingaux->eliminoBooking();
			}	
											   			
			if ( $errores ) {
				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores querer borrar el booking:<br><br>" . $errores;
			}else{			
				$pantalla = "El booking se ha eliminado exitosamente.<br><br><a href=\"" . $Cnt::Config::cgilisbookings ."\">Click Aquí</a> para volver al listado de bookings";
			}
	}elsif ($action eq "view") {
			# -- --------------------------------------
            # -- Nuevo Contenedor
            # -- --------------------------------------

			my $tempform = Std::Template->new();
			
			$tempform->setruta($Cnt::Config::formabmbookings);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			my $bookingaux = Cnt::Booking->new($conexionbd->conexion(), $booking_input);

			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'botonera'} = $bookingaux->getBotonera('GRANDE');

			$camposform->{'booking'}			= $bookingaux->getProperty( 'booking');
			# Campo shipper
			my $v_combo_cliente 		=  Std::ComboTabla->new($conexionbd->conexion(),'id_client', 'cnt_clients', 'id_client', 'descripcion', $bookingaux->getProperty('id_client'),'','',1);
			$camposform->{'id_client'}	= $v_combo_cliente->gethtml('','consulta',1);
			
			# Campo trader
			my $v_combo_trader 		=  Std::ComboTabla->new($conexionbd->conexion(),'id_trader', 'cnt_clients', 'id_client', 'descripcion', $bookingaux->getProperty('id_trader'),'','',1);
			$camposform->{'id_trader'}	= $v_combo_trader->gethtml('','consulta',1);
			
			$camposform->{'cant_containers'}	= $bookingaux->getProperty('cant_containers');
			$camposform->{'type_code'}			= $bookingaux->getProperty('type_code');
			$camposform->{'cargo_code'}			= $bookingaux->getProperty('cargo_code');
			$camposform->{'booking_ext'}		= $bookingaux->getProperty('booking_externo');
			$camposform->{'content_descrip'}		= $bookingaux->getProperty('content_descrip');
			
			$camposform->{'tabla_cont'}	= $bookingaux->obtengoContenedores();
			
			if ( $bookingaux->getProperty( 'id_viaje') ) {
				my $v_combo_viaje 		= &armoComboViajes('id_viaje', $bookingaux->getProperty( 'id_viaje'));
				$camposform->{'id_viaje'}	= $v_combo_viaje->getdescripcion($bookingaux->getProperty( 'id_viaje'));
			}else{
				$camposform->{'id_viaje'}	= 'Booking no asociado a ningún viaje';
			}	
		
			$camposform->{'boton'} 	= "";
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
	}elsif ($action eq "add")
		{
			my $camposform;
			my $validaciones="";
			
			my $booking = Cnt::Booking->new($conexionbd->conexion());
			$booking->setProperty( 'booking', 			$forminput->getfield('booking') );
			$booking->setProperty( 'id_client', 		$forminput->getfield('id_client') );
			$booking->setProperty( 'id_trader', 		$forminput->getfield('id_trader') );
			$booking->setProperty( 'id_viaje', 			$forminput->getfield('id_viaje') );
			$booking->setProperty( 'type_code', 		$forminput->getfield('type_code') );
			$booking->setProperty( 'cargo_code', 		$forminput->getfield('cargo_code') );
			$booking->setProperty( 'booking_externo',	$forminput->getfield('booking_ext') );
			$booking->setProperty( 'cant_containers',   $forminput->getfield('cant_containers') );
			$booking->setProperty( 'content_descrip',   $forminput->getfield('content_descrip') );
			
			
			my $errores = $booking->graboBooking();

			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al agregar el booking:<br><br>" . $errores;
				 $pantalla .= "<br><br><a href=\"" . $Cnt::Config::cgibooking . " \">Click Aquí</a> para volver al agregar el booking";
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
				 
				}
			else
				{$pantalla = "El bookings se ha agregado exitosamente.<br><br><a href=\"" . $Cnt::Config::cgibookings . "?action=view&id=" . $booking->getProperty('booking') . "\">Click Aquí</a> para volver al booking";}											   											   
	}
	
	else
		{$pantalla = "Acción Inválida";}
		
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Bookings');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}

sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;

	my $txt_errores     ="";
		
	if ($nextaction eq "alta")
		{
		 $nextaction = 'alta';
		 return $action, $txt_errores;
		}
	elsif ($nextaction eq "add")
		{
			 if (!($forminput->getfield('booking')))
			 	{
				 $txt_errores .= "Debe ingresar un código de booking.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if (!($forminput->getfield('id_client')))
			 	{
				 $txt_errores .= "Debe Seleccionar el cliente.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if ($forminput->getfield('cant_containers') eq "")
			 	{
				 $txt_errores .= "Debe ingresar cantidad de containers afectados al booking.<br>\n";
				 $nextaction = 'alta';
			 	}

		}
			 
   return $nextaction, $txt_errores;
}

sub armoComboViajes{

	my $campo		= shift;
	my $r_selected	= shift;

	#====================================================================================
	# Traigo todos los viajes
	#====================================================================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" cnt_buques.id_buque 	as codigo_buque, ";
	$queryst.=" cnt_buques.nombre 		as nombre_buque, ";
	$queryst.=" cnt_viajes.* ";
	$queryst.="FROM cnt_viajes, ";
	$queryst.="		cnt_buques ";
	$queryst.="WHERE cnt_viajes.id_buque			= cnt_buques.id_buque ";
	$queryst.=" ORDER BY cnt_viajes.id_viaje DESC ";


	my $queryoperacion	= Std::Query->new($conexionbd->conexion());
	$queryoperacion->querymultiple($queryst);
	my $arreglooperacion	= $queryoperacion->getfilas();
	my $cantoperacion   	= $queryoperacion->getcantfilas();


	my $combotipo= Std::ComboOpciones->new($campo);

	##$combotipo->addopcion('','');
    for (my $x_operacion=0; $x_operacion<$cantoperacion; $x_operacion++)
	{
		$combotipo->addopcion($arreglooperacion->[$x_operacion]{'id_viaje'},$arreglooperacion->[$x_operacion]{'nombre_buque'} . " - " . $arreglooperacion->[$x_operacion]{'codigo_viaje'});
	}

	return $combotipo;
}
sub armocomboEstadoContenedor{
	my $campo				= shift;
	my $estado_selected 	= shift;
	
	if (!$estado_selected)
		{$estado_selected = "OK";}
		
	my $combotowner= Std::ComboOpciones->new($campo,$estado_selected);
	
	$combotowner->addopcion('OK','Ok');
	$combotowner->addopcion('OS','A reparar');
	
	return $combotowner;
}





1;