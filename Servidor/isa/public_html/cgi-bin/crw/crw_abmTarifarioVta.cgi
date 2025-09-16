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
use Ope::Sucursal;
use Ope::Cliente;
use Crw::Config;
use Std::HTMLObject;
use Tango::Recibo;
use Crw::TarifasVtas;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="abmTarifarioVta";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 					= Std::Parametros->new();
my $id_sucursal_input		= $param->getparam("id_sucursal");
my $id_tarifa_input			= $param->getparam("id_tarifa");
my $id_puerto_input			= $param->getparam("puerto");
my $action					= $param->getparam("action");
my $action2					= $param->getparam("action2");

if (!($action))
	{$action = "consulta";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";
my $arreglooperaciones ;
my $cantoperaciones = 0;

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);

&PresentoPantalla($action, $txt_errores);
	
exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	my $tempform = Std::Template->new();
	
	#===== ARMO FORMULARIO
	my $pantalla = "";
	my $camposform;
	my $validaciones="";

	if($action eq "consulta")
	{
		my $tempform = Std::Template->new();

		$tempform->setruta($Crw::Config::formconstarifavta);
		$tempform->setheaderhtml(0);

		my $camposform;
		my $validaciones="";

		my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion()); 
		my $tarifavtaaux = Crw::TarifasVtas->new($conexionbd->conexion()); 
		#==== Campo sucursal
		($camposform->{'id_sucursal'},$camposform->{'cliente'},$camposform->{'script_combos'})= 
										$sucursal_aux->armoComboSucursalesClientes(
																						7 ,$forminput->getfield('cliente'),
																						'id_sucursal', 'cliente', 'constarifavta', $usuario->getProperty('id_usuario') 
																						, '', 'buscador', 'A','');
										
            ##my $v_combo_tarifas 		= Std::ComboTabla->new($conexionbd->conexion(),'id_tarifa', 'nav_tarifaVenta_cab' 
			##												, 'id_tarifario', 'nombre_tarif', $forminput->getfield('id_tarifa'),'','');
			##
			##$camposform->{'id_tarifa'}	= $v_combo_tarifas->gethtml('Y');
			
			my $v_combo_estado_tarifa	= $tarifavtaaux->comboEstadoTarifas('id_estado');
			$camposform->{'id_estado'}	= $v_combo_estado_tarifa->gethtml('Y');
			
			my $v_combo_temporada			= $tarifavtaaux->comboTemporadas('id_temporada');
			$camposform->{'id_temporada'}	= $v_combo_temporada->gethtml('Y');
			
				
			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'txt_botonera'}	= $tarifavtaaux->getBotonera($permisos, 'INICIAL');
			

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Search');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Ope::Config::cgiabmtarifVta . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "alta")
		{
		    # -- --------------------------------------
            # -- Nueva temporada
            # -- --------------------------------------

			my $tempform = Std::Template->new();
			
			$tempform->setruta($Crw::Config::formtarifainicio);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			
			#==== Campo ID TARIFARIO
			$camposform->{'id_tarifa'}	= ' New';
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal_input); 
			($camposform->{'id_sucursal'},$camposform->{'cliente'},$camposform->{'script_combos'})= $sucursal_aux->armoComboSucursalesClientes(
																						 '7'
																						,$forminput->getfield('id_cliente'),
																						'id_sucursal', 'cliente', 'abmtarifa',
																						$usuario->getProperty('id_usuario'));
					
			
			my $v_combotemp					= &armocomboTemporada('temporada', '');
			$camposform->{'temporada'}		= $v_combotemp->gethtml('','','key','desc');
			
			#==== Nombre Tarifa
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nombre_tarif');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='35';
			$atributos->{'maxlength'}='35';
			$campoaux->setproperty('atributos',$atributos);
			##$campoaux->setproperty('validacion','natural');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'nombre_tarif'}	= $campoaux->gethtml();
			
			###==== fecha_desde 
			##my $campoaux = Std::HTMLObject->new();	
			##$campoaux->setproperty('tipo','text');
			##$campoaux->setproperty('name','fecha_desde');
			##$campoaux->setproperty('value',$forminput->getfield('fecha_desde'));
			##my $atributos=undef;
			##$atributos->{'size'}='12';
			##$atributos->{'maxlength'}='10';
			##$campoaux->setproperty('atributos',$atributos);
			##$campoaux->setproperty('validacion','fecha');
			##$campoaux->setproperty('helper','calendario');
			##$campoaux->setproperty('nulos','S');
			##$validaciones.= $campoaux->getvalidacionsubmit();
			##$camposform->{'fecha_desde'}	= $campoaux->gethtml();
			##
			##
			###==== fecha_hasta 
			##my $campoaux = Std::HTMLObject->new();	
			##$campoaux->setproperty('tipo','text');
			##$campoaux->setproperty('name','fecha_hasta');
			##$campoaux->setproperty('value',$forminput->getfield('fecha_hasta'));
			##my $atributos=undef;
			##$atributos->{'size'}='12';
			##$atributos->{'maxlength'}='10';
			##$campoaux->setproperty('atributos',$atributos);
			##$campoaux->setproperty('validacion','fecha');
			##$campoaux->setproperty('helper','calendario');
			##$campoaux->setproperty('nulos','S');
			##$validaciones.= $campoaux->getvalidacionsubmit();
			##$camposform->{'fecha_hasta'}	= $campoaux->gethtml();
			
			$camposform->{'txt_errores'}	= $txt_errores;
						
			
			#==== Campo OBSERVACIONES
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','observaciones');
			$campoaux->setproperty('content',$forminput->getfield('observaciones'));
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'observaciones'} 	= $campoaux->gethtml();
			
			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Create Movement Rate');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Crw::Config::cgiabmtarifVta . "?action=generate";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "clone")
		{
		
			# -- --------------------------------------
			# -- Clonar tarifario
			# -- --------------------------------------
		
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Crw::Config::formclone);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal_input); 
			($camposform->{'id_sucursal'},$camposform->{'cliente'},$camposform->{'script_combos'})= $sucursal_aux->armoComboSucursalesClientes(
																						 '7'
																						,$forminput->getfield('id_cliente'),
																						'id_sucursal', 'cliente', 'abmtarifa',
																						$usuario->getProperty('id_usuario'));
					
			
			my $v_combotemp					= &armocomboTemporada('temporada', '');
			$camposform->{'temporada'}		= $v_combotemp->gethtml('','','key','desc');
			
			$camposform->{'txt_errores'}	= "";
	
			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Clone');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			#==== id tarifa original
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','h_id_tarifa');
			$tag->setproperty('value',$id_tarifa_input);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			
			$camposform->{'id_tarifa_original'} = $tag->gethtml();
			
			$camposform->{'action_form'}	= $Crw::Config::cgiabmtarifVta . '?action=cloneRate';
		
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		
			
		}
	elsif ($action eq "cloneRate")
		{			
		
			my $id_tarifa;
		
			my $crwmovrateaux	= Crw::TarifasVtas->new($conexionbd->conexion());
			
			$crwmovrateaux->setProperty('id_sucursal',			$forminput->getfield('id_sucursal'));
			$crwmovrateaux->setProperty('id_temporada',			$forminput->getfield('temporada'));
			$crwmovrateaux->setProperty('cod_client',			$forminput->getfield('cliente'));
			$crwmovrateaux->setProperty('id_tarifa_original', 	$forminput->getfield('h_id_tarifa'));
			$crwmovrateaux->setProperty('id_usuario', 			$usuario->getProperty('id_usuario'));
						
			$Std::Config::debugging_digikol->ShowOnDebug(' crw_abmTarifarioVta.cgi -> *** generate ***  <br>');
			
			my $errores="";
			
			if (!$forminput->getfield('cliente') or $forminput->getfield('cliente') eq '0'){
				$errores = "You didn't choose a client.";
			}
			
			if (!$errores){
				my $rate_exist = $crwmovrateaux->checkRateExist();
				
				if ($rate_exist > 0){
					$errores = "There is already a movement rate for this Client/Season.";
				}
			}
			
			if (!$errores){
				($errores, $id_tarifa) = $crwmovrateaux->cloneRate();
			}
			
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Some errors occur during crew rate movements creation: <br><br>" . $errores;
				 $pantalla .= "<br><br><input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Back\" class=\"botonform\">";

				 ##$pantalla .= "<br><br>Para visualizarla <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a>";
				 ##$pantalla .= "<br>Para eliminarla <a href=\"" . $Ope::Config::cgicotizar . "?action=delete&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a></span>";
				}
			else
				{$pantalla = "The rate has been cloned successfully.<br><br>View <a href=\"" . 
										$Crw::Config::cgiabmtarifVta . "?action=view&id_sucursal=" . $forminput->getfield('id_sucursal')
																				. "&id_tarifa=" . $id_tarifa 
																				. "\">Click Here</a>";}
		}
	elsif ($action eq "generate")
		{			
		
			my $crwmovrateaux	= Crw::TarifasVtas->new($conexionbd->conexion());
			$crwmovrateaux->setProperty('id_sucursal',		$forminput->getfield('id_sucursal'));
			$crwmovrateaux->setProperty('id_temporada',		$forminput->getfield('temporada'));
			$crwmovrateaux->setProperty('user_alta',		$usuario->getProperty('id_usuario'));
			$crwmovrateaux->setProperty('cod_client',		$forminput->getfield('cliente'));
			
						
			$Std::Config::debugging_digikol->ShowOnDebug(' crw_abmTarifarioVta.cgi -> *** generate ***  <br>');
			
			my $errores="";
			
			if (!$forminput->getfield('cliente') or $forminput->getfield('cliente') eq '0'){
				$errores = "You didn't choose a client.";
			}
			
			if (!$errores){
				my $rate_exist = $crwmovrateaux->checkRateExist();
				
				if ($rate_exist > 0){
					$errores = "There is already a movement rate for this Client/Season.";
				}
			}
			
			if (!$errores){
				$errores.= $crwmovrateaux->graboCabeceraTarifaVta();
			}
			
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Some errors occur during crew rate movements creation: <br>" . $errores;
				 $pantalla .= "<br><br><input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Back\" class=\"botonform\">";

				 ##$pantalla .= "<br><br>Para visualizarla <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a>";
				 ##$pantalla .= "<br>Para eliminarla <a href=\"" . $Ope::Config::cgicotizar . "?action=delete&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a></span>";
				}
			else
				{$pantalla = "The rate has been created.<br><br>View <a href=\"" . 
										$Crw::Config::cgiabmtarifVta . "?action=view&id_sucursal=" . $crwmovrateaux->getProperty('id_sucursal')
																				. "&id_tarifa=" . $crwmovrateaux->getProperty('id_tarifa') 
																				. "\">Click Here</a>";}
	}elsif ($action eq "view"){
			
		my $crwmovrateaux	= Crw::TarifasVtas->new($conexionbd->conexion(),$id_sucursal_input, $id_tarifa_input);
		my $tempform = Std::Template->new();
		$tempform->setruta($Crw::Config::formtarifaVtaView);
		$tempform->setheaderhtml(0);
	
		my $camposform;
		my $validaciones="";
		
		
		my $mensaje;
		
		if ($action2 eq "grabar"){	

			my $linea = 0;
			my $flag = 0;
			my $txt_errores ="";
			
			
			my $cant_rec = $forminput->getfield('h_cant_rec');
			my $moneda = $param->getparam("moneda");
			
	
			
			my $crwmovrateaux	= Crw::TarifasVtas->new($conexionbd->conexion(), 
										$id_sucursal_input, $id_tarifa_input);
	
			$crwmovrateaux->setProperty('id_moneda',$moneda);
			$crwmovrateaux->setProperty('id_item',$forminput->getfield('h_id_item'));
	
			my $query_tran    = Std::Query->new($conexionbd->{'CONEXION'});
			$query_tran->inittran(); 	
	
			$crwmovrateaux->deleteTarifaLineas($query_tran);		
							
			for ( my $x_rec=0; $x_rec < $cant_rec ; $x_rec++)
			{
													
				$crwmovrateaux->setProperty('id_metric',	$forminput->getfield('id_metric_' . $x_rec));
				$crwmovrateaux->setProperty('id_puerto',	$forminput->getfield('id_puerto_' . $x_rec));
				$crwmovrateaux->setProperty('id_moneda',	$forminput->getfield('h_id_moneda'));
				$crwmovrateaux->setProperty('id_route',		$forminput->getfield('id_route_' . $x_rec));
				$crwmovrateaux->setProperty('val_desde',	$forminput->getfield('val_desde_' . $x_rec));
				$crwmovrateaux->setProperty('val_hasta',	$forminput->getfield('val_hasta_' . $x_rec));
				$crwmovrateaux->setProperty('importe',		$forminput->getfield('precio_unitario_' . $x_rec));
				$crwmovrateaux->setProperty('remarks',		$forminput->getfield('remarks_' . $x_rec));
				$Std::Config::debugging_digikol->ShowOnDebug(' grabar --unidad  -> ' .	$forminput->getfield('id_sub_unidad_' . $x_rec) . ' <br>'); 
	
				
				# #Grabo la cotización por Default
				if ($forminput->getfield('precio_unitario_' . $x_rec)){
					$txt_errores .= $crwmovrateaux->graboTarifaLinea($query_tran);
				}
				
				
				
			}  ### En for
	
			if (!$txt_errores){
				
				$query_tran->committran();
	
				$mensaje .= "<span class=\"mensajeok\"><br><br>The rate has been sucessfully loaded.</span><br>";
			}else{
				$query_tran->rollbacktran();
	
				$mensaje = "<br><br>The rate has not been loaded due to the following errors: <br><br>" . 
				$txt_errores  . "<br>Please contact the administrator.<br>";
			}
		}		

		my $obj_sucursal 	= Ope::Sucursal->new($conexionbd->conexion(), $crwmovrateaux->getProperty('id_sucursal'));
		my $obj_cliente		= Ope::Cliente->new($conexionbd->conexion(),  
												$crwmovrateaux->getProperty('id_sucursal'), 
												$crwmovrateaux->getProperty('cod_client'));
		

		$camposform->{'txt_errores'}	= $txt_errores;
		$camposform->{'id_tarifa'}		= $crwmovrateaux->getProperty('id_tarifa');
		
		$camposform->{'id_sucursal'}	= $obj_sucursal->getProperty('nombre_sucursal');
		$camposform->{'cliente'}		= $crwmovrateaux->getProperty('cod_client');
		$camposform->{'temporada'}		= $crwmovrateaux->getProperty('id_temporada');
		$camposform->{'nombre_tarif'}	= $crwmovrateaux->getProperty('nombre_tarif');
		$camposform->{'cliente'}		= $obj_cliente->getProperty('descripcion');
		$camposform->{'fecha_alta'}		= $crwmovrateaux->getProperty('fecha_alta');
		$camposform->{'usuario_alta'}	= $crwmovrateaux->getProperty('user_alta');
		
																		$camposform->{'boton_xls'} = "	<input name='boton' id='boton'  type='button' value='Download current Rates' onclick=\"window.open(\'".$Crw::Config::cgiabmtarifVta."?action=xls&id_tarifa=".$id_tarifa_input."', '_blank');\" class='botonform'>
		"; 
		
		
		(my $tablaservicios, my $validacionesservicios) = $crwmovrateaux->GetTbTarifasServiciosVta($action, $permisos);
		

		$camposform->{'botonera'} = '';
		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','submit');
		$campoaux->setproperty('name','boton');
		$campoaux->setproperty('value','Add Service');
		$camposform->{'boton'} 	= $campoaux->gethtml();

		$camposform->{'action_form'}	= $Crw::Config::cgiabmtarifVta . "?action=alta_categoria&id_sucursal=". $crwmovrateaux->getProperty('id_sucursal') 
																	. "&id_tarifa=" . $crwmovrateaux->getProperty('id_tarifa'); ;

		$camposform->{'tabla_servicios'} 			=  $tablaservicios 	. "<br>" ;
		

		#==== Campo tarifa
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','h_id_tarifa');
		$tag->setproperty('value',$id_tarifa_input);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		
		#==== Campo tipo_buque Oculto
		my $tag2 = Std::HTMLObject->new();	
		$tag2->setproperty('tipo','hidden');
		$tag2->setproperty('name','h_id_sucursal');
		$tag2->setproperty('value',$id_sucursal_input);
		my $atributos=undef;
		$tag2->setproperty('atributos',$atributos);
	
		my $crwmovrateaux = Crw::TarifasVtas->new($conexionbd->conexion(),$id_sucursal_input, $id_tarifa_input);
		
	    ##$camposform->{'id_tarifa'}	= $crwmovrateaux->getProperty('nombre_tarif');
																							
		my $v_combo_items 				= Std::ComboTabla->new($conexionbd->conexion(),
												'id_item', " isa_items WHERE id_sucursal = 7  
												AND id_sub_rubro = 'CRW' " , 'id_item' , 
												'descripcion','' ,'','');
		my $v_combo_moneda		    	= &ArmoComboMonedas('moneda');
					
		$camposform->{'id_item'}	    = $v_combo_items->gethtml();
		$camposform->{'moneda'}	        = $v_combo_moneda->gethtml('Y');
		$camposform->{'txt_errores'}	= $txt_errores;		
		$camposform->{'txt_errores'}   .= $mensaje;
		

		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','submit');
		$campoaux->setproperty('name','boton');
		$campoaux->setproperty('value','Add/modify service');
		$camposform->{'boton'} 	= $campoaux->gethtml() . ' ' . $tag->gethtml() . ' ' . $tag2->gethtml();
		
		$camposform->{'action_form'}	= $Crw::Config::cgiabmtarifVta . "?action=paso2";

		my $campoaux = Std::HTMLObject->new();
		$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
		
		$tempform->setcampos($camposform);
		$pantalla = $tempform->parsear();
		
	}elsif ($action eq "delete"){
		# Elimino datos
		
		
		my $errores="";
		
		my $crwmovrateaux	= Crw::TarifasVtas->new($conexionbd->conexion(),$id_sucursal_input, $id_tarifa_input);


		$errores.=$crwmovrateaux->borroTarifario($id_tarifa_input);
		
		$Std::Config::debugging_digikol->ShowOnDebug('Delete tarifario : x' . $errores . 'x  <br>'); 
		
		if ($errores)
			{
			 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">An error has ocurred:<br><br>";
			 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Return\" class=\"botonform\">";
			 
			}
		else
			{

			$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">The information has been deleted successfully.<br><br>" ;
			$pantalla .= '<input name="boton" id="boton"  type="button" value="Return" class="botonform" onclick="location.href=\''.$Crw::Config::cgiabmtarifVta . '\';">';
			}
	}
		
	elsif ($action eq "alta_categoria")
		{
			
			$tempform->setruta($Crw::Config::formTarifario);
			$tempform->setheaderhtml(0);
		
		
			#==== Campo tipo_buque Oculto
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','h_id_tarifa');
			$tag->setproperty('value',$id_tarifa_input);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			
			#==== Campo tipo_buque Oculto
			my $tag2 = Std::HTMLObject->new();	
			$tag2->setproperty('tipo','hidden');
			$tag2->setproperty('name','h_id_sucursal');
			$tag2->setproperty('value',$id_sucursal_input);
			my $atributos=undef;
			$tag2->setproperty('atributos',$atributos);
		
			my $crwmovrateaux = Crw::TarifasVtas->new($conexionbd->conexion(),$id_sucursal_input, $id_tarifa_input);
			
		    $camposform->{'id_tarifa'}	= $crwmovrateaux->getProperty('nombre_tarif');
																								
			my $v_combo_items 				= Std::ComboTabla->new($conexionbd->conexion(),
													'id_item', " isa_items WHERE id_sucursal = 7  
													AND id_sub_rubro = 'CRW' " , 'id_item' , 
													'descripcion','' ,'','');
			my $v_combo_moneda		    	= &ArmoComboMonedas('moneda');
						
			$camposform->{'id_item'}	    = $v_combo_items->gethtml('Y');
			$camposform->{'moneda'}	        = $v_combo_moneda->gethtml('Y');
			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Next');
			$camposform->{'boton'} 	= $campoaux->gethtml() . ' ' . $tag->gethtml() . ' ' . $tag2->gethtml()  ;
			
			$camposform->{'action_form'}	= $Crw::Config::cgiabmtarifVta . "?action=paso2";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "xls")
		{
			# -- --------------------------------------
			# -- descargar excel
			# -- --------------------------------------
			my $crwmovrateaux = Crw::TarifasVtas->new($conexionbd->conexion());

			my $tempform = Std::Template->new();
			
			my $file = $crwmovrateaux->imprimoExcelTarifario($id_tarifa_input);		
			
			$pantalla= "The excel file has been generated<br><a target=_blank href=\"" . $Crw::Config::dirarchivosexcel  . $file .  "\">Click here to download</a>.";
			
		}		
	elsif ($action eq "paso2")
		{			
		
			$tempform->setruta($Crw::Config::formTarifario2);
			$tempform->setheaderhtml(0);
			
			$Std::Config::debugging_digikol->ShowOnDebug('tarifa elegido -> ' . $forminput->getfield('h_id_tarifa') . "<br> ");
			$Std::Config::debugging_digikol->ShowOnDebug('sucursal elegido -> ' . $forminput->getfield('h_id_sucursal') . "<br> ");
			my $crwmovrateaux	= Crw::TarifasVtas->new($conexionbd->conexion(),$forminput->getfield('h_id_sucursal') ,  $forminput->getfield('h_id_tarifa') );
		    
			my $itemaux = Ope::Articulo->new($conexionbd->conexion(), $forminput->getfield('h_id_sucursal') , $forminput->getfield('id_item') );
			
			#==== Campo  Oculto
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','h_id_item');
			$tag->setproperty('value',$forminput->getfield('id_item'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			
			#==== Campo  Oculto
			my $tag2 = Std::HTMLObject->new();	
			$tag2->setproperty('tipo','hidden');
			$tag2->setproperty('name','h_id_moneda');
			$tag2->setproperty('value',$forminput->getfield('moneda'));
			my $atributos=undef;
			$tag2->setproperty('atributos',$atributos);
			
			if ( $forminput->getfield('moneda') eq 0 ) 
				{ $camposform->{'id_moneda'}= 'USD'; } 
			else 
				{ $camposform->{'id_moneda'}= 'PESOS'; }
			
			my $v_combo_clientes = Std::ComboTabla->new($conexionbd->conexion(), 'cliente',
													"Tsolis.dbo.GVA14 where ID_GVA14 = " . $crwmovrateaux->getProperty('cod_client') 
													,  'id_gva14' , 'RAZON_SOCI');
			$camposform->{'cliente'}= $v_combo_clientes->getdescripcion( 0);	
			
			$camposform->{'id_item'}= $itemaux->getProperty('descripcion');
			$camposform->{'id_umed'}= $itemaux->getProperty('id_unidad');
			
			
			# my $v_combo_puertos = Std::ComboTabla->new($conexionbd->conexion(), 'id_puerto',
													# " isa_puertos  WHERE cruable = 'Y'
														# UNION
													# SELECT 'ALL' as id_puerto, 'Todos los puertos' as descripcion " , 
													# 'id_puerto' , 'descripcion');
			# $camposform->{'id_puerto'}= $v_combo_puertos->gethtml();
			my $item = $itemaux->getProperty('id_item');
			
			if ($item eq $Crw::Config::transportation){
				$camposform->{'tabla_precios'} = &tablaPrecioTrf($itemaux->getProperty('id_item'),$forminput->getfield('h_id_tarifa'));
			}elsif($item eq $Crw::Config::room or $item eq $Crw::Config::meal){
				$camposform->{'tabla_precios'} = &tablaPrecioHotel($itemaux->getProperty('id_item'),$forminput->getfield('h_id_tarifa'));
			}elsif($item eq $Crw::Config::visa or $item eq $Crw::Config::imm_ctt or $item eq $Crw::Config::imm_non_restric or $item eq $Crw::Config::imm_errand or $item eq $Crw::Config::imm_remark){
				$camposform->{'tabla_precios'} = &tablaPrecioImm($itemaux->getProperty('id_item'),$forminput->getfield('h_id_tarifa'));
			}elsif($item eq $Crw::Config::crw_fee){
				$camposform->{'tabla_precios'} = &tablaPrecioFee($itemaux->getProperty('id_item'),$crwmovrateaux->getProperty('cod_client'),$forminput->getfield('h_id_tarifa'));
			}elsif($item eq $Crw::Config::trf_delay){
				$camposform->{'tabla_precios'} = &tablaPrecioDelay($itemaux->getProperty('id_item'),$forminput->getfield('h_id_tarifa'));
			}

			
			$camposform->{'txt_errores'}	= $txt_errores;		
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Save');
			$camposform->{'boton'} 	= $campoaux->gethtml() . ' ' . $tag->gethtml(). ' ' . $tag2->gethtml() ;
			
			$camposform->{'action_form'}	= $Crw::Config::cgiabmtarifVta . "?action=view&action2=grabar&id_tarifa=" . $forminput->getfield('h_id_tarifa'). "&moneda=" . $forminput->getfield('moneda')
																			. "&id_sucursal=" . $forminput->getfield('h_id_sucursal');

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
		 elsif ($action eq "listar")
		{
			my $tempform = Std::Template->new();

			$tempform->setruta($Seg::Config::baseabmgenerico);
			$tempform->setheaderhtml(0);
			
			my $tarifavtaaux = Crw::TarifasVtas->new($conexionbd->conexion());
			
			my $cant_ac = 0;
			my $arreglo_ac;
			
			my $camposform;
			my $validaciones="";
			my $txt_errores = "";
			
			my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$forminput->getfield('id_sucursal'));
			
			my $tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";
			
			
			($cant_ac, $arreglo_ac) =$tarifavtaaux->listoTarifasVentas($forminput->getfield('cliente'),$tabla);
			
			if ( $cant_ac eq '0')
			{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">No Crew Rate Movements found <br><br>" ;
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			}
			else{
				$pantalla = $tarifavtaaux->getGrillaTarifas($cant_ac, $arreglo_ac);
			}
			
			$camposform->{'botonera'}= $tarifavtaaux->getBotonera($permisos, 'INICIAL');
			$camposform->{'detalle_template'}= $pantalla;
			$camposform->{'txt_errores'}	= $txt_errores;
				
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
			
			
				
		}		 
		
	else
		{ $pantalla = "Acción Inválida";}
	
	if ($action eq "listar" and $forminput->getfield('salida') eq "EX") {
	
	    print $pantalla ;

	} else {
	
    	#===== ARMO PANTALLA

	    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	    $mensaje->setusuario($usuario);
    	$mensaje->settitulo('Crew Movements Rates - Clients');
    	$mensaje->setcuerpo($pantalla);
    	$mensaje->mostrar();
    }
  return 1;
}

sub armocomboTemporada{
	my $campo_tipo		= shift;
	my $tipo_selected 	= shift;
	
	#===========================================
	# Traigo temporadas
	#===========================================
	my $queryst="";
	$queryst.="SELECT id_season ";
	$queryst.=" FROM nav_seasons 
				--where date_to >= getdate()
				order by 1 desc ";
	
	my $query	= Std::Query->new($conexionbd->conexion());
	$query->querymultiple($queryst);		
	my $arreglo	= $query->getfilas();		   
	my $cant   	= $query->getcantfilas();

	my $combotipo= Std::ComboOpciones->new($campo_tipo, $tipo_selected); 

    for (my $x =0; $x <$cant; $x ++){
		$combotipo->addopcion($arreglo->[$x]{'id_season'},$arreglo->[$x]{'id_season'} );
	}
	 
	return $combotipo;

}

sub armocombolistado{
	my $tipolistado     	= shift;
	my $listado_selected 	= shift;
	
	if (!$listado_selected)
		{$listado_selected = "OP";}
		
	my $combolistado= Std::ComboOpciones->new($tipolistado,$listado_selected);
	
	$combolistado->addopcion('NORMAL'   ,'Normal');
	$combolistado->addopcion('DOX'  	,'Documentación');
		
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

sub ImprimoListadoOperaciones(){
    
    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
	my $id_sucursal			= shift;
    
 
    my $txt_listado     = "";
    my $sep_campo		= "\t";
	my $sep_registro	= "\n";
	
	
    $txt_listado    .= armoEncabezadoExcel($sep_campo, $sep_registro, $id_sucursal );
	$txt_listado    .= $sep_registro;
	
	for (my $x_operacion=0; $x_operacion<$cantoperaciones; $x_operacion++)
	 { 	
		my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglooperaciones->[$x_operacion]{'id_operacion'});
	   
	   $txt_listado	.= $arreglooperaciones->[$x_operacion]{'nombre_sucursal'}   . $sep_campo;
	   if ($id_sucursal ne '7')
	   {
		   $txt_listado	.= $operacionaux->getProperty('id_operacion')           	. $sep_campo;
	   }
	   $txt_listado	.= $operacionaux->getProperty('nro_ext_operacion')      	. $sep_campo;
       $txt_listado	.= $arreglooperaciones->[$x_operacion]{'nombre_buque'}  	. $sep_campo;
       $txt_listado	.= $arreglooperaciones->[$x_operacion]{'nombre_cliente'}    . $sep_campo;
       my $fecha_estado = Std::Fecha->new($arreglooperaciones->[$x_operacion]{'fecha'});
       $txt_listado    .= $operacionaux->getDescEstadoOperacion($arreglooperaciones->[$x_operacion]{'estado'}) . " (" . $arreglooperaciones->[$x_operacion]{'fecha'} . ")" . $sep_campo;
	   if ($id_sucursal eq '7')
	   {
			$txt_listado	.= $arreglooperaciones->[$x_operacion]{'descripcion'} . $sep_campo;
			$txt_listado	.= $arreglooperaciones->[$x_operacion]{'fecha_salida_real'}    . $sep_campo;	
	   }
	   
		$txt_listado	.= $sep_registro;
	}
   	
   $txt_listado	.= $sep_registro;	
    		
   return $txt_listado;
    	
	
}
sub armoEncabezadoExcel {
	my $p_sep_campo     =    shift;
	my $p_sep_registro  =    shift;
	my $id_sucursal		= 	 shift;
	
	

	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	$txt_encabezado .= "Content-Disposition: attachment;filename=operaciones.xls\n\n";

    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_campo . "OPERACIONES"   . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= "Sucursal"	 	    . $p_sep_campo ;
	if ($id_sucursal ne '7')
	{
		$txt_encabezado .= "Id Cotización"	    . $p_sep_campo ;
	}	
	$txt_encabezado .= "Nro. Operación"	    . $p_sep_campo ;
	$txt_encabezado .= "Buque"	        	. $p_sep_campo ;
	$txt_encabezado .= "Cliente"	        . $p_sep_campo ;
	$txt_encabezado .= "Estado"	        	. $p_sep_campo ;
	if ($id_sucursal eq '7')
	{
		$txt_encabezado .= "Puerto"	        . $p_sep_campo ;
		$txt_encabezado .= "Zarpada"	        	. $p_sep_campo ;
	}
	
	return $txt_encabezado;		
}


sub ObtengoInfoCabOperacion()
{
     my $forminput   = shift;
     
     my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
    
	my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$forminput->getfield('id_sucursal'));
			
	my $tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";
			
			$queryst.="SELECT ";
			$queryst.=" " . $Tango::Config::campo_id_cliente . " as codigo_cliente, ";
			$queryst.=" " . $Tango::Config::campo_desc_cliente . " as nombre_cliente, ";
			$queryst.=" isa_operaciones_evolucion.id_estado as estado, ";
			$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_evolucion.fecha', 'fecha') . ", ";
			$queryst.=" isa_sucursales.nombre_sucursal as nombre_sucursal, ";
			$queryst.=" isa_buques.id_buque 	as codigo_buque, ";
			$queryst.=" isa_buques.nombre 		as nombre_buque, ";
			$queryst.=" op.* ";
			if ($forminput->getfield('id_sucursal') eq '7')
			{
				$queryst.=" , pu3.descripcion , " . $fechaaux->getSqlServerSelect('pu3.fecha_salida_real', 'fecha_salida_real') ." ";
			}	
			$queryst.=" FROM  isa_sucursales, " . $tabla . $Tango::Config::tablaclientes . ", isa_operaciones_evolucion, isa_operaciones_cab op  ";
			$queryst.="		  LEFT JOIN isa_buques ON ( op.id_buque = isa_buques.id_buque ) ";			
			if ($forminput->getfield('id_sucursal') eq '7')
			{
				$queryst.=" 	 INNER JOIN ( select pu.*, ip.descripcion 
                                                      from  isa_operaciones_puertos pu , isa_puertos ip
                                                      where pu.parada = (  select max(parada ) 
                                                                                        from isa_operaciones_puertos p4 
                                                                                        where p4.fecha_salida_real = ( select max( fecha_salida_real )
                                                                                                                                       from isa_operaciones_puertos p5
                                                                                                                                             where p5.id_operacion = pu.id_operacion ) 
                                                                                        and p4.id_operacion = pu.id_operacion
                                                                          ) 
                                                      AND ip.id_puerto = pu.id_puerto
                                               ) pu3 ON op.id_operacion = pu3.id_operacion 
																								 ";
			}
			$queryst.=" WHERE op.id_cliente		= " . $Tango::Config::campo_id_cliente;
			$queryst.="  AND op.id_sucursal	= isa_sucursales.id_sucursal ";
			$queryst.="  AND op.id_sucursal	= " . $forminput->getfield('id_sucursal');
			$queryst.="  AND op.id_operacion	= isa_operaciones_evolucion.id_operacion ";
			$queryst.="  AND isa_operaciones_evolucion.fecha = (SELECT MAX(fecha) ";
			$queryst.="  										  FROM isa_operaciones_evolucion evo ";
			$queryst.="  										  WHERE op.id_operacion = evo.id_operacion) ";
			
			if ($forminput->getfield('estados') ne "")
				{$queryst.="  AND isa_operaciones_evolucion.id_estado = '" . $forminput->getfield('estados') . "' " ;}
			
			if ($forminput->getfield('tipolistado') ne "")
				{$queryst.="  AND op.tipo = '" . $forminput->getfield('tipolistado') . "' " ;}			
			
			if ($forminput->getfield('id_operacion') ne "")
				{$queryst.="  AND op.id_operacion = " . $forminput->getfield('id_operacion');}
			
			# if ($forminput->getfield('cofco') ne "")
				# {$queryst.="  AND op.cofco = '" . $forminput->getfield('cofco') . "' ";}	

			if ($forminput->getfield('nro_ext_operacion') ne "")
				{$queryst.="  AND op.nro_ext_operacion like '%" . $forminput->getfield('nro_ext_operacion') . "' ";}
							
			if ($forminput->getfield('buque') ne "")
				{$queryst.="  AND op.id_buque = " . $forminput->getfield('buque');}

			if ($forminput->getfield('cliente') ne "" and $forminput->getfield('cliente') ne  '0')
				{$queryst.="  AND op.id_cliente = " . $forminput->getfield('cliente');}
			
			if ($forminput->getfield('puerto') )
				{$queryst.="  AND  EXISTS  
									(SELECT 1  
										FROM isa_operaciones_puertos p  
										WHERE p.id_operacion = op.id_operacion
										AND  p.id_puerto = '" . $forminput->getfield('puerto')  . "' )" ;
				}	

		
	## Se agrega este substring para que liste las operaciones por año y numero...sino las va intercalando.
	$queryst.=" ORDER BY substring( op.nro_ext_operacion, 5,2) + substring(op.nro_ext_operacion, 1,4) DESC ";
    			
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
	    {$listado_html = "No hay Operaciones.";}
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
sub listoOperaciones(){
    
    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
	my $id_sucursal			= shift;
    
    my $listado_html	="";		
	$listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width=\"95%\">\n";
	$listado_html .= "<tr>\n";
	
	if ($id_sucursal ne '7')
	{
		#==== Header de la Columna Nro. Cotización
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_id_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Id Cotiz.');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}
	
    #==== Header de la Columna Id
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_ext_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Nro. Operacion');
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
	
	if ( $id_sucursal eq '7')
	{
		#==== Header de la Columna Puerto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_puerto');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Puerto');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Zarpada
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_zarpada');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha de Zarpada');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
	}

	#==== Header de la Columna Estado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_estado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Estado');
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

	$listado_html .= "</tr>\n";
						
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
			 {
				my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());
				$operacionaux->setProperty('id_operacion',$arreglooperaciones->[$x_operaciones]{'id_operacion'});
				$operacionaux->setProperty('id_estado_actual',$arreglooperaciones->[$x_operaciones]{'estado'});
				
			    $listado_html .= "<tr>\n";
				if ($id_sucursal ne '7')
				{
					#==== Detalle de la Columna Id
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','id_' . $x_operaciones);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
					$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'id_operacion'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
				}
				
				#==== Detalle de la Columna Nro externo de la operacion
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

				#==== Detalle de la Columna Sucursal
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','id_sucursal_' . $x_operaciones);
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
				$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_cliente'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Buque
				## Si el buque es TBN debo buscar su nombre  en la tabla relacionada con la operacion
				my $v_buque = $arreglooperaciones->[$x_operaciones]{'nombre_buque'} ;
				if ( !$v_buque )
				{
					my $buqueaux	= Ope::Buque->new($conexionbd->conexion());
					$buqueaux->getDatosBuqueCotizacion($arreglooperaciones->[$x_operaciones]{'id_operacion'});
					$v_buque = $buqueaux->getProperty('nombre');
					
				}
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','buque_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$v_buque);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				if ( $id_sucursal eq '7')
				{
					
					#==== Detalle de la Columna Puerto
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','puerto_' . $x_operaciones);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'descripcion'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Zarpada
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','zarpada_' . $x_operaciones);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'fecha_salida_real'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
				}

				#==== Detalle de la Columna Estado
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','estado_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);

				my $fecha_estado = Std::Fecha->new($arreglooperaciones->[$x_operaciones]{'fecha'});
				$tag->setproperty('content', $operacionaux->getDescEstadoOperacion($arreglooperaciones->[$x_operaciones]{'estado'}) . " (" . $arreglooperaciones->[$x_operaciones]{'fecha'} . ")");
				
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

			    $listado_html .= "</tr>\n";
			 }

		    $listado_html .= "</table>\n";

			if ($cantoperaciones == 0)
				{$listado_html = "No hay Operaciones.";}
			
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

sub ArmoComboEstados {
	my $estado		= shift;
	my $rec_selected 	= shift;
	
	#if (!$rec_selected)
	#	{$rec_selected = "OC";}
		
	my $combotipo= Std::ComboOpciones->new($estado,$rec_selected);
	
	my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());

	$combotipo->addopcion('','');
	$combotipo->addopcion('BO',$operacionaux->getDescEstadoOperacion('BO'));
	$combotipo->addopcion('PR',$operacionaux->getDescEstadoOperacion('PR'));
	$combotipo->addopcion('NO',$operacionaux->getDescEstadoOperacion('NO'));
	$combotipo->addopcion('OC',$operacionaux->getDescEstadoOperacion('OC'));
	$combotipo->addopcion('DE',$operacionaux->getDescEstadoOperacion('DE'));
	$combotipo->addopcion('SB',$operacionaux->getDescEstadoOperacion('SB'));
##	$combotipo->addopcion('CU',$operacionaux->getDescEstadoOperacion('CU'));
	$combotipo->addopcion('CE',$operacionaux->getDescEstadoOperacion('CE'));

	return $combotipo;
}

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

sub armoComboUnidades
{
	my $unidad_item    	= shift;
	
		
	my $combotipomoneda	= Std::ComboOpciones->new('id_sub_unidad');
	
	if ( $unidad_item eq 'ROO')
	{
		$combotipomoneda->addopcion('0'   ,'DOBLE');
		$combotipomoneda->addopcion('1'  ,'SIMPLE');
	} elsif ( $unidad_item eq 'PAX')
	{
		$combotipomoneda->addopcion('0'   ,'AUTO');
		$combotipomoneda->addopcion('1'  ,'PAX');
	}else{
			$combotipomoneda->addopcion('0'   ,'CANTIDAD');
	}
		
	return $combotipomoneda;

}
sub armoTablaPrecios 
{
	my $itemaux =  shift;
	
	#=== Cargo el Array de Puertos
	my $query= Std::Query->new($conexionbd->conexion());
	my $stmt = "select id_puerto, descripcion "
	            . "    from   isa_puertos  "
	            . "    where cruable = 'Y'  "
				. " UNION 
				  select '0' as id_puerto , 'All Ports' as descripcion "
			    . " ORDER BY  descripcion ";

	$query->querymultiple($stmt);		
	my $arreglo		= $query->getfilas();		   
	my $cant_rec   	= $query->getcantfilas();

    my $listado_html	="";
    my $validaciones	="";
	my $cant 			= 1;
	$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"0\">\n";

	
	if ( ($itemaux->getProperty('id_item') eq 301))  ### transportation
	{
			#==== Header de la Columna Route
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_ruta');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Servicio');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			$cant_rec = 10;
	} elsif ( $itemaux->getProperty('id_item') eq 305 || $itemaux->getProperty('id_item') eq 296 )
	{
		$cant_rec = 2;
	}
	#==== Header de la Columna Precio
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_puerto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Port');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	#==== Header de la Columna Precio
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_unidad');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Metric');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
	#==== Header de la Columna Precio
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_unidad');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Price');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Precio
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_descrip');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Remarks');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
	my $hidden = "";

    for (my $x_rec=0; $x_rec<$cant_rec; $x_rec++)
	 {
	 	
	    $listado_html .= "<tr>\n";

			
		my $combounidades =  &armoComboUnidades($itemaux->getProperty('id_unidad'));
			
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','id_port_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglo->[$x_rec]{'descripcion'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','h_id_port_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('value',$arreglo->[$x_rec]{'id_puerto'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$hidden.=$tag->gethtml();
	
	
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','id_sub_unidad_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$combounidades->gethtml());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		if ( $itemaux->getProperty('id_item') eq 301 )
		{
			#==== Detalle de la Columna rutas
			my $comborutas =  Std::ComboTabla->new($conexionbd->conexion(), 'id_ruta',
													'nav_transportation_routes' ,  'cod_route' , 'descripcio');
		
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','ruta_' . $x_rec);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$comborutas->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Campo tipo_cantidad de registros
			my $tag2 = Std::HTMLObject->new();	
			$tag2->setproperty('tipo','hidden');
			$tag2->setproperty('name','id_ruta_' . $x_rec);
			$tag2->setproperty('value',$cant_rec);
			my $atributos=undef;
			$tag2->setproperty('atributos',$atributos);
		
		}
		
        

		#==== Detalle de la Columna Precio
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','precio_unitario_' . $x_rec);
		##$campoaux->setproperty('value',$precio_unitario);
		$campoaux->setproperty('value','');
		my $atributos=undef;
		$atributos->{'size'}='12';
		$atributos->{'maxlength'}='7';
		##$atributos->{'onchange'} ='document.itemcotizacion.total_bruto_' . $x_rec . '.value=document.itemcotizacion.precio_unitario_' . $x_rec . '.value * document.itemcotizacion.cantidad_' . $x_rec . '.value; ';
		$campoaux->setproperty('atributos',$atributos);
		###$campoaux->setproperty('nulos','Y');
		$validaciones.= $campoaux->getvalidacionsubmit();
			
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','dato_precio_unitario_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$campoaux->gethtml());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
 
		#==== Detalle de la Columna Precio
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','remarks_' . $x_rec);
		##$campoaux->setproperty('value',$precio_unitario);
		$campoaux->setproperty('value','');
		my $atributos=undef;
		$atributos->{'size'}='50';
		$atributos->{'maxlength'}='360';
		##$atributos->{'onchange'} ='document.itemcotizacion.total_bruto_' . $x_rec . '.value=document.itemcotizacion.precio_unitario_' . $x_rec . '.value * document.itemcotizacion.cantidad_' . $x_rec . '.value; ';
		$campoaux->setproperty('atributos',$atributos);
		###$campoaux->setproperty('nulos','Y');
		$validaciones.= $campoaux->getvalidacionsubmit();
			
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','remarksreg_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$campoaux->gethtml());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
				
	   $listado_html .= "</tr>\n";   
	 }
	 
	 #==== Campo tipo_cantidad de registros
	my $tag2 = Std::HTMLObject->new();	
	$tag2->setproperty('tipo','hidden');
	$tag2->setproperty('name','h_cant_rec');
	$tag2->setproperty('value',$cant_rec);
	my $atributos=undef;
	$tag2->setproperty('atributos',$atributos);

    $listado_html .= "<tr>\n " . $tag2->gethtml()  . ' ' . $hidden ;
	$listado_html .= "</table>\n";
		
	
	return $listado_html;

}

sub tablaPrecioTrf
{
	my $itemaux 		=  shift; 
	my $id_tarifario 	=  shift;  
	
	#=== Cargo el Array de Puertos 
	my $query= Std::Query->new($conexionbd->conexion());
	my $stmt = "select r.id_puerto, p.descripcion as puerto
				from nav_transportation_routes r
				left join isa_puertos p on r.id_puerto = p.id_puerto 
				group by r.id_puerto, p.descripcion
	"; 

	$query->querymultiple($stmt);		
	my $arreglo_p	= $query->getfilas();		    
	my $cant_p   	= $query->getcantfilas();	
	
	my $listado_html	="";
	my $x_total = 0;
	my $hidden = "";

	for (my $x =0; $x<$cant_p; $x++)
	{
		
		#=== Cargo el Array de Puertos 
		my $query= Std::Query->new($conexionbd->conexion());
		my $stmt = "SELECT r.id_route,
			cod_route,
			route_desde,
			route_hasta,
			r.id_puerto,
			p.descripcion as puerto,
			m.id_metric,
			m.metric, 
			ir.val_desde,
			ir.val_hasta,
			td.importe,
			td.remarks,
			descripcio as ruta
			FROM nav_transportation_routes r
			left join isa_puertos p on r.id_puerto = p.id_puerto 
			left join nav_item_metrics m on m.id_item =  '".$itemaux."'  
			join nav_item_ranges ir on m.id_metric = ir.id_metric and ir.id_puerto = r.id_puerto and ir.id_item =  '".$itemaux."' 
			left join nav_tarifaVenta_det td on td.id_item =  '".$itemaux."' and td.id_metric = m.id_metric and td.val_desde = ir.val_desde and td.val_hasta = ir.val_hasta and td.id_puerto = r.id_puerto and td.id_route = r.id_route and td.id_tarifario = '".$id_tarifario."'
			where r.id_puerto = '".$arreglo_p->[$x]{'id_puerto'}."' 
			order by descripcion, descripcio, ir.val_desde
			
			"; 
	
		$query->querymultiple($stmt);		
		my $arreglo		= $query->getfilas();		    
		my $cant_rec   	= $query->getcantfilas();
	
		my $validaciones	="";
		my $cant 			= 1;
		
		$listado_html .= "<hr><p>".$arreglo_p->[$x]{'puerto'}." PORT</p><hr><BR>";
		
		$listado_html .= "<table width=\"800\" border=\"1\" cellpadding=\"2\" cellspacing=\"0\">\n";
	
		#==== Header de la Columna ruta
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_route');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Route');
		my $atributos=undef;
		$atributos->{'width'}='250'; 
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna ruta
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','cod_route');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Route code');
		my $atributos=undef;
		$atributos->{'width'}='250'; 
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();		

		#==== Header de la Columna metric
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_unidad');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Metric');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		#==== Header de la Columna cant_passangers
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_min_pas');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Min pax');
		my $atributos=undef;
		$atributos->{'width'}='100';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			
		
		#==== Header de la Columna cant_passangers
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_max_pass');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Max pax');
		my $atributos=undef;
		$atributos->{'width'}='100';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Precio
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_unidad');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Price');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		#==== Header de la Columna remarks
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_descrip');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Remarks');
		my $atributos=undef;
		$atributos->{'width'}='100';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			
		$listado_html .= "<tr>\n";
		
		for (my $x_rec=0; $x_rec<$cant_rec; $x_rec++)
		{
			
			$listado_html .= "<tr>\n";
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','route_' . $x_total);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglo->[$x_rec]{'ruta'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','route_' . $x_total);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglo->[$x_rec]{'cod_route'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','metric_' . $x_total);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglo->[$x_rec]{'metric'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','val_desde' . $x_total);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglo->[$x_rec]{'val_desde'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','val_hasta' . $x_total);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglo->[$x_rec]{'val_hasta'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','precio_unitario_' . $x_total);
			##$campoaux->setproperty('value',$precio_unitario);
			$campoaux->setproperty('value',$arreglo->[$x_rec]{'importe'});
			my $atributos=undef;
			$atributos->{'maxlength'}='7';
			$campoaux->setproperty('atributos',$atributos);
			###$campoaux->setproperty('nulos','Y');
			$validaciones.= $campoaux->getvalidacionsubmit();	
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','precio_unitario_' . $x_total);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$campoaux->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','remarks_' . $x_total);
			##$campoaux->setproperty('value',$precio_unitario);
			$campoaux->setproperty('value',$arreglo->[$x_rec]{'remarks'});
			my $atributos=undef;
			$atributos->{'maxlength'}='360';
			$campoaux->setproperty('atributos',$atributos);
			###$campoaux->setproperty('nulos','Y');
			$validaciones.= $campoaux->getvalidacionsubmit();		
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','remarks_' . $x_total);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$campoaux->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
					
			#==== Campos hidden
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','id_metric_' . $x_total);
			$tag->setproperty('value',$arreglo->[$x_rec]{'id_metric'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','val_desde_' . $x_total);
			$tag->setproperty('value',$arreglo->[$x_rec]{'val_desde'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','val_hasta_' . $x_total);
			$tag->setproperty('value',$arreglo->[$x_rec]{'val_hasta'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','id_puerto_' . $x_total);
			$tag->setproperty('value',$arreglo->[$x_rec]{'id_puerto'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();		
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','id_route_' . $x_total);
			$tag->setproperty('value',$arreglo->[$x_rec]{'id_route'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			
			$listado_html .= "</tr>\n";
			$x_total++;
		}
		
		$listado_html .= "</table>\n<br>";
		
	}	
	
	#==== Campo tipo_cantidad de registros
	my $tag2 = Std::HTMLObject->new();	
	$tag2->setproperty('tipo','hidden');
	$tag2->setproperty('name','h_cant_rec');
	$tag2->setproperty('value',$x_total);
	my $atributos=undef;
	$tag2->setproperty('atributos',$atributos);
	
	$listado_html .= "<tr>\n " . $tag2->gethtml()  . ' ' . $hidden ;
	
	return $listado_html;

}

sub tablaPrecioDelay
{
	my $itemaux 		=  shift; 
	my $id_tarifario 	=  shift;  
	
	#=== Cargo el Array de Puertos 
	my $query= Std::Query->new($conexionbd->conexion());
	my $stmt = "select r.id_puerto, p.descripcion as puerto
				from nav_item_ranges r
				left join isa_puertos p on r.id_puerto = p.id_puerto 
				group by r.id_puerto, p.descripcion
	"; 

	$query->querymultiple($stmt);		
	my $arreglo_p	= $query->getfilas();		    
	my $cant_p   	= $query->getcantfilas();	
	
	my $listado_html	="";

	my $x_total = 0;
	my $hidden = "";
	
	for (my $x =0; $x<$cant_p; $x++)
	{
		
		#=== Cargo el Array de Puertos 
		my $query= Std::Query->new($conexionbd->conexion());
		my $stmt = "SELECT 
			r.id_puerto,
			p.descripcion as puerto,
			r.id_metric as metric,
			r.id_metric,
			r.val_desde,
			r.val_hasta, 
			td.importe,
			td.remarks
			FROM nav_item_ranges r
			left join isa_puertos p on r.id_puerto = p.id_puerto 
			left join nav_tarifaVenta_det td on td.id_item =  '".$itemaux."' and td.id_metric = r.id_metric and td.val_desde = r.val_desde and td.val_hasta = r.val_hasta and td.id_puerto = r.id_puerto and td.id_tarifario = '".$id_tarifario."'
			where r.id_puerto = '".$arreglo_p->[$x]{'id_puerto'}."' and r.id_item = '".$itemaux." ' 
			order by descripcion, r.val_desde
			
			"; 
	
		$query->querymultiple($stmt);

		my $arreglo		= $query->getfilas();		    
		my $cant_rec   	= $query->getcantfilas();
	
		my $validaciones	="";
		my $cant 			= 1;
		
		$listado_html .= "<hr><p>".$arreglo_p->[$x]{'puerto'}." PORT</p><hr><BR>";
		
		$listado_html .= "<table width=\"600\" border=\"1\" cellpadding=\"2\" cellspacing=\"0\">\n";
	
		#==== Header de la Columna metric
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_unidad');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Metric');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		#==== Header de la Columna cant_passangers
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_min_pas');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Min pax');
		my $atributos=undef;
		$atributos->{'width'}='100';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			
		
		#==== Header de la Columna cant_passangers
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_max_pass');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Max pax');
		my $atributos=undef;
		$atributos->{'width'}='100';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Precio
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_unidad');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Price');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		#==== Header de la Columna remarks
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_descrip');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Remarks');
		my $atributos=undef;
		$atributos->{'width'}='100';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			
		$listado_html .= "<tr>\n";
		
		
		for (my $x_rec=0; $x_rec<$cant_rec; $x_rec++)
		{
			
			$listado_html .= "<tr>\n";
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','metric_' . $x_total);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglo->[$x_rec]{'metric'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','val_desde' . $x_total);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglo->[$x_rec]{'val_desde'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','val_hasta' . $x_total);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglo->[$x_rec]{'val_hasta'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','precio_unitario_' . $x_total);
			##$campoaux->setproperty('value',$precio_unitario);
			$campoaux->setproperty('value',$arreglo->[$x_rec]{'importe'});
			my $atributos=undef;
			$atributos->{'maxlength'}='7';
			$campoaux->setproperty('atributos',$atributos);
			###$campoaux->setproperty('nulos','Y');
			$validaciones.= $campoaux->getvalidacionsubmit();	
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','precio_unitario_' . $x_total);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$campoaux->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','remarks_' . $x_total);
			##$campoaux->setproperty('value',$precio_unitario);
			$campoaux->setproperty('value',$arreglo->[$x_rec]{'remarks'});
			my $atributos=undef;
			$atributos->{'maxlength'}='360';
			$campoaux->setproperty('atributos',$atributos);
			###$campoaux->setproperty('nulos','Y');
			$validaciones.= $campoaux->getvalidacionsubmit();		
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','remarks_' . $x_total);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$campoaux->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
					
			#==== Campos hidden
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','id_metric_' . $x_total);
			$tag->setproperty('value',$arreglo->[$x_rec]{'id_metric'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','val_desde_' . $x_total);
			$tag->setproperty('value',$arreglo->[$x_rec]{'val_desde'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','val_hasta_' . $x_total);
			$tag->setproperty('value',$arreglo->[$x_rec]{'val_hasta'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','id_puerto_' . $x_total);
			$tag->setproperty('value',$arreglo_p->[$x]{'id_puerto'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();		
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','id_route_' . $x_total);
			$tag->setproperty('value',0);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			
		$listado_html .= "</tr>\n"; 

		$x_total++;
		}
		
		$listado_html .= "</table>\n<br>";
	}	
	
	#==== Campo tipo_cantidad de registros
	my $tag2 = Std::HTMLObject->new();	
	$tag2->setproperty('tipo','hidden');
	$tag2->setproperty('name','h_cant_rec');
	$tag2->setproperty('value',$x_total);
	my $atributos=undef;
	$tag2->setproperty('atributos',$atributos);
	$listado_html .= "<tr>\n " . $tag2->gethtml()  . ' ' . $hidden ;
		
	return $listado_html;

}

sub tablaPrecioFee
{
	my $itemaux 	=  shift;
	my $cod_client 	=  shift;
	my $id_tarifario 	=  shift;
	
	#=== Cargo el Array de Puertos
	my $query= Std::Query->new($conexionbd->conexion());
	my $stmt = "SELECT r.*,
		td.importe,
		td.remarks
		FROM nav_crw_fee_ranges r
		left join nav_tarifaVenta_det td on td.id_item =  '".$itemaux."'  and  td.val_desde = r.val_desde and td.val_hasta = r.val_hasta and td.id_tarifario = '".$id_tarifario."' 

		where cod_client = '".$cod_client."' 

		order by val_desde
		
		"; 

	$query->querymultiple($stmt);		
	my $arreglo		= $query->getfilas();		    
	my $cant_rec   	= $query->getcantfilas();

    my $listado_html	="";
    my $validaciones	="";
	my $cant 			= 1;
	$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"0\">\n";

	#==== Header de la Columna item
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_item');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Item');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	

	#==== Header de la Columna val_desde
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_min_pas');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Crew range from');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
	
	#==== Header de la Columna val_hasta
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_max_pass');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Crew range to');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Precio
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_unidad');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Price');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna remarks
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_descrip');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Remarks');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
	my $hidden = "";
	 	
    $listado_html .= "<tr>\n";
	
	for (my $x_rec=0; $x_rec<$cant_rec; $x_rec++)
	{
	 	
	    $listado_html .= "<tr>\n";
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','route_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content','CREW-SIGN ON/OFF PORT AGENCY HANDLING FEE');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','val_desde' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglo->[$x_rec]{'val_desde'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','val_hasta' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglo->[$x_rec]{'val_hasta'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','precio_unitario_' . $x_rec);
		##$campoaux->setproperty('value',$precio_unitario);
		$campoaux->setproperty('value',$arreglo->[$x_rec]{'importe'});
		my $atributos=undef;
		$atributos->{'size'}='12';
		$atributos->{'maxlength'}='10';
		$campoaux->setproperty('atributos',$atributos);
		###$campoaux->setproperty('nulos','Y');
		$validaciones.= $campoaux->getvalidacionsubmit();	
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','precio_unitario_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$campoaux->gethtml());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','remarks_' . $x_rec);
		##$campoaux->setproperty('value',$precio_unitario);
		$campoaux->setproperty('value',$arreglo->[$x_rec]{'remarks'});
		my $atributos=undef;
		$atributos->{'size'}='50';
		$atributos->{'maxlength'}='360';
		$campoaux->setproperty('atributos',$atributos);
		###$campoaux->setproperty('nulos','Y');
		$validaciones.= $campoaux->getvalidacionsubmit();		
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','remarks_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$campoaux->gethtml());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
		#==== Campos hidden
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','id_metric_' . $x_rec);
		$tag->setproperty('value','UNI');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','val_desde_' . $x_rec);
		$tag->setproperty('value',$arreglo->[$x_rec]{'val_desde'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','val_hasta_' . $x_rec);
		$tag->setproperty('value',$arreglo->[$x_rec]{'val_hasta'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','id_puerto_' . $x_rec);
		$tag->setproperty('value',0);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();		
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','id_route_' . $x_rec);
		$tag->setproperty('value',0);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
	   $listado_html .= "</tr>\n";   
	}
	 
	 
	 #==== Campo tipo_cantidad de registros
	my $tag2 = Std::HTMLObject->new();	
	$tag2->setproperty('tipo','hidden');
	$tag2->setproperty('name','h_cant_rec');
	$tag2->setproperty('value',$cant_rec);
	my $atributos=undef;
	$tag2->setproperty('atributos',$atributos);

    $listado_html .= "<tr>\n " . $tag2->gethtml()  . ' ' . $hidden ;
	$listado_html .= "</table>\n";
		
	
	return $listado_html;

}

sub tablaPrecioHotel
{
	my $itemaux =  shift;
	my $id_tarifario =  shift;
	
	#=== Cargo el Array de Puertos
	my $query= Std::Query->new($conexionbd->conexion());
	my $stmt = "SELECT  i.descripcion as item, p.id_puerto, p.descripcion as puerto,
		m.id_metric,
		td.importe,
		td.remarks,
		m.metric
		FROM nav_item_metrics m
		left join isa_puertos p on 1 = 1 and cruable = 'Y'
		left join isa_items i on i.id_item = m.id_item
		left join nav_tarifaVenta_det td on td.id_item =  '".$itemaux."' and td.id_metric = m.id_metric and td.id_puerto = p.id_puerto and td.id_tarifario = '".$id_tarifario."' 

		where m.id_item =  '".$itemaux."'  and id_sucursal = '7'
		order by p.descripcion, metric
		"; 

	$Std::Config::debugging_digikol->ShowOnDebug('query tabla-: ' .$stmt  . '  <br>');

	$query->querymultiple($stmt);		
	my $arreglo		= $query->getfilas();		    
	my $cant_rec   	= $query->getcantfilas();

    my $listado_html	="";
    my $validaciones	="";
	my $cant 			= 1;
	$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"0\">\n";

	#==== Header de la Columna ruta
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_item');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Item');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna puerto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_puerto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Port');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	
	#==== Header de la Columna metric
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_unidad');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Metric');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
	#==== Header de la Columna Precio
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_unidad');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Price');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna remarks
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_descrip');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Remarks');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
	my $hidden = "";

    for (my $x_rec=0; $x_rec<$cant_rec; $x_rec++)
	 {
	 	
	    $listado_html .= "<tr>\n";
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','route_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglo->[$x_rec]{'item'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','port_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglo->[$x_rec]{'puerto'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','metric_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglo->[$x_rec]{'metric'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','precio_unitario_' . $x_rec);
		##$campoaux->setproperty('value',$precio_unitario);
		$campoaux->setproperty('value',$arreglo->[$x_rec]{'importe'});
		my $atributos=undef;
		$atributos->{'size'}='12';
		$atributos->{'maxlength'}='7';
		$campoaux->setproperty('atributos',$atributos);
		###$campoaux->setproperty('nulos','Y');
		$validaciones.= $campoaux->getvalidacionsubmit();	
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','precio_unitario_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$campoaux->gethtml());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','remarks_' . $x_rec);
		##$campoaux->setproperty('value',$precio_unitario);
		$campoaux->setproperty('value',$arreglo->[$x_rec]{'remarks'});
		my $atributos=undef;
		$atributos->{'size'}='50';
		$atributos->{'maxlength'}='360';
		$campoaux->setproperty('atributos',$atributos);
		###$campoaux->setproperty('nulos','Y');
		$validaciones.= $campoaux->getvalidacionsubmit();		
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','remarks_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$campoaux->gethtml());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
		#==== Campos hidden
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','id_metric_' . $x_rec);
		$tag->setproperty('value',$arreglo->[$x_rec]{'id_metric'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','val_desde_' . $x_rec);
		$tag->setproperty('value',0);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','val_hasta_' . $x_rec);
		$tag->setproperty('value',0);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','id_puerto_' . $x_rec);
		$tag->setproperty('value',$arreglo->[$x_rec]{'id_puerto'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();		
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','id_route_' . $x_rec);
		$tag->setproperty('value',0);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
	   $listado_html .= "</tr>\n";   
	 }
	 
	 #==== Campo tipo_cantidad de registros
	my $tag2 = Std::HTMLObject->new();	
	$tag2->setproperty('tipo','hidden');
	$tag2->setproperty('name','h_cant_rec');
	$tag2->setproperty('value',$cant_rec);
	my $atributos=undef;
	$tag2->setproperty('atributos',$atributos);

    $listado_html .= "<tr>\n " . $tag2->gethtml()  . ' ' . $hidden ;
	$listado_html .= "</table>\n";
		
	
	return $listado_html;

}



sub tablaPrecioImm
{
	my $itemaux =  shift;
	my $id_tarifario =  shift;
	
	#=== Cargo el Array de Puertos
	my $query= Std::Query->new($conexionbd->conexion());
	my $stmt = "SELECT  i.descripcion as item, 
		m.id_metric,
		td.importe,
		td.remarks,
		m.metric
		FROM nav_item_metrics m
		left join isa_items i on i.id_item = m.id_item
		left join nav_tarifaVenta_det td on td.id_item =  '".$itemaux."' and td.id_metric = m.id_metric and td.id_tarifario = '".$id_tarifario."' 
		where m.id_item =  '".$itemaux."' and id_sucursal = '7'
		order by i.descripcion, metric
		"; 

	$query->querymultiple($stmt);		
	$Std::Config::debugging_digikol->ShowOnDebug('query tabla: ' .$stmt  . '  <br>');

	my $arreglo		= $query->getfilas();		    
	my $cant_rec   	= $query->getcantfilas();

    my $listado_html	="";
    my $validaciones	="";
	my $cant 			= 1;
	$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"0\">\n";

	#==== Header de la Columna ruta
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_item');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Item');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna metric
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_unidad');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Metric');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
	#==== Header de la Columna Precio
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_unidad');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Price');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna remarks
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_descrip');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Remarks');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
	my $hidden = "";

    for (my $x_rec=0; $x_rec<$cant_rec; $x_rec++)
	 {
	 	
	    $listado_html .= "<tr>\n";
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','route_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglo->[$x_rec]{'item'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','metric_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglo->[$x_rec]{'metric'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','precio_unitario_' . $x_rec);
		##$campoaux->setproperty('value',$precio_unitario);
		$campoaux->setproperty('value',$arreglo->[$x_rec]{'importe'});
		my $atributos=undef;
		$atributos->{'size'}='12';
		$atributos->{'maxlength'}='7';
		$campoaux->setproperty('atributos',$atributos);
		###$campoaux->setproperty('nulos','Y');
		$validaciones.= $campoaux->getvalidacionsubmit();	
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','precio_unitario_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$campoaux->gethtml());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','remarks_' . $x_rec);
		##$campoaux->setproperty('value',$precio_unitario);
		$campoaux->setproperty('value',$arreglo->[$x_rec]{'remarks'});
		my $atributos=undef;
		$atributos->{'size'}='50';
		$atributos->{'maxlength'}='360';
		$campoaux->setproperty('atributos',$atributos);
		###$campoaux->setproperty('nulos','Y');
		$validaciones.= $campoaux->getvalidacionsubmit();		
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','remarks_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$campoaux->gethtml());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Campos hidden
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','id_metric_' . $x_rec);
		$tag->setproperty('value',$arreglo->[$x_rec]{'id_metric'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','val_desde_' . $x_rec);
		$tag->setproperty('value',0);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','val_hasta_' . $x_rec);
		$tag->setproperty('value',0);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','id_puerto_' . $x_rec);
		$tag->setproperty('value',0);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();		
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','id_route_' . $x_rec);
		$tag->setproperty('value',0);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
	   $listado_html .= "</tr>\n";   
	 }
	 
	 #==== Campo tipo_cantidad de registros
	my $tag2 = Std::HTMLObject->new();	
	$tag2->setproperty('tipo','hidden');
	$tag2->setproperty('name','h_cant_rec');
	$tag2->setproperty('value',$cant_rec);
	my $atributos=undef;
	$tag2->setproperty('atributos',$atributos);

    $listado_html .= "<tr>\n " . $tag2->gethtml()  . ' ' . $hidden ;
	$listado_html .= "</table>\n";
		
	
	return $listado_html;

}

sub armoTablatarifa
{
	 #=== tarifas
	my $query= Std::Query->new($conexionbd->conexion());
	my $stmt = "select *  from   nav_tarifaVenta_det  ";
	            
	 $query->querymultiple($stmt);		
	 my $arreglo		= $query->getfilas();		   
	 my $cant_rec   	= $query->getcantfilas();

    my $listado_html	="";
    my $validaciones	="";
	my $cant 			= 1;
	$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"0\">\n";

	
	#==== Header de la Columna item
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_serv');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Services');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
			
	#==== Header de la Columna Precio
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_unidad');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Unit Measure');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
	#==== Header de la Columna Precio
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_currency');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Currency');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Precio
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_price');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Price');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Precio
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_remarks');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Remarks');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
	

    for (my $x_rec=0; $x_rec<$cant_rec; $x_rec++)
	 {
	 	
	    $listado_html .= "<tr>\n";

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','id_service_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content','CREW IMMIGRATION');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	
		#==== Detalle de la Columna Precio
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','celda');
		$campoaux->setproperty('name','precio_unitario_' . $x_rec);
		##$campoaux->setproperty('value',$precio_unitario);
		$campoaux->setproperty('content','UNIDADES');
		my $atributos=undef;
		$atributos->{'size'}='12';
		$atributos->{'maxlength'}='7';
		##$atributos->{'onchange'} ='document.itemcotizacion.total_bruto_' . $x_rec . '.value=document.itemcotizacion.precio_unitario_' . $x_rec . '.value * document.itemcotizacion.cantidad_' . $x_rec . '.value; ';
		$campoaux->setproperty('atributos',$atributos);
		###$campoaux->setproperty('nulos','Y');
		$listado_html .= $campoaux->gethtml();
			
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','moneda_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content','USD');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		

		#==== Detalle de la Columna Precio
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','celda');
		$campoaux->setproperty('name','price' . $x_rec);
		##$campoaux->setproperty('value',$precio_unitario);
		$campoaux->setproperty('content', $arreglo->[$x_rec]{'importe'});
		my $atributos=undef;
		$atributos->{'size'}='50';
		$atributos->{'maxlength'}='50';
		##$atributos->{'onchange'} ='document.itemcotizacion.total_bruto_' . $x_rec . '.value=document.itemcotizacion.precio_unitario_' . $x_rec . '.value * document.itemcotizacion.cantidad_' . $x_rec . '.value; ';
		$campoaux->setproperty('atributos',$atributos);
		###$campoaux->setproperty('nulos','Y');
		$listado_html.=$campoaux->gethtml();
			
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','remarksreg_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglo->[$x_rec]{'remarks'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
				
	   $listado_html .= "</tr>\n";   
	 }

    $listado_html .= "<tr>\n";
	$listado_html .= "</table>\n";
		
	
	return $listado_html;

}

1;
