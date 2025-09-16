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
use Cmp::Config;
use Cmp::Comprobantes;
use Std::HTMLObject;
use Ope::Sucursal;
use Ope::Prestador;
use Tango::Config;
#use Spreadsheet::WriteExcel;
#use MIME::QuotedPrint;
#use MIME::Base64;
use Date::Simple('date','today','ymd');

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="abmcomprobantescmp";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $action				= $param->getparam("action");
my $tipo_input			= $param->getparam("tipo");
my $tipocomp_input		= $param->getparam("tipo_comp");
my $nro_input			= $param->getparam("nro_comp");
my $empresa_input		= $param->getparam("id_empresa");
my $proveedor_input     = $param->getparam("cod_provee");

if (!($action))
	{$action = "comprobantes";}
	

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";
&PresentoPantalla($action, $txt_errores);
	
exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";

	if ($action eq "borrar")
		{
			
			my $cmp = Cmp::Comprobantes->new($conexionbd->conexion(),
										$empresa_input	,$proveedor_input, $tipocomp_input,	$nro_input);
										
			my $resultado = "";							
			$Std::Config::debugging_digikol->ShowOnDebug('Cree objeto comprobante <br>');
			$resultado= $cmp->borrarComprobante();
			if ( $resultado eq ""){								
						$pantalla = "El comprobante ha sido eliminado con éxito.<br><br>Para volver.. <a href=\"" . 
							$Cmp::Config::cgiliscomprobantes . "?action=comprobantes\">Click Aquí</a>";
			}else{
						$pantalla = "El comprobante no ha podido eliminarse por los siguientes errores: <br>". 
						$resultado . "<br><br>Para volver.. <a href=\"" . 
						$Cmp::Config::cgiliscomprobantes . "?action=comprobantes\">Click Aquí</a>";
			}

		}
	elsif ($action eq "edit")
		{
		
			my $sucursalaux = Ope::Sucursal->new($conexionbd->conexion());
			my $id_sucursal = $sucursalaux->getSucursalFromEmpresa($empresa_input);
			
			if ($id_sucursal)
			{
				## Sino hay sucursal no puedo editar
				# Action que presenta la pantalla de filtros.
				my $tempform = Std::Template->new();
				$tempform->setruta($Cmp::Config::formeditcomprobantes);
				$tempform->setheaderhtml(0);
			
				my $camposform;
				my $validaciones="";
				my $hidden 		= "";
				
				my $comprobante = Cmp::Comprobantes->new($conexionbd->conexion(), 
													$empresa_input, 
													$proveedor_input,
													$tipocomp_input,	
													$nro_input);
						
				#==== Nro de Comprobante
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','text');
				$campoaux->setproperty('name','nro_comprobante');
				$campoaux->setproperty('value',$nro_input);
				my $atributos=undef;
				$atributos->{'size'}='14';
				$atributos->{'maxlength'}='14';
				$campoaux->setproperty('atributos',$atributos);
				####$campoaux->setproperty('validacion','natural');
				$campoaux->setproperty('nulos','S');
				$validaciones.= $campoaux->getvalidacionsubmit();
				$camposform->{'nro_comprobante'}	= $campoaux->gethtml();

				#==== Tipo de Comprobante
				my $v_combo_comprobantes			= &ArmoComboTipoComp($tipocomp_input);
				$camposform->{'tipo_comprobante'}	= $v_combo_comprobantes->gethtml('N');

				
				$sucursalaux = Ope::Sucursal->new($conexionbd->conexion(), $id_sucursal);
				$camposform->{'id_sucursal'}= $sucursalaux->getProperty('nombre_sucursal');
			
				my $tabla = $sucursalaux->getProperty('nombre_db') . "." 
							. $sucursalaux->getProperty('schema_db') . ".";
							
				my $proveedoraux = Ope::Prestador->new($conexionbd->conexion());
				$proveedoraux->getDatosFromCod($id_sucursal, $proveedor_input);
				#==== Proveedor
				my $v_combo_proveedores	= Std::ComboTabla->new($conexionbd->conexion(),'proveedor', 
														 $tabla . $Tango::Config::tablaproveedores , 
														 $Tango::Config::campo_id_proveedor , 
														$Tango::Config::campo_desc_proveedor_sin_codigo,
														$proveedoraux->getProperty('codigo'),'','');
				$camposform->{'proveedor'}= $v_combo_proveedores->gethtml('Y');
				
				#==== Imagen
				$camposform->{'id_imagen'}	=  $comprobante->getProperty('id_imagen');
				
				#==== Notas
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','text');
				$campoaux->setproperty('name','notas');
				$campoaux->setproperty('value',$comprobante->getProperty('notas'));
				my $atributos=undef;
				$atributos->{'size'}='50';
				$atributos->{'maxlength'}='50';
				$campoaux->setproperty('atributos',$atributos);
				$campoaux->setproperty('nulos','S');
				$validaciones.= $campoaux->getvalidacionsubmit();
				$camposform->{'notas'}	= $campoaux->gethtml();
				
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','hidden');
				$campoaux->setproperty('name','empresa_input');
				$campoaux->setproperty('value',$empresa_input);
				my $atributos=undef;
				$campoaux->setproperty('atributos',$atributos);																			
				$hidden .= $campoaux->gethtml()  . " " ;	

				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','hidden');
				$campoaux->setproperty('name','nro_input');
				$campoaux->setproperty('value',$nro_input);
				my $atributos=undef;
				$campoaux->setproperty('atributos',$atributos);																			
				$hidden .= $campoaux->gethtml()  . " " ;				

				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','hidden');
				$campoaux->setproperty('name','tipocomp_input');
				$campoaux->setproperty('value',$tipocomp_input);
				my $atributos=undef;
				$campoaux->setproperty('atributos',$atributos);																			
				$hidden .= $campoaux->gethtml()  . " " ;		
				
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','hidden');
				$campoaux->setproperty('name','proveedor_input');
				$campoaux->setproperty('value',$proveedor_input);
				my $atributos=undef;
				$campoaux->setproperty('atributos',$atributos);																			
				$hidden .= $campoaux->gethtml()  . " " ;		
			   
					
				$camposform->{'txt_errores'}	= $txt_errores;			

				#==== Boton Listar	
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','submit');
				$campoaux->setproperty('name','boton');
				$campoaux->setproperty('value','Guardar');
				$camposform->{'boton'} 	= $campoaux->gethtml() . " " . $hidden;


				$camposform->{'action_form'}	= $Ope::Config::cgiabmcomprobantes . "?action=update";

				my $campoaux = Std::HTMLObject->new();
				$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
			
				$tempform->setcampos($camposform);
				$pantalla = $tempform->parsear();
		}	
	}
	elsif ($action eq "update")
	{
			my $camposform;
			my $validaciones="";
			
			my $comprobante = Cmp::Comprobantes->new($conexionbd->conexion(), 
													$forminput->getfield('empresa_input'), 
													$forminput->getfield('proveedor_input'),
													$forminput->getfield('tipocomp_input'),	
													$forminput->getfield('nro_input'));
			
			my $errores = $comprobante->actualizoComprobante($forminput->getfield('proveedor'),
															$forminput->getfield('tipo_comprobante'),
															$forminput->getfield('nro_comprobante'),
															$forminput->getfield('notas'));

			if ($errores)
			{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al actualizar comprobante:<br><br>" . $errores;
				 $pantalla .= "<br><br><a href=\"" . $Cmp::Config::cgiabmcomprobantes . "?action=view&id_comprobante=" . $comprobante->getProperty('id_comprobante') . "\">Click Aquí</a> para volver al comprobante";
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			}
			else
			{
				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se ha modificado el comprobante con éxito!!<br><br>" . $errores;
				$pantalla .= "<br><br><a href=\"" . $Cmp::Config::cgiliscomprobantes . "\">Click Aquí</a> para volver a Comprobantes Escaneados";
				
			}	
				
	}	
	else
		{ $pantalla = "Acción Inválida";}
		
	#===== ARMO PANTALLA

    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
    $mensaje->settitulo('Listados de Comprobantes');
	$mensaje->setcuerpo($pantalla);
    $mensaje->mostrar();
		 
    return 1;
}

sub ArmoComboTipoComp {
	
	my $cod_selected = shift;

	my $combotipo= Std::ComboOpciones->new('tipo_comprobante',$cod_selected); 

	$combotipo->addopcion('FAC','Factura');
	$combotipo->addopcion('N/C','Nota de Crédito');
	$combotipo->addopcion('N/D','Notas de Débito');
	$combotipo->addopcion('REC','Recibo');
	$combotipo->addopcion('OPF','Orden de Pago de Fondos');
	$combotipo->addopcion('O/P','Orden de Pago');	
	
	return $combotipo;
}

1;
