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
use Tango::FacturaProvee;
use Tango::Preliquidacion;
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

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="liquidaroperaciones";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				    = Std::Parametros->new();
my $action				    = $param->getparam("action");
my $id_operacion		    = $param->getparam("id_operacion");
my $tipo_input			    = $param->getparam("tipo_input");
my $id_cliente              = $param->getparam("id_cliente");
my $id_preliquidacion_input = $param->getparam("id_preliquidacion");
my $nro_pedido_input		= $param->getparam("nro_pedido");
my $id_cotizacion           = $param->getparam("id_cotizacion");
my $comment_cliente         = $param->getparam("comment_cliente");
my $p_tipo_item             = $param->getparam("tipo_item");
my $p_parada                = $param->getparam("parada");
my $p_linea                 = $param->getparam("linea");
my $p_id_item               = $param->getparam("id_item");
my $p_id_sucursal_item		= $param->getparam("id_sucursal_item");
my $p_tcomp                 = $param->getparam("tcomp");
my $p_ncomp                 = $param->getparam("ncomp");


if (!($action)){
	    $action = "buscar";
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
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";



    if ($id_operacion eq "") {
        $id_operacion = $forminput->getfield('id_operacion');
    }

    if ($id_cliente eq "") {
        $id_cliente = $forminput->getfield('id_cliente');
    }

    #===== Seteo Titulo del formulario
    my $ope_aux = Ope::Operacion->new($conexionbd->conexion(),$id_operacion);
    my $titulo = "Preliquidaciones" ;
         $Std::Config::debugging_digikol->ShowOnDebug('Ope en PresentoPantalla-> ' . $ope_aux->getProperty('id_operacion') . "<br> ");            
    
    if ( $ope_aux->getProperty('nro_ext_operacion')){
            $titulo   .= " - Operacion: " . $ope_aux->getProperty('nro_ext_operacion');
    }
    
	if ($action eq "buscar")
		{
		    # -- --------------------------------------
            # -- buscar : Acción de Selección de la operación a preliquidar
            # -- --------------------------------------
    
			my $tempform = Std::Template->new();

			$tempform->setruta($Ope::Config::formliquidaroperaciones);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
					
			#==== Tipo de Comprobante
			my $v_combo_operacion		    = &ArmoComboOperaciones($id_operacion);
			$camposform->{'id_operacion'}	= $v_combo_operacion->gethtml('Y', '', 'value', 'asc');

            #==== Campo de Cotización
    		my $numero = Std::Numero->new(0);
    		my $content	= $numero->FormatoNumero('NUMERO');

    		my $campoaux = Std::HTMLObject->new();	
    		$campoaux->setproperty('tipo','text');
    		$campoaux->setproperty('name','id_cotizacion');
    		$campoaux->setproperty('value',$content);
    		my $atributos=undef;
    		$campoaux->setproperty('atributos',$atributos);
    		$camposform->{'id_cotizacion'} 	= $campoaux->gethtml();
			
			#==== Campo Comentario para clientes
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','comment_cliente');
			$campoaux->setproperty('content',$forminput->getfield('comment_cliente'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'comment_cliente'} 	= $campoaux->gethtml();
			#==== Texto de Errores
			$camposform->{'txt_errores'}	= $txt_errores;			

			#==== Boton Submit
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Preliquidar');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Ope::Config::cgiliquidaroperacion . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	=  $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "listar")
		{
            # -- --------------------------------------
            # -- 	listar : Muestro todos los items x cliente de la operación seleccionada.
            # --    Importes sumarizados por item. Muestro importes totales de preliquidaciones anteriores por item
            # -- --------------------------------------
    
            my $listado = "";

            my $id_cotizacion = $forminput->getfield('id_cotizacion');
			my $comment_cliente = $forminput->getfield('comment_cliente');
		    
			$listado=&listoItems($id_cotizacion, $ope_aux);
			my $tempform = Std::Template->new();

			$tempform->setruta($Ope::Config::formliquidaresumenxope);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
					
			#==== Texto de Errores
			$camposform->{'txt_errores'}	= "";		
	
			
			#==== Campo Operacion
			$camposform->{'nro_ext_operacion'}	= $ope_aux->getProperty('nro_ext_operacion');

			#==== Campo Sucursal
			my $v_combo_sucursales		= Std::ComboTabla->new( $conexionbd->conexion(),
												'id_sucursal', "isa_sucursales WHERE habilita = 'S'" , 'id_sucursal' , 'nombre_sucursal',
												$ope_aux->getProperty('id_sucursal'),'','');
			$camposform->{'id_sucursal'}	= $v_combo_sucursales->gethtml('N');
			my $v_combo_DefFacturas		= &armocomboDefFacturas('cb_deffact',  'S');	
			$camposform->{'cb_deffact'} = $v_combo_DefFacturas->gethtml();
												

       		#==== Listado + Hidden Fields
			$camposform->{'LISTADO_GENERICO'} 	= $listado;
			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Siguiente');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'} = $Ope::Config::cgiliquidaroperacion. "?action=checkcomps"
											. "&id_operacion=" . $ope_aux->getProperty('id_operacion')
											. "&id_cotizacion=" . $id_cotizacion
											. "&comment_cliente=" . $comment_cliente;
			
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
        }
	elsif ($action eq "copiar")
		{
            # -- --------------------------------------
            # -- 	copiar : Muestro todos los items de la preliquidación seleccionada
            # -- --------------------------------------
           	my $tempform = Std::Template->new();

			$tempform->setruta($Ope::Config::formliquidarcopiar);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			
			my $obj_pl	= Tango::Preliquidacion->new($conexionbd->conexion(), $id_preliquidacion_input);
			my $ope_aux	= Ope::Operacion->new($conexionbd->conexion(), $obj_pl->getProperty('id_operacion'));
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $obj_pl->getProperty('id_sucursal'));
					
			#==== Texto de Errores
			$camposform->{'txt_errores'}	= "";		
	
			
			#==== Campo Operacion
			$camposform->{'nro_ext_operacion'}	= $ope_aux->getProperty('nro_ext_operacion');

			#==== Campo Sucursal
			# my $v_combo_sucursales		= Std::ComboTabla->new( $conexionbd->conexion(),
												# 'id_sucursal', 
												# "isa_sucursales WHERE habilita = 'S' AND id_sucursal <> " . $obj_pl->getProperty('id_sucursal') , 
												# 'id_sucursal' , 
												# 'nombre_sucursal',
												# $ope_aux->getProperty('id_sucursal'),'','');
			# $camposform->{'id_sucursal'}	= $v_combo_sucursales->gethtml('N');
			($camposform->{'id_sucursal'},$camposform->{'cliente'},$camposform->{'script_combos_cliente'})
															= $sucursal_aux->armoComboSucursalesClientes(
																				'',
																				'',
																				'id_sucursal',
																				'cliente',
																				'liquidarcopia',
																				$usuario->getProperty('id_usuario'),
																				" AND habilita = 'S' AND isuc.id_sucursal <> " . $obj_pl->getProperty('id_sucursal'));

			#==== Campo de Cotización
    		my $numero = Std::Numero->new(0);
    		my $content	= $numero->FormatoNumero('NUMERO');

    		my $campoaux = Std::HTMLObject->new();	
    		$campoaux->setproperty('tipo','text');
    		$campoaux->setproperty('name','id_cotizacion');
    		$campoaux->setproperty('value',$content);
    		my $atributos=undef;
    		$campoaux->setproperty('atributos',$atributos);
    		$camposform->{'id_cotizacion'} 	= $campoaux->gethtml();
			
			#==== Campo Comentario para clientes
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','comment_cliente');
			$campoaux->setproperty('content',$forminput->getfield('comment_cliente'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'comment_cliente'} 	= $campoaux->gethtml();
			
			if ( ($ope_aux->getProperty('id_sucursal') eq 7 or $ope_aux->getProperty('id_sucursal') eq 10 ) and $ope_aux->getProperty('id_plancuentas') )
			{
				#$plancuentaaux = Ope::PlanCuenta->new($conexionbd->conexion());
				#$id_plancuenta	= $plancuentaaux->getPlanCuentasCliente($ope_aux->getProperty('id_cliente'));
				#==== Depto
			
				$camposform->{'titulo_depto_cli'}  	= "Depto Cliente:";
				my $v_combo_deptos					= Std::ComboTabla->new($conexionbd->conexion(),'depto_cli', 
														" nav_PlanCuentasDeptos WHERE id_planCuentas = " . $ope_aux->getProperty('id_plancuentas') , 
															'id_depto', 'nombre_depto', '', '', '', 'CLAVE');
				$camposform->{'depto_cli'}  		=  $v_combo_deptos->gethtml('Y');
			} else {
			
				$camposform->{'titulo_depto_cli'}  	= "";
				$camposform->{'depto_cli'} 			= "";
			}

			
       		#==== Listado + Hidden Fields
			$camposform->{'LISTADO_GENERICO'} 	= $obj_pl->getTablaComprobantesPreliquidacion();;
			
			
			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Siguiente');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'} = $Ope::Config::cgiliquidaroperacion. "?action=liquidar_copia"
											. "&id_preliquidacion=" . $id_preliquidacion_input;
											
			
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
        }	
	elsif ($action eq "liquidar_copia")
		{
			if (!$forminput->getfield('cliente'))
			{
				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Error: No ingresó campos obligatorios. Por favor ingresar Cliente <br><br>" ;
				$pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			}elsif ( ( $ope_aux->getProperty('id_sucursal') eq 7 or $ope_aux->getProperty('id_sucursal') eq 10) 	and $ope_aux->getProperty('id_plancuentas')  and !$forminput->getfield('depto_cli'))
			{
								
				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Error: No ingresó Depto del cliente para esta preliquidación <br><br>" ;
				$pantalla .= "<br><br>Para volver a preliquidar <a href=\"" . $Ope::Config::cgiliquidaroperacion . "?action=buscar\">Click Aquí</a>";
			
			
			}else{
				(my $id_liquidacion, my $txt_errores) = &CopiarLiquidacion;
				if (!$txt_errores)
				{
					$pantalla = &ArmoPantallaAltaAjuste($id_liquidacion);
				} else {
					## Aca voy a borrar la preliquidacion que queda trunca.
					 
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Error!! " . $txt_errores . " <br><br>" ;
					$pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
				}	
			}
        }	
	elsif ($action eq "liquidar")
		{
			if (!$forminput->getfield('id_cliente') or !$forminput->getfield('parada'))
			{
				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Error: No ingresó campos obligatorios. Por favor ingresar Nro. de Cliente y parada<br><br>" ;
				$pantalla .= "<br><br>Para volver a preliquidar <a href=\"" . $Ope::Config::cgiliquidaroperacion . "?action=buscar\">Click Aquí</a>";
			}elsif ( ($ope_aux->getProperty('id_sucursal') eq 7 or $ope_aux->getProperty('id_sucursal') eq 10)	and $ope_aux->getProperty('id_plancuentas')  and !$forminput->getfield('depto_cli'))
			{
								
				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Error: No ingresó Depto del cliente para esta preliquidación <br><br>" ;
				$pantalla .= "<br><br>Para volver a preliquidar <a href=\"" . $Ope::Config::cgiliquidaroperacion . "?action=buscar\">Click Aquí</a>";
			
			
			}else
			{
				my $id_liquidacion = &ProcesarLiquidacion;
				$pantalla = &ArmoPantallaAltaAjuste($id_liquidacion, $txt_errores);
			}
        }
        
    elsif ($action eq "checkcomps")
		{

            # -- --------------------------------------
            # -- checkcomps : Muestro comprobantes a preliquidar
            # -- --------------------------------------
			$Std::Config::debugging_digikol->ShowOnDebug('Checkcomps: id_sucursal -> ' . $forminput->getfield('id_sucursal') . "<br> ");
            $Std::Config::debugging_digikol->ShowOnDebug('Checkcomps: IdCliente -> ' . $id_cliente . "<br> ");            
            $Std::Config::debugging_digikol->ShowOnDebug('Checkcomps: Id_cotizacion -> ' . $id_cotizacion . "<br> ");
            $Std::Config::debugging_digikol->ShowOnDebug('Checkcomps: comment -> ' . $comment_cliente . "<br> ");
			$Std::Config::debugging_digikol->ShowOnDebug('Checkcomps: id_operacion -> ' . $id_operacion . "<br> ");
		    my $listado = "";
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),
									$forminput->getfield('id_sucursal') );
			
		 		 
		    if ( !$id_cotizacion ) {
			        $id_cotizacion = $forminput->getfield('id_cotizacion');
		    }
		 
            $Std::Config::debugging_digikol->ShowOnDebug('Cotizacion en checkcomps antes de listo fact -> ' . $id_cotizacion . "<br> ");            
            
            #$listado=&listoFacturas($forminput->getfield('id_sucursal'), $id_cotizacion, $ope_aux);
			if ( $forminput->getfield('cb_deffact') eq 'S')
			{
				
				$listado=&listoFacturas( $id_cotizacion, $ope_aux);
			
			}
				
			

    		my $tempform = Std::Template->new();
    		$tempform->setruta($Ope::Config::formliquidaropxcliente);
	    	$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			my $cliente_sel = $ope_aux->getProperty('id_cliente');
			if ( $forminput->getfield('id_sucursal') ne $ope_aux->getProperty('id_sucursal'))
			{
				my $clienteaux = Ope::Cliente->new($conexionbd->conexion(),  $ope_aux->getProperty('id_sucursal'),$ope_aux->getProperty('id_cliente'));
				my $clienteaux2 = Ope::Cliente->new($conexionbd->conexion());
				$clienteaux2->getDatosFromCod($clienteaux->getProperty('COD_CLIENT'), $forminput->getfield('id_sucursal'));
				$cliente_sel = $clienteaux2->getProperty('codigo');
			}	
			#==== Campo Cliente
			my $v_combo_clientes 		= Std::ComboTabla->new($conexionbd->conexion(),'id_cliente', 
																$sucursal_aux->getProperty('dblink') . $Tango::Config::tablaclientes .
																" WHERE FECHA_INHA = '1800-01-01 00:00:00.000' ",
																$Tango::Config::campo_id_cliente , 
																###$Tango::Config::campo_desc_cliente_solo, $id_cliente,'','',
																$Tango::Config::campo_desc_cliente_solo, $cliente_sel,'','',
																'' , '' );
			$camposform->{'id_cliente'}	= $v_combo_clientes->gethtml('Y');
			
			#==== Campo Puerto
			my $v_combo_puertos				= &ArmoComboPuertos($ope_aux);
			$camposform->{'parada'}  	=  $v_combo_puertos->gethtml('N', '', 'value', 'asc');

			my $plancuentaaux;
			my $id_plancuenta;
			
			if ( ( $ope_aux->getProperty('id_sucursal') eq 7 or $ope_aux->getProperty('id_sucursal') eq 10 ) and $ope_aux->getProperty('id_plancuentas') )
			{
				#$plancuentaaux = Ope::PlanCuenta->new($conexionbd->conexion());
				#$id_plancuenta	= $plancuentaaux->getPlanCuentasCliente($ope_aux->getProperty('id_cliente'));
				#==== Depto
			
				$camposform->{'titulo_depto_cli'}  	= "Depto Cliente:";
				my $v_combo_deptos					= Std::ComboTabla->new($conexionbd->conexion(),'depto_cli', 
														" nav_PlanCuentasDeptos WHERE id_planCuentas = " . $ope_aux->getProperty('id_plancuentas') , 
															'id_depto', 'nombre_depto', '', '', '', 'CLAVE');
				$camposform->{'depto_cli'}  		=  $v_combo_deptos->gethtml('Y');
			} else {
			
				$camposform->{'titulo_depto_cli'}  	= "";
				$camposform->{'depto_cli'} 			= "";
			}


			#==== Texto de Errores
			$camposform->{'txt_errores'}	= "";			

			#==== Campo Cotizacion Oculto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_cotizacion');
			$campoaux->setproperty('value',$id_cotizacion);
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			
			#==== Campo plan cuenta Oculto
			my $campoaux5 = Std::HTMLObject->new();	
			$campoaux5->setproperty('tipo','hidden');
			$campoaux5->setproperty('name','id_plancuenta');
			$campoaux5->setproperty('value',$ope_aux->getProperty('id_plancuentas'));
			my $atributos=undef;
			$campoaux5->setproperty('atributos',$atributos);
										   
			#==== Campo Cotizacion Oculto
			my $campoaux2 = Std::HTMLObject->new();	
			$campoaux2->setproperty('tipo','hidden');
			$campoaux2->setproperty('name','comment_cliente');
			$campoaux2->setproperty('value',$comment_cliente);
			my $atributos=undef;
			$campoaux2->setproperty('atributos',$atributos);
			
			#==== Campo Sucursal Oculto
			my $campoaux3 = Std::HTMLObject->new();	
			$campoaux3->setproperty('tipo','hidden');
			$campoaux3->setproperty('name','id_sucursal');
			$campoaux3->setproperty('value',$forminput->getfield('id_sucursal'));
			my $atributos=undef;
			$campoaux3->setproperty('atributos',$atributos);
			
			
			#==== Campo cb_deffact Oculto
			my $campoaux4 = Std::HTMLObject->new();	
			$campoaux4->setproperty('tipo','hidden');
			$campoaux4->setproperty('name','cb_deffact');
			$campoaux4->setproperty('value',$forminput->getfield('cb_deffact'));
			my $atributos=undef;
			$campoaux4->setproperty('atributos',$atributos);

       		#==== Listado + Hidden Fields
			$camposform->{'LISTADO_GENERICO'} 	= $listado . ' '  .  $campoaux->gethtml() . 
													$campoaux2->gethtml() . 
													$campoaux3->gethtml() . 
													$campoaux4->gethtml() . 
													$campoaux5->gethtml();

			#==== Boton Submit
			if ( !$listado and $forminput->getfield('cb_deffact') eq 'N')
			{
			
				#==== Campo id_operacion Oculto
				my $campoaux5 = Std::HTMLObject->new();	
				$campoaux5->setproperty('tipo','hidden');
				$campoaux5->setproperty('name','id_operacion');
				$campoaux5->setproperty('value',$id_operacion);
				my $atributos=undef;
				$campoaux5->setproperty('atributos',$atributos);
			
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','submit');
				$campoaux->setproperty('name','boton');
				$campoaux->setproperty('value','PreLiquidar');
				$camposform->{'boton'} 	= $campoaux->gethtml() .  "  " . $campoaux5->gethtml();
				
				$camposform->{'action_form'}	= $Ope::Config::cgiliquidaroperacion . "?action=liquidar";
				$camposform->{'boton_check'} 	= '';
				$camposform->{'boton_uncheck'} 	= '';
				
			} elsif ( $listado ne "No hay comprobantes." ) 
				{ 
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','submit');
				$campoaux->setproperty('name','boton');
				$campoaux->setproperty('value','PreLiquidar Facturas');
				$camposform->{'boton'} 	= $campoaux->gethtml();

                my $nro_comprobantes = $forminput->getfield('cant_comprobantes');
                #==== Boton Check
    			my $campoaux = Std::HTMLObject->new();	
	    		$campoaux->setproperty('tipo','button');
		    	$campoaux->setproperty('name','boton_check');
			    $campoaux->setproperty('value','Check All');
			    
			    $atributos->{'onclick'} ='checkAll(document.liquidarxcliente.preliquidaritem); ';
			    $campoaux->setproperty('atributos',$atributos);
			    $camposform->{'boton_check'} 	= $campoaux->gethtml();
			    
			    #==== Boton Unckeck
    			my $campoaux = Std::HTMLObject->new();	
	    		$campoaux->setproperty('tipo','button');
		    	$campoaux->setproperty('name','boton_uncheck');
			    $campoaux->setproperty('value','UnCheck All');
			    $atributos->{'onclick'} ='uncheckAll(document.liquidarxcliente.preliquidaritem); ';
			    $campoaux->setproperty('atributos',$atributos);
			    $camposform->{'boton_uncheck'} 	= $campoaux->gethtml();

			
				$camposform->{'action_form'}	= $Ope::Config::cgiliquidaroperacion . "?action=liquidar";
				
		    }else{
				$camposform->{'boton'} 	= '';
				$camposform->{'boton_check'} 	= '';
				$camposform->{'boton_uncheck'} 	= '';
			}	
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();

		
    }  
    elsif ($action eq "altaajuste")
		{
		    $pantalla = &ArmoPantallaAltaAjuste($id_preliquidacion_input, $txt_errores);
			
			
    }elsif ($action eq "altaajusteCli")
		{
		    $pantalla = &ArmoPantallaAltaAjusteCli($id_preliquidacion_input, $txt_errores);
	}
	elsif ($action eq "addajusteCli") {
        
			$Std::Config::debugging_digikol->ShowOnDebug('CLIENTE NUEVO -> ' . $forminput->getfield('id_cliente') . "<br> ");            
            my $txt_errores = &ProcesarAddAjusteCli;

            $Std::Config::debugging_digikol->ShowOnDebug('Errores de Ajuste de Cliente-> ' . $txt_errores . "<br> ");            
			$pantalla = &ArmoPantallaAltaAjuste($id_preliquidacion_input, $txt_errores);


    } 
	elsif ($action eq "addajuste") {
        
            (my $insert , my $txt_errores )= &ProcesarAddAjuste;

            $Std::Config::debugging_digikol->ShowOnDebug('Errores de Ajuste -> ' . $txt_errores . "<br> ");            
			$pantalla = &ArmoPantallaAltaAjuste($id_preliquidacion_input, $txt_errores);


    } 
	
	elsif ($action eq "view_items_vouchers") {
     
            my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formimpvouchers);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

            my $obj_pl	= Tango::Preliquidacion->new($conexionbd->conexion(), $id_preliquidacion_input);
            $camposform->{'botonera_pl'}            = "";
            $camposform->{'id_preliquidacion'}      = $obj_pl->getProperty('id_preliquidacion');
            			
			$camposform->{'tabla'}			= &armoTablaItemsparaVoucher($obj_pl);
			$camposform->{'txt_errores'}	= $txt_errores;
			 #==== Boton Check
    		my $campoaux = Std::HTMLObject->new();	
	    	$campoaux->setproperty('tipo','button');
		    $campoaux->setproperty('name','boton_check');
			$campoaux->setproperty('value','Check All');
			my $atributos=undef;    
			$atributos->{'onclick'} ='checkAll(document.impvouchers.impvoucheritem); ';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'boton_check'} 	= $campoaux->gethtml();
			    
			#==== Boton Unckeck
    		my $campoaux = Std::HTMLObject->new();	
	    	$campoaux->setproperty('tipo','button');
		    $campoaux->setproperty('name','boton_uncheck');
			$campoaux->setproperty('value','UnCheck All');
			my $atributos=undef;
			$atributos->{'onclick'} ='uncheckAll(document.impvouchers.impvoucheritem); ';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'boton_uncheck'} 	= $campoaux->gethtml();

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Imprimir Vouchers');
			$camposform->{'boton'} 	= &armoboton("Volver", 'BACK') . ' ' .$campoaux->gethtml();

			$camposform->{'action_form'}	= $Ope::Config::cgiliquidaroperacion . "?action=impvouchers&id_preliquidacion=" . $id_preliquidacion_input;
		    $tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
        
    }elsif ($action eq "impvouchers") {
        
			$Std::Config::debugging_digikol->ShowOnDebug('OPE_LIQUIDAROPERACIONES : Accion Imprimir Voucher : Id Preliquidacion -> ' . $id_preliquidacion_input . "<br> ");            
			
			my $obj_pl	= Tango::Preliquidacion->new($conexionbd->conexion(), $id_preliquidacion_input);	
			my $errores = &ProcesarVouchers($obj_pl);
			
            if ( $errores eq "" ){    
				
				my $archivo= $obj_pl->ImprimoVouchers();			
		        ##$pantalla .= "<br>Vouchers impresos satisfactoriamente <a href=\"" . $Ope::Config::cgiliscomprobantes. "?action=view&tipocomp=PL&nro=" . $id_preliquidacion_input .  "\">Click Aquí</a>";
				$pantalla = "<br><br>Para visualizar los Vouchers haga <a href=\"" . $archivo . "\" target=\"_blank\">Click Aquí</a>";

            }else{
                $pantalla .= "<br> " . $errores . " <a href=\"" . $Ope::Config::cgiliquidaroperacion . "?action=view_items_vouchers&id_preliquidacion=" . $id_preliquidacion_input . "\">Click Aquí</a>";      
            }    
    }
	### Nuevo
	elsif ($action eq "view_pedido") {
     
            my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formimpvouchers);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

            my $obj_pl	= Tango::Preliquidacion->new($conexionbd->conexion(), $id_preliquidacion_input);
			$Std::Config::debugging_digikol->ShowOnDebug('Preliquidacion sucursal: ' . 
								$obj_pl->getProperty('id_sucursal') . "<br> ");  
			my $nro_pedido = $obj_pl->getNroPedido();
			my $obj_ped = Tango::PED->new($conexionbd->conexion(), $obj_pl->getProperty('id_sucursal') , $nro_pedido);
				          
			
            $camposform->{'botonera_pl'}            = "";
            $camposform->{'id_preliquidacion'}      = $obj_pl->getProperty('id_preliquidacion');
            $Std::Config::debugging_digikol->ShowOnDebug(' 3333 PED sucursal: ' . 
								$obj_ped->getProperty('id_sucursal') . "<br> ");  			
			$camposform->{'tabla'}			= &armoTablaItemsPedidoparaVoucher($obj_pl, $obj_ped);
			$camposform->{'txt_errores'}	= $txt_errores;
			 #==== Boton Check
    		my $campoaux = Std::HTMLObject->new();	
	    	$campoaux->setproperty('tipo','button');
		    $campoaux->setproperty('name','boton_check');
			$campoaux->setproperty('value','Check All');
			my $atributos=undef;    
			$atributos->{'onclick'} ='checkAll(document.impvouchers.impvoucheritem); ';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'boton_check'} 	= $campoaux->gethtml();
			    
			#==== Boton Unckeck
    		my $campoaux = Std::HTMLObject->new();	
	    	$campoaux->setproperty('tipo','button');
		    $campoaux->setproperty('name','boton_uncheck');
			$campoaux->setproperty('value','UnCheck All');
			my $atributos=undef;
			$atributos->{'onclick'} ='uncheckAll(document.impvouchers.impvoucheritem); ';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'boton_uncheck'} 	= $campoaux->gethtml();

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Imprimir Vouchers');
			$camposform->{'boton'} 	= &armoboton("Volver", 'BACK') . ' ' .$campoaux->gethtml();

			$camposform->{'action_form'}	= $Ope::Config::cgiliquidaroperacion . "?action=imp_pedidos&id_preliquidacion=" . $id_preliquidacion_input 
													. "&id_operacion=" . $obj_pl->getProperty('id_operacion')
													. "&nro_pedido=" . $obj_ped->getProperty('NRO_PEDIDO');
		    $tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
        
    }elsif ($action eq "imp_pedidos") {
        
			$Std::Config::debugging_digikol->ShowOnDebug('Accion Imprimir Voucher : Id Preliquidacion -> ' . $nro_pedido_input . "<br> ");            
			my $obj_pl = Tango::Preliquidacion->new($conexionbd->conexion(),  $id_preliquidacion_input);	
			my $obj_ped	= Tango::PED->new($conexionbd->conexion(), $obj_pl->getProperty('id_sucursal') ,  $nro_pedido_input);	
			##my $errores = &ProcesarVouchers($obj_pl);
			$obj_ped->getPedidoApi();	
			my $impvoucherxitem =  $forminput->getfield('impvoucheritem');
			my $x_registro = -1;
			my $ind = 0;
			my @v_nro_renglon; 
			foreach $x_registro (split(',', $impvoucherxitem)) {
					$Std::Config::debugging_digikol->ShowOnDebug('Valor Registro Checkbox ' .  $x_registro .  " <br>");
					$v_nro_renglon[$ind]   = $forminput->getfield('hid_n_rengl_' . $x_registro);
					$ind = $ind + 1;
			}
			$Std::Config::debugging_digikol->ShowOnDebug('Cant seleccionada ' . @v_nro_renglon  .  " <br>");
            my $archivo= $obj_ped->ImprimoVouchers(@v_nro_renglon);			
		     ##$pantalla .= "<br>Vouchers impresos satisfactoriamente <a href=\"" . $Ope::Config::cgiliscomprobantes. "?action=view&tipocomp=PL&nro=" . $id_preliquidacion_input .  "\">Click Aquí</a>";
			$pantalla = "<br><br>Para visualizar los Vouchers haga <a href=\"" . $archivo . "\"  target=\"_blank\">Click Aquí</a>";
			$pantalla .= "<br><br>Para visualizar la Operación <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $id_operacion . "\">Click Aquí</a>";

            #}else{
            #    $pantalla .= "<br> " . $errores . " <a href=\"" . $Ope::Config::cgiliquidaroperacion . "?action=view_items_vouchers&id_preliquidacion=" . $id_preliquidacion_input . "\">Click Aquí</a>";      
            #}    
    }
		
	elsif ($action eq "desaplicar")
		{
	
			my $errores="";

			my $obj_preliq	= Tango::Preliquidacion->new($conexionbd->conexion(),$id_preliquidacion_input);
			$Std::Config::debugging_digikol->ShowOnDebug('Item a desaplicar -> ' . $p_id_item . "<br> ");            
			my $errores .= $obj_preliq->DesAplicoItemPreliquidacion($p_tipo_item, $p_parada, $p_linea, $p_id_item, 
																	$p_id_sucursal_item, $p_tcomp, $p_ncomp);			
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la desaplicación del item:<br><br>" . $errores;
				 $pantalla .= "<br><br>Para ir a la pantalla de consulta de la preliquidacion <a href=\"" . $Ope::Config::cgiliscomprobantes . "?action=view&tipocomp=PL&nro=" . $id_preliquidacion_input .  "\">Click Aquí</a>";
				}
			else
				{
				 $pantalla = "El item se ha desaplicado con éxito.";
				 $pantalla .= "<br><br>Para ir a la pantalla de consulta preliquidacion <a href=\"" . $Ope::Config::cgiliscomprobantes. "?action=view&tipocomp=PL&nro=" . $id_preliquidacion_input .  "\">Click Aquí</a>";
				 if ($id_operacion)
				 	{$pantalla .= "<br><br>Para visualizar la Operación <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $id_operacion . "\">Click Aquí</a>";}				 		
				}				
	}elsif ($action eq "eliminar")
		{
	
			my $errores="";

			my $obj_preliq	= Tango::Preliquidacion->new($conexionbd->conexion(),$id_preliquidacion_input);
			$Std::Config::debugging_digikol->ShowOnDebug('Preliquidacion a borrar -> ' . $obj_preliq->getProperty('id_preliquidacion') . "<br> ");            
			my $id_operacion_preli = $obj_preliq->getProperty('id_operacion');											
			my $errores .= $obj_preliq->BorroPreliquidacion();			
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la acción de borrar la preliquidación <br><br>" . $errores;
				 ##$pantalla .= "<br><br>Para ir a la pantalla de consulta de la preliquidacion <a href=\"" . $Ope::Config::cgiaplicar_vtas . "\">Click Aquí</a>";
				}
			else
				{
				 $pantalla = "La Preliquidación se a borrado con éxito.";
				 ##$pantalla .= "<br><br>Para ir a la pantalla de consulta de preliquidaciones <a href=\"" . $Ope::Config::cgiliscomprobantes. "?action=articulos" . "\">Click Aquí</a>";
				if ($id_operacion_preli)
				 	{$pantalla .= "<br><br>Para visualizar la Operación <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $id_operacion_preli . "\">Click Aquí</a>";}				 		
				}				
	}else
		{my $pantalla = "Acción Inválida";}
		
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	if ($tipo_input eq "popup")
		{$mensaje->settemplate($Std::Config::templatehelppopup);}
		
	$mensaje->setusuario($usuario);
	$mensaje->settitulo($titulo);
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}

sub armocomboDefFacturas{
	my $salida     			= shift;
	my $salida_selected 	= shift;
	
	my $combosalida= Std::ComboOpciones->new($salida,$salida_selected);
	
	$combosalida->addopcion('S','Con Facturas');
	$combosalida->addopcion('N','Sin Facturas');
	
	return $combosalida;
}

sub ArmoComboPuertos {
	my $ope_aux	= shift;
	#====================================================================================
	# Traigo Operaciones que estén Nominadas, Con Ordenes de Compra Emitidas o Abiertas.
	#====================================================================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" iop.id_puerto as id_puerto, ";
	$queryst.=" iop.parada    as parada, ";
	$queryst.=" p.descripcion as puerto, ";
	$queryst.=" ioc.* ";
	$queryst.="FROM isa_operaciones_cab ioc, ";
	$queryst.="     isa_operaciones_puertos iop, ";
	$queryst.="     isa_puertos p ";
	$queryst.="WHERE ioc.id_operacion		= iop.id_operacion ";
	$queryst.="AND   iop.id_puerto			= p.id_puerto ";
	$queryst.="AND   ioc.id_operacion		= " . $ope_aux->getProperty('id_operacion');
	$queryst.=" ORDER BY ioc.nro_ext_operacion DESC, iop.parada asc ";


	$Std::Config::debugging_digikol->ShowOnDebug('Sentencia aplicarventas combo puertos :  -> ' . $queryst . "<br> ");

	my $queryoperacion	= Std::Query->new($ope_aux->{'CONEXION'});
	$queryoperacion->querymultiple($queryst);
	my $arreglooperacion	= $queryoperacion->getfilas();
	my $cantoperacion   	= $queryoperacion->getcantfilas();


	my $combotipo= Std::ComboOpciones->new('parada');

    for (my $x_operacion=0; $x_operacion<$cantoperacion; $x_operacion++)

	 {

		$Std::Config::debugging_digikol->ShowOnDebug('arreglooperacion :  -> ' . $arreglooperacion->[$x_operacion]{'id_operacion'} . " - " .
							$arreglooperacion->[$x_operacion]{'nro_ext_operacion'} . " - " . 
							$arreglooperacion->[$x_operacion]{'parada'} . " - " . 
							$arreglooperacion->[$x_operacion]{'puerto'} . "<br> ");		
		$combotipo->addopcion($arreglooperacion->[$x_operacion]{'parada'} 
		                     ,$arreglooperacion->[$x_operacion]{'parada'} . " - " . $arreglooperacion->[$x_operacion]{'puerto'});
	 }

	return $combotipo;
}
sub ArmoPantallaAltaAjuste() {
      my $id_preliquidacion = shift;
      my $txt_errores    = shift;
      
            my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formaltaajuste);
			$tempform->setheaderhtml(0);
		
			my $txt_boton;
			my $camposform;
			my $validaciones = "";
			my $plancuentaaux;
			my $nombre_depto;		
			##my $txt_errores  = "";
			
			
			$Std::Config::debugging_digikol->ShowOnDebug('ID_PRELIQUIDACION EN ArmoPantallaAltaAjuste :  -> ' . $id_preliquidacion . "<br> ");

          	my $obj_pl	= Tango::Preliquidacion->new($conexionbd->conexion(),$id_preliquidacion);
			
			$camposform->{'botonera_pl'} = $obj_pl->getBotoneraPreLiquidacion('GRANDE');


			my $h_id_preliquidacion = Std::HTMLObject->new();	
			$h_id_preliquidacion->setproperty('tipo','hidden');
			$h_id_preliquidacion->setproperty('name','h_id_preliquidacion');
			$h_id_preliquidacion->setproperty('value',$obj_pl->getProperty('id_preliquidacion'));
			my $atributos=undef;
			$h_id_preliquidacion->setproperty('atributos',$atributos);
		
				
			my $h_id_operacion = Std::HTMLObject->new();	
			$h_id_operacion->setproperty('tipo','hidden');
			$h_id_operacion->setproperty('name','h_id_operacion');
			$h_id_operacion->setproperty('value',$obj_pl->getProperty('id_operacion'));
			my $atributos=undef;
			$h_id_operacion->setproperty('atributos',$atributos);
			
			my $h_id_sucursal = Std::HTMLObject->new();	
			$h_id_sucursal->setproperty('tipo','hidden');
			$h_id_sucursal->setproperty('name','h_id_sucursal');
			$h_id_sucursal->setproperty('value',$obj_pl->getProperty('id_sucursal'));
			my $atributos=undef;
			$h_id_sucursal->setproperty('atributos',$atributos);
	
			#==== Boton Check
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','button');
			$campoaux->setproperty('name','boton_check');
			$campoaux->setproperty('value','Check All');
			my $atributos=undef;
			$atributos->{'onclick'} ='checkAll(borraritem); ';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'boton_check'} 	= $campoaux->gethtml();
						
			#==== Boton Unckeck
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','button');
			$campoaux->setproperty('name','boton_uncheck');
			$campoaux->setproperty('value','UnCheck All');
			$atributos=undef;
			$atributos->{'onclick'} ='uncheckAll(borraritem); ';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'boton_uncheck'} 	= $campoaux->gethtml();
		
			#==== Boton Borrar
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','button');
			$campoaux->setproperty('name','boton_borrar');
			$campoaux->setproperty('value','Borrar Items');
			$camposform->{'boton_borrar'} 	= $campoaux->gethtml();
			$camposform->{'action_form'}	= $Ope::Config::cgiliscomprobantes . "?action=borrar_items";	
	
        	$camposform->{'txt_errores'}	= $txt_errores;
			 
			$Std::Config::debugging_digikol->ShowOnDebug('ArmoPantallaAltaAjuste  -- ID_SUCURSAL :  -> ' . $obj_pl->getProperty('id_sucursal') . "<br> ");
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$obj_pl->getProperty('id_sucursal'));
			my $cliente_aux  = Ope::Cliente->new($conexionbd->conexion(),	$obj_pl->getProperty('id_sucursal'), 
																			$obj_pl->getProperty('id_cliente'));
			
			$Std::Config::debugging_digikol->ShowOnDebug('ArmoPantallaAltaAjuste  -- CLIENTE :  -> ' . $cliente_aux->getProperty('descripcion'). "<br> ");
            $camposform->{'nro_ext_operacion'}	        = $obj_pl->getProperty('nro_ext_operacion') . " " . $h_id_operacion->gethtml();
			$camposform->{'id_sucursal'}	  	 		= $sucursal_aux->getProperty('nombre_sucursal') . " " . $h_id_sucursal->gethtml();
			$camposform->{'id_preliquidacion'}	    	= $obj_pl->getProperty('id_preliquidacion') . " " . $h_id_preliquidacion->gethtml();
			$camposform->{'fecha_preliquidacion'}		= $obj_pl->getProperty('fecha_preliquidacion');
			$camposform->{'id_operacion'}	        	= $obj_pl->getProperty('nro_ext_operacion') . " " . $h_id_operacion->gethtml();
			$camposform->{'desc_cliente'}	        	= $cliente_aux->getProperty('descripcion');
			
			
			if ( $obj_pl->getProperty('id_plancuentas'))
			{
				### traigo el depto del cliente
				$plancuentaaux = Ope::PlanCuenta->new($conexionbd->conexion(), $obj_pl->getProperty('id_plancuentas'));
				$camposform->{'tit_depto'}= "Depto cliente:";
				$camposform->{'nombre_depto'} = $plancuentaaux->getNombreDeptoPlanCuentas($obj_pl->getProperty('id_depto_cli'));
			}else{
				$camposform->{'tit_depto'}= "";
				$camposform->{'nombre_depto'} = "";
			}
			## Campo link
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkview');
			$linktag->setproperty('href', $Ope::Config::cgiliquidaroperacion . 
											"?action=altaajusteCli&id_preliquidacion=" . $id_preliquidacion);
			$linktag->setproperty('content', 'Modificar Cliente');
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);
			$camposform->{'link_cliente'} 	= $linktag->gethtml();
			
            $camposform->{'tabla'}	= $obj_pl->getTablaComprobantesPreliquidacion('check');
    
		    if ( !$id_cotizacion ) {
			        $id_cotizacion = $forminput->getfield('id_cotizacion');
		    }
			
			## Campo link
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkview');
			$linktag->setproperty('href', $Ope::Config::cgicotizar. "?action=view&id=" . $obj_pl->getProperty('id_operacion'));
			$linktag->setproperty('content', 'Ir a Operación asociada');
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);
			$camposform->{'link_operacion'} 	= $linktag->gethtml();
			
			#==== Campo Cliente Oculto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_cliente');
			$campoaux->setproperty('value',$obj_pl->getProperty('id_cliente'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'id_cliente'} 	= $campoaux->gethtml();

			#==== Campo Cotizacion Oculto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_cotizacion');
			$campoaux->setproperty('value',$obj_pl->getProperty('cotizacion'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'id_cotizacion'} 	= $campoaux->gethtml();

            # Campo Operacion

			#==== Campo id de operacion
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_operacion');
			$campoaux->setproperty('value',$obj_pl->getProperty('id_operacion'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'id_operacion'} 	= $campoaux->gethtml();
			
			#==== Campo Sucursal
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_sucursal');
			$campoaux->setproperty('value',$obj_pl->getProperty('id_sucursal'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'h_id_sucursal'} 	= $campoaux->gethtml();

            #==== Id Item
			my $v_combo_item		        = &ArmoComboItems($obj_pl->getProperty('id_sucursal'), $obj_pl->getProperty('id_plancuentas'));
			$camposform->{'id_item'}	    = $v_combo_item->gethtml('N','', 'value', 'asc');

			#==== Campo Precio Unitario
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','importe');
			$campoaux->setproperty('value',0.0);
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','N');

			$camposform->{'importe'} 	= $campoaux->gethtml() . " ";

			#==== Texto de Errores
			##$camposform->{'txt_errores'}	= $txt_errores;			

			#==== Boton Submit
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Agregar');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Ope::Config::cgiliquidaroperacion . "?action=addajuste&id_preliquidacion=" . $id_preliquidacion;

            
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			return $tempform->parsear();
    
}
    
sub ArmoPantallaAltaAjusteCli() {
      my $id_preliquidacion = shift;
      my $txt_errores    = shift;
      
            my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formaltaajusteCli);
			$tempform->setheaderhtml(0);
		
			my $txt_boton;
			my $camposform;
			my $validaciones = "";
			##my $txt_errores  = "";
			
			$Std::Config::debugging_digikol->ShowOnDebug('ID_PRELIQUIDACION EN ArmoPantallaAltaAjusteCli :  -> ' . $id_preliquidacion . "<br> ");

          	my $obj_pl	= Tango::Preliquidacion->new($conexionbd->conexion(),$id_preliquidacion);

        	$camposform->{'txt_errores'}	= $txt_errores;
			 
			$Std::Config::debugging_digikol->ShowOnDebug('ArmoPantallaAltaAjuste  -- ID_SUCURSAL :  -> ' . $obj_pl->getProperty('id_sucursal') . "<br> ");
			
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$obj_pl->getProperty('id_sucursal'));
			my $cliente_aux = Ope::Cliente->new($conexionbd->conexion(),
									$obj_pl->getProperty('id_sucursal'), 
									$obj_pl->getProperty('id_cliente'));
			##$Std::Config::debugging_digikol->ShowOnDebug('ArmoPantallaAltaAjuste  -- CLIENTE :  -> ' . $cliente_aux->getProperty('descripcion'). "<br> ");
        	$camposform->{'id_preliquidacion'}	    	= $obj_pl->getProperty('id_preliquidacion');
            $camposform->{'nro_ext_operacion'}	        = $obj_pl->getProperty('nro_ext_operacion');
           	$camposform->{'id_sucursal'}	       		= $sucursal_aux->getProperty('nombre_sucursal');
			my $vcombo_clientes	     					= $cliente_aux->GetComboClientes('', 
																$obj_pl->getProperty('id_cliente'), 
																$obj_pl->getProperty('id_sucursal'));
			$camposform->{'id_cliente'}				= $vcombo_clientes->gethtml('', '', 'value', 'asc');												
			
			           
			#==== Boton Submit
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Modificar');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Ope::Config::cgiliquidaroperacion . "?action=addajusteCli&id_preliquidacion=" . $id_preliquidacion;

            
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			return $tempform->parsear();
    
}
	
sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;
	my $param           = shift;

	my $txt_errores="";
	
	if ($nextaction eq "alta")
		{
		 $action = 'alta';
		 return $action, $txt_errores;
		}
      
   return $nextaction, $txt_errores;
}


sub ArmoComboComprobantes {

    my $operacion   = shift;
    ####my $cliente     = shift;
    
    ##my $obj_fecha = Std::Fecha->new(); #Incializo Objeto fecha con Fecha de Hoy
    
	#===========================================
	# Traigo Comprobantes de Tango
	#===========================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.="  ift.T_COMP, ";
	$queryst.="  ift.N_COMP, ";
	$queryst.="  ift.UNIDADES, ";
	$queryst.="  ift.COD_CLIENT, ";
	$queryst.="  isa_clientes_tango.desc_cliente ";
	$queryst.=" FROM ";
	$queryst.="  isa_recibos_tango ift, ";
	$queryst.="  isa_clientes_tango ";
	$queryst.=" WHERE 1 = 1 " ;
	$queryst.="   AND (    TCOMP_IN_V	=  '" . $Tango::Config::tipo_comp_isa_fact . "' COLLATE Latin1_General_BIN ";
	$queryst.="   	    OR TCOMP_IN_V	=  '" . $Tango::Config::tipo_comp_isa_factc . "' COLLATE Latin1_General_BIN ";
	$queryst.="         OR TCOMP_IN_V	=  '" . $Tango::Config::tipo_comp_isa_nc . "' COLLATE Latin1_General_BIN ";
	$queryst.="         OR TCOMP_IN_V	=  '" . $Tango::Config::tipo_comp_isa_nd . "' COLLATE Latin1_General_BIN ";
	$queryst.="         OR TCOMP_IN_V	=  '" . $Tango::Config::tipo_comp_isa_ndi . "' COLLATE Latin1_General_BIN ";
	$queryst.="       ) ";
	$queryst.="   AND LEYENDA	 	 = '" . $operacion . "' COLLATE Latin1_General_BIN ";
	$queryst.="   AND ift.COD_CLIENT = isa_clientes_tango.COD_CLIENT";
	####$queryst.="   AND isa_clientes_tango." . $Tango::Config::campo_id_cliente	. " = " . $cliente . " ";
	$queryst.="   AND NOT EXISTS (SELECT 1 FROM isa_preliquidaciones_comprobantes ";
	$queryst.="   					WHERE ift.N_COMP = isa_preliquidaciones_comprobantes.nro_comp COLLATE Latin1_General_BIN ";
	$queryst.="   					  AND ift.T_COMP = isa_preliquidaciones_comprobantes.tipo_comp COLLATE Latin1_General_BIN ) ";
	##$queryst.=" ORDER BY isa_recibos_tango.N_COMP ";
	$queryst.=" ORDER BY isa_clientes_tango.desc_cliente ";

    $Std::Config::debugging_digikol->ShowOnDebug('Sentencia sql :  -> ' . $queryst . "<br> ");
	my $querycomp	= Std::Query->new($conexionbd->conexion());
	$querycomp->querymultiple($queryst);
	my $arreglocomp	= $querycomp->getfilas();
	my $cantcomp   	= $querycomp->getcantfilas();

	my $combotipo= Std::ComboOpciones->new('comprobante');
    my $codigo   = ""; 
    my $x_comp   = 0 ;
    for ( $x_comp=0; $x_comp<$cantcomp; $x_comp++)
	 {
		my $numero = Std::Numero->new($arreglocomp->[$x_comp]{'UNIDADES'});
	 	
	 	$codigo = $arreglocomp->[$x_comp]{'T_COMP'} . "___" . $arreglocomp->[$x_comp]{'N_COMP'};  
	 	
		$combotipo->addopcion($codigo,$arreglocomp->[$x_comp]{'desc_cliente'} . " - " . $arreglocomp->[$x_comp]{'T_COMP'} . " - " . $arreglocomp->[$x_comp]{'N_COMP'} . " - " . $numero->FormatoNumero('MONEDA'));
		
	 }

    $Std::Config::debugging_digikol->ShowOnDebug('X_COMP :  -> ' . $x_comp . "<br> ");
    if ($x_comp eq 0) {
        
		$combotipo->addopcion("___","No hay comprobantes disponibles para aplicar");
        
    }
	return $combotipo;
}
sub ObtenerLiquidacion {
    
	my $query	= Std::Query->new($conexionbd->conexion());
   
	my $queryst="";

    # Actualizo el nuevo valor
    $queryst  =" UPDATE seg_parametros ";
    $queryst .=" SET    valor = valor + 1 ";
    $queryst .=" WHERE  parametro = 'NUMERO_LIQUIDACION'" ;

	$query->ejecuta($queryst);

    # Recupero el nuevo valor
    $queryst  =" SELECT valor ";
    $queryst .=" FROM   seg_parametros ";
    $queryst .=" WHERE parametro = 'NUMERO_LIQUIDACION'" ; 

	$query->ejecuta($queryst);

	my $query_rec = $query->queryrecord($queryst);

	my $nro_liquidacion = $query_rec->{'valor'};

    return $nro_liquidacion;
}

sub ProcesarAddAjuste {

    my $validaciones    = "";
    my $id_operacion    = $id_operacion;
    my $id_cliente      = "";
    my $id_item         = "";
    my $importe         = "";
    my $grabo           = 0;
	my $result			= "";
    
   
    my $obj_pl	= Tango::Preliquidacion->new($conexionbd->conexion(), $id_preliquidacion_input);

       $id_operacion =  $forminput->getfield('id_operacion' );
       $id_cliente   =  $forminput->getfield('id_cliente' );
       $id_item      =  $forminput->getfield('id_item' );
       $importe      =  $forminput->getfield('importe' );

        if ( $importe eq 0 or !$importe){
                $validaciones = " <br> El ajuste no puede ser 0. <br>";
                return ( $grabo, $validaciones);
        }

	
    my $queryst="";
           $queryst.=" SELECT ";
           $queryst.=" 'Y' as ajuste ";
           $queryst.=" FROM isa_preliquidaciones_aju ";
           $queryst.=" WHERE	id_operacion  = " . $id_operacion;
           $queryst.=" AND	id_cliente        = " . $id_cliente;
           $queryst.=" AND	id_item           = " . $id_item ;
           $queryst.=" AND	id_preliquidacion = " . $id_preliquidacion_input;
		   $queryst.=" AND	id_sucursal 	  = " . $obj_pl->getProperty('id_sucursal');
          
          my $query	        = Std::Query->new($conexionbd->conexion());
          my $query_rec     = $query->queryrecord($queryst);
          my $existe_ajuste = $query_rec->{'ajuste'};


          if ( $existe_ajuste eq 'Y'){
                $validaciones = " <br> Ya hay un ajuste para ese item y ese cliente <br>";
                
          }else{      
                $obj_pl->GraboPreliquidacionesAjuste($id_operacion, $id_cliente, $id_item, $importe);
                $grabo = 1;
         }
         
         return ( $grabo, $validaciones);
}

sub ProcesarAddAjusteCli{

    my $validaciones    = "";
    my $id_cliente      = "";
  
   
    my $obj_pl	= Tango::Preliquidacion->new($conexionbd->conexion(), $id_preliquidacion_input);

    $id_cliente   =  $forminput->getfield('id_cliente');
	
	$validaciones = $obj_pl->ActualizoPreliquidacionCabecera($id_cliente);
                 
    return $validaciones;
}

sub ProcesarLiquidacion {

    my $cotizacion                  = $forminput->getfield('id_cotizacion');
    my $id_cliente_a_preliquidar    = $forminput->getfield('id_cliente');
	my $parada_preliq				= $forminput->getfield('parada');
	my $comment_cliente				= $forminput->getfield('comment_cliente');
	my $id_sucursal					= $forminput->getfield('id_sucursal');
	my $id_depto_cli				= $forminput->getfield('depto_cli');
	my $id_plancuenta				= $forminput->getfield('id_plancuenta');														  
    $Std::Config::debugging_digikol->ShowOnDebug('Cotizacion->procesarliquidacion -> ' 
													. $cotizacion . "<br> ");
	$Std::Config::debugging_digikol->ShowOnDebug('Sucursal->procesarliquidacion -> ' 
													. $id_sucursal . "<br> ");
    my $cant_cbtes      = $forminput->getfield('cant_comprobantes');
	$Std::Config::debugging_digikol->ShowOnDebug('Cantidad de comprobantes->procesarliquidacion -> ' 
													. $cant_cbtes . "<br> ");
    $Std::Config::debugging_digikol->ShowOnDebug('id_cliente_a_preliquidar -> ' . 
	$id_cliente_a_preliquidar . "<br> ");
    my $id_operacion    = $id_operacion;
	my $listado         = "";
    my $preliquidar     ="";
    my $id_cliente      = "";
    my $obj_factura	    = "";
    my $tipo_cbte       = "";
    my $nro_cbte        = "";
    my $cod_provee      = "";
    my $id_liquidacion  = ""; 
    my $oc              = "";
    my $linea_oc        = "";
    my $importe         = "";
    my $importe_a_aplicar = "";
    my $bonificacion    = "";
    my $parada          = "";
    my $linea           = "";
    my $id_item         = "";
    my $tipo_item       = "";
    my $id_sucursal_item = "";
	my $x_registro = -1;
	    
	my $obj_pl	= Tango::Preliquidacion->new($conexionbd->conexion());
	 
	if ( $forminput->getfield('cb_deffact') eq 'S' )
	{
		# Valido que haya comprobantes seleccionados
		if (! $cant_cbtes) {
			return "No hay comprobantes seleccionados.";
		}
    
  
		$preliquidar =  $forminput->getfield('preliquidaritem');
		foreach $x_registro (split(',', $preliquidar)) 
		{
			$Std::Config::debugging_digikol->ShowOnDebug('Valor Registro Checkbox ' .  $x_registro .  " <br>");

			$id_cliente  =  $forminput->getfield('id_cliente_' . $x_registro);

			# Para la primera linea que esta seleccionada busco el nro de liquidacion
			if (!$id_liquidacion )
			{
				$id_liquidacion = &ObtenerLiquidacion;
				$Std::Config::debugging_digikol->ShowOnDebug('Cotización antes de grabar: ' . 
					$cotizacion .  "<br>");
				$obj_pl->GraboPreliquidacionesCabecera($id_sucursal, $id_liquidacion, 
													$id_operacion, $id_cliente_a_preliquidar, 
													$cotizacion,$parada_preliq, $comment_cliente, $id_plancuenta, $id_depto_cli);
                #$listado .= "Preliquidacion nro. " . $id_liquidacion . " realizada. <br>";
                #$listado .= "<br><br>Para visualizar la Preliquidacion <a href=\"" . $Ope::Config::cgiliscomprobantes . "?action=view&tipocomp=PL&nro=" . $id_liquidacion .  "\">Click Aquí</a>";				 		
           }
        
		$tipo_cbte          = $forminput->getfield('tipo_cbte_' . $x_registro);
		$nro_cbte           = $forminput->getfield('nro_cbte_' . $x_registro);
		$cod_provee         = $forminput->getfield('cod_provee_' . $x_registro);
		$importe            = $forminput->getfield('importe_' . $x_registro);
		$importe_a_aplicar  = $forminput->getfield('imp_a_apl_' . $x_registro);
		$bonificacion       = $forminput->getfield('bonificacion_' . $x_registro);
		$parada             = $forminput->getfield('parada_' . $x_registro);
		$linea              = $forminput->getfield('linea_' . $x_registro);
		$id_item            = $forminput->getfield('id_item_' . $x_registro);
		$tipo_item          = $forminput->getfield('tipo_item_' . $x_registro);
		$id_sucursal_item   = $forminput->getfield('id_sucursal_item_' . $x_registro);
		$Std::Config::debugging_digikol->ShowOnDebug('Tipo Item: ' . $tipo_item .  "<br>");
            
		if ($tipo_item eq 'Proformado') {
					$obj_pl->GraboPreliquidacionesDetalle($tipo_cbte, $nro_cbte, $cod_provee, 
												  $id_item, $importe, $importe_a_aplicar, $bonificacion,
												  $parada, $linea, $tipo_item, $id_sucursal_item);
			} 
			
		} ## termino las facturas.	
     }else {
		if (!$id_liquidacion )
		{
			$id_liquidacion = &ObtenerLiquidacion;
			$Std::Config::debugging_digikol->ShowOnDebug('Cotización antes de grabar: ' . 
					$cotizacion .  "<br>");
			$obj_pl->GraboPreliquidacionesCabecera($id_sucursal, $id_liquidacion, 
												$id_operacion, $id_cliente_a_preliquidar, 
												$cotizacion,$parada_preliq, $comment_cliente ,$id_plancuenta, $id_depto_cli);
        }
	 }
	  
   	
    return $id_liquidacion ;
}

sub CopiarLiquidacion {

    my $cotizacion                  = $forminput->getfield('id_cotizacion');
    my $id_cliente_a_preliquidar    = $forminput->getfield('cliente');
	my $comment_cliente				= $forminput->getfield('comment_cliente');
	my $id_sucursal					= $forminput->getfield('id_sucursal');
	my $id_depto_cli				= $forminput->getfield('depto_cli');
	
    $Std::Config::debugging_digikol->ShowOnDebug('ope_liquidaroperaciones.cgi --> CopiarLiquidacion --> Cotizacion:  ' 	. $cotizacion . "<br> ");
	$Std::Config::debugging_digikol->ShowOnDebug('ope_liquidaroperaciones.cgi --> CopiarLiquidacion --> Sucursal: ' 	. $id_sucursal . "<br> ");
    my $obj_pl						= Tango::Preliquidacion->new($conexionbd->conexion(), $id_preliquidacion_input);
    my $id_operacion    			= $obj_pl->getProperty('id_operacion');
	my $parada_preliq				= $obj_pl->getProperty('parada_preliq');
	my $id_liquidacion  			= ""; 
	my $txt_errores					= "";
    
		 
	$id_liquidacion = &ObtenerLiquidacion;
	my $obj_pl_nuevo 	= Tango::Preliquidacion->new($conexionbd->conexion());
	$obj_pl_nuevo->GraboPreliquidacionesCabecera(	$id_sucursal, 
											$id_liquidacion, 
											$id_operacion, 
											$id_cliente_a_preliquidar, 
											$cotizacion,
											$parada_preliq, 
											$comment_cliente,
											$obj_pl->getProperty('id_plancuentas'),
											$id_depto_cli);
	my ($arregloitemspreliq, my $cantitemspreliq) = $obj_pl->getDatosComprobantesPreliquidacion();

	for (my $x_itemsliq=0; $x_itemsliq<$cantitemspreliq; $x_itemsliq++)
	 { 	
		
		if( $arregloitemspreliq->[$x_itemsliq]{'tipo_item'} eq 'Proformado')
			{
					$obj_pl_nuevo->GraboPreliquidacionesDetalle(
													$arregloitemspreliq->[$x_itemsliq]{'tipo_comp'},
													$arregloitemspreliq->[$x_itemsliq]{'nro_comp'},
													$arregloitemspreliq->[$x_itemsliq]{'cod_provee'},
													$arregloitemspreliq->[$x_itemsliq]{'id_item'},
													##$articuloaux2->getProperty('id_item'),
													$arregloitemspreliq->[$x_itemsliq]{'importe_liq'},
													$arregloitemspreliq->[$x_itemsliq]{'importe_aplicado'},
													$arregloitemspreliq->[$x_itemsliq]{'bonif_liq'},
													$arregloitemspreliq->[$x_itemsliq]{'parada'},
													$arregloitemspreliq->[$x_itemsliq]{'linea'},
													$arregloitemspreliq->[$x_itemsliq]{'tipo_item'},
													$arregloitemspreliq->[$x_itemsliq]{'id_sucursal_item'});
													###$id_sucursal);
			} elsif ($arregloitemspreliq->[$x_itemsliq]{'tipo_item'} eq 'Ajustado')
			{
		
			### tengo que buscar la equivalencia con el item ajustado en cuestión.
			### Articulo Origen
			##my $aux_articulo_ori = Ope::Articulo->new($conexionbd->conexion(), $arregloitemspreliq->[$x_itemsliq]{'id_sucursal_item'}, $arregloitemspreliq->[$x_itemsliq]{'id_item'});
			# $aux_articulo_ori->getCodTango();
			# my $aux_articulo_dest = Ope::Articulo->new($conexionbd->conexion());
			# $aux_articulo_dest->getDatosArticuloFromTango($id_sucursal, $aux_articulo_ori->getProperty('cod_tango'));
			
			
				$obj_pl_nuevo->GraboPreliquidacionesAjuste( $id_operacion, 
													$id_cliente_a_preliquidar,
													$arregloitemspreliq->[$x_itemsliq]{'id_item'},
													$arregloitemspreliq->[$x_itemsliq]{'importe_liq'},
													$arregloitemspreliq->[$x_itemsliq]{'id_sucursal_item'});
												  
			}
		}
	
  
    return $id_liquidacion, $txt_errores;
}

sub ProcesarVouchers {

    my $obj_pl  = shift;
	
    $Std::Config::debugging_digikol->ShowOnDebug('Preliquidacion->procesarVoucher -> ' . $obj_pl->getProperty('$id_preliquidacion') . "<br> ");
    my $cant_items      = $forminput->getfield('hid_cantitemspreliq');
        
    my $ivoucher	     ="";
    my $id_item          = "";
	my $id_sucursal		 = "";
    my $id_puerto        = "";
    my $detalle_item     = "";
    my $monto_voucher    = "";
    my $fecha_partida	 = "";
	my $parada			= "";
	
	my $txt_errores		= "";
    # No sé si esto está bien porque hace referencia a la totalidad de comprobantes...no a los marcados......VER!!!!
    if (! $cant_items) {
        return "No hay items_seleccionados.";
    }
    
    my $x_registro = -1;
    
    my $impvoucherxitem =  $forminput->getfield('impvoucheritem');
    foreach $x_registro (split(',', $impvoucherxitem)) {
        $Std::Config::debugging_digikol->ShowOnDebug('Valor Registro Checkbox ' .  $x_registro .  " <br>");

        $id_item          = $forminput->getfield('hid_id_item_' . $x_registro);
		$id_sucursal	  = $forminput->getfield('hid_id_sucursal_' . $x_registro);
		$monto_voucher    = $forminput->getfield('hid_importe_' . $x_registro);
	##	$existe_voucher   = $forminput->getfield('hid_existe_voucher_' . $x_registro);
		$parada			  = $forminput->getfield('hid_parada_' . $x_registro);
        
		$id_puerto        = $forminput->getfield('id_puerto_' . $x_registro);
        $detalle_item     = $forminput->getfield('desc_voucher_' . $x_registro);
        $fecha_partida	  = $forminput->getfield('fechap_' . $x_registro);
		
		$txt_errores .= &valido_datos($id_puerto, $detalle_item, $fecha_partida);
        
		$Std::Config::debugging_digikol->ShowOnDebug('Item ' .  $id_item .  " <br>");
		$Std::Config::debugging_digikol->ShowOnDebug('id_sucursal ' .  $id_sucursal .  " <br>");
		$Std::Config::debugging_digikol->ShowOnDebug('Parada ' .  $parada .  " <br>");
		$Std::Config::debugging_digikol->ShowOnDebug('Puerto ' .  $id_puerto .  " <br>");
		$Std::Config::debugging_digikol->ShowOnDebug('detalle item ' .  $detalle_item .  " <br>");
		$Std::Config::debugging_digikol->ShowOnDebug('Monto ' .  $monto_voucher .  " <br>");
		$Std::Config::debugging_digikol->ShowOnDebug('Fecha Partida ' .  $fecha_partida .  " <br>");
		if ( !$txt_errores )
			{
				#if ( $existe_voucher )
				#{	
					##$obj_pl->ActualizoPreliquidacionesVoucher($id_item, $parada, $id_puerto, $detalle_item, 
                    ##                          $monto_voucher, $fecha_partida);
				#	$obj_pl->BorroPreliquidacionesVoucher();
                    ##                          $monto_voucher, $fecha_partida);
				#}
				#else{
				$obj_pl->GraboPreliquidacionesVoucher($id_item, $id_sucursal,$parada, $id_puerto, $detalle_item, 
                                              $monto_voucher, $fecha_partida);
				#}
		}		
    } 
	
return $txt_errores;	
}	 

sub valido_datos {

	my $id_puerto 		= shift;
	my $detalle_item 	= shift;
	my $fecha_partida 	= shift;
	
	my $txt_errores = "";
	
	if ( !$id_puerto ) 
		{ $txt_errores .="Debe cargar puerto para el item. <br>" ;}
	if ( !$detalle_item ) 
		{ $txt_errores .="Debe cargar descripción para el item. <br>" ;}
	if ( !$fecha_partida ) 
		{ $txt_errores .="Debe cargar fecha de partida el item. <br>" ;}		
	my $v_fecha_partida = Std::Fecha->new($fecha_partida);
	if (!($v_fecha_partida->esValida()))
		{ $txt_errores .= "La fecha de partida es inválida.<br>\n";}
	
	return $txt_errores;	
}


## Funcion : listoItems
## Muestra una tabla con todos los items de la preliquidación, total del item, total en fact. de provee, 
## liquidaciones anteriores	
sub listoItems {
    
    my $id_cotizacion  = shift;
    my $operacion       = shift;
    
	my $pantalla = ""; 
	my $fechaaux = Std::Fecha->new();

    # Cargo el objeto operacion
    ##my $operacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion);

    # Traigo todos los items de la operacion
    (my $arregloitems, my $cantitems ) = $operacion->GetAllItemsSum();
    
	
    my $listado_html	="";
    $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width=\"95%\">\n";
    $listado_html .= "<tr>\n";

	#==== Header de la Columna Item
    my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_sucursal');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
    $tag->setproperty('content','Sucursal');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Item
    my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_item');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
    $tag->setproperty('content','Item');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Proformado
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','celda');
    $tag->setproperty('name','Proformado');
    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
    $tag->setproperty('content','Importe');
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $listado_html.=$tag->gethtml();

    #==== Header de Facturado de proveedores
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','celda');
    $tag->setproperty('name','FactProvee');
    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
    $tag->setproperty('content','Facturas Provee.');
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $listado_html.=$tag->gethtml();

	#==== Header de la Columna Liq Anterior
	my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','celda');
   	$tag->setproperty('name','tit_liq_ant');
   	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
   	$tag->setproperty('content','Liq. Ant');
   	my $atributos=undef;
   	$tag->setproperty('atributos',$atributos);
   	$listado_html.=$tag->gethtml();

   	 # #==== Header de la Columna Bonificacion Anterior
   	# my $tag = Std::HTMLObject->new();	
   	# $tag->setproperty('tipo','celda');
   	# $tag->setproperty('name','tit_bonif_ant');
   	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
   	# $tag->setproperty('content','Bonif Ant');
   	# my $atributos=undef;
   	# $tag->setproperty('atributos',$atributos);
   	# $listado_html.=$tag->gethtml();
    # ---------------------------------------------------------
    # Fin encabezado
    # ---------------------------------------------------------

    for (my $x_items=0; $x_items<$cantitems; $x_items++)
	 {
	    
	    $listado_html .= "<tr>\n";
	    # Obtengo las preliquidaciones anteriores si esta operacion tuviese
       	my $queryst="";
    	$queryst.=" SELECT ";
	    $queryst.="  id_preliquidacion  ";
	    $queryst.=" FROM  isa_preliquidaciones_cab ";
    	$queryst.="	WHERE id_operacion = " . $operacion->getProperty('id_operacion');

        my $querypreliq	= Std::Query->new($conexionbd->conexion());
	    $querypreliq->querymultiple($queryst);
	    my $arreglopreliq	= $querypreliq->getfilas();
	    my $cantpreliq   	= $querypreliq->getcantfilas();

        my $imptotliq   = 0;
        my $bontotliq   = 0;
	    for (my $x_preliq=0; $x_preliq<$cantpreliq; $x_preliq++)
	     {
	        
		    my $obj_pl	= Tango::Preliquidacion->new($conexionbd->conexion(), 
									$arreglopreliq->[$x_preliq]{'id_preliquidacion'});
		    $imptotliq += $obj_pl->ImporteporItemPreLiquidacion($arregloitems->[$x_items]{'id_item'}
															  , $arregloitems->[$x_items]{'tipo_item'}
		                                                      , $arregloitems->[$x_items]{'id_sucursal'});
		                                                            
            # if ( $arregloitems->[$x_items]{'tipo_item'} eq 'Proformado'){                                                    
		        # $bontotliq += $obj_pl->BonificacionporItemPreLiquidacion($arregloitems->[$x_items]{'id_item'}
																		# ,$arregloitems->[$x_items]{'id_sucursal'});   
		    # }else{
		        # $Std::Config::debugging_digikol->ShowOnDebug('Importeliq: ' . $imptotliq .  "<br>");
		    # }    
	    }

        # Obtengo las facturas de los provee asociados a este item
       	my $querytxt="";
    	$querytxt.=" SELECT ";
	    $querytxt.="  id_sucursal, id_oc_tango, id_linea_oc_tango  ";
	    $querytxt.=" FROM  isa_operaciones_items ";
    	$querytxt.="	WHERE id_operacion 	= " . $operacion->getProperty('id_operacion');
    	$querytxt.="	AND   id_item 		= " .   $arregloitems->[$x_items]{'id_item'};
		$querytxt.="	AND   id_sucursal 	= " .   $arregloitems->[$x_items]{'id_sucursal'};
    	$querytxt.="	AND   id_oc_tango 	<> ' ' " ;

        $Std::Config::debugging_digikol->ShowOnDebug('Consulta OCs: ' . $querytxt .  "<br>");
        my $queryocs	= Std::Query->new($conexionbd->conexion());
	    $queryocs->querymultiple($querytxt);
	    my $arregloocs	= $queryocs->getfilas();
	    my $cantocs   	= $queryocs->getcantfilas();

        my $imptotfact   = 0;
        my $obj_oc = "";;
        my $importe_facturas = 0;
        
	    for (my $x_ocs=0; $x_ocs<$cantocs; $x_ocs++)
	     {
	        
	        $Std::Config::debugging_digikol->ShowOnDebug('Sucursal' . $arregloocs->[$x_ocs]{'id_sucursal'} . 
															'Oc: ' . $arregloocs->[$x_ocs]{'id_oc_tango'} .  "<br>");
		    $obj_oc	            = Tango::OC->new( $conexionbd->conexion(),	$arregloocs->[$x_ocs]{'id_sucursal'} , 
																			$arregloocs->[$x_ocs]{'id_oc_tango'} );
		    $Std::Config::debugging_digikol->ShowOnDebug('Oc: ' . $obj_oc->getProperty('N_ORDEN_CO') .  "<br>");
			$importe_facturas	= $obj_oc->GetImporteFacturasLineaOC($arregloocs->[$x_ocs]{'id_linea_oc_tango'});
		    $imptotfact         += $importe_facturas;
		          
		                    
	    }
		$Std::Config::debugging_digikol->ShowOnDebug('Imptotfact:  --> ' . $imptotfact . "<br>");
	    $listado_html .= "<tr>\n";
		#==== Detalle de la Columna Sucursal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','sucursal_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arregloitems->[$x_items]{'nombre_sucursal'} );
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
	    my $v_tipo = "";
	    if ($arregloitems->[$x_items]{'tipo_item'} eq 'Proformado' ){
	        $v_tipo = 'P';
	    }else{
	        $v_tipo = 'A';
	    }    
		#==== Detalle de la Columna Item
		my $content=$arregloitems->[$x_items]{'desc_item'};
		if (( $operacion->getProperty('id_sucursal') eq 7 or $operacion->getProperty('id_sucursal') eq 10 )and $operacion->getProperty('id_plancuentas') )
		{
			my $plancuentaaux = Ope::PlanCuenta->new($conexionbd->conexion(), $operacion->getProperty('id_plancuentas'));
			$content=$plancuentaaux->getNombreItemPlanCuentas($arregloitems->[$x_items]{'id_item'}, $arregloitems->[$x_items]{'id_sucursal'});
		}	
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','item_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$content . '(' . $v_tipo . ')');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
        #==== Detalle de la Columna Proformado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','proformado_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$arregloitems->[$x_items]{'precio_total_real'} );
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

        #==== Detalle de la Columna Facturas Proveedor
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','factprovee_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$imptotfact);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
#		#==== Detalle de la Columna Liq. Anterior

        my $imptotliqneta = $imptotliq - $bontotliq;
		my $numero = Std::Numero->new($imptotliqneta);
		my $content	= $numero->FormatoNumero('MONEDA');


		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','liq_ant_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
#		
#		#==== Detalle de la Columna Bonif. Anterior
        # my $numero = Std::Numero->new($bontotliq);
		# my $content	= $numero->FormatoNumero('MONEDA');

        
		# my $tag = Std::HTMLObject->new();	
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','bonif_' . $x_items);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		# $tag->setproperty('content',$content);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();
		
        $listado_html .= "</td>\n" ; 
        $listado_html .= "</tr>\n";
	 }
     # ---------------------------------------------------------
     # Fin listado de Items x Operacion
     # ---------------------------------------------------------


    $listado_html .= "</table>\n";

	if ($cantitems == 0)
		{$pantalla = "No hay items.";}
	else
		{
		#==== Campo Cantidad de Cbte Hidden
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','cant_items' );
		$tag->setproperty('value', $cantitems );
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html .= "   " . $tag->gethtml() . "\n" ;

		#==== Campo id Operacion Hidden
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','id_operacion' );
		$tag->setproperty('value', $operacion->getProperty('id_operacion'));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html .= "   " . $tag->gethtml() . "\n" ;

        #==== Campo Cotizacion Oculto
        my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','id_cotizacion');
		$tag->setproperty('value',$forminput->getfield('id_cotizacion'));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
        $listado_html .= "   " . $tag->gethtml() . "\n" ;
		    
	    $pantalla = $listado_html;
		}

	return $pantalla;
}

# Armo función para armar la tabla de items a imprimir el voucher de la preliquidacion
sub armoTablaItemsparaVoucher {

	my $obj_pl	= shift;
	
	
	my $pantalla	= "";
	my $errores		= "";
	my $query		= Std::Query->new($conexionbd->conexion());
	my $queryst  	= "";
	my $listado_html="";
	# Traigo los datos de la preliquidacion
	$queryst	= " SELECT * FROM ItemsSumarizadosxPreliquidacion(" .
				$obj_pl->getProperty('id_preliquidacion') . ") ";
    $query->querymultiple($queryst);
	my $arregloitemspreliq		= $query->getfilas();		   
	my $cantitemspreliq			= $query->getcantfilas();

    $listado_html .= "<table border=\"1\" cellpadding=\"0\" cellspacing=\"0\" width=\"95%\">\n";
    $listado_html .= "<tr>\n";
    
	my $existe_voucher = $obj_pl->tieneVouchers();
	
	if ( $existe_voucher )
		{ $obj_pl->BorroPreliquidacionesVoucher();}
	
		
	for (my $x_items=0; $x_items<$cantitemspreliq; $x_items++)
	{
		if ( $x_items eq 0 ) {
			# Imprimo encabezado tabla de items sumarizados
			$listado_html .= &ArmoEncabezadoItemsPreliq();
			$listado_html .= "</tr>\n";
		}
		
		$listado_html .= &ArmoDetalleItemsPreliq($arregloitemspreliq, $x_items, $obj_pl->getProperty('id_operacion'), $errores);
		
	} # fin  de los items de la preliquidacion
	$listado_html .= "</table>\n";
	$Std::Config::debugging_digikol->ShowOnDebug("Errores: " . $errores . "....<br> ");
	if ($cantitemspreliq == 0)
		{$pantalla = "No hay items.";}
	else
		{
		#==== Campo Cantidad de Cbte Hidden
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','hid_cantitemspreliq' );
		$tag->setproperty('value', $cantitemspreliq );
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		$pantalla = $listado_html;
		}
	return $pantalla;
}

sub armoTablaItemsPedidoparaVoucher {

	my $obj_pl	= shift;
	my $obj_ped	= shift;
	
	
	my $pantalla	= "";
	my $errores		= "";
	my $query		= Std::Query->new($conexionbd->conexion());
	my $queryst  	= "";
	my $listado_html="";
	# Traigo los datos del pedido
	###(my $arregloitemspreliq,	my $cantitemspreliq) = $obj_ped->GetDatosLineaPED();
	$obj_ped->getPedidoApi();
	$Std::Config::debugging_digikol->ShowOnDebug("Cant renglones pedido : --> " . $obj_ped->getMaxLine() . "...<br> ");

    $listado_html .= "<table border=\"1\" cellpadding=\"0\" cellspacing=\"0\" width=\"95%\">\n";
    $listado_html .= "<tr>\n";
    
	my $existe_voucher = $obj_pl->tieneVouchers();
	
	if ( $existe_voucher )
		{ $obj_pl->BorroPreliquidacionesVoucher();}
	
	# Imprimo encabezado tabla de items sumarizados
	#==== Header de la Nro. de línea
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_rengl');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Renglón');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Descripcion nueva item
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_desc_pedido');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Descripcion Pedido');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Monto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_importe');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Importe');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Puerto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_Puerto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Puerto');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna  Fecha Partida
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_Fecha_Partida');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha.de.Partida');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna  Impresión
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_imprimir');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Imprimir');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	$listado_html .= "</tr>\n";	
	for (my $x_items=1; $x_items<=$obj_ped->getMaxLine(); $x_items++)
	{
		$Std::Config::debugging_digikol->ShowOnDebug("Entro en el for de renglones, pedido" . $obj_ped->getProperty('NRO_PEDIDO') . "...<br> ");
		$listado_html .= "<tr>\n";
	$Std::Config::debugging_digikol->ShowOnDebug("Entro en el for de renglones, pedido" . $obj_ped->getLineProperty('L_RENGLON', $x_items) . "...<br> ");
		#==== Detalle de la columna Renglón
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','renglon_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content', $obj_ped->getLineProperty('L_RENGLON', $x_items));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		##$Std::Config::debugging_digikol->ShowOnDebug("Descripcion renglon: " . $arregloitemspreliq->[$x_items]{'DESC'} . $arregloitemspreliq->[$x_items]{'DESC_ADIC'} . "...<br> ");
		my $ope_aux 		= Ope::Operacion->new($conexionbd->conexion());

		my $content;
		
		if (( $obj_ped->getProperty('id_sucursal') eq 7 or $obj_ped->getProperty('id_sucursal') eq 10 or $obj_ped->getProperty('id_sucursal') eq 8 )and $obj_pl->getProperty('id_plancuentas')){
		
			### REVISAR!!!!			
			my $plancuentaaux = Ope::PlanCuenta->new( $conexionbd->conexion());
			$plancuentaaux->setProperty('id_plancuentas', $obj_pl->getProperty('id_plancuentas'));
			$content = $plancuentaaux->getNombreItemPlanCuentas( $obj_ped->getLineProperty('L_ID_ITEM', $x_items), $obj_ped->getProperty('id_sucursal')); 
			### $content=$ope_aux->getItemXCliente($arregloitemspreliq->[$x_items]{'id_item'},$obj_ped->getProperty('COD_CLIENT'),$obj_ped->getProperty('id_sucursal'));
		}
		
		if (!$content){
			$content=$obj_ped->getLineProperty('L_R_DESC', $x_items);
		}		
		#==== Descripcion Pedido
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','desc_pedido_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$content );
		my $atributos=undef;
		$atributos->{'size'}='45';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	    
		#==== Detalle de la Columna Importe
		my $numero      = Std::Numero->new($obj_ped->getLineProperty('L_PRECIO', $x_items));
		my $content	    = $numero->FormatoNumero('DECIMAL');
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
    
		#==== Puerto	
	    my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','id_puerto_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$obj_ped->getProperty('PUERTO'));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
    
		#==== Fecha Partida
		my @d_fechas = split('/', $obj_ped->getProperty('FECHAS'));
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fechap_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content', $d_fechas[1]);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
	    $listado_html.=$tag->gethtml();
		   
		#==== Checkbox para imprimir	
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','checkbox');
		$tag->setproperty('name','impvoucheritem');
		$tag->setproperty('value',$x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		my $atributos=undef;
		$atributos->{'maxlength'}='10';
		$atributos->{'checked'}= 1;
         
		$tag->setproperty('atributos',$atributos);
		$listado_html .= "<td>\n" ; 
		$listado_html .=$tag->gethtml();
		$listado_html .= "</td>\n" ; 
                       
		$listado_html .= "</tr>\n";
	
		#==== Campo nro_renglon
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','hid_n_rengl_' . $x_items);
		$tag->setproperty('value',$obj_ped->getLineProperty('L_RENGLON', $x_items));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html .= "   " . $tag->gethtml() . "\n" ;
        		
	} # fin  de los items de la preliquidacion
	$listado_html .= "</table>\n";
	$Std::Config::debugging_digikol->ShowOnDebug("Errores: " . $errores . "....<br> ");
	if ($obj_ped->getMaxLine() == 0)
		{$pantalla = "No hay items.";}
	else
		{
		#==== Campo Cantidad de Cbte Hidden
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','hid_cantitemspreliq' );
		$tag->setproperty('value', $obj_ped->getMaxLine() );
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html .= "   " . $tag->gethtml() . "\n" ;
		
		$pantalla = $listado_html;
		}
	return $pantalla;
}

sub ArmoEncabezadoItemsPreliq {
	my $txt_encabezado = "";
	
	#==== Header de la Columna Articulo
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','celda');
    $tag->setproperty('name','tit_item');
    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
    $tag->setproperty('content','Item');
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $txt_encabezado.=$tag->gethtml();
	
	#==== Header de la Columna Sucursal
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','celda');
    $tag->setproperty('name','tit_sucursal');
    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
    $tag->setproperty('content','Sucursal');
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $txt_encabezado.=$tag->gethtml();

	#==== Header de la Columna Monto
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','celda');
    $tag->setproperty('name','tit_importe');
    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
    $tag->setproperty('content','Importe');
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $txt_encabezado.=$tag->gethtml();

	#==== Header de la Columna Descripcion nueva item
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','celda');
    $tag->setproperty('name','tit_desc_nueva');
    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
    $tag->setproperty('content','Descripcion Voucher');
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $txt_encabezado.=$tag->gethtml();

	#==== Header de la Columna Puerto
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','celda');
    $tag->setproperty('name','tit_Puerto');
    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
    $tag->setproperty('content','Puerto');
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $txt_encabezado.=$tag->gethtml();

	#==== Header de la Columna  Fecha Partida
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','celda');
    $tag->setproperty('name','tit_Fecha_Partida');
    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
    $tag->setproperty('content','Fecha.de.Partida');
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $txt_encabezado.=$tag->gethtml();

	#==== Header de la Columna  Impresión
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','celda');
    $tag->setproperty('name','tit_imprimir');
    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
    $tag->setproperty('content','Imprimir');
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $txt_encabezado.=$tag->gethtml();
	return $txt_encabezado;
}

sub ArmoDetalleItemsPreliq {
	
	my $arregloitemspreliq	= shift;
	my $x_items				= shift;
	my $id_operacion		= shift;
	my $errores				= shift;
	
	
	my  $txt_detalle = "<tr>\n";
	
	my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$arregloitemspreliq->[$x_items]{'id_sucursal_item'});
	
	#==== Detalle de la Columna Item
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','celda');
    $tag->setproperty('name','item_' . $x_items);
    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
    $tag->setproperty('content',$arregloitemspreliq->[$x_items]{'desc_item'});
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $txt_detalle.=$tag->gethtml();
	
	#==== Detalle de la Columna Sucursal
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','celda');
    $tag->setproperty('name','suc_' . $x_items);
    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
    $tag->setproperty('content',$sucursal_aux->getProperty('nombre_sucursal'));
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $txt_detalle.=$tag->gethtml();
    
	#==== Detalle de la Columna Importe
    my $numero      = Std::Numero->new($arregloitemspreliq->[$x_items]{'importe_liq'});
    my $content	    = $numero->FormatoNumero('DECIMAL');
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','celda');
    $tag->setproperty('name','importe_' . $x_items);
    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
    $tag->setproperty('content', $content);
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
	$txt_detalle.=$tag->gethtml();
    
	#==== Descripcion Voucher
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','text');
    $tag->setproperty('name','desc_voucher_' . $x_items);
    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
    $tag->setproperty('value',$arregloitemspreliq->[$x_items]{'desc_item'});
    my $atributos=undef;
	 $atributos->{'size'}='45';
    $tag->setproperty('atributos',$atributos);
	$txt_detalle .= "<td>\n" ; 
    $txt_detalle.=$tag->gethtml();
    $txt_detalle .= "</td>\n" ; 
	
	#==== Puerto	
	my $ope_aux 		= Ope::Operacion->new($conexionbd->conexion(),$id_operacion);
	my $parada_rec 		= $ope_aux->GetDatosParada('', $arregloitemspreliq->[$x_items]{'parada'});
	my $v_combo_puertos	= Std::ComboTabla->new($conexionbd->conexion(),'id_puerto_' . $x_items, 'isa_puertos' , 'id_puerto' , 'descripcion', $parada_rec->{'id_puerto'},'','');
	
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','celda');
    $tag->setproperty('name','id_puerto_' . $x_items);
    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
    $tag->setproperty('content',$v_combo_puertos->gethtml('Y'));
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $txt_detalle.=$tag->gethtml();
    
	#==== Fecha Partida
	my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','text');
    $tag->setproperty('name','fechap_' . $x_items);
    $tag->setproperty('value', $parada_rec->{'salida_real'});
    my $atributos=undef;
	$atributos->{'size'}='12';
	$atributos->{'maxlength'}='20';
	$tag->setproperty('atributos',$atributos);
	$tag->setproperty('validacion','fecha');
	$tag->setproperty('helper','calendario');
	$tag->setproperty('nulos','N');
	$errores.= $tag->getvalidacionsubmit();		
    $txt_detalle .= "<td>\n" ; 
    $txt_detalle.=$tag->gethtml();
    $txt_detalle .= "</td>\n" ;
   
	#==== Checkbox para imprimir	
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','checkbox');
    $tag->setproperty('name','impvoucheritem');
    $tag->setproperty('value',$x_items);
    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
    my $atributos=undef;
    $atributos->{'maxlength'}='10';
    $atributos->{'checked'}= 1;
         
    $tag->setproperty('atributos',$atributos);
    $txt_detalle .= "<td>\n" ; 
    $txt_detalle .=$tag->gethtml();
    $txt_detalle .= "</td>\n" ; 
                       
    $txt_detalle .= "</tr>\n";
	
	#==== Campo id_item Hidden
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','hidden');
    $tag->setproperty('name','hid_id_item_' . $x_items);
    $tag->setproperty('value', $arregloitemspreliq->[$x_items]{'id_item'});
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $txt_detalle .= "   " . $tag->gethtml() . "\n" ;
	
	#==== Campo id_item Hidden
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','hidden');
    $tag->setproperty('name','hid_id_sucursal_' . $x_items);
    $tag->setproperty('value', $sucursal_aux->getProperty('id_sucursal'));
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $txt_detalle .= "   " . $tag->gethtml() . "\n" ;
    
    #==== Campo Importe Hidden
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','hidden');
    $tag->setproperty('name','hid_importe_' . $x_items);
    $tag->setproperty('value', $arregloitemspreliq->[$x_items]{'importe_liq'});
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $txt_detalle .= "   " . $tag->gethtml() . "\n" ;
	
	#==== Campo Parada
    my $tag = Std::HTMLObject->new();	
    $tag->setproperty('tipo','hidden');
    $tag->setproperty('name','hid_parada_' . $x_items);
    $tag->setproperty('value', $arregloitemspreliq->[$x_items]{'parada'});
    my $atributos=undef;
    $tag->setproperty('atributos',$atributos);
    $txt_detalle .= "   " . $tag->gethtml() . "\n" ;
	
	return $txt_detalle;
}
	
sub listoFacturas {
    # por isa regional
    #my $id_sucursal          = shift;
    my $id_cotizacion       = shift;
    my $ope_aux             = shift;
    
	my $pantalla = ""; 
	my $fechaaux = Std::Fecha->new();
	#### Obtengo plan de Cuentas de la operación
	my $id_plancuentas = $ope_aux->getProperty('id_plancuentas');
	
	# Seleccionar las distintas sucursales de la operacion
	my $query_su_stmt	= "";
	$query_su_stmt	.= "SELECT distinct ioi.id_sucursal ";
	$query_su_stmt  .= "FROM isa_operaciones_items ioi ";
	$query_su_stmt  .= "WHERE ioi.id_operacion = " . $ope_aux->getProperty('id_operacion');
	my $query_suc		= Std::Query->new($conexionbd->conexion());
	$query_suc->querymultiple($query_su_stmt);
	my $arreglo_suc		= $query_suc->getfilas();		   
	my $cant_suc		= $query_suc->getcantfilas();

    my $queryst  = "";
	my $id_sucursal = "";
	# recorrer todas las sucursales
    for (my $x_suc=0; $x_suc<$cant_suc; $x_suc++)
	 {
		$id_sucursal = $arreglo_suc->[$x_suc]{'id_sucursal'};
	    $Std::Config::debugging_digikol->ShowOnDebug('Sucursal: ' . $id_sucursal .  "<br>");
		
		my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion()
											, $id_sucursal);
		
		# completo la propiedad tabla_relacion_OC_FAC del objeto sucursal
		$sucursal_aux->getTablaOCFacturas();

		if  ($queryst) {
			$queryst  .= "UNION ALL  ";
		}

		if ( $id_plancuentas and ( $ope_aux->getProperty('id_sucursal') eq 7 or $ope_aux->getProperty('id_sucursal') eq 10 ))
		{
				## liquidacion navijet
				# LOS ARTICULOS QUE TIENEN RELACION CON OC
				$queryst  .= "SELECT  ";
				$queryst  .= "  ioi.id_sucursal, ";
				$queryst  .= "  ioi.id_oc_tango, ";
				$queryst  .= "  npci.nombre_item as desc_item, ";
				$queryst  .= "  npci.order_list as orden_impresion, ";
				$queryst  .= "  npci.id_depto as id_depto_cli, ";
				$queryst  .= "  npcd.nombre_depto as nombre_depto_cli, ";
				$queryst  .= "  ioi.id_linea_oc_tango, ";
				$queryst  .= "  ioi.id_item, ";
				$queryst  .= "  'Proformado' as tipo_item, ";
				$queryst  .= "  ioi.parada, ";
				$queryst  .= "  ioi.linea, ";
				$queryst  .= "  prov.COD_PROVEE, ";
				$queryst  .= "  prov." . $Tango::Config::campo_desc_proveedor_sin_codigo . ", ";
				$queryst  .=     $fechaaux->getSqlServerSelect('fact_prov.FECHA_EMIS', 'FECHA_EMIS') . ", ";
				$queryst  .=     $fechaaux->getSqlServerSelect('fact_prov.FECHA_VTO', 'FECHA_VTO') . ", ";
				$queryst  .= "  fact_prov.T_COMP, ";
				$queryst  .= "  fact_prov.N_COMP, ";
				$queryst  .= "  fact_prov.mon_cte, "; 
				$queryst  .= "  fact_prov.cotizacion, "; 
				##Si la cotizacion ingresada es Nula o Cero utilizo la original
				$queryst  .= " CASE fact_prov.mon_cte ";
				$queryst  .= "   WHEN 1 THEN  "; 
				if (!$id_cotizacion or $id_cotizacion <= 0.0 ) {
					$queryst  .= "  round(fact_prov.imp_neto_p/fact_prov.cotizacion, 2) ";
				} else 
				{ 
					$queryst  .= "  round(fact_prov.imp_neto_p/" . $id_cotizacion . ", 2) ";        
				}
				$queryst  .= "   WHEN 0 THEN  "; 
				$queryst  .= "      fact_prov.imp_neto_p ";
				$queryst  .= " END  UNIDADES "; 
				$queryst  .= "FROM  isa_operaciones_items ioi, ";
				$queryst  .= $sucursal_aux->getProperty('tabla_relacion_OC_FAC') . " fact_prov, ";
				$queryst  .= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaproveedores . " prov, " , 
				$queryst  .= " isa_items, nav_PlanCuentasItems npci, nav_PlanCuentasDeptos npcd ";
				$queryst  .= "WHERE  1 = 1 "; 
				if ($id_operacion ne "")
				 {
				   $queryst  .= " AND   id_operacion = " . $ope_aux->getProperty('id_operacion');
				 }
				
				$queryst  .= "  AND ioi.id_oc_tango       <> '' ";
				$queryst  .= "  AND ioi.id_oc_tango       = fact_prov.N_ORDEN_CO COLLATE Latin1_General_BIN ";
				$queryst  .= "  AND ioi.id_linea_oc_tango = fact_prov.N_RENGL_OC ";
				$queryst  .= "  AND ioi.id_sucursal       = " . $id_sucursal;
				$queryst  .= "  AND ioi.id_sucursal       = isa_items.id_sucursal ";	
				$queryst  .= "  AND ioi.id_item           = isa_items.id_item ";
				$queryst  .= "  AND ioi.id_sucursal       = isa_items.id_sucursal";
				$queryst  .= "  AND fact_prov.COD_PROVEE         			= prov.COD_PROVEE ";
				$queryst  .= "  AND npci.id_planCuentas	= " . $id_plancuentas;
				$queryst  .= "  AND npci.id_item		= ioi.id_item " ;
				$queryst  .= "  AND npci.id_sucursal	= ioi.id_sucursal " ;
				$queryst  .= "  AND npci.id_planCuentas	= npcd.id_planCuentas " ;
				$queryst  .= "  AND npci.id_depto		= npcd.id_depto " ;
				
				##MAS LOS ARTICULOS QUE NO TIENEN QUE TENER RELACION CON OC -> isa_items.id_tipo_facturacion = 'NOC'
				$queryst  .= " UNION ALL ";
				$queryst  .= "SELECT  ";
				$queryst  .= "  ioi.id_sucursal, ";
				$queryst  .= "  ioi.id_oc_tango, ";
				$queryst  .= "  npci.nombre_item as desc_item, ";
				$queryst  .= "  npci.order_list as orden_impresion, ";
				$queryst  .= "  npci.id_depto as id_depto_cli , ";
				$queryst  .= "  npcd.nombre_depto as nombre_depto_cli, ";
				$queryst  .= "  ioi.id_linea_oc_tango, ";
				$queryst  .= "  ioi.id_item, ";
				$queryst  .= "  'Proformado' as tipo_item, ";
				$queryst  .= "  ioi.parada, ";
				$queryst  .= "  ioi.linea, ";
				$queryst  .= "  prov.COD_PROVEE, ";
				$queryst .=  "  prov." . $Tango::Config::campo_desc_proveedor_sin_codigo . ", ";
				$queryst .=  "  '' as FECHA_EMIS, ";
				$queryst .=  "  '' as FECHA_VTO, ";
				$queryst  .= "  '' as T_COMP, ";
				$queryst  .= "  '' as N_COMP, ";
				$queryst  .= "  0   as mon_cte, "; 
				$queryst  .= "  0.0 as cotizacion, "; 
				$queryst  .= "  ioi.precio_total_real as UNIDADES ";
				$queryst  .= "FROM  isa_operaciones_items ioi , ";
				$queryst  .= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaproveedores . " prov, " , 
				$queryst  .=  "  isa_items , nav_PlanCuentasItems npci , nav_PlanCuentasDeptos npcd  ";
				$queryst  .= "WHERE  1 = 1 "; 
				if ($id_operacion ne "")
				 {
				   $queryst  .= " AND   id_operacion = " . $ope_aux->getProperty('id_operacion');
				 }
				 
				$queryst  .= "  AND ioi.id_sucursal       = " . $id_sucursal;
				$queryst  .= "  AND ioi.id_sucursal       = isa_items.id_sucursal ";
				$queryst  .= "  AND ioi.id_item           = isa_items.id_item ";
				$queryst  .= "  AND ioi.id_sucursal       = isa_items.id_sucursal";
				$queryst  .= "  AND isa_items.id_tipo_facturacion           = 'NOC'";
				$queryst  .= "  AND ioi.id_proveedor      		= prov." . $Tango::Config::campo_id_proveedor ;
				$queryst  .= "  AND npci.id_planCuentas			= " . $id_plancuentas;
				$queryst  .= "  AND npci.id_item				= ioi.id_item " ;
				$queryst  .= "  AND npci.id_sucursal			= ioi.id_sucursal " ;
				$queryst  .= "  AND npci.id_planCuentas			= npcd.id_planCuentas " ;
				$queryst  .= "  AND npci.id_depto			= npcd.id_depto " ;
				##MQT AVERIGUAR SI SE PUEDE PRELIQUIDAR EN FORMA PARCIAL LOS ARTICULOS 
				## QUE NO VAN ASOCIADOS A UNA OC
				$queryst  .= "  AND NOT EXISTS ( SELECT 1 ";
				$queryst  .= "  					FROM isa_preliquidaciones_det ip ";
				$queryst  .= "  					   , isa_preliquidaciones_cab ipc ";
				$queryst  .= "  					WHERE ipc.id_operacion	    = ioi.id_operacion ";
				$queryst  .= "  					AND   ip.id_preliquidacion  = ipc.id_preliquidacion ";
				$queryst  .= "  					AND   ip.parada			    = ioi.parada ";
				$queryst  .= "  					AND   ip.linea			    = ioi.linea ";
				$queryst  .= "  				)	";
				
			
	 } else 
	 {
		# LOS ARTICULOS QUE TIENEN RELACION CON OC
		$queryst  .= "SELECT  ";
		$queryst  .= "  isa_operaciones_items.id_sucursal, ";
		$queryst  .= "  isa_operaciones_items.id_cliente, ";
		$queryst  .= "  cli." . $Tango::Config::campo_desc_cliente . " as desc_cliente , ";
		$queryst  .= "  isa_operaciones_items.id_oc_tango, ";
		$queryst  .= "  isa_items.descripcion as desc_item, ";
		$queryst  .= "  isa_items.orden_impresion as orden_impresion, ";
		$queryst  .= "  isa_operaciones_items.id_linea_oc_tango, ";
		$queryst  .= "  isa_operaciones_items.id_item, ";
		$queryst  .= "  'Proformado' as tipo_item, ";
		$queryst  .= "  isa_operaciones_items.parada, ";
		$queryst  .= "  isa_operaciones_items.linea, ";
		$queryst  .= "  prov.COD_PROVEE, ";
		$queryst  .= "  prov." . $Tango::Config::campo_desc_proveedor_sin_codigo . ", ";
		$queryst  .=     $fechaaux->getSqlServerSelect('fact_prov.FECHA_EMIS', 'FECHA_EMIS') . ", ";
		$queryst  .=     $fechaaux->getSqlServerSelect('fact_prov.FECHA_VTO', 'FECHA_VTO') . ", ";
		$queryst  .= "  fact_prov.T_COMP, ";
		$queryst  .= "  fact_prov.N_COMP, ";
		$queryst  .= "  fact_prov.mon_cte, "; 
		$queryst  .= "  fact_prov.cotizacion, "; 
		##Si la cotizacion ingresada es Nula o Cero utilizo la original
		$queryst  .= " CASE fact_prov.mon_cte ";
		$queryst  .= "   WHEN 1 THEN  "; 
		if (!$id_cotizacion or $id_cotizacion <= 0.0 ) {
			$queryst  .= "  round(fact_prov.imp_neto_p/fact_prov.cotizacion, 2) ";
		} else { 
			$queryst  .= "  round(fact_prov.imp_neto_p/" . $id_cotizacion . ", 2) ";        
		}
		$queryst  .= "   WHEN 0 THEN  "; 
		$queryst  .= "      fact_prov.imp_neto_p ";
		$queryst  .= " END  UNIDADES "; 
		$queryst  .= "FROM  isa_operaciones_items, ";
		$queryst  .= $sucursal_aux->getProperty('tabla_relacion_OC_FAC') . " fact_prov, ";
		$queryst  .= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaproveedores . " prov, " , 
		$queryst  .= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaclientes . " cli, isa_items ";
		$queryst  .= "WHERE  1 = 1 "; 
		if ($id_operacion ne "")
		 {
		   $queryst  .= " AND   id_operacion = " . $ope_aux->getProperty('id_operacion');
		 }
		 # if ($id_cliente ne "")
		 # {
		   # $queryst  .= " AND   isa_operaciones_items.id_cliente = " . $id_cliente;
		 # }
		$queryst  .= "  AND isa_operaciones_items.id_oc_tango       <> '' ";
		$queryst  .= "  AND isa_operaciones_items.id_oc_tango       = fact_prov.N_ORDEN_CO COLLATE Latin1_General_BIN ";
		$queryst  .= "  AND isa_operaciones_items.id_linea_oc_tango = fact_prov.N_RENGL_OC ";
		$queryst  .= "  AND isa_operaciones_items.id_sucursal       = " . $id_sucursal;
		$queryst  .= "  AND isa_operaciones_items.id_sucursal       = isa_items.id_sucursal ";	
		$queryst  .= "  AND isa_operaciones_items.id_item           = isa_items.id_item ";
		$queryst  .= "  AND isa_operaciones_items.id_sucursal       = isa_items.id_sucursal";
		$queryst  .= "  AND isa_operaciones_items.id_cliente        = cli." . $Tango::Config::campo_id_cliente;
		$queryst  .= "  AND fact_prov.COD_PROVEE         			= prov.COD_PROVEE ";
		#$queryst  .= " AND fact_prov.mon_cte = 1 ";
		##MAS LOS ARTICULOS QUE NO TIENEN QUE TENER RELACION CON OC -> isa_items.id_tipo_facturacion = 'NOC'
		$queryst  .= " UNION ALL ";
		$queryst  .= "SELECT  ";
		$queryst  .= "  isa_operaciones_items.id_sucursal, ";
		$queryst  .= "  isa_operaciones_items.id_cliente, ";
		$queryst  .= "  cli." . $Tango::Config::campo_desc_cliente . " as desc_cliente , ";
		$queryst  .= "  isa_operaciones_items.id_oc_tango, ";
		$queryst  .= "  isa_items.descripcion as desc_item, ";
		$queryst  .= "  isa_items.orden_impresion as orden_impresion, ";
		$queryst  .= "  isa_operaciones_items.id_linea_oc_tango, ";
		$queryst  .= "  isa_operaciones_items.id_item, ";
		$queryst  .= "  'Proformado' as tipo_item, ";
		$queryst  .= "  isa_operaciones_items.parada, ";
		$queryst  .= "  isa_operaciones_items.linea, ";
		$queryst  .= "  prov.COD_PROVEE, ";
		$queryst .=  "  prov." . $Tango::Config::campo_desc_proveedor_sin_codigo . ", ";
		$queryst .=  "  '' as FECHA_EMIS, ";
		$queryst .=  "  '' as FECHA_VTO, ";
		$queryst  .= "  '' as T_COMP, ";
		$queryst  .= "  '' as N_COMP, ";
		$queryst  .= "  0   as mon_cte, "; 
		$queryst  .= "  0.0 as cotizacion, "; 
		$queryst  .= "  isa_operaciones_items.precio_total_real as UNIDADES ";
		$queryst  .= "FROM  isa_operaciones_items, ";
		$queryst  .= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaproveedores . " prov, " , 
		$queryst  .= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaclientes . " cli, isa_items ";
		$queryst  .= "WHERE  1 = 1 "; 
		if ($id_operacion ne "")
		 {
		   $queryst  .= " AND   id_operacion = " . $ope_aux->getProperty('id_operacion');
		 }
		 # if ($id_cliente ne "")
		 # {
		   # $queryst  .= " AND   isa_operaciones_items.id_cliente = " . $id_cliente;
		 # }
		$queryst  .= "  AND isa_operaciones_items.id_sucursal       = " . $id_sucursal;
		$queryst  .= "  AND isa_operaciones_items.id_sucursal       = isa_items.id_sucursal ";
		$queryst  .= "  AND isa_operaciones_items.id_item           = isa_items.id_item ";
		$queryst  .= "  AND isa_operaciones_items.id_sucursal       = isa_items.id_sucursal";
		$queryst  .= "  AND isa_items.id_tipo_facturacion           = 'NOC'";
		$queryst  .= "  AND isa_operaciones_items.id_cliente        = cli." . $Tango::Config::campo_id_cliente;
		$queryst  .= "  AND isa_operaciones_items.id_proveedor      = prov." . $Tango::Config::campo_id_proveedor ;
		##MQT AVERIGUAR SI SE PUEDE PRELIQUIDAR EN FORMA PARCIAL LOS ARTICULOS 
		## QUE NO VAN ASOCIADOS A UNA OC
		$queryst  .= "  AND NOT EXISTS ( SELECT 1 ";
		$queryst  .= "  					FROM isa_preliquidaciones_det ip ";
		$queryst  .= "  					   , isa_preliquidaciones_cab ipc ";
		$queryst  .= "  					WHERE ipc.id_operacion	    = isa_operaciones_items.id_operacion ";
		$queryst  .= "  					AND   ip.id_preliquidacion  = ipc.id_preliquidacion ";
		$queryst  .= "  					AND   ip.parada			    = isa_operaciones_items.parada ";
		$queryst  .= "  					AND   ip.linea			    = isa_operaciones_items.linea ";
		$queryst  .= "  				)	";
		
		} 
	
	} ## termina for de sucursales . 
	
	if ( $id_plancuentas and ( $ope_aux->getProperty('id_sucursal') eq 7 or $ope_aux->getProperty('id_sucursal') eq 10))
	{
			$queryst  .= "  ORDER BY 10 , 5, 4 ";
	} else {		
			$queryst  .= "  ORDER BY 10 , 6 ";
			###$queryst  .= "  ORDER BY 10 ,2, 6 ";
			###$queryst  .= "  ORDER BY 9 ,2, 4, 3 ";
			##$queryst  .= "  ORDER BY 8 ,2, 4, 3 ";
	}	
    $Std::Config::debugging_digikol->ShowOnDebug('LISTO FACTURAS --> Query Preliquidaciones: ' . $queryst .  "<br>");
	my $query		= Std::Query->new($conexionbd->conexion());
	my $queryfs		= Std::Query->new($conexionbd->conexion());
	$queryfs->querymultiple($queryst);
	
	my $arreglocomprobantes		= $queryfs->getfilas();		   
	my $cantcomprobantes		= $queryfs->getcantfilas();

    my $listado_html	="";

    $listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"100%\">\n";
    $listado_html .= "<tr>\n";
    my $cliente_ant = "";
    
     $Std::Config::debugging_digikol->ShowOnDebug('LISTO FACTURAS --> CantComprobantes: ' 
						. $cantcomprobantes .  "<br>");  


	 #==== Header de la Columna Parada
     my $tag = Std::HTMLObject->new();	
     $tag->setproperty('tipo','celda');
     $tag->setproperty('name','tit_parada');
     $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
     $tag->setproperty('content','Parada');
     my $atributos=undef;
	 $atributos->{'width'} = '10%';
     $tag->setproperty('atributos',$atributos);
     $listado_html.=$tag->gethtml();

     #==== Header de la Columna Articulo
     my $tag = Std::HTMLObject->new();	
     $tag->setproperty('tipo','celda');
     $tag->setproperty('name','tit_item');
     $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
     $tag->setproperty('content','Articulo');
     my $atributos=undef;
	 $atributos->{'width'} = '35%';
     $tag->setproperty('atributos',$atributos);
     $listado_html.=$tag->gethtml();
	 
	if ( $id_plancuentas and ( $ope_aux->getProperty('id_sucursal') eq 7 or $ope_aux->getProperty('id_sucursal') eq 10) )
	{ 
		#==== Header de la Columna depto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_categoria');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Departamento');
		my $atributos=undef;
		$atributos->{'width'} = '15%';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	} else {	
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cliente');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Proveedor');
		my $atributos=undef;
		$atributos->{'width'} = '25%';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}	

	#==== Header de la Columna Tipo Comprobante
     my $tag = Std::HTMLObject->new();	
     $tag->setproperty('tipo','celda');
     $tag->setproperty('name','tit_comprobante');
     $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
     $tag->setproperty('content','Comprobante');
     my $atributos=undef;
	 $atributos->{'width'} = '10%';
     $tag->setproperty('atributos',$atributos);
     $listado_html.=$tag->gethtml();					
	 
   	 
	
      	        
     #==== Header de la Columna Importe
     my $tag = Std::HTMLObject->new();	
     $tag->setproperty('tipo','celda');
     $tag->setproperty('name','tit_importe');
     $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
     $tag->setproperty('content','Importe a Liquidar');
     my $atributos=undef;
	 $atributos->{'width'} = '5%';
     $tag->setproperty('atributos',$atributos);
     $listado_html.=$tag->gethtml();
        	        
     #==== Header de la Columna Importe a aplicar
     my $tag = Std::HTMLObject->new();	
     $tag->setproperty('tipo','celda');
     $tag->setproperty('name','tit_imp_a_aplicar');
     $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
     $tag->setproperty('content','Importe Factura');
     my $atributos=undef;
	 $atributos->{'width'} = '5%';
     $tag->setproperty('atributos',$atributos);
     $listado_html.=$tag->gethtml();
        	        
     #==== Header de la Columna Bonificacion
      # my $tag = Std::HTMLObject->new();	
      # $tag->setproperty('tipo','celda');
      # $tag->setproperty('name','tit_bonif');
      # $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
      # $tag->setproperty('content','Bonif');
      # my $atributos=undef;
	  # $atributos->{'width'} = '2%';
      # $tag->setproperty('atributos',$atributos);
      # $listado_html.=$tag->gethtml();
        	        
    			
      #==== Header de la Columna Preliquidacion
      my $tag = Std::HTMLObject->new();	
      $tag->setproperty('tipo','celda');
      $tag->setproperty('name','tit_preliquidar');
      $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
      $tag->setproperty('content','Check');
      my $atributos=undef;
	   $atributos->{'width'} = '5%';
      $tag->setproperty('atributos',$atributos);
      $listado_html.=$tag->gethtml();
    
        	        
	  $listado_html .= "</tr>\n";

						
    
    for (my $x_comprobantes=0; $x_comprobantes<$cantcomprobantes; $x_comprobantes++)
	 {
	 
		
	    $Std::Config::debugging_digikol->ShowOnDebug('TipoComprobante: ' . $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} .  "<br>");
	    $Std::Config::debugging_digikol->ShowOnDebug('Numero: ' . $arreglocomprobantes->[$x_comprobantes]{'N_COMP'} .  "<br>");
	    $Std::Config::debugging_digikol->ShowOnDebug('Proveedor: ' . $arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'} .  "<br>");
	    $Std::Config::debugging_digikol->ShowOnDebug('Importe: ' . $arreglocomprobantes->[$x_comprobantes]{'UNIDADES'} .  "<br>");
	    $Std::Config::debugging_digikol->ShowOnDebug('ITem: ' . $arreglocomprobantes->[$x_comprobantes]{'id_item'} .  "<br>");
	    $Std::Config::debugging_digikol->ShowOnDebug('OC: ' . $arreglocomprobantes->[$x_comprobantes]{'id_oc_tango'} .  "<br>");
	    $Std::Config::debugging_digikol->ShowOnDebug('Renglon: ' . $arreglocomprobantes->[$x_comprobantes]{'id_linea_oc_tango'} .  "<br>");
	    # -----------------------------------------------------------
        # Obtengo cuanto tengo aplicado..
        # Si Esta todo aplicado sigo con el siguiente
        # Sino Obtengo cuanto ya aplique para descontar de la
        #      columna importe.
        # -----------------------------------------------------------
		$queryst = "";
		###$queryst   = "  SELECT sum(importe_aplicado) as importe_aplicado ";
        $queryst   = "  SELECT sum(importe_liq) as importe_aplicado ";
        $queryst  .= "  FROM  isa_preliquidaciones_det ip ";
        $queryst  .= "      , isa_preliquidaciones_cab ipc ";
        $queryst  .= "  WHERE ip.tipo_comp			= '" . $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} . "' COLLATE Latin1_General_BIN ";
        $queryst  .= "  AND   ip.nro_comp			= '" . $arreglocomprobantes->[$x_comprobantes]{'N_COMP'} . "' COLLATE Latin1_General_BIN ";
        $queryst  .= "  AND   ip.cod_provee			= '" . $arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'}  . "' COLLATE Latin1_General_BIN ";
        # Agregado porque hay renglones de facturas que no se muestran.
        $queryst  .= "  AND   ip.id_item			= " . $arreglocomprobantes->[$x_comprobantes]{'id_item'}  ;
        $queryst  .= "  AND   ip.id_preliquidacion  = ipc.id_preliquidacion ";
    
        $Std::Config::debugging_digikol->ShowOnDebug('Query Aplicados: ' . $queryst .  "<br>");
       
        
	    my $query_aplic = $query->queryrecord($queryst);
        my $importe_aplicado = 0.0; 

	    #=======================================
	    # Asigno Datos al resto de los campos
	    #=======================================
	    if ($query_aplic->{'importe_aplicado'}) {
            $importe_aplicado =  $query_aplic->{'importe_aplicado'};
        }
    		    
        $listado_html .= "<tr>\n";
	                
    
   		my $desc_cliente="";
    
		#==== Detalle de la Columna Parada
        # Seteo Obj Operacion Vacio, seteo el id_operacion y
        # utilizo la funcion para obtener los datos de la parada
        #my $ope_aux = Ope::Operacion->new($conexionbd->conexion());
        #$ope_aux->setProperty('id_operacion', $id_operacion);   
      ##  $Std::Config::debugging_digikol->ShowOnDebug('p_id_item .......: ' . $p_id_item . '<br>');
        if ( $importe_aplicado < $arreglocomprobantes->[$x_comprobantes]{'UNIDADES'} )
		{                 
            my $parada_rec = $ope_aux->GetDatosParada('', $arreglocomprobantes->[$x_comprobantes]{'parada'});
    		
    		my $tag = Std::HTMLObject->new();	
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','parada_' . $x_comprobantes);
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
    		$tag->setproperty('content',$parada_rec->{'desc_puerto'});
    		my $atributos=undef;
			 $atributos->{'width'} = '200px';
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    		
    		my $tag = Std::HTMLObject->new();	
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','item_' . $x_comprobantes);
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
    		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'desc_item'});
    		my $atributos=undef;
			 $atributos->{'width'} = '500px';
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
			
			if ( $id_plancuentas and ( $ope_aux->getProperty('id_sucursal') eq 7 or $ope_aux->getProperty('id_sucursal') eq 10 ))
			{
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','categoria_' . $x_comprobantes);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'nombre_depto_cli'});
				my $atributos=undef;
				$atributos->{'width'} = '500px';
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			} else {

				#==== Detalle  Proveedor
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','proveedor');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'' . $Tango::Config::campo_desc_proveedor_sin_codigo . ''}." (".$arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'}.")");
				my $atributos=undef;
				$atributos->{'width'} = '500px';
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
			}		
			
			my $facturaaux;

			if ($arreglocomprobantes->[$x_comprobantes]{'T_COMP'} eq "N/D"){
				$facturaaux		= Tango::ND->new( $conexionbd->conexion(), $arreglocomprobantes->[$x_comprobantes]{'id_sucursal'}, $arreglocomprobantes->[$x_comprobantes]{'T_COMP'}, $arreglocomprobantes->[$x_comprobantes]{'N_COMP'}, $arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'} );
			}else{
				$facturaaux		= Tango::Factura->new( $conexionbd->conexion(), $arreglocomprobantes->[$x_comprobantes]{'id_sucursal'}, $arreglocomprobantes->[$x_comprobantes]{'T_COMP'}, $arreglocomprobantes->[$x_comprobantes]{'N_COMP'}, $arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'} );
			}

			my $id_imagen = $facturaaux->getImagen();
			$Std::Config::debugging_digikol->ShowOnDebug('IMAGEN de FACTURA 0 :  .......: ' .$id_imagen . '<br>');
			### Seteo imagen para el boton Ver o Consultar
			my $tagimgview	= Std::HTMLObject->new();
			$tagimgview->setproperty('tipo','img');
			$tagimgview->setproperty('name','img_view');
			$tagimgview->setproperty('alt','Ver Imagen');
			
			### Seteo imagen para el boton Ver Inhabilitado
			my $tagimgviewinhab 	= Std::HTMLObject->new();
			$tagimgviewinhab->setproperty('tipo','img');
			$tagimgviewinhab->setproperty('name','img_view');
			$tagimgviewinhab->setproperty('alt','No hay imagen cargada');
			
			# Armo celda de Visualizacion
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkview');
			
			$tagimgview->setproperty('src',		$Std::Theme::botonfacturaasociadaOC);
			$tagimgviewinhab->setproperty('src',$Std::Theme::botonfacturaasociadaOCinhab);
			
			my $link_href;
			my $path;
			$Std::Config::debugging_digikol->ShowOnDebug('IMAGEN de FACTURA .......: ' .$facturaaux->getProperty('id_sucursal') . '<br>');
			if ( ($facturaaux->getProperty('id_sucursal') eq 1)  or ($facturaaux->getProperty('id_sucursal') eq 7))
			{
				my $new_path = Ope::Documento->getImgRouteView($id_imagen);
				$linktag->setproperty('href',  $new_path ) ;
			}elsif 	( $facturaaux->getProperty('id_sucursal') eq 2)
			{
				$link_href = $Ope::Config::dirimagenes_uk . "/" . $id_imagen . "." . $Ope::Config::ext_img;
				if (-e $link_href) {
					$path = $link_href;
				} else {
					$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_uk . '/' .  $id_imagen . "." . $Ope::Config::ext_img;
				}
				$linktag->setproperty('href',  $path ) ;
			}elsif 	( $facturaaux->getProperty('id_sucursal') eq 3 or $facturaaux->getProperty('id_sucursal') eq 8 )
			{
				$link_href = $Ope::Config::dirimagenes_uy . "/" . $id_imagen . "." . $Ope::Config::ext_img;
				if (-e $link_href) {
					$path = $link_href;
				} else {
					$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_uy . '/' .  $id_imagen . "." . $Ope::Config::ext_img;
				}
				$linktag->setproperty('href',  $path ) ;
			}elsif 	( $facturaaux->getProperty('id_sucursal') eq 10)
			{
				$link_href = $Ope::Config::dirimagenes_ush. "/" . $id_imagen . "." . $Ope::Config::ext_img;
				
			$Std::Config::debugging_digikol->ShowOnDebug('link ref  .......: ' .$link_href. '<br>');
				if (-e $link_href) {
					$path = $link_href;
				}
				$linktag->setproperty('href',  $path ) ;
			}
			$Std::Config::debugging_digikol->ShowOnDebug('IMAGEN LINK .......: ' .$link_href. '<br>');
			#$linktag->setproperty('href', $Ope::Config::cgiviewimagenes . "?action=view&id=" . $id_imagen);
			$linktag->setproperty('content',$tagimgview->gethtml());
			my $atributos=undef;
			$atributos->{'target'}='_blank';
			$linktag->setproperty('atributos',$atributos);
		
			my $tag_img = Std::HTMLObject->new();
			$tag_img->setproperty('tipo','celda');
			$tag_img->setproperty('name','view');
			$tag_img->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			my $boton_img;
			if  ( $id_imagen  )
				{$boton_img = $tag_img->setproperty('content',$linktag->gethtml());}
			else
				{$boton_img = $tag_img->setproperty('content',$tagimgviewinhab->gethtml());}
			my $atributos=undef;
	
    		#==== Detalle de la Columna Tipo Comprobante
    		my $tag = Std::HTMLObject->new();	
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','tipo_comp_' . $x_comprobantes);
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
    		$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'T_COMP'} . '.' . $arreglocomprobantes->[$x_comprobantes]{'N_COMP'}.$boton_img);
    		my $atributos=undef;
			 $atributos->{'width'} = '100px';
    		$tag->setproperty('atributos',$atributos);
    		$listado_html.=$tag->gethtml();
    		
    				
            
    		
    		## MMQT CAMBIAR PERMITE MODIFICAR
            my $obj_item = Ope::Articulo->new($conexionbd->conexion(),
								$arreglocomprobantes->[$x_comprobantes]{'id_sucursal'},
								$arreglocomprobantes->[$x_comprobantes]{'id_item'});
            my $modifica_precio_oc = $obj_item->getModificaPrecioOC();
    
    
    
            #==== Detalle de la Columna Importe
			##        my $numero      = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'UNIDADES'});
            my $numero      = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'UNIDADES'}
											- $importe_aplicado);
            my $content	    = $numero->FormatoNumero('DECIMAL');
       		my $tag = Std::HTMLObject->new();	
       	    $tag->setproperty('name','importe_' . $x_comprobantes);
    	    my $atributos=undef;
			 $atributos->{'width'} = '100px';
			 $atributos->{'size'} = '12';
    	    $tag->setproperty('atributos',$atributos);
            
            if (! $modifica_precio_oc) 
			{
    
                # En el Hidden pongo el valor que voy a Pasar
                # y muestro en otro campo el mismo valor
    	    	$tag->setproperty('tipo','hidden');
    	    	$tag->setproperty('value',$content);
    
    		    $listado_html.=$tag->gethtml();
    
    		    #==== Campo DSP Importe
    		    my $tag = Std::HTMLObject->new();	
    		    $tag->setproperty('tipo','celda');
    		    $tag->setproperty('name','dsp_importe_' . $x_comprobantes);
       		    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
    		    $tag->setproperty('content', $content);
    		    my $atributos=undef;
				 $atributos->{'width'} = '100px';
				 $atributos->{'size'} = '12';
    		    $tag->setproperty('atributos',$atributos);
    		    $listado_html .= "   " . $tag->gethtml() . "\n" ;
    
              } else { # Modifica el precio
    
    	    	$tag->setproperty('tipo','text');
        		$tag->setproperty('value',$content);
       		    $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
    
                $listado_html .= "<td width=\"100px\">\n" ; 
        		$listado_html.=$tag->gethtml();
                $listado_html .= "</td>\n" ; 
            }
            
			my $numero      = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'UNIDADES'});
			my $content	    = $numero->FormatoNumero('DECIMAL');
			### ANTES 
            # #==== Detalle de la Columna Importe a Aplicar
    		# my $tag = Std::HTMLObject->new();	
    	    # $tag->setproperty('tipo','text');
    		# $tag->setproperty('name','imp_a_apl_' . $x_comprobantes);
    		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
        	# $tag->setproperty('value', $content);
    	    # my $atributos=undef;
			# $atributos->{'size'} = '12';
			# $atributos->{'width'} = '100px';
    		# $tag->setproperty('atributos',$atributos);
    
            # $listado_html .= "<td width=\"100px\">\n" ; 
        	# $listado_html.=$tag->gethtml();
            # $listado_html .= "</td>\n" ; 
			
			 #==== Detalle de la Columna Importe a Aplicar
    		$tag->setproperty('tipo','celda');
    		$tag->setproperty('name','importe_v_' . $x_comprobantes);
       		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
    		$tag->setproperty('content', $content);
    		my $atributos=undef;
			$atributos->{'width'} = '100px';
			$atributos->{'size'} = '12';
    		$tag->setproperty('atributos',$atributos);
    		$listado_html .= "   " . $tag->gethtml() . "\n" ;
    
           	#==== Campo Tipo Cbte Hidden
    		my $tag = Std::HTMLObject->new();	
    		$tag->setproperty('tipo','hidden');
    		$tag->setproperty('name','imp_a_apl_' . $x_comprobantes);
    		$tag->setproperty('value', $content);
    		my $atributos=undef;
			$atributos->{'width'}= '50px';
    		$tag->setproperty('atributos',$atributos);
    		$listado_html .= "   " . $tag->gethtml() . "\n" ;
                
                
    		#==== Detalle de la Columna Bonificacion
    		# my $tag = Std::HTMLObject->new();	
    	    # $tag->setproperty('tipo','text');
    		# $tag->setproperty('name','bonif_' . $x_comprobantes);
    		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
        	# $tag->setproperty('value', '');
    	    # my $atributos=undef;
			 # $atributos->{'maxlength'} = '4';
			 # $atributos->{'size'} = '4';
			 # $atributos->{'width'} = '60px';
    		# $tag->setproperty('atributos',$atributos);
    
            # $listado_html .= "<td width=\"60px\">\n" ; 
        	# $listado_html.=$tag->gethtml();
            # $listado_html .= "</td>\n" ; 
    
            my $tag = Std::HTMLObject->new();	
            $tag->setproperty('tipo','checkbox');
            $tag->setproperty('name','preliquidaritem');
            ##$tag->setproperty('name','preliquidar_' . $x_comprobantes);
            $tag->setproperty('value',$x_comprobantes);
    		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
            ##$tag->setproperty('value','Y');
    		
            my $atributos=undef;
           $atributos->{'maxlength'}='10';
           $atributos->{'checked'}= 1;
			$atributos->{'width'}= '100px';
            $tag->setproperty('atributos',$atributos);
            $listado_html .= "<td width=\"100px\">\n" ; 
        	$listado_html.=$tag->gethtml();
            ##$listado_html .= "</td>\n" ; 
                       
       
    		#==== Campo Tipo Cbte Hidden
    		my $tag = Std::HTMLObject->new();	
    		$tag->setproperty('tipo','hidden');
    		$tag->setproperty('name','id_item_' . $x_comprobantes);
    		$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'id_item'});
    		my $atributos=undef;
			$atributos->{'width'}= '50px';
    		$tag->setproperty('atributos',$atributos);
    		$listado_html .= "   " . $tag->gethtml() . "\n" ;
			
			
			if ( $id_plancuentas and ( $ope_aux->getProperty('id_sucursal') eq 7 or  $ope_aux->getProperty('id_sucursal') eq 10) )
			{
				#==== Campo Tipo Cbte Hidden
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','id_depto_cli' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'id_depto_cli'});
				my $atributos=undef;
				$atributos->{'width'}= '50px';
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
			} else
			{
				 #==== Campo Id Cliente Hidden
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','id_cliente_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'id_cliente'});
				my $atributos=undef;
				$atributos->{'width'}= '50px';
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
			}	
			#==== Campo Tipo Sucursal Item Hidden
    		my $tag = Std::HTMLObject->new();	
    		$tag->setproperty('tipo','hidden');
    		$tag->setproperty('name','id_sucursal_item_' . $x_comprobantes);
    		$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'id_sucursal'});
    		my $atributos=undef;
			$atributos->{'width'}= '50px';
    		$tag->setproperty('atributos',$atributos);
    		$listado_html .= "   " . $tag->gethtml() . "\n" ;
    
    		#==== Campo Tipo Item Hidden
    		my $tag = Std::HTMLObject->new();	
    		$tag->setproperty('tipo','hidden');
    		$tag->setproperty('name','tipo_item_' . $x_comprobantes);
    		$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'tipo_item'});
    		my $atributos=undef;
			$atributos->{'width'}= '50px';
    		$tag->setproperty('atributos',$atributos);
    		$listado_html .= "   " . $tag->gethtml() . "\n" ;
    
    		#==== Campo Tipo Cbte Hidden
    		my $tag = Std::HTMLObject->new();	
    		$tag->setproperty('tipo','hidden');
    		$tag->setproperty('name','tipo_cbte_' . $x_comprobantes);
    		$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'T_COMP'});
    		my $atributos=undef;
			$atributos->{'width'}= '50px';
    		$tag->setproperty('atributos',$atributos);
    		$listado_html .= "   " . $tag->gethtml() . "\n" ;
    
    		#==== Campo Nro Cbte Hidden
    		my $tag = Std::HTMLObject->new();	
    		$tag->setproperty('tipo','hidden');
    		$tag->setproperty('name','nro_cbte_' . $x_comprobantes);
    		$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'N_COMP'});
    		my $atributos=undef;
			$atributos->{'width'}= '50px';
    		$tag->setproperty('atributos',$atributos);
    		$listado_html .= "   " . $tag->gethtml() . "\n" ;
    
    		#==== Campo Cod Provee Hidden
    		my $tag = Std::HTMLObject->new();	
    		$tag->setproperty('tipo','hidden');
    		$tag->setproperty('name','cod_provee_' . $x_comprobantes);
    		$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
    		my $atributos=undef;
			$atributos->{'width'}= '50px';
    		$tag->setproperty('atributos',$atributos);
    		$listado_html .= "   " . $tag->gethtml() . "\n" ;
    
            #==== Campo OC Hidden
    		my $tag = Std::HTMLObject->new();	
    		$tag->setproperty('tipo','hidden');
    		$tag->setproperty('name','nro_oc_' . $x_comprobantes);
    		$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'id_oc_tango'});
    		my $atributos=undef;
			$atributos->{'width'}= '50px';
    		$tag->setproperty('atributos',$atributos);
    		$listado_html .= "   " . $tag->gethtml() . "\n" ;
    		
            #==== Campo linea OC Hidden
    		my $tag = Std::HTMLObject->new();	
    		$tag->setproperty('tipo','hidden');
    		$tag->setproperty('name','linea_oc_' . $x_comprobantes);
    		$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'id_linea_oc_tango'});
    		my $atributos=undef;
			$atributos->{'width'}= '50px';
    		$tag->setproperty('atributos',$atributos);
    		$listado_html .= "   " . $tag->gethtml() . "\n" ;
    
            #==== Campo Id Parada Hidden
    		my $tag = Std::HTMLObject->new();	
    		$tag->setproperty('tipo','hidden');
    		$tag->setproperty('name','parada_' . $x_comprobantes);
    		$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'parada'});
    		my $atributos=undef;
			$atributos->{'width'}= '50px';
    		$tag->setproperty('atributos',$atributos);
    		$listado_html .= "   " . $tag->gethtml() . "\n" ;
    
            #==== Campo Id linea Hidden
    		my $tag = Std::HTMLObject->new();	
    		$tag->setproperty('tipo','hidden');
    		$tag->setproperty('name','linea_' . $x_comprobantes);
    		$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'linea'});
    		my $atributos=undef;
			$atributos->{'width'}= '50px';
    		$tag->setproperty('atributos',$atributos);
    		$listado_html .= "   " . $tag->gethtml() . "\n" ;
    
           
    
            #==== Campo Id Operacion Hidden
    		my $tag = Std::HTMLObject->new();	
    		$tag->setproperty('tipo','hidden');
    		$tag->setproperty('name','id_operacion_' . $x_comprobantes);
    		$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'id_operacion'});
    		my $atributos=undef;
			$atributos->{'width'}= '50px';
    		$tag->setproperty('atributos',$atributos);
    		$listado_html .= "   " . $tag->gethtml() . "\n" ;
    
            $listado_html .= "</td>\n" ; 
            $listado_html .= "</tr>\n";
       } # El item no se muestra porque ya está toda aplicada la factura     
	 }
	
    $listado_html .= "</table>\n";

	if ($cantcomprobantes == 0)
		{$pantalla = "No hay comprobantes.";}
	else
		{
		#==== Campo Cantidad de Cbte Hidden
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','cant_comprobantes' );
		$tag->setproperty('value', $cantcomprobantes );
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html .= "   " . $tag->gethtml() . "\n" ;

		#==== Campo id Operacion Hidden
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','id_operacion' );
		$tag->setproperty('value', $id_operacion);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html .= "   " . $tag->gethtml() . "\n" ;

		    
	    $pantalla = $listado_html;
		}

	return $pantalla;
}

sub ArmoComboItems {

	my $id_sucursal 	= shift;
	my $id_plancuenta   = shift;
	#===========================================
	# Traigo Artículos
	#===========================================
	$Std::Config::debugging_digikol->ShowOnDebug('ope_liquidaciones.cgi --> ArmoComboItems -> SUCURSAL ' . $id_sucursal . "<br> "); 
	my $queryst="";
	
	if (($id_sucursal eq '7' or $id_sucursal eq '8'or $id_sucursal eq '10' ) and $id_plancuenta){
		$queryst.="SELECT pci.id_item as id_item, pci.nombre_item  + '(' + ii.descripcion + ')' as desc_item
					FROM nav_PlanCuentasItems pci, nav_PlanCuentas pc, isa_items ii
					WHERE pc.status		= 1
						AND	  pc.id_planCuentas	= " . $id_plancuenta . "
						ANd   pc.id_planCuentas = pci.id_planCuentas
						AND   pci.id_item		= ii.id_item
						AND   pci.id_sucursal	= ii.id_sucursal
						AND   pci.id_sucursal 	= " . $id_sucursal . " 
						AND   ii.id_estado 		= 'OK'
					ORDER BY pci.id_depto, pci.order_list, pci.nombre_item ";

	}else{
	
		$queryst.="SELECT ";
		$queryst.="  isa_items.id_item				 	as id_item, ";
		$queryst.="  isa_items.descripcion			 	as desc_item ";
		$queryst.=" FROM isa_items ";
		$queryst.=" WHERE isa_items.id_estado		= 'OK' ";
		$queryst.="  AND isa_items.id_sucursal		= " . $id_sucursal ;
		$queryst.=" ORDER BY desc_item ";
	}
	
	$Std::Config::debugging_digikol->ShowOnDebug('ope_liquidaciones.cgi --> ArmoComboItems -> ' . $queryst . "<br> "); 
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

sub ArmoComboOperaciones {

	my $id_operacion = shift;
	#====================================================================================
	# Traigo Operaciones que estén Nominadas, Con Ordenes de Compra Emitidas o Abiertas.
	#====================================================================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" isa_operaciones_evolucion.id_estado as estado, ";
	$queryst.=" isa_buques.id_buque 	as codigo_buque, ";
	$queryst.=" isa_buques.nombre 		as nombre_buque, ";
	$queryst.=" isa_operaciones_cab.id_operacion,  ";
	$queryst.=" isa_operaciones_cab.id_sucursal,  ";
	$queryst.=" isa_operaciones_cab.id_cliente,  ";
	$queryst.=" isa_operaciones_cab.nro_ext_operacion ";
	$queryst.="FROM isa_operaciones_cab, ";
	$queryst.="		isa_buques, ";
	$queryst.=" 	isa_operaciones_evolucion ";
	$queryst.="WHERE isa_operaciones_cab.id_buque			= isa_buques.id_buque ";
	$queryst.="  AND isa_operaciones_cab.id_operacion		= isa_operaciones_evolucion.id_operacion ";
	$queryst.="  AND isa_operaciones_evolucion.id_estado	IN ('NO','OC','CU','SB') ";
	$queryst.="  AND isa_operaciones_evolucion.fecha = (SELECT MAX(fecha) ";
	$queryst.="  										  FROM isa_operaciones_evolucion evo ";
	$queryst.="  										  WHERE isa_operaciones_cab.id_operacion = evo.id_operacion) ";

     ##$Std::Config::debugging_digikol->ShowOnDebug('Combo Operaciones -> ' . $queryst . "<br> ");            
	my $queryoperacion	= Std::Query->new($conexionbd->conexion());
	$queryoperacion->querymultiple($queryst);
	my $arreglooperacion	= $queryoperacion->getfilas();
	my $cantoperacion   	= $queryoperacion->getcantfilas();

	my $combotipo= Std::ComboOpciones->new('id_operacion', $id_operacion);

    for (my $x_operacion=0; $x_operacion<$cantoperacion; $x_operacion++)
	 {
		## Saco el cliente porque se hace muy lento - cambio de base en la nube - MMQT - 041123 
		##my $obj_cliente 	= Ope::Cliente->new($conexionbd->conexion(),$arreglooperacion->[$x_operacion]{'id_sucursal'} , $arreglooperacion->[$x_operacion]{'id_cliente'});
		$combotipo->addopcion($arreglooperacion->[$x_operacion]{'id_operacion'},$arreglooperacion->[$x_operacion]{'nombre_buque'}  . " - " .
							  $arreglooperacion->[$x_operacion]{'nro_ext_operacion'} 
							  ##. " - " .  $obj_cliente->getProperty('descripcion') 
							  );
	 }

	return $combotipo;
}

sub armoboton {
	my $txtdelboton = shift;
	my $accionespecial = shift;
	my $operacion	= shift;
	
	my $botoncompleto;
	
	if ($accionespecial eq 'BACK')
		{$botoncompleto="<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";}
	elsif ($accionespecial eq 'CLOSE')
		{$botoncompleto="<input type=\"button\" onclick=\"javascript:window.close()\" name=\"boton\" value=\"Cerrar\" class=\"botonform\">";}
	elsif ($accionespecial eq 'LIST')
		{$botoncompleto="<input type=\"button\" onclick=\"<a href=\"" . $Ope::Config::cgilisoperaciones . "?action=view&id_operacion=" . $operacion . "</a> name=\"boton\" value=\"Ver Operación\" class=\"botonform\">";}
	else
		{$botoncompleto="<input type=\"submit\" name=\"boton\" value=\"$txtdelboton\" class=\"botonform\">";}
	
	return $botoncompleto;
}

1;
