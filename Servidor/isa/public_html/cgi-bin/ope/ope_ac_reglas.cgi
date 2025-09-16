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
use Ope::Calculos;
use Ope::Sucursal;
use Ope::ReglaComercial;
use Std::HTMLObject;
use Mail::Sendmail;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="abm_acomerciales";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 					= Std::Parametros->new();
my $id_regla_input			= $param->getparam("id_regla");
my $id_sucursal_input		= $param->getparam("id_sucursal");
my $id_cliente_input		= $param->getparam("id_cliente");
my $id_linea_input			= $param->getparam("id_linea");
my $id_item_input			= $param->getparam("id_item");
my $vista_input				= $param->getparam("vista");
my $tipo_serv_input			= $param->getparam("tipo_serv");
my $formula_calculo_input 	= $param->getparam("formula_calculo");
my $action					= $param->getparam("action");
my $tipo_input				= "";


if (!($action))
	{$action = "consulta";}

$Std::Config::debugging_digikol->ShowOnDebug('ID_LINEA_INPUT  -> ' . $id_linea_input . '<br>');	
if (!tienePermisos($permisos, $action, $id_sucursal_input, $id_regla_input, $id_linea_input) and $action ne "actualizarGrillaPuertos") { 
	# No tiene Permisos...
	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	 
	 
	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Acuerdos Comerciales');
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
	my $id_sucursal		= shift;
	my $id_regla       = shift;
	my $linea           = shift;

	my $tienePermiso = 0;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Action -> ' . $action . '<br>');
	
	$Std::Config::debugging_digikol->ShowOnDebug('Regla en tienePermiso -> ' . $id_regla . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('Linea en tienePermiso -> ' . $linea . '<br>');

	if ((($action eq 'alta' or $action eq 'add' or $action eq 'generate'  ) and $id_regla eq "") # Nueva cotizacion
	    or (($action eq 'altaregla' or $action eq 'add_regla' 
		or $action eq 'altacliente' or $action eq 'asoc_cliente') and $id_regla ne "") # Nueva parada 
	    )
	{
		$tienePermiso = $permisos->tienepermiso('alta');
	} elsif ((($action eq 'edit_regla' or $action eq 'edit' or $action eq 'update' ) and $id_regla ne "") 
	   or ($action eq 'update_regla' and $id_regla ne "" and $linea ne "")) {
	            $Std::Config::debugging_digikol->ShowOnDebug( 'Tengo permisos de modificación....');
		$tienePermiso = $permisos->tienepermiso('modificacion');
	} elsif ( $action eq 'select' or  $action eq 'view' or $action eq 'view_regla' or $action eq 'consulta' or $action eq 'listar') {
		$tienePermiso = $permisos->tienepermiso('consulta');
	} elsif ($action eq 'close' or $action eq 'deletecliente' or $action eq 'cerrar') {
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

	if ( $action eq "select")
		{
	
			my $tempform = Std::Template->new();

			$tempform->setruta($Seg::Config::baseabmgenerico);
			$tempform->setheaderhtml(0);
			
			my $reglaaux = Ope::ReglaComercial->new($conexionbd->conexion());

			my $camposform;
			my $validaciones="";
			my $txt_errores = "";
			
			$camposform->{'botonera'}= $reglaaux->getBotonera($permisos, 'INICIAL');
			$camposform->{'detalle_template'}= 'Por favor, Seleccione una opcion para continuar';
			$camposform->{'txt_errores'}	= $txt_errores;
			
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
	
	}
	elsif ($action eq "alta")
		{
		    # -- --------------------------------------
            # -- Nueva Regla
            # -- --------------------------------------

			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formreglainicio);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			
			#==== Campo ID REGLA
			$camposform->{'id_regla'}	= ' Nuevo';
					
			#==== Campo ID SUCURSAL
			my $v_combo_sucursal 		= Std::ComboTabla->new($conexionbd->conexion(),	'id_sucursal',
																						'isa_sucursales' , 
																						'id_sucursal', 
																						'nombre_sucursal', 
																						$forminput->getfield('id_sucursal'),
																						'',
																						'',
																						'id_sucursal');			
			$camposform->{'id_sucursal'}	= $v_combo_sucursal->gethtml('N');
			$camposform->{'txt_errores'}	= $txt_errores;
						
			#==== Campo NOMBRE_REGLA
            my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nombre_regla');
			$campoaux->setproperty('value',$forminput->getfield('nombre_regla'));
			my $atributos=undef;
			$atributos->{'size'}='41';
			$atributos->{'maxlength'}='41';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','N');
			$camposform->{'nombre_regla'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo OBSERVACIONES
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','observaciones');
			$campoaux->setproperty('content',$forminput->getfield('observaciones'));
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'observaciones'} 	= $campoaux->gethtml();
			
			$camposform->{'tit_motivo_cierre'} 		= "";
			$camposform->{'motivo_cierre_regla'} 	= "";

			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Crear Acuerdo Comercial');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgireglas . "?action=generate";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "edit")
		{
		  	my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formreglainicio);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			
			my $sucursal_aux 		= Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal_input); 
			my $reglaaux 			= Ope::ReglaComercial->new($conexionbd->conexion(), $id_sucursal_input, $id_regla_input);
			
			#==== Campo ID REGLA
			$camposform->{'id_regla'}		= $reglaaux->getProperty('id_regla');
					
					
			$camposform->{'id_sucursal'}	= $sucursal_aux->getProperty('nombre_sucursal');
			$camposform->{'txt_errores'}	= $txt_errores;
						
			#==== Campo NOMBRE_REGLA
            my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nombre_regla');
			$campoaux->setproperty('value', $reglaaux->getProperty('nombre_regla'));
			my $atributos=undef;
			$atributos->{'size'}='41';
			$atributos->{'maxlength'}='41';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','N');
			$camposform->{'nombre_regla'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo OBSERVACIONES
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','observaciones');
			$campoaux->setproperty('content', $reglaaux->getProperty('observacion'));
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'observaciones'} 	= $campoaux->gethtml();
			
			$camposform->{'tit_motivo_cierre'} 		= "";
			$camposform->{'motivo_cierre_regla'} 	= "";

			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Actualizar Acuerdo Comercial');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgireglas . "?action=update&id_regla="
													. $id_regla_input
													. "&id_sucursal="
													.  $id_sucursal_input;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "cerrar")
		{
		  	my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formreglainicio);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			
			my $sucursal_aux 		= Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal_input); 
			my $reglaaux 			= Ope::ReglaComercial->new($conexionbd->conexion(), $id_sucursal_input, $id_regla_input);
			
			#==== Campo ID REGLA
			$camposform->{'id_regla'}			= $reglaaux->getProperty('id_regla');
			$camposform->{'id_sucursal'}		= $sucursal_aux->getProperty('nombre_sucursal');
			$camposform->{'txt_errores'}		= $txt_errores;
			$camposform->{'nombre_regla'} 		= $reglaaux->getProperty('nombre_regla');
			$camposform->{'observaciones'} 		= $reglaaux->getProperty('observacion');
			$camposform->{'tit_motivo_cierre'} 	= 'Motivo de Cierre';
			
			#==== Campo Motivo de Cierre
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','motivo_cierre_regla');
			$campoaux->setproperty('content', $reglaaux->getProperty('observaciones'));
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'motivo_cierre_regla'} 	= $campoaux->gethtml();

			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Cerrar Acuerdo Comercial');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgireglas . "?action=close&id_regla="
													. $id_regla_input
													. "&id_sucursal="
													.  $id_sucursal_input;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
			
		}	
	elsif ($action eq "update")
		{			
			#Grabo la regla comercial
			my $reglaaux	= Ope::ReglaComercial->new($conexionbd->conexion(), $id_sucursal_input, $id_regla_input);

			my $nombre_acuerdo_viejo = $reglaaux->getProperty('nombre_regla');

			$reglaaux->setProperty('nombre_regla',	$forminput->getfield('nombre_regla'));
			$reglaaux->setProperty('observacion',	$forminput->getfield('observaciones'));
			$reglaaux->setProperty('usuario_modif', $usuario->getProperty('id_usuario') );
			
			
			$Std::Config::debugging_digikol->ShowOnDebug(' ope_ac_reglas.cgi -> *** update ***  <br>');
			my $errores="";
			$errores.=$reglaaux->actualizoCabeceraRegla();
			
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la generación de la regla:<br><br>" . $errores;
				 ##$pantalla .= "<br><br>Para visualizarla <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a>";
				 ##$pantalla .= "<br>Para eliminarla <a href=\"" . $Ope::Config::cgicotizar . "?action=delete&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a></span>";
				}
			else
				{
					$pantalla = "El Acuerdo Comercial se ha modificado con éxito.<br><br>Para visualizarla <a href=\"" . 
										$Ope::Config::cgireglas . "?action=view&id_sucursal=" . $reglaaux->getProperty('id_sucursal')
																				. "&id_regla=" . $reglaaux->getProperty('id_regla') 
																				. "\">Click Aquí</a>";
					
					&mandoMailRegla($action, $forminput->getfield('nombre_regla'), '', '', '',$nombre_acuerdo_viejo);	

				}
		}
	
	elsif ($action eq "close")
		{			
			#Grabo la regla comercial
			my $reglaaux	= Ope::ReglaComercial->new($conexionbd->conexion(), $id_sucursal_input, $id_regla_input);
			$reglaaux->setProperty('motivo_cierre_regla',	$forminput->getfield('motivo_cierre_regla'));
			$reglaaux->setProperty('usuario_modif', $usuario->getProperty('id_usuario') );
			
			$Std::Config::debugging_digikol->ShowOnDebug(' ope_ac_reglas.cgi -> *** close ***  <br>');
			my $errores="";
			$errores.=$reglaaux->cierroRegla();
			
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la generación de la regla:<br><br>" . $errores;
				 ##$pantalla .= "<br><br>Para visualizarla <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a>";
				 ##$pantalla .= "<br>Para eliminarla <a href=\"" . $Ope::Config::cgicotizar . "?action=delete&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a></span>";
				}
			else
				{
					$pantalla = "El Acuerdo Comercial se ha cerrado con éxito.<br><br>Para visualizarla <a href=\"" . 
										$Ope::Config::cgireglas . "?action=view&id_sucursal=" . $reglaaux->getProperty('id_sucursal')
																				. "&id_regla=" . $reglaaux->getProperty('id_regla') 
																				. "\">Click Aquí</a>";
				
					&mandoMailRegla($action, '', $id_regla_input);	

				
				}
		}
			
		
		
	elsif ($action eq "altacliente")
		{
		    # -- --------------------------------------
            # -- Asocio cliente a acuerdo comercial
            # -- --------------------------------------

			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formreglascliente);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			
			my $sucursal_aux 		= Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal_input); 
			my $reglaaux 			= Ope::ReglaComercial->new($conexionbd->conexion(), $id_sucursal_input, $id_regla_input);

			
			(my $suc,$camposform->{'id_cliente'},$camposform->{'script_combos_cliente'})= 
														$sucursal_aux->armoComboSucursalesClientes(
														1,$forminput->getfield('id_cliente'),
														'id_sucursal', 'id_cliente', 'reglacliente', 
														$usuario->getProperty('id_usuario') 
														, '', 'buscador', 'A');
			
			# my $v_combo_clientes 	= Std::ComboTabla->new($conexionbd->conexion(),'id_cliente', 
											# $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaclientes .
																# " WHERE FECHA_INHA = '1800-01-01 00:00:00.000' ",
																# $Tango::Config::campo_id_cliente , 
																# $Tango::Config::campo_desc_cliente_solo, 
																# $forminput->getfield('id_cliente'),'','');
			# $camposform->{'id_cliente'}	= $v_combo_clientes->gethtml('N');													
						
			$camposform->{'txt_errores'}	= $txt_errores;
						
			#==== Campo SUCURSAL
            $camposform->{'id_sucursal'} 	= $sucursal_aux->getProperty('nombre_sucursal');
						
						
			#==== Campo NOMBRE_REGLA
            $camposform->{'id_regla'} 		= $reglaaux->getProperty('nombre_regla');
			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Asociar a Acuerdo Comercial');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgireglas . "?action=asoc_cliente&id_regla="
													. $id_regla_input
													. "&id_sucursal="
													.  $id_sucursal_input;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}		
	elsif ($action eq "altaregla" )
		
		{
			$Std::Config::debugging_digikol->ShowOnDebug('Alta Regla .... <br>');
			my $reglaaux	= Ope::ReglaComercial->new($conexionbd->conexion(),$id_sucursal_input, $id_regla_input);
			
			$Std::Config::debugging_digikol->ShowOnDebug('Alta Regla ....' .  $id_regla_input . '<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('Alta sucursal ....' .  $id_sucursal_input . '<br>');
			my $tempform = Std::Template->new();
			$tempform->setruta($Ope::Config::formregla);
			$tempform->setheaderhtml(0);
		
			my $txt_boton;
			my $camposform;
			my $validaciones="";
			$camposform->{'item'} = '';
			$camposform->{'txt_errores'}	= $txt_errores ;
			# $camposform->{'tabla'}			= "";  

			# #==== Campo id regla
			$camposform->{'id_regla'}	= $reglaaux->getProperty('id_regla');
			
			my $onchange_item 	=  "reloadGrillaPuertos();";
			my $onchange 		=  "reloadGrillaPuertos(1);";
			##my $onchange =  "window.location ='".$Ope::Config::cgireglas . "?action=altaregla&id_sucursal=". $id_sucursal_input. "&id_regla=". $id_regla_input ."&id_item='+ document.getElementById('id_item').value; ";
		
			my $v_combo_item					= Std::ComboTabla->new($conexionbd->conexion(),	'id_item',
																						'isa_items 
																						WHERE id_sucursal = ' . $reglaaux->getProperty('id_sucursal')  
																						. ' AND bonificable = 1 ' , 
																						'id_item', 
																						'descripcion', 
																						$id_item_input,'','','','',$onchange_item);		
			$camposform->{'id_item'}			= $v_combo_item->gethtml('Y');																				
			


			##my $onchange =  "window.location ='".$Ope::Config::cgireglas . "?action=altaregla&id_sucursal=". $id_sucursal_input. "&id_regla=". $id_regla_input ."&id_item='+ document.getElementById('id_item').value+'&tipo_serv='+ document.getElementById('tipo_serv').value+'&formula_calculo='+ document.getElementById('formula_calculo').value; ";
			
			my $tipo_serv;
			my $formula_calculo;
			
			if ($tipo_serv_input or $formula_calculo_input){
				$tipo_serv = $tipo_serv_input;
			 	$formula_calculo = $formula_calculo_input;	
			}else{
				($tipo_serv, $formula_calculo) = $reglaaux->getTipoForm($id_item_input);
			}
			
			my $v_combo_tipo_servicios			= Std::ComboTabla->new($conexionbd->conexion(),	'tipo_serv',
																						'isa_tipo_servicios ', 
																						'id_tipo_serv', 
																						'descrip_tipo_serv', 
																						$tipo_serv,'','','','',$onchange);		
																						
			$camposform->{'tipo_serv'}			= $v_combo_tipo_servicios->gethtml('Y');
			
			my $v_combo_fc						= &armocomboformulaCalculo('formula_calculo',$formula_calculo,'',$onchange);
			$camposform->{'formula_calculo'}	= $v_combo_fc->gethtml();
			
					
						
			#==== Campo Valor1
            # my $campoaux = Std::HTMLObject->new();	
			# $campoaux->setproperty('tipo','text');
			# $campoaux->setproperty('name','valor');
			# $campoaux->setproperty('value',$forminput->getfield('valor1'));
			# my $atributos=undef;
			# $atributos->{'size'}='41';
			# $atributos->{'maxlength'}='41';
			# $campoaux->setproperty('atributos',$atributos);
			# $campoaux->setproperty('nulos','N');
			# $camposform->{'valor1'} 	= $campoaux->gethtml();
			# $validaciones.= $campoaux->getvalidacionsubmit();
			
			($camposform->{'tabla_puertos'}, $validaciones )	= $reglaaux->ArmoTablaPuertosRegla($id_item_input,$forminput,$tipo_serv,$formula_calculo);

						
			
			# #==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Crear Regla');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			$camposform->{'action_form'}	= $Ope::Config::cgireglas . "?action=add_regla&id_sucursal="
												. $id_sucursal_input
												. "&id_regla=" 
												. $id_regla_input;

				
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		 }		
	elsif ($action eq "generate")
		{			
			#Grabo la regla comercial
			my $reglaaux	= Ope::ReglaComercial->new($conexionbd->conexion());
			$reglaaux->setProperty('id_sucursal',	$forminput->getfield('id_sucursal'));
			$reglaaux->setProperty('nombre_regla',	$forminput->getfield('nombre_regla'));
			$reglaaux->setProperty('usuario_alta',	$usuario->getProperty('id_usuario'));
			$reglaaux->setProperty('observacion',	$forminput->getfield('observaciones'));
			
			$Std::Config::debugging_digikol->ShowOnDebug(' ope_ac_reglas.cgi -> *** generate ***  <br>');
			my $errores="";
			$errores.=$reglaaux->graboCabeceraRegla();
			
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la generación de la regla:<br><br>" . $errores;
				 ##$pantalla .= "<br><br>Para visualizarla <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a>";
				 ##$pantalla .= "<br>Para eliminarla <a href=\"" . $Ope::Config::cgicotizar . "?action=delete&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a></span>";
				}
			else
				{$pantalla = "El Acuerdo Comercial se ha generado con éxito.<br><br>Para visualizarla <a href=\"" . 
										$Ope::Config::cgireglas . "?action=view&id_sucursal=" . $reglaaux->getProperty('id_sucursal')
																				. "&id_regla=" . $reglaaux->getProperty('id_regla') 
																				. "\">Click Aquí</a>";
				&mandoMailRegla($action, $forminput->getfield('nombre_regla'));															
				}
		}
	
	elsif ($action eq "update_regla")
		{			
			#Actualizo Regla
			my $reglaaux	= Ope::ReglaComercial->new($conexionbd->conexion(),$id_sucursal_input, $id_regla_input);
			
			$Std::Config::debugging_digikol->ShowOnDebug(' TIPO SERVICIO -> ' . $forminput->getfield('tipo_serv') . '  <br>');
			my $validacion = "";
			$validacion  = $reglaaux->actualizoRegla(
										$id_linea_input,
										$forminput->getfield('id_puerto'),
										$forminput->getfield('id_item'),
										$forminput->getfield('tipo_serv'),
										$forminput->getfield('formula_calculo'),
										##$forminput->getfield('formula'),
										$forminput->getfield('valor1'),
										$forminput->getfield('valor2'),
										$forminput->getfield('observaciones'),
										$usuario->getProperty('id_usuario')
									);
									
			if ( !$validacion)						
			{
					$pantalla = "La regla se ha actualizado exitosamente.<br><br><a href=\"" . $Ope::Config::cgireglas . 
										"?action=view&id_regla=" . $reglaaux->getProperty('id_regla') . 
										"&id_sucursal=" . $reglaaux->getProperty('id_sucursal') . 
										"\">Click Aquí</a> para volver al Acuerdo Comercial";			
			}							
		}
	
	elsif ($action eq "add_regla")
		{			
			# #Grabo la cotización por Default
			my $reglaaux	= Ope::ReglaComercial->new($conexionbd->conexion(), $id_sucursal_input, $id_regla_input);
			
			my $query_tran    = Std::Query->new($conexionbd->{'CONEXION'});
			$query_tran->inittran(); 	
	
	
					
			my $cant_rec = $forminput->getfield('cant_puertos');
			
			$reglaaux->setProperty('id_regla',			$id_regla_input);
			$reglaaux->setProperty('id_sucursal',		$id_sucursal_input);
			$reglaaux->setProperty('id_item', 			$forminput->getfield('id_item'));
			$reglaaux->setProperty('tipo_serv', 		$forminput->getfield('tipo_serv'));
			$reglaaux->setProperty('formula_calculo', 	$forminput->getfield('formula_calculo'));
			
			$reglaaux->deleteReglaLineas($query_tran);		

			for ( my $x_rec=0; $x_rec < $cant_rec ; $x_rec++)
			{
													
				$reglaaux->setProperty('id_puerto',	$forminput->getfield('id_puerto_' . $x_rec));
				
				my $precio_unitario = $forminput->getfield('precio_unitario_' . $x_rec);
				my $observaciones	= $forminput->getfield('observaciones_' . $x_rec);
				
				$reglaaux->setProperty('precio_unitario', $precio_unitario);
				$reglaaux->setProperty('observaciones', $observaciones);

				# #Grabo
				if ($precio_unitario or $precio_unitario eq '0'){
					$txt_errores .= $reglaaux->graboDetalleRegla($query_tran);
				}
				
			}  ### En for
			
			$txt_errores .= $reglaaux->updateCabeceraRegla($query_tran, $usuario->getProperty('id_usuario'));
			
			if (!$txt_errores){
				
				$query_tran->committran();
	
				$pantalla = "Los valores del acuerdo comercial han sido actualizados con éxito. <br><br>Para visualizar la regla haga <a href=\"" . 
				$Ope::Config::cgireglas . "?action=view&id_regla=" . $reglaaux->getProperty('id_regla') .
				"&id_sucursal=" . $reglaaux->getProperty('id_sucursal') . "\">Click Aquí</a>";
				
				&mandoMailRegla($action, '', $reglaaux->getProperty('id_regla'), $forminput->getfield('id_cliente'), $forminput->getfield('id_item'));															
			}else{
				$query_tran->rollbacktran();
	
				$pantalla = "Ocurrió un error al actualizar la regla comercial. <br><br>Para visualizar la regla <a href=\"" . 
				$Ope::Config::cgireglas . "?action=view&id_regla=" . $reglaaux->getProperty('id_regla') .
				"&id_sucursal=" . $reglaaux->getProperty('id_sucursal') . "\">Click Aquí</a>";
			}
			
		}
	elsif ($action eq "asoc_cliente")
		{			
			# Grabo la cotización por Default 
			my $reglaaux	= Ope::ReglaComercial->new($conexionbd->conexion(), $id_sucursal_input, $id_regla_input);
			
			my $txt_errores = $reglaaux->graboClienteRegla($forminput->getfield('id_cliente'));

			if (!$txt_errores)
			{
				$pantalla = "El cliente se a asociado con éxito.<br><br>Para visualizar la regla <a href=\"" . 
					$Ope::Config::cgireglas . "?action=view&id_regla=" . $reglaaux->getProperty('id_regla') .
													"&id_sucursal=" . $reglaaux->getProperty('id_sucursal') . "\">Click Aquí</a>";
				&mandoMailRegla($action, $forminput->getfield('nombre_regla'), $reglaaux->getProperty('id_regla'), $forminput->getfield('id_cliente'));															

			
			} else {
				$pantalla = "El cliente no pudo asociarse por los siguientes errores:<br><br>" . 
					$txt_errores  . "<br>Para visualizar la regla <a href=\"" . 
					$Ope::Config::cgireglas . "?action=view&id_regla=" . $reglaaux->getProperty('id_regla') .
													"&id_sucursal=" . $reglaaux->getProperty('id_sucursal') . "\">Click Aquí</a>";
			}
		}	
	elsif ($action eq "deletecliente")
		{			
			# Grabo la cotización por Default
			my $reglaaux	= Ope::ReglaComercial->new($conexionbd->conexion(), $id_sucursal_input, $id_regla_input);
			
			my $txt_errores = $reglaaux->borroClienteRegla($id_cliente_input);

			if (!$txt_errores)
			{
				$pantalla = "El cliente se ha eliminado con éxito.<br><br>Para visualizar la regla <a href=\"" . 
					$Ope::Config::cgireglas . "?action=view&id_regla=" . $reglaaux->getProperty('id_regla') .
													"&id_sucursal=" . $reglaaux->getProperty('id_sucursal') . "\">Click Aquí</a>";
			
				&mandoMailRegla($action, '', $id_regla_input, $id_cliente_input);															

			
			}
		}		
	elsif($action eq "consulta")
		{
			my $tempform = Std::Template->new();

			$tempform->setruta($Ope::Config::formconsreglas);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";

			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion()); 
			my $reglaaux = Ope::ReglaComercial->new($conexionbd->conexion()); 
			#==== Campo Puerto
			($camposform->{'id_sucursal'},$camposform->{'id_cliente'},$camposform->{'script_combos'})= 
										$sucursal_aux->armoComboSucursalesClientes(1 ,"", 'id_sucursal', 'id_cliente', 'consreglas',
															$usuario->getProperty('id_usuario'), 'and isuc.id_sucursal = 1', 'buscador', 'A');
										
            my $v_combo_reglas 		= Std::ComboTabla->new($conexionbd->conexion(),'id_regla', 'isa_ac_reglas_cab  WHERE fecha_cierre is NULL ' 
															, 'id_regla', 'nombre_regla', $forminput->getfield('id_regla'),'','');
			
			$camposform->{'id_regla'}	= $v_combo_reglas->gethtml('Y');
			my $v_combo_estado_regla	= $reglaaux->comboEstadoReglas('id_estado');
			$camposform->{'id_estado'}	= $v_combo_estado_regla->gethtml('Y');
			
			my $v_combo_puertos 		= Std::ComboTabla->new($conexionbd->conexion(),'id_puerto', 'isa_puertos  WHERE bonificable = 1 ' 
										, 'id_puerto', 'descripcion', $forminput->getfield('id_puerto'),'','');
			$camposform->{'puerto'}		= $v_combo_puertos->gethtml('Y');
			
			my $v_combo_items	 		= Std::ComboTabla->new($conexionbd->conexion(),'id_item', 'isa_items  WHERE bonificable = 1 and id_sucursal = 1 group by id_item, descripcion ' 
															, 'id_item', 'descripcion', $forminput->getfield('id_item'),'','');
			$camposform->{'item'}		= $v_combo_items->gethtml('Y');
				
			
			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'txt_botonera'}	= $reglaaux->getBotonera($permisos, 'INICIAL');
			

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Ope::Config::cgireglas . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "listar")
		{
			my $tempform = Std::Template->new();

			$tempform->setruta($Seg::Config::baseabmgenerico);
			$tempform->setheaderhtml(0);
			
			my $reglaaux = Ope::ReglaComercial->new($conexionbd->conexion());
			
			my $cant_ac 		= 0;
			my $arreglo_ac;
			
			my $camposform;
			my $validaciones="";
			my $txt_errores = "";
			
			($cant_ac, $arreglo_ac) = &ArmoConsulta($forminput);
			
			if ( $cant_ac eq '0')
			{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">No hay Acuerdos Comerciales para la selección realizada <br><br>" ;
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			}
			else{
				$pantalla = &listoAC($cant_ac, $arreglo_ac);
			}
			
			$camposform->{'botonera'}= $reglaaux->getBotonera($permisos, 'INICIAL');
			$camposform->{'detalle_template'}= $pantalla;
			$camposform->{'txt_errores'}	= $txt_errores;
			
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
			
			
				
		}	
	elsif ($action eq "edit_regla")
	 {
			my $camposform; 
			my $validaciones=""; 

			my $reglaaux	= Ope::ReglaComercial->new($conexionbd->conexion(),$id_sucursal_input, $id_regla_input);
			
			my $tempform = Std::Template->new();
			$tempform->setruta($Ope::Config::formregla);
			$tempform->setheaderhtml(0);

			$Std::Config::debugging_digikol->ShowOnDebug('  Edit_regla-> Linea : ' .  $id_linea_input. ' <br>');
			$txt_errores = $reglaaux->GetDatosLinea($id_linea_input);
			
			$camposform->{'txt_errores'}	= $txt_errores;
						
			# $Std::Config::debugging_digikol->ShowOnDebug('  Edit -> Cliente : ' .  $cotizacion->getProperty('id_cliente'). ' <br>');
			
			# #==== Campo ID OPERACION
			$camposform->{'id_regla'}	= $id_regla_input;
			
			my $v_combo_puerto	= Std::ComboTabla->new($conexionbd->conexion(),	'id_puerto',
																						'isa_puertos' , 
																						'id_puerto', 
																						'descripcion', 
																						$reglaaux->getProperty('id_puerto'),'','');
			$camposform->{'id_puerto'}	= $v_combo_puerto->gethtml('Y');																			


			$camposform->{'item'} = $reglaaux->getProperty('item');

			#==== Campo hidden id_operacion
			my $campoaux = Std::HTMLObject->new();	   
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_item');
			$campoaux->setproperty('value',$reglaaux->getProperty('id_item'));
			$camposform->{'id_item'}	= $campoaux->gethtml();			
			
			my $onchange =  "reloadGrillaPuertos(1);";
			##my $onchange =  "window.location ='".$Ope::Config::cgireglas . "?action=edit_regla&id_sucursal=". $id_sucursal_input. "&id_regla=". $id_regla_input ."&id_item='+ document.getElementById('id_item').value+'&tipo_serv='+ document.getElementById('tipo_serv').value+'&formula_calculo='+ document.getElementById('formula_calculo').value; ";
			
			my $tipo_serv;
			my $formula_calculo;
			
			
			if ($tipo_serv_input or $formula_calculo_input){
				$tipo_serv = $tipo_serv_input;
			 	$formula_calculo = $formula_calculo_input;	
			}else{
				($tipo_serv, $formula_calculo) = $reglaaux->getTipoForm($reglaaux->getProperty('id_item'));
			}
			
			my $v_combo_tipo_servicios			= Std::ComboTabla->new($conexionbd->conexion(),	'tipo_serv',
																						'isa_tipo_servicios ', 
																						'id_tipo_serv', 
																						'descrip_tipo_serv', 
																						$tipo_serv,'','','','',$onchange);
																						
			$camposform->{'tipo_serv'}			= $v_combo_tipo_servicios->gethtml('N');
			
			($camposform->{'tabla_puertos'}, $validaciones )	= $reglaaux->ArmoTablaPuertosRegla($reglaaux->getProperty('id_item'),$forminput,$tipo_serv,$formula_calculo);
			
			my $v_combo_fc						= &armocomboformulaCalculo('formula_calculo',$formula_calculo,'N',$onchange);
			$camposform->{'formula_calculo'}	= $v_combo_fc->gethtml();
			
			
			#==== Campo FORMULA
            # my $campoaux = Std::HTMLObject->new();	
			# $campoaux->setproperty('tipo','text');
			# $campoaux->setproperty('name','formula');
			# $campoaux->setproperty('value',$reglaaux->getProperty('formula'));
			# my $atributos=undef;
			# $atributos->{'size'}='41';
			# $atributos->{'maxlength'}='41';
			# $campoaux->setproperty('atributos',$atributos);
			# $campoaux->setproperty('nulos','N');
			# $camposform->{'formula'} 	= $campoaux->gethtml();
			# $validaciones.= $campoaux->getvalidacionsubmit();
			
						
			#==== Campo Valor1
            my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','valor1');
			$campoaux->setproperty('value',$reglaaux->getProperty('valor1'));
			my $atributos=undef;
			$atributos->{'size'}='41';
			$atributos->{'maxlength'}='41';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','N');
			$camposform->{'valor1'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
						
			#==== Campo Valor2
            my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','valor2');
			$campoaux->setproperty('value',$reglaaux->getProperty('valor2'));
			my $atributos=undef;
			$atributos->{'size'}='41';
			$atributos->{'maxlength'}='41';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'valor2'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Campo OBSERVACIONES
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','observaciones');
			$campoaux->setproperty('content',$reglaaux->getProperty('observacion'));
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'observaciones'} 	= $campoaux->gethtml();			
			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Actualizar Regla');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgireglas . "?action=add_regla&id_regla=" . $id_regla_input
																		. "&id_sucursal=" . $id_sucursal_input;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
					
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "view_regla")
	 {
			my $camposform;
			my $validaciones="";

			my $reglaaux	= Ope::ReglaComercial->new($conexionbd->conexion(),$id_sucursal_input, $id_regla_input);
			
			my $tempform = Std::Template->new();
			$tempform->setruta($Ope::Config::formreglaver);
			$tempform->setheaderhtml(0);


			
			$Std::Config::debugging_digikol->ShowOnDebug('  Edit_regla-> Linea : ' .  $id_linea_input. ' <br>');
			$txt_errores = $reglaaux->GetDatosLinea($id_linea_input);
			
			$camposform->{'txt_errores'}	= $txt_errores;
						
			# $Std::Config::debugging_digikol->ShowOnDebug('  Edit -> Cliente : ' .  $cotizacion->getProperty('id_cliente'). ' <br>');
			
			# #==== Campo ID OPERACION
			$camposform->{'id_regla'}	= $id_regla_input;
			
			my $v_combo_puerto					= Std::ComboTabla->new($conexionbd->conexion(),	'id_puerto',
																						'isa_puertos' , 
																						'id_puerto', 
																						'descripcion', 
																						$reglaaux->getProperty('id_puerto'),'','');
			$camposform->{'id_puerto'}			= $v_combo_puerto->gethtml('', 'consulta');																			

			my $v_combo_item					= Std::ComboTabla->new($conexionbd->conexion(),	'id_item',
																						'isa_items WHERE id_sucursal = ' 
																						. $reglaaux->getProperty('id_sucursal') , 
																						'id_item', 
																						'descripcion', 
																						$reglaaux->getProperty('id_item'),'','');		
			$camposform->{'id_item'}			= $v_combo_item->gethtml('', 'consulta');																				
			
			my $v_combo_tipo_servicios			= Std::ComboTabla->new($conexionbd->conexion(),	'tipo_serv',
																						'isa_tipo_servicios ', 
																						'id_tipo_serv', 
																						'descrip_tipo_serv', 
																						$reglaaux->getProperty('tipo_serv'),'','');	
																						
			$camposform->{'tipo_serv'}			= $v_combo_tipo_servicios->gethtml('', 'consulta');	
			
			my $v_combo_fc						= &armocomboformulaCalculo('formula_calculo',$reglaaux->getProperty('formula_calculo'));
			$camposform->{'formula_calculo'}	= $v_combo_fc->getdescripcion($reglaaux->getProperty('formula_calculo'));
			
		
			#==== Campo FORMULA
          	##$camposform->{'formula'} 	= $reglaaux->getProperty('formula');
						
						
			#==== Campo Valor1
           	$camposform->{'valor1'} 	= $reglaaux->getProperty('valor1');
					
						
			#==== Campo Valor2
            ##$camposform->{'valor2'} 	= $reglaaux->getProperty('valor2');
			
			
			#==== Campo OBSERVACIONES
			
			$camposform->{'observaciones'} 	= $reglaaux->getProperty('observacion_linea');			
			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Volver');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgireglas . "?action=view&id_regla=" . $id_regla_input
																		. "&id_sucursal=" . $id_sucursal_input;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
					
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}		
	 elsif ($action eq "view")
		 {
			
			my $reglaaux	= Ope::ReglaComercial->new($conexionbd->conexion(),$id_sucursal_input, $id_regla_input);
			my $tempform = Std::Template->new();
			$tempform->setruta($Ope::Config::formreglaview);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'id_regla'}		= $reglaaux->getProperty('id_regla');
			$camposform->{'nombre_regla'}	= $reglaaux->getProperty('nombre_regla');
			my $obj_sucursal 	= Ope::Sucursal->new($conexionbd->conexion(), $reglaaux->getProperty('id_sucursal'));
			$camposform->{'id_sucursal'}	= $obj_sucursal->getProperty('nombre_sucursal');
			$camposform->{'observacion'}	= $reglaaux->getProperty('observacion');
			$camposform->{'fecha_alta'}		= $reglaaux->getProperty('fecha_alta');
			$camposform->{'usuario_alta'}	= $reglaaux->getProperty('usuario_alta');
			$camposform->{'fecha_modif'}	= $reglaaux->getProperty('fecha_mod');
			$camposform->{'usuario_modif'}	= $reglaaux->getProperty('usuario_modif');
			$camposform->{'fecha_cierre'}	= $reglaaux->getProperty('fecha_cierre');
			
			
			(my $tablareglas, my $validacionesregla) 		= $reglaaux->GetTablaReglas($action, $permisos);
			(my $tablaclientes, my $validacionesclientes) 	= $reglaaux->GetTablaClientesRegla($permisos);

			$camposform->{'botonera_ac_comercial'} = '';
            #$camposform->{'botonera_operacion'} = $cotizacion->getBotonera('GRANDE');
			$camposform->{'botonera_reglas'} 	= $reglaaux->getBotoneraReglas('GRANDE', $permisos);

			$camposform->{'tabla'} 			=  $tablareglas 	. "<br>" ;
			$camposform->{'tabla_cliente'} 	=  $tablaclientes 	. "<br>" ;

            
			# #==== Botón
 			# if ( $cotizacion->SePuedeEditar() && ($parada_input ne "RESUMEN")  && ($parada_input ne ""))
 				# {
				
					# ## Nuevo
					# my $infoparada;
					# if ( $parada_input ne "")
					# {
						# $infoparada = $cotizacion->GetDatosParada($action, $parada_input);
					# } 
					# ## 
					# ## Acá tengo que modificar ,  el action y luego preguntar arriba por el botón seleccionado.
					# $camposform->{'action_form'}	= $Ope::Config::cgicotizar . "?action=altaitem" . 
														# "&id=" 				. $cotizacion->getProperty('id_operacion') . 
														# "&parada=" 			. $parada_input	;

		 			# my $campoaux_boton_item = Std::HTMLObject->new();	
					# $campoaux_boton_item->setproperty('tipo','submit');
					# $campoaux_boton_item->setproperty('name','boton_item');
					# $campoaux_boton_item->setproperty('value','Agregar Item');
					
					# ##my $v_combo_articulos	= &ArmoComboArticulos($parada_input, $cotizacion->getProperty('id_sucursal'));
					# ##$camposform->{'agregaritem'}  = $v_combo_articulos->gethtml('N', '', 'value', 'asc') . $campoaux->gethtml();
					
					# my $campoaux_boton_provee = Std::HTMLObject->new();	
					# $campoaux_boton_provee->setproperty('tipo','submit');
					# $campoaux_boton_provee->setproperty('name','boton_provee');
					# $campoaux_boton_provee->setproperty('value','Agregar Proveedor');
		
					# ##my $v_combo_proveedores	= &ArmoComboProveedores($infoparada, $cotizacion->getProperty('id_sucursal'));
					# ##$camposform->{'agregarprovee'}  = $v_combo_proveedores->gethtml('N', '', 'value', 'asc') . $campoaux->gethtml();
					
					# #==== Campo Sucursal-agregaritem-agregarprovee
					# (  $camposform->{'id_sucursal_extra'}
					 # , $camposform->{'agregaritem'}
					 # , $camposform->{'agregarprovee'}
					 # , $camposform->{'script_combos'} 
					# ) = $obj_sucursal->armoComboSucursalesItemsProvee(
												# $obj_sucursal->getProperty('id_sucursal'), 
												# "",
												# "",
												# 'id_sucursal_extra', 
												# 'agregaritem', 
												# 'agregarprovee', 
												# 'cotizacion',
												# $usuario->getProperty('id_usuario'),
												# $infoparada->{'id_puerto'},
												# $campoaux_boton_item,
												# $campoaux_boton_provee,
												# $parada_input
												# );
 				# }
 				
 			# elsif ( $cotizacion->SePuedeAjustar() && ($parada_input ne "RESUMEN")  && ($parada_input ne ""))
 				# {
					# ## Nuevo
					# my $infoparada;
					# if ( $parada_input ne "")
					# {
						# $infoparada 							= $cotizacion->GetDatosParada($action, $parada_input);
					# } 
					# ## 
					# $camposform->{'action_form'}	= $Ope::Config::cgicotizar . 
													# "?action=altaajuste&id="   .
													# $cotizacion->getProperty('id_operacion') .
													# "&parada=" . $parada_input;

		 			# my $campoaux_boton_item = Std::HTMLObject->new();	
					# $campoaux_boton_item->setproperty('tipo','submit');
					# $campoaux_boton_item->setproperty('name','boton_item');
					# $campoaux_boton_item->setproperty('value','Agregar Extra Costo');
					
					# my $campoaux_boton_provee = Std::HTMLObject->new();	
					# $campoaux_boton_provee->setproperty('tipo','submit');
					# $campoaux_boton_provee->setproperty('name','boton_provee');
					# $campoaux_boton_provee->setproperty('value','Agregar Proveedor');
					
					# #==== Campo Sucursal-agregaritem-agregarprovee
					# (  $camposform->{'id_sucursal_extra'}
					 # , $camposform->{'agregaritem'}
					 # , $camposform->{'agregarprovee'}
					 # , $camposform->{'script_combos'} 
					# ) = $obj_sucursal->armoComboSucursalesItemsProvee(
												# $obj_sucursal->getProperty('id_sucursal'), 
												# "",
												# "",
												# 'id_sucursal_extra', 
												# 'agregaritem', 
												# 'agregarprovee', 
												# 'cotizacion',
												# $usuario->getProperty('id_usuario'),
												# $infoparada->{'id_puerto'},
												# $campoaux_boton_item,
												# $campoaux_boton_provee,
												# $parada_input
												# );
		
					# ### Se agrega la posibilidad de ingresar artículos de otras sucursales
					# ### primeramente agregando una sucursal.
					
					# # my $v_combo_articulos	= &ArmoComboArticulos($parada_input, $cotizacion->getProperty('id_sucursal'));
					# # $camposform->{'agregaritem'}  = $v_combo_articulos->gethtml('N', '', 'value', 'asc') 
					# #                               . $campoaux->gethtml();
					
					
		
					# # my $v_combo_proveedores	= &ArmoComboProveedores($infoparada, $cotizacion->getProperty('id_sucursal'));
					# # $camposform->{'agregarprovee'}  = $v_combo_proveedores->gethtml('N', '', 'value', 'asc') 
					# #                                  . $campoaux->gethtml();
					# ####$v_combo_proveedores->gethtml('N', '', 'value', 'asc') 
					# #          . $campoaux->gethtml();
 		
 				# }
			# else
					# {$camposform->{'agregaritem'}  = "";
					 # $camposform->{'agregarprovee'}  = "";
					 # $camposform->{'id_sucursal_extra'}  = "";
					 # $camposform->{'script_combos'}  = "";
					# } 				
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
		elsif ($action eq "actualizarGrillaPuertos")
		{
			
			my $reglaaux	= Ope::ReglaComercial->new($conexionbd->conexion(),$id_sucursal_input, $id_regla_input);
			##$pantalla = ($camposform->{'tabla_puertos'}, $validaciones )	= $reglaaux->ArmoTablaPuertosRegla($id_item_input,$forminput,$tipo_serv,$formula_calculo);
			$pantalla  = '<div id="grilla">';
			my $tipo_serv;
			my $formula_calculo;
			
			if ($tipo_serv_input or $formula_calculo_input){
				$tipo_serv = $tipo_serv_input;
			 	$formula_calculo = $formula_calculo_input;	
			}else{
				
				($tipo_serv, $formula_calculo) = $reglaaux->getTipoForm($id_item_input);
			}
			
			(my $tabla_puertos, my $validaciones )	= $reglaaux->ArmoTablaPuertosRegla($id_item_input,$forminput,$tipo_serv,$formula_calculo);
			$pantalla .= $tabla_puertos;

			#==== Campo hidden tipo_serv
			my $campoaux = Std::HTMLObject->new();	   
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','tipo_serv_grilla');
			$campoaux->setproperty('value',$tipo_serv);
			$pantalla .= $campoaux->gethtml();	

			#==== Campo hidden formula_calculo
			my $campoaux = Std::HTMLObject->new();	   
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','formula_calculo_grilla');
			$campoaux->setproperty('value',$formula_calculo);
			$pantalla .= $campoaux->gethtml();	
			
			$pantalla .= '</div">';
			$tipo_input = 'popup';
					
		}	
	else
		{$pantalla = "Acción Inválida";}
		
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	    if ($tipo_input eq "popup")
			{$mensaje->settemplate($Std::Config::templatehelppopup);}
			
			
	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Acuerdos Comerciales');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}


sub listoAC{

	my $cant_ac		= shift;
	my $arreglo_ac	= shift;
	
	my $fondo;
	my $txtdetallecampos = "";
	

	for (my $tindice=0; $tindice<$cant_ac; $tindice++)
	{
		 
		 		 
		 if ($fondo eq "#DDDDDD")
              {$fondo = "#EEEEEE";}
         else
              {$fondo = "#DDDDDD";}
			  
		 $txtdetallecampos.="<table width=\"100%\" border=\"0\" cellspacing=\"4\" cellpadding=\"0\" bgcolor=\"". $fondo . "\">\n";
		 $txtdetallecampos.="        <tr> \n";
		 $txtdetallecampos.="          <td class=\"textonormalnegrobold\" width=\"30%\" height=\"29\" align=\"left\">" . 
												$arreglo_ac->[$tindice]{'nombre_sucursal'} . " </td>\n";
		 $txtdetallecampos.="          <td class=\"textonormalnegrobold\" width=\"30%\" height=\"29\" align=\"left\">" . 
												$arreglo_ac->[$tindice]{'nombre_regla'} . " </td>\n";
		$txtdetallecampos.="          <td class=\"textonormalnegrobold\" width=\"15%\" height=\"29\" align=\"left\">" . 
												$arreglo_ac->[$tindice]{'fecha_cierre'} . " </td>\n";										
		 $txtdetallecampos.="          <td width=\"20%\" height=\"29\"><div align=\"right\">\n";
		 $txtdetallecampos.="          <table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\">\n";
		 $txtdetallecampos.="            <tr>\n";		 

	 	 $txtdetallecampos.="              <td><a href=\"" . $Ope::Config::cgireglas   . "?action=view&id_sucursal=" .
											$arreglo_ac->[$tindice]{'id_sucursal'} . "&id_regla=" .
											$arreglo_ac->[$tindice]{'id_regla'} 	  . "\"><img src=\"" . 
											$Std::Theme::botonconsultar . "\" height=\"25\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		if ( !$arreglo_ac->[$tindice]{'fecha_cierre'} )								
		{
			$txtdetallecampos.="              <td><a href=\"" . $Ope::Config::cgireglas   . "?action=edit&id_sucursal=" .
											$arreglo_ac->[$tindice]{'id_sucursal'} . "&id_regla=" .
											$arreglo_ac->[$tindice]{'id_regla'} 	  . "\"><img src=\"" . 
											$Std::Theme::botoneditar . "\" height=\"25\" border=\"0\" alt=\"Editar\"></a></td>\n";									
			$txtdetallecampos.="              <td><a href=\"" . $Ope::Config::cgireglas   . "?action=cerrar&id_sucursal=" .
											$arreglo_ac->[$tindice]{'id_sucursal'} . "&id_regla=" .
											$arreglo_ac->[$tindice]{'id_regla'} 	  . "\"><img src=\"" . 
											$Std::Theme::botoncerrar . "\" height=\"25\" border=\"0\" alt=\"Cerrar\"></a></td>\n";									
		}									
		 $txtdetallecampos.="            </tr>\n";
		 $txtdetallecampos.="          	</table>\n";		 
		 
		 $txtdetallecampos.="        </div></td>\n";
		 $txtdetallecampos.="        </tr>\n";
		 $txtdetallecampos.=" </table>\n";
	}

		
    	return $txtdetallecampos;
}

sub ArmoConsulta {

	my $forminput 	= shift;
	
	my $queryst = "";
	my $fechaaux	= Std::Fecha->new();
    
  	$queryst.=" SELECT ";
	$queryst.=" 	rc.id_regla, ";
	$queryst.=" 	rc.nombre_regla, ";
	$queryst.=" 	rc.id_sucursal, ";
	$queryst.= 	$fechaaux->getSqlServerSelect('fecha_cierre', 'fecha_cierre') . ", ";
	$queryst.=" 	isuc.nombre_sucursal ";
	$queryst.=" FROM  	isa_sucursales isuc, 
						isa_ac_reglas_cab rc ";
	$queryst.=" WHERE 1 = 1 ";
	$queryst.="  AND  rc.id_sucursal	= isuc.id_sucursal ";
	
	#### Filtros
	if ($forminput->getfield('id_sucursal') ne "")
		{$queryst.="  AND rc.id_sucursal = " . $forminput->getfield('id_sucursal');}

	if ($forminput->getfield('id_cliente') ne "" && $forminput->getfield('id_cliente') ne '0')
		{$queryst.="  AND EXISTS ( SELECT 1 
										FROM  isa_ac_clientes  c 
										WHERE c.id_regla = rc.id_regla 
										   AND c.id_cliente= '" . $forminput->getfield('id_cliente') . "') ";}
										   
	if ($forminput->getfield('id_cliente') ne "" && $forminput->getfield('id_cliente') ne '0')
		{$queryst.="  AND EXISTS ( SELECT 1 
										FROM  isa_ac_clientes  c 
										WHERE c.id_regla = rc.id_regla 
										   AND c.id_cliente= '" . $forminput->getfield('id_cliente') . "') ";}
	
	if ($forminput->getfield('id_puerto') ne "" )
		{$queryst.="  AND id_regla in ( SELECT distinct id_regla
											FROM isa_ac_reglas_det
											where id_puerto = '" . $forminput->getfield('id_puerto') . "') ";}

	if ($forminput->getfield('id_item') ne "" )
		{$queryst.="  AND id_regla in ( SELECT distinct id_regla
											FROM isa_ac_reglas_det
											where id_item = '" . $forminput->getfield('id_item') . "') ";}
											
	if ($forminput->getfield('id_regla') )
		{$queryst.="  AND rc.id_regla = '" . $forminput->getfield('id_regla') . "' ";}
		
	if ($forminput->getfield('id_estado') eq 'A')
		{$queryst.="  AND rc.fecha_cierre is NULL ";}
	elsif ($forminput->getfield('id_estado') eq 'I')
		{$queryst.="  AND rc.fecha_cierre is not NULL ";}
				
	$queryst.=" ORDER BY rc.id_regla ASC "; 
			
	$Std::Config::debugging_digikol->ShowOnDebug('Listado Acuerdos Comerciales: ' . $queryst . '  <br>');                         
	my $query_ac	= Std::Query->new($conexionbd->conexion());
	$query_ac->querymultiple($queryst);
	my $arreglo_ac		= $query_ac->getfilas();		   
	my $cant_ac			= $query_ac->getcantfilas();
	
	
	return ( $cant_ac, $arreglo_ac);  
}

sub armocomboformulaCalculo{
	my $form_calculo		= shift;
	my $formcal_selected 	= shift;
	my $nulos			 	= shift;
	my $onchange		 	= shift;
	
	if (!$formcal_selected)
		{$formcal_selected = "D";}
		
	my $comboformcalculo= Std::ComboOpciones->new($form_calculo,$formcal_selected,'"onchange="'.$onchange.'');
	
	####$comboformcalculo->addopcion('FO','Formula');
	if ($nulos ne 'N'){
		$comboformcalculo->addopcion('','');
	}
	$comboformcalculo->addopcion('PORC','Porcentaje');
	$comboformcalculo->addopcion('UNI','Unidades');
	
	return $comboformcalculo;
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
	elsif ($nextaction eq "generate")
		{
			
			 if (!($forminput->getfield('nombre_regla')))
			 	{
				 $txt_errores .= "Debe Indicar un nombre para la regla comercial.<br>\n";
				 $nextaction = 'alta';
			 	}

		}			
	elsif ($nextaction eq "addparada")
		{
			 if (!($forminput->getfield('id_puerto')))
			 	{
				 $txt_errores .= "Debe Seleccionar un Puerto.<br>\n";
				 $nextaction = 'altaparada';
			 	}

			 if ($forminput->getfield('id_terminal') eq "")
			 	{
				 $txt_errores .= "Debe Seleccionar una Terminal.<br>\n";
				 $nextaction = 'altaparada';
			 	}

			 if (!($forminput->getfield('entrada')))
			 	{
				 $txt_errores .= "Debe Indicar la Fecha de Entrada al Puerto.<br>\n";
				 $nextaction = 'altaparada';
			 	}

			 if (!($forminput->getfield('hora_entrada')))
			 	{
				 $txt_errores .= "Debe Indicar la Hora de Entrada al Puerto.<br>\n";
				 $nextaction = 'altaparada';
			 	}

			 if (!($forminput->getfield('salida')))
			 	{
				 $txt_errores .= "Debe Indicar la Fecha de Salida del Puerto.<br>\n";
				 $nextaction = 'altaparada';
			 	}

			 if (!($forminput->getfield('hora_salida')))
			 	{
				 $txt_errores .= "Debe Indicar la Hora de Salida del Puerto.<br>\n";
				 $nextaction = 'altaparada';
			 	}

			 if (!($forminput->getfield('arrival_draft')))
			 	{
				 $txt_errores .= "Debe Indicar el Arrival Draft.<br>\n";
				 $nextaction = 'altaparada';
			 	}

			 if (!($forminput->getfield('sailing_draft')))
			 	{
				 $txt_errores .= "Debe Indicar el Sailing Draft.<br>\n";
				 $nextaction = 'altaparada';
			 	}

			 if ($nextaction ne 'altaparada') #Si no hubo errores
			 	{
				 my $fecha_entrada = Std::Fecha->new($forminput->getfield('entrada'));
				 if (!($fecha_entrada->esValida()))
				 	{
					 $txt_errores .= "La fecha de entrada a es inválida.<br>\n";
					 $nextaction = 'altaparada';
				 	}

				 my $fecha_salida = Std::Fecha->new($forminput->getfield('salida'));
				 if (!($fecha_salida->esValida()))
				 	{
					 $txt_errores .= "La fecha de entrada a es inválida.<br>\n";
					 $nextaction = 'altaparada';
			 	}

			 	 if (($nextaction ne 'alta') && ($fecha_salida->compara($fecha_entrada, '<')))
						{
						 $txt_errores .= "La fecha de salida no puede ser menor a la de entrada.<br>\n";
						 $nextaction = 'altaparada';
						}			

				 my $obj_hora_entrada = Std::Hora->new($forminput->getfield('hora_entrada'));
				 if (!($obj_hora_entrada->esValida()))
				 	{
					 $txt_errores .= "La hora de entrada es inválida.<br>\n";
					 $nextaction = 'alta';
				 	}

				 my $obj_hora_salida = Std::Hora->new($forminput->getfield('hora_salida'));
				 if (!($obj_hora_salida->esValida()))
				 	{
					 $txt_errores .= "La hora de salida es inválida.<br>\n";
					 $nextaction = 'alta';
				 	}
			 	}
			 }	
	## Ver ALTA ITEM nextaction				 
	elsif ($nextaction eq "altaitem")
		{
			
			 if (!($forminput->getfield('agregaritem')))
			 	{
				 $nextaction = 'view';
				 $txt_errores .= "Debe Ingresar el articulo.<br>\n";
			 	}
	}		
	## Ver ALTA ITEM nextaction				 
	elsif ($nextaction eq "altaitem_provee")
		{
			
			 if (!($forminput->getfield('agregarprovee')))
			 	{
				 $nextaction = 'view';
				 $txt_errores .= "Debe Ingresar el proveedor.<br>\n";
			 	}
	}
## Ver ALTA AJUSTE nextaction				 
	elsif ($nextaction eq "altaajuste")
		{
			
			 if (!($forminput->getfield('agregaritem')))
			 	{
				 $nextaction = 'view';
				 $txt_errores .= "Debe Ingresar el articulo.<br>\n";
			 	}
	}		
## Ver ALTA AJUSTE nextaction				 
	elsif ($nextaction eq "altaajuste_provee")
		{
			
			 if (!($forminput->getfield('agregarprovee')))
			 	{
				 $nextaction = 'view';
				 $txt_errores .= "Debe Ingresar el proveedor.<br>\n";
			 	}
	}			
## Ver ADD ITEM nextaction			 
	elsif ($nextaction eq "additem")
		{
			
			 if (!($forminput->getfield('precio_unitario')))
			 	{
				 $nextaction = 'altaitem';
				 $txt_errores .= "Debe Ingresar el Precio Unitario.<br>\n";
			 	}
			if (!($forminput->getfield('cant')) || $forminput->getfield('cant') == 0)
			 	{
				 $nextaction = 'altaitem';
				 $txt_errores .= "Debe Ingresar las Unidades.<br>\n";
			 	}
			 if (!($forminput->getfield('prestador')))
			 	{
				 $txt_errores .= "Debe Seleccionar el Proveedor.<br>\n";
				 $nextaction = 'altaitem';
			 	}
			$Std::Config::debugging_digikol->ShowOnDebug(' VALIDOINPUT -nextaction -> ' .
				$nextaction . ' <br>');	
		}
	elsif ($nextaction eq "add_regla")
		{
			 if (!($forminput->getfield('formula_calculo')))
			 	{
				 $txt_errores .= "Debe Seleccionar la forma de cálculo.<br>\n";
				 $nextaction = 'altaregla';
			 	}
				
			if (!($forminput->getfield('id_item')))
			 	{
				 $txt_errores .= "Debe Seleccionar un item.<br>\n";
				 $nextaction = 'altaregla';
			 	}	
			if (!($forminput->getfield('tipo_serv')))
			 	{
				 $txt_errores .= "Debe Seleccionar el tipo de servicio.<br>\n";
				 $nextaction = 'altaregla';
			 	}	
			
													
		}

   return $nextaction, $txt_errores;
}

sub armocomboiniciofin{
	my $inicio_o_fin	= shift;
	my $rec_selected 	= shift;
	
	if (!$rec_selected)
		{$rec_selected = "R";}
		
	my $comoinicio_fin= Std::ComboOpciones->new($inicio_o_fin,$rec_selected);
	
	$comoinicio_fin->addopcion('R','Recalada');
	$comoinicio_fin->addopcion('Z','Zona Común');
	$comoinicio_fin->addopcion('P','Puerto');

	return $comoinicio_fin;
}

sub armocomboSN{
	my $campo_reclamo	= shift;
	my $rec_selected 	= shift;
	
	if (!$rec_selected)
		{$rec_selected = "N";}
		
	my $comoinicio_fin= Std::ComboOpciones->new($campo_reclamo,$rec_selected);
	
	$comoinicio_fin->addopcion('N','No');
	$comoinicio_fin->addopcion('Y','Yes');
	

	return $comoinicio_fin;
}

sub armocombousuarioope {
	my $usuarios_ope	= shift;
	my $rec_selected	= shift;
	
	#===========================================
	# Traigo Usuarios Operativos
	#===========================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.="  su.id_usuario				 	, ";
	$queryst.="  su.nombre			 	";
	$queryst.=" FROM seg_usuarios su, seg_gruposusuarios g ";
	$queryst.=" WHERE su.id_usuario		= g.cod_usuario ";
	$queryst.=" AND  g.cod_grupo		= 'ope' ";
	$queryst.=" AND  su.deleted			is null ";
	$queryst.="  ORDER BY su.nombre";

	my $queryarticulos	= Std::Query->new($conexionbd->conexion());
	$queryarticulos->querymultiple($queryst);		
	my $arregloarticulos	= $queryarticulos->getfilas();		   
	my $cantarticulos   	= $queryarticulos->getcantfilas();

	my $combotipo= Std::ComboOpciones->new($usuarios_ope, $rec_selected); 

    for (my $x_articulos=0; $x_articulos<$cantarticulos; $x_articulos++)
	 {
		$combotipo->addopcion($arregloarticulos->[$x_articulos]{'id_usuario'},$arregloarticulos->[$x_articulos]{'nombre'});
	 }
	 
	return $combotipo;
}

sub armocomboTipoCarga{
	my $tipo_carga	    = shift;
	my $tipo_selected 	= shift;
	
	if (!$tipo_selected)
		{$tipo_selected = "D";}
		
	my $combotipocarga= Std::ComboOpciones->new($tipo_carga,$tipo_selected);
	
	$combotipocarga->addopcion('D','Dry');
	$combotipocarga->addopcion('L','Liquid');
	
	return $combotipocarga;
}

sub ArmoComboTipoOperacion{
	my $tipo	    = shift;
	my $tipo_selected 	= shift;
	
	if (!$tipo_selected)
		{$tipo_selected = "NORMAL";}
		
	my $combotipoperacion= Std::ComboOpciones->new($tipo,$tipo_selected);
	
	$combotipoperacion->addopcion('NORMAL','Normal');
	$combotipoperacion->addopcion('DOX','Dox');
	
	return $combotipoperacion;
}
sub ArmoComboArticulos {
	my $parada		= shift;
	my $sucursal_id = shift;

	#===========================================
	# Traigo Artículos
	#===========================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.="  isa_items.id_item				 	as id_item, ";
	$queryst.="  isa_items.descripcion			 	as desc_item ";
	$queryst.=" FROM isa_items ";
	$queryst.=" WHERE isa_items.id_estado		= 'OK' ";
	$queryst.=" AND	  isa_items.id_sucursal		= '" .  $sucursal_id . "' ";
	if ($parada eq "0")
		{$queryst.="  AND ( id_tipo = 'OP' OR id_tipo = 'IN') ";}   # Sólo ítems que se calculan para la operación completa
	else
		{$queryst.="  AND id_tipo			= 'PU' ";}			    # Sólo ítems que se calculan por puerto

	$queryst.="  ORDER BY desc_item ";

	$Std::Config::debugging_digikol->ShowOnDebug('Query Armo Combo Items -> ' . $queryst  . "<br> ");	
	my $queryarticulos	= Std::Query->new($conexionbd->conexion());
	$queryarticulos->querymultiple($queryst);		
	my $arregloarticulos	= $queryarticulos->getfilas();		   
	my $cantarticulos   	= $queryarticulos->getcantfilas();

	my $combotipo= Std::ComboOpciones->new('id_item'); 

    for (my $x_articulos=0; $x_articulos<$cantarticulos; $x_articulos++)
	 {
		$combotipo->addopcion($arregloarticulos->[$x_articulos]{'id_item'},$arregloarticulos->[$x_articulos]{'desc_item'});
	 }
	 
	return $combotipo;
}

sub armoComboPuertosTerminales {
	my $pais_selected		= shift;
	my $puerto_selected		= shift;
	my $terminal_selected	= shift;
	my $v_form				= shift;				
	
	#===== PAISES
    
    my $query = Std::Query->new($conexionbd->conexion());

    my $query_stmt  = "";
    $query_stmt   = "  SELECT * "; 
    $query_stmt   .= " FROM  isa_paises p ";
	$query_stmt   .= " WHERE  EXISTS ( select 1 from isa_puertos where id_pais = p.id_pais ) ";
    $query_stmt   .= " ORDER BY nombre ";

    $query->querymultiple($query_stmt);
        
    my $filas_paises	=$query->getfilas();
    my $cantfilas_paises=$query->getcantfilas();

	if ($pais_selected eq "")
		{$pais_selected = $filas_paises->[0]{'id_pais'};}
		
	my $txt_combopais="";
	my $txt_combopuertos="";
	my $txt_java="";
	my $txt_comboterminal="";

	##===== Inicializo Combos
	$txt_combopais		.="<SELECT name=\"id_pais\" onChange=\"redirect(this.options.selectedIndex)\">\n";
	$txt_combopuertos	.="<SELECT name=\"id_puerto\" onChange=\"redirectPuerto(this.options.selectedIndex)\">\n";
	$txt_comboterminal	.="<SELECT name=\"id_terminal\">\n";

	##===== Inicializo Script

	$txt_java.="<SCRIPT>\n";
	$txt_java.="	<!--\n";
	$txt_java.="	var groups=document." . $v_form . ".id_pais.options.length\n";
	$txt_java.="	var group=new Array(groups)\n";
	$txt_java.="	for (i=0; i<groups; i++)\n";
	$txt_java.="	group[i]=new Array()\n";
	
	$txt_java.="	var groupsPuertos=document." . $v_form . ".id_puerto.options.length\n";
	$txt_java.="	var groupPuerto=new Array(groupsPuertos)\n";
	$txt_java.="	for (i=0; i<groupsPuertos; i++)\n";
	$txt_java.="	groupPuerto[i]=new Array()\n";
			        			
    for (my $indice_pais=0; $indice_pais<$cantfilas_paises; $indice_pais++) {
   			
   			if ($filas_paises->[$indice_pais]{'id_pais'} eq $pais_selected)
   				{
   					$txt_combopais.="<option value=\"" . $filas_paises->[$indice_pais]{'id_pais'} . "\" selected>" . 
														 $filas_paises->[$indice_pais]{'nombre'} . "</option>\n";
		
					if (!$pais_selected)
		   			 	{
								$txt_combopuertos	.="<option value=\"0\" selected>Puerto Desconocido</option>\n";
								$txt_comboterminal	.="<option value=\"0\" selected>Terminal Desconocida</option>\n";
						}
		  			else 
		       			{
								$txt_combopuertos	.="<option value=\"0\" selected>Puerto Desconocido</option>\n";
								$txt_comboterminal	.="<option value=\"0\">Terminal Desconocida</option>\n";
						}
   				}
   			else
	   			{	
						$txt_combopais.="<option value=\"$filas_paises->[$indice_pais]{'id_pais'}\">$filas_paises->[$indice_pais]{'nombre'} </option>\n";
				}

			  	
		    my $query = Std::Query->new($conexionbd->conexion());
			
			 my $query_stmt  = "";
		    $query_stmt   = "  SELECT * "; 
		    $query_stmt   .= " FROM  isa_puertos  "; 
		    $query_stmt   .= " WHERE id_pais = '" . $filas_paises->[$indice_pais]{'id_pais'} . "' "; 
		    $query_stmt   .= " ORDER BY descripcion ";
		
			$Std::Config::debugging_digikol->ShowOnDebug('Query ISA Puertos -> ' . $query_stmt . "<br> ");
		    $query->querymultiple($query_stmt);
		        
		    my $filas_puertos		=$query->getfilas();
		    my $cantfilas_puertos	=$query->getcantfilas();
			
			$txt_java.="group[" . $indice_pais . "][0]=new Option(\"Puerto desconocido\",\"0\")\n";
			
			for (my $indice_puerto=0; $indice_puerto<$cantfilas_puertos; $indice_puerto++) {
			
	   			if ($filas_paises->[$indice_pais]{'id_pais'} eq $pais_selected)
    	    		{
    	    		    	    			
					 if ($filas_puertos->[$indice_puerto]{'id_puerto'} eq $puerto_selected)
        			 	{$txt_combopuertos.="<option value=\"" . 
									$filas_puertos->[$indice_puerto]{'id_puerto'} . "\" selected>" . 
									$filas_puertos->[$indice_puerto]{'descripcion'} . "</option>\n";
						}
        			 else
	        			{    $txt_combopuertos.="<option value=\"" .
										$filas_puertos->[$indice_puerto]{'id_puerto'} . "\">" . 
										$filas_puertos->[$indice_puerto]{'descripcion'} . "</option>\n";
						}
    	    		}
    	    	#$Std::Config::debugging_digikol->ShowOnDebug('indice Pais -> ' . $indice_pais . " e indice puerto " . $indice_puerto . "<br> ");	        		        		
			 	$txt_java.="group[$indice_pais][$indice_puerto+1]=new Option(\"$filas_puertos->[$indice_puerto]{'descripcion'} \",\"$filas_puertos->[$indice_puerto]{'id_puerto'}\")\n";
		    
			
				my $query_stmt  = "";
				$query_stmt   = "SELECT * "; 
				$query_stmt   .= " FROM  isa_terminales  "; 
				$query_stmt   .= " WHERE id_puerto = '" . $filas_puertos->[$indice_puerto]{'id_puerto'} . "' "; 
				$query_stmt   .= " ORDER BY descripcion ";
				##$Std::Config::debugging_digikol->ShowOnDebug('Query terminales -> ' . $query_stmt  . "<br> ");	
				##$Std::Config::debugging_digikol->ShowOnDebug('Puerto -> ' . $filas_puertos->[$indice_puerto]{'descripcion'} . "<br> ");	
				$query->querymultiple($query_stmt);
					
				my $filas_terminales=$query->getfilas();
				my $cantfilas_terminales=$query->getcantfilas();

				$txt_java.="groupPuerto[" . $indice_puerto . "][0]=new Option(\"Terminal Desconocida\",\"0\")\n";
								
				for (my $indice_terminal=0; $indice_terminal<$cantfilas_terminales; $indice_terminal++) {
				
					if ($filas_puertos->[$indice_puerto]{'id_puerto'} eq $puerto_selected)
						{
						
						 if ($filas_terminales->[$indice_terminal]{'id_terminal'} eq $terminal_selected)
							{$txt_comboterminal.="<option value=\"" . 
										$filas_terminales->[$indice_terminal]{'id_terminal'} . "\" selected>" . 
										$filas_terminales->[$indice_terminal]{'descripcion'} . "</option>\n";}
						 else
							{$txt_comboterminal.="<option value=\"" . 
										$filas_terminales->[$indice_terminal]{'id_terminal'} . "\">" . 
										$filas_terminales->[$indice_terminal]{'descripcion'} . "</option>\n";
							}
						}
					##$Std::Config::debugging_digikol->ShowOnDebug('Terminal -> ' . $filas_terminales->[$indice_terminal]{'descripcion'} . "<br> ");									
					$txt_java.="groupPuerto[$indice_puerto][$indice_terminal+1]=new Option(\"$filas_terminales->[$indice_terminal]{'descripcion'}\",\"$filas_terminales->[$indice_terminal]{'id_terminal'} \")\n";
				}
			}	
    }
	#$Std::Config::debugging_digikol->ShowOnDebug('Combo Pais -> ' . $txt_combopais . "<br> ");     
	#$Std::Config::debugging_digikol->ShowOnDebug('Combo Puertos -> ' . $txt_combopuertos . "<br> ");  
	#$Std::Config::debugging_digikol->ShowOnDebug('Combo Terminales -> ' . $txt_comboterminal . "<br> ");  
	$txt_combopais.="</SELECT>\n";
	$txt_combopuertos.="</SELECT>\n";
	$txt_comboterminal.="</SELECT>\n";

	$txt_java.="var tempPais=document." . $v_form . ".id_puerto\n";
	##$txt_java.="var tempPais=document." . $v_form . ".id_pais\n";

	
	$txt_java.="	function redirect(x){\n";
	#$txt_java.="	   alert ( \"Valor de group x:\" + x ) \n";
 	$txt_java.="	   for (m=tempPais.options.length-1;m>0;m--)\n";
	$txt_java.="	      tempPais.options[m]=null\n";
	#$txt_java.="	      alert ( \"Valor de length:\" + group[x].length ) \n";
	$txt_java.="	   for (i=0;i<group[x].length;i++){\n";
	$txt_java.="	      tempPais.options[i]=new Option(group[x][i].text,group[x][i].value)\n";
	#$txt_java.="	      alert ( \"Valor de group:\" + group[x][i].value ) \n";
	$txt_java.="	   }\n";
	$txt_java.="	   tempPais.options[0].selected=true\n";
	$txt_java.="	}\n";
	
	$txt_java.="var tempPuerto=document." . $v_form . ".id_terminal\n";
	
	$txt_java.="	function redirectPuerto(x){\n";
	#$txt_java.="		alert ( \"Valor de x puerto:\" + x ) \n";
	$txt_java.="	  for (m=tempPuerto.options.length-1;m>0;m--)\n";
	$txt_java.="	     tempPuerto.options[m]=null\n";
	$txt_java.="	  for (i=0;i<groupPuerto[x-1].length;i++){\n";
	$txt_java.="	     tempPuerto.options[i]=new Option(groupPuerto[x-1][i].text,groupPuerto[x-1][i].value)\n";
	$txt_java.="	}\n";
	$txt_java.="	tempPuerto.options[0].selected=true\n";
	$txt_java.="	}\n";
	$txt_java.="	//-->\n";
	$txt_java.="	</SCRIPT> \n";

	return ($txt_combopais, $txt_combopuertos, $txt_comboterminal,  $txt_java);
}


sub ArmoComboBuques {

	#====================================================================================
	# Traigo Operaciones que estén Nominadas, Con Ordenes de Compra Emitidas o Abiertas.
	#====================================================================================
	my $queryst="";
	$queryst.=" SELECT b.id_buque, b.nombre nombre_buque, b.id_estado, p.nombre bandera";
	$queryst.=" FROM isa_buques b, isa_paises p ";
	$queryst.=" WHERE b.bandera	  = p.id_pais " ;
	$queryst.=" AND   b.id_estado = 'OK' " ;
	$queryst.=" ORDER BY  b.nombre " ;

     ##$Std::Config::debugging_digikol->ShowOnDebug('Combo Operaciones -> ' . $queryst . "<br> ");            
	my $querybuques	= Std::Query->new($conexionbd->conexion());
	$querybuques->querymultiple($queryst);
	my $arreglobuques	= $querybuques->getfilas();
	my $cantbuques   	= $querybuques->getcantfilas();

	my $combotipo= Std::ComboOpciones->new('buque');

    for (my $x_buque=0; $x_buque<$cantbuques; $x_buque++)
	 {
		$combotipo->addopcion($arreglobuques->[$x_buque]{'id_buque'},$arreglobuques->[$x_buque]{'nombre_buque'}  . " ( " . $arreglobuques->[$x_buque]{'bandera'} . " ) " );
	 }

	return $combotipo;
}

sub mandoMailRegla {
    my ($action, $nombre_regla, $id_regla, $id_cliente, $id_item, $nombre_acuerdo_viejo) = @_;

	my ($nombre_cliente, $nombre_item);
	if ($id_regla){
		my $queryst="";
		$queryst.=" SElect * from isa_ac_reglas_cab where id_regla = ".$id_regla." ";
		
		my $query		= Std::Query->new($conexionbd->conexion());
		my $query_rec	= $query->queryrecord($queryst);
		$nombre_regla	= $query_rec->{'nombre_regla'};

	}

	if ($id_cliente){
		my $queryst="";
		$queryst.=" SElect RAZON_SOCI  from isa_2005_solo_informes.dbo.gva14 where id_gva14 = ".$id_cliente." ";
		
		my $query		= Std::Query->new($conexionbd->conexion());
		my $query_rec	= $query->queryrecord($queryst);
		$nombre_cliente	= $query_rec->{'RAZON_SOCI'};

	}

	if ($id_item){
		my $queryst="";
		$queryst.=" SElect descripcion  from isa_items where id_item = ".$id_item." ";
		
		my $query		= Std::Query->new($conexionbd->conexion());
		my $query_rec	= $query->queryrecord($queryst);
		$nombre_item	= $query_rec->{'descripcion'};

	}
    my $message = "";
    #segun el action
    if ($action eq 'generate') {
        $message = "Se ha creado un nuevo acuerdo comercial llamado $nombre_regla"."";
    } elsif ($action eq 'asoc_cliente') {
        $message = "Se ha asociado el cliente $nombre_cliente al acuerdo $nombre_regla"."";
    } elsif ($action eq 'add_regla') {
        $message = "Se han creado o modificado reglas del acuerdo $nombre_regla"." para el item ".$nombre_item.".";
    } elsif ($action eq 'deletecliente') {
        $message = "Se ha eliminado el cliente $nombre_cliente del acuerdo $nombre_regla"."";
    } elsif ($action eq 'update') {
        if ($nombre_regla ne $nombre_acuerdo_viejo) {
            $message = "Se ha cambiado el nombre del acuerdo $nombre_acuerdo_viejo a $nombre_regla"."";
        } else {
            # Si no hay cambios en el nombre  no manda nada
            return;
        }
    } elsif ($action eq 'close') {
        $message = "Se ha cerrado el acuerdo comercial $nombre_regla"."";
    } else {
        # si no entra en ningun action
        return;
    }

	$message .= "\n\nUsuario: ".$usuario->getProperty('id_usuario')."";
    # Configuración del mail
    my %mail = (
        from    => 'desarrolloisa@isa-agents.com.ar',
        to      => 'tbergada@isa-agents.com.ar',
        cc      => 'pda@isa-agents.com.ar',
        subject => 'IsaOper Acuerdos comerciales: Notificación de cambios',
    );

    my $boundary = "====" . time() . "====";
    $mail{'content-type'} = "multipart/mixed; boundary=\"$boundary\"";

    $boundary = '--' . $boundary;

    $mail{body} = <<END_OF_BODY;
$boundary
Content-Type: text/plain; charset="iso-8859-1"

$message

$boundary--
END_OF_BODY

	$mail{Smtp} = '10.32.2.4';

    # Envío del mail
    sendmail(%mail) || print "Error al enviar mail: $mail::Sendmail::error\n";
}


1;