#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Tango::Config;
use Tango::PED;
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

my $id_programa="generarpedidos";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $action				= $param->getparam("action");
my $tipo_input			= $param->getparam("tipo");
my $tipocomp_input		= $param->getparam("tipocomp");
my $nro_input			= $param->getparam("nro");
my $linea_input			= $param->getparam("linea");
my $tipocomp_pago       = $param->getparam("tipocomp_pago");
my $kind_input			= $param->getparam("kind");


##if (!($action)){
##	    $action = "armar_liquidacion";
##}
my $titulo = "Pedidos de Venta" ;
# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action, $param);


$Std::Config::debugging_digikol->ShowOnDebug('ACTION .......: ' . $action. '<br>');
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

     
	if ($action eq "armar_liquidacion" )
		{
		    # -- --------------------------------------
            # -- buscar : Acción de Selección de la operación a preliquidar
            # -- --------------------------------------
			
			my $tempform = Std::Template->new();
			$tempform->setruta($Ope::Config::formvisualprefinal);
			$tempform->setheaderhtml(0);
			my $plancuentaaux;		 

			$Std::Config::debugging_digikol->ShowOnDebug('Estoy en ShowPLFinal <br>'. '<br>');
			### Cargo los datos de la preliquidacion cabecera.
			my $obj_pl	= Tango::Preliquidacion->new($conexionbd->conexion(),$nro_input);
			### Cargo  los datos de la operación
			my $operacion	= Ope::Operacion->new($obj_pl->{'CONEXION'},$obj_pl->getProperty('id_operacion'));
			my $obj_buque	= Ope::Buque->new($conexionbd->conexion(),$operacion->getProperty('id_buque'));
			### Cargo en el arreglo puertos todos los que visitó el buque
			#(my $arreglopuertos, my $cantpuertos, my $txt_errores ) = $operacion->GetDatosPuertosOperacion('', 'FECHA');
			my $reg_puerto = $operacion->GetDatosParada('', $obj_pl->getProperty('parada_preliq'));
			my $camposform;
			my $validaciones="";
			my $txt_errores="";
			## Seteo campos del form encabezado preliquidación
			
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
			$camposform->{'id_preliquidacion'}		= $obj_pl->getProperty('id_preliquidacion');
			$camposform->{'fecha_preliquidacion'}	= $obj_pl->getProperty('fecha_preliquidacion');
			my $cliente_aux = Ope::Cliente->new($conexionbd->conexion(), 
													$obj_pl->getProperty('id_sucursal'), 
													$obj_pl->getProperty('id_cliente'));
			$camposform->{'cliente'}				= $cliente_aux->getProperty('descripcion');
			$camposform->{'cotizacion'}				= $obj_pl->getProperty('cotizacion');
			$camposform->{'buque'}					= $obj_buque->getProperty('nombre');
			$camposform->{'puerto'}					= $reg_puerto->{'desc_puerto'};
			$camposform->{'fechas'}					= $reg_puerto->{'entrada_real'} . '/' . $reg_puerto->{'salida_real'};
			$camposform->{'comment_cliente'}		= $obj_pl->getProperty('comment_cliente');
			##$camposform->{'tabla_puertos'}			= &armoTablaPuertosPreliq($arreglopuertos, $cantpuertos);
			##    $txt_listado	.= $arreglopuertos->[$x_puertos]{'puerto'}      . $sep_campo;
			### Armo tabla resumen de items de la preliquidación	
			my $queryst=" SELECT ";
			if ( ( $operacion->getProperty('id_sucursal') eq 7 or $operacion->getProperty('id_sucursal') eq 10 or $operacion->getProperty('id_sucursal') eq 8 )  and $operacion->getProperty('id_plancuentas') )
			{
				$queryst.=" ipd.id_preliquidacion, ";
				$queryst.=" ipc.id_operacion, ";
				##$queryst.=" ipd.parada, ";
				$queryst.=" ipd.id_item, ";
				$queryst.=" pci.nombre_item as desc_item , ";
				$queryst.=" pci.order_list as orden_impresion , ";
				$queryst.=" ipd.id_sucursal_item , ";
				$queryst.=" sum(ipd.importe_liq) as importe_x_item, ";
				$queryst.=" sum(ipd.bonif_liq)   as bonif_x_item";
				$queryst.=" FROM isa_preliquidaciones_cab ipc, isa_preliquidaciones_det ipd, isa_items ii , nav_planCuentasItems pci" ;
				$queryst.=" WHERE ipd.id_preliquidacion   = " . $obj_pl->getProperty('id_preliquidacion');
				$queryst.=" AND   ipd.id_preliquidacion   = ipc.id_preliquidacion " ;
				$queryst.=" AND   ipd.id_item   		  = ii.id_item " ;
				$queryst.=" AND   ii.id_sucursal   		  = ipd.id_sucursal_item " ;
				$queryst.=" AND   ii.id_item   		  	  = pci.id_item " ;
				$queryst.=" AND   ii.id_sucursal   		  = pci.id_sucursal " ;
				$queryst.=" AND   pci.id_planCuentas  	  = " . $obj_pl->getProperty('id_plancuentas') .  " "  ;
				##$queryst.=" GROUP BY ipc.id_operacion, ipd.parada, ipd.id_preliquidacion, ipd.id_item, ii.descripcion" ;
				$queryst.=" GROUP BY ipc.id_operacion, ipd.id_preliquidacion, pci.order_list, pci.nombre_item, ipd.id_item, 
								ipd.id_sucursal_item" ;
				$queryst.=" UNION ";
				$queryst.="SELECT ";
				$queryst.=" ipa.id_preliquidacion, ";
				$queryst.=" ipc.id_operacion, ";
				##$queryst.=" '' parada, ";
				$queryst.=" ipa.id_item, ";
				$queryst.=" pci.nombre_item as desc_item , ";
				$queryst.=" pci.order_list as orden_impresion , ";
				$queryst.=" ipa.id_sucursal as id_sucursal_item , ";
				$queryst.=" sum(ipa.importe) as importe_x_item, ";
				$queryst.=" 0  as bonif_x_item";
				$queryst.=" FROM isa_preliquidaciones_cab ipc, isa_preliquidaciones_aju ipa, isa_items ii , nav_planCuentasItems pci" ;
				$queryst.=" WHERE ipa.id_preliquidacion   = " . $obj_pl->getProperty('id_preliquidacion');
				$queryst.=" AND   ipa.id_preliquidacion   = ipc.id_preliquidacion " ;
				$queryst.=" AND   ipa.id_item   		  = ii.id_item " ;
				$queryst.=" AND   ipa.id_sucursal   	  = ii.id_sucursal " ;
				$queryst.=" AND   ii.id_item   		  	  = pci.id_item " ;
				$queryst.=" AND   ii.id_sucursal   		  = pci.id_sucursal " ;
				$queryst.=" AND   pci.id_planCuentas  	  = " . $obj_pl->getProperty('id_plancuentas') .  " "  ;
				$queryst.=" GROUP BY ipc.id_operacion, ipa.id_preliquidacion, pci.order_list , pci.nombre_item, ipa.id_item,
									ipa.id_sucursal" ;
				$queryst.=" ORDER BY  pci.order_list " ;
			} else {									  
				$queryst.=" ipd.id_preliquidacion, ";
				$queryst.=" ipc.id_operacion, ";
				##$queryst.=" ipd.parada, ";
				$queryst.=" ipd.id_item, ";
				$queryst.=" ii.descripcion as desc_item , ";
				$queryst.=" ii.orden_impresion as orden_impresion , ";
				$queryst.=" ipd.id_sucursal_item , ";
				$queryst.=" sum(ipd.importe_liq) as importe_x_item, ";
				$queryst.=" sum(ipd.bonif_liq)   as bonif_x_item";
				$queryst.=" FROM isa_preliquidaciones_cab ipc, isa_preliquidaciones_det ipd, isa_items ii " ;
				$queryst.=" WHERE ipd.id_preliquidacion   = " . $obj_pl->getProperty('id_preliquidacion');
				$queryst.=" AND   ipd.id_preliquidacion   = ipc.id_preliquidacion " ;
				$queryst.=" AND   ipd.id_item   		  = ii.id_item " ;
				$queryst.=" AND   ii.id_sucursal   		  = ipd.id_sucursal_item " ;
				##$queryst.=" GROUP BY ipc.id_operacion, ipd.parada, ipd.id_preliquidacion, ipd.id_item, ii.descripcion" ;
				$queryst.=" GROUP BY ipc.id_operacion, ipd.id_preliquidacion, ipd.id_item, ii.descripcion, ii.orden_impresion, ipd.id_sucursal_item" ;
				$queryst.=" UNION ";
				$queryst.="SELECT ";
				$queryst.=" ipa.id_preliquidacion, ";
				$queryst.=" ipc.id_operacion, ";
				##$queryst.=" '' parada, ";
				$queryst.=" ipa.id_item, ";
				$queryst.=" ii.descripcion as desc_item , ";
				$queryst.=" ii.orden_impresion as orden_impresion , ";
				$queryst.=" ipa.id_sucursal as id_sucursal_item , ";
				$queryst.=" sum(ipa.importe) as importe_x_item, ";
				$queryst.=" 0  as bonif_x_item";
				$queryst.=" FROM isa_preliquidaciones_cab ipc, isa_preliquidaciones_aju ipa, isa_items ii " ;
				$queryst.=" WHERE ipa.id_preliquidacion   = " . $obj_pl->getProperty('id_preliquidacion');
				$queryst.=" AND   ipa.id_preliquidacion   = ipc.id_preliquidacion " ;
				$queryst.=" AND   ipa.id_item   		  = ii.id_item " ;
				$queryst.=" AND   ipa.id_sucursal   	  = ii.id_sucursal " ;
				$queryst.=" GROUP BY ipc.id_operacion, ipa.id_preliquidacion, ipa.id_item, ii.descripcion, ii.orden_impresion, ipa.id_sucursal" ;
				$queryst.=" ORDER BY  ii.orden_impresion " ;
			}	
			$Std::Config::debugging_digikol->ShowOnDebug('Armar Liquidacion - Query Preliquidacion : ' . $queryst . ' <br>');

			my $queryitemsliquidacion	= "";
			my $arregloitemsliquidacion	= "";
			my $cantitemsliquidacion   	= "";
			$queryitemsliquidacion		= Std::Query->new($obj_pl->{'CONEXION'});
			$queryitemsliquidacion->querymultiple($queryst);

			$arregloitemsliquidacion	= $queryitemsliquidacion->getfilas();
			$cantitemsliquidacion   	= $queryitemsliquidacion->getcantfilas();
			
		
			if ($cantitemsliquidacion > $Ope::Config::cant_max_items->{$obj_pl->getProperty('id_sucursal')}){
				$txt_errores = "Atención, el número de items sobrepasa el máximo de ".$Ope::Config::cant_max_items->{$obj_pl->getProperty('id_sucursal')}." que pueden utilizarce para generar un pedido en esta sucursal. ";
			}
			
			$camposform->{'txt_errores'}	= $txt_errores;
			# Concateno ambas soluciones 
			$camposform->{'tabla_items'}= &armoTablaItemsPreliq($arregloitemsliquidacion, $cantitemsliquidacion, $operacion, $action);

			$camposform->{'combo_items'} 	= "";
			$camposform->{'boton_bottom'} 	= "";
			$camposform->{'boton_top'} 		= "";
			$camposform->{'boton_bajar'} 	= "";
			$camposform->{'boton_subir'} 	= "";

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');

			$campoaux->setproperty('value','Siguiente');
			
			$camposform->{'boton'} 	= &armoboton("Volver", 'BACK') . ' ' .$campoaux->gethtml() ;

			$camposform->{'action_form'}	= $Ope::Config::cgigenerarpedidos . "?action=armar_liquidacion2&tipocomp=PL&nro=" . $nro_input;

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
	
		
	} 
	elsif ( $action eq "armar_liquidacion2")
		{
		    # -- --------------------------------------
            # -- buscar : Acción de Selección de la operación a preliquidar
            # -- --------------------------------------
			
			my $tempform = Std::Template->new();
			$tempform->setruta($Ope::Config::formvisualprefinal);
			$tempform->setheaderhtml(0);

			$Std::Config::debugging_digikol->ShowOnDebug('Estoy en ShowPLFinal <br>');
			### Cargo los datos de la preliquidacion cabecera.
			my $obj_pl	= Tango::Preliquidacion->new($conexionbd->conexion(),$nro_input);
			### Cargo  los datos de la operación
			my $operacion	= Ope::Operacion->new($obj_pl->{'CONEXION'},
												$obj_pl->getProperty('id_operacion'));
			my $obj_buque	= Ope::Buque->new($conexionbd->conexion(),$operacion->getProperty('id_buque'));
			### Cargo en el arreglo puertos todos los que visitó el buque
			my $reg_puerto = $operacion->GetDatosParada('', $obj_pl->getProperty('parada_preliq'));
			##(my $arreglopuertos, my $cantpuertos, my $txt_errores ) = $operacion->GetDatosPuertosOperacion('', 'FECHA');
			
			my $camposform;
			my $validaciones="";
			my $txt_errores="";
			my $plancuentaaux;		 
			## Seteo campos del form encabezado preliquidación
			
			## Valido que sea una operación con puerto real
			
			if ($reg_puerto->{'entrada_real'} and $reg_puerto->{'salida_real'})
			{
			
				$camposform->{'id_preliquidacion'}		= $obj_pl->getProperty('id_preliquidacion');
				$camposform->{'fecha_preliquidacion'}	= $obj_pl->getProperty('fecha_preliquidacion');
				my $cliente_aux = Ope::Cliente->new($conexionbd->conexion(), 
													$obj_pl->getProperty('id_sucursal'), 
													$obj_pl->getProperty('id_cliente'));
				$camposform->{'cliente'}				= $cliente_aux->getProperty('descripcion');
				$camposform->{'cotizacion'}				= $obj_pl->getProperty('cotizacion');
				$camposform->{'buque'}					= $obj_buque->getProperty('nombre');
				$camposform->{'puerto'}					= $reg_puerto->{'desc_puerto'};
				$camposform->{'fechas'}					= $reg_puerto->{'entrada_real'} . '/' . $reg_puerto->{'salida_real'};
				$camposform->{'comment_cliente'}		= $obj_pl->getProperty('comment_cliente');
				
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
				
				if ($forminput->getfield('cantidad_items') > $Ope::Config::cant_max_items->{$obj_pl->getProperty('id_sucursal')}){
					$txt_errores .= "Atención, el número de items sobrepasa el máximo de ".$Ope::Config::cant_max_items->{$obj_pl->getProperty('id_sucursal')}." que pueden utilizarce para generar un pedido en esta sucursal.";
				}
				
				$camposform->{'txt_errores'}	= $txt_errores;

				
				##$camposform->{'tabla_puertos'}			= &armoTablaPuertosPreliq($arreglopuertos, $cantpuertos);
				##    $txt_listado	.= $arreglopuertos->[$x_puertos]{'puerto'}      . $sep_campo;

				my $v_combo_items		= &armoComboItemsPreliq();
 
 				#==== Detalle de la Columna id_item
				my $cantidad_items = Std::HTMLObject->new();
				$cantidad_items->setproperty('tipo','hidden');
				$cantidad_items->setproperty('name','cantidad_items');
				$cantidad_items->setproperty('value',$forminput->getfield('cantidad_items'));
				my $atributos=undef;
				$cantidad_items->setproperty('atributos',$atributos);
				
				
				$camposform->{'combo_items'}	= $v_combo_items->gethtml('N', '', '', '', 'numeric');
				$camposform->{'tabla_items'}	= $cantidad_items->gethtml();
			
				#==== Boton Subir
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','button');
				$campoaux->setproperty('name','boton_subir');
				$campoaux->setproperty('value','Subir');
				my $atributos = undef;		    
				$atributos->{'onclick'} ='moveUpList(document.visualprefinal.tabla_items); ';
				$campoaux->setproperty('atributos',$atributos);
				$camposform->{'boton_subir'} 	= $campoaux->gethtml();
							
				#==== Boton bajar
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','button');
				$campoaux->setproperty('name','boton_bajar');
				$campoaux->setproperty('value','Bajar');
				$atributos->{'onclick'} ='moveDownList(document.visualprefinal.tabla_items); ';
				$campoaux->setproperty('atributos',$atributos);
				$camposform->{'boton_bajar'} 	= $campoaux->gethtml();
				
				#==== Boton top
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','button');
				$campoaux->setproperty('name','boton_top');
				$campoaux->setproperty('value','Arriba');
				$atributos->{'onclick'} ='moveArriba(document.visualprefinal.tabla_items); ';
				$campoaux->setproperty('atributos',$atributos);
				$camposform->{'boton_top'} 	= $campoaux->gethtml();
				
				#==== Boton bottom
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','button');
				$campoaux->setproperty('name','boton_bottom');
				$campoaux->setproperty('value','Abajo');
				$atributos->{'onclick'} ='moveAbajo(document.visualprefinal.tabla_items); ';
				$campoaux->setproperty('atributos',$atributos);
				$camposform->{'boton_bottom'} 	= $campoaux->gethtml();
	
			
			
				my $campoaux = Std::HTMLObject->new();
				$campoaux->setproperty('tipo','submit');
				$campoaux->setproperty('name','boton');
				$atributos = undef;	
				$atributos->{'onclick'} ='selectAllOptions(document.visualprefinal.tabla_items); ';
				$campoaux->setproperty('atributos',$atributos);
				$campoaux->setproperty('value','Guardar');
				
				$camposform->{'boton'} 	= &armoboton("Volver", 'BACK') . ' ' .$campoaux->gethtml() ;

				$camposform->{'action_form'}	= $Ope::Config::cgigenerarpedidos . "?action=guardarOrden&nro=" . $obj_pl->getProperty('id_preliquidacion');

				$tempform->setcampos($camposform);
				$pantalla = $tempform->parsear();
			}else{
				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la grabacion de las líneas:<br><br>" 
								. "Es una preliquidación con anterior al módulo de pedidos- No puede generarse el pedido de Venta"
								. "<br>Para Volver a la Operación <a href=\"" . $Ope::Config::cgicotizar .
								"?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a>";
			}
			
	
	} 
	elsif ( $action eq "guardarOrden") {
		
		
			my $errores="";		
			my $nro_pedido = "";
			my $obj_pl			= Tango::Preliquidacion->new($conexionbd->conexion(),$nro_input);
			my $cliente_aux		= Ope::Cliente->new($obj_pl->{'CONEXION'},	$obj_pl->getProperty('id_sucursal'), $obj_pl->getProperty('id_cliente'));
			my $operacion		= Ope::Operacion->new($obj_pl->{'CONEXION'},$obj_pl->getProperty('id_operacion'));			
			
			my $buque_aux		= Ope::Buque->new($obj_pl->{'CONEXION'},	$operacion->getProperty('id_buque'));
			my $sucursal_aux	= Ope::Sucursal->new($obj_pl->{'CONEXION'},	$obj_pl->getProperty('id_sucursal'));
			my $obj_ped 		= Tango::PED->new($obj_pl->{'CONEXION'});
			$obj_ped->setProperty('id_sucursal', 		$sucursal_aux->getProperty('id_sucursal'));
			$obj_ped->setProperty('sucursal_dblink', 	$sucursal_aux->getProperty('dblink'));
			$obj_ped->setProperty('id_company', 	$sucursal_aux->getProperty('id_company'));
			
			$Std::Config::debugging_digikol->ShowOnDebug('GENERAR PED VTA -- ID SUCURSAL CAB : ' . 
									$obj_ped->getProperty('id_sucursal') .  "<br>");
			$Std::Config::debugging_digikol->ShowOnDebug('GENERAR PED VTA -- COD_CLIENT CAB : ' . 
									$cliente_aux->getProperty('codigo_cliente') .  "<br>");						
			# 1 Recorrer los registros del combo, en el campo 
			#			tabla_items separados por comas aparecen todos los campos del select
			# 2 Ver de recuperar el Monto 
			# 3 
			#my $linea_liq = 0;
			
			if ($forminput->getfield('cantidad_items') > $Ope::Config::cant_max_items->{$obj_pl->getProperty('id_sucursal')}){
				$errores = "La cantidad de items sobrepasa el máximo de ".$Ope::Config::cant_max_items->{$obj_pl->getProperty('id_sucursal')}." que pueden utilizarce para generar un pedido en esta sucursal.";
			}
			if (!$errores) {
				my @d_item = split(',', $forminput->getfield('tabla_items'));
				#my $elements= @d_item;
				#$Std::Config::debugging_digikol->ShowOnDebug('d_items....' . $elements );
				#$Std::Config::debugging_digikol->ShowOnDebug('d_items....' . $forminput->getfield('tabla_items') );
				foreach my $val (@d_item) {
					$Std::Config::debugging_digikol->ShowOnDebug(' + recorrer '
											. $val
											. '<br>');
					my @d_ids = split('_', $val);
					$errores .= $obj_ped->addLine(	
														$d_ids[1], # item
														$d_ids[3], # desc_item_liq
														$d_ids[4], # id_sucursal_item
														$d_ids[5], # monto
														##$linea_liq++,
														);
			
				}
				
				$Std::Config::debugging_digikol->ShowOnDebug('ope_generarpedidos.cgi --> Errores : ' . $errores . ' <br>');
				if (!$errores) {
						
						$obj_ped->setProperty('COD_CLIENT', $cliente_aux->getProperty('codigo_cliente'));
						$obj_ped->setProperty('ID_GVA01', $cliente_aux->getProperty('ID_GVA01'));
						$obj_ped->setProperty('ID_GVA14', $cliente_aux->getProperty('codigo'));
						$obj_ped->setProperty('COTIZ', 		$obj_pl->getProperty('cotizacion'));
						$obj_ped->setProperty('LEYENDA_1', 	$operacion->getProperty('nro_ext_operacion'));
						$obj_ped->setProperty('LEYENDA_5', 	$buque_aux->getProperty('nombre'));
						my $arreglo_parada = "";
						if ( $obj_pl->getProperty('parada_preliq'))
						{
							$arreglo_parada = $operacion->GetDatosParada('',$obj_pl->getProperty('parada_preliq'));
							$obj_ped->setProperty('LEYENDA_2', $arreglo_parada->{'desc_puerto_gral'});
							$obj_ped->setProperty('LEYENDA_3',    $arreglo_parada->{'entrada_real'}
																. ' / '
																. $arreglo_parada->{'salida_real'});
						}
						if ( $obj_ped->getProperty('id_sucursal') eq 7 or $obj_ped->getProperty('id_sucursal') eq 8 or $obj_ped->getProperty('id_sucursal') eq 10 ) ## ES NAVI
							{	
								$Std::Config::debugging_digikol->ShowOnDebug('ope_generarpedidos.cgi --> leyenda4 : ' . $obj_pl->getProperty('nombre_depto') . ' <br>');
								$obj_ped->setProperty('LEYENDA_4', 	$obj_pl->getProperty('nombre_depto'));
								$obj_ped->setProperty('NRO_OC_COMP', $obj_pl->getProperty('id_depto_cli') );
								if ( $arreglo_parada->{'cod_puerto_tango'})
									{
											$obj_ped->setProperty('COD_VENDED', $arreglo_parada->{'cod_puerto_tango'});
											}
							}
						else {
							$obj_ped->setProperty('LEYENDA_4', 	$obj_pl->getProperty('comment_cliente'));
						}
						$obj_ped->setProperty('COD_CLASIF', $operacion->getProperty('nro_ext_operacion'));
						$obj_ped->setProperty('ID_DIRECCION_ENTREGA', $cliente_aux->getProperty('id_direccion_entrega'));
						### Ingreso el depto del cliente!. Ingreso código porque las descripciones son muy largas para este campo.
						$obj_ped->setProperty('NRO_OC_COMP', $obj_pl->getProperty('id_depto_cli') );	
						my $cod_gva81 = $obj_ped->existeOperacion();
						
						if ( !$cod_gva81)
						{
							$errores .= "El código de clasificación no existe en la base de Tango. Darlo de alta primero!. <br>";
						} else {
							$obj_ped->setProperty('ID_GVA81', $cod_gva81);
						}
						
						if ( !$obj_ped->getProperty('ID_GVA01'))
						{
							$errores .= "El cliente no tiene Cond de Venta en la base de Tango. Darlo de alta primero!. <br>";
						} 
		
						if ( !$errores)
						{
							($nro_pedido, $errores ) = $obj_ped->insert($obj_pl->getProperty('id_preliquidacion'), $obj_pl->getProperty('parada_preliq'));
						}
						if ($errores eq "existe"){
							$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Ya existe un pedido creado para esta preliquidacion (Pedido nro ".$nro_pedido.").<br><br>";
							$pantalla .="<br><br><br> Para ver el pedido ".$nro_pedido." en la la Operación  <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a>";
							$pantalla .="<br><br><br> Para ir a LIQUIDAR OPERACIONES  <a href=\"" . $Ope::Config::cgiliquidaroperacion . "?id_operacion=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a>";	
							
						}elsif ($errores) {
							$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la grabacion de las líneas:<br><br>" . $errores;
								#$pantalla .= "<br><br>Para visualizarla <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a>";
								#$pantalla .= "<br>Para eliminarla <a href=\"" . $Ope::Config::cgicotizar . "?action=delete&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a></span>";
						} else {
							$pantalla  = "El Pedido de Venta " . $nro_pedido . " ha sido generado.<br>";
							$pantalla .="<br><br><br> Para volver a la Operación  <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a>";
							$pantalla .="<br><br><br> Para ir a LIQUIDAR OPERACIONES  <a href=\"" . $Ope::Config::cgiliquidaroperacion . "?id_operacion=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a>";

						}	
				} else { 
						$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . 
										"\">Se han producido los siguientes errores durante la grabacion de las líneas:<br><br>" . $errores;
						$pantalla .="<br> Para volver a la Operación  <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a>";				
										
				}
			}else{
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . 
									"\">Se han producido los siguientes errores durante la grabacion de las líneas:<br><br>" . $errores;
					$pantalla .="<br> Para volver a la Operación  <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a>";				
									
			}
			
	} 
	elsif ( $action eq "cancelar_pedido") {
			my $errores="";
			my $obj_pl			= Tango::Preliquidacion->new($conexionbd->conexion(),$nro_input);
			my $operacionaux	= Ope::Operacion->new($obj_pl->{'CONEXION'},$obj_pl->getProperty('id_operacion'));
			# Primero me fijo que no tenga ninguna factura asociada

			# Luego cancelo el pedido de Venta.	
			$errores .= $obj_pl->CancelarPedidoVenta();
			if ($errores) {
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la grabacion de las líneas:<br><br>" . $errores;
				#$pantalla .= "<br><br>Para visualizarla <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a>";
				#$pantalla .= "<br>Para eliminarla <a href=\"" . $Ope::Config::cgicotizar . "?action=delete&id=" . $cotizacion->getProperty('id_operacion') . "\">Click Aquí</a></span>";
			} else {
				$pantalla = "El pedido de Venta se ha cancelado con éxito .<br>" .  
				"<br>Para Volver a la Operación <a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacionaux->getProperty('id_operacion') . "\">Click Aquí</a>";
			}	
			
	} else
		{ $pantalla = "Acción Inválida";}
		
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

sub armoComboItemsPreliq { 

	my $cantidad_items = $forminput->getfield('cantidad_items');
	
	my $combotipo= Std::ComboOpciones->new('tabla_items', '', '', 'multiple', 25);
	
	my $orden_impresion = 0;

    for (my $x_rec=0; $x_rec<$cantidad_items; $x_rec++)
	{ 	
		my $id_item			= $forminput->getfield('h_id_item_' . $x_rec);
		my $parada			= $forminput->getfield('h_parada_' . $x_rec);		
		# my $desc_puerto		= $forminput->getfield('h_desc_puerto_' . $x_rec);		
		my $desc_item		= $forminput->getfield('desc_item_' . $x_rec);
		$orden_impresion	= $forminput->getfield('h_orden_impresion_' . $x_rec);
		my $id_sucursal_item = $forminput->getfield('h_id_sucursal_item_' . $x_rec);
		my $importe_x_item	= $forminput->getfield('h_importe_x_item_' . $x_rec);
				
		$combotipo->addopcion(	$orden_impresion	 . '_' . 
								$id_item 			. '_' . 
								$parada 			. '_' . 
								$desc_item 			. '_' .
								$id_sucursal_item 	. '_' .
								$importe_x_item
								,
								$desc_item );
					#. "(" . $desc_puerto . ")  -  " . 	$importe_x_item);
	}
		
	return $combotipo;
}

sub armoTablaPuertosPreliq { 
	my $arreglopuertos = shift;
	my $cantpuertos	= shift;

	my $listado_html	="";
    my $validaciones	="";

    $listado_html .= "<table border=1 cellpadding=1 cellspacing=1 width = \"99%\">\n";
	#==== Header de la Columna Rubro
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_puerto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Puerto');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna SubRubro
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','fechas');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	for (my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
	 {
        $listado_html .= "<tr>\n";
		
		#==== Detalle de la Columna Puerto
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','puerto_' . $x_puertos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arreglopuertos->[$x_puertos]{'puerto'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
		#==== Detalle de la Columna Rubro
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fechas_' . $x_puertos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arreglopuertos->[$x_puertos]{'entrada_real'} . '/' . $arreglopuertos->[$x_puertos]{'salida_real'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		$listado_html .= "</tr>\n";
		
	}	
	$listado_html .= "</table>\n";
	
	return $listado_html;
} 

sub armoTablaItemsPreliq { 

	my $arregloitemsliquidacion = shift;
	my $cantitemsliquidacion = shift;
	my $operacion	= shift;
	my $action		= shift;
 	
   $Std::Config::debugging_digikol->ShowOnDebug(' + armoTablaItemsPreliq  '. '<br>');

	my $listado_html	="";
    my $validaciones	="";
	my $errores			="";
	
	#==== Detalle de la Columna id_item
	my $cantidad_items = Std::HTMLObject->new();
	$cantidad_items->setproperty('tipo','hidden');
	$cantidad_items->setproperty('name','cantidad_items');
	$cantidad_items->setproperty('value',$cantitemsliquidacion);
	my $atributos=undef;
	$cantidad_items->setproperty('atributos',$atributos);
	
    $listado_html .= $cantidad_items->gethtml() . "<table border=1 cellpadding=1 cellspacing=1 width = \"99%\">\n";
	#==== Header de la Columna Puerto
	#my $tag = Std::HTMLObject->new();
	#$tag->setproperty('tipo','celda');
	#$tag->setproperty('name','tit_puerto');
	#$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	#$tag->setproperty('content','Puerto');
	#my $atributos=undef;
	#$tag->setproperty('atributos',$atributos);
	#$listado_html.=$tag->gethtml();

	#==== Header de la Columna Item
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_item');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Item');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Monto Proforma
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_monto_proforma');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Monto Proforma');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Monto
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_monto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Monto');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();



    $Std::Config::debugging_digikol->ShowOnDebug(' - armoTablaItemsPreliq  ' . 
	                      ' Cant Item Liq ' . $cantitemsliquidacion. '<br>');
	
    for (my $x_rec=0; $x_rec<$cantitemsliquidacion; $x_rec++)
	{ 	
        $listado_html .= "<tr>\n";
		
	#	my $parada_rec = $operacion->GetDatosParada('', $arregloitemsliquidacion->[$x_rec]{'parada'});

		#==== Detalle de la Columna id_item
		my $h_id_item = Std::HTMLObject->new();
		$h_id_item->setproperty('tipo','hidden');
		$h_id_item->setproperty('name','h_id_item_' . $x_rec);
		$h_id_item->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$h_id_item->setproperty('value',$arregloitemsliquidacion->[$x_rec]{'id_item'});
		my $atributos=undef;
		$h_id_item->setproperty('atributos',$atributos);
		
		#==== Detalle de la Columna id_item
		
		my $h_orden_impresion = Std::HTMLObject->new();
		$h_orden_impresion->setproperty('tipo','hidden');
		$h_orden_impresion->setproperty('name','h_orden_impresion_' . $x_rec);
		$h_orden_impresion->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$h_orden_impresion->setproperty('value',$x_rec);
		my $atributos=undef;
		$h_orden_impresion->setproperty('atributos',$atributos);
		
		#==== Detalle de la Columna id_sucursal_item hidden
		my $h_id_sucursal_item = Std::HTMLObject->new();
		$h_id_sucursal_item->setproperty('tipo','hidden');
		$h_id_sucursal_item->setproperty('name','h_id_sucursal_item_' . $x_rec);
		$h_id_sucursal_item->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$h_id_sucursal_item->setproperty('value',$arregloitemsliquidacion->[$x_rec]{'id_sucursal_item'});
		my $atributos=undef;
		$h_id_sucursal_item->setproperty('atributos',$atributos);
		
				
        $listado_html .= "<td>\n";
		#==== Detalle de la Columna desc_item
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','text');
		$tag->setproperty('name','desc_item_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('value',$arregloitemsliquidacion->[$x_rec]{'desc_item'});
		my $atributos=undef;
		$atributos->{'size'}='60';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml() . "\n" . 
									$h_id_item->gethtml() . "\n" .
									$h_orden_impresion->gethtml() . "\n" .
									$h_id_sucursal_item->gethtml();
									
        $listado_html .= "</td>\n";
				
		#==== Detalle de la Columna desc_puerto
		my $h_importe_x_item = Std::HTMLObject->new();
		$h_importe_x_item->setproperty('tipo','hidden');
		$h_importe_x_item->setproperty('name','h_importe_x_item_' . $x_rec);
		$h_importe_x_item->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$h_importe_x_item->setproperty('value',$arregloitemsliquidacion->[$x_rec]{'importe_x_item'});
		my $atributos=undef;
		$h_importe_x_item->setproperty('atributos',$atributos);

		my $importe_proformado_item = $operacion->GetMontoProformadoxItem(
															$arregloitemsliquidacion->[$x_rec]{'id_sucursal_item'},
															$arregloitemsliquidacion->[$x_rec]{'id_item'});
		#==== Detalle de la Columna proforma x item
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe_proforma_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$importe_proformado_item);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		

		#==== Detalle de la Columna importe_x_item
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe_x_item_' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$arregloitemsliquidacion->[$x_rec]{'importe_x_item'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml(). $h_importe_x_item->gethtml();

	
		$listado_html .= "</tr>\n";		
	}	
	$listado_html .= "</table>\n";
	
    $Std::Config::debugging_digikol->ShowOnDebug(' - armoTablaItemsPreliq  '. '<br>');
	return $listado_html;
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
