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
use Ope::Certificado;
use Ope::Sucursal;
use Std::HTMLObject;
use Ope::PlanCuenta;					

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="cotizaciones";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_operacion_input	= $param->getparam("id");
my $tipo_input			= $param->getparam("tipo");
my $id_sucursal_input	= $param->getparam("id_sucursal");
my $parada_input		= $param->getparam("parada");
my $vista_input			= $param->getparam("vista");
my $linea_input			= $param->getparam("linea");
my $action				= $param->getparam("action");
my $cambio_cliente      = $param->getparam("cambio_cliente");

my $modificacion 		= 0;
if (!($action))
	{$action = "alta";}
	
	$Std::Config::debugging_digikol->ShowOnDebug('ENTRO ACCION --> ID_SUCURSAL: ' . $id_sucursal_input . ' .... <br>');
	
if (!tienePermisos($permisos, $action, $id_sucursal_input, $id_operacion_input, $parada_input, $vista_input, $linea_input)) { 
	# No tiene Permisos...
	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	 
	 
	$mensaje->setusuario($usuario);
	$mensaje->settitulo('New Quotation');
	$mensaje->setcuerpo("<br> Usted no tiene permisos para realizar esta acción. <br> ");
	$mensaje->mostrar();

}
	
					
# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

# agrego modificación por dos botones de submitted.
if ( $action eq 'altaitem' or $action eq 'altaajuste')
{
	if ( $forminput->getfield('boton_provee'))
	{
		$action .="_provee";
	}
}	
if( $action eq 'generate' )
{
	if ($forminput->getfield('cb_tbn'))
	{
		$action ="cargar_tbn";
	}
}
my $txt_errores = "";
my $grupo_usu	 = $usuario->getGrupoUsuario();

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
	my $id_operacion    = shift;
	my $id_parada       = shift;
	my $vista           = shift;
	my $linea           = shift;

	my $tienePermiso = 0;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Action -> ' . $action . '<br>');

	if ((($action eq 'alta' or $action eq 'alta2' or $action eq 'add' or $action eq 'generate' or $action eq 'cargar_tbn') and $id_operacion eq "") # Nueva cotizacion
	    or (($action eq 'altaparada' or $action eq 'addparada') and $id_parada eq "") # Nueva parada
	    or (($action eq 'altaitem' or $action eq 'additem'or 
				$action eq 'altaitem_provee' or 	$action eq 'additems_provee' or 
				$action eq 'altaajuste' or 	$action eq 'addajuste' or 
				$action eq 'altaajuste_provee' or $action eq 'addajuste_provee' or $action eq 'verTrace' ) and $linea eq "") # Nuevo item 
	    )
	{
		$tienePermiso = $permisos->tienepermiso('alta');
	} elsif ((($action eq 'edit' or $action eq 'update' ) and $id_operacion ne "") 
	   or (($action eq 'editparada' or $action eq 'editparadareal' or $action eq 'updateparada' or $action eq 'updateparadareal'  ) and $id_parada ne "")
	   or (($action eq 'edititem' or $action eq 'updateitem' or $action eq 'editajuste' or $action eq 'updateajuste') and $linea ne "")
	   ) {
	            $Std::Config::debugging_digikol->ShowOnDebug( 'Tengo permisos de modificación....');
		$tienePermiso = $permisos->tienepermiso('modificacion');
	} elsif ($action eq 'view' or $action eq 'view_buque_op' or $action eq 'view_buque_popup') {
		$tienePermiso = $permisos->tienepermiso('consulta');
	} elsif ($action eq 'delete' or $action eq 'deleteparada' or $action eq 'deleteitem') {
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
            # -- Nueva Cotización
            # -- --------------------------------------

			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formcotizarinicio);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

			if (!$txt_errores)
				{
					$forminput->setfield('hora_entrada', 	'10:00');
					$forminput->setfield('hora_salida', 	'10:00');
				}
			
			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'tabla'}			= "";

			
			
			
			#==== Campo ID OPERACION
			$camposform->{'id_operacion'}	= 'New Quotation';
			
			#==== Campo sucursal - cliente
			
			##agrego el mostrar_regla para que muestre en lugar del cod_cliente la regla comercial LFS
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal_input); 
			($camposform->{'id_sucursal'},$camposform->{'cliente'},$camposform->{'script_combos_cliente'})= $sucursal_aux->armoComboSucursalesClientes(
																						$forminput->getfield('id_sucursal') ,$forminput->getfield('cliente'),
																						'id_sucursal', 'cliente', 'cotizacion', $usuario->getProperty('id_usuario') 
																						, '', 'buscador', 'A','mostrar_regla');
			# my $campoaux = Std::HTMLObject->new();	
			# $campoaux->setproperty('tipo','hidden');
			# $campoaux->setproperty('name','id_sucursal');
			# $campoaux->setproperty('value',1);
			# my $atributos=undef;
			# $campoaux->setproperty('atributos',$atributos);				
			
			my $linkref ="";
			#$linkref ="javascript:AbroPopupViewEntidad('buques', document.cotizacion.buque.value)";
			$linkref ="javascript:AbroPopupView('buques', document.cotizacion.buque.value)";
			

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
			
			
			$linktag->setproperty('href', $linkref);
			$linktag->setproperty('content',$tagimghelp->gethtml());
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);

			my $linkref ="";
			$linkref ="javascript:AbroPopupAddBuque()";
			

			### Seteo imagen para el boton para agregar nuevos buques
			my $tagimgadd	= Std::HTMLObject->new();	
			$tagimgadd->setproperty('tipo','img');
			$tagimgadd->setproperty('name','img_add');
			$tagimgadd->setproperty('alt','Agregar nuevo Buque');
			my $atributos=undef;
			$atributos->{'height'}='20';
			$atributos->{'border'}='0';
			$tagimgadd->setproperty('src',$Std::Theme::botonadd);
			$tagimgadd->setproperty('atributos',$atributos);

			my $linktagadd = Std::HTMLObject->new();	
			$linktagadd->setproperty('tipo', 'link');
			$linktagadd->setproperty('name', 'linkinfobuque');
			
			
			$linktagadd->setproperty('href', $linkref);
			$linktagadd->setproperty('content',$tagimgadd->gethtml());
			my $atributos=undef;
			$linktagadd->setproperty('atributos',$atributos);
						
			
			#==== Campo Buque
			my $v_combo_buques 				= &ArmoComboBuques($usuario->getSucursalUsuario());
			$camposform->{'buque'}			= "<div class=\"ui-widget\" >"  . 
												$v_combo_buques->gethtml('Y', '', 'value', 'asc') . 
												  "</div>" ;		
						
			$camposform->{'img_help'}		= $linktag->gethtml() ;
			$camposform->{'img_add'}		= $linktagadd->gethtml() ;
					
		
			$camposform->{'tbn'}			= "";
			
											  
			if ( $usuario->getSucursalUsuario() eq '7'){
				$camposform->{'titulo_tbn'}		= "";
				$camposform->{'cb_tbn'}	="";
			}else
			{
				$camposform->{'titulo_tbn'}		= "TBN: ";
				
			
				#==== Generar checkbox
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','checkbox');
				$campoaux->setproperty('name','cb_tbn');
				$campoaux->setproperty('value','N');
				my $atributos=undef;
				$campoaux->setproperty('checked',0);
				$campoaux->setproperty('atributos',$atributos);
				$camposform->{'cb_tbn'}	= $campoaux->gethtml();
			}
			#==== Campo Tipo Operacion
			my $v_combo_tipo_operacion		= &ArmoComboTipoOperacion('tipo', $forminput->getfield('tipo'));
			$camposform->{'tipo'}			= $v_combo_tipo_operacion->gethtml('N', '', 'value', 'asc');
			
			#==== Campo Tipo Operacion
			if ($grupo_usu eq 'admcom')
			{
				$forminput->setfield('id_tipo_serv', 1 ); 
			}
			my $v_combo_tipo_servicio		= &ArmoComboTipoServicio('id_tipo_serv', $forminput->getfield('id_tipo_serv'));
			$camposform->{'id_tipo_serv'}	= $v_combo_tipo_servicio->gethtml('Y', '', 'value', 'desc');
			
																	
																						
			#==== Campo Inicio
			my $v_combo_inicio 		= &armocomboiniciofin('inicio',$forminput->getfield('inicio'));
			$camposform->{'inicio'}	= 	$v_combo_inicio->gethtml() ;																			

			#==== Campo Cliente
			# my $v_combo_clientes 	= Std::ComboTabla->new($conexionbd->conexion(),'cliente', $Tango::Config::tablaclientes , $Tango::Config::campo_id_cliente , $Tango::Config::campo_desc_cliente, $forminput->getfield('cliente'),'','');
			# $camposform->{'cliente'}		= $v_combo_clientes->gethtml('N');

			#==== Campo Puerto
			( $camposform->{'id_pais'}, $camposform->{'id_puerto'},
			$camposform->{'id_terminal'},$camposform->{'script_combos'})= 
							 &armoComboPuertosTerminales('AR', 
														 $forminput->getfield('id_puerto'),
														 $forminput->getfield('id_terminal'),
														 'cotizacion',
														 $grupo_usu);

            #==== Campo Tipo Carga
			my $v_combo_tipo_carga 		= &armocomboTipoCarga('tipo_carga',$forminput->getfield('tipo_carga'));
			$camposform->{'tipo_carga'}	= $v_combo_tipo_carga->gethtml();

            #==== Campo Carga en toneladas
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','tn_carga');
			$campoaux->setproperty('value',$forminput->getfield('tn_carga'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'tn_carga'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Entrada al Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','entrada');
			$campoaux->setproperty('value',$forminput->getfield('entrada'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'entrada'}	= $campoaux->gethtml();

			#==== Entrada al Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','hora_entrada');
			$campoaux->setproperty('value',$forminput->getfield('hora_entrada'));
			my $atributos=undef;
			$atributos->{'size'}='5';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','hora');
			$campoaux->setproperty('helper','reloj');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'hora_entrada'}	= $campoaux->gethtml();
	
			#==== Salida del Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','salida');
			$campoaux->setproperty('value',$forminput->getfield('salida'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'salida'}	= $campoaux->gethtml();

			#==== Salida del Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','hora_salida');
			$campoaux->setproperty('value',$forminput->getfield('hora_salida'));
			my $atributos=undef;
			$atributos->{'size'}='5';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','hora');
			$campoaux->setproperty('helper','reloj');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'hora_salida'}	= $campoaux->gethtml();
			
			   #==== Campo Tipo Carga
			my $v_combo_um	= &armocomboUMedidaDraft('cb_medida',$forminput->getfield('cb_medida'));
			$camposform->{'cb_medida'}	= $v_combo_um->gethtml();


			#==== Campo Arrival Draft
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','arrival_draft');
			$campoaux->setproperty('value',$forminput->getfield('arrival_draft'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'arrival_draft'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo Sailing Draft
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','sailing_draft');
			$campoaux->setproperty('value',$forminput->getfield('sailing_draft'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'sailing_draft'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo Fin
			my $v_combo_fin		= &armocomboiniciofin('fin',$forminput->getfield('fin'));
			$camposform->{'fin'}	= $v_combo_fin->gethtml();
	  
	  
			#==== Campo fondeo
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fondeo');
			$campoaux->setproperty('value',$forminput->getfield('fondeo'));
			my $atributos=undef;
			$atributos->{'size'}='4';
			$atributos->{'maxlength'}='4';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$camposform->{'fondeo'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			
			#==== Campo Observaciones
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','observaciones');
			$campoaux->setproperty('content',$forminput->getfield('observaciones'));
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'observaciones'} 	= $campoaux->gethtml();
			
			$camposform->{'hidden_campos'} 	= "";

			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Create');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgicotizar . "?action=generate";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "cargar_tbn")
		{
		    # -- --------------------------------------
            # -- Buque genérico
            # -- --------------------------------------

			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formbuquegenerico);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			
			$camposform->{'txt_errores'} 	 = $txt_errores;
			$camposform->{'campos_hidden'}	 = &CargoCamposHiddenCotizacion($forminput, $modificacion);
						
			#==== Campo ID Buque
			$camposform->{'id_buque'}	= 'Buque genérico';
			
			#==== Campo Nombre
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nombre_buque');
			$campoaux->setproperty('value',$forminput->getfield('nombre_buque'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','N');
			$camposform->{'nombre_buque'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
					
		    #==== Campo Carga en DWT
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','dwt');
			$campoaux->setproperty('value', $forminput->getfield('dwt'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'dwt'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Campo Carga en Eslora
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','eslora');
			$campoaux->setproperty('value', $forminput->getfield('eslora'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'eslora'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Campo Carga en manga
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','manga');
			$campoaux->setproperty('value', $forminput->getfield('manga'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'manga'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Campo Carga en Puntal
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','puntal');
			$campoaux->setproperty('value',$forminput->getfield('puntal'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'puntal'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Campo Carga en calado
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','calado');
			$campoaux->setproperty('value', $forminput->getfield('calado'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'calado'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			 #==== Campo Unidad de Medida
			my $v_combo_um	= &armocomboUMedidaDraft('cb_medida_tbn',$forminput->getfield('cb_medida_tbn'));
			$camposform->{'cb_medida_tbn'}	= $v_combo_um->gethtml('N', '', 'value', 'asc');
			
			#==== Campo Carga en Tonel
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','tonel');
			$campoaux->setproperty('value', $forminput->getfield('tonel'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'tonel'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Campo Carga en Tonel Bruto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','tonel_bruto');
			$campoaux->setproperty('value',$forminput->getfield('tonel_bruto'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'tonel_bruto'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo tipo buque
			my $v_combo_buques 				= Std::ComboTabla->new($conexionbd->conexion(),'tipo_buque', 
													'isa_tipo_buques' , 'id_tipo_buque' , 'descripcion', 
													$forminput->getfield('tipo_buque'),'','');
			$camposform->{'tipo_buque'}		= $v_combo_buques->gethtml('Y', '', 'value', 'asc');

			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Crear TBN para cotizar');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgicotizar . "?action=alta2";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "alta2")
		{
		    my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formcotizarinicio);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones	="";
			my $txt_errores		="";
			
			$Std::Config::debugging_digikol->ShowOnDebug('CLIENTE: ' . $forminput->getfield('h_cliente') . '<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('TERMINAL: ' . $forminput->getfield('h_id_terminal') . '<br>');

			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'hidden_campos'}	= &armoHiddensTBN($forminput);
						
			#==== Campo ID OPERACION
			$camposform->{'id_operacion'}	= 'New Quotation';
					
			$camposform->{'buque'}			= "TBN";
			
			$camposform->{'img_help'}		= "";
			$camposform->{'titulo_tbn'}		= "";
			$camposform->{'cb_tbn'}			= "";
			$camposform->{'tbn'}			= $forminput->getfield('nombre_buque');

			#==== Campo Tipo Operacion
			my $v_combo_tipo_operacion		= &ArmoComboTipoOperacion('tipo', $forminput->getfield('h_tipo'));
			$camposform->{'tipo'}			= $v_combo_tipo_operacion->gethtml('N', '', 'value', 'asc');
			
			#==== Campo Tipo Servicio
			my $v_combo_tipo_servicio		= &ArmoComboTipoServicio('id_tipo_serv', $forminput->getfield('h_id_tipo_serv'));
			$camposform->{'id_tipo_serv'}	= $v_combo_tipo_servicio->gethtml('Y', '', 'value', 'asc');
			
			#==== Campo sucursal - cliente
			## Agrego mostrar_regla para que el metodo me traiga la regla comercial del cliente en lugar del cod_cliente LFS
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal_input); 
			($camposform->{'id_sucursal'}, $camposform->{'cliente'},$camposform->{'script_combos_cliente'})= $sucursal_aux->armoComboSucursalesClientes(
																						$forminput->getfield('id_sucursal'),$forminput->getfield('h_cliente'),
																						'id_sucursal', 'cliente', 'cotizacion', $usuario->getProperty('id_usuario') 
																						, '', 'buscador', 'A','mostrar_regla');																
			#my $campoaux = Std::HTMLObject->new();	
			#$campoaux->setproperty('tipo','hidden');
			#$campoaux->setproperty('name','id_sucursal');
			#$campoaux->setproperty('value',$forminput->getfield('h_id_sucursal'));
			#my $atributos=undef;
			#$campoaux->setproperty('atributos',$atributos);		
			
			#==== Campo Inicio
			my $v_combo_inicio 		= &armocomboiniciofin('inicio',$forminput->getfield('h_inicio'));
			$camposform->{'inicio'}	= $v_combo_inicio->gethtml() ;
			##. " " . $campoaux->gethtml();																			

			
			#==== Campo Puerto
			($camposform->{'id_pais'}, $camposform->{'id_puerto'},
			$camposform->{'id_terminal'},$camposform->{'script_combos'})= 
							 &armoComboPuertosTerminales($forminput->getfield('h_id_pais'), 
														 $forminput->getfield('h_id_puerto'),
														 $forminput->getfield('h_id_terminal'),
														 'cotizacion', 
														 $grupo_usu);

            #==== Campo Tipo Carga
			my $v_combo_tipo_carga 		= &armocomboTipoCarga('tipo_carga',$forminput->getfield('h_tipo_carga'));
			$camposform->{'tipo_carga'}	= $v_combo_tipo_carga->gethtml();

            #==== Campo Carga en toneladas
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','tn_carga');
			$campoaux->setproperty('value',$forminput->getfield('h_tn_carga'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'tn_carga'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Entrada al Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','entrada');
			$campoaux->setproperty('value',$forminput->getfield('h_entrada'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'entrada'}	= $campoaux->gethtml();

			#==== Entrada al Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','hora_entrada');
			$campoaux->setproperty('value',$forminput->getfield('h_hora_entrada'));
			my $atributos=undef;
			$atributos->{'size'}='5';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','hora');
			$campoaux->setproperty('helper','reloj');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'hora_entrada'}	= $campoaux->gethtml();
	
			#==== Salida del Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','salida');
			$campoaux->setproperty('value',$forminput->getfield('h_salida'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'salida'}	= $campoaux->gethtml();

			#==== Salida del Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','hora_salida');
			$campoaux->setproperty('value',$forminput->getfield('h_hora_salida'));
			my $atributos=undef;
			$atributos->{'size'}='5';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','hora');
			$campoaux->setproperty('helper','reloj');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'hora_salida'}	= $campoaux->gethtml();

			
			 #==== Campo Tipo Carga
			my $v_combo_cb_medida 		= &armocomboUMedidaDraft('cb_medida',$forminput->getfield('h_cb_medida'));
			$camposform->{'cb_medida'}	= $v_combo_cb_medida->gethtml();
			
			#==== Campo Arrival Draft
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','arrival_draft');
			$campoaux->setproperty('value',$forminput->getfield('h_arrival_draft'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'arrival_draft'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo Sailing Draft
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','sailing_draft');
			$campoaux->setproperty('value',$forminput->getfield('h_sailing_draft'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'sailing_draft'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo Fin
			my $v_combo_fin		= &armocomboiniciofin('fin',$forminput->getfield('h_fin'));
			$camposform->{'fin'}	= $v_combo_fin->gethtml();
			
			#==== Campo fondeo
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fondeo');
			$campoaux->setproperty('value',$forminput->getfield('h_fondeo'));
			my $atributos=undef;
			$atributos->{'size'}='4';
			$atributos->{'maxlength'}='4';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'fondeo'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
	  
			#==== Campo Observaciones
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','observaciones');
			$campoaux->setproperty('content',$forminput->getfield('h_observaciones'));
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'observaciones'} 	= $campoaux->gethtml();

			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Create');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgicotizar . "?action=generate";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
		
	elsif ($action eq "editparadareal")
		{
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formcotizarpuertoreal);
			$tempform->setheaderhtml(0);
		
			my $txt_boton;
			my $camposform;
			my $validaciones="";
			
			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'tabla'}			= "";

			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);

			my $rec_parada	= $cotizacion->GetDatosParada($action, $parada_input);	
			### MMQT 27-JUN
			### Actualizo los datos programados si la operación esta en BO Cotizando
			### En cualquier otro estado actualizo la fecha y hora de entrada y salida reales. 
			### No los programados.
			if (!$txt_errores)
			{
				$forminput->setfield('entrada_real', 		$rec_parada->{'entrada_real'});
				$forminput->setfield('hora_entrada_real', 	$rec_parada->{'hora_entrada_real'});
				$forminput->setfield('salida_real', 		$rec_parada->{'salida_real'});
				$forminput->setfield('hora_salida_real', 	$rec_parada->{'hora_salida_real'});
        		$forminput->setfield('id_puerto', 		$rec_parada->{'id_puerto'});
				$forminput->setfield('id_terminal', 	$rec_parada->{'id_terminal'});
			}

			$camposform->{'action_form'}	= $Ope::Config::cgicotizar . "?action=updateparadareal&id=" . $cotizacion->getProperty('id_operacion') . "&parada=" . $parada_input;
			$txt_boton='Actualizar Parada';
						
			#==== Campo ID OPERACION
			$camposform->{'id_operacion'}	= $cotizacion->getProperty('id_operacion');

			#==== Campo Buque
			my $obj_buque	= Ope::Buque->new($conexionbd->conexion(),$cotizacion->getProperty('id_buque'));
			$camposform->{'buque'}	= $obj_buque->getProperty('nombre');


			#==== Campo Cliente
			my $obj_cliente 	= Ope::Cliente->new($conexionbd->conexion(),
										$cotizacion->getProperty('id_sucursal'),
										$cotizacion->getProperty('id_cliente'));
			$camposform->{'cliente'}	= $obj_cliente->getProperty('descripcion');
					
			#==== Campo Puerto
			$camposform->{'puerto'} =  $rec_parada->{'desc_puerto'};

			#==== Entrada al Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','entrada_real');
			$campoaux->setproperty('value',$forminput->getfield('entrada_real'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'entrada_real'}	= $campoaux->gethtml();

			#==== Entrada al Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','hora_entrada_real');
			$campoaux->setproperty('value',$forminput->getfield('hora_entrada_real'));
			my $atributos=undef;
			$atributos->{'size'}='5';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','hora');
			$campoaux->setproperty('helper','reloj');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'hora_entrada_real'}	= $campoaux->gethtml();
	
			#==== Salida del Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','salida_real');
			$campoaux->setproperty('value',$forminput->getfield('salida_real'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'salida_real'}	= $campoaux->gethtml();

			#==== Hora Salida del Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','hora_salida_real');
			$campoaux->setproperty('value',$forminput->getfield('hora_salida_real'));
			my $atributos=undef;
			$atributos->{'size'}='5';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','hora');
			$campoaux->setproperty('helper','reloj');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'hora_salida_real'}	= $campoaux->gethtml();

			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value',$txt_boton);
			$camposform->{'boton'} 	= $campoaux->gethtml();
						
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif (($action eq "altaparada") || ($action eq "editparada"))
		{
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formcotizarpuerto);
			$tempform->setheaderhtml(0);
		
			my $txt_boton;
			my $camposform;
			my $validaciones="";
			
			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'tabla'}			= "";

			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);

			if ($action eq "editparada")
				{
					my $rec_parada	= $cotizacion->GetDatosParada($action, $parada_input);	
					
					### MMQT 27-JUN
					### Actualizo los datos programados si la operación esta en BO Cotizando
					### En cualquier otro estado actualizo la fecha y hora de entrada y salida reales. 
					### No los programados.
					if (!$txt_errores)
						{
							$forminput->setfield('entrada', 		$rec_parada->{'entrada'});
							$forminput->setfield('hora_entrada', 	$rec_parada->{'hora_entrada'});
							$forminput->setfield('arrival_draft', 	$rec_parada->{'arrival_draft'});
							$forminput->setfield('salida', 			$rec_parada->{'salida'});
							$forminput->setfield('hora_salida', 	$rec_parada->{'hora_salida'});
							$forminput->setfield('sailing_draft', 	$rec_parada->{'sailing_draft'});
							$forminput->setfield('id_puerto', 		$rec_parada->{'id_puerto'});
							$forminput->setfield('id_terminal', 	$rec_parada->{'id_terminal'});
							$forminput->setfield('tipo_carga', 	    $rec_parada->{'tipo_carga'});
							$forminput->setfield('tn_carga', 	    $rec_parada->{'tn_carga'});
							$forminput->setfield('id_pais', 	    $rec_parada->{'id_pais'});
							$forminput->setfield('fondeo', 	   		$rec_parada->{'fondeo_rpl'});
						}

					$camposform->{'action_form'}	= $Ope::Config::cgicotizar . "?action=updateparada&id=" . $cotizacion->getProperty('id_operacion') . "&parada=" . $parada_input;
					$txt_boton='Update Port';
				}
			else
				{
					if (!$txt_errores)
						{
							$forminput->setfield('hora_entrada', 	'10:00');
							$forminput->setfield('hora_salida', 	'10:00');
						}					

					$camposform->{'action_form'}	= $Ope::Config::cgicotizar . "?action=addparada&id=" . $cotizacion->getProperty('id_operacion');
					$txt_boton='Add Port';				
				}
						
			#==== Campo ID OPERACION
			$camposform->{'id_operacion'}	= $cotizacion->getProperty('id_operacion');

			#==== Campo Buque
			my $obj_buque	= Ope::Buque->new($conexionbd->conexion(),$cotizacion->getProperty('id_buque'));
			$camposform->{'buque'}	= $obj_buque->getProperty('nombre');

			#==== Campo sucursal - cliente
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$cotizacion->getProperty('id_sucursal')); 
			$camposform->{'id_sucursal'}= $sucursal_aux->getProperty('nombre_sucursal');
																						
			#==== Campo Cliente
			my $obj_cliente 	= Ope::Cliente->new($conexionbd->conexion(),$cotizacion->getProperty('id_sucursal'), $cotizacion->getProperty('id_cliente'));
			$camposform->{'cliente'}	= $obj_cliente->getProperty('descripcion');
					
			#==== Campo Puerto
			($camposform->{'id_pais'}, $camposform->{'id_puerto'},$camposform->{'id_terminal'},
			$camposform->{'script_combos'})= 
					&armoComboPuertosTerminales($forminput->getfield('id_pais'), 
												$forminput->getfield('id_puerto'),
												$forminput->getfield('id_terminal'),
												'cotizarpuerto',
												$grupo_usu);

            #==== Campo Tipo Carga
			my $v_combo_tipo_carga 		= &armocomboTipoCarga('tipo_carga',$forminput->getfield('tipo_carga'));
			$camposform->{'tipo_carga'}	= $v_combo_tipo_carga->gethtml();

            #==== tonelaje carga
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','tn_carga');
			$campoaux->setproperty('value',$forminput->getfield('tn_carga'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'tn_carga'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();


			#==== Entrada al Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','entrada');
			$campoaux->setproperty('value',$forminput->getfield('entrada'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'entrada'}	= $campoaux->gethtml();

			#==== Entrada al Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','hora_entrada');
			$campoaux->setproperty('value',$forminput->getfield('hora_entrada'));
			my $atributos=undef;
			$atributos->{'size'}='5';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','hora');
			$campoaux->setproperty('helper','reloj');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'hora_entrada'}	= $campoaux->gethtml();
	
			#==== Salida del Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','salida');
			$campoaux->setproperty('value',$forminput->getfield('salida'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'salida'}	= $campoaux->gethtml();

			#==== Hora Salida del Puerto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','hora_salida');
			$campoaux->setproperty('value',$forminput->getfield('hora_salida'));
			my $atributos=undef;
			$atributos->{'size'}='5';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','hora');
			$campoaux->setproperty('helper','reloj');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'hora_salida'}	= $campoaux->gethtml();
			
			 #==== Campo Unidad de Medida
			my $v_combo_um	= &armocomboUMedidaDraft('cb_medida',$forminput->getfield('cb_medida'));
			$camposform->{'cb_medida'}	= $v_combo_um->gethtml();


			#==== Campo Arrival Draft
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','arrival_draft');
			$campoaux->setproperty('value',$forminput->getfield('arrival_draft'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'arrival_draft'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo Sailing Draft
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','sailing_draft');
			$campoaux->setproperty('value',$forminput->getfield('sailing_draft'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'sailing_draft'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo Sailing Draft
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fondeo');
			$campoaux->setproperty('value',$forminput->getfield('fondeo'));
			my $atributos=undef;
			$atributos->{'size'}='4';
			$atributos->{'maxlength'}='4';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'fondeo'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value',$txt_boton);
			$camposform->{'boton'} 	= $campoaux->gethtml();
						
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif (($action eq "altaitem") || ($action eq "edititem") || ($action eq "altaajuste") || ($action eq "editajuste"))
		{
			
			my $tempform = Std::Template->new();
			
			# Si cambio_cliente está seteada es que solo puedo actualizar el cliente del item
			
			if ( $cambio_cliente ) {
			        $tempform->setruta($Ope::Config::formajusteclienteitem);
			}else{        
			       $tempform->setruta($Ope::Config::formcotizaritem);
			}    
			$tempform->setheaderhtml(0);
			$Std::Config::debugging_digikol->ShowOnDebug('TEMPLATE: ' . $tempform->getruta() . '<br>');
			my $txt_boton;
			my $camposform;
			my $validaciones="";
			
			$camposform->{'txt_errores'}	= $txt_errores ;
			$camposform->{'tabla'}			= "";

			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			my $rec_parada	= $cotizacion->GetDatosParada($action, $parada_input);		
			my $obj_articulo;
			my $cliente_aux;
			my $id_sucursal_cli = "";
			my $cliente_sel		= "";
			
			my $permite_edicion_proveedor="S";
			
			if ($action eq "edititem")
				{
					my $rec_item	= $cotizacion->GetDatosLinea($action, $parada_input, $linea_input);
					$obj_articulo = Ope::Articulo->new($conexionbd->conexion(), 
						$rec_item->{'id_sucursal'}, 
						$rec_item->{'id_item'});
						
						$cliente_aux	= Ope::Cliente->new($conexionbd->conexion());
						$camposform->{'id_cliente'} = 
						($cliente_aux->GetComboClientes( $cotizacion->getProperty('id_operacion'),
														 $rec_item->{'id_cliente'}, 
														 $rec_item->{'id_sucursal'}
														 ))->gethtml('N', 'input','value','');
					
                    $Std::Config::debugging_digikol->ShowOnDebug('Edit Item: txt_errores -> ' . $txt_errores . "<br> id_cliente -> " . $rec_item->{'id_cliente'});

					if (!$txt_errores)
						{
                            $Std::Config::debugging_digikol->ShowOnDebug(' Completo datos <br> ' );
							$forminput->setfield('id_item', 			$rec_item->{'id_item'});
							$forminput->setfield('precio_unitario', 	$rec_item->{'precio_unitario_real'});
							$forminput->setfield('cant', 				$rec_item->{'cant_real'});
							# $forminput->setfield('descuento_visible', 	$rec_item->{'descuento_visible_real'});
							# $forminput->setfield('descuento_invisible', $rec_item->{'descuento_invisible_real'});
							$forminput->setfield('prestador', 			$rec_item->{'id_proveedor'});	
                            $forminput->setfield('id_cliente', 			$rec_item->{'id_cliente'});	
							$forminput->setfield('observaciones',	 	$rec_item->{'observaciones'});	
						}

					$camposform->{'action_form'}	= $Ope::Config::cgicotizar . "?action=updateitem&id=" . 
												$cotizacion->getProperty('id_operacion') . "&parada=" . 
												$parada_input . "&linea=" . $linea_input . 
												 "&id_sucursal=" . $rec_item->{'id_sucursal'};
					$txt_boton='Editar Item';
				}
			elsif ($action eq "editajuste")
				{
				    $Std::Config::debugging_digikol->ShowOnDebug('Estoy en editajuste............. <br>');
					my $rec_item	= $cotizacion->GetDatosLinea($action, $parada_input, $linea_input);
					$obj_articulo = Ope::Articulo->new($conexionbd->conexion(), 
							$rec_item->{'id_sucursal'}, 
							$rec_item->{'id_item'});
					$Std::Config::debugging_digikol->ShowOnDebug('Id sucursal ITEM : ' . $rec_item->{'id_sucursal'}
																. '............ <br>');	
					$Std::Config::debugging_digikol->ShowOnDebug('Id ITEM : ' . $rec_item->{'id_item'}
																. '............ <br>');																	
					$cliente_aux	= Ope::Cliente->new($conexionbd->conexion());
					$camposform->{'id_cliente'} = 
					($cliente_aux->GetComboClientes($cotizacion->getProperty('id_operacion'), 
												$rec_item->{'id_cliente'}, 
												$rec_item->{'id_sucursal'}
												))->gethtml('N', 'input','value','');
					
					
					if (!$txt_errores)
						{
						    $forminput->setfield('id_item', 			$rec_item->{'id_item'});
						    $forminput->setfield('observaciones',	 	$rec_item->{'observaciones'});	
						    
						    if ( !$cambio_cliente ){
								$forminput->setfield('precio_unitario', 	$rec_item->{'precio_unitario_real'});
							    $forminput->setfield('cant', 				$rec_item->{'cant_real'});
							    # $forminput->setfield('descuento_visible', 	$rec_item->{'descuento_visible_real'});
							    # $forminput->setfield('descuento_invisible', $rec_item->{'descuento_invisible_real'});
							    $forminput->setfield('prestador', 			$rec_item->{'id_proveedor'});	
							}else{
							    $forminput->setfield('id_cliente', 			$rec_item->{'id_cliente'});	
							}
						}

                    if ( $cambio_cliente ) {
					    $camposform->{'action_form'}	= $Ope::Config::cgicotizar . "?action=updateajuste&id=" . 
														$cotizacion->getProperty('id_operacion') . 
														"&parada=" . $parada_input . 
														"&linea=" . $linea_input . 
														"&id_sucursal=" . $rec_item->{'id_sucursal'} .
														"&cambio_cliente=Y" ;
					}else{
					    $camposform->{'action_form'}	= $Ope::Config::cgicotizar . "?action=updateajuste&id=" . 
														$cotizacion->getProperty('id_operacion') . 
														"&parada=" . $parada_input . 
														"&linea=" . $linea_input;    
					}    
					$txt_boton='Actualizar Item';

					# Si se utilizó en la proforma o tiene una OC generada no permito la modificación del Proveedor
					if (($rec_item->{'cant_cotiz'} != 0) || $rec_item->{'id_oc_tango'})
						{$permite_edicion_proveedor="N";}

				}
			elsif ($action eq "altaajuste")
				{
					
					$obj_articulo = Ope::Articulo->new($conexionbd->conexion(), 
								$forminput->getfield('id_sucursal_extra'), 
								$forminput->getfield('agregaritem'));
								
					my $clienteaux = Ope::Cliente->new($conexionbd->conexion(), $cotizacion->getProperty('id_sucursal'), $cotizacion->getProperty('id_cliente'));
					# if ( $forminput->getfield('id_sucursal') ne $forminput->getfield('id_sucursal_extra'))
					# {
						# $id_sucursal_cli = $forminput->getfield('id_sucursal_extra');
						# $cliente_sel		= "";
					# }
					# else 
					# {	$id_sucursal_cli = $forminput->getfield('id_sucursal');
						# $cliente_sel	 = $cotizacion->getProperty('id_cliente');	
					# } 				
					if ( $forminput->getfield('id_sucursal_extra') eq $cotizacion->getProperty('id_sucursal'))
					{
						$cliente_sel		= $cotizacion->getProperty('id_cliente');
					} 
					else {
					
						### Selecciono el código de cliente 
						my $clienteaux1 = Ope::Cliente->new($conexionbd->conexion());
						$clienteaux1->getDatosFromCod( $clienteaux->getProperty('COD_CLIENT'), $forminput->getfield('id_sucursal_extra'));
						$cliente_sel     = $clienteaux1->getProperty('codigo')
					}
					$Std::Config::debugging_digikol->ShowOnDebug('En altaajuste ID_CLIENTE selected -> ' . 
								$cliente_sel);
					$cliente_aux	= Ope::Cliente->new($conexionbd->conexion());
					$camposform->{'id_cliente'} = 
						($cliente_aux->GetComboClientes($cotizacion->getProperty('id_operacion'), 
														$cliente_sel, 
														$forminput->getfield('id_sucursal_extra'))
														)->gethtml('N', 'input','value','');			
								
					$Std::Config::debugging_digikol->ShowOnDebug('En altaajuste ID_SUCURSAL -> ' . 
					$forminput->getfield('id_sucursal_extra') . "<br> ID_ITEM -> " . 
					$forminput->getfield('agregaritem'));
					if (!$txt_errores)
						{
							$forminput->setfield('cant', 			    $obj_articulo->getProperty('cant_x_default'));
							# $forminput->setfield('descuento_visible',	'0');
							# $forminput->setfield('descuento_invisible',	'0');
							# $forminput->setfield('observaciones',	 		'');	
						}					

					$camposform->{'action_form'}	= $Ope::Config::cgicotizar . "?action=addajuste&id=" .
															$cotizacion->getProperty('id_operacion') . 
															"&parada=" . $parada_input . 
															"&id_sucursal=" . 
															$forminput->getfield('id_sucursal_extra') ;
					$txt_boton='Agregar Extra Costo';
				}
			else
				{
					$Std::Config::debugging_digikol->ShowOnDebug('Estoy en altaitem .... <br>');
					$Std::Config::debugging_digikol->ShowOnDebug('ID_SUCURSAL: ' . $id_sucursal_input . ' .... <br>');
					my $clienteaux = Ope::Cliente->new( $conexionbd->conexion(), $cotizacion->getProperty('id_sucursal'), $cotizacion->getProperty('id_cliente'));
											
					my $cliente_sel = "";						
									
					if ( $id_sucursal_input )
					{
							$obj_articulo = Ope::Articulo->new($conexionbd->conexion(), 
								$id_sucursal_input,  $forminput->getfield('id_item') );
								
							$id_sucursal_cli = $id_sucursal_input;
														
								
					} else 
					{	
							
							$Std::Config::debugging_digikol->ShowOnDebug('SUCURSAL EXTRA : ' . $forminput->getfield('id_sucursal_extra') . ' ');
							$obj_articulo = Ope::Articulo->new($conexionbd->conexion(), 
								$forminput->getfield('id_sucursal_extra'), 
								$forminput->getfield('agregaritem'));
							
							if ( $cotizacion->getProperty('id_sucursal') ne $forminput->getfield('id_sucursal_extra'))
							{
								$Std::Config::debugging_digikol->ShowOnDebug('Sucursales diferentes .... <br>');	
								$id_sucursal_cli = $forminput->getfield('id_sucursal_extra');
								
								### Selecciono el código de cliente 
								my $clienteaux1 = Ope::Cliente->new($conexionbd->conexion());
								$clienteaux1->getDatosFromCod( $clienteaux->getProperty('COD_CLIENT'), $forminput->getfield('id_sucursal_extra'));
								$cliente_sel     = $clienteaux1->getProperty('codigo')
								
								
							}
							else 
							{	$id_sucursal_cli = $cotizacion->getProperty('id_sucursal');
								$cliente_sel     = $cotizacion->getProperty('id_cliente');
								
							} 				
					}	
					
					$Std::Config::debugging_digikol->ShowOnDebug('Cliente Sel :  ' . 
												$cliente_sel . 	' .... <br>');													
					
					$cliente_aux	= Ope::Cliente->new($conexionbd->conexion());
					$camposform->{'id_cliente'} = ($cliente_aux->GetComboClientes( $cotizacion->getProperty('id_operacion'),
														$cliente_sel, 
														$id_sucursal_cli)
														)->gethtml('N', 'input','value','');						

					if (!$txt_errores)
						{
							$forminput->setfield('cant', 			$obj_articulo->getProperty('cant_x_default'));
							# $forminput->setfield('descuento_visible',	'0');
							# $forminput->setfield('descuento_invisible',	'0');
							# $forminput->setfield('observaciones',	 		'');	
						}					

					$camposform->{'action_form'}	= $Ope::Config::cgicotizar . "?action=additem&id=" 
												. $cotizacion->getProperty('id_operacion') . 
												"&parada=" . $parada_input .
												"&id_sucursal=" . 	$id_sucursal_cli;
					$txt_boton='Agregar Item';
				}

			#==== Campo id de Operación
			$camposform->{'id_operacion'}	= $cotizacion->getProperty('id_operacion');
		
			if ($parada_input eq "0")
				{$camposform->{'id_puerto'}		= "General";}
			else			
				{$camposform->{'id_puerto'}		= $rec_parada->{'id_puerto'};}
						
			# Ya estaba el objeto cotización con los datos de la operación en curso. 
			#my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $id_operacion_input);
			my $content;
		
			if ( ($obj_articulo->getProperty('id_sucursal') eq 7 || $obj_articulo->getProperty('id_sucursal') eq 8) and  $cotizacion->getProperty('id_plancuentas')){
				my $plancuentaaux = Ope::PlanCuenta->new($conexionbd->conexion(), $cotizacion->getProperty('id_plancuentas'));
				$content=$plancuentaaux->getNombreItemPlanCuentas($obj_articulo->getProperty('id_item'),$obj_articulo->getProperty('id_sucursal'));
			}else{
				$content=$obj_articulo->getProperty('descripcion');
	
			}	
			
			
			if (!$content){
				$content=$obj_articulo->getProperty('descripcion');
			}																	
			#==== Campo id de item
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_item');
			$campoaux->setproperty('value',$obj_articulo->getProperty('id_item'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'id_item'} 	= $campoaux->gethtml() . $content;
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			
			#==== Campo Cliente
			
			# if ( $forminput->getfield('id_sucursal') eq "")
				# {$forminput->setfield('id_sucursal',$cotizacion->getProperty('id_sucursal'));}
			
			# if ( $forminput->getfield('id_sucursal') ne $forminput->getfield('id_sucursal_extra'))
			# {
				# $id_sucursal_cli = $forminput->getfield('id_sucursal_extra');
				# $cliente_sel		= "";
			# }
			# else 
			# {	$id_sucursal_cli = $forminput->getfield('id_sucursal');
				# $cliente_sel	 = $forminput->getfield('id_cliente');
			#} 	
							
			# if($forminput->getfield('id_cliente') eq "")
				# {$forminput->setfield('id_cliente',$cotizacion->getProperty('id_cliente'));}
					
			# $Std::Config::debugging_digikol->ShowOnDebug('CLIENTE :'
											# . $cliente_sel . '... <br>');			

 		    # $cliente_aux	= Ope::Cliente->new($conexionbd->conexion());
			# $camposform->{'id_cliente'} = 
					# ($cliente_aux->GetComboClientes($cliente_sel, 
						# $id_sucursal_cli))->gethtml('N', 'input','value','');
			
			#==== Campo Proveedor
			my $proveedor_aux;
			my $precio_selected;
			
			if ($permite_edicion_proveedor eq "S")
				{
					 $Std::Config::debugging_digikol->ShowOnDebug('Alta item. el proveedor permite edicion............. <br>');
		 		    $proveedor_aux	= Ope::Prestador->new($conexionbd->conexion());					
					($camposform->{'prestador'}, $camposform->{'script_prestadores'}, $precio_selected) = 
							$proveedor_aux->GetComboEspecialPrestadores($obj_articulo->getProperty('id_sucursal'),
																		$rec_parada->{'id_puerto'},
																		$obj_articulo->getProperty('id_item'),
																		$forminput->getfield('prestador'));
				}
			else
				{				
					$Std::Config::debugging_digikol->ShowOnDebug('Alta item. el proveedor 
												NO permite edicion............. <br>');	
					$proveedor_aux	= Ope::Prestador->new(	$conexionbd->conexion(),
															$obj_articulo->getProperty('id_sucursal'),
															$forminput->getfield('prestador'));
					
					my $campoaux = Std::HTMLObject->new();	
					$campoaux->setproperty('tipo','hidden');
					$campoaux->setproperty('name','prestador');
					$campoaux->setproperty('value',$forminput->getfield('prestador'));
					my $atributos=undef;
					$campoaux->setproperty('atributos',$atributos);
					
					$camposform->{'prestador'} 			= $campoaux->gethtml() . $proveedor_aux->getProperty('descripcion');
					$camposform->{'script_prestadores'} = "";
				}


			if ((($action eq "altaitem") || ($action eq "altaajuste")) && (!$txt_errores))
				{
					$forminput->setfield('precio_unitario',$precio_selected);
				}

		    # $forminput->setfield('total_bruto',$forminput->getfield('precio_unitario') * $forminput->getfield('cant'));
		    # $forminput->setfield('total_dto_visible',$forminput->getfield('total_bruto') * ($forminput->getfield('descuento_visible') / 100));
		    # $forminput->setfield('total_dto_invisible',$forminput->getfield('total_bruto') * ($forminput->getfield('descuento_invisible') / 100));
		    # $forminput->setfield('total_neto',$forminput->getfield('total_bruto') - $forminput->getfield('total_dto_visible') - $forminput->getfield('total_dto_invisible'));
						
		    $forminput->setfield('total_neto',$forminput->getfield('precio_unitario') * $forminput->getfield('cant'));
					
			#==== Campo Link para ayuda de cálculo de precio del item
			### Seteo imagen para el boton de Ayuda de OC
			my $tagimghelp	= Std::HTMLObject->new();	
			$tagimghelp->setproperty('tipo','img');
			$tagimghelp->setproperty('name','img_help_item');
			$tagimghelp->setproperty('alt','Cálculo automático del precio');
			my $atributos=undef;
			$atributos->{'height'}='16';
			$atributos->{'border'}='0';
			$tagimghelp->setproperty('src',$Std::Theme::iconocalculadora);
			$tagimghelp->setproperty('atributos',$atributos);

				my $linktag = Std::HTMLObject->new();	
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkcalcular');
			$linktag->setproperty('href', "javascript:abroventana('" . $Ope::Config::cgicalculos . "?action=parametros&tipo=popup&articulo=" . $obj_articulo->getProperty('id_item') . "&buque=" . $cotizacion->getProperty('id_buque') . "');");
			$linktag->setproperty('content',$tagimghelp->gethtml());
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);
						
			#==== Campo Precio Unitario
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','precio_unitario');
			$campoaux->setproperty('value',$forminput->getfield('precio_unitario'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			# $atributos->{'onchange'} ='document.itemcotizacion.total_bruto.value=document.itemcotizacion.precio_unitario.value * document.itemcotizacion.cant.value; ';
			# $atributos->{'onchange'}.='document.itemcotizacion.total_dto_invisible.value=document.itemcotizacion.total_bruto.value * (document.itemcotizacion.descuento_invisible.value / 100); ';
			# $atributos->{'onchange'}.='document.itemcotizacion.total_dto_visible.value=document.itemcotizacion.total_bruto.value * (document.itemcotizacion.descuento_visible.value / 100); ';
			# $atributos->{'onchange'}.='document.itemcotizacion.total_neto.value=document.itemcotizacion.total_bruto.value - document.itemcotizacion.total_dto_visible.value - document.itemcotizacion.total_dto_invisible.value; ';
			$atributos->{'onchange'}.='document.itemcotizacion.total_neto.value=document.itemcotizacion.precio_unitario.value * document.itemcotizacion.cant.value; ';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal_negpos');
			$campoaux->setproperty('nulos','N');
			$camposform->{'precio_unitario'} 	= $campoaux->gethtml() . " " . $linktag->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo Unidades
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','cant');
			$campoaux->setproperty('value',$forminput->getfield('cant'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			# $atributos->{'onchange'} ='document.itemcotizacion.total_bruto.value=document.itemcotizacion.precio_unitario.value * document.itemcotizacion.cant.value; ';
			# $atributos->{'onchange'}.='document.itemcotizacion.total_dto_invisible.value=document.itemcotizacion.total_bruto.value * (document.itemcotizacion.descuento_invisible.value / 100); ';
			# $atributos->{'onchange'}.='document.itemcotizacion.total_dto_visible.value=document.itemcotizacion.total_bruto.value * (document.itemcotizacion.descuento_visible.value / 100); ';
			# $atributos->{'onchange'}.='document.itemcotizacion.total_neto.value=document.itemcotizacion.total_bruto.value - document.itemcotizacion.total_dto_visible.value - document.itemcotizacion.total_dto_invisible.value; ';
			$atributos->{'onchange'}.='document.itemcotizacion.total_neto.value=document.itemcotizacion.precio_unitario.value * document.itemcotizacion.cant.value; ';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal_negpos');
			$campoaux->setproperty('nulos','N');
			$camposform->{'cant'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			$camposform->{'desc_unidad'} = $obj_articulo->getDescUnidad();

		
			#==== Campo Precio Total Neto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','total_neto');
			$campoaux->setproperty('value',$forminput->getfield('total_neto'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$atributos->{'disabled'}='true';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'total_neto'} 	= $campoaux->gethtml();

			#==== Campo Observaciones
			my $observaciones=$forminput->getfield('observaciones');
			$observaciones =~ s/<br>/\n/ig;
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','observaciones');
			$campoaux->setproperty('content',$observaciones);
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'observaciones'} 	= $campoaux->gethtml();

			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value',$txt_boton);
			$camposform->{'boton'} 	= $campoaux->gethtml();
						
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
		elsif (($action eq "altaitem_provee") || ($action eq "altaajuste_provee") )
		
		{
			$Std::Config::debugging_digikol->ShowOnDebug('Estoy en altaitem_provee .... <br>');
			my $tempform = Std::Template->new();
			$tempform->setruta($Ope::Config::formcotizaritemsprovee);
			$tempform->setheaderhtml(0);
		
			my $txt_boton;
			my $camposform;
			my $validaciones="";
			
			$camposform->{'txt_errores'}	= $txt_errores ;
			$camposform->{'tabla'}			= "";

			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			my $clienteaux = Ope::Cliente->new($conexionbd->conexion(), $cotizacion->getProperty('id_sucursal'), $cotizacion->getProperty('id_cliente'));
			my $rec_parada	= $cotizacion->GetDatosParada($action, $parada_input);	
			my $proveedoraux;
			$Std::Config::debugging_digikol->ShowOnDebug('Sucursal en altaitem_provee : ' . 
								$forminput->getfield('id_sucursal_extra') . ' .... <br>');
 		    $proveedoraux	= Ope::Prestador->new($conexionbd->conexion(), 
										$forminput->getfield('id_sucursal_extra'), 
										$forminput->getfield('agregarprovee'));	
			$Std::Config::debugging_digikol->ShowOnDebug('Prestador:  ' . 
						$proveedoraux->getProperty('codigo') . '....' . 
						' agregarprovee -->  ' . $forminput->getfield('agregarprovee') . ' <br>');							
			my $obj_articulo;		
			
			my $permite_edicion_proveedor="S";
			
			if ($action eq "altaajuste_provee")
				{

					($camposform->{'items_provee'}, $validaciones)
									= &armoTablaItemsProvee($conexionbd->conexion(),
														$proveedoraux, 
														$rec_parada,
														$cotizacion);
					$camposform->{'action_form'}	= $Ope::Config::cgicotizar . "?action=addajuste_provee&id=" 
														. $cotizacion->getProperty('id_operacion') . "&parada=" 
														. $parada_input . "&id_sucursal="
														. $forminput->getfield('id_sucursal_extra');
					$txt_boton='Agregar Extra Costos';
				}
			else
				{
					# Creo una tabla con todos los items para ese puerto de ese proveedor.
					($camposform->{'items_provee'}, $validaciones)	= 
									&armoTablaItemsProvee($conexionbd->conexion(),
														$proveedoraux, 
														$rec_parada,
														$cotizacion);
					$camposform->{'action_form'}	= $Ope::Config::cgicotizar . 
													  "?action=additems_provee&id="	. 
													  $cotizacion->getProperty('id_operacion') . 
													  "&parada=" .	$parada_input . 
													  "&id_sucursal=" . 
													  $forminput->getfield('id_sucursal_extra');
					$txt_boton='Agregar Items';
				}

			#==== Campo id de Operación
			$camposform->{'id_operacion'}	= $cotizacion->getProperty('id_operacion');
		
			if ($parada_input eq "0")
				{$camposform->{'id_puerto'}		= "General";}
			else			
				{$camposform->{'id_puerto'}		= $rec_parada->{'id_puerto'};}

			#==== Campo cliente
			# my $campoauxcl = Std::HTMLObject->new();	
			# $campoauxcl->setproperty('tipo','hidden');
			# $campoauxcl->setproperty('name','id_cliente');
			# $campoauxcl->setproperty('value',$cotizacion->getProperty('id_cliente'));
			# my $atributos=undef;
			# $campoauxcl->setproperty('atributos',$atributos);
			my $cliente_sel = "";
			if ( $forminput->getfield('id_sucursal_extra') eq $cotizacion->getProperty('id_sucursal'))
			{
						$cliente_sel		= $cotizacion->getProperty('id_cliente');
			} else{
						### Selecciono el código de cliente 
						my $clienteaux1 = Ope::Cliente->new($conexionbd->conexion());
						$clienteaux1->getDatosFromCod( $clienteaux->getProperty('COD_CLIENT'), $forminput->getfield('id_sucursal_extra'));
						$cliente_sel     = $clienteaux1->getProperty('codigo')
			}
						
			my $cliente_aux	= Ope::Cliente->new($conexionbd->conexion());
			$camposform->{'id_cliente'} = 
						($cliente_aux->GetComboClientes( $cotizacion->getProperty('id_operacion'),
														 $cliente_sel, 
														 $forminput->getfield('id_sucursal_extra')
														 ))->gethtml('N', 'input','value','');
			# my $campoauxcl = Std::HTMLObject->new();	
			# $campoauxcl->setproperty('tipo','hidden');
			# $campoauxcl->setproperty('name','id_cliente');
			# $campoauxcl->setproperty('value',$cotizacion->getProperty('id_cliente'));
			# my $atributos=undef;
			# $campoauxcl->setproperty('atributos',$atributos);
			
			#==== Campo Proveedor
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','prestador');
			$campoaux->setproperty('value',$forminput->getfield('agregarprovee'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
					
			$camposform->{'prestador'} 			= $proveedoraux->getProperty('descripcion')
												. ' ' . $campoaux->gethtml();
												##. $campoauxcl->gethtml ;
			$camposform->{'script_prestadores'} = "";

			#==== Boton Check
    		my $campoaux = Std::HTMLObject->new();	
	    	$campoaux->setproperty('tipo','button');
		    $campoaux->setproperty('name','boton_check');
			$campoaux->setproperty('value','Check All');
			    
			$atributos->{'onclick'} ='checkAll(document.itemcotizacion.cargaritem); ';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'boton_check'} 	= $campoaux->gethtml();
			    
			#==== Boton Unckeck
    		my $campoaux = Std::HTMLObject->new();	
	    	$campoaux->setproperty('tipo','button');
		    $campoaux->setproperty('name','boton_uncheck');
			$campoaux->setproperty('value','UnCheck All');
			$atributos->{'onclick'} ='uncheckAll(document.itemcotizacion.cargaritem); ';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'boton_uncheck'} 	= $campoaux->gethtml();
			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value',$txt_boton);
			$camposform->{'boton'} 	= $campoaux->gethtml();
						
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}		
	elsif ($action eq "puertos")
		{
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formcotizarpuerto);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
					
			my $v_combo_clientes 	= Std::ComboTabla->new($conexionbd->conexion(),'cliente', $Tango::Config::tablaclientes , $Tango::Config::campo_id_cliente , $Tango::Config::campo_desc_cliente, $forminput->getfield('cliente'),'','');
			my $v_combo_buques 		= Std::ComboTabla->new($conexionbd->conexion(),'buque', 'isa_buques' , 'id_buque', 'nombre', $forminput->getfield('buque'),'','');
			
			$camposform->{'buque'}	= $v_combo_buques->gethtml('N');
			$camposform->{'cliente'}= $v_combo_clientes->gethtml('N');
			
			$camposform->{'txt_errores'}	= $txt_errores;
			($camposform->{'tabla'}, my $validacionespuertos) = &PreparoTablaPuertos($conexionbd, $action);

			$validaciones.=$validacionespuertos;
			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Crear Cotización Default');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgicotizar . "?action=add";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "generate")
		{			
			#Grabo la cotización por Default
			$Std::Config::debugging_digikol->ShowOnDebug(' ope_cotizar.cgi -> *** generate *** buque:  ' 
												. $forminput->getfield('buque') . '<br>');
			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion());
			
			
			if ( !$forminput->getfield('buque'))
			{
			
				my $caladotbn = $forminput->getfield('h_calado');
				$Std::Config::debugging_digikol->ShowOnDebug(' Seteo en 0 al buque id <br>');
				if ( $forminput->getfield('h_cb_medida_tbn') eq 'M')
					{$caladotbn = $forminput->getfield('h_calado') * 3.28084;}
				
				$cotizacion->setProperty('id_buque',		0);
				$cotizacion->setProperty('b_nombre_buque'	, $forminput->getfield('h_nombre_buque'));
				$cotizacion->setProperty('b_dwt'			, $forminput->getfield('h_dwt'));
				$cotizacion->setProperty('b_eslora'			, $forminput->getfield('h_eslora'));
				$cotizacion->setProperty('b_manga'			, $forminput->getfield('h_manga'));
				$cotizacion->setProperty('b_puntal'			, $forminput->getfield('h_puntal'));
				$cotizacion->setProperty('b_calado'			, $caladotbn);
				$cotizacion->setProperty('b_tonel'			, $forminput->getfield('h_tonel'));
				$cotizacion->setProperty('b_tonel_bruto'	, $forminput->getfield('h_tonel_bruto'));
				$cotizacion->setProperty('b_tipo_buque'		, $forminput->getfield('h_tipo_buque'));
				$cotizacion->setProperty('b_size'				, $forminput->getfield('h_size'));
			} else {
				my $buqueaux	= Ope::Buque->new($conexionbd->conexion(), $forminput->getfield('buque') );
				$cotizacion->setProperty('id_buque'			, $forminput->getfield('buque'));
				$cotizacion->setProperty('b_nombre_buque'	, $buqueaux->getProperty('nombre'));
				if ( $buqueaux->getProperty('dwt'))
					{ $cotizacion->setProperty('b_dwt'			, $buqueaux->getProperty('dwt'));}
				else 
					{$cotizacion->setProperty('b_dwt'			, 0);}
				$cotizacion->setProperty('b_eslora'			, $buqueaux->getProperty('eslora'));
				$cotizacion->setProperty('b_manga'			, $buqueaux->getProperty('manga'));
				$cotizacion->setProperty('b_puntal'			, $buqueaux->getProperty('puntal'));
				$cotizacion->setProperty('b_calado'			, $buqueaux->getProperty('calado'));
				$cotizacion->setProperty('b_tonel'			, $buqueaux->getProperty('tonel'));
				$cotizacion->setProperty('b_tonel_bruto'	, $buqueaux->getProperty('tonel_bruto'));
				$cotizacion->setProperty('b_tipo_buque'		, $buqueaux->getProperty('tipo_buque'));
				$cotizacion->setProperty('b_size'			, $buqueaux->getProperty('size'));
			
			}
			
			$cotizacion->setProperty('id_sucursal',		$forminput->getfield('id_sucursal'));
			$cotizacion->setProperty('id_cliente',		$forminput->getfield('cliente'));
			$cotizacion->setProperty('id_buque',		$forminput->getfield('buque'));
			$cotizacion->setProperty('tipo',			$forminput->getfield('tipo'));
			$cotizacion->setProperty('id_tipo_serv',	$forminput->getfield('id_tipo_serv'));
			$cotizacion->setProperty('inicio',			$forminput->getfield('inicio'));
			$cotizacion->setProperty('fin',				$forminput->getfield('fin'));
			$cotizacion->setProperty('observaciones',	$forminput->getfield('observaciones'));
			$cotizacion->setProperty('usuario_isa',		$usuario->getProperty('id_usuario'));
			if ( $cotizacion->getProperty('id_sucursal') eq 7 or $cotizacion->getProperty('id_sucursal') eq 10 ) ## navi y cruising
			{
				my $plancuentaaux = Ope::PlanCuenta->new($conexionbd->conexion());
				my $id_plancuentas =  $plancuentaaux->getPlanCuentasCliente($cotizacion->getProperty('id_cliente'));
				if ( $id_plancuentas )
					{ $cotizacion->setProperty('id_plancuentas', $id_plancuentas)};
			}										   

			##A la funcion checkReglaCliente le paso 1, que es el id del acuerdo cofco
			my $cofco = &checkReglaCliente(1, $forminput->getfield('cliente'));
			
			if ($cofco){
				$cotizacion->setProperty('cofco', $cofco);
			}else{
				$cotizacion->setProperty('cofco', 'N');
			}																				
			$Std::Config::debugging_digikol->ShowOnDebug(' ope_cotizar.cgi -> *** generate ***  <br>');
			my $arrival_draft = $forminput->getfield('arrival_draft');
			my $sailing_draft = $forminput->getfield('sailing_draft');
			
			if ( $forminput->getfield('cb_medida') eq 'M')
			{
				$arrival_draft = $arrival_draft * 3.28084;
				$sailing_draft = $sailing_draft * 3.28084;
				
			}
			$arrival_draft = sprintf("%.2f", $arrival_draft );
			$sailing_draft = sprintf("%.2f", $sailing_draft );
			my $errores="";
			$errores.=$cotizacion->graboCabeceraCotizacion();
			$errores.=$cotizacion->graboPuertoCotizacion(
												$forminput->getfield('id_pais'),
												$forminput->getfield('id_puerto'),
												$forminput->getfield('id_terminal'),
												$forminput->getfield('tipo_carga'),
												$forminput->getfield('tn_carga'),
											   	$forminput->getfield('entrada'),
											   	$forminput->getfield('hora_entrada'),
											   	$forminput->getfield('salida'),
											   	$forminput->getfield('hora_salida'),
											   	$arrival_draft,
											   	$sailing_draft,
												$forminput->getfield('fondeo')
											   );
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la generación de la cotización:<br><br>" . $errores;
				 $pantalla .= "<br><br>Para visualizarla <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a>";
				 $pantalla .= "<br>Para eliminarla <a href=\"" . $Ope::Config::cgicotizar . "?action=delete&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a></span>";
				}
			else
				{$pantalla = "La cotización se ha generado con éxito.<br><br>Para visualizarla <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a>";}
		}
	elsif ($action eq "verTrace")
		{
		$pantalla=&showTrace($id_sucursal_input, $pantalla);
	}
	elsif ($action eq "addparada")
		{			
		
			my $arrival_draft = $forminput->getfield('arrival_draft');
			my $sailing_draft = $forminput->getfield('sailing_draft');
			
			if ( $forminput->getfield('cb_medida') eq 'M')
			{
				$arrival_draft = $arrival_draft * 3.28084;
				$sailing_draft = $sailing_draft * 3.28084;
				
			}
			$arrival_draft = sprintf("%.2f", $arrival_draft );
			$sailing_draft = sprintf("%.2f", $sailing_draft );
			#Grabo la nueva Parada
			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			my $errores.=$cotizacion->graboPuertoCotizacion(
												$forminput->getfield('id_pais'),
												$forminput->getfield('id_puerto'),
												$forminput->getfield('id_terminal'),
												$forminput->getfield('tipo_carga'),
												$forminput->getfield('tn_carga'),
											   	$forminput->getfield('entrada'),
											   	$forminput->getfield('hora_entrada'),
											   	$forminput->getfield('salida'),
											   	$forminput->getfield('hora_salida'),
											   	$arrival_draft,
											   	$sailing_draft,
												$forminput->getfield('fondeo')
											   );

			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al agregar la parada:<br><br>" . $errores;
				 $pantalla .= "<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";
				}
			else
				{$pantalla = "La parada se ha agregado exitosamente.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";}
		}
	elsif ($action eq "additem")
		{			
			#Grabo el nuevo Item
			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			$Std::Config::debugging_digikol->ShowOnDebug(' ADDITEM - id_item -> ' .
				$forminput->getfield('id_item') . ' <br>');
			$Std::Config::debugging_digikol->ShowOnDebug(' ADDITEM - prestador -> ' .
				$forminput->getfield('prestador') . ' <br>');
			$Std::Config::debugging_digikol->ShowOnDebug(' ADDITEM - Sucursal -> ' .
				$id_sucursal_input . ' <br>');
			$cotizacion->graboItemCotizacion(
											$id_sucursal_input,
											$parada_input,
											'',
											$forminput->getfield('id_item'),
											$forminput->getfield('prestador'),
											$forminput->getfield('cant'),
											$forminput->getfield('precio_unitario'),
											$forminput->getfield('cant') * $forminput->getfield('precio_unitario'),
											$forminput->getfield('id_cliente'),
											# $forminput->getfield('descuento_visible'),
											# $forminput->getfield('descuento_invisible'),
											0,
											0,
											'M',	# Origen Manual
											'', #$obj_fecha_entrada,
											'', #$hora_entrada,
											'', #$obj_fecha_salida,
											'', #$hora_salida
											$forminput->getfield('observaciones')
										 );

			$pantalla = "El ítem se ha incorporado exitosamente.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "&parada=" . $parada_input . "\">Click Aquí</a> para volver a la operación";			
		}
	elsif ($action eq "additems_provee")
		{			
			$Std::Config::debugging_digikol->ShowOnDebug("ENTRO EN ADDITEMS_PROVEE <br>");
			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			my $x_registro = -1;
			my $errores = "";
			my $errores_all = "";
			my $mensaje = "";
			my $cargaritems =  $forminput->getfield('cargaritem');
			foreach $x_registro (split(',', $cargaritems)) 
			{
				$Std::Config::debugging_digikol->ShowOnDebug('Valor Registro Checkbox ' .  $x_registro .  " <br>");
				$Std::Config::debugging_digikol->ShowOnDebug('CLIENTE --> ' .  $forminput->getfield('id_cliente') .  " <br>");
				my $obj_articulo = Ope::Articulo->new($conexionbd->conexion(), $forminput->getfield('id_item_' . $x_registro));
				(my $linea, $errores ) = $cotizacion->graboItemCotizacion(
										$id_sucursal_input,
										$parada_input,
										'',
										$forminput->getfield('id_item_' . $x_registro),
										$forminput->getfield('prestador'),
										$forminput->getfield('cantidad_' . $x_registro),
										$forminput->getfield('precio_unitario_' . $x_registro),
										$forminput->getfield('cantidad_' . $x_registro) * $forminput->getfield('precio_unitario_' . $x_registro),
										##$cotizacion->getProperty('id_cliente'),
										$forminput->getfield('id_cliente'),
										0.00, #$forminput->getfield('descuento_visible'),
										0.00,  #$forminput->getfield('descuento_invisible'),
										'M',	# Origen Manual
										'', #$obj_fecha_entrada,
										'', #$hora_entrada,
										'', #$obj_fecha_salida,
										'' #$hora_salida
									 );
				if (!$errores)
				{							 
					$mensaje .= $forminput->getfield('item_description_hide_' . $x_registro) . '(' . $forminput->getfield('id_item_'. $x_registro) . ')' .  "<br>";
				} else {
					$errores_all .= 'Item ' . $forminput->getfield('item_description_hide_' . $x_registro) . ": " . $errores;
				}
			}
			if ($errores_all)
			{
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al agregar items:<br><br>" . $errores_all;
					$pantalla .= "<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $id_operacion_input . "&parada=" . $parada_input. "\">Click Aquí</a> para volver a la operación";
					
			}else{		
					$pantalla = "Los siguientes items se han incorporado exitosamente.<br><br>" .
						$mensaje . "<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . 
						$cotizacion->getProperty('id_operacion') . "&parada=" . $parada_input . 
						"\">Click Aquí</a> para volver a la operación";	
			}			
	}	
	elsif ($action eq "addajuste")
		{			
			#Grabo el Nuevo Extra Costo
			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			
			if ( !$id_sucursal_input ) 
			{
				$id_sucursal_input = $forminput->getfield('id_sucursal_extra');
			}	
			(my $linea, my $errores )=$cotizacion->graboExtraCosto(
											$id_sucursal_input,
											$parada_input,
											'',
											$forminput->getfield('id_item'),
											$forminput->getfield('prestador'),
											$forminput->getfield('cant'),
											$forminput->getfield('precio_unitario'),
											$forminput->getfield('cant') * $forminput->getfield('precio_unitario'),
											$forminput->getfield('id_cliente'),
											# $forminput->getfield('descuento_visible'),
											# $forminput->getfield('descuento_invisible'),
											0.00, # descuento visible
											0.00, # descuento invisible
											'M',	# Origen Manual
											'', #$obj_fecha_entrada,
											'', #$hora_entrada,
											'', #$obj_fecha_salida,
											'',  #$hora_salida
											$forminput->getfield('observaciones')
										 );
			$Std::Config::debugging_digikol->ShowOnDebug('Linea:....' . $linea . '<br>');
            $Std::Config::debugging_digikol->ShowOnDebug('Errores:....' . $errores . '<br>');
                    							 
			if ($errores)
			{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al agregar el extracosto:<br><br>" . $errores;
				 $pantalla .= "<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";
			}else{							 
                # Si el estado de la operacion es OC genero la orden de compra nueva.....
                if ( ($cotizacion->getProperty('id_estado_actual') eq 'OC') || ( $cotizacion->getProperty('id_estado_actual') eq 'SB'))
				{

                    #=== Me tengo que fijar que no haya una OC para ese proveedor. Si hay genero una línea nueva.
                    # Si no hay para ese proveedor genero una OC nueva.
                    $Std::Config::debugging_digikol->ShowOnDebug('Prestador:....' . $forminput->getfield('prestador') . '<br>');
                    $Std::Config::debugging_digikol->ShowOnDebug('Item:....' . $forminput->getfield('id_item') . '<br>');

                    $errores = $cotizacion->GenerarOCporextracosto($id_sucursal_input, 
														$parada_input, 
														$linea, 
														$forminput->getfield('id_item'),	
														$forminput->getfield('prestador'));
				}											
				if ( !$errores)
				{
					$pantalla = "El Extra Costo se ha incorporado exitosamente.<br><br><a href=\"" . $Ope::Config::cgicotizar .
											"?action=view&id=" . $cotizacion->getProperty('id_operacion') . 
											"&parada=" . $parada_input . "\">Click Aquí</a> para volver a la operación";
				} else {
						 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . 
										"\">Se han producido los siguientes errores al agregar el extracosto:<br><br>" . $errores;
				}
                           
                
			    
			}
		}
	elsif ($action eq "addajuste_provee")
		{			
			#Grabo el Nuevo Extra Costo
			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			my $x_registro = -1;
			my $errores = "";
			my $errores_all = "";
			my $mensaje = "";
			my $cargaritems =  $forminput->getfield('cargaritem');
			foreach $x_registro (split(',', $cargaritems)) 
			{
				$Std::Config::debugging_digikol->ShowOnDebug('Valor Registro Checkbox ' .  $x_registro .  " <br>");
				$Std::Config::debugging_digikol->ShowOnDebug('ope_cotizar.cgi --> Sucursal en addajuste_provee --> ' .  $id_sucursal_input .  " <br>");
				$Std::Config::debugging_digikol->ShowOnDebug('ope_cotizar.cgi --> CLIENTE --> ' .  $forminput->getfield('id_cliente') .  " <br>");
				(my $linea, $errores ) = $cotizacion->graboExtraCosto(
											$id_sucursal_input,
											$parada_input,
											'',
											$forminput->getfield('id_item_' . $x_registro),
											$forminput->getfield('prestador'),
											$forminput->getfield('cantidad_' . $x_registro),
											$forminput->getfield('precio_unitario_' . $x_registro),
											$forminput->getfield('cantidad_' . $x_registro) * $forminput->getfield('precio_unitario_' . $x_registro),
											###$cotizacion->getProperty('id_cliente'),
											$forminput->getfield('id_cliente'),
											0.00, ##$forminput->getfield('descuento_visible'),
											0.00, ##$forminput->getfield('descuento_invisible'),
											'M',	# Origen Manual
											'', #$obj_fecha_entrada,
											'', #$hora_entrada,
											'', #$obj_fecha_salida,
											'' #$hora_salida
										 );

				if (!$errores)
				{							 
					# Si el estado de la operacion es OC genero la orden de compra nueva.....
					if ( ($cotizacion->getProperty('id_estado_actual') eq 'OC') || ( $cotizacion->getProperty('id_estado_actual') eq 'SB'))
					{

						#=== Me tengo que fijar que no haya una OC para ese proveedor. Si hay genero una línea nueva.
						# Si no hay para ese proveedor genero una OC nueva.
						$Std::Config::debugging_digikol->ShowOnDebug('ope_cotizar.cgi --> Prestador:....' . $forminput->getfield('prestador') . '<br>');
						$Std::Config::debugging_digikol->ShowOnDebug('ope_cotizar.cgi --> Item:....' . $forminput->getfield('id_item_' . $x_registro) . '<br>');
						$Std::Config::debugging_digikol->ShowOnDebug('ope_cotizar.cgi --> Voy a generar OC x Extracosto<br>');
						$errores = $cotizacion->GenerarOCporextracosto(
												$id_sucursal_input,
												$parada_input, 
												$linea, 
												$forminput->getfield('id_item_'. $x_registro),	
												$forminput->getfield('prestador'));   
						if ( $errores )
						{
							## No se pudo crear la OC
							## Elimino el ExtraCosto
							$Std::Config::debugging_digikol->ShowOnDebug('ope_cotizar.cgi --> No pudo crearse OC: Elimino item ...<br>');
							$cotizacion->eliminoItem($parada_input, $linea);
						}
												
                 	}
					$mensaje .= $forminput->getfield('item_description_hide_' . $x_registro) . '(' . $forminput->getfield('id_item_'. $x_registro) . ')' . "<br>";
				} 
				if ( $errores ){
					$errores_all .= 'Item ' . $forminput->getfield('item_description_hide_' . $x_registro) . ": " . $errores;
				}
			}
			if ($errores_all)
			{
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al agregar extracosto:<br><br>" . $errores_all;
					$pantalla .= "<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $id_operacion_input . "&parada=" . $parada_input. "\">Click Aquí</a> para volver a la operación";
					
			}else{		
					$pantalla = "Los siguientes Extra Costos se han incorporado exitosamente.<br>" . 
								$mensaje . "<br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $id_operacion_input .
								"&parada=" . $parada_input . "\">Click Aquí</a> para volver a la operación";
			}		
		}	
	elsif ($action eq "deleteitem")
		{			
			#Elimino un Item
			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			$cotizacion->eliminoItem($parada_input,$linea_input);
											   											   
			$pantalla = "El ítem se ha eliminado exitosamente.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "&parada=" . $parada_input . "\">Click Aquí</a> para volver a la operación";
		}
	elsif ($action eq "deleteparada")
		{			
			#Elimino la Parada
			my $txt_errores = '';
			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			$Std::Config::debugging_digikol->ShowOnDebug('DeleteParada : ' . $id_operacion_input . '.............<br>');
			$txt_errores = $cotizacion->eliminoPuertoCotizacion($parada_input);
			
			if (!$txt_errores){
											   											   
				$pantalla = "La parada se ha eliminado exitosamente.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";
			} else {	
				$pantalla = "La parada no pudo darse de baja por los siguientes motivos : <br><br>" . 
						$txt_errores . "<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";
			}
		}	
	elsif ($action eq "delete")
		{			
			#Elimino la Parada
			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			$cotizacion->eliminoCotizacion();
											   											   
			$pantalla = "La cotización se ha eliminado exitosamente.<br><br><a href=\"" . $Ope::Config::cgicotizar ."\">Click Aquí</a> para generar una nueva cotización.";
		}
	elsif ($action eq "update")
		{			
			#Actualizo datos de cabecera
			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);

			$Std::Config::debugging_digikol->ShowOnDebug('buque : ' . $forminput->getfield('buque') . '.............<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('iniciio : ' . $forminput->getfield('inicio') . '.............<br>');
			$Std::Config::debugging_digikol->ShowOnDebug('fin : ' . $forminput->getfield('fin') . '.............<br>');
			
			
			
			#Verifico si cambió el buque o los puntos de inicio o fin
			my $recalculo_generales = "N";

			if (
					 ($cotizacion->getProperty('id_buque') != $forminput->getfield('buque')) ||
					 ($cotizacion->getProperty('inicio') ne $forminput->getfield('inicio')) ||
					 ($cotizacion->getProperty('fin') ne $forminput->getfield('fin'))
				 )
				 {$recalculo_generales = "S";}

			$cotizacion->setProperty('id_cliente',		$forminput->getfield('cliente'));
			$cotizacion->setProperty('id_buque',		$forminput->getfield('buque'));
			$cotizacion->setProperty('tipo',			$forminput->getfield('tipo'));
			$cotizacion->setProperty('id_tipo_serv',	$forminput->getfield('id_tipo_serv'));
			$cotizacion->setProperty('inicio',			$forminput->getfield('inicio'));
			$cotizacion->setProperty('fin',				$forminput->getfield('fin'));
			$cotizacion->setProperty('observaciones',	$forminput->getfield('observaciones'));
			$cotizacion->setProperty('pendiente',	$forminput->getfield('pendiente'));
			$Std::Config::debugging_digikol->ShowOnDebug('gen_reclamo : ' . $forminput->getfield('gen_reclamo') . '.............<br>');
			$cotizacion->setProperty('gen_reclamo'	,	$forminput->getfield('gen_reclamo'));
			$cotizacion->setProperty('cofco'		,	$forminput->getfield('cofco'));
			$cotizacion->setProperty('prof_ajustado'	,	$forminput->getfield('prof_ajustado'));
			$cotizacion->setProperty('balance'			,	$forminput->getfield('balance'));
			$cotizacion->setProperty('fecha_ajustado'	,	$forminput->getfield('fecha_ajustado'));
			$cotizacion->setProperty('id_usuario_ope'	,	$forminput->getfield('id_usuario_ope'));

			my $errores="";
			$Std::Config::debugging_digikol->ShowOnDebug('recalculo_generales : ' . $recalculo_generales . '.............<br>');
			$errores.=$cotizacion->actualizoCabeceraCotizacion($recalculo_generales);
											   										
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al actualizar la cotización:<br><br>" . $errores;
				 $pantalla .= "<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";
				}
			else
				{$pantalla = "La cotización se ha actualizado exitosamente.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";}											   											   
		}
	elsif ($action eq "updateparada")
		{			
		
			my $arrival_draft = $forminput->getfield('arrival_draft');
			my $sailing_draft = $forminput->getfield('sailing_draft');
			
			if ( $forminput->getfield('cb_medida') eq 'M')
			{
				$arrival_draft = $arrival_draft * 3.28084;
				$sailing_draft = $sailing_draft * 3.28084;
				
			}
			$arrival_draft = sprintf("%.2f", $arrival_draft );
			$sailing_draft = sprintf("%.2f", $sailing_draft );
			
			#Actualizo Parada
			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			$cotizacion->actualizoPuertoCotizacion(
												$parada_input,
												$forminput->getfield('id_puerto'),
												$forminput->getfield('id_terminal'),
												$forminput->getfield('tipo_carga'),
												$forminput->getfield('tn_carga'),
											   	$forminput->getfield('entrada'),
											   	$forminput->getfield('hora_entrada'),
											   	$forminput->getfield('salida'),
											   	$forminput->getfield('hora_salida'),
											   	$arrival_draft,
											   	$sailing_draft, 
												$forminput->getfield('fondeo')
											   );
											   											   
			$pantalla = "La parada se ha actualizado exitosamente.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";
		}
	elsif ($action eq "updateparadareal")
		{			
			#Actualizo Parada
			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			$cotizacion->actualizoPuertoRealCotizacion(
												$parada_input,
											   	$forminput->getfield('entrada_real'),
											   	$forminput->getfield('hora_entrada_real'),
											   	$forminput->getfield('salida_real'),
											   	$forminput->getfield('hora_salida_real')
											   );
											   											   
			$pantalla = "La parada se ha actualizado exitosamente.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";
		}
	elsif ($action eq "updateitem")
		{			
			#Actualizo Parada
			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			$cotizacion->actualizoItemCotizacion(
											$id_sucursal_input,
											$parada_input,
											$linea_input,
											$forminput->getfield('id_item'),
											$forminput->getfield('prestador'),
											$forminput->getfield('cant'),
											$forminput->getfield('precio_unitario'),
											$forminput->getfield('cant') * $forminput->getfield('precio_unitario'),
											$forminput->getfield('id_cliente'),
											# $forminput->getfield('descuento_visible'),
											# $forminput->getfield('descuento_invisible'),
											0, ###Descuento visible
											0, ###Descuento invisible
											'M',	# Origen Manual
											'', #$obj_fecha_entrada,
											'', #$hora_entrada,
											'', #$obj_fecha_salida,
											'', #$hora_salida
											$forminput->getfield('observaciones'),
											0,
											$forminput->getfield('cant') * $forminput->getfield('precio_unitario')
										 );

			$pantalla = "El ítem se ha actualizado exitosamente.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "&parada=" . $parada_input . "\">Click Aquí</a> para volver a la operación";			
		}
	elsif ($action eq "updateajuste")
		{	
		    $Std::Config::debugging_digikol->ShowOnDebug('Estoy en update ajuste.............<br>');
		    my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
		    
		    # Si vengo por cambio de cliente no valido otra cosa que el cambio de cliente.
		     if ( $cambio_cliente ){
		        $cotizacion->actualizoExtraCosto(
											$id_sucursal_input,
											$parada_input,
											$linea_input,
											'',
											'',
											'',
											'',
											$forminput->getfield('id_cliente'),
											'',
											'',
											$forminput->getfield('observaciones'),
											'solo_cliente');
				 $pantalla = "El Cliente se ha actualizado exitosamente.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "&parada=" . $parada_input . "\">Click Aquí</a> para volver a la operación";			
		    }else{   
        ##		    my $txt_errores = "";		
        ##		    # Tengo que fijarme que las facturas cargadas para la OC de este item tenga un importe 
        ##		    # modificado sea mayor al importe de la factura en el caso de existir
            
		    	my $rec_item	= $cotizacion->GetDatosLinea($action, $parada_input, $linea_input);

    ##		    # En Rec_item tengo el ID de OC
    ##		    
    			if ( ! $rec_item->{'id_linea_oc_tango'}){
    			    
    			    #Actualizo Parada
    			    #my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
    			    $cotizacion->actualizoExtraCosto(
												$rec_item->{'id_sucursal'},
    											$parada_input,
    											$linea_input,
    											$forminput->getfield('prestador'),
    											$forminput->getfield('cant'),
    											$forminput->getfield('precio_unitario'),
    											$forminput->getfield('cant') * $forminput->getfield('precio_unitario'),
    											$forminput->getfield('id_cliente'),
    											# $forminput->getfield('descuento_visible'),
    											# $forminput->getfield('descuento_invisible'),
												0,
												0,
    											$forminput->getfield('observaciones'),
    				 );
                   $pantalla = "El Extra Costo se ha actualizado exitosamente.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "&parada=" . $parada_input . "\">Click Aquí</a> para volver a la operación";			
                }else{   
					### Hay una OC cargada
    		        my $rec_oc  = Tango::OC->new($conexionbd->conexion(),$rec_item->{'id_sucursal'},
										$rec_item->{'id_oc_tango'});
    		        my $importe_facturado = $rec_oc->GetImporteFacturasLineaOC($rec_item->{'id_linea_oc_tango'}) ;
    
                    $Std::Config::debugging_digikol->ShowOnDebug('  update ajuste -> ImporteFacturado ' . $importe_facturado . ' <br>');
                    $Std::Config::debugging_digikol->ShowOnDebug('  update ajuste -> Cantidad Item ' . $forminput->getfield('cant') . ' <br>');
                    $Std::Config::debugging_digikol->ShowOnDebug('  update ajuste -> Precio Unitario' . $forminput->getfield('precio_unitario') . ' <br>');
    
    		        #if ( $importe_facturado > $forminput->getfield('cant') * $forminput->getfield('precio_unitario'))
            		#    {
        		        # No puedo actualizar el item porque ya tengo una factura por mayor valor
                    #    $pantalla = "No se puede ajustar la OC porque ya existen facturas que suman un importe mayor.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "&parada=" . $parada_input . "\">Click Aquí</a> para volver a la operación";
                    #}else{
    			             #Actualizo Parada
    			    		$cotizacion->actualizoExtraCosto(
												$rec_item->{'id_sucursal'},
    											$parada_input,
    											$linea_input,
    											$forminput->getfield('prestador'),
    											$forminput->getfield('cant'),
    											$forminput->getfield('precio_unitario'),
    											$forminput->getfield('cant') * $forminput->getfield('precio_unitario'),
    											$forminput->getfield('id_cliente'),
    											# $forminput->getfield('descuento_visible'),
    											# $forminput->getfield('descuento_invisible'),
												0,
												0,
    											$forminput->getfield('observaciones'),
    										 );
    
                            # Actualizo el precio unitario de la OC
                            $rec_oc->ActualizarLineaOC($rec_item->{'id_linea_oc_tango'}, 
                                                       $forminput->getfield('precio_unitario'),
                                                       $forminput->getfield('cant')) ;
    
    		                $pantalla = "El Extra Costo se ha actualizado exitosamente.<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "&parada=" . $parada_input . "\">Click Aquí</a> para volver a la operación";			
    			    #    }
			    }
		    }	            
					
		}
	elsif ($action eq "add")
		{			
			#Grabo la cotización por Default
			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion());
			$cotizacion->setProperty('id_cliente',$forminput->getfield('cliente'));
			$cotizacion->setProperty('id_buque',$forminput->getfield('buque'));

			$cotizacion->graboCabeceraCotizacion();

			#Grabo los puertos de la Cotización
			my $querypuertos= Std::Query->new($conexionbd->conexion());
			$querypuertos->querymultiple("SELECT * FROM isa_puertos WHERE id_estado = 'OK' ORDER BY descripcion");		
			my $arreglopuertos	= $querypuertos->getfilas();		   
			my $cantpuertos   	= $querypuertos->getcantfilas();
		
		    for (my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
			 {
			 	my $id_puerto			=$arreglopuertos->[$x_puertos]{'id_puerto'};
			 	my $desc_puerto			=$arreglopuertos->[$x_puertos]{'descripcion'};
			 	my $entrada_al_puerto 	= $forminput->getfield('entrada_' . $id_puerto);
			 	my $salida_del_puerto 	= $forminput->getfield('salida_' . $id_puerto);
			 	
				if (($entrada_al_puerto) || ($salida_del_puerto))
					{$cotizacion->graboPuertoCotizacion($id_puerto,$entrada_al_puerto,
														$salida_del_puerto);}
			 }								

			$pantalla = "La cotización se ha generado con éxito.<br><br>Para visualizarla <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a>";
		}
	elsif ($action eq "edit")
		{
			my $camposform;
			my $validaciones="";

			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			
			my $tempform = Std::Template->new();
			$tempform->setruta($Ope::Config::formcotizargenerales);
			$tempform->setheaderhtml(0);


			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'tabla'}			= "";
			
			$Std::Config::debugging_digikol->ShowOnDebug('  Edit -> Cliente : ' .  $cotizacion->getProperty('id_cliente'). ' <br>');

			if (!$txt_errores)
				{
					$forminput->setfield('buque',	      	$cotizacion->getProperty('id_buque'));
					$forminput->setfield('tipo',	      	$cotizacion->getProperty('tipo'));
					$forminput->setfield('id_tipo_serv',   	$cotizacion->getProperty('id_tipo_serv'));
					$forminput->setfield('cliente',	      	$cotizacion->getProperty('id_cliente'));
					$forminput->setfield('inicio',	 	  	$cotizacion->getProperty('inicio'));
					$forminput->setfield('fin',	 	 	  	$cotizacion->getProperty('fin'));
					$forminput->setfield('observaciones', 	$cotizacion->getProperty('observaciones'));
					$forminput->setfield('pendiente', 		$cotizacion->getProperty('pendiente'));
					$forminput->setfield('gen_reclamo', 	$cotizacion->getProperty('gen_reclamo'));
					$forminput->setfield('cofco', 			$cotizacion->getProperty('cofco'));
					$forminput->setfield('prof_ajustado', 	$cotizacion->getProperty('prof_ajustado'));
					$forminput->setfield('balance', 		$cotizacion->getProperty('balance'));
					$forminput->setfield('fecha_ajustado', 	$cotizacion->getProperty('fecha_ajustado'));
					$forminput->setfield('id_usuario_ope', 	$cotizacion->getProperty('id_usuario_ope'));
				}

			#==== Campo ID OPERACION
			$camposform->{'id_operacion'}	= $id_operacion_input;
					
			if  ( $cotizacion->getProperty('id_estado_actual') eq 'BO' )
			{
			
				#==== Campo Buque
				# Permito modificar el cliente en todo momento ( Comentado el 05032012)
				#my $v_combo_buques 		= Std::ComboTabla->new($conexionbd->conexion(),'buque', 'isa_buques' , 'id_buque', 'nombre', $forminput->getfield('buque'),'','');			
				#$camposform->{'buque'}			= $v_combo_buques->gethtml('N');

				#==== Campo Cliente
				# Permito modificar el cliente en todo momento ( Comentado el 05032012)
				#my $v_combo_clientes 	= Std::ComboTabla->new($conexionbd->conexion(),'cliente', $Tango::Config::tablaclientes , $Tango::Config::campo_id_cliente , $Tango::Config::campo_desc_cliente, $forminput->getfield('cliente'),'','');
				#$camposform->{'cliente'}		= $v_combo_clientes->gethtml('N');

				#==== Campo Inicio
				my $v_combo_inicio 		= &armocomboiniciofin('inicio',$forminput->getfield('inicio'));
				$camposform->{'inicio'}	= $v_combo_inicio->gethtml();

				#==== Campo Fin
				my $v_combo_fin		= &armocomboiniciofin('fin',$forminput->getfield('fin'));
				$camposform->{'fin'}	= $v_combo_fin->gethtml();

			}else{
			
				#==== Campo Buque
				# my $obj_buque	= Ope::Buque->new($conexionbd->conexion(),$cotizacion->getProperty('id_buque'));
				# my $campoaux = Std::HTMLObject->new();	
				# $campoaux->setproperty('tipo','hidden');
				# $campoaux->setproperty('name','buque');
				# $campoaux->setproperty('value',$cotizacion->getProperty('id_buque'));
				# my $atributos=undef;
				# $campoaux->setproperty('atributos',$atributos);
				# $camposform->{'buque'}			= $campoaux->gethtml() .  $obj_buque->getProperty('nombre');

				#==== Campo Cliente
				# Permito modificar el cliente en todo momento ( Comentado el 05032012)
				#my $obj_cliente 	= Ope::Cliente->new($conexionbd->conexion(),$cotizacion->getProperty('id_cliente'));
				#my $campoaux = Std::HTMLObject->new();	
				#$campoaux->setproperty('tipo','hidden');
				#$campoaux->setproperty('name','cliente');
				#$campoaux->setproperty('value',$cotizacion->getProperty('id_cliente'));
				#my $atributos=undef;
				#$campoaux->setproperty('atributos',$atributos);
				#$camposform->{'cliente'}			= $campoaux->gethtml() .  $obj_cliente->getProperty('descripcion');

				#==== Campo Inicio
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','hidden');
				$campoaux->setproperty('name','inicio');
				$campoaux->setproperty('value',$cotizacion->getProperty('inicio'));
				my $atributos=undef;
				$campoaux->setproperty('atributos',$atributos);
				$camposform->{'inicio'}			= $campoaux->gethtml() . $cotizacion->getProperty('inicio') ;

				#==== Campo Fin
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','hidden');
				$campoaux->setproperty('name','fin');
				$campoaux->setproperty('value',$cotizacion->getProperty('fin'));
				my $atributos=undef;
				$campoaux->setproperty('atributos',$atributos);
				$camposform->{'fin'}			= $campoaux->gethtml() .  $cotizacion->getProperty('fin');

				}
			
			#==== Campo Buque
			my $v_combo_buques 		= Std::ComboTabla->new($conexionbd->conexion(),'buque', 'isa_buques' , 'id_buque', 'nombre', $forminput->getfield('buque'),'','');			
			$camposform->{'buque'}			= $v_combo_buques->gethtml('N');
						
			#==== Campo Tipo Operacion
			my $v_combo_tipo_operacion 		= ArmoComboTipoOperacion('tipo', $forminput->getfield('tipo'));			
			$camposform->{'tipo'}			= $v_combo_tipo_operacion->gethtml('N');
						
			my $v_combo_tipo_servicio 		= ArmoComboTipoServicio('id_tipo_serv', $forminput->getfield('id_tipo_serv'), $cotizacion->getProperty('id_sucursal'));			
			$camposform->{'id_tipo_serv'}	= $v_combo_tipo_servicio->gethtml('Y');
			
			#==== Campo Cliente
			$Std::Config::debugging_digikol->ShowOnDebug('En edicion Sucursal : ----> ...' . $cotizacion->getProperty('id_sucursal') . '  <br>');
			my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(), $cotizacion->getProperty('id_sucursal'));
			my $tabla		= $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . "." ;
			my $v_combo_clientes;
			
				
			$Std::Config::debugging_digikol->ShowOnDebug(' Cliente  combo : ' .  $forminput->getfield('cliente'). ' <br>');	
			
			if ($cotizacion->getProperty('id_sucursal') eq '7' || $cotizacion->getProperty('id_sucursal') eq '10')
			{
			
				my $clienteaux = Ope::Cliente->new($conexionbd->conexion(),$cotizacion->getProperty('id_sucursal'), $forminput->getfield('cliente') );
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','hidden');
				$campoaux->setproperty('name','cliente');
				$campoaux->setproperty('value',$forminput->getfield('cliente'));
				my $atributos=undef;
				$campoaux->setproperty('atributos',$atributos);
				$camposform->{'cliente'}			= $campoaux->gethtml() .  $clienteaux->getProperty('descripcion');
												
			}else{
			
				$v_combo_clientes 	= Std::ComboTabla->new($conexionbd->conexion(),'cliente', $tabla . $Tango::Config::tablaclientes .
														" WHERE  fecha_inha = '1800-01-01 00:00:00.000' " 
														, $Tango::Config::campo_id_cliente , 
														$Tango::Config::campo_desc_cliente_solo,
														$forminput->getfield('cliente'));
														
				$camposform->{'cliente'} = $v_combo_clientes->gethtml('N');	
			}
					
			#==== Campo Observaciones
			my $observaciones=$forminput->getfield('observaciones');
			$observaciones =~ s/<br>/\n/ig;

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','observaciones');
			
			$campoaux->setproperty('content',$observaciones);
			my $atributos=undef;
			$atributos->{'cols'}='60';
			$atributos->{'rows'}='15';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'observaciones'} 	= $campoaux->gethtml();
			
			#==== Campo Pendiente
			my $pendiente=$forminput->getfield('pendiente');
			$observaciones =~ s/<br>/\n/ig;
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','pendiente');
			$campoaux->setproperty('value',$pendiente);
			my $atributos=undef;
			$atributos->{'size'}='80';
			$atributos->{'maxlength'}='120';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'pendiente'}	= $campoaux->gethtml();
			
			#==== gen_reclamo
			# my $v_combo_reclamo				= &armocomboSN('gen_reclamo',$forminput->getfield('gen_reclamo'));
			# $camposform->{'gen_reclamo'}	= $v_combo_reclamo->gethtml();
			
			#==== cofco
			my $v_combo_cofco			= &armoComboCofco('cofco',$forminput->getfield('cofco'));
			$camposform->{'cofco'}		= $v_combo_cofco->gethtml();

			my $numero = Std::Numero->new($forminput->getfield('balance'));
		    my $content	= $numero->FormatoNumero();
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','balance');
			$campoaux->setproperty('value', $content);
			my $atributos=undef;
			$atributos->{'size'}='13';
			$atributos->{'maxlength'}='13';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal_negpos');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'balance'}	= $campoaux->gethtml();
				
			#==== prof_ajustado
			my $v_combo_ajustado				= &armocomboSN('prof_ajustado',$forminput->getfield('prof_ajustado'));
			$camposform->{'prof_ajustado'}		= $v_combo_ajustado->gethtml();
			
			#==== Detalle de la fecha_ajustado
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_ajustado');
			$campoaux->setproperty('value',$forminput->getfield('fecha_ajustado'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();

			$camposform->{'fecha_ajustado'} 	= $campoaux->gethtml();	
			#==== id_usuario_ope
			my $v_combo_usuario_ope				= &armocombousuarioope('id_usuario_ope',$forminput->getfield('id_usuario_ope'), $cotizacion->getProperty('id_sucursal'));
			$camposform->{'id_usuario_ope'}		= $v_combo_usuario_ope->gethtml();

			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Actualizar Cotización');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgicotizar . "?action=update&id=" . $id_operacion_input;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
					
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "view")
		{
			
			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			$Std::Config::debugging_digikol->ShowOnDebug('Tipo de vista : ----> ...' . $vista_input . '  <br>');
			if (!$vista_input)
				{
					if  (( $cotizacion->getProperty('id_estado_actual') eq 'OC' ) || ( $cotizacion->getProperty('id_estado_actual') eq 'CU' ) || ( $cotizacion->getProperty('id_estado_actual') eq 'SB' )
								 || ( $cotizacion->getProperty('id_estado_actual') eq 'CE' ))
						{$vista_input = "ctacte";}
					else
						{$vista_input= "items";}
				}
			
			my $tempform = Std::Template->new();
			$tempform->setruta($Ope::Config::formcotizarsolapas);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

			$camposform->{'txt_errores'}	= $txt_errores;
					
			$camposform->{'id_operacion'}	= $cotizacion->getProperty('id_operacion');

			if ($cotizacion->getProperty('nro_ext_operacion'))
				{$camposform->{'nro_ext_operacion'}	= $cotizacion->getProperty('nro_ext_operacion');}
			else
				{$camposform->{'nro_ext_operacion'}	= "Sin asignar";}

			my $obj_buque	= Ope::Buque->new($conexionbd->conexion(),$cotizacion->getProperty('id_buque'));
			my $linkref		= "";
			
			if ( $cotizacion->getProperty('id_buque') eq 0 )
			{
				$obj_buque->getDatosBuqueCotizacion($cotizacion->getProperty('id_operacion'));
				$linkref ="javascript:abroventana('" . $Ope::Config::cgicotizar . 
																		"?action=view_buque_popup&tipo=popup&id=" . 
																		$cotizacion->getProperty('id_operacion') .  "');";
			} else {
				if ($cotizacion->getProperty('id_sucursal') eq 7 or $cotizacion->getProperty('id_sucursal') eq 10){
					$linkref ="javascript:abroventana('" . $Ope::Config::cgibuques . 
																		"?action=view_buque_popup&tipo_buque=cruceros&tipo=popup" . "&id_buque=" . $cotizacion->getProperty('id_buque') .  "');";
				}else{
					$linkref ="javascript:abroventana('" . $Ope::Config::cgibuques . 
																		"?action=view_buque_popup&tipo=popup" . "&id_buque=" . $cotizacion->getProperty('id_buque') .  "');";				
				}
			}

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
			
			
			$linktag->setproperty('href', $linkref);
			$linktag->setproperty('content',$tagimghelp->gethtml());
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);

			$camposform->{'buque'}	= $obj_buque->getProperty('nombre') . " - Coeficiente Fiscal: " . $obj_buque->getProperty('coeficiente_fiscal') . " " . $linktag->gethtml();;
			
			my $obj_cliente 	= Ope::Cliente->new($conexionbd->conexion(), $cotizacion->getProperty('id_sucursal'), $cotizacion->getProperty('id_cliente'));
			$camposform->{'cliente'}	= $obj_cliente->getProperty('descripcion');
			
			my $obj_sucursal 	= Ope::Sucursal->new($conexionbd->conexion(), $cotizacion->getProperty('id_sucursal'));
			$camposform->{'id_sucursal'}	= $obj_sucursal->getProperty('nombre_sucursal');

			$camposform->{'tipo'}			= $cotizacion->getProperty('tipo');
			
			my $v_combo_tipo_servicio		= &ArmoComboTipoServicio('id_tipo_serv', $cotizacion->getProperty('id_tipo_serv'));
			$camposform->{'id_tipo_serv'}	= $v_combo_tipo_servicio->getdescripcion($cotizacion->getProperty('id_tipo_serv'));
			
			
			$camposform->{'desc_estado_actual'}	= $cotizacion->getProperty('desc_estado_actual') . " (" . $cotizacion->getProperty('fecha_estado_actual') . ")";
			
			$camposform->{'observaciones'}		= $cotizacion->getProperty('observaciones');
			$camposform->{'pendiente'}			= $cotizacion->getProperty('pendiente');
			$camposform->{'id_usuario_ope'}		= $cotizacion->getProperty('id_usuario_ope');
			$camposform->{'prof_ajustado'}		= $cotizacion->getProperty('prof_ajustado');
			$camposform->{'fecha_ajustado'}		= $cotizacion->getProperty('fecha_ajustado');
			$camposform->{'cofco'}				= &getDescripCofco($cotizacion->getProperty('cofco'));
			
			if  ( $cotizacion->getProperty('id_estado_actual') eq 'SB' or  $cotizacion->getProperty('id_estado_actual') eq 'CE') {
				$camposform->{'tit_fecha_da'}	= "Fecha D/A Sent: ";
				$camposform->{'fecha_da'}		= $cotizacion->getProperty('fecha_da_sent');
				$camposform->{'tit_courier'}	= "Nro. Courier: ";
				$camposform->{'courier'}		= $cotizacion->getProperty('nro_courier');
				
			}else{
				$camposform->{'tit_fecha_da'}	= "";
				$camposform->{'fecha_da'}		= "";
				$camposform->{'tit_courier'}	= "";
				$camposform->{'courier'}		= "";
			}
			
			$camposform->{'tit_usuario_creador'}	= "Created by: " ;
			$camposform->{'usuario_alta'}			= $cotizacion->getUsuarioAltaCotizacion();
			
			###$camposform->{'link_comprobantes_asoc'}	= "";
			$camposform->{'link_comprobantes_asoc'}	= $cotizacion->getLinkComprobantesAsoc();
			
			$camposform->{'puerto'}		= $cotizacion->GetSolapasPuertos($action, $parada_input, $vista_input);
			 ##$Std::Config::debugging_digikol->ShowOnDebug('Parada input ' .  $parada_input . '............. <br>');
			(my $datosparada, my $validacionesparada) 	= $cotizacion->ShowDatosParada($action, $parada_input);
			
			(my $tablaitems, my $validacionesitems) 	= $cotizacion->GetTablaItems($action, $parada_input,$vista_input);

            my $tablaresumen            = $cotizacion->getTablaResumenEco( $action, $parada_input, $vista_input );
			my $tablarecibos	        = $cotizacion->getTablaRecibos($action, $parada_input,$vista_input);
			my $tablaadelantosprovee	= $cotizacion->getTablaAdelantosProvee($action, $parada_input,$vista_input);
			my $tablaliquidaciones	    = $cotizacion->getTablaLiquidaciones($action, $parada_input,$vista_input);
			
			$camposform->{'botonera_operacion'} = $cotizacion->getBotonera('GRANDE');
			$camposform->{'botonera_puerto'} 	= $cotizacion->getBotoneraPuerto($parada_input,'GRANDE',$vista_input);

			$camposform->{'tabla'} = $datosparada . "<br>" . $tablaitems . "<br>" . $tablaresumen . "<br>" . $tablarecibos . "<br>"  . $tablaadelantosprovee . "<br>". $tablaliquidaciones;

            
			#==== Botón
 			if ( $cotizacion->SePuedeEditar() && ($parada_input ne "RESUMEN")  && ($parada_input ne "0") && ($parada_input ne ""))
 				{
				
					## Nuevo
					my $infoparada;
					if ( $parada_input ne "")
					{
						$infoparada = $cotizacion->GetDatosParada($action, $parada_input);
					} 
					## 
					## Acá tengo que modificar ,  el action y luego preguntar arriba por el botón seleccionado.
					$camposform->{'action_form'}	= $Ope::Config::cgicotizar . "?action=altaitem" . 
														"&id=" 				. $cotizacion->getProperty('id_operacion') . 
														"&parada=" 			. $parada_input	;

		 			my $campoaux_boton_item = Std::HTMLObject->new();	
					$campoaux_boton_item->setproperty('tipo','submit');
					$campoaux_boton_item->setproperty('name','boton_item');
					$campoaux_boton_item->setproperty('value','Agregar Item');
					
					##my $v_combo_articulos	= &ArmoComboArticulos($parada_input, $cotizacion->getProperty('id_sucursal'));
					##$camposform->{'agregaritem'}  = $v_combo_articulos->gethtml('N', '', 'value', 'asc') . $campoaux->gethtml();
					
					my $campoaux_boton_provee = Std::HTMLObject->new();	
					$campoaux_boton_provee->setproperty('tipo','submit');
					$campoaux_boton_provee->setproperty('name','boton_provee');
					$campoaux_boton_provee->setproperty('value','Agregar Proveedor');
		
					##my $v_combo_proveedores	= &ArmoComboProveedores($infoparada, $cotizacion->getProperty('id_sucursal'));
					##$camposform->{'agregarprovee'}  = $v_combo_proveedores->gethtml('N', '', 'value', 'asc') . $campoaux->gethtml();
					
					#==== Campo Sucursal-agregaritem-agregarprovee
					(  $camposform->{'id_sucursal_extra'}
					 , $camposform->{'agregaritem'}
					 , $camposform->{'agregarprovee'}
					 , $camposform->{'script_combos'} 
					) = $obj_sucursal->armoComboSucursalesItemsProveeXCliente(
												$obj_sucursal->getProperty('id_sucursal'), 
												"",
												"",
												'id_sucursal_extra', 
												'agregaritem', 
												'agregarprovee', 
												'cotizacion',
												$usuario->getProperty('id_usuario'),
												$infoparada->{'id_puerto'},
												$campoaux_boton_item,
												$campoaux_boton_provee,
												$parada_input,
												$cotizacion->getProperty('id_plancuentas')
												);
 				}
 				
 			elsif ( $cotizacion->SePuedeAjustar() && ($parada_input ne "RESUMEN")  && ($parada_input ne "0") && ($parada_input ne ""))
 				{
					## Nuevo
					my $infoparada;
					if ( $parada_input ne "")
					{
						$infoparada 							= $cotizacion->GetDatosParada($action, $parada_input);
					} 
					## 
					$camposform->{'action_form'}	= $Ope::Config::cgicotizar . 
													"?action=altaajuste&id="   .
													$cotizacion->getProperty('id_operacion') .
													"&parada=" . $parada_input;

		 			my $campoaux_boton_item = Std::HTMLObject->new();	
					$campoaux_boton_item->setproperty('tipo','submit');
					$campoaux_boton_item->setproperty('name','boton_item');
					$campoaux_boton_item->setproperty('value','Agregar Extra Costo');
					
					my $campoaux_boton_provee = Std::HTMLObject->new();	
					$campoaux_boton_provee->setproperty('tipo','submit');
					$campoaux_boton_provee->setproperty('name','boton_provee');
					$campoaux_boton_provee->setproperty('value','Agregar Proveedor');
					
					#==== Campo Sucursal-agregaritem-agregarprovee
					(  $camposform->{'id_sucursal_extra'}
					 , $camposform->{'agregaritem'}
					 , $camposform->{'agregarprovee'}
					 , $camposform->{'script_combos'} 
					) =  $obj_sucursal->armoComboSucursalesItemsProveeXCliente(
												$obj_sucursal->getProperty('id_sucursal'), 
												"",
												"",
												'id_sucursal_extra', 
												'agregaritem', 
												'agregarprovee', 
												'cotizacion',
												$usuario->getProperty('id_usuario'),
												$infoparada->{'id_puerto'},
												$campoaux_boton_item,
												$campoaux_boton_provee,
												$parada_input,
												$cotizacion->getProperty('id_plancuentas')
												);
		
					### Se agrega la posibilidad de ingresar artículos de otras sucursales
					### primeramente agregando una sucursal.
					
					# my $v_combo_articulos	= &ArmoComboArticulos($parada_input, $cotizacion->getProperty('id_sucursal'));
					# $camposform->{'agregaritem'}  = $v_combo_articulos->gethtml('N', '', 'value', 'asc') 
					#                               . $campoaux->gethtml();
					
					
		
					# my $v_combo_proveedores	= &ArmoComboProveedores($infoparada, $cotizacion->getProperty('id_sucursal'));
					# $camposform->{'agregarprovee'}  = $v_combo_proveedores->gethtml('N', '', 'value', 'asc') 
					#                                  . $campoaux->gethtml();
					####$v_combo_proveedores->gethtml('N', '', 'value', 'asc') 
					#          . $campoaux->gethtml();
 		
 				}
			else
					{$camposform->{'agregaritem'}  = "";
					 $camposform->{'agregarprovee'}  = "";
					 $camposform->{'id_sucursal_extra'}  = "";
					 $camposform->{'script_combos'}  = "";
					} 				
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "view_buque_op")
		{
			
			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			my $tempform = Std::Template->new();
			$tempform->setruta($Ope::Config::formbuquegenerico);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

			my $obj_buque	= Ope::Buque->new($conexionbd->conexion(),$cotizacion->getProperty('id_buque'));
			my $linkref		= "";
			
			$obj_buque->getDatosBuqueCotizacion($cotizacion->getProperty('id_operacion'));
			
			$camposform->{'id_buque'}		= $obj_buque->getProperty('id_buque_op');
			$camposform->{'nombre_buque'}	= $obj_buque->getProperty('nombre');
			$camposform->{'dwt'}			= $obj_buque->getProperty('dwt');
			$camposform->{'eslora'}			= $obj_buque->getProperty('eslora');
			$camposform->{'manga'}			= $obj_buque->getProperty('manga');
			$camposform->{'puntal'}			= $obj_buque->getProperty('puntal');
			$camposform->{'coeficiente_fiscal'}			= $obj_buque->getProperty('coeficiente_fiscal');
			$camposform->{'cb_medida_tbn'}	= "";
			$camposform->{'calado'}			= $obj_buque->getProperty('calado');
			$camposform->{'tonel'}			= $obj_buque->getProperty('tonel');
			$camposform->{'tonel_bruto'}	= $obj_buque->getProperty('tonel_bruto');
			$camposform->{'tipo_buque'}		= $obj_buque->getProperty('tipo_buque');
			$camposform->{'txt_errores'}	= "";
			$camposform->{'campos_hidden'}	= "";
			
			$camposform->{'boton'}	= "<input type=\"button\" onclick=\"javascript:window.close()\" name=\"boton\" value=\"Cerrar\" class=\"botonform\">";
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
		elsif ($action eq "view_buque_popup")
		{
			
			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			my $tempform = Std::Template->new();
			$tempform->setruta($Ope::Config::formbuquepopupTBN);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

			my $obj_buque	= Ope::Buque->new($conexionbd->conexion(),$cotizacion->getProperty('id_buque'));
			my $linkref		= "";
			
			$obj_buque->getDatosBuqueCotizacion($cotizacion->getProperty('id_operacion'));

			my $tipo_buque = $obj_buque->getProperty('tipo_buque');
			my $bandera = $obj_buque->getProperty('bandera');
			my $size = $obj_buque->getProperty('size');
			my $query = Std::Query->new($conexionbd->conexion());

			#### Seteo el nombre del tipo de buque
			my $query_stmt  = "";
			$query_stmt   = "  SELECT descripcion"; 
			$query_stmt   .= " FROM  isa_tipo_buques ";
			$query_stmt   .= " WHERE  id_tipo_buque = '" . $tipo_buque . "' " ;
			my $tipo_rec = $query->queryrecord($query_stmt);
			my $tipo_nom = $tipo_rec->{'descripcion'};


			#### Seteo el nombre del Size
			my $query_stmt  = "";
			$query_stmt   = "  SELECT descripcion"; 
			$query_stmt   .= " FROM  isa_param_buques ";
			$query_stmt   .= " WHERE  id_size = '" . $size . " '" ;
			my $size_rec = $query->queryrecord($query_stmt);
			my $size_nom = $size_rec->{'descripcion'};

			$Std::Config::debugging_digikol->ShowOnDebug('Query combo proveedores' . $size . ' <br>');
			
			$camposform->{'id_buque'}		= $obj_buque->getProperty('id_buque_op');
			$camposform->{'nombre_buque'}	= $obj_buque->getProperty('nombre');
			$camposform->{'dwt'}			= $obj_buque->getProperty('dwt');
			$camposform->{'eslora'}			= $obj_buque->getProperty('eslora');
			$camposform->{'manga'}			= $obj_buque->getProperty('manga');
			$camposform->{'puntal'}			= $obj_buque->getProperty('puntal');
			$camposform->{'coeficiente_fiscal'}			= $obj_buque->getProperty('coeficiente_fiscal');
			$camposform->{'cb_medida_tbn'}	= "";
			$camposform->{'calado'}			= $obj_buque->getProperty('calado');
			$camposform->{'tonel'}			= $obj_buque->getProperty('tonel');
			$camposform->{'tonel_bruto'}	= $obj_buque->getProperty('tonel_bruto');
			$camposform->{'tipo_buque'}		= $tipo_nom;
			$camposform->{'size'}			= $size_nom;
			$camposform->{'dwt'}			= $obj_buque->getProperty('dwt');
			$camposform->{'txt_errores'}	= "";
			$camposform->{'campos_hidden'}	= "";

			#==== Setea la tabla de certificados
			my $arreglocertificados ;
			my $cantcertificados = 0;

			my $certificado_aux = Ope::Certificado->new($conexionbd->conexion(),$cotizacion->getProperty('id_buque'));
						
			my $query = Std::Query->new($conexionbd->conexion());
			my $query_stmt  = "";
			$query_stmt   = "  SELECT distinct 'R' as tiene"; 
			$query_stmt   .= " FROM isa_buques_certificados";
			$query_stmt   .= " WHERE  id_buque = '" .  $cotizacion->getProperty('id_buque') . "' ";
			my $cert_rec = $query->queryrecord($query_stmt);
			my $cert = $cert_rec->{'tiene'};

			if ($cert eq 'R'){

				($camposform->{'tabla_certificados'}) = $certificado_aux->getTablaCertificados($arreglocertificados, $cantcertificados, $cotizacion->getProperty('id_buque'));
			}else{
				($camposform->{'tabla_certificados'}) = 'NO HAY CERTIFICADOS CARGADOS';
			}		
			
			$camposform->{'boton'}	= "<input type=\"button\" onclick=\"javascript:window.close()\" name=\"boton\" value=\"Cerrar\" class=\"botonform\">";
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}			
	else
		{$pantalla = "Acción Inválida";}
		
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	
	if ($tipo_input eq "popup")
			{$mensaje->settemplate($Std::Config::templatehelppopup);}

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Quotations');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}
sub armoTablaItemsProvee()
{
    my $conexion   		= shift;
	my $proveeaux 		= shift;
	my $rec_parada 		= shift;
	my $operacionaux	= shift;
	

	#=== Cargo el Array de Puertos
	my $query= Std::Query->new($conexion);
	my $stmt = "";
	
 	if ( ($operacionaux->getProperty('id_sucursal') eq 7 or $operacionaux->getProperty('id_sucursal') eq 10 ) and $operacionaux->getProperty('id_plancuentas') ) 
	{
		$stmt = "select pci.nombre_item item_description "
	          . "     , ip.precio_unitario "
 	          . "     , ip.bonificacion_isa "
			  . "     , ip.id_item "
			  . "     , ii.cant_x_default "
	          . "    from   isa_prestaciones ip "
	          . "        , isa_items ii, 
							nav_planCuentasItems pci  "
	          . "    where ii.id_item = ip.id_item "
			  . "    and   ii.id_sucursal = ip.id_sucursal " 
			  . "    and   ii.id_estado = 'OK' " 
			  . " 	 and   ii.id_item = pci.id_item "
			  . " 	 and   ii.id_sucursal = pci.id_sucursal "
			  . "    and   pci.id_planCuentas = " . $operacionaux->getProperty('id_plancuentas')
	          . "    and   ip.id_proveedor = " . $proveeaux->getProperty('codigo')
			  . "    and   ip.id_sucursal  = " . $proveeaux->getProperty('id_sucursal')
	          . "    and   ip.id_puerto    = '" . $rec_parada->{'id_puerto'} . "'"
			  . " ORDER BY pci.id_depto, pci.order_list, nombre_item ";
	} else {
	
		$stmt = "select ii.descripcion item_description "
	          . "     , ip.precio_unitario "
 	          . "     , ip.bonificacion_isa "
			  . "     , ip.id_item "
			  . "     , ii.cant_x_default "
	          . "    from   isa_prestaciones ip "
	          . "        , isa_items ii "
	          . "    where ii.id_item = ip.id_item "
			  . "    and   ii.id_sucursal = ip.id_sucursal " 
			  . "    and   ii.id_estado = 'OK' " 
	          . "    and   ip.id_proveedor = " . $proveeaux->getProperty('codigo')
			  . "    and   ip.id_sucursal  = " . $proveeaux->getProperty('id_sucursal')
	          . "    and   ip.id_puerto    = '" . $rec_parada->{'id_puerto'} . "'"
			  . " ORDER BY ii.orden_impresion, ii.descripcion ";
	}		

$Std::Config::debugging_digikol->ShowOnDebug('armoTablaItemsProvee' . $stmt . ' <br>');	
	$query->querymultiple($stmt);		
	my $arreglo		= $query->getfilas();		   
	my $cant_rec   	= $query->getcantfilas();

    my $listado_html	="";
    my $validaciones	="";
	
	if ( $cant_rec > 0)
	{
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"0\">\n";

		#==== Header de la Columna Articulo
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_item');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Articulo');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Precio
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_precio_unitario');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Precio');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Cantidad
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cantidad');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Cantidad');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna total
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_total');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Total');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Selección
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cargaitem');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Seleccionar');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}	

    for (my $x_rec=0; $x_rec<$cant_rec; $x_rec++)
	 {
	 	
		my $content;
		my $campoaux = Std::HTMLObject->new();	
		my $campoaux_desc = Std::HTMLObject->new();	

		my $item_description	= $arreglo->[$x_rec]{'item_description'};
	 	my $precio_unitario 	= $arreglo->[$x_rec]{'precio_unitario'};
		my $cant_x_default      = $arreglo->[$x_rec]{'cant_x_default'};
		$content=$item_description ;
								  

				
		if ($content)
		{
		
		 	
			$listado_html .= "<tr>\n";
					  
												 

									
			#==== Campo id de item
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_item_' . $x_rec);
			$campoaux->setproperty('value',$arreglo->[$x_rec]{'id_item'});
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);

			$validaciones.= $campoaux->getvalidacionsubmit();
											  
											   
																		
														 
					  
													  

			#==== Campo id de item desc hide
  
									   
									
			$campoaux_desc->setproperty('tipo','hidden');
			$campoaux_desc->setproperty('name','item_description_hide_' . $x_rec);
			$campoaux_desc->setproperty('value',$content);
																									  
			my $atributos=undef;
			$campoaux_desc->setproperty('atributos',$atributos);
								 

									
  
  
										 
										
															 
													 
									 
					  
							
								 
																																																			  
												 
									  
			$validaciones.= $campoaux_desc->getvalidacionsubmit();
			
			#==== Detalle de la Columna Item Desc
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','item_description_' . $x_rec);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$content . $campoaux->gethtml() . $campoaux_desc->gethtml()  );
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna Precio
			
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','precio_unitario_' . $x_rec);
			##$campoaux->setproperty('value',$precio_unitario);
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$atributos->{'onchange'} ='document.itemcotizacion.total_bruto_' . $x_rec . '.value=document.itemcotizacion.precio_unitario_' . $x_rec . '.value * document.itemcotizacion.cantidad_' . $x_rec . '.value; ';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
				
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','dato_precio_unitario_' . $x_rec);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$campoaux->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Campo Unidades
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','cantidad_' . $x_rec);
			##$campoaux->setproperty('value',$cant_x_default);
			$campoaux->setproperty('value',1);
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$atributos->{'onchange'} ='document.itemcotizacion.total_bruto_' . $x_rec . '.value=document.itemcotizacion.precio_unitario_' . $x_rec . '.value * document.itemcotizacion.cantidad_' . $x_rec . '.value; ';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','N');

			$validaciones.= $campoaux->getvalidacionsubmit();
									
													   
															  
													
					  
											
								 

								
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','datos_cantidad_' . $x_rec);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$campoaux->gethtml());
			my $atributos=undef;
							
								 
								  
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Campo Precio Total Bruto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','total_bruto_' . $x_rec);
			##$campoaux->setproperty('value',$cant_x_default*$precio_unitario);
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$atributos->{'disabled'}='true';
			$campoaux->setproperty('atributos',$atributos);

									
									
														  
															  
													
					  
											
								 
  
									
											 
											   
										  
																 
		 
							
									   
									
											
													 
									   
									 

			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','datos_total_bruto_' . $x_rec);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$campoaux->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','checkbox');
			$tag->setproperty('name','cargaritem');
			$tag->setproperty('value',$x_rec);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				
			my $atributos=undef;
			$atributos->{'maxlength'}='10';
			$atributos->{'checked'} = 0;
			$tag->setproperty('atributos',$atributos);
			$listado_html .= "<td align=\"center\">\n" ; 
			$listado_html.=$tag->gethtml();
			$listado_html .= "</td>\n" ; 

			
		   $listado_html .= "</tr>\n";   
	}  ### fin if content
	
  }  ### fin for articulos provee

    if ( $cant_rec == 0 )
    {
		$listado_html .= "No hay items para este prestador en este puerto ";
	} else {	
		$listado_html .= "<tr>\n";
		$listado_html .= "</table>\n";
	}	
   
   return $listado_html, $validaciones;	
}
sub ArmoComboProveedores()
{
	my $infoparada	= shift;
	my $id_sucursal	= shift;
	
	my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal);

	my $tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";
	my $queryst="";
	$queryst.=" SELECT isa_prestaciones.id_proveedor, ";
	$queryst.=" " . $Tango::Config::campo_id_proveedor . " as codigo_proveedor, ";
	$queryst.=" " . $Tango::Config::campo_desc_proveedor . " as nombre_proveedor ";
	$queryst.=" FROM isa_prestaciones, ";
	$queryst.="	" . $tabla . $Tango::Config::tablaproveedores . " ";
	$queryst.=" WHERE id_puerto 	= '" . $infoparada->{'id_puerto'} . "' ";
	$queryst.="   AND isa_prestaciones.id_proveedor = " . $Tango::Config::campo_id_proveedor;
	$queryst.="   AND isa_prestaciones.id_sucursal  = " . $id_sucursal;
	$queryst.=" ORDER BY " . $Tango::Config::campo_desc_proveedor;
	
	##$Std::Config::debugging_digikol->ShowOnDebug('Query combo proveedores' . $queryst . ' ............. <br>');

	my $queryarticulos	= Std::Query->new($conexionbd->conexion());
	$queryarticulos->querymultiple($queryst);		
	my $arregloarticulos	= $queryarticulos->getfilas();		   
	my $cantarticulos   	= $queryarticulos->getcantfilas();

	my $combotipo= Std::ComboOpciones->new('id_proveedor'); 

    for (my $x_articulos=0; $x_articulos<$cantarticulos; $x_articulos++)
	 {
		$combotipo->addopcion($arregloarticulos->[$x_articulos]{'id_proveedor'}
		                     ,$arregloarticulos->[$x_articulos]{'nombre_proveedor'} );
	 }
	 
	return $combotipo;
}

sub PreparoTablaPuertos () {
	my $conexiondb	= shift; 
	my $action		= shift;

	#=== Cargo el Array de Puertos
	my $querypuertos= Std::Query->new($conexiondb->conexion());
	$querypuertos->querymultiple("SELECT * FROM isa_puertos WHERE id_estado = 'OK' ORDER BY descripcion");		
	my $arreglopuertos	= $querypuertos->getfilas();		   
	my $cantpuertos   	= $querypuertos->getcantfilas();

    my $listado_html	="";
    my $validaciones	="";
    $listado_html .= "<table border=0 cellpadding=2 cellspacing=0>\n";

	#==== Header de la Columna Puerto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_puerto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Puerto');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Entrada
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_entrada');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Entrada');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Salida
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_salida');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Salida');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

    for (my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
	 {
	 	
	 	my $id_puerto			=$arreglopuertos->[$x_puertos]{'id_puerto'};
	 	my $desc_puerto			=$arreglopuertos->[$x_puertos]{'descripcion'};
	 	my $entrada_al_puerto 	= $forminput->getfield('entrada_' . $id_puerto);
	 	my $salida_del_puerto 	= $forminput->getfield('salida_' . $id_puerto);
	 		 	
        $listado_html .= "<tr>\n";

		#==== Detalle de la Columna Puerto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','puerto_' . $x_puertos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$desc_puerto);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Entrada
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','entrada_' . $id_puerto);
		$campoaux->setproperty('value',$entrada_al_puerto);
		my $atributos=undef;
		$atributos->{'size'}='12';
		$atributos->{'maxlength'}='10';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','fecha');
		$campoaux->setproperty('helper','calendario');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','datos_entrada_' . $x_puertos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$campoaux->gethtml());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Salida
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','salida_' . $id_puerto);
		$campoaux->setproperty('value',$salida_del_puerto);
		my $atributos=undef;
		$atributos->{'size'}='12';
		$atributos->{'maxlength'}='10';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','fecha');
		$campoaux->setproperty('helper','calendario');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','datos_salida_' . $x_puertos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$campoaux->gethtml());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";   
	 }

   $listado_html .= "<tr>\n";
   
   $listado_html .= "</table>\n";
   
   return $listado_html, $validaciones;
}

sub CargoCamposHiddenCotizacion(){

	my $forminput = shift;
	my $modificacion = shift;
	
	my $listado_html = "";

	my $sucursal;
	my $tipo_serv;
	my $cliente;
	my $tipo_carga;
	my $tipo_ope;
	my $tn_carga;
	my $inicio;
	my $pais;
	my $puerto;
	my $terminal;
	my $cb_medida;
	my $entrada;
	my $hora_entrada;
	my $salida;
	my $hora_salida;
	my $arrival_draft;
	my $sailing_draft;
	my $fondeo;
	my $observaciones;
	my $fin;

	if ($modificacion){

		$sucursal = $forminput->getfield('h_id_sucursal');
		$tipo_serv = $forminput->getfield('h_id_tipo_serv');
		$cliente = $forminput->getfield('h_cliente');
		$tipo_carga = $forminput->getfield('h_tipo_carga');
		$tipo_ope = $forminput->getfield('h_tipo');
		$tn_carga = $forminput->getfield('h_tn_carga');
		$inicio = $forminput->getfield('h_inicio');
		$pais = $forminput->getfield('h_id_pais');
		$puerto = $forminput->getfield('h_id_puerto');
		$terminal = $forminput->getfield('h_id_terminal');
		$cb_medida = $forminput->getfield('h_cb_medida');
		$entrada = $forminput->getfield('h_entrada');
		$hora_entrada = $forminput->getfield('h_hora_entrada');
		$salida = $forminput->getfield('h_salida');
		$hora_salida = $forminput->getfield('h_hora_salida');
		$arrival_draft = $forminput->getfield('h_arrival_draft');
		$sailing_draft = $forminput->getfield('h_sailing_draft');
		$fondeo = $forminput->getfield('h_fondeo');
		$observaciones = $forminput->getfield('h_observaciones');
		$fin = $forminput->getfield('h_fin');
	}else{

		$sucursal = $forminput->getfield('id_sucursal');
		$tipo_serv = $forminput->getfield('id_tipo_serv');
		$cliente = $forminput->getfield('cliente');
		$tipo_carga = $forminput->getfield('tipo_carga');
		$tipo_ope = $forminput->getfield('tipo');
		$tn_carga = $forminput->getfield('tn_carga');
		$inicio = $forminput->getfield('inicio');
		$pais = $forminput->getfield('id_pais');
		$puerto = $forminput->getfield('id_puerto');
		$terminal = $forminput->getfield('id_terminal');
		$cb_medida = $forminput->getfield('cb_medida');
		$entrada = $forminput->getfield('entrada');
		$hora_entrada = $forminput->getfield('hora_entrada');
		$salida = $forminput->getfield('salida');
		$hora_salida = $forminput->getfield('hora_salida');
		$arrival_draft = $forminput->getfield('arrival_draft');
		$sailing_draft = $forminput->getfield('sailing_draft');
		$fondeo = $forminput->getfield('fondeo');
		$observaciones = $forminput->getfield('observaciones');
		$fin = $forminput->getfield('fin');
	}
	
	
	#==== Campo id_sucursal Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_id_sucursal');
	$tag->setproperty('value',$sucursal);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " " ;

	#==== Campo cliente Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_cliente');
	$tag->setproperty('value',$cliente);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo tipo Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_tipo');
	$tag->setproperty('value',$tipo_ope);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";
	
	#==== Campo tipo servicio Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_id_tipo_serv');
	$tag->setproperty('value',$tipo_serv);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo inicio Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_inicio');
	$tag->setproperty('value',$inicio);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo id_pais Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_id_pais');
	$tag->setproperty('value',$pais);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo id_puerto Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_id_puerto');
	$tag->setproperty('value',$puerto);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo id_terminal Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_id_terminal');
	$tag->setproperty('value',$terminal);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo tipo_carga Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_tipo_carga');
	$tag->setproperty('value',$tipo_carga);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo tn_carga Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_tn_carga');
	$tag->setproperty('value',$tn_carga);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo entrada Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_entrada');
	$tag->setproperty('value',$entrada);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo hora_entrada Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_hora_entrada');
	$tag->setproperty('value',$hora_entrada);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo salida Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_salida');
	$tag->setproperty('value',$salida);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo hora_salida Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_hora_salida');
	$tag->setproperty('value',$hora_salida);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";
	
	#==== Campo cb_medida Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_cb_medida');
	$tag->setproperty('value',$cb_medida);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo arrival_draft Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_arrival_draft');
	$tag->setproperty('value',$arrival_draft);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo sailing_draft Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_sailing_draft');
	$tag->setproperty('value',$sailing_draft);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo fin Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_fin');
	$tag->setproperty('value',$fin);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";
	
	
	#==== Campo fondeo Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_fondeo');
	$tag->setproperty('value',$fondeo);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";
	
	#==== Campo observaciones Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_observaciones');
	$tag->setproperty('value',$observaciones);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml();

	return $listado_html;
}

sub armoHiddensTBN(){

	my $forminput = shift;
	
	my $listado_html = "";
	
	
	#==== Campo nombre_buque Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_buque');
	$tag->setproperty('value','TBN');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " " ;
	
	
	#==== Campo nombre_buque Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_nombre_buque');
	$tag->setproperty('value',$forminput->getfield('nombre_buque'));
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " " ;

	#==== Campo dwt Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_dwt');
	$tag->setproperty('value',$forminput->getfield('dwt'));
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo eslora Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_eslora');
	$tag->setproperty('value',$forminput->getfield('eslora'));
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo manga Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_manga');
	$tag->setproperty('value',$forminput->getfield('manga'));
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo puntal Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_puntal');
	$tag->setproperty('value',$forminput->getfield('puntal'));
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";
	
	#==== Campo cb_medida Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_cb_medida_tbn');
	$tag->setproperty('value',$forminput->getfield('cb_medida_tbn'));
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo calado Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_calado');
	$tag->setproperty('value',$forminput->getfield('calado'));
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo tonel Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_tonel');
	$tag->setproperty('value',$forminput->getfield('tonel'));
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo tonel_bruto Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_tonel_bruto');
	$tag->setproperty('value',$forminput->getfield('tonel_bruto'));
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	#==== Campo tipo_buque Oculto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_tipo_buque');
	$tag->setproperty('value',$forminput->getfield('tipo_buque'));
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.= $tag->gethtml() . " ";

	return $listado_html;
}

sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;

	my $obj_buque	= Ope::Buque->new($conexionbd->conexion());

	my $query = Std::Query->new($conexionbd->conexion());
	my $query_stmt  = "";
	$query_stmt   = "  SELECT id_clase as clase"; 
	$query_stmt   .= " FROM  isa_tipo_buques ";
	$query_stmt   .= " WHERE  id_tipo_buque = '" .  $forminput->getfield('tipo_buque') . "' ";
	my $clase_rec = $query->queryrecord($query_stmt);
	my $clase = $clase_rec->{'clase'};

	my $txt_errores     ="";
		
	if ($nextaction eq "alta")
		{
		 $nextaction = 'alta';
		 return $action, $txt_errores;
		}
	elsif ($nextaction eq "generate")
		{
			 if (!($forminput->getfield('cliente')))
			 	{
				 $txt_errores .= "Debe Seleccionar el Cliente.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if (!($forminput->getfield('buque')) && !($forminput->getfield('h_buque')))
			 	{
				  if ( !($forminput->getfield('cb_tbn')))
				  { 
					$txt_errores .= "Debe Seleccionar el Buque o optar por un TBN.<br>\n";
					$nextaction = 'alta';
				  }		
			 	}

			 if (!($forminput->getfield('id_puerto')))
			 	{
				 $txt_errores .= "Debe Seleccionar un Puerto.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if ($forminput->getfield('id_puerto') eq  $Ope::Config::puertos->{'SAN_NICOLAS'})
			 	{
			 		if (!($forminput->getfield('id_terminal')))
			 		{
						$txt_errores .= "Debe Seleccionar una Terminal.<br>\n";
						$nextaction = 'alta';
			 		}
			 	}
			 if ($forminput->getfield('id_puerto') eq  $Ope::Config::puertos->{'NUEVA_PALMIRA'})
			 	{
			 		if (!($forminput->getfield('id_terminal')))
			 		{
						$txt_errores .= "Debe Seleccionar una Terminal.<br>\n";
						$nextaction = 'alta';
			 		}
			 	}													   
			if (!($forminput->getfield('entrada')))
			 	{
				 $txt_errores .= "Debe Indicar la Fecha de Entrada al Puerto.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if (!($forminput->getfield('hora_entrada')))
			 	{
				 $txt_errores .= "Debe Indicar la Hora de Entrada al Puerto.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if (!($forminput->getfield('salida')))
			 	{
				 $txt_errores .= "Debe Indicar la Fecha de Salida del Puerto.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if (!($forminput->getfield('hora_salida')))
			 	{
				 $txt_errores .= "Debe Indicar la Hora de Salida del Puerto.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if (!($forminput->getfield('arrival_draft')))
			 	{
				 $txt_errores .= "Debe Indicar el Arrival Draft.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if (!($forminput->getfield('sailing_draft')))
			 	{
				 $txt_errores .= "Debe Indicar el Sailing Draft.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if ($nextaction ne 'alta') #Si no hubo errores
			 	{
				 my $fecha_entrada = Std::Fecha->new($forminput->getfield('entrada'));
				 if (!($fecha_entrada->esValida()))
				 	{
					 $txt_errores .= "La fecha de entrada a es inválida.<br>\n";
					 $nextaction = 'alta';
				 	}

				 my $fecha_salida = Std::Fecha->new($forminput->getfield('salida'));
				 if (!($fecha_salida->esValida()))
				 	{
					 $txt_errores .= "La fecha de entrada a es inválida.<br>\n";
					 $nextaction = 'alta';
				 	}

			 	 if (($nextaction ne 'alta') && ($fecha_salida->compara($fecha_entrada, '<')))
						{
						 $txt_errores .= "La fecha de salida no puede ser menor a la de entrada.<br>\n";
						 $nextaction = 'alta';								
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
	elsif ($nextaction eq "alta2")
			{
				my $caladotbn = $forminput->getfield('calado');
				if ( $forminput->getfield('cb_medida_tbn') eq 'M')
					{$caladotbn = $forminput->getfield('calado') * 3.28084;}
				$obj_buque->setProperty('eslora',    	    	 $forminput->getfield('eslora'));
				$obj_buque->setProperty('manga', 		    	 $forminput->getfield('manga'));
				$obj_buque->setProperty('puntal',   			 $forminput->getfield('puntal'));
				$obj_buque->setProperty('calado',       		  $caladotbn);
				$obj_buque->setProperty('tonel',     			 $forminput->getfield('tonel'));
				$obj_buque->setProperty('tonel_bruto',           $forminput->getfield('tonel_bruto'));
				$obj_buque->setProperty('dwt',          	 	 $forminput->getfield('dwt'));
				$obj_buque->setProperty('tipo_buque',         	 $forminput->getfield('tipo_buque'));
				my $traigoSize="";

			 	$traigoSize.=$obj_buque->buscoSize();

			 	if ( $clase ne ""  && !($traigoSize)  )
				{
					$txt_errores .= "Revisar los datos ingresados, ya que no coinciden con la parametrizacion estandar de los buques.<br>\n";
					$nextaction =  'cargar_tbn';
					$modificacion = 1;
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
				
			 if ($forminput->getfield('id_puerto') eq  $Ope::Config::puertos->{'SAN_NICOLAS'})
			 	{
			 		if (!($forminput->getfield('id_terminal')))
			 		{
						$txt_errores .= "Debe Seleccionar una Terminal.<br>\n";
						$nextaction = 'altaparada';
			 		}
			 	}
			 if ($forminput->getfield('id_puerto') eq  $Ope::Config::puertos->{'NUEVA_PALMIRA'})
			 	{
			 		if (!($forminput->getfield('id_terminal')))
			 		{
						$txt_errores .= "Debe Seleccionar una Terminal.<br>\n";
						$nextaction = 'altaparada';
			 		}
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
	elsif ($nextaction eq "add")
		{
			 if (!($forminput->getfield('cliente')))
			 	{
				 $txt_errores .= "Debe Seleccionar el Cliente.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if (!($forminput->getfield('buque')))
			 	{
				 $txt_errores .= "Debe Seleccionar el Buque.<br>\n";
				 $nextaction = 'alta';
			 	}

			my $hay_puertos = 0;
			
			#=== Cargo el Array de Puertos
			my $querypuertos= Std::Query->new($conexiondb);
			$querypuertos->querymultiple("SELECT * FROM isa_puertos WHERE id_estado = 'OK' ORDER BY descripcion");		
			my $arreglopuertos	= $querypuertos->getfilas();		   
			my $cantpuertos   	= $querypuertos->getcantfilas();
		
		    for (my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
			 {
			 	my $id_puerto			=$arreglopuertos->[$x_puertos]{'id_puerto'};
			 	my $desc_puerto			=$arreglopuertos->[$x_puertos]{'descripcion'};
			 	my $entrada_al_puerto 	= $forminput->getfield('entrada_' . $id_puerto);
			 	my $salida_del_puerto 	= $forminput->getfield('salida_' . $id_puerto);
			 	
				if (($entrada_al_puerto) || ($salida_del_puerto))
					{
					 ### Cargo algo para el Puerto
					 $hay_puertos = 1;

					 if (!($entrada_al_puerto))
					 	{
						 $txt_errores .= 'Debe ingresar la fecha de entrada en ' . $desc_puerto . "<br>\n";
						 $nextaction = 'alta';
					 	}

					 if (!($salida_del_puerto))
					 	{
						 $txt_errores .= 'Debe ingresar la fecha de salida de ' . $desc_puerto . "<br>\n";
						 $nextaction = 'alta';
					 	}

					 if ($nextaction ne 'alta') #Si no hubo errores
					 	{
						 my $fecha_entrada = Std::Fecha->new($entrada_al_puerto);
						 if (!($fecha_entrada->esValida()))
						 	{
							 $txt_errores .= 'La fecha de entrada a ' . $desc_puerto . " es inválida.<br>\n";
							 $nextaction = 'alta';
						 	}
					 		
						 my $fecha_salida= Std::Fecha->new($salida_del_puerto);
						 if (!($fecha_salida->esValida()))
						 	{
							 $txt_errores .= 'La fecha de salida de ' . $desc_puerto . " es inválida.<br>\n";
							 $nextaction = 'alta';
						 	}					 		

					 	 if (($nextaction ne 'alta') && ($fecha_salida->compara($fecha_entrada, '<')))
							{
							 $txt_errores .= 'La fecha de salida no puede ser menor a la de entrada para ' . $desc_puerto . ".<br>\n";
							 $nextaction = 'alta';								
							}						
					 	 }					
					}
			 }			

	 	 if (!($hay_puertos))
			{
			 $txt_errores .= "Debe seleccionar al menos un puerto.<br>\n";
			 $nextaction = 'alta';								
			}													
		}
	# elsif ($nextaction eq "updateajuste")
	#	{
	#		    $Std::Config::debugging_digikol->ShowOnDebug('Estoy en Valido Input -> Update Ajuste ............. <br>');
#
#               if ( !$cambio_cliente){
#				    my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
#	
#				    my $rec_item	= $cotizacion->GetDatosLinea($action, $parada_input, $linea_input);
#				
 #  			        $Std::Config::debugging_digikol->ShowOnDebug(' Valido Input -> Update Ajuste Linea de OC '. $rec_item->{'id_linea_oc_tango'} . ' <br>');
#				    if ($rec_item->{'id_linea_oc_tango'})
#					    {
#						    my $obj_oc			= Tango::OC->new($conexionbd->conexion(),$rec_item->{'id_sucursal'},
#													$rec_item->{'id_oc_tango'} );
#						    my $cant_recibida	= $obj_oc->GetCantRecibidaLineaOC($rec_item->{'id_linea_oc_tango'});
#			
#            			    $Std::Config::debugging_digikol->ShowOnDebug(' Valido Input -> Update Ajuste Cantidad Recibida '. $cant_recibida . ' <br>');
#			    		    if ($cant_recibida != 0)
#				    		 	{
#					    		 $txt_errores .= "No se puede realizar la modificación. La Orden de Compra asociada al Item ya tiene facturas imputadas.<br>\n";
#						    	 $nextaction = 'editajuste';
#							 
#							     }
#					    }
#			    }		    
#		 } 

   return $nextaction, $txt_errores;
}

sub armocomboiniciofin{
	my $inicio_o_fin	= shift;
	my $rec_selected 	= shift;
	
	if (!$rec_selected)
		{$rec_selected = "R";}
		
	my $comoinicio_fin= Std::ComboOpciones->new($inicio_o_fin,$rec_selected);
	
	$comoinicio_fin->addopcion('R','Recalada');
	#$comoinicio_fin->addopcion('Z','Zona Común');
	#$comoinicio_fin->addopcion('P','Puerto');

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

sub armoComboCofco{
	my $campo			= shift;
	my $campo_selected 	= shift;
	
	if (!$campo_selected)
		{$campo_selected = "N";}
		
	my $comoinicio_fin= Std::ComboOpciones->new($campo,$campo_selected);
	
	$comoinicio_fin->addopcion('N','No');
	$comoinicio_fin->addopcion('O','Owner');
	$comoinicio_fin->addopcion('C','Charterer');
	

	return $comoinicio_fin;
}


sub armocombousuarioope {
	my $usuarios_ope	= shift;
	my $rec_selected	= shift;
	my $sucursal		= shift;
	
	#===========================================
	# Traigo Usuarios Operativos
	#===========================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.="  su.id_usuario				 	, ";
	$queryst.="  su.nombre			 	";
	$queryst.=" FROM seg_usuarios su, seg_gruposusuarios g ";
	$queryst.=" WHERE su.id_usuario		= g.cod_usuario ";
	if ($sucursal == '7' || $sucursal == '10'){
		$queryst.=" AND  g.cod_grupo		in ('cruope','cruadm') ";
	}else{
		$queryst.=" AND  g.cod_grupo		= 'ope' ";
	}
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
	$combotipocarga->addopcion('F','Fertz');
	
	return $combotipocarga;
}

sub armocomboUMedidaDraft{
	my $tipo_carga	    = shift;
	my $tipo_selected 	= shift;
	
	#if (!$tipo_selected)
	#	{$tipo_selected = "F";}

	if (($action eq 'alta' or $action eq 'altaparada') && !($tipo_selected))
		{$tipo_selected = "F";}
	elsif(!($tipo_selected))
		{$tipo_selected = "M";}		
		
	my $combotipocarga= Std::ComboOpciones->new($tipo_carga,$tipo_selected);
	
	$combotipocarga->addopcion('F','Feet');
	$combotipocarga->addopcion('M','Metres');
	
	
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
sub ArmoComboTipoServicio
{
	my $tipo	    	= shift;
	my $tipo_selected 	= shift;
	my $sucursal		= shift;
		
	my $combotipoperacion= Std::ComboOpciones->new($tipo,$tipo_selected);
	
	$combotipoperacion->addopcion(1,'Full Agent');

	if (( $sucursal == 1 &&$action eq "edit") || $action eq "view" )
	{
		$combotipoperacion->addopcion(2,'Charterer Agent');
		$combotipoperacion->addopcion(3,'Opa');
		$combotipoperacion->addopcion(4,'Holds');
	}
	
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
	my $pais_selected			= shift;
	my $puerto_selected			= shift;
	my $terminal_selected		= shift;
	my $v_form					= shift;				
	my $grupo_usu				= shift;
	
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
		
					if (!$puerto_selected)
		   			 	{
								$txt_combopuertos	.="<option value=\"0\" selected>Port Unkown</option>\n";
								$txt_comboterminal	.="<option value=\"0\" selected>Terminal Unkown</option>\n";
						}
		  			else 
		       			{
							 my $query_stmt  = "";
							$query_stmt   = "  SELECT * "; 
							$query_stmt   .= " FROM  isa_puertos  "; 
							$query_stmt   .= " WHERE id_pais   = '" . $pais_selected . "' "; 
							$query_stmt   .= "   AND id_puerto = '" . $puerto_selected . "' "; 
							$query_stmt   .= "   AND id_estado = 'OK' "; 
							if ( ($grupo_usu eq 'admcom' ) or ($grupo_usu eq 'ope' ) )
								{ $query_stmt   .= "   AND proforma = 1 "; }

							$query_stmt   .= " ORDER BY descripcion ";
		
							$Std::Config::debugging_digikol->ShowOnDebug('Query ISA Puerto selected -> ' . $query_stmt . "<br> ");
							my $query_rec_puerto= $query->queryrecord($query_stmt);
								
							$txt_combopuertos	.="<option value=\"" . $query_rec_puerto->{'id_puerto'} . "\" selected>" . 
														$query_rec_puerto->{'descripcion'} . "</option>\n";
							if (!$terminal_selected)
							{		
								$txt_comboterminal	.="<option value=\"0\">Terminal Unkown</option>\n";
							}
							else {
							
								my $query_stmt  = "";
								$query_stmt   = "SELECT * "; 
								$query_stmt   .= " FROM  isa_terminales  "; 
								$query_stmt   .= " WHERE id_puerto = '" . $puerto_selected . "' "; 
								$query_stmt   .= "  AND id_terminal = '" . $terminal_selected . "' "; 
								$query_stmt   .= " ORDER BY descripcion ";
								$Std::Config::debugging_digikol->ShowOnDebug('Query terminales -> ' . $query_stmt  . "<br> ");	
								my $query_rec_terminal= $query->queryrecord($query_stmt);
								
								$txt_comboterminal	.="<option value=\"" . $query_rec_terminal->{'id_terminal'} . "\" selected>" . 
														$query_rec_terminal->{'descripcion'} . "</option>\n";
							
							
							
							}
						}
   				}
   			else
	   			{	
						$txt_combopais.="<option value=\"$filas_paises->[$indice_pais]{'id_pais'}\">$filas_paises->[$indice_pais]{'nombre'} </option>\n";
				}

					
			 my $query_stmt  = "";
		    $query_stmt   = "  SELECT * "; 
		    $query_stmt   .= " FROM  isa_puertos  "; 
		    $query_stmt   .= " WHERE id_pais = '" . $filas_paises->[$indice_pais]{'id_pais'} . "' "; 
			$query_stmt   .= "   AND id_estado = 'OK' ";
			if ( ($grupo_usu eq 'admcom' ) or ($grupo_usu eq 'ope' ) )
								{ $query_stmt   .= "   AND proforma = 1 "; }

		    $query_stmt   .= " ORDER BY descripcion ";
		
			$Std::Config::debugging_digikol->ShowOnDebug('Query ISA Puertos -> ' . $query_stmt . "<br> ");
		    $query->querymultiple($query_stmt);
		        
		    my $filas_puertos		=$query->getfilas();
		    my $cantfilas_puertos	=$query->getcantfilas();
			
			$txt_java.="group[" . $indice_pais . "][0]=new Option(\"Port Unkown\",\"0\")\n";
			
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

				$txt_java.="groupPuerto[" . $indice_puerto . "][0]=new Option(\"Terminal Unkown\",\"0\")\n";
								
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

	my $sucur_def = shift;
	# my $buque_seleccionado;

	# if ($forminput->getfield('buque')	){
		# $buque_seleccionado = $forminput->getfield('buque');
	# }
	#====================================================================================
	# Traigo Operaciones que estén Nominadas, Con Ordenes de Compra Emitidas o Abiertas.
	#====================================================================================
	my $queryst="";
		$queryst.=" SELECT b.id_buque, b.nombre nombre_buque, case when b.tipo_buque in ('CRU','YA','SA') then b.eslora else b.DWT end as dato , tb.descripcion tipo_buque ";
	$queryst.=" FROM isa_buques b , isa_tipo_buques tb " ;
	$queryst.=" WHERE  b.id_estado = 'OK' " ;
	$queryst.="   AND   b.tipo_buque = tb.id_tipo_buque " ;
	if ( $sucur_def == '7'){
		$queryst.="AND b.tipo_buque = 'CRU'";
	}	
	$queryst.=" ORDER BY  b.nombre " ;

     ##$Std::Config::debugging_digikol->ShowOnDebug('Combo Operaciones -> ' . $queryst . "<br> ");            
	my $querybuques	= Std::Query->new($conexionbd->conexion());
	$querybuques->querymultiple($queryst);
	my $arreglobuques	= $querybuques->getfilas();
	my $cantbuques   	= $querybuques->getcantfilas();
	
	my $onblur			= "myajax.Link('/cgi-bin/seg/seg_traigodescentidad.cgi?entidad=buques&valor='+this.value, 'nombre')";
	#####my $onfocus			= "javascript:document.getElementById('id_sucursal').value";
	$Std::Config::debugging_digikol->ShowOnDebug('Combo on blur -> ' . $onblur . "<br> "); 
	####$Std::Config::debugging_digikol->ShowOnDebug('Combo on focus -> ' . $onfocus . "<br> "); 
	
	my $combotipo= Std::ComboOpciones->new('buque', '', '', '',	'', '', $onblur);
	####my $combotipo= Std::ComboOpciones->new('buque', $buque_seleccionado, '', '',	'', '', $onblur);

    for (my $x_buque=0; $x_buque<$cantbuques; $x_buque++)
	 {
		$combotipo->addopcion($arreglobuques->[$x_buque]{'id_buque'},$arreglobuques->[$x_buque]{'nombre_buque'}  . " ( " . $arreglobuques->[$x_buque]{'dato'} . " ) " 
																			. " - " . $arreglobuques->[$x_buque]{'tipo_buque'});
	 }

	return $combotipo;
}

sub showTrace {

	my $pantalla = shift;

	my $tempform = Std::Template->new();
	
	$tempform->setruta($Ope::Config::consultatrace);
	$tempform->setheaderhtml(0);
	
	my $camposform;
	my $validaciones="";

	$camposform->{'txt_errores'}	= $txt_errores;

	my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);



	my $trace	= $cotizacion->getTrace($id_operacion_input, $param->getparam('id_item'), $parada_input);
	
	my $obj_articulo = Ope::Articulo->new($conexionbd->conexion(), 
								$id_sucursal_input,  $param->getparam('id_item') );
	
	my $rec_parada	= $cotizacion->GetDatosParada($action, $parada_input);	
	
	my $obj_buque	= Ope::Buque->new($conexionbd->conexion(),$cotizacion->getProperty('id_buque'));
	
	my $buque_cotizacion = $obj_buque->getDatosBuqueCotizacion($id_operacion_input); 
	
	my $terminal = $rec_parada->{'terminal'};
	
	if (!$rec_parada->{'terminal'}){
		$terminal = 'UNKNOWN';
	}
	
	my $trace_txt = $trace->{'trace'}."<br>";
	
	$trace_txt =~ s/\n/<br>/g;

	$camposform->{'ITEM'}			 = $obj_articulo->getProperty('descripcion');
	$camposform->{'PUERTO_TERMINAL'} = $rec_parada->{'desc_puerto'}.'/'.$terminal;
	$camposform->{'BUQUE'}			 = $obj_buque->getProperty('nombre');
	$camposform->{'IMPORTE'}		 = $param->getparam('importe');
	$camposform->{'TRACE'}			 = $trace_txt;
	$camposform->{'FECHA'}			 = $trace->{'fecha_cotizacion'};
	$tempform->setcampos($camposform);
	$pantalla = $tempform->parsear();
	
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

sub getDescripCofco() {
	my $cofco = shift;
	
	my $valor;
	
	if ($cofco eq 'Y'){
		$valor = 'Yes';
	} elsif ($cofco eq 'N') {
		$valor = 'No';
	} elsif ($cofco eq 'O') {
		$valor = 'Owner';
	} elsif ($cofco eq 'C') {
		$valor = 'Charterer';
	} else {
		$valor = '-';
	}
	
	return $valor;
	
}						 
1;