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
use Ope::Prestador;
use Ope::Articulo;
use Std::HTMLObject;
use Ope::PlanCuenta;					

my $conexionbd = Std::BD->conecto();

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="abm-items";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $grupo_usuario = $usuario->getGrupoUsuario(); 
my $param 					= Std::Parametros->new();
my $id_item_input			= $param->getparam("id_item");
my $id_sucursal_input		= $param->getparam("id_sucursal");
my $action					= $param->getparam("action");

if (!($action))
	{$action = "consulta";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();
if ($forminput->getfield('id_item'))
	{$id_item_input = $forminput->getfield('id_item');}
if ($forminput->getfield('id_sucursal'))
	{$id_sucursal_input = $forminput->getfield('id_sucursal');}	

my $txt_errores = "";
my $tipo_input	= "";


($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);

&PresentoPantalla($action, $txt_errores);

exit 1;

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
			
			my $item_aux = Ope::Articulo->new($conexionbd->conexion());

			my $camposform;
			my $validaciones="";
			my $txt_errores = "";
			
			$camposform->{'botonera'}= $item_aux->getBotonera($permisos, 'INICIAL');
			$camposform->{'detalle_template'}= 'Por favor, Seleccione una opcion para continuar';
			$camposform->{'txt_errores'}	= $txt_errores;
			
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
	
	}elsif($action eq "alta")
		{
			my $tempform = Std::Template->new();

			$tempform->setruta($Ope::Config::formitems);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";

			my $item_aux = Ope::Articulo->new($conexionbd->conexion());	
			
			my $id_sucursal;
			
			if ($id_sucursal_input){
				$id_sucursal = $id_sucursal_input;
			}else{
				$id_sucursal = $forminput->getfield('id_sucursal');
			}

			
			#==== Campo sucursal
			($camposform->{'id_sucursal'},$camposform->{'id_item'},$camposform->{'script_combos'})= 
										&armoComboSucursalesItems($id_sucursal,
																	$forminput->getfield('id_item'),
																	$usuario->getProperty('id_usuario'), ";reloadGrillaPuertos()");
					
			#==== Campo descripcion del articulo
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','descripcion');
			$campoaux->setproperty('value',$forminput->getfield('descripcion'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'descripcion'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
					
			#==== Campo sub_rubro
			my $v_subrubros	= Std::ComboTabla->new($conexionbd->conexion(),'id_sub_rubro', 'isa_sub_rubros_items' , 'id_sub_rubro' , 
																						'descripcion', '','','');
			$camposform->{'id_sub_rubro'}= $v_subrubros->gethtml('N');
			
			#==== Campo id_tipo
			my $v_id_tipo	= Std::ComboTabla->new($conexionbd->conexion(),'id_tipo', 'isa_tipo_items' , 'id_tipo' , 'descripcion', '','','');
			$camposform->{'id_tipo'}= $v_id_tipo->gethtml('N');
			
			#==== Campo id_unidad
			my $v_id_unidad	= Std::ComboTabla->new($conexionbd->conexion(),'id_unidad', 'isa_unidades' , 'id_unidad' , 'descripcion', '','','');
			$camposform->{'id_unidad'}= $v_id_unidad->gethtml('N');
			
			#==== Campo forma_calculo
			my $v_forma_calculo	= &ArmoComboFormula('forma_calculo', '');
			$camposform->{'forma_calculo'}= $v_forma_calculo->gethtml('N');
			
						
			#==== Campo formula
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','formula');
			$campoaux->setproperty('value',$forminput->getfield('formula'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'formula'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Campo calcula_x_default
			my $v_calcula_x_default	= &ArmoComboCalculo('calcula_x_default', '');
			$camposform->{'calcula_x_default'}= $v_calcula_x_default->gethtml('N');
			
			#==== Campo cant_x_default
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','cant_x_default');
			$campoaux->setproperty('value',$forminput->getfield('cant_x_default'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$camposform->{'cant_x_default'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Campo id_estado
			my $v_id_estado	= &ArmoComboEstado('id_estado', '');
			$camposform->{'id_estado'}= $v_id_estado->gethtml('N');
			
			#==== Campo id_tipo_facturacion
			my $v_id_tipo_facturacion	= &ArmoComboFacturacion('id_tipo_facturacion', '');
			$camposform->{'id_tipo_facturacion'}= $v_id_tipo_facturacion->gethtml('N');
		
		
			#==== Titulo del Campo detalle_voucher
			
			$camposform->{'titulo_voucher'} = '<tr>
													<td width="14%" class="celdatextoresaltado"></td>
													<td width="86%" class="celdatextoresaltado"></td>
												</tr>		
												<tr   >
													<td id="grilla_puertos" width="14%" colspan= "2"class="celdatextoresaltado"> ';
			$camposform->{'titulo_voucher'} 	.= 'Detalle del voucher:';
			($camposform->{'detalle_voucher'}, $validaciones )	= $item_aux->ArmoTablaPuertosVoucher($id_item_input,$forminput,$id_sucursal );
			
			$camposform->{'detalle_voucher'} .= '</td>
													</tr>
												<tr>
													<td width="14%" class="celdatextoresaltado"></td>
													<td width="86%" class="celdatextoresaltado"></td>
												</tr> ';
			
			
			
			#==== Campo bonificable
			my $v_id_estado	= &ArmoComboBonificable('bonificable', '');
			$camposform->{'bonificable'}= $v_id_estado->gethtml('N');
			
						
			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'txt_botonera'}	= $item_aux->getBotonera($permisos, 'INICIAL');
		
			
			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Guardar');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			$camposform->{'nombres_x_cliente'} = '';							   

			$camposform->{'action_form'}	= $Ope::Config::cgiitems . "?action=guardar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "guardar")
		{
			#Grabo la cotización por Default
			my $item_aux	= Ope::Articulo->new($conexionbd->conexion());
			
			$Std::Config::debugging_digikol->ShowOnDebug('ID deITEM en guradar : x' .  $forminput->getfield('id_item') . 'x  <br>'); 
			$item_aux->setProperty('id_sucursal',		 $forminput->getfield('id_sucursal'));
			$item_aux->setProperty('id_item',			 $forminput->getfield('id_item'));
			$item_aux->setProperty('descripcion',		 $forminput->getfield('descripcion'));	
			$item_aux->setProperty('id_sub_rubro',		 $forminput->getfield('id_sub_rubro'));
			$item_aux->setProperty('id_tipo',			 $forminput->getfield('id_tipo'));
			$item_aux->setProperty('id_unidad',			 $forminput->getfield('id_unidad'));
			$item_aux->setProperty('forma_calculo',		 $forminput->getfield('forma_calculo'));
			$item_aux->setProperty('formula',			 $forminput->getfield('formula'));
			$item_aux->setProperty('calcula_x_default',  $forminput->getfield('calcula_x_default'));
			$item_aux->setProperty('bonificable',  		 $forminput->getfield('bonificable'));
			if (  $forminput->getfield('cant_x_default') eq "")
			{
				$item_aux->setProperty('cant_x_default',	 0);
			}else{	
				$item_aux->setProperty('cant_x_default',	 $forminput->getfield('cant_x_default'));
			}	
			$item_aux->setProperty('id_estado',			 $forminput->getfield('id_estado'));
			$item_aux->setProperty('id_tipo_facturacion',$forminput->getfield('id_tipo_facturacion'));

			my $errores="";
			
			my $query_tran    = Std::Query->new($conexionbd->{'CONEXION'});
			
			$query_tran->inittran(); 	
	
			$item_aux->deleteVouchersPuertos($query_tran);		

			my $cant_rec = $forminput->getfield('cant_puertos');
			
			for ( my $x_rec=0; $x_rec < $cant_rec ; $x_rec++)
			{
													
				$item_aux->setProperty('id_puerto',	$forminput->getfield('id_puerto_' . $x_rec));
				
				my $detalle_voucher = $forminput->getfield('detalle_voucher_' . $x_rec);
				
				$item_aux->setProperty('detalle_voucher', $detalle_voucher);

				# #Grabo
				if ($detalle_voucher){
					$errores .= $item_aux->graboDetalleVoucher($query_tran);
				}
				
			}		
			
			my $item_exist	= Ope::Articulo->new($conexionbd->conexion()
			                                    , $item_aux->getProperty('id_sucursal')
			                                    , $item_aux->getProperty('id_item')
												);
			if ($item_exist->getProperty('id_item') ne "") {
				$errores = "El item ya fue ingresado previamente.<br>";
			} else { 
				$Std::Config::debugging_digikol->ShowOnDebug('ID deITEM en guradar : x' . $item_aux->getProperty('id_item') . 'x  <br>'); 
				$errores.=$item_aux->graboItem();
			}

			$Std::Config::debugging_digikol->ShowOnDebug('Insert isa_items : x' . $errores . 'x  <br>'); 			
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la generación del item:<br><br>" . $errores . "<br>" ;
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
				
				}
			else
				{
					$query_tran->committran();
					$pantalla = "El item se ha generado con éxito.<br><br>Para visualizarlo <a href=\"" . $Ope::Config::cgiitems .
																"?action=view&id_sucursal=" . $item_aux->getProperty('id_sucursal') . 
																"&id_item=" . $item_aux->getProperty('id_item') . "\">Click Aquí</a>";}
				if ($forminput->getfield('id_sucursal') eq 7 or $forminput->getfield('id_sucursal') eq 8){
					$pantalla .= "<br><br><br>Para cargar nombre de item por cliente <a href=\"" . $Ope::Config::cgiitems .
																"?action=add_nombre&id_sucursal=" . $item_aux->getProperty('id_sucursal') . 
																"&id_item=" . $item_aux->getProperty('id_item') . "\">Click Aquí</a>";					}
																
												
		}
	elsif ($action eq "actualizar")
		{
			#Grabo la cotización por Default
			
			
			$Std::Config::debugging_digikol->ShowOnDebug('sucursal hidden : ' . $forminput->getfield('id_sucursal_h') . '  <br>');
			$Std::Config::debugging_digikol->ShowOnDebug('item hidden : ' . $forminput->getfield('id_item_h') . '  <br>');
			$Std::Config::debugging_digikol->ShowOnDebug('id_sucursal_input : x' . $id_sucursal_input . 'x  <br>');
			$Std::Config::debugging_digikol->ShowOnDebug('id_item_input: x' . $id_item_input . 'x  <br>');
			my $item_aux	= Ope::Articulo->new($conexionbd->conexion());
			$item_aux->setProperty('id_sucursal',		 $id_sucursal_input);
			$item_aux->setProperty('id_item',			 $id_item_input);
			$item_aux->setProperty('descripcion',		 $forminput->getfield('descripcion'));
			$item_aux->setProperty('id_sub_rubro',		 $forminput->getfield('id_sub_rubro'));
			$item_aux->setProperty('id_tipo',			 $forminput->getfield('id_tipo'));
			$item_aux->setProperty('id_unidad',			 $forminput->getfield('id_unidad'));
			$item_aux->setProperty('forma_calculo',		 $forminput->getfield('forma_calculo'));
			$item_aux->setProperty('formula',			 $forminput->getfield('formula'));
			$item_aux->setProperty('calcula_x_default',  $forminput->getfield('calcula_x_default'));
			$item_aux->setProperty('bonificable',  		 $forminput->getfield('bonificable'));
			$item_aux->setProperty('id_usuario',  		 $usuario->getProperty('id_usuario'));
		
			my $errores="";
		
			my $query_tran    = Std::Query->new($conexionbd->{'CONEXION'});
			
			$query_tran->inittran(); 	
	
			$item_aux->deleteVouchersPuertos($query_tran);		

			my $cant_rec = $forminput->getfield('cant_puertos');
			
			for ( my $x_rec=0; $x_rec < $cant_rec ; $x_rec++)
			{
													
				$item_aux->setProperty('id_puerto',	$forminput->getfield('id_puerto_' . $x_rec));
				
				my $detalle_voucher = $forminput->getfield('detalle_voucher_' . $x_rec);
				
				$item_aux->setProperty('detalle_voucher', $detalle_voucher);

				# #Grabo
				if ($detalle_voucher){
					$errores .= $item_aux->graboDetalleVoucher($query_tran);
				}
				
			}		
			
			if (  $forminput->getfield('cant_x_default') eq "")
			{
				$item_aux->setProperty('cant_x_default',	 0);
			}else{	
				$item_aux->setProperty('cant_x_default',	 $forminput->getfield('cant_x_default'));
			}	
			$item_aux->setProperty('id_estado',			 $forminput->getfield('id_estado'));
			$item_aux->setProperty('id_tipo_facturacion',$forminput->getfield('id_tipo_facturacion'));
			$item_aux->setProperty('detalle_voucher',$forminput->getfield('detalle_voucher'));

			$errores.=$item_aux->actualizoItem();
			
			$Std::Config::debugging_digikol->ShowOnDebug('Update isa_items : x' . $errores . 'x  <br>'); 
			
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la modificacion del item:<br><br>" . $errores;
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
				
				}
			else
				{
					$query_tran->committran();

					$pantalla = "El item se ha modificado con éxito.<br><br>Para visualizarlo <a href=\"" . $Ope::Config::cgiitems .
																"?action=view&id_sucursal=" . $item_aux->getProperty('id_sucursal') . 
																"&id_item=" . $item_aux->getProperty('id_item') . "\">Click Aquí</a>";}
		}	
	elsif ($action eq "view")
		{
		
			my $item_aux = Ope::Articulo->new($conexionbd->conexion(), $id_sucursal_input, $id_item_input);
			
			my $tempform = Std::Template->new();
			
			$item_aux->getCodTango();							

			$tempform->setruta($Ope::Config::formitems);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";
			
		    # id_sucursal
			my $v_combo_sucursales	= Std::ComboTabla->new($conexionbd->conexion(),'id_sucursal', 'isa_sucursales' , 'id_sucursal' , 'nombre_sucursal', $id_sucursal_input ,'','');
			$camposform->{'id_sucursal'}= $v_combo_sucursales->gethtml('', 'consulta');
			
			my $tabla = $item_aux->getProperty('nombre_db') . "." . $item_aux->getProperty('schema_db') . "." .
										$Tango::Config::tablaarticulos; 
			$Std::Config::debugging_digikol->ShowOnDebug("TABLA : ". $tabla . " <br>");
			#==== Campo ID_ITEM
			my $v_combo_items_tango	= Std::ComboTabla->new($conexionbd->conexion(),'id_item', $tabla . " WHERE  perfil != 'N'" , 'ID_STA11' , 
																						'DESCRIPCIO', $id_item_input,'','');
			$camposform->{'id_item'}= $v_combo_items_tango->gethtml('', 'consulta'). " (".$item_aux->getProperty('cod_tango').")";
			
            #==== Campo descripcion del articulo
			$camposform->{'descripcion'} 	= $item_aux->getProperty('descripcion');
			
					
			#==== Campo sub_rubro
			my $v_subrubros	= Std::ComboTabla->new($conexionbd->conexion(),'id_sub_rubro', 'isa_sub_rubros_items' , 'id_sub_rubro' , 
																						'descripcion', $item_aux->getProperty('id_sub_rubro'),'','');
			$camposform->{'id_sub_rubro'}= $v_subrubros->gethtml('', 'consulta');
			
			#==== Campo id_tipo
			my $v_id_tipo	= Std::ComboTabla->new($conexionbd->conexion(),'id_tipo', 'isa_tipo_items' , 'id_tipo' , 'descripcion', $item_aux->getProperty('id_tipo'),'','');
			$camposform->{'id_tipo'}= $v_id_tipo->gethtml('', 'consulta');
			
			#==== Campo id_unidad
			my $v_id_unidad	= Std::ComboTabla->new($conexionbd->conexion(),'id_unidad', 'isa_unidades' , 'id_unidad' , 'descripcion', $item_aux->getProperty('id_unidad'),'','');
			$camposform->{'id_unidad'}= $v_id_unidad->gethtml('', 'consulta');
			
			#==== Campo forma_calculo
			my $v_forma_calculo	= &ArmoComboFormula('forma_calculo', $item_aux->getProperty('forma_calculo'));
			$camposform->{'forma_calculo'}= $v_forma_calculo->getdescripcion($item_aux->getProperty('forma_calculo'));
			
						
			#==== Campo formula
			$camposform->{'formula'} 	= $item_aux->getProperty('formula');
			
			
			#==== Campo calcula_x_default
			my $v_calcula_x_default	= &ArmoComboCalculo('calcula_x_default', $item_aux->getProperty('calcula_x_default'));
			$camposform->{'calcula_x_default'}= $v_calcula_x_default->getdescripcion($item_aux->getProperty('calcula_x_default'));
			
			#==== Campo cant_x_default
			$camposform->{'cant_x_default'} 	= $item_aux->getProperty('cant_x_default');
			
			
			#==== Campo id_estado
			my $v_id_estado	= &ArmoComboEstado('id_estado', $item_aux->getProperty('id_estado'));
			$camposform->{'id_estado'}= $v_id_estado->getdescripcion($item_aux->getProperty('id_estado'));
			
			#==== Campo id_tipo_facturacion
			my $v_id_tipo_facturacion	= &ArmoComboFacturacion('id_tipo_facturacion', $item_aux->getProperty('id_tipo_facturacion'));
			$camposform->{'id_tipo_facturacion'}= $v_id_tipo_facturacion->getdescripcion($item_aux->getProperty('id_tipo_facturacion'));
			
			#==== Titulo del Campo detalle_voucher
			$camposform->{'titulo_voucher'} = '<tr>
													<td width="14%" class="celdatextoresaltado"></td>
													<td width="86%" class="celdatextoresaltado"></td>
												</tr>		
												<tr>
													<td width="14%" colspan= "2"  class="celdatextoresaltado"> ';
			$camposform->{'titulo_voucher'} 	.= 'Detalle del voucher:';
			($camposform->{'detalle_voucher'}, $validaciones )	= $item_aux->ArmoTablaPuertosVoucher($id_item_input,$forminput,$id_sucursal_input, 'disabled' );
			
			$camposform->{'detalle_voucher'} .= '</td>
													</tr>
												<tr>
													<td width="14%" class="celdatextoresaltado"></td>
													<td width="86%" class="celdatextoresaltado"></td>
												</tr> ';
			
			#==== Campo bonificable
			my $v_bonificable	= &ArmoComboBonificable('bonificable', $item_aux->getProperty('bonificable'));
			$camposform->{'bonificable'}= $v_bonificable->getdescripcion($item_aux->getProperty('bonificable'));
			
		
			if ($id_sucursal_input eq '7' or $id_sucursal_input eq '8' ){
				$camposform->{'nombres_x_cliente'} = "<br><br><a href=\"" . $Ope::Config::cgiitems .
																"?action=add_nombre&id_sucursal=" . $item_aux->getProperty('id_sucursal') . 
																"&id_item=" . $item_aux->getProperty('id_item') . "\">Ver nombres por cliente</a>";	
			}else{
				$camposform->{'nombres_x_cliente'} = '';
			}																			
			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'boton'}	= '';
			$camposform->{'txt_botonera'}	= $item_aux->getBotonera($permisos, 'FULL');
			$camposform->{'script_combos'}	= '';

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();

	}
	elsif($action eq "consulta")
		{
			my $tempform = Std::Template->new();

			$tempform->setruta($Ope::Config::formitems);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";

			my $item_aux = Ope::Articulo->new($conexionbd->conexion());	
			#==== Campo Puerto
			($camposform->{'id_sucursal'},$camposform->{'id_item'},$camposform->{'script_combos'})= 
										&armoComboSucursalesItems("" ,"", 
															$usuario->getProperty('id_usuario'));
										
            #==== Campo descripcion del articulo
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','descripcion');
			$campoaux->setproperty('value',$forminput->getfield('descripcion'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'descripcion'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
					
			#==== Campo sub_rubro
			my $v_subrubros	= Std::ComboTabla->new($conexionbd->conexion(),'id_sub_rubro', 'isa_sub_rubros_items' , 'id_sub_rubro' , 
																						'descripcion', '','','');
			$camposform->{'id_sub_rubro'}= $v_subrubros->gethtml('Y');
			
			#==== Campo id_tipo
			my $v_id_tipo	= Std::ComboTabla->new($conexionbd->conexion(),'id_tipo', 'isa_tipo_items' , 'id_tipo' , 'descripcion', '','','');
			$camposform->{'id_tipo'}= $v_id_tipo->gethtml('Y');
			
			#==== Campo id_unidad
			my $v_id_unidad	= Std::ComboTabla->new($conexionbd->conexion(),'id_unidad', 'isa_unidades' , 'id_unidad' , 'descripcion', '','','');
			$camposform->{'id_unidad'}= $v_id_unidad->gethtml('Y');
			
			#==== Campo forma_calculo
			my $v_forma_calculo	= &ArmoComboFormula('forma_calculo', '');
			$camposform->{'forma_calculo'}= $v_forma_calculo->gethtml('Y');
			
						
			#==== Campo formula
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','formula');
			$campoaux->setproperty('value',$forminput->getfield('formula'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'formula'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Campo calcula_x_default
			my $v_calcula_x_default	= &ArmoComboCalculo('calcula_x_default', '');
			$camposform->{'calcula_x_default'}= $v_calcula_x_default->gethtml('Y');
			
			#==== Campo cant_x_default
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','cant_x_default');
			$campoaux->setproperty('value',$forminput->getfield('cant_x_default'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$camposform->{'cant_x_default'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Campo id_estado
			my $v_id_estado	= &ArmoComboEstado('id_estado', '');
			$camposform->{'id_estado'}= $v_id_estado->gethtml('Y');
			
			#==== Campo id_tipo_facturacion
			my $v_id_tipo_facturacion	= &ArmoComboFacturacion('id_tipo_facturacion', '');
			$camposform->{'id_tipo_facturacion'}= $v_id_tipo_facturacion->gethtml('Y');
			
			#==== Titulo del Campo detalle_voucher - Aca va vacío para que no aparezca en el buscador
			$camposform->{'titulo_voucher'} 	= '';
			#==== Campo detalle_voucher - Aca va vacío para que no aparezca en el buscador
			$camposform->{'detalle_voucher'} 	= '';
			
			#==== Campo bonificable
			my $v_bonificable	= &ArmoComboBonificable('bonificable', '');
			$camposform->{'bonificable'}= $v_bonificable->gethtml('Y');
			
			$camposform->{'nombres_x_cliente'} = ''; 
											
			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'txt_botonera'}	= $item_aux->getBotonera($permisos, 'INICIAL');
			

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Ope::Config::cgiitems . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "edit")
		{
		
			my $item_aux = Ope::Articulo->new($conexionbd->conexion(), $id_sucursal_input, $id_item_input);
			my $tempform = Std::Template->new();

			$tempform->setruta($Ope::Config::formitems);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";
			
			$item_aux->getCodTango();							
			
			$camposform->{'id_sucursal'}= $item_aux->getProperty('nombre_sucursal');
			$camposform->{'id_item'}	= "(" . $item_aux->getProperty('id_item') . ") " . $item_aux->getProperty('descripcion') . " (".$item_aux->getProperty('cod_tango').")";
					
			
            #==== Campo descripcion del articulo
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','descripcion');
			$campoaux->setproperty('value',$item_aux->getProperty('descripcion'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'descripcion'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
					
			#==== Campo sub_rubro
			my $v_subrubros	= Std::ComboTabla->new($conexionbd->conexion(),'id_sub_rubro', 'isa_sub_rubros_items' , 'id_sub_rubro' , 
																						'descripcion', $item_aux->getProperty('id_sub_rubro'),'','');
			$camposform->{'id_sub_rubro'}= $v_subrubros->gethtml('N');
			
			#==== Campo id_tipo
			my $v_id_tipo	= Std::ComboTabla->new($conexionbd->conexion(),'id_tipo', 'isa_tipo_items' , 'id_tipo' , 'descripcion',$item_aux->getProperty('id_tipo') ,'','');
			$camposform->{'id_tipo'}= $v_id_tipo->gethtml('N');
			
			#==== Campo id_unidad
			my $v_id_unidad	= Std::ComboTabla->new($conexionbd->conexion(),'id_unidad', 'isa_unidades' , 'id_unidad' , 'descripcion', $item_aux->getProperty('id_unidad'),'','');
			$camposform->{'id_unidad'}= $v_id_unidad->gethtml('N');
			
			#==== Campo forma_calculo
			my $v_forma_calculo	= &ArmoComboFormula('forma_calculo', $item_aux->getProperty('forma_calculo'));
			$camposform->{'forma_calculo'}= $v_forma_calculo->gethtml('N');
			
						
			#==== Campo formula
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','formula');
			$campoaux->setproperty('value',$item_aux->getProperty('formula'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'formula'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Campo calcula_x_default
			my $v_calcula_x_default	= &ArmoComboCalculo('calcula_x_default', $item_aux->getProperty('calcula_x_default'));
			$camposform->{'calcula_x_default'}= $v_calcula_x_default->gethtml('N');
			
			#==== Campo cant_x_default
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','cant_x_default');
			$campoaux->setproperty('value',$item_aux->getProperty('cant_x_default'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$camposform->{'cant_x_default'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Campo id_estado
			my $v_id_estado	= &ArmoComboEstado('id_estado', $item_aux->getProperty('id_estado'));
			$camposform->{'id_estado'}= $v_id_estado->gethtml('N');
			
			#==== Campo id_tipo_facturacion
			my $v_id_tipo_facturacion	= &ArmoComboFacturacion('id_tipo_facturacion', $item_aux->getProperty('id_tipo_facturacion'));
			$camposform->{'id_tipo_facturacion'}= $v_id_tipo_facturacion->gethtml('N');

			#==== Titulo del Campo detalle_voucher
			
			$camposform->{'titulo_voucher'} = '<tr>
													<td width="14%" class="celdatextoresaltado"></td>
													<td width="86%" class="celdatextoresaltado"></td>
												</tr>		
												<tr>
													<td width="14%" colspan= "2"  class="celdatextoresaltado"> ';
			$camposform->{'titulo_voucher'} 	.= 'Detalle del voucher:';
			($camposform->{'detalle_voucher'}, $validaciones )	= $item_aux->ArmoTablaPuertosVoucher($id_item_input,$forminput,$id_sucursal_input );
			
			$camposform->{'detalle_voucher'} .= '</td>
													</tr>
												<tr>
													<td width="14%" class="celdatextoresaltado"></td>
													<td width="86%" class="celdatextoresaltado"></td>
												</tr> ';
			
			
			if ($grupo_usuario eq 'adm'){
				#==== Campo bonificable
				my $v_bonificable	= &ArmoComboBonificable('bonificable', $item_aux->getProperty('bonificable'));
				$camposform->{'bonificable'}= $v_bonificable->gethtml('N');
			}else{
				if ($item_aux->getProperty('bonificable') eq '1'){
					$camposform->{'bonificable'}= 'SI';
				}else{
					$camposform->{'bonificable'}= 'NO';
				}
			}

			if ($id_sucursal_input eq '7' or $id_sucursal_input eq '8'){
				$camposform->{'nombres_x_cliente'} = "<br><br><a href=\"" . $Ope::Config::cgiitems .
																"?action=add_nombre&id_sucursal=" . $item_aux->getProperty('id_sucursal') . 
																"&id_item=" . $item_aux->getProperty('id_item') . "\">Ver nombres por cliente</a>";	
			}else{
				$camposform->{'nombres_x_cliente'} = '';
			}
			
			
			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'txt_botonera'}	= $item_aux->getBotonera($permisos, 'FULL');
			$camposform->{'script_combos'}	= ""; 
			

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Actualizar');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			
			$camposform->{'action_form'}	= $Ope::Config::cgiitems . "?action=actualizar&id_sucursal=" . $id_sucursal_input . "&id_item=" . $id_item_input;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
		elsif ($action eq "add_nombre")
		{
		
			my $item_aux = Ope::Articulo->new($conexionbd->conexion(), $id_sucursal_input, $id_item_input);
			my $tempform = Std::Template->new();
			 # todoss los planes activos

			$tempform->setruta($Ope::Config::formitemsnombrecliente);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";
			
			# $item_aux->getCodTango();
			
			# $camposform->{'id_sucursal'}= $item_aux->getProperty('nombre_sucursal');
			# $camposform->{'id_item'}	= "(" . $item_aux->getProperty('id_item') . ") " . $item_aux->getProperty('descripcion') . " (".$item_aux->getProperty('cod_tango').")";
					
			

			#==== Titulo del Campo detalle_voucher
			
			$camposform->{'titulo_voucher'} = '<tr>
													<td width="14%" class="celdatextoresaltado">Nombre Item:</td>
													<td width="86%" class="celdatextoresaltado">'
													.$item_aux->getProperty('descripcion').'</td>
												</tr>		
												<tr>
													<td width="14%" colspan= "2"  class="celdatextoresaltado"> ';
			($camposform->{'detalle_voucher'}, $validaciones )	= 
						$item_aux->ArmoTablaItemsPlanCuenta();
			
			$camposform->{'detalle_voucher'} .= '</td>
													</tr>
												<tr>
													<td width="14%" class="celdatextoresaltado"></td>
													<td width="86%" class="celdatextoresaltado"></td>
												</tr> ';
			
			
			# if ($grupo_usuario eq 'adm'){
				# #==== Campo bonificable
				# my $v_bonificable	= &ArmoComboBonificable('bonificable', $item_aux->getProperty('bonificable'));
				# $camposform->{'bonificable'}= $v_bonificable->gethtml('N');
			# }else{
				# if ($item_aux->getProperty('bonificable') eq '1'){
					# $camposform->{'bonificable'}= 'SI';
				# }else{
					# $camposform->{'bonificable'}= 'NO';
				# }
			# }

			

			
			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'txt_botonera'}	= $item_aux->getBotonera($permisos, 'FULL');
			$camposform->{'script_combos'}	= ""; 
			

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Guardar');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			
			$camposform->{'action_form'}	= $Ope::Config::cgiitems . "?action=guardar_nombre&id_sucursal=" . $id_sucursal_input . "&id_item=" . $id_item_input;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
		elsif ($action eq "guardar_nombre")
		{
		
			
			$Std::Config::debugging_digikol->ShowOnDebug('id_sucursal_input : x' . $id_sucursal_input . 'x  <br>');
			$Std::Config::debugging_digikol->ShowOnDebug('id_item_input: x' . $id_item_input . 'x  <br>');
			my $planCuentaAux	= Ope::PlanCuenta->new($conexionbd->conexion());
			
			$planCuentaAux->setProperty('id_sucursal',		 $id_sucursal_input);
			$planCuentaAux->setProperty('id_item', $id_item_input);
			
			my $errores="";
		
			my $query_tran    = Std::Query->new($conexionbd->{'CONEXION'});
			$query_tran->inittran(); 	
			my $cant_rec = $forminput->getfield('cantclientes');
			
			for ( my $x_rec=0; $x_rec < $cant_rec ; $x_rec++)
			{
													
				
				my $nombre_item = $forminput->getfield('nombre_item_' . $x_rec);
				my $id_depto = $forminput->getfield('id_depto' . $x_rec);
				my $id_plan = $forminput->getfield('id_plan_' . $x_rec);

				$planCuentaAux->setProperty('nombre_item', $nombre_item);
				$planCuentaAux->setProperty('id_depto', $id_depto);
				$planCuentaAux->setProperty('id_plancuentas', $id_plan);
				
				
				$planCuentaAux->deleteNombreItemPlanCuentas($query_tran);		

				# #Grabo
				if ($nombre_item){
					$errores .= $planCuentaAux->graboItemNombrePlanCuentas($query_tran);
				}
				
			}		
			
			
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la modificacion de los nombres del item:<br><br>" . $errores;
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
				
				}
			else
				{
					$query_tran->committran();

					$pantalla = "Los nombres del item se han modificado con éxito.<br><br>Para visualizar el item <a href=\"" . $Ope::Config::cgiitems .
																"?action=view&id_sucursal=" . $planCuentaAux->getProperty('id_sucursal') . 
																"&id_item=" . $id_item_input . "\">Click Aquí</a>";}

		}		
 	elsif ($action eq "delete")
		{
			my $item_aux = Ope::Articulo->new($conexionbd->conexion(), $id_sucursal_input, $id_item_input);

			my $errores="";
			$errores.=$item_aux->borroItem();
			
			$Std::Config::debugging_digikol->ShowOnDebug('Delete isa_items : x' . $errores . 'x  <br>'); 
			
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al eliminar el item:<br><br>" . $errores;
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
				
				}
			else
				{$pantalla = "El item se ha borrado con éxito.<br><br>Para continuar <a href=\"" . $Ope::Config::cgiitems .
																"?action=select\">Click Aquí</a>";}
		}
		elsif ($action eq "listar")
		{
			my $tempform = Std::Template->new();

			$tempform->setruta($Seg::Config::baseabmgenerico);
			$tempform->setheaderhtml(0);
			
			my $item_aux = Ope::Articulo->new($conexionbd->conexion());
			
			my $cant_items 		= 0;
			my $arreglo_items;
			
			my $camposform;
			my $validaciones="";
			my $txt_errores = "";
			
			($cant_items, $arreglo_items) = &ArmoConsulta($forminput);
			
			if ( $cant_items eq '0')
			{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">No hay items para la selección realizada <br><br>" ;
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			}
			else{
				$pantalla = &listoItems($cant_items, $arreglo_items);
			}
			 
			$camposform->{'botonera'}= $item_aux->getBotonera($permisos, 'INICIAL');
			$camposform->{'detalle_template'}= $pantalla;
			$camposform->{'txt_errores'}	= $txt_errores;
			
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
			
			
				
		}		
		elsif ($action eq "actualizarGrillaPuertos")
		{
			
			#==== Titulo del Campo detalle_voucher
			
			my $item_aux = Ope::Articulo->new($conexionbd->conexion(), $id_sucursal_input, $id_item_input);

			my $camposform;
			
			my $validaciones="";
			

			$camposform->{'titulo_voucher'} = '<td id="grilla" width="14%" colspan= "2"  class="celdatextoresaltado"> ';
			$camposform->{'titulo_voucher'} 	.= 'Detalle del voucher:';
			($camposform->{'detalle_voucher'}, $validaciones )	= $item_aux->ArmoTablaPuertosVoucher($id_item_input,$forminput,$id_sucursal_input );
			
			$camposform->{'detalle_voucher'} .= '</td>';
			

			
			$pantalla .= $camposform->{'titulo_voucher'}.$camposform->{'detalle_voucher'};	
			
			$tipo_input = 'popup';
					
		}
	else
		{my $pantalla = "Acción Inválida";}

	#===== ARMO PANTALLA
	
	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	
	   if ($tipo_input eq "popup")
		{$mensaje->settemplate($Std::Config::templatehelppopup);}
		
	$mensaje->setusuario($usuario);
	$mensaje->settitulo('ABM Items');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();
	
	return 1;
}

sub ArmoConsulta {

	my $forminput 	= shift;
	
	my $sucursal_aux	= Ope::Sucursal->new($conexionbd->conexion(), $forminput->getfield('id_sucursal'));
	my $queryst = "";
    
    $queryst.="SELECT ii.*, isu.nombre_sucursal, isr.descripcion as nombre_subrubro, art.cod_articu ";
	$queryst.="FROM isa_items ii, isa_sucursales isu, isa_sub_rubros_items isr , ".$sucursal_aux->getProperty('dblink')."STA11 art ";
	$queryst.="WHERE 1 = 1 "; 
	$queryst.=" AND  ii.id_sucursal = isu.id_sucursal "; 
	$queryst.=" AND  ii.id_sub_rubro = isr.id_sub_rubro ";
	$queryst.=" AND  art.id_sta11 = ii.id_item and ii.id_sucursal = ".$forminput->getfield('id_sucursal')."";							  
	# Filtros
	if ($forminput->getfield('id_sucursal') ne "")
		{$queryst.="  AND ii.id_sucursal = " . $forminput->getfield('id_sucursal');}

	if ($forminput->getfield('id_item') ne "" && $forminput->getfield('id_item') ne '0')
		{$queryst.="  AND ii.id_item = '" . $forminput->getfield('id_item') . "' ";}
	
	if ($forminput->getfield('descripcion') ne "")
		{$queryst.="  AND ii.descripcion like '%" . $forminput->getfield('descripcion') . "%' ";}
		
	if ($forminput->getfield('id_sub_rubro') ne "")
		{$queryst.="  AND ii.id_sub_rubro = '" . $forminput->getfield('id_sub_rubro') . "'";}

	if ($forminput->getfield('id_tipo') ne "" ) 
		{$queryst.="  AND ii.id_tipo = '" . $forminput->getfield('id_tipo') . "'";}
		
	if ($forminput->getfield('id_unidad') ne "" ) 
		{$queryst.="  AND ii.id_unidad = '" . $forminput->getfield('id_unidad') . "'";}
	
	if ($forminput->getfield('forma_calculo') ne "" ) 
		{$queryst.="  AND ii.forma_calculo = '" . $forminput->getfield('forma_calculo') . "' ";}
	
	if ($forminput->getfield('formula') ne "" ) 
		{$queryst.="  AND ii.formula like '%" . $forminput->getfield('formula') . "%'";}
	
	if ($forminput->getfield('calcula_x_default') ne "" ) 
		{$queryst.="  AND ii.calcula_x_default = '" . $forminput->getfield('calcula_x_default') . "'";}
	
	if ($forminput->getfield('cant_x_default') ne "" ) 
		{$queryst.="  AND ii.cant_x_default = " . $forminput->getfield('cant_x_default');}

	if ($forminput->getfield('id_estado') ne "" ) 
		{$queryst.="  AND ii.id_estado = '" . $forminput->getfield('id_estado') . "'";}
	
	if ($forminput->getfield('id_tipo_facturacion') ne "" ) 
		{$queryst.="  AND ii.id_tipo_facturacion = '" . $forminput->getfield('id_tipo_facturacion') . "'";}
	
	if ($forminput->getfield('detalle_voucher') ne "" ) 
		{$queryst.="  AND ii.detalle_voucher = '" . $forminput->getfield('detalle_voucher') . "'";}
	
	if ($forminput->getfield('bonificable') ne "" && $forminput->getfield('bonificable') ne '0')
		{$queryst.="  AND ii.bonificable = '" . $forminput->getfield('bonificable') . "' ";}
	
				
    $queryst.=" ORDER BY ii.id_sucursal,ii.descripcion ASC "; 
			
	$Std::Config::debugging_digikol->ShowOnDebug('Listado ISA ITEMS: ' . $queryst . '  <br>');                         
	my $query_items	= Std::Query->new($conexionbd->conexion());
	$query_items->querymultiple($queryst);
	my $arreglo_items		= $query_items->getfilas();		   
	my $cant_items			= $query_items->getcantfilas();
	
	
	return ( $cant_items, $arreglo_items);  
}


sub armoComboSucursalesItems {

	my $sucursal_selected	= shift;
	my $item_selected		= shift;
	my $id_usuario			= shift;
	my $on_change			= shift;
	#===== SUCURSALES

    my $query = Std::Query->new($conexionbd->conexion());

    my $query_stmt  = "";
    $query_stmt   = "SELECT * "; 
    $query_stmt   .= " FROM  isa_sucursales isuc, seg_sucursalesusuarios usuc  "; 
	$query_stmt   .= " WHERE isuc.id_sucursal = usuc.id_sucursal ";
	$query_stmt   .= "   AND usuc.id_usuario = '" . $id_usuario . "' ";
	$query_stmt   .= " ORDER BY isuc.id_sucursal ";

	$Std::Config::debugging_digikol->ShowOnDebug('QUERY SUCURSALES: ' . $query_stmt . '  <br>');  
    $query->querymultiple($query_stmt);
        
    my $filas_sucursales=$query->getfilas();
    my $cantfilas_sucursales=$query->getcantfilas();

	if ($sucursal_selected eq "")
		{$sucursal_selected = $filas_sucursales->[0]{'id_sucursal'};}
		
	my $txt_combosucursales="";
	my $txt_java="";
	my $txt_comboitems="";

	##===== Inicializo Combos
	$txt_combosucursales.="<SELECT id = \"id_sucursal\" name=\"id_sucursal\" onChange=\"redirect(this.options.selectedIndex)".$on_change."\" >\n";
	$txt_comboitems		.="<SELECT name=\"id_item\" id=\"id_item\" >\n";

	##===== Inicializo Script

	$txt_java.="<SCRIPT>\n";
	$txt_java.="	<!--\n";
	$txt_java.="	var groups=document.abm_item.id_sucursal.options.length\n";
	$txt_java.="	var group=new Array(groups)\n";
	$txt_java.="	for (i=0; i<groups; i++)\n";
	$txt_java.="	group[i]=new Array()\n";
			        			
    for (my $indice_sucursal=0; $indice_sucursal<$cantfilas_sucursales; $indice_sucursal++) {
   			
   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
   				{
   					$txt_combosucursales.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\" selected>
												" . $filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";
		
					if (!$item_selected)
		   			 	{$txt_comboitems.="<option value=\"0\" selected> </option>\n";}
		  			else
		       			{$txt_comboitems.="<option value=\"0\"> </option>\n";}
   				}
   			else
	   			{$txt_combosucursales.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\">
										" . $filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";}

		    my $query = Std::Query->new($conexionbd->conexion());
		
			my $base 	= $filas_sucursales->[$indice_sucursal]{'nombre_db'};
			my $schema 	= $filas_sucursales->[$indice_sucursal]{'schema_db'};
		    my $query_stmt  = "";
		    $query_stmt   = "SELECT ID_STA11 as id_item , * , DESCRIPCIO + ' (' + COD_ARTICU COLLATE Modern_Spanish_CI_AI + ')' as desc_articulo"; 
		    $query_stmt   .= " FROM " . $base . "." . $schema . "." . $Tango::Config::tablaarticulos; 
			 $query_stmt   .= " WHERE  perfil != 'N' "; 
		    $query_stmt   .= " ORDER BY DESCRIPCIO ASC";
		
			$Std::Config::debugging_digikol->ShowOnDebug('QUERY ITEMS: ' . $query_stmt . '  <br>');  
		    $query->querymultiple($query_stmt);
		        
		    my $filas_items=$query->getfilas();
		    my $cantfilas_items=$query->getcantfilas();

		 	$txt_java.="group[$indice_sucursal][0]=new Option(\" \",\"0\")\n";
							
		    for (my $indice_items=0; $indice_items<$cantfilas_items; $indice_items++) {
			
	   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
    	    		{
    	    		 $Std::Config::debugging_digikol->ShowOnDebug('Query Items: ' . $filas_items->[$indice_items]{'id_item'} . " eq " . $item_selected  . "<br>");
    	    			
					 if ($filas_items->[$indice_items]{'id_item'} eq $item_selected)
        			 	{$txt_comboitems.="<option value=\"" . 
									$filas_items->[$indice_items]{'id_item'} . "\" selected>" . $filas_items->[$indice_items]{'desc_articulo'} . "</option>\n";}
        			 else
	        			{$txt_comboitems.="<option value=\"" . 
									$filas_items->[$indice_items]{'id_item'} . "\">". $filas_items->[$indice_items]{'desc_articulo'} . "</option>\n";}
    	    		}
    	    		        		        		
			 	$txt_java.="group[$indice_sucursal][$indice_items+1]=new Option(\"" . 
									$filas_items->[$indice_items]{'desc_articulo'} . "\",\"" . $filas_items->[$indice_items]{'id_item'} . "\")\n";
		    }
    }

	$txt_combosucursales.="</SELECT>\n";
	$txt_comboitems.="</SELECT>\n";

	$txt_java.="var temp=document.abm_item.id_item\n";
	
	$txt_java.="	function redirect(x){\n";
	$txt_java.="	for (m=temp.options.length-1;m>0;m--)\n";
	$txt_java.="	temp.options[m]=null\n";
	$txt_java.="	for (i=0;i<group[x].length;i++){\n";
	$txt_java.="	temp.options[i]=new Option(group[x][i].text,group[x][i].value)\n";
	$txt_java.="	}\n";
	$txt_java.="	temp.options[0].selected=true\n";
	$txt_java.="	}\n";
	$txt_java.="	//-->\n";
	$txt_java.="	</SCRIPT> \n";

	return ($txt_combosucursales, $txt_comboitems,  $txt_java);
}

sub listoItems{

	my $cant_items		= shift;
	my $arreglo_items	= shift;
	
	my $fondo;
	my $txtdetallecampos = "";

	for (my $tindice=0; $tindice<$cant_items; $tindice++)
	{
		 
		 		 
		 if ($fondo eq "#DDDDDD")
              {$fondo = "#EEEEEE";}
         else
              {$fondo = "#DDDDDD";}

		 $txtdetallecampos.="<table width=\"100%\" border=\"0\" cellspacing=\"4\" cellpadding=\"0\" bgcolor=\"". $fondo . "\">\n";
		 $txtdetallecampos.="        <tr> \n";
		 $txtdetallecampos.="          <td class=\"textonormalnegrobold\" width=\"30%\" height=\"29\" align=\"left\">" . 
												$arreglo_items->[$tindice]{'nombre_sucursal'} . " </td>\n";
		 $txtdetallecampos.="          <td class=\"textonormalnegrobold\" width=\"30%\" height=\"29\" align=\"left\">" . 
												$arreglo_items->[$tindice]{'id_item'} . "(" . $arreglo_items->[$tindice]{'descripcion'} . ") (" . $arreglo_items->[$tindice]{'cod_articu'} . ") </td>\n";
		 $txtdetallecampos.="          <td class=\"textonormalnegrobold\" width=\"30%\" height=\"29\" align=\"left\">" . 
												$arreglo_items->[$tindice]{'nombre_subrubro'} . "</td>\n"; 
		 $txtdetallecampos.="          <td width=\"14%\" height=\"29\"><div align=\"right\">\n";
		 $txtdetallecampos.="          <table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\">\n";
		 $txtdetallecampos.="            <tr>\n";		 

	 	 $txtdetallecampos.="              <td><a href=\"" . $Ope::Config::cgiitems   . "?action=view&id_sucursal=" .
											$arreglo_items->[$tindice]{'id_sucursal'} . "&id_item=" .
											$arreglo_items->[$tindice]{'id_item'} 	  . "\"><img src=\"" . 
											$Seg::Config::botonconsultar . "\" height=\"25\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		 $txtdetallecampos.="              <td><a href=\"" . $Ope::Config::cgiitems   . "?action=edit&id_sucursal=" .
											$arreglo_items->[$tindice]{'id_sucursal'} . "&id_item=" .
											$arreglo_items->[$tindice]{'id_item'} 	  . "\"><img src=\"" . 
											$Seg::Config::botoneditar . "\" height=\"25\" border=\"0\" alt=\"Editar\"></a></td>\n";
		if (!$permisos->tienepermiso('baja'))
		##{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" width=\"100\" border=\"0\" alt=\"No se puede eliminar\"></td>\n";}
			{$txtdetallecampos.=" <td><img src=\"" . $Seg::Config::botoneliminarinhab . "\" height=\"25\" border=\"0\" alt=\"No se puede eliminar\"></td>\n";}
		 else	
			{$txtdetallecampos.="              <td><a href=\"javascript:eliminaentidad('" . $arreglo_items->[$tindice]{'id_item'} . "','" . $arreglo_items->[$tindice]{'descripcion'} . 
												"','" . $Ope::Config::cgiitems . "?action=delete&id_sucursal=" . 
												$arreglo_items->[$tindice]{'id_sucursal'} . "&id_item=" .
												$arreglo_items->[$tindice]{'id_item'} 	  .  "');\"><img src=\"" . 
												$Seg::Config::botoneliminar . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></a></td>\n";}
		 $txtdetallecampos.="            </tr>\n";
		 $txtdetallecampos.="          	</table>\n";		 
		 
		 $txtdetallecampos.="        </div></td>\n";
		 $txtdetallecampos.="        </tr>\n";
		 $txtdetallecampos.=" </table>\n";
	}

		
    	return $txtdetallecampos;
}

sub ValidoInput() {
	my $conexiondb		= shift;
	my $nextaction		= shift;

	my $txt_errores="";

	if ($nextaction eq "select")
		{
		 $nextaction = 'select';
		 return $action, $txt_errores;
		}
	elsif ($nextaction eq "articulos")
		{
			 if (!($id_item_input))
			 	{
				 $txt_errores .= "Debe Seleccionar un Proveedor.<br>\n";
				 $nextaction = 'select';
			 	}
		}
	elsif ($nextaction eq "edit")
		{
			 if (!($id_item_input))
			 	{
				 $txt_errores .= "Debe Seleccionar el Proveedor.<br>\n";
				 $nextaction = 'select';
			 	}

			
		}
	elsif ($nextaction eq "update")
		{
			 if (!($id_item_input))
			 	{
				 $txt_errores .= "Debe Seleccionar el Proveedor.<br>\n";
				 $nextaction = 'select';
			 	}
	
		}

   return $nextaction, $txt_errores;
}


sub ArmoComboFormula {

	my $id_name			= shift;
	my $id_formula		= shift;
	

	
	my $combotipo= Std::ComboOpciones->new($id_name, $id_formula);
	$combotipo->addopcion('SI','Programa');
	$combotipo->addopcion('FO','Formula');
	$combotipo->addopcion('ST','Estándar');
	
	return $combotipo;
}

sub ArmoComboCalculo {

	my $id_name			= shift;
	my $id_calculo		= shift;
	

	
	my $combotipo= Std::ComboOpciones->new($id_name, $id_calculo);
	$combotipo->addopcion('S','Si');
	$combotipo->addopcion('N','No');
	
	
	return $combotipo;
}

sub ArmoComboEstado {

	my $id_name			= shift;
	my $id_estado		= shift;
	

	
	my $combotipo= Std::ComboOpciones->new($id_name, $id_estado);
	$combotipo->addopcion('OK','Activo');
	$combotipo->addopcion('IN','Inactivo');
	
	return $combotipo;
}

sub ArmoComboBonificable {

	my $id_name			= shift;
	my $id_estado		= shift;
	

	
	my $combotipo= Std::ComboOpciones->new($id_name, $id_estado);
	$combotipo->addopcion('0','NO');
	$combotipo->addopcion('1','SI');

	
	return $combotipo;
}
sub ArmoComboFacturacion {

	my $id_name			= shift;
	my $id_facturacion		= shift;
	

	
	my $combotipo= Std::ComboOpciones->new($id_name, $id_facturacion);
	$combotipo->addopcion('OCR','Genera OC');
	$combotipo->addopcion('OCM','Genera OC Permite modificar Precio');
	$combotipo->addopcion('NOC','No genera OC');
	
	return $combotipo;
}

1;