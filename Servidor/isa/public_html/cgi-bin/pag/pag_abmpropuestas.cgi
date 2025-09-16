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
use Pag::Propuesta;
use Tango::Preliquidacion;
use Std::HTMLObject;
use Spreadsheet::WriteExcel;
use MIME::QuotedPrint;
use MIME::Base64;
use Date::Simple('date','today','ymd');

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="abm-propuestas";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 						= Std::Parametros->new();
my $action						= $param->getparam("action");
my $tipo_comp_provee_input		= $param->getparam("tipo_comp_provee");
my $tipo_input					= $param->getparam("tipo");
my $id_propuesta_input			= $param->getparam("id_propuesta");
my $t_comp_input				=  $param->getparam("t_comp");
my $n_comp_input				=  $param->getparam("n_comp");
my $cod_provee_input			=  $param->getparam("cod_provee");
my $id_sucursal_input			=  $param->getparam("id_sucursal");
##my $fecha_estimada_pago_input 	= $param->getparam("fecha_estimada_pago");



if (!($action))
	{$action = "select";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

# if ($forminput->getfield('fecha_estimada_pago'))
	# {$fecha_estimada_pago_input = $forminput->getfield('fecha_estimada_pago');}

my $txt_errores = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action, $forminput);
 $Std::Config::debugging_digikol->ShowOnDebug('Accion: ' . $action . '<br>');
 
&PresentoPantalla($action, $txt_errores);
	
exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";

	## Pantalla Inicial
	if ( $action eq "select")
	{
	
			my $tempform = Std::Template->new();

			$tempform->setruta($Seg::Config::baseabmgenerico);
			$tempform->setheaderhtml(0);
			
			my $propuesta_aux = Pag::Propuesta->new($conexionbd->conexion());

			my $camposform;
			my $validaciones="";
			my $txt_errores = "";
			
			$camposform->{'botonera'}= $propuesta_aux->getBotonera($permisos, 'INICIAL');
			$camposform->{'detalle_template'}= 'Por favor, Seleccione una opcion para continuar';
			$camposform->{'txt_errores'}	= $txt_errores;
			
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
	
	}
	# Pantalla Fecha
	elsif ($action eq "cargar-fecha")
		{
		
			my $tempform = Std::Template->new();

			$tempform->setruta($Pag::Config::formbasePropuesta);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
					
			my $propuesta_aux = Pag::Propuesta->new($conexionbd->conexion(), 1, $id_propuesta_input);


			if ( $propuesta_aux->getProperty('fecha_pago_estimada'))
			{
				$camposform->{'fecha_estimada_pago'} = $propuesta_aux->getProperty('fecha_pago_estimada');
			
			}else{
				#==== Campo Fecha Estimada Pago
				my $dia = today->day;
				my $mes = today->month;
				if (length($mes)  == 1) {$mes = "0$mes";}
				if (length($dia) == 1) {$dia = "0$dia";}

				my $fecha_est_pago 		= Std::Fecha->new($dia. '-' . $mes . '-' . today->year);
				
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','text');
				$campoaux->setproperty('name','fecha_estimada_pago');
				$campoaux->setproperty('value', $fecha_est_pago->getFecha());
				my $atributos=undef;
				$atributos->{'size'}='12';
				$atributos->{'maxlength'}='10';
				$campoaux->setproperty('atributos',$atributos);
				$campoaux->setproperty('validacion','fecha');
				$campoaux->setproperty('helper','calendario');
				$campoaux->setproperty('nulos','N');
				$validaciones.= $campoaux->getvalidacionsubmit();
				$camposform->{'fecha_estimada_pago'} = $campoaux->gethtml();
			}	
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Genero Propuesta');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			my $v_link = $Pag::Config::cgiabmpropuestas . "?action=filtros";
			if ( $id_propuesta_input)
			{
				$v_link .= "&id_propuesta=" . $id_propuesta_input;
			}	
						
			$camposform->{'action_form'}	= $v_link;
				
					
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
						
		}
	# Pantalla Filtros
	elsif ($action eq "filtros")
		{
		
			my $propuesta_aux = Pag::Propuesta->new($conexionbd->conexion(), 1, $id_propuesta_input);
			my $txt_errores	  = "";
			my $fecha_estimada_pago;
			my $result = ""; 
			
			if ( !$id_propuesta_input )
			{
				## Grabo tabla CPA04 con pendientes
				(my $propuesta, $txt_errores) = $propuesta_aux->existePropuesta($forminput->getfield('fecha_estimada_pago'));
				if ( !$propuesta){
					## Validar que no haya una propuesta para esa misma semana.
					$propuesta_aux->setProperty('id_sucursal', 			1);
					$fecha_estimada_pago = Std::Fecha->new($forminput->getfield('fecha_estimada_pago'));
					$propuesta_aux->setProperty('fecha_pago_estimada',	$fecha_estimada_pago->getFecha('DB'));
					$propuesta_aux->setProperty('id_usuario', 			$usuario->getcampo('id_usuario'));
					$propuesta_aux->setProperty('estado', 				'BORRADOR');
					$propuesta_aux->setProperty('habilitada', 			1);
					($id_propuesta_input, $result) = $propuesta_aux->insert();
					$txt_errores .= $result;
				}
			}	
			#my $txt_errores	  = $propuesta_aux->existePropuesta($forminput->getfield('fecha_estimada_pago'));
			if ($txt_errores) {
				$txt_errores = "<br>" . $txt_errores . "<br>" ;

				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\"><br>" . $txt_errores . "<br>" ;
				$pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			} 
			else {
				my $tempform = Std::Template->new();
				my $camposform;
				
				$tempform->setruta($Pag::Config::formfiltroscomppendgral);
				$tempform->setheaderhtml(0);
			
					
				my $validaciones="";
				
				#==== Proveedor de exclusiones
				my $v_combo_proveedores_exclu			= &ArmoComboProveedores('provee_exc', 1, '04');
				$camposform->{'provee_exc'}				= $v_combo_proveedores_exclu->gethtml('Y', '', 'value', 'asc');
				
				#==== Proveedor subagente local
				my $v_combo_proveedores_subal			= &ArmoComboProveedores('provee_subal', 1, '03');
				$camposform->{'provee_subal'}			= $v_combo_proveedores_subal->gethtml('Y', '', 'value', 'asc');
				
				#==== Proveedor del exterior
				my $v_combo_proveedores_ext	    		= &ArmoComboProveedores('provee_ext', 1, '05');
				$camposform->{'provee_ext'}				= $v_combo_proveedores_ext->gethtml('Y', '', 'value', 'asc');
				
				#==== Proveedor de administrativo
				my $v_combo_proveedores_adm 			= &ArmoComboProveedores('provee_adm', 1, '01');
				$camposform->{'provee_adm'}				= $v_combo_proveedores_adm->gethtml('Y', '', 'value', 'asc');
				
				#==== Proveedor de Operativos
				my $v_combo_proveedores_adm 			= &ArmoComboProveedores('provee_ope', 1, '02');
				$camposform->{'provee_ope'}				= $v_combo_proveedores_adm->gethtml('Y', '', 'value', 'asc');
				
				#==== Proveedor de subagentes exterior
				my $v_combo_proveedores_subae 			= &ArmoComboProveedores('provee_subae', 1, '06');
				$camposform->{'provee_subae'}			= $v_combo_proveedores_subae->gethtml('Y', '', 'value', 'asc');
				
				#==== Proveedor sin catalogar
				my $v_combo_proveedores_scat 			= &ArmoComboProveedores('provee_scat', 1, '07');
				$camposform->{'provee_scat'}			= $v_combo_proveedores_scat->gethtml('Y', '', 'value', 'asc');
				
				# Tipo de comprobantes
				my $v_combo_comps						= &ArmoComboComps('t_comps');
				$camposform->{'t_comps'}  				=  $v_combo_comps->gethtml('N', '', 'value', 'asc');
				
				# Estado de pago comprobante
				my $v_combo_estados						= &ArmoComboSeleccion('', 'estado_pago');
				$camposform->{'estado_pago'}  			=  $v_combo_estados->gethtml('Y');
				
				# Operacion
				my $operacionaux 						= Ope::Operacion->new($conexionbd->conexion());
				my $sucursal_aux						= Ope::Sucursal->new($conexionbd->conexion(), 1);
				my $v_combo_operacion					= $operacionaux->ArmoComboCodClasif('operacion', $sucursal_aux->getProperty('dblink'));
				$camposform->{'cod_clasif'}  			=  $v_combo_operacion->gethtml('Y');
				
				## Lote
				my $v_combo_lote						= $propuesta_aux->armoComboLotes();
				$camposform->{'id_lote'}  				=  $v_combo_lote->gethtml('Y');
				

				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','text');
				$campoaux->setproperty('name','provee');
				$campoaux->setproperty('value','');
				my $atributos=undef;
				$atributos->{'size'}='80';
				$atributos->{'maxlength'}='80';
				$campoaux->setproperty('validacion','uppercase');
				$campoaux->setproperty('atributos',$atributos);
				$camposform->{'provee'} 	= $campoaux->gethtml();
				
				$camposform->{'txt_errores'}	= $txt_errores;		

				$Std::Config::debugging_digikol->ShowOnDebug('Fecha pago en FILTROS --> ' .  $forminput->getfield('fecha_estimada_pago') .  " <br>");
				
				#==== Campo hidden fecha de pago estimada
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_fecha_pago');
				$tag->setproperty('value', $forminput->getfield('fecha_estimada_pago'));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);			

				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','submit');
				$campoaux->setproperty('name','boton');
				$campoaux->setproperty('value','Listar Comprobantes');
				$camposform->{'boton'} 	= $campoaux->gethtml() . " " . $tag->gethtml() ;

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
				
				my $v_link = $Pag::Config::cgiabmpropuestas . "?action=listar";
				$Std::Config::debugging_digikol->ShowOnDebug('Propuesta input  --> ' .  $id_propuesta_input .  " <br>");
				if ( $id_propuesta_input)
				{
					$v_link .= "&id_propuesta=" . $id_propuesta_input;
					}	
							
					$camposform->{'action_form'}	= $v_link;
							

					my $campoaux = Std::HTMLObject->new();
					$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
				# }	
			
				$tempform->setcampos($camposform);
				$pantalla = $tempform->parsear();
			}	
							
		}
	elsif 
	# Pantalla lista comprobantes.
	($action eq "listar")
		
	{
			
			my $tempform = Std::Template->new();
			$tempform->setruta($Pag::Config::formgenerar_presup);
			$tempform->setheaderhtml(0);
			
			my $cant_comprobantes = "";
			
			$Std::Config::debugging_digikol->ShowOnDebug('Fecha pago en LISTAR --> ' . 
										$forminput->getfield('hid_fecha_pago').  " <br>");
			
			
			my ($resultado, $cant_comprobantes) =&listoComprobantesPendientes($id_propuesta_input, $forminput);
			
			
			
			my $camposform;
			#==== Texto de Errores
			$camposform->{'txt_errores'}	= "";
			my $validaciones = "";
			
			
							
			$camposform->{'LISTADO_GENERICO'} =$resultado;
			
			$Std::Config::debugging_digikol->ShowOnDebug('Fecha pago en LISTAR  2 --> ' . 
										$forminput->getfield('hid_fecha_pago').  " <br>");
										
			#==== Total usd
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','total_usd');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'total_usd'} = $campoaux->gethtml();							
			
			#==== Campo hidden fecha de pago estimada
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','hform2_fecha_pago');
			$tag->setproperty('value', $forminput->getfield('hid_fecha_pago'));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);		
			$camposform->{'hidden'} 	=  ' ' . $tag->gethtml();	

		   #==== Campo hidden cant_comprobantes
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','hform2_cant_comprobantes');
			$tag->setproperty('value', $cant_comprobantes);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);		
			$camposform->{'hidden'} 	=  ' ' . $tag->gethtml();			


			my $txt_java.="\n<SCRIPT>\n";
			$txt_java.="  <!--\n";	
			$txt_java.=" function SetLoteByRow(cant_comprobantes){";
			$txt_java.=" for (var i = 0; i <= cant_comprobantes; i++) { ";
			$txt_java.="     document.getElementById(\"selectlote_\" + i).value = document.getElementById(\"cb_lotesgral\").value";
			$txt_java.=" 	} ";
			$txt_java.="	}\n";
			$txt_java.=" function SetPagoByRow(cant_comprobantes){ ";
			$txt_java.="	for (var i = 0; i <= cant_comprobantes; i++) {";
			$txt_java.=" 	document.getElementById(\"selectcomp_\" + i).value = 'P'";
			$txt_java.="	}";
			$txt_java.="}\n";

			$txt_java.=" function SetNoPagoByRow(cant_comprobantes){ ";
			$txt_java.="	for (var i = 0; i <= cant_comprobantes; i++) {";
			$txt_java.=" 	document.getElementById(\"selectcomp_\" + i).value = 'N'";
			$txt_java.="	}";
			$txt_java.="}\n";

			$txt_java.="  function SetNoAnalizarByRow(cant_comprobantes){ ";
			$txt_java.="	for (var i = 0; i <= cant_comprobantes; i++) { ";
			$txt_java.="    document.getElementById(\"selectcomp_\" + i).value = 'S'";
			$txt_java.="	}";
			$txt_java.="}\n";
			$txt_java.="	//-->\n";
			$txt_java.="</SCRIPT> \n";
			
			#==== Boton Submit
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Guardar');
			##$atributos->{'onchange'} ='SetLoteByRow(' . $cant_comprobantes . '); ';
			my $b_volver = "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			$camposform->{'boton'} 	=  $campoaux->gethtml() 
									 . ' ' .  $b_volver
									 . $txt_java ;
				
			my $v_combo_lote 	= Std::ComboTabla->new($conexionbd->conexion(),
							'cb_lotesgral', 'isa_propuesta_lotes WHERE id_propuesta = ' . 
												$id_propuesta_input , 'id_lote',
												'desc_lote', '','','', '','', 'SetLoteByRow(' . $cant_comprobantes . '); ');
					
			$camposform->{'cb_lotesgral'}  = $v_combo_lote->gethtml('Y');
			
				
			#==== Boton Check
			my $atributos=undef;
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','button');
			$campoaux->setproperty('name','boton_check');
			$campoaux->setproperty('value','Pagar');
			##$atributos->{'onclick'} ='checkAll(document.generar_presup.selectcomp); ';
			$atributos->{'onclick'} ='SetPagoByRow(' . $cant_comprobantes . '); ';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'boton_check'} 	= $campoaux->gethtml();
				
			#==== Boton Unckeck
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','button');
			$campoaux->setproperty('name','boton_uncheck');
			$campoaux->setproperty('value','No Pagar');
			$atributos->{'onclick'} ='SetNoPagoByRow(' . $cant_comprobantes . '); ';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'boton_uncheck'} 	= $campoaux->gethtml();
			
			#==== Boton Unckeck
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','button');
			$campoaux->setproperty('name','noanalizar');
			$campoaux->setproperty('value','No Analizar');
			$atributos->{'onclick'} ='SetNoAnalizarByRow(' . $cant_comprobantes . '); ';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'noanalizar'} 	= $campoaux->gethtml();
			
			

			my $v_link = $Pag::Config::cgiabmpropuestas . "?action=guardar";
			if ( $id_propuesta_input)
			{
				$v_link .= "&id_propuesta=" . $id_propuesta_input;
			}	
						
			$camposform->{'action_form'}	= $v_link;
			
								
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
					
			
	}elsif ($action eq "mostrarBorrador")
		{
		
			my $tempform = Std::Template->new();
			$tempform->setruta($Pag::Config::formgenerar_presup2);
			$tempform->setheaderhtml(0);
			
			$Std::Config::debugging_digikol->ShowOnDebug('Mostrar Borrador : hid2_fecha_pago hidden --> ' 
				                                          .  $forminput->getfield('hform2_fecha_pago').  " <br>");
			my $camposform;
			my $propuesta_aux;
			
			my $resultado =&procesoSeleccion();	
			
			#==== Texto de Errores
			$camposform->{'txt_errores'}	= $txt_errores;
			my $validaciones = "";
			
			my $fecha_est_pago 	= "";
			if ( $id_propuesta_input )
			{
				## Muestro fecha de pago 
				$propuesta_aux = Pag::Propuesta->new($conexionbd->conexion(), $id_propuesta_input);
				
				$Std::Config::debugging_digikol->ShowOnDebug('Mostrar Borrador : fecha_pago_estimada de la propuesta --> ' .  $propuesta_aux->getProperty('fecha_pago_estimada').  " <br>");
				
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','celda');
				$campoaux->setproperty('name','fecha_estimada_pago');
				$campoaux->setproperty('content', $propuesta_aux->getProperty('fecha_pago_estimada'));
				my $atributos=undef;
				$atributos->{'size'}='12';
				$atributos->{'maxlength'}='10';
				$campoaux->setproperty('atributos',$atributos);
				$camposform->{'fecha_estimada_pago'} =  $campoaux->gethtml() ;
				
				$camposform->{'hidden'} 	=  "" ;
						

			}else
			{	
				

				$fecha_est_pago = Std::Fecha->new($forminput->getfield('hform2_fecha_pago'));
				
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','celda');
				$campoaux->setproperty('name','fecha_estimada_pago');
				$campoaux->setproperty('content', $fecha_est_pago->getFecha());
				my $atributos=undef;
				$atributos->{'size'}='12';
				$atributos->{'maxlength'}='10';
				$campoaux->setproperty('atributos',$atributos);
				$camposform->{'fecha_estimada_pago'} = $campoaux->gethtml();
				
				#==== Campo hidden fecha de pago estimada
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hform3_fecha_pago');
				$tag->setproperty('value', $forminput->getfield('hform2_fecha_pago'));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);		
				$camposform->{'hidden'} 	=  ' ' . $tag->gethtml();
			}	
			

			
			$camposform->{'COMPROBANTES_ELEGIDOS'} =$resultado;
			
						
			#==== Boton Submit
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Guardar');
			my $b_volver = "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			$camposform->{'boton'} 	= $campoaux->gethtml() . '	' .  $b_volver;
					
			my $v_link = $Pag::Config::cgiabmpropuestas . "?action=guardar";
			if ( $id_propuesta_input)
			{
				$v_link .= "&id_propuesta=" . $id_propuesta_input;
			}	
						
			$camposform->{'action_form'}	= $v_link;
			
											
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
	} 
	# Pantalla consulta
	elsif ($action eq "consulta")
		{
		
			my $tempform = Std::Template->new();
			$tempform->setruta($Seg::Config::baseabmgenerico);
			$tempform->setheaderhtml(0);
			
			my $camposform;
			
			
			my $propuesta_aux = Pag::Propuesta->new($conexionbd->conexion());
			
			#==== Texto de Errores
			$camposform->{'txt_errores'}	= $txt_errores;
			my $validaciones = "";
			
			$camposform->{'detalle_template'} 	=&consultoPropuestas;
			$camposform->{'botonera'}		= $propuesta_aux->getBotonera($permisos, 'INICIAL');			
			
			
								
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
	} 
	#Pantalla de Vista de la propuesta
	elsif ($action eq "view")
		{
		
			my $tempform = Std::Template->new();
			$tempform->setruta($Pag::Config::formconsulta);
			$tempform->setheaderhtml(0);
			
			my $camposform;
			
			my $propuesta_aux = Pag::Propuesta->new($conexionbd->conexion(), 1, $id_propuesta_input);
			
			##my $cant_comprobantes = $propuesta_aux->getCantComprobantes();
			
			## Campo link
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkview');
			$linktag->setproperty('href', $Pag::Config::cgiabmpropuestas . 
											"?action=view&tipo_comp_provee=P&id_propuesta=" . $propuesta_aux->getProperty('id_propuesta'));
			$linktag->setproperty('content', 'Ver Pagos');
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);
			$camposform->{'b_p'} 	= $linktag->gethtml();	
				
			## Campo link
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkview');
			$linktag->setproperty('href', $Pag::Config::cgiabmpropuestas . 
											"?action=view&tipo_comp_provee=N&id_propuesta=" . $propuesta_aux->getProperty('id_propuesta'));
			$linktag->setproperty('content', 'Ver No Pagados');
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);
			$camposform->{'b_np'} 	= $linktag->gethtml();	
			
			## Campo link
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkview');
			$linktag->setproperty('href', $Pag::Config::cgiabmpropuestas . 
											"?action=view&tipo_comp_provee=S&id_propuesta=" . $propuesta_aux->getProperty('id_propuesta'));
			$linktag->setproperty('content', 'Ver Sin Analizar');
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);
			$camposform->{'noa'} 	= $linktag->gethtml();	
					
			#==== Texto de Errores
			$camposform->{'txt_errores'}			= $txt_errores;
			my $validaciones = "";
			$camposform->{'txt_botonera'} 			= $propuesta_aux->getBotonera($permisos, 'FULL');
			
			$camposform->{'id_propuesta'} 			=	$propuesta_aux->getProperty('id_propuesta');
			$camposform->{'fecha_pago_estimada'} 	=	$propuesta_aux->getProperty('fecha_pago_estimada');
			$camposform->{'semana'} 				=	$propuesta_aux->getProperty('semana');
			$camposform->{'fecha_creacion'} 		=	$propuesta_aux->getProperty('fecha_creacion');
			$camposform->{'id_usuario'} 			=	$propuesta_aux->getProperty('id_usuario');
			$camposform->{'estado'} 				=	$propuesta_aux->getProperty('estado');
			
			$camposform->{'detalle'} =  &listoDetallePropuesta ( $propuesta_aux , $tipo_comp_provee_input);
			
			##$camposform->{'detalle'}				= 	$propuesta_aux->getTablaDetalle();
			
				
			
			
			#==== Boton Submit
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Cerrar');
			$camposform->{'boton'} 	= $campoaux->gethtml() ;
					
			if ( $propuesta_aux->getProperty('estado') ne 'FINAL')
			{
				$camposform->{'action_form'}	= $Pag::Config::cgiabmpropuestas . "?action=cerrar&id_propuesta=" 
															. $propuesta_aux->getProperty('id_propuesta') 
															. "&id_sucursal=" . $propuesta_aux->getProperty('id_sucursal');
			} else {
				$camposform->{'boton'} 	= "";
			
			}
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		
	}
	#Pantalla que guarda la propuesta.
	elsif ($action eq "guardar")
		{
		
			my $tempform = Std::Template->new();
			my $txt_errores = "";

			$tempform->setruta($Seg::Config::baseabmgenerico);
			$tempform->setheaderhtml(0);
			
			
			my $camposform;
			my $botonera = 'FULL';
			
			$Std::Config::debugging_digikol->ShowOnDebug('En GUARDAR : hid2_fecha_pago hidden --> ' 
				                                          .  $forminput->getfield('hform2_fecha_pago').  " <br>");
			
			my $propuesta_aux = Pag::Propuesta->new($conexionbd->conexion(), 1, $id_propuesta_input);
			
			
			
			if ($txt_errores) {
				$txt_errores = "<br>" . $txt_errores . "<br>" ;

				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\"><br>" . $txt_errores . "<br>" ;
				$pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			} else {
						
				my $v_cantcomp = $forminput->getfield('hform2_cant_comprobantes');
				$Std::Config::debugging_digikol->ShowOnDebug('Cantidad de comprobantes: ' .  $v_cantcomp .  " <br>");
	
				my $estado_pago_comp = "";
				for ( my $x_registro=0; $x_registro< $v_cantcomp; $x_registro++ ) {
					
					$Std::Config::debugging_digikol->ShowOnDebug('T_COMP: ' .  $forminput->getfield('hid_t_comp_' . $x_registro) .  " <br>");
					$Std::Config::debugging_digikol->ShowOnDebug('N_COMP: ' .  $forminput->getfield('hid_n_comp_' . $x_registro) .  " <br>");
					$Std::Config::debugging_digikol->ShowOnDebug('COD_PROVEE: ' .  $forminput->getfield('hid_cod_provee_' . $x_registro) .  " <br>");
					$Std::Config::debugging_digikol->ShowOnDebug('ESTADO PAGO: ' .  $forminput->getfield('selectcomp_' . $x_registro) .  " <br>");
					$Std::Config::debugging_digikol->ShowOnDebug('Lote: ' .  $forminput->getfield('selectlote_' . $x_registro) .  " <br>");
					
					$Std::Config::debugging_digikol->ShowOnDebug('Estado Pago: ' . $estado_pago_comp  .  " <br>");	
					$propuesta_aux->addLine(
							  $forminput->getfield('hid_t_comp_' 			. $x_registro) 
							, $forminput->getfield('hid_n_comp_' 			. $x_registro) 
							, $forminput->getfield('hid_cod_provee_'		. $x_registro)
							, $forminput->getfield('selectcomp_' . $x_registro) 
							, $forminput->getfield('selectlote_' . $x_registro) );
							
				} # fin for comprobantes

				
				
				## Existe la propuesta
				$Std::Config::debugging_digikol->ShowOnDebug('Actualiza esta : ' .  $id_propuesta_input .  " <br>");
					
				$txt_errores = $propuesta_aux->updateDetalle(); 
					
				$Std::Config::debugging_digikol->ShowOnDebug('Actualizó <br>');
				if ($txt_errores) { 
						$txt_errores ="<br>La Propuesta no pudo ser modificada por los siguientes errores<br>" .$txt_errores ;
									
				}else{							
						$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Propuesta " . $id_propuesta_input 
											. " Modificada ! <br><br>" ;
					}
					
			}			
			
			$camposform->{'botonera'}			= $propuesta_aux->getBotonera($permisos, $botonera);
			$camposform->{'detalle_template'}	= $pantalla;
			$camposform->{'txt_errores'}		= $txt_errores;
			
							
			##$camposform->{'action_form'}	= $Pag::Config::cgiabmpropuestas . "?action=guardar";
								
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
	}
	#Pantalla que guarda la propuesta.
	elsif ($action eq "cerrar")
		{
		
			my $tempform = Std::Template->new();

			$tempform->setruta($Seg::Config::baseabmgenerico);
			$tempform->setheaderhtml(0);
			
			my $camposform;
			
			my $propuesta_aux = Pag::Propuesta->new($conexionbd->conexion(), $id_sucursal_input, 
												$id_propuesta_input);
			
			
			if ($txt_errores) {
				$txt_errores = "<br>" . $txt_errores . "<br>" ;

				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\"><br>" . $txt_errores . "<br>" ;
				$pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			} else {
						
				$propuesta_aux->setProperty('estado', 	'FINAL');
							
				$txt_errores = $propuesta_aux->update(); 
				
				if ( $txt_errores) { 
						$txt_errores ="<br>La Propuesta no pudo cambiar de estado por los siguientes errores<br>" .
											$txt_errores ;
									
				}else{							
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Propuesta Cerrada ! <br><br>" ;
					
				}					
			}			
			
			$camposform->{'botonera'}			= $propuesta_aux->getBotonera($permisos, 'FULL');
			$camposform->{'detalle_template'}	= $pantalla;
			$camposform->{'txt_errores'}		= $txt_errores;
			
								
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
	}
	#Pantalla que borra la propuesta.
	elsif ($action eq "delete")
		{
		
			my $tempform = Std::Template->new();
			$tempform->setruta($Seg::Config::baseabmgenerico);
			$tempform->setheaderhtml(0);
			
			my $camposform;
			my $txt_errores = "";
			my $propuesta_aux = Pag::Propuesta->new($conexionbd->conexion(), 1, $id_propuesta_input);
			
			if ( $propuesta_aux->getProperty('ESTADO') eq "FINAL")
			{
				$txt_errores = "<br> La propuesta no puede borrarse porque está en su versión FINAL. <br>" ;
			}	
			if ($txt_errores) {
				$txt_errores = "<br>" . $txt_errores . "<br>" ;

				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\"><br>" . $txt_errores . "<br>" ;
				$pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			} else {
						
				$Std::Config::debugging_digikol->ShowOnDebug('Borro la propuesta : ' . $propuesta_aux->getProperty('id_propuesta') . " --- "  . '<br>');
				
				$txt_errores = $propuesta_aux->delete();
								
				if ( $txt_errores) { 
						$txt_errores ="<br>La Propuesta no pudo ser creada por los siguientes errores<br>" .$txt_errores ;
									
				}else{							
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Propuesta " .  $propuesta_aux->getProperty('id_propuesta') . "  ha sido Borrada ! <br><br>" ;
					
				}					
			}			
			
			$camposform->{'botonera'}			= $propuesta_aux->getBotonera($permisos, 'INICIAL');
			$camposform->{'detalle_template'}	= $pantalla;
			$camposform->{'txt_errores'}		= "";
			
							
											
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
	}
	#Pantalla que borra la propuesta.
	elsif ($action eq "deleteLinea")
		{
		
			my $tempform = Std::Template->new();
			$tempform->setruta($Seg::Config::baseabmgenerico);
			$tempform->setheaderhtml(0);
			
			my $camposform;
			my $txt_errores = "";
			my $propuesta_aux = Pag::Propuesta->new($conexionbd->conexion(), $id_propuesta_input);
			
			if ( $propuesta_aux->getProperty('ESTADO') eq "FINAL")
			{
				$txt_errores = "<br> La propuesta no puede borrarse porque está en su versión FINAL. <br>" ;
			}	
			if ($txt_errores) {
				$txt_errores = "<br>" . $txt_errores . "<br>" ;

				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\"><br>" . $txt_errores . "<br>" ;
				$pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			} else {
						
				$Std::Config::debugging_digikol->ShowOnDebug('Borro Renglon : ' . $propuesta_aux->getProperty('id_propuesta') . " --- "  . '<br>');
				
				$txt_errores  = $propuesta_aux->deleteReglon($t_comp_input, $n_comp_input, $cod_provee_input);
				
								
				if ( $txt_errores) { 
						$txt_errores ="<br>La linea no fue borrada por los siguientes errores <br>" .$txt_errores ;
									
				}else{							
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">La Linea ha sido Borrada ! <br><br>" . 
						" Para volver a la propuesta haga  <a target=_blank href=\"" . $Pag::Config::giabmpropuestas . "?action=view&id_propuesta="  
										. $id_propuesta_input . "\">Click Aquí</a>."; 						;
					
				}					
			}			
			
			$camposform->{'botonera'}			= $propuesta_aux->getBotonera($permisos, 'INICIAL');
			$camposform->{'detalle_template'}	= $pantalla;
			$camposform->{'txt_errores'}		= "";
			
							
											
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
	}
	#Pantalla que imprime la propuesta
	elsif ($action eq "imprimir")
		{
		
			my $tempform = Std::Template->new();
			$tempform->setruta($Pag::Config::formimpresion);
			$tempform->setheaderhtml(0);
			
			my $camposform;
			
			my $propuesta_aux = Pag::Propuesta->new($conexionbd->conexion(), 1, $id_propuesta_input);
			
			#==== Texto de Errores
			$camposform->{'txt_errores'}			= $txt_errores;
			my $validaciones = "";
			$camposform->{'txt_botonera'} 			= $propuesta_aux->getBotonera($permisos, 'FULL');
			
			$camposform->{'id_propuesta'} 			=	$propuesta_aux->getProperty('id_propuesta');
			$camposform->{'fecha_pago_estimada'} 	=	$propuesta_aux->getProperty('fecha_pago_estimada');
			$camposform->{'semana'} 				=	$propuesta_aux->getProperty('semana');
			$camposform->{'fecha_creacion'} 		=	$propuesta_aux->getProperty('fecha_creacion');
			$camposform->{'id_usuario'} 			=	$propuesta_aux->getProperty('id_usuario');
			$camposform->{'estado'} 				=	$propuesta_aux->getProperty('estado');
			
			my $v_combo_salida						=	&armocombosalida('salida');
			$camposform->{'salida'}    				= $v_combo_salida->gethtml();
			
		
			# if ( $forminput->getfield('salida') eq 'EX')
			# {
					# $resultado = imprimoListadoCompPendExcel($arreglo_listado, $cant_comprobantes);
					# $pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";

			# }else{
				# $pantalla= "Proximamente en formato PDF";	
				
				
			# }
			
			
			#==== Boton Submit
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Imprimir');
			$camposform->{'boton'} 	= $campoaux->gethtml() ;
					
			$camposform->{'action_form'}	= $Pag::Config::cgiabmpropuestas . "?action=imprimir_pro&id_propuesta=" 
															. $propuesta_aux->getProperty('id_propuesta') ;
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			 
	}
	#Pantalla que imprime pantalla 2
	elsif ($action eq "imprimir_pro")
		{
		
			my $tempform = Std::Template->new();
			$tempform->setruta($Seg::Config::baseabmgenerico);
			$tempform->setheaderhtml(0);
			
			my $camposform;
			
			my $propuesta_aux = Pag::Propuesta->new($conexionbd->conexion(), 1,  $id_propuesta_input);
			
			$Std::Config::debugging_digikol->ShowOnDebug('Salida imprimir_pro: ' .  $forminput->getfield('salida') .  " <br>");
			my $resultado = $propuesta_aux->getTablaDetalle('P',$forminput->getfield('salida'));
			
			$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" ;
			if ( $forminput->getfield('salida') eq 'EX' )
			{
					$pantalla .= $Ope::Config::dirarchivosexcel;
			} else {
					$pantalla .= $Ope::Config::dirarchivosPropuestas;
			}	
			$pantalla .= $resultado.  "\">Click Aquí</a>.";
				
			$camposform->{'botonera'}			= $propuesta_aux->getBotonera($permisos, 'INICIAL');
			$camposform->{'detalle_template'}	= $pantalla;
			$camposform->{'txt_errores'}		= "";
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			 
	}		
	else
		{my $pantalla = "Acción Inválida";}
		

	#===== ARMO PANTALLA

    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
    if ($tipo_input eq "popup")
			{$mensaje->settemplate($Std::Config::templatehelppopup);}
	    	
    $mensaje->setusuario($usuario);
	$mensaje->settitulo('Generar Presupuesto');
	$mensaje->setcuerpo($pantalla);
    $mensaje->mostrar();
	
    return 1;
}

#====================================================================================
# Funcion: ArmoComboProveedores : Arma el combo opciones con aquellos proveedores que tienen 
# 									comprobantes pendientes.
#====================================================================================

sub ArmoComboProveedores {

	my $campo_proveedor 	= shift;
	my $id_sucursal			= shift;
	my $tipo_proveedor		= shift;
	
	
	
	my $queryst="";
	
	$queryst.="SELECT ipt.cod_provee,  ";
	$queryst.=" ipt.NOM_PROVEE,  ";	
	$queryst.=" ipt.id_cpa01 as id ";
	$queryst.=" FROM ". 	$Pag::Config::schema_db_default . "CPA01 ipt  " ;
	$queryst.=" WHERE 	ipt.COD_RUBRO = '" . $tipo_proveedor . "' ";
	$queryst.=" AND  	EXISTS ( SELECT 1 FROM isa_propuesta_pagos_det ipd
											WHERE ipd.COD_PROVEE = ipt.COD_PROVEE COLLATE Latin1_General_BIN )";
	##$queryst.=" AND  	EXISTS ( SELECT 1 FROM isa_comprobantes_cpa_recibidos icr
	##										WHERE icr.cod_provee = ipt.COD_PROVEE COLLATE Latin1_General_BIN )";										
	
	$Std::Config::debugging_digikol->ShowOnDebug('pag_abmpropuestas.cgi - ComboProveedoresRubros:  -> ' . $queryst . "<br> ");

	my $queryoperacion	= Std::Query->new($conexionbd->conexion());
	$queryoperacion->querymultiple($queryst);
	my $arregloproveedor	= $queryoperacion->getfilas();
	my $cantproveedor   	= $queryoperacion->getcantfilas();


	my $combotipo= Std::ComboOpciones->new($campo_proveedor, '', '', 'Y',6);

	##$combotipo->addopcion('','');
    for (my $x_operacion=0; $x_operacion<$cantproveedor; $x_operacion++)

	 {
		$combotipo->addopcion($arregloproveedor->[$x_operacion]{'id'}, 
								$arregloproveedor->[$x_operacion]{'NOM_PROVEE'} . " (" .
								$arregloproveedor->[$x_operacion]{'cod_provee'} . ") ");
																			
	 }

	return $combotipo;
}

sub listoDetallePropuesta ()
{
	my $propuesta_aux 	= shift;
	my $tipo_comp_provee	= shift;

	my $fechaaux = Std::Fecha->new();
	my $queryst="";
	
	
	$queryst.=" SELECT pd.*, ";
	$queryst.=" COTIZACION, IMPORTE_TO, UNIDADES, ESTADO, MON_CTE ,";
	$queryst.= $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.= " DATEDIFF ( day, FECHA_EMIS, '" . $propuesta_aux->getProperty('fecha_pago_estimada') . "' ) antiguedad,  ";
	$queryst.=" p.nom_provee, p.N_CUIT , ic.COD_CLASIF, ipl.desc_lote ";
	$queryst.=" FROM  isa_comprobantes_cpa_tango ic, isa_proveedores_tango p, 
				isa_propuesta_pagos_det pd  LEFT JOIN isa_propuesta_lotes ipl ON ( pd.id_lote = ipl.id_lote 
																	AND pd.id_propuesta = ipl.id_propuesta ) ";
	$queryst.=" WHERE pd.id_propuesta 	= " . $propuesta_aux->getProperty('id_propuesta');
	$queryst.="   AND pd.COD_PROVEE 	= ic.cod_provee COLLATE latin1_general_bin ";
	$queryst.="   AND pd.N_COMP 		= ic.n_comp COLLATE latin1_general_bin ";
	$queryst.="   AND pd.T_COMP 		= ic.t_comp COLLATE latin1_general_bin ";
	$queryst.="   AND ic.COD_PROVEE 	= p.COD_PROVEE ";
	if ( $tipo_comp_provee eq "P")
		{$queryst.="   AND pd.estado_pago 	= 'P' ";}
	elsif ( $tipo_comp_provee eq "N")	
		{$queryst.="   AND pd.estado_pago 	= 'N' ";}
	elsif ( $tipo_comp_provee eq "S")	
		{$queryst.="   AND pd.estado_pago 	= 'S' ";}	
	
	
	$queryst.=" ORDER BY pd.COD_PROVEE ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('pag_abmpropuestas.cgi --> listoDetallePropuesta : ' . $queryst . " --- "  . '<br>');
	my $querycomp		= Std::Query->new($conexionbd->conexion());
	$querycomp->querymultiple($queryst);
	my $arreglocomps	= $querycomp->getfilas();
	my $cantcomps   	= $querycomp->getcantfilas();
	my $listado_html	="";

	$listado_html .= "<table border=\"1\" cellpadding=\"0\" cellspacing=\"0\" width=\"95%\">\n";
	$listado_html .= "   <tr>\n";
	
		#==== Header de la Columna Tipo Comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nom_provee');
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
		
		#==== Header de la Columna cod_clasif
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cod_clasif');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Operacion');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Fecha Emisión
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_emis');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha Emisión');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
	
		#==== Header de la Columna Moneda
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_moneda');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Importe en $');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna  Unidades
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_total');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Importe en USD');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Importe Total Pesos
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_total');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Importe Dolarizado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Estado Pago
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_estado_pago');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Estado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Importe Total Pesos
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_estado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Estado Comp');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Antiguedad.
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_antiguedad');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Antiguedad');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Lote
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_lote');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Lote');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
				
		$listado_html .= "   </tr>\n";
		 
		
		
		### Inicializo Variables para corte de control de proveedores
		my $eslaprimeravez		= "S";
		my $proveedorant		= "";
		my $proveedescant		= "";
		my $total_pesos 		= 0.00;
		my $total_dolares 		= 0.00;
		my $total_dolarizado	= 0.00;
		my $total_gral_pesos	= 0.00;
		my $total_gral_dol		= 0.00;
		my $total_gral_dolarizado	= 0.00;
		my $importe_dolarizado  = 0.00;
		my $importe_pesos		= 0,00;
		my $importe_dolares		= 0.00;
		

		for (my $x_comp=0; $x_comp<$cantcomps; $x_comp++)
		{
	    
			if ($arreglocomps->[$x_comp]{'COD_PROVEE'} ne $proveedorant)
				{
				   ### Cambio de Proveedor
					 $Std::Config::debugging_digikol->ShowOnDebug('Proveedor : '. $arreglocomps->[$x_comp]{'COD_PROVEE'}. ' <br>');
					#Actualizo variables para el corte de control por proveedor
					if ( $eslaprimeravez eq "S")
					{
						$eslaprimeravez = "N";
					}else{
					
						$Std::Config::debugging_digikol->ShowOnDebug('Cambie el proveedor. Imprimo totales <br>');
						$Std::Config::debugging_digikol->ShowOnDebug('Proveedorant: ' . $proveedorant . ' <br>');
						$Std::Config::debugging_digikol->ShowOnDebug('Proveedescant: ' . $proveedescant . ' <br>');
						$listado_html .= "<tr id=\"fila_" . $x_comp . "\">\n";
						## Imprimo linea totalizadora del proveedor
						  #==== Header de la Columna Cliente
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','tit_proveedor' . $x_comp);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
						$tag->setproperty('content',$proveedescant);
						my $atributos=undef;
						$atributos->{'colspan'}='5';
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						my $content="";
						my $numero = Std::Numero->new($total_pesos);
						$content=$numero->FormatoNumero('MONEDA');

						#==== Header de la Columna Importe en Pesos
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','Total_importe_pesos_' . $x_comp);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
						$tag->setproperty('content', $content);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						$numero = Std::Numero->new($total_dolares);
						$content=$numero->FormatoNumero('MONEDA');

						#==== Header de la Columna Importe en Dolares
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','Total_importe_dolares_' . $x_comp);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
						$tag->setproperty('content', $content);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						$numero = Std::Numero->new($total_dolarizado);
						$content=$numero->FormatoNumero('MONEDA');
						#==== Header de la Columna Importe en Dolarizado
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','Total_importe_dolares_' . $x_comp);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
						$tag->setproperty('content', $content);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						#==== Header de la Columna Importe en Dolarizado
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','relleno_' . $x_comp);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
						$tag->setproperty('content', '');
						my $atributos=undef;
						$atributos->{'colspan'}='4';
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
										
						$listado_html .= "   </tr>\n";
						
						
						$total_gral_dol 		= $total_gral_dol + $total_dolares;
						$total_gral_pesos 		= $total_gral_pesos + $total_pesos;
						$total_gral_dolarizado 	= $total_gral_dolarizado + $total_dolarizado;
						
						$total_dolares 		= 0.00;
						$total_pesos 		= 0.00;
						$total_dolarizado 	= 0.00;
					}
					$proveedorant 	= $arreglocomps->[$x_comp]{'COD_PROVEE'};
					$proveedescant	= $arreglocomps->[$x_comp]{'nom_provee'};
					
			}

			$Std::Config::debugging_digikol->ShowOnDebug('Eslaprimeravez : '. $eslaprimeravez. ' <br>');
			$listado_html .= "<tr id=\"fila_" . $x_comp . "\">\n";
			#==== Detalle de la Columna Proveedor
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','provee_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'nom_provee'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna T_COMP
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tcomp_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'T_COMP'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna N_COMP
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','ncomp_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'N_COMP'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna COD_CLASIF
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','n_cod_clasif_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'COD_CLASIF'});
			my $atributos=undef;
			##$atributos->{'width'}='120';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Fecha Emision
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fecha_emision_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'FECHA_EMIS'});
			my $atributos=undef;
			$atributos->{'width'}='80';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
				
			$Std::Config::debugging_digikol->ShowOnDebug('Eslaprimeravez : '. $arreglocomps->[$x_comp]{'IMPORTE_TO'} . ' <br>');
			$Std::Config::debugging_digikol->ShowOnDebug('Eslaprimeravez : '. $arreglocomps->[$x_comp]{'COTIZACION'} . ' <br>');
			
			if ( $arreglocomps->[$x_comp]{'T_COMP'} eq 'N/C' or 
					$arreglocomps->[$x_comp]{'T_COMP'} eq 'O/P' or 
					$arreglocomps->[$x_comp]{'T_COMP'} eq 'PRC' )
			{
					$arreglocomps->[$x_comp]{'IMPORTE_TO'} = $arreglocomps->[$x_comp]{'IMPORTE_TO'} * -1;
					$arreglocomps->[$x_comp]{'UNIDADES'} = $arreglocomps->[$x_comp]{'UNIDADES'} * -1;
			}		
			
			if ( $arreglocomps->[$x_comp]{'MON_CTE'} == 1 )
			{
				### El comprobante está en pesos
				my $cotiz = $arreglocomps->[$x_comp]{'COTIZACION'};
				if (  $cotiz == 0.00)
				{	
					$cotiz = 1;
				}	
					
				$total_pesos 		= $total_pesos + $arreglocomps->[$x_comp]{'IMPORTE_TO'};
				$importe_dolarizado = $arreglocomps->[$x_comp]{'IMPORTE_TO'} / $cotiz;
				$importe_pesos		= $arreglocomps->[$x_comp]{'IMPORTE_TO'};
				$importe_dolares	= 0.00;
			} else {
				### El comprobante está en dolares
				$total_dolares			= $total_dolares + $arreglocomps->[$x_comp]{'UNIDADES'};
				$importe_dolarizado 	= $arreglocomps->[$x_comp]{'UNIDADES'} ;
				$importe_dolares		= $arreglocomps->[$x_comp]{'UNIDADES'};
				$importe_pesos			= 0.00;
			}
			$total_dolarizado		= $total_dolarizado + $importe_dolarizado;
			
			#==== Detalle de la Columna importe en pesos
			my $content="";
			my $numero = Std::Numero->new($importe_pesos);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','imp_pesos_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna importe en dolares
			my $content="";
			my $numero = Std::Numero->new($importe_dolares);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','imp_dolares_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna importe dolarizado
			my $content="";
			my $numero = Std::Numero->new($importe_dolarizado);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','imp_dolarizado_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			my $est_pago = "";
			
			$Std::Config::debugging_digikol->ShowOnDebug('Estado pago 1 : x' . $arreglocomps->[$x_comp]{'estado_pago'} .  "x <br>");	
			
			if ( $arreglocomps->[$x_comp]{'estado_pago'} eq "S")
			{
				$est_pago="Sin Analizar";
			}elsif 	($arreglocomps->[$x_comp]{'estado_pago'} eq "P")
			{
				$est_pago="Pagar";
			}else{
				$est_pago="No Pagar";
			}	
			
			$Std::Config::debugging_digikol->ShowOnDebug('Estado pago 2 : ' . $est_pago .  " <br>");	
				
			#==== Detalle de la Columna Estado
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','estado_pago_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$est_pago);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Estado
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','estado_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'ESTADO'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Antiguedad
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','anti_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'antiguedad'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Lote
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','lote_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'desc_lote'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			
			
		} ## fin de los comprobantes
	
		## Imprimo ultima línea
		$listado_html .= "<tr>\n";
		## Imprimo linea totalizadora del proveedor
		#==== Header de la Columna Cliente
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_proveedor' . $cantcomps);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content',$proveedescant);
		my $atributos=undef;
		$atributos->{'colspan'}='5';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $content="";
		my $numero = Std::Numero->new($total_pesos);
		$content=$numero->FormatoNumero('MONEDA');

		#==== Header de la Columna Importe en Pesos
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','Total_importe_pesos_' . $cantcomps);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
						
		$numero = Std::Numero->new($total_dolares);
		$content=$numero->FormatoNumero('MONEDA');

		#==== Header de la Columna Importe en Dolares
		my $tag = Std::HTMLObject->new();	
		 $tag->setproperty('tipo','celda');
		 $tag->setproperty('name','Total_importe_dolares_' . $cantcomps);
		 $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
						
		$numero = Std::Numero->new($total_dolarizado);
		$content=$numero->FormatoNumero('MONEDA');				
		#==== Header de la Columna Importe en Dolarizado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','Total_importe_dolares_' . $cantcomps);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		 $tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
							
		#==== Header de la Columna Relleno
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','relleno_' . $cantcomps);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content', '');
		my $atributos=undef;
		$atributos->{'colspan'}='4';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
										
		$listado_html .= "   </tr>\n";
		$total_gral_dol 		= $total_gral_dol + $total_dolares;
		$total_gral_pesos 		= $total_gral_pesos + $total_pesos;
		$total_gral_dolarizado 	= $total_gral_dolarizado + $total_dolarizado;
		 
		#### Imprimo linea de totales
		$listado_html .= "   <tr>\n";
		#==== Header de la Columna TOTAL GRAL
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','totales_' . $cantcomps + 1);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content', 'TOTAL PROPUESTA');
		my $atributos=undef;
		$atributos->{'colspan'}='5';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		$numero = Std::Numero->new($total_gral_pesos);
		$content=$numero->FormatoNumero('MONEDA');
		#==== Header de la Columna TOTAL GRAL
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','totales_pesos_' . $cantcomps + 1);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml(); 
		
		$numero = Std::Numero->new($total_gral_dol);
		$content=$numero->FormatoNumero('MONEDA');
		#==== Header de la Columna TOTAL GRAL
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','totales_dol_' . $cantcomps + 1);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml(); 
		
		$numero = Std::Numero->new($total_gral_dolarizado);
		$content=$numero->FormatoNumero('MONEDA');
		#==== Header de la Columna TOTAL GRAL
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','totales_dolarizado_' . $cantcomps + 1);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml(); 
		
		#==== Header de la Columna Relleno
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','relleno_' . $cantcomps + 1);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content', '');
		my $atributos=undef;
		$atributos->{'colspan'}='4';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		$listado_html .= "</table>\n";	
		$listado_html .= "   </tr>\n";

		return $listado_html;
}

sub consultoPropuestas {

	my $fechaaux = Std::Fecha->new();
	
	
	my $queryst="";
	$queryst.="SELECT  ";
	$queryst.=" id_propuesta, ";
	$queryst.= $fechaaux->getSqlServerSelect('fecha_pago_estimada', 'fecha_pago_estimada') . ", ";
	$queryst.=" estado ";
	$queryst.="FROM isa_propuesta_pagos_cab " ;
	$queryst.=" ORDER BY id_propuesta desc ";
	
	## saqué el sector del orden porque era quedaban desordenados los comprobantes.
	$Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst .  " <br>");	
	my $querypropuestas		= Std::Query->new($conexionbd->conexion());
	$querypropuestas->querymultiple($queryst);
	my $arreglopropuestas	= $querypropuestas->getfilas();		   
	my $cantpropuestas		= $querypropuestas->getcantfilas();

	my $listado_html	="";
	$listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";
	$listado_html .= "<tr>\n";
		
	#==== Header de la Columna ID propuesta
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_prupuesta');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','ID Propuesta');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna fecha pago estimada
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_pago_estimada');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha Pago estimada');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Proveedor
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

	for (my $x_pro=0; $x_pro<$cantpropuestas; $x_pro++)
	 {

		####
		$listado_html .= "<tr>\n";
									   
		#==== Detalle de la Columna ID de propuesta
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','id_propuesta_' . $x_pro);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglopropuestas->[$x_pro]{'id_propuesta'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			
		#==== fecha pago estimada
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fecha_pago_estimada_' . $x_pro);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglopropuestas->[$x_pro]{'fecha_pago_estimada'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Estado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','estado_' . $x_pro);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglopropuestas->[$x_pro]{'estado'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $txtdetalleacciones = "";
		$txtdetalleacciones.=" <table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\">\n";
		$txtdetalleacciones.="    <tr>\n";		 
	 	$txtdetalleacciones.="        <td><a href=\"" . $Pag::Config::cgiabmpropuestas  . "?action=view&id_propuesta=" .
											$arreglopropuestas->[$x_pro]{'id_propuesta'}  . "\"><img src=\"" . 
											$Seg::Config::botonconsultar . "\" height=\"25\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		if (!$permisos->tienepermiso('modificacion') or $arreglopropuestas->[$x_pro]{'estado'} eq 'FINAL')
		{
			$txtdetalleacciones.=" <td><img src=\"" . $Seg::Config::botoneditarinhab . 
							"\" height=\"25\" border=\"0\" alt=\"No se puede editar\"></td>\n";
		} else	
		{									
			$txtdetalleacciones.="        <td><a href=\"" . $Pag::Config::cgiabmpropuestas   . "?action=filtros&id_propuesta=" .
											$arreglopropuestas->[$x_pro]{'id_propuesta'} . "\"><img src=\"" . 
											$Seg::Config::botoneditar . "\" height=\"25\" border=\"0\" alt=\"Editar\"></a></td>\n";
		}									
		if (!$permisos->tienepermiso('baja') or $arreglopropuestas->[$x_pro]{'estado'} eq 'FINAL')
		{
			$txtdetalleacciones.=" <td><img src=\"" . $Seg::Config::botoneliminarinhab . 
							"\" height=\"25\" border=\"0\" alt=\"No se puede eliminar\"></td>\n";
		} else	
		{	$txtdetalleacciones.=" <td><a href=\"javascript:eliminaentidad('"
										. 	$arreglopropuestas->[$x_pro]{'id_propuesta'} . "','" . 
											$arreglopropuestas->[$x_pro]{'fecha_pago_estimada'} . 
											"','" . $Pag::Config::cgiabmpropuestas . "?action=delete&id_propuesta=" . 
											$arreglopropuestas->[$x_pro]{'id_propuesta'} .  "');\"><img src=\"" . 
											$Seg::Config::botoneliminar . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></a></td>\n";
		}
		$txtdetalleacciones.="     </tr>\n";
		$txtdetalleacciones.=" </table>\n";	
		#==== Acciones
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_pro);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$txtdetalleacciones);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		$listado_html .= "</tr>\n";
		
	}

	$listado_html .= "</table>\n";
	return $listado_html;	

}
sub armocombosalida{
	my $salida     		= shift;
	my $salida_selected = shift;
	
	if (!$salida_selected)
		{$salida_selected = "EX";}
		
	my $combosalida= Std::ComboOpciones->new($salida,$salida_selected);
	
	$combosalida->addopcion('EX'  ,'EXCEL');
	$combosalida->addopcion('PDF'  ,'PDF');
	
	return $combosalida;
}


sub listoComprobantesElegidos(){


	my $arreglo_listado;
	
	for ( my $i=1; $i<=$forminput->getfield('hid_cant_comp'); $i++)
	{
		
		$arreglo_listado->[$i]{'NOM_PROVEE'}	 	= $forminput->getfield('hid_nombre_provee2_' . $i);
		$arreglo_listado->[$i]{'T_COMP'} 			= $forminput->getfield('hid_t_comp2_' . $i);
		$arreglo_listado->[$i]{'N_COMP'} 			= $forminput->getfield('hid_n_comp2_' . $i);
		$arreglo_listado->[$i]{'FECHA_EMIS'}		= $forminput->getfield('hid_fecha_emis2_' . $i);
		$arreglo_listado->[$i]{'CUIT'}				= $forminput->getfield('hid_cuit_provee2_' . $i);
		$arreglo_listado->[$i]{'MON_CTE'}			= $forminput->getfield('hid_moneda2_' . $i);
		$arreglo_listado->[$i]{'UNIDADES'}			= $forminput->getfield('hid_unidades2_' . $i);
		$arreglo_listado->[$i]{'total'}				= $forminput->getfield('hid_total2_' . $i);
		$arreglo_listado->[$i]{'ESTADO'}			= $forminput->getfield('hid_estado2_' . $i);
				
	}	 
			
	return $arreglo_listado, $forminput->getfield('hid_cant_comp');
} #listoComprobantesElegidos
							   
	
sub listoTotalAPagarCbtes() {
		my  $total_general      = shift; 
		my  $total_general_op 	= shift; 
		my  $diferencias      	= shift; 


	my $listado_html = "";
	
    $listado_html .= "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";
	
	# ================================================================================
	# DIFERENCIAS MENORES
	# ================================================================================
	if ( $diferencias ne "0.00" ) {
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
	my $num_total_general = Std::Numero->new($total_general + $diferencias );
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
	# Detalle de la columna Total Moneda  OP 
	# =========================================================
	my $numero_op;
	my $content="";
	$numero_op = Std::Numero->new($total_a_pagar_op);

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
	$tag->setproperty('content', $ftag->gethtml());
	my $atributos=undef;
	$atributos->{'width'} = '110';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml(). "\n";
	
	# =========================================================
	# Detalle de la columna Total Moneda  OP 
	# =========================================================
	$content="";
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
	if ($total_a_pagar_op){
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
	my $nro_total="";
	if ($total_a_pagar){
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
	
	## hidden total a pagar
#	my $nro_total_op= $numero_op->FormatoNumero('DECIMAL',2);
#	$Std::Config::debugging_digikol->ShowOnDebug('TOTAL ' .  $nro_total_op .  " <br>");
#	my $tag = Std::HTMLObject->new();	
#	$tag->setproperty('tipo','hidden');
#	$tag->setproperty('name','h_total_a_pagar_op' );
#	$tag->setproperty('value', $nro_total_op);
#	my $atributos=undef;
#	$tag->setproperty('atributos',$atributos);
#	$listado_html.= " " . $tag->gethtml() . "\n";
	
	$listado_html .= "</table>\n";
	return $listado_html;
}
	


sub validoCargaInfo() {
   
	my $cant_comp    = "";
    my $txt_errores  = "";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Valor cant_comp: ' .  $forminput->getfield('hid_cant_comp') .  " <br>");
    $cant_comp =  $forminput->getfield('hid_cant_comp');
	
	# A - Recorrer Cbtes <> a N/C	
	my $t_comp = ""; 
	my $nro_comp = ""; 
	my $clave_comp = ""; 
	my $clave_comp_aplicado = ""; 
	my $arrayComp; 
    $Std::Config::debugging_digikol->ShowOnDebug("Valido CargoInfo array cbtes.<br>");
    for (my $x_registro=1; $x_registro<=$cant_comp; $x_registro++) {
		$t_comp  = $forminput->getfield('hid_t_comp2_' . $x_registro); 
		$nro_comp  = $forminput->getfield('hid_n_comp2_' . $x_registro); 
		$clave_comp = $t_comp . "_" . $nro_comp ; 
		$Std::Config::debugging_digikol->ShowOnDebug("TCOMP: " . $t_comp . "<br>");
		if ($t_comp ne 'N/C' ) {
				$arrayComp->{$clave_comp} = $forminput->getfield('hid_total2_' . $x_registro); 
		}
	}	 
	
    $Std::Config::debugging_digikol->ShowOnDebug("Valido CargoInfo . recorro N/C.<br>");
	$txt_errores  = ""; 
	my $rec_error = ""; 
    for (my $x_registro=1; $x_registro<=$cant_comp; $x_registro++) {
        $rec_error = ""; 
		$Std::Config::debugging_digikol->ShowOnDebug('Valor CargoInfo reg: ' .  $x_registro .  " <br>");
		$t_comp  = $forminput->getfield('hid_t_comp2_' . $x_registro); 
		$nro_comp  = $forminput->getfield('hid_n_comp2_' . $x_registro); 		
		if ($t_comp eq 'N/C' ) {
			$clave_comp_aplicado = $forminput->getfield('cbte_aplicado_' . $x_registro); 

			$Std::Config::debugging_digikol->ShowOnDebug('Valor CargoInfo clave_comp_aplicado: ' .  $clave_comp_aplicado  .  " <br>");
			$Std::Config::debugging_digikol->ShowOnDebug('Valor CargoInfo Valor clave_comp_aplicado: ' .  $arrayComp->{$clave_comp_aplicado}  .  " <br>");

			# Valido que no este vacio el campo aplicar
			if ( ! $clave_comp_aplicado  ) {
				$rec_error  .= "No se selecciono un comprobante a aplicar para la N/C:" 
				             . $nro_comp 
							 . "<br>"; 
			}
			 
			if ( ! $rec_error ) {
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
			$txt_errores .= $rec_error; 
		}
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

	if (  !$forminput->getfield('cotizacion') || $forminput->getfield('cotizacion') eq '0.00')
	{
			$txt_errores .="<br> Se debe cargar la cotización. <br>";
	}
	return ( $txt_errores);
	 
}


sub validoSeleccion() {

	my $cod_provee 		= "";
	my $nombre_provee 	= "";
	my $moneda			= "";
	
	my $x_registro = -1;
    	
    my $comps_paraop    = "";
    my $txt_errores     = "";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Valor SELECTCOMP: ' .  $forminput->getfield('selectcomp') .  " <br>");
    $comps_paraop =  $forminput->getfield('selectcomp');
	
	## Valida que se haya seleccionado al menos un comprobante.
	if ( $comps_paraop eq '')
	{
		$txt_errores = "No se ha seleccionado ningún comprobante.";
		return $txt_errores; 
	}		
	## Valido de la selección realizada.
    foreach $x_registro (split(',', $comps_paraop)) {
        $Std::Config::debugging_digikol->ShowOnDebug('Valor Registro Checkbox ' .  $x_registro .  " <br>");
		if ( ! $cod_provee ) {
			$cod_provee         = $forminput->getfield('hid_cod_provee_' . $x_registro);
			$nombre_provee         = $forminput->getfield('hid_nombre_provee_' . $x_registro);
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
		if ( $forminput->getfield('hid_t_comp_' . $x_registro) eq 'PRO' || 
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
        $Std::Config::debugging_digikol->ShowOnDebug('Valor Registro Checkbox ' .  $reg .  " <br>");
		
	    if ( $forminput->getfield('hid_t_comp_' . $reg) ne "N/C") {
			$comboCompo->addopcion($forminput->getfield('hid_t_comp_' . $reg) . "_" . 
                                   $forminput->getfield('hid_n_comp_' . $reg)  
		                     ,$forminput->getfield('hid_t_comp_' . $reg) . "-" . 
		                      $forminput->getfield('hid_n_comp_' . $reg));
		}
	}
	return $comboCompo;
}

sub listoComprobantesPendientes {
	my $id_propuesta  	= shift;
	my $forminput		= shift;

	
	my $pantalla = ""; 
			
	my $fechaaux = Std::Fecha->new();
	my $sucursal_aux= Ope::Sucursal->new( $conexionbd->conexion(), 1);
	$Std::Config::debugging_digikol->ShowOnDebug('pag_abmpropuestas.cgi --> COMPROBANTES PENDIENTES **** : LOTE--- ' .  $forminput->getfield('id_lote') .  " <br>");
	$Std::Config::debugging_digikol->ShowOnDebug('pag_abmpropuestas.cgi --> COMPROBANTES PENDIENTES **** : COD_CLASIF --- ' . 
																					$forminput->getfield('cod_clasif') .  " <br>");
	$Std::Config::debugging_digikol->ShowOnDebug('pag_abmpropuestas.cgi --> COMPROBANTES PENDIENTES **** : ESTADO_PAGO --- ' . 
																					$forminput->getfield('estado_pago') .  " <br>");
	
	my $queryst = "SELECT c.* FROM dbo.ComprobantesxPropuestaPago(" . $id_propuesta . ") c ";
	$queryst .= " WHERE 1=1 ";
			
	my @array_proveedores;
	if ($forminput->getfield('cb_reclamos'))
	{
		$queryst.="  and NOT EXISTS ( SELECT 1 
										FROM isa_comp_cpa_reclamos rec
										WHERE 1=1
										 AND c.COD_PROVEE 	= rec.cod_provee 	COLLATE latin1_general_bin 
										 AND c.N_COMP 		= rec.n_comp   		COLLATE latin1_general_bin
										 AND c.T_COMP 		= rec.t_comp   		COLLATE latin1_general_bin
									) " ; 
		
	}
		
	if ($forminput->getfield('cb_vencidas')	)
	{
		$queryst.="  and DATEDIFF(day,  c.fecha_pago_estimada, DATEADD(day, c.A_VENCER, c.FECHA_EMIS)) < 0 " ; 
			
	}	
		
	if ($forminput->getfield('cb_exclusiones') ne "" or 
		$forminput->getfield('cb_subal') 	 ne "" or 
		$forminput->getfield('cb_subae')  	ne "" or
		$forminput->getfield('cb_ext') 		ne "" or 
		$forminput->getfield('cb_adm')	ne "" or 
		$forminput->getfield('cb_ope') ne "" )
	{	
		
		$queryst.="  AND ( 1=2 " ;
		
		if ( $forminput->getfield('cb_exclusiones') )
		{
			$queryst.="  OR  c.COD_RUBRO = '04' " ; 
			if ($forminput->getfield('provee_exc') ne "")
			{
				$queryst.="  AND c.id_cpa01 IN ( " ;
				@array_proveedores = split(',', $forminput->getfield('provee_exc'));
				my $first = 1;
				my $sep = ',';
				for ( my $i = 0; $i< @array_proveedores ; $i++)
				{
					if ( !$first) {
						$queryst.= $sep . " '" . $array_proveedores[$i] . "' ";	
					}else{
						$queryst.= " '" . $array_proveedores[$i] . "' ";
						$first = 0;	
					}
				} 	
				$queryst.=" ) ";
			}
		}
		if ( $forminput->getfield('cb_subal') )
		{
			$queryst.="   OR c.COD_RUBRO = '03' ";
			if ($forminput->getfield('provee_subal') ne "")
			{
				$queryst.="  AND c.id_cpa01 IN ( " ;
				@array_proveedores = split(',', $forminput->getfield('provee_subal'));
				my $first = 1;
				my $sep = ',';
				for ( my $i = 0; $i< @array_proveedores ; $i++)
				{
					if ( !$first) {
						$queryst.= $sep . " '" . $array_proveedores[$i] . "' ";	
					}else{
						$queryst.= " '" . $array_proveedores[$i] . "' ";
						$first = 0;	
					}
				} 	
				$queryst.=" ) ";
			}
		}
		if ( $forminput->getfield('cb_subae') )
		{
			$queryst.="   OR c.COD_RUBRO = '06' ";
			if ($forminput->getfield('provee_subae') ne "")
			{
				$queryst.="  AND c.id_cpa01 IN ( " ;
				@array_proveedores = split(',', $forminput->getfield('provee_subae'));
				my $first = 1;
				my $sep = ',';
				for ( my $i = 0; $i< @array_proveedores ; $i++)
				{
					if ( !$first) {
						$queryst.= $sep . " '" . $array_proveedores[$i] . "' ";	
					}else{
						$queryst.= " '" . $array_proveedores[$i] . "' ";
						$first = 0;	
					}
				} 	
				$queryst.=" ) ";
			}
		}
		if ( $forminput->getfield('cb_ext') )
		{
			$queryst.="  OR c.COD_RUBRO = '05' " ; 
			if ($forminput->getfield('provee_ext') ne "")
			{
				$queryst.="  AND c.id_cpa01 IN ( " ;
				@array_proveedores = split(',', $forminput->getfield('provee_ext'));
				my $first = 1;
				my $sep = ',';
				for ( my $i = 0; $i< @array_proveedores ; $i++)
				{
					if ( !$first) {
						$queryst.= $sep . " '" . $array_proveedores[$i] . "' ";	
					}else{
						$queryst.= " '" . $array_proveedores[$i] . "' ";
						$first = 0;	
					}
				} 	
				$queryst.=" ) ";
			}
		}
		if ( $forminput->getfield('cb_ope') )
		{
			$queryst.="  OR c.COD_RUBRO = '02' " ; 
			if ($forminput->getfield('provee_ope') ne "")
			{
				$queryst.="  AND c.id_cpa01 IN ( " ;
				@array_proveedores = split(',', $forminput->getfield('provee_ope'));
				my $first = 1;
				my $sep = ',';
				for ( my $i = 0; $i< @array_proveedores ; $i++)
				{
					if ( !$first) {
						$queryst.= $sep . " '" . $array_proveedores[$i] . "' ";	
					}else{
						$queryst.= " '" . $array_proveedores[$i] . "' ";
						$first = 0;	
					}
				} 	
				$queryst.=" ) ";
			}
		}
		if ( $forminput->getfield('cb_adm') )
		{
			$queryst.="  OR c.COD_RUBRO = '01' " ; 
			if ($forminput->getfield('provee_adm') ne "")
			{
				$queryst.="  AND c.id_cpa01 IN ( " ;
				@array_proveedores = split(',', $forminput->getfield('provee_adm'));
				my $first = 1;
				my $sep = ',';
				for ( my $i = 0; $i< @array_proveedores ; $i++)
				{
					if ( !$first) {
						$queryst.= $sep . " '" . $array_proveedores[$i] . "' ";	
					}else{
						$queryst.= " '" . $array_proveedores[$i] . "' ";
						$first = 0;	
					}
				} 	
				$queryst.=" ) ";
			}
		}
		$queryst.=" ) ";
	 }  ### Fin if de tipos de proveedores.
	 
	 if ($forminput->getfield('provee') ne "")
		 {
			 $queryst.="  AND  c.NOM_PROVEE like '%" . $forminput->getfield('provee') . "%' ";		
		 }
	
    # if ( $forminput->getfield('fecha_rango') ne "")
	 # {
			# $Std::Config::debugging_digikol->ShowOnDebug('hid_fecha_pago: ' . 
									# $forminput->getfield('hid_fecha_pago') .  " <br>");	
			# my $fecha_pago 		= Std::Fecha->new($forminput->getfield('hid_fecha_pago'));						
			# $queryst.=&ArmoQueryRangoFechas($forminput->getfield('fecha_rango'), 
											# $fecha_pago);
	 # }
	 if ($forminput->getfield('fecha_desde') ne "")
		 {
			  my $fecha_desde= Std::Fecha->new($forminput->getfield('fecha_desde'));
			  if ($fecha_desde->esValida())
				 	 {$queryst.="  AND c.FECHA_EMIS >= '" . $fecha_desde->getFecha('DB') . "' ";}			
		 }

	 if ($forminput->getfield('fecha_hasta') ne "")
		 {
			  my $fecha_hasta= Std::Fecha->new($forminput->getfield('fecha_hasta'));
			  if ($fecha_hasta->esValida())
				 	 {$queryst.="  AND c.FECHA_EMIS <= '" . $fecha_hasta->getFecha('DB') . "' ";}			
		 }
	my @array_comps;
     if ($forminput->getfield('t_comps') ne "")
	 {
		$queryst.="  AND c.T_COMP IN ( " ;
		@array_comps = split(',', $forminput->getfield('t_comps'));
		my $first = 1;
		my $sep = ',';
		for ( my $i = 0; $i< @array_comps ; $i++)
		 {
			if ( !$first) {
				$queryst.= $sep . " '" . $array_comps[$i] . "' ";	
			}else{
				$queryst.= " '" . $array_comps[$i] . "' ";
				$first = 0;	
		 	}
		 } 	
		 $queryst.=" ) ";
	 }	
	  if ($forminput->getfield('estado_pago') ne "")
		 {
			 $queryst.="  AND  c.estado_pago = '" . $forminput->getfield('estado_pago') . "' ";		
		 }	
		 
	 if ($forminput->getfield('cod_clasif') ne "")
		 {
			 $queryst.="  AND  c.COD_CLASIF = '" . $forminput->getfield('cod_clasif') . "' ";		
		 }
	if ($forminput->getfield('id_lote') ne "")
		 {
			 $queryst.="  AND  c.id_lote = '" . $forminput->getfield('id_lote') . "' ";		
		 }			
		 
	  
	$queryst.=" ORDER BY 3, 4 desc ";
	
	## saqué el sector del orden porque era quedaban desordenados los comprobantes.
	$Std::Config::debugging_digikol->ShowOnDebug('pag_abmpropuestas.cgi --> COMPROBANTES PENDIENTES **** :' .  $queryst .  " <br>");
	my $querycomprobantes	= Std::Query->new($conexionbd->conexion());
	$querycomprobantes->querymultiple($queryst);
	my $arreglocomprobantes	= $querycomprobantes->getfilas();		   
	my $cantcomprobantes		= $querycomprobantes->getcantfilas();

	my $listado_html	="";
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
		
		#==== Header de la Columna Lote
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_lotes');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Lote');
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
	
	my $arreglo_listado; 
	my $ind_ope 		= 0;
	my $estado_pago 	= "";
	my $total_dolares 	= 0.00;
	my $total_pesos		= 0.00;
    for (my $x_comprobantes=0; $x_comprobantes<$cantcomprobantes; $x_comprobantes++)
	{

		####
		my $txt_html 	= "";
		my $lote_comp 	= "";
		my $lote_descr 	= "";
		
		if ( $arreglocomprobantes->[$x_comprobantes]{'id_propuesta'})
		{
			$queryst = "SELECT pdet.estado_pago, pdet.id_lote, l.desc_lote 
						FROM isa_propuesta_pagos_det  pdet LEFT JOIN isa_propuesta_lotes l 
										ON ( pdet.id_propuesta = l.id_propuesta AND 
												pdet.id_lote = l.id_lote )
				
						WHERE pdet.id_propuesta = " . 
								$arreglocomprobantes->[$x_comprobantes]{'id_propuesta'} . "
						AND pdet.T_COMP = '" . $arreglocomprobantes->[$x_comprobantes]{'T_COMP'} . "'
		   			    AND pdet.N_COMP = '" . $arreglocomprobantes->[$x_comprobantes]{'N_COMP'} . "'
		  			    AND pdet.COD_PROVEE = '" . $arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'} . "' ";
			my $query	        = Std::Query->new($conexionbd->conexion());
			$Std::Config::debugging_digikol->ShowOnDebug('Consula del estado pago comp ' . $queryst );
			my $query_rec     = $query->queryrecord($queryst);
			my $estado_pago = $query_rec->{'estado_pago'};
			$lote_comp	= $query_rec->{'id_lote'};
			$lote_descr	= $query_rec->{'desc_lote'};
		
			$listado_html .= "<tr id=\"selectcomp_tr" . $x_comprobantes . "\">\n";	
		
		
			my $v_combo_seleccion	= &ArmoComboSeleccion($estado_pago, 
													"selectcomp_" . $x_comprobantes	);
			$txt_html = $v_combo_seleccion->gethtml('N');	
		}		
		$listado_html .= "<td>\n" ; 
		$listado_html .= $txt_html;
		$listado_html .= "</td>\n" ;

		if (  $arreglocomprobantes->[$x_comprobantes]{'id_propuesta'})
		{
			my $v_combo_lote 	= Std::ComboTabla->new($conexionbd->conexion(),
							'selectlote_' . $x_comprobantes ,
							'isa_propuesta_lotes WHERE id_propuesta = ' . 
									$arreglocomprobantes->[$x_comprobantes]{'id_propuesta'} , 'id_lote',
							'desc_lote', $lote_comp,'','');
					
			$txt_html = $v_combo_lote->gethtml('Y');	
		}		
		$listado_html .= "<td>\n" ; 
		$listado_html .= $txt_html;
		$listado_html .= "</td>\n" ;

			#==== Detalle de la Columna Lote
			# my $tag = Std::HTMLObject->new();	
			# $tag->setproperty('tipo','celda');
			# $tag->setproperty('name','lote_' . $x_comprobantes);
			# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			# $tag->setproperty('content', $lote_descr);
			# my $atributos=undef;
			# $tag->setproperty('atributos',$atributos);
			# $listado_html.=$tag->gethtml();
		my $estilo_texto_resaltado 	= 	$Std::Theme::EstiloCeldaTextoResaltado;
		my $estilo_texto_normal		= 	$Std::Theme::EstiloCeldaTexto;
		my $estilo_numero_normal	=	$Std::Theme::EstiloCeldaNumero;
		$Std::Config::debugging_digikol->ShowOnDebug('pag_abmpropuestas.cgi --> Reclamo FIELD : *** ' . $arreglocomprobantes->[$x_comprobantes]{'reclamo'} );
		if ( $arreglocomprobantes->[$x_comprobantes]{'reclamo'} and $arreglocomprobantes->[$x_comprobantes]{'reclamo'} ne '1900-01-01 00:00:00.000')
		{ 
			$estilo_texto_normal		= 	$Std::Theme::EstiloCeldaTextoRojo1;
			$estilo_texto_resaltado		=	$Std::Theme::EstiloCeldaTextoResaltadoRojo;
			$estilo_numero_normal		=	$Std::Theme::EstiloCeldaNumeroRojo1;
		}	
							   
			#==== Detalle de la Columna Nombre Proveedor
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','nombre_provee_' . $x_comprobantes);
			$tag->setproperty('clasecss',$estilo_texto_resaltado);
			$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'NOM_PROVEE'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
				#==== Proveedor
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cod_provee' . $x_comprobantes);
				$tag->setproperty('clasecss',$estilo_texto_resaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'COD_PROVEE'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
						
				#==== Detalle de la Columna Tipo
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','tipo_' . $x_comprobantes);
				$tag->setproperty('clasecss',$estilo_texto_resaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'T_COMP'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Nro.
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','nro_' . $x_comprobantes);
				$tag->setproperty('clasecss',$estilo_texto_resaltado);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'N_COMP'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();


				#==== Detalle de la Columna Fecha Emisión
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fecha_' . $x_comprobantes);
				$tag->setproperty('clasecss',$estilo_texto_normal);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'FECHA_EMIS'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Operacion
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','operacio_' . $x_comprobantes);
				$tag->setproperty('clasecss',$estilo_texto_normal);
				$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'COD_CLASIF'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Fecha Estado
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','estado_' . $x_comprobantes);
				$tag->setproperty('clasecss',$estilo_texto_normal);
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
				$tag->setproperty('clasecss',$estilo_texto_normal);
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
				$tag->setproperty('clasecss',$estilo_numero_normal);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				$total_dolares = $total_dolares + $arreglocomprobantes->[$x_comprobantes]{'UNIDADES'};
				
				#==== Detalle de la Columna total
				my $content="";
				my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'total'});
				$content=$numero->FormatoNumero('MONEDA');
			
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','importeto_' . $x_comprobantes);
				$tag->setproperty('clasecss',$estilo_numero_normal);
				$tag->setproperty('content', $content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				$total_pesos = $total_pesos + $arreglocomprobantes->[$x_comprobantes]{'total'};
				
				
				#==== Detalle de la Columna Cotización
				my $content="";
				my $numero = Std::Numero->new($arreglocomprobantes->[$x_comprobantes]{'COTIZACION'});
				$content=$numero->FormatoNumero('MONEDA',3);
				
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cotizacion_' . $x_comprobantes);
				$tag->setproperty('clasecss',$estilo_numero_normal);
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
				
				#==== Campo hidden cod_prove
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_cuit_provee_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'N_CUIT'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden cod_clasif
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_cod_clasif_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'COD_CLASIF'});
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

				#==== Campo hidden lote
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_id_lote_' . $x_comprobantes);
				$tag->setproperty('value', $lote_comp);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;	
				
				$Std::Config::debugging_digikol->ShowOnDebug('HIDDEN IMPORTE TO: ' . $arreglocomprobantes->[$x_comprobantes]{'total'} .  " <br>");
				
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
				
				
				#==== Campo hidden estado
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_estado_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'ESTADO'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
				#==== Campo hidden cotizacion
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','hidden');
				$tag->setproperty('name','hid_cotizacion_' . $x_comprobantes);
				$tag->setproperty('value', $arreglocomprobantes->[$x_comprobantes]{'COTIZACION'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html .= "   " . $tag->gethtml() . "\n" ;
				
								
				$listado_html .= "</tr>\n";
				
	 } ## For de comprobantes.

    

	if ($cantcomprobantes == 0)
		{$pantalla = "No hay comprobantes.";}
	else
		{
			$listado_html .= "<tr>\n";
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','finvacio1');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content', '');
			my $atributos=undef;
			$atributos->{'colspan'}='10';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			#==== Detalle de la Columna total
			my $content="";
			my $numero = Std::Numero->new($total_dolares);
			$content=$numero->FormatoNumero('MONEDA');
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','importedolfin');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content', $content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			my $content="";
			my $numero = Std::Numero->new($total_pesos);
			$content=$numero->FormatoNumero('MONEDA');
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','importepesosfin');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content', $content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin1');
			$tag->setproperty('clasecss',,$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content', '');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
				
			$listado_html .= "</tr>\n";	
			$listado_html .= "</table>\n";
			$pantalla = $listado_html;
		}
			

	return ($pantalla, $cantcomprobantes);
}

sub imprimoListadoCompPendExcel {

	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "ComprobantesPendientesdePago_" . $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/ComprobantesPendientesdePago.log ";
	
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
	    $worksheet->write($head_line, 1, 'T_COMP',			$header);
		$worksheet->write($head_line, 2, 'N_COMP' , 		$header);
	    $worksheet->write($head_line, 3, 'FECHA_EMIS', 		$header);
		$worksheet->write($head_line, 4, 'CUIT', 			$header);
		$worksheet->write($head_line, 5, 'ESTADO', 			$header);	
		$worksheet->write($head_line, 6, 'MONEDA',			$header);		
		$worksheet->write($head_line, 7, 'UNIDADES',		$f_price_head);		
		$worksheet->write($head_line, 8, 'TOTAL',			$f_price_head);	
					
		
		
	my $rec_line = $head_line + 1;	
	my $moneda = ""; 
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		# Armo Linea
		
		$worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'NOM_PROVEE'} , 	$f_text);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'T_COMP'}, 	  	$f_text);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'N_COMP'},    	$f_text);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'FECHA_EMIS'},  	$f_date);
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'CUIT'},   		$f_text); 
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'ESTADO'}, 		$f_text); 
		$moneda = "PESOS"; 
		if ($arreglo_listado->[$x_operaciones]{'MON_CTE'} eq "0" ) {
			$moneda = "DOLARES"; 
		}		
		$worksheet->write($rec_line, 6, $moneda, 	  										$f_text); 
		$worksheet->write($rec_line, 7, $arreglo_listado->[$x_operaciones]{'UNIDADES'}, 	$f_price); 
		$worksheet->write($rec_line, 8, $arreglo_listado->[$x_operaciones]{'total'}, 	  	$f_price); 
		
	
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
	my $fecha_pago_estimada	= shift;
	
	my $fecha_rango = "getdate()";
	
	if ( $fecha_pago_estimada )
	{
		$fecha_rango = $fecha_pago_estimada->getFecha('DB');
	}
	
	my $result = "";
	
	if ( $opcion_rango eq 1 )
	{
		#mayor a 7 Días
		$result = " AND DATEDIFF(DAY,comp.FECHA_EMIS,  '" . $fecha_rango . "') > 7 ";
	} elsif ( $opcion_rango eq 2 )	
		{
			#mayor a 21 Días
			$result = " AND DATEDIFF(DAY,comp.FECHA_EMIS, '" . $fecha_rango . "') > 21 ";
	} elsif ( $opcion_rango eq 3 )	
		{
			#mayor a 28 Días
			$result = " AND DATEDIFF(DAY,comp.FECHA_EMIS,  '" . $fecha_rango . "') > 28 ";
	} elsif ( $opcion_rango eq 4 )	
		{
			#mayor a 45 Días
			$result = " AND DATEDIFF(DAY,comp.FECHA_EMIS,  '" . $fecha_rango . "') > 45 ";
	}elsif ( $opcion_rango eq 5 )	
		{
			#mayor a 90 Días
			$result = " AND DATEDIFF(DAY,comp.FECHA_EMIS, '" . $fecha_rango . "') > 90 ";
		}
		
	return $result;	
}




sub ArmoComboRangoFechas {
	my $combotipo= Std::ComboOpciones->new('fecha_rango',''); 

	my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());

	$combotipo->addopcion('0','Sin rango');
	$combotipo->addopcion('1','mayor a 7 días');
	$combotipo->addopcion('2','mayor a 21 días');
	$combotipo->addopcion('3','mayor a 28 días');
	$combotipo->addopcion('4','mayor a 45 días');
	$combotipo->addopcion('5','mayor a 90 días');
	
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

sub ArmoComboSeleccion {

	my $selected	= shift;
	my $campo		= shift;
	
	
	my $combotipo= Std::ComboOpciones->new( $campo, $selected); 

	$combotipo->addopcion('P','Pagar');
	$combotipo->addopcion('N','No Pagar');
	$combotipo->addopcion('S','Sin Analizar');
	$combotipo->addopcion('','');
	
	
	return $combotipo;
}



sub ArmoComboComps {

	my $campo	= shift;
	
	my $combotipo= Std::ComboOpciones->new($campo, '', '', 'Y',5);

	##$combotipo->addopcion('','');
    $combotipo->addopcion('FAC', 'FAC');
	$combotipo->addopcion('N/C', 'N/C');
	$combotipo->addopcion('O/P', 'O/P');
	$combotipo->addopcion('PRO', 'PRO');
	$combotipo->addopcion('PRC', 'PRC');

	return $combotipo;
}

1;
