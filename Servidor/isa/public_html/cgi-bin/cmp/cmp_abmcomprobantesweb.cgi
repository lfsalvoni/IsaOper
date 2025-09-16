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
use Cmp::Comprobantes_Web;
use Std::HTMLObject;
use Ope::Config;
use Ope::Documento;					
#use Spreadsheet::WriteExcel;
#use MIME::QuotedPrint;
#use MIME::Base64;
use Date::Simple('date','today','ymd');

use CGI::Carp qw(fatalsToBrowser);
###use diagnostics;
use warnings;
use REST::Client;
use Data::Dumper;
use MIME::Base64;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="abmcomprobanteswebcmp";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 					= Std::Parametros->new();
my $id_comprobante_input	= $param->getparam("id_comprobante");
my $linea_input				= $param->getparam("linea");
my $action					= $param->getparam("action");

if (!($action))
	{$action = "alta";}
	

	
if (!tienePermisos($permisos, $action, $id_comprobante_input)) { 
	# No tiene Permisos...
	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	 
	 
	$mensaje->setusuario($usuario);
	$mensaje->settitulo('ABM de Comprobantes Web');
	$mensaje->setcuerpo("<br> Usted no tiene permisos para realizar esta acción. <br> ");
	$mensaje->mostrar();

}
# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();
my $cambiar_a_enproceso	= 0;


if( $action eq 'update' )
{
	if ($forminput->getfield('botonImpuesto'))
	{
		$action ="addimpuesto";
	} elsif ( $forminput->getfield('botonRevisar'))
	{
		$cambiar_a_enproceso = 1;
	}
}	
		
	

my $txt_errores = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);

if ($action eq "descartar")
	{
		my $comprobante = Cmp::Comprobantes_Web->new($conexionbd->conexion(), $id_comprobante_input);
		
		if ($comprobante->getProperty('id_comprobante'))
			{
				if ($comprobante->getProperty('cod_estado') ne "DE")
					{
						if ($comprobante->descartar($forminput->getfield('motivo')))
							{
								$txt_errores .= "El Comprobante se descartó exitosamente.<br>\n";
								$action = 'view';
							}
						else
							{
								$txt_errores .= "Error al procesar el Web Service.<br>\n";
								$action = 'view';
								$Std::Config::debugging_digikol->ShowOnDebug('MSG Web Servcice -> ' . $comprobante->{'error_message'} . '<br>');
							}
					}
				else
					{
						 $txt_errores .= "El Comprobante ya se encuentra descartardo.<br>\n";
						 $action = 'view';
					}		
			}
		else
			{
				 $txt_errores .= "El Parámetro ID de comprobante es inválido.<br>\n";
				 $action = 'view';
			}		
	}			
elsif ($action eq "setenproceso")
	{
		my $comprobante = Cmp::Comprobantes_Web->new($conexionbd->conexion(), $id_comprobante_input);
		
		if ($comprobante->getProperty('id_comprobante'))
			{
				if ($comprobante->getProperty('operacion') && ($comprobante->getProperty('cod_estado') ne "DE") && ($comprobante->getProperty('cod_estado') ne "PR"))

					{
						if ($comprobante->setenproceso())
							{
								$txt_errores .= "El Comprobante se confirmó exitosamente.<br>\n";
								$action = 'view';
							}
						else
							{
								$Std::Config::debugging_digikol->ShowOnDebug('ERROR EN SETPROCESO<br>');
								$txt_errores .= "Error al procesar el Web Service.<br>" 
													.  $comprobante->{'error_message'}  . "<br>\n";
								$action = 'view';
								$Std::Config::debugging_digikol->ShowOnDebug('MSG Web Servcice -> ' . $comprobante->{'error_message'} . '<br>');
							}
					}
				else
					{
						 $txt_errores .= "El Comprobante ya se encuentra confirmado o descartardo o no se cargó el nro. de operación<br>\n";
						 $action = 'view';
					}		
			}
		else
			{
				 $txt_errores .= "El Parámetro ID de comprobante es inválido.<br>\n";
				 $action = 'view';
			}		
	}
&PresentoPantalla($action, $txt_errores);
	
exit 1;

# -- --------------------------------------
# -- Funciones
# -- --------------------------------------

sub tienePermisos () {
	my $permisos	    = shift;
	my $action	        = shift;
	my $id_comprobante    = shift;
	
	my $tienePermiso = 0;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Action -> ' . $action . '<br>');

	if ((($action eq 'edit' or $action eq 'update' ) and $id_comprobante ne "") 
	   ) {
	    $Std::Config::debugging_digikol->ShowOnDebug( 'Tengo permisos de modificación....');
		$tienePermiso = $permisos->tienepermiso('modificacion');
	} elsif ($action eq 'view') {
		$tienePermiso = $permisos->tienepermiso('consulta');
	} elsif ($action eq 'descartar' or $action eq 'para_descartar') {
		$tienePermiso = $permisos->tienepermiso('baja');
	} elsif ($action eq 'setenproceso' ) {
		$tienePermiso = $permisos->tienepermiso('modificacion');
	} elsif ($action eq 'addimpuesto' ) {
		$tienePermiso = $permisos->tienepermiso('modificacion');
	} elsif ($action eq 'removeimp' ) {
		$tienePermiso = $permisos->tienepermiso('modificacion');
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
	
	

	if ($action eq "edit")
	{
		    # -- --------------------------------------
            # -- Editar comprobante
            # -- --------------------------------------
			
			
			$Std::Config::debugging_digikol->ShowOnDebug('cgi Edit --- Comprobante 2  ---> ' . $id_comprobante_input . ' <br>');
			my $camposform;
			my $validaciones="";
			my $comprobante = Cmp::Comprobantes_Web->new($conexionbd->conexion(), $id_comprobante_input);
			$Std::Config::debugging_digikol->ShowOnDebug('FECHA DE EMISION  ---> ' . $comprobante->getProperty('fecha_emision') . ' <br>');
			
			if (!$txt_errores)
				{
					$forminput->setfield('id_comprobante', $comprobante->getProperty('id_comprobante'));
					$forminput->setfield('id_sucursal', $comprobante->getProperty('id_sucursal'));
					$forminput->setfield('nro_comprobante', $comprobante->getProperty('nro_comprobante'));
					
					my $fecha_aux = Std::Fecha->new($comprobante->getProperty('fecha_emision'),'%Y-%m-%d');
					$Std::Config::debugging_digikol->ShowOnDebug('FECHA DE EMISION  ---> ' . $fecha_aux->getFecha('DB') . ' <br>');

					$forminput->setfield('fecha_emision', $fecha_aux->getFecha('DB'));
					$forminput->setfield('buque', $comprobante->getProperty('buque'));
					$forminput->setfield('operacion', $comprobante->getProperty('operacion'));
					$forminput->setfield('observaciones', $comprobante->getProperty('observaciones'));
					$forminput->setfield('importe', $comprobante->getProperty('importe'));
					$forminput->setfield('importe_total', $comprobante->getProperty('importe_total'));
					$forminput->setfield('cotizacion', $comprobante->getProperty('cotizacion'));
					
					$forminput->setfield('tipocomp', $comprobante->getProperty('cod_tipo_comprobante'));
					$forminput->setfield('id_tipo_comp_afip', $comprobante->getProperty('id_tipo_comp_afip'));
					$forminput->setfield('cod_estado', $comprobante->getProperty('cod_estado'));
					$forminput->setfield('moneda', $comprobante->getProperty('id_moneda'));
					
					$forminput->setfield('cod_provee', $comprobante->getProperty('cod_provee'));
				}			
			
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Cmp::Config::formabmcomprobantesweb);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'tabla_movs'}			= "";

			#==== Campo ID COMPROBANTE
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_comprobante');
			$campoaux->setproperty('value',$comprobante->getProperty('id_comprobante'));
			$camposform->{'id_comprobante'}	= $campoaux->gethtml() . $comprobante->getProperty('id_comprobante');

			#==== Campo ESTADO
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','cod_estado');
			$campoaux->setproperty('value',$comprobante->getProperty('cod_estado'));
						
			my $v_combo_estados 		= $comprobante->ArmoComboEstados($forminput->getfield('cod_estado'));
			$camposform->{'cod_estado'}	= $campoaux->gethtml() . $v_combo_estados->getdescripcion($comprobante->getProperty('cod_estado'));

			#==== Campo ID SUCURSAL
			my $query      = Std::Query->new($conexionbd->conexion());
			
			my $queryst="
							SELECT empresa_nombre, empresa_base, dir_docum 
								FROM " . $Cmp::Config::tablaempresas  . "  e 
								WHERE id_sucursal = " . $comprobante->getProperty('id_sucursal') . " 
					    ";
			my $query_rec = $query->queryrecord($queryst);
			my $txt_nombre_empresa = $query_rec->{'empresa_nombre'};			
			my $empresa_base 	= $query_rec->{'empresa_base'};
			my $dir_docum 		= $query_rec->{'dir_docum'};

			
			
			my $tabla_proveedores = $query_rec->{'empresa_base'} . ".dbo.CPA01 as proveedores"; 
						
			if ($dir_docum eq $Ope::Config::dir_ar){
				my $new_path = Ope::Documento->getImgRoute($Cmp::Config::prefijo_img_web.$comprobante->getProperty('id_comprobante'));
				$dir_docum = $Ope::Config::dir_ar."/".$new_path;
			}								   
			my $ruta_archivo = $Cmp::Config::urlimagenesweb . "/" . $dir_docum . '/' . $Cmp::Config::prefijo_img_web . $comprobante->getProperty('id_comprobante') . '.' . $Cmp::Config::ext_img_web;
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_sucursal');
			$campoaux->setproperty('value',$comprobante->getProperty('id_sucursal'));
			$camposform->{'id_sucursal'}	= $campoaux->gethtml() . $txt_nombre_empresa . " (" . $comprobante->getProperty('id_sucursal') . ")";
			
            #==== Proveedor
            #my $v_combo_proveedores	= Std::ComboTabla->new($conexionbd->conexion(),'cod_provee', $tabla_proveedores , 'cod_provee' , 'nom_provee', $forminput->getfield('cod_provee'),'','');
			#$camposform->{'cod_provee'}= $v_combo_proveedores->gethtml('N');

			$Std::Config::debugging_digikol->ShowOnDebug('tabla proveedores: ' . $tabla_proveedores . ' <br>');
			
			my $query      = Std::Query->new($conexionbd->conexion());			
			my $queryst="
							SELECT NOM_PROVEE
								FROM " . $tabla_proveedores . "  
								WHERE cod_provee = '" . $comprobante->getProperty('cod_provee') . "'
					    ";

			
			my $query_rec = $query->queryrecord($queryst);
			my $txt_nombre_proveedor = $query_rec->{'NOM_PROVEE'};			
						
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','cod_provee');
			$campoaux->setproperty('value',$comprobante->getProperty('cod_provee'));
			$camposform->{'cod_provee'}	= $campoaux->gethtml() . $txt_nombre_proveedor . " (" . $comprobante->getProperty('cod_provee') . ")";
			
			#==== Tipo Comprobante
			my $v_combo_comprobantes			= $comprobante->ArmoComboTipoComp($forminput->getfield('tipocomp'));
			$camposform->{'tipo_comprobante'}	= $v_combo_comprobantes->gethtml();

			my $v_combo_tipo_comp_afip			= $comprobante->ArmoComboTipoCompAfip('id_tipo_comp_afip',$comprobante->getProperty('id_tipo_comp_afip') );
			$camposform->{'id_tipo_comp_afip'}	= $v_combo_tipo_comp_afip->gethtml();			
			#==== Estado
			#my $v_combo_estados 		= $comprobante->ArmoComboEstados($forminput->getfield('cod_estado'));
			#$camposform->{'cod_estado'}	= $v_combo_estados->gethtml();

			#==== Moneda
			my $v_combo_monedas			= $comprobante->ArmoComboMonedas($forminput->getfield('moneda'));
			$camposform->{'moneda'}	= $v_combo_monedas->gethtml();
			
			$Std::Config::debugging_digikol->ShowOnDebug('Operacion : ' .  $forminput->getfield('operacion') . '<br>');
			
			
			#==== Operacion			
			$camposform->{'operacion'}		= $comprobante->TraigoComboOperaciones('operacion', $forminput->getfield('operacion'));
			
			my $qr;
			if ($comprobante->getProperty('qr') eq '1'){
				if ($comprobante->getProperty('edit_qr') eq '1'){
					$qr = "EDITADO";
				}else{
					$qr = "SI";
				}
			}else{
				$qr = "NO";
			}
			$camposform->{'qr'}		= $qr;

			$Std::Config::debugging_digikol->ShowOnDebug('LLegue 3 <br>');
			

			#==== Campo cotizacion
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','cotizacion');
			$campoaux->setproperty('value',$forminput->getfield('cotizacion'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'cotizacion'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Fecha Emision
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_emision');
			$campoaux->setproperty('value',$forminput->getfield('fecha_emision'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$camposform->{'fecha_emision'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Campo Nro Comprobante
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nro_comprobante');
			$campoaux->setproperty('value',$forminput->getfield('nro_comprobante'));
			my $atributos=undef;
			$atributos->{'size'}='14';
			$atributos->{'maxlength'}='14';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','N');
			$camposform->{'nro_comprobante'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Campo importe_total
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','importe_total');
			$campoaux->setproperty('value',$forminput->getfield('importe_total'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'importe_total'} = $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Campo buque
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','buque');
			$campoaux->setproperty('value',$forminput->getfield('buque'));
			my $atributos=undef;
			$atributos->{'size'}='20';
			$atributos->{'maxlength'}='80';
			$campoaux->setproperty('atributos',$atributos);
			#$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','Y');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'buque'}	= $campoaux->gethtml();
			
			
	        #==== Campo Observaciones
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','observaciones');
			$campoaux->setproperty('content',$forminput->getfield('observaciones'));
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'observaciones'} 	= $campoaux->gethtml();

			$comprobante->getImpuestosData('edit');
			
			my $txt_agregar_imp = "";
			#my $v_combo_tipos_imp 		= $comprobante->ArmoComboTiposImpuestos($forminput->getfield('tipo_impuesto'));			
			#$txt_agregar_imp .= "Tipo: " . $v_combo_tipos_imp->gethtml();
			
			$comprobante->tablaCargaImpuestos($comprobante->getProperty('id_comprobante'));
			##my $queryst="";
			##$queryst.="SELECT id_tipo_impuesto, nombre_tipo_impuesto FROM isa_comprobantes.dbo.cmp_tipoimpuestos WHERE cod_tango <> '' ";
			##
			##my $query	= Std::Query->new($conexionbd->conexion());
			##$query->querymultiple($queryst);		
			##my $arreglo	= $query->getfilas();		   
			##my $cant   	= $query->getcantfilas();
			##
			##for (my $x=0; $x<$cant; $x++)
			##{
			##
			##
			##	my $v_combo_tipos_imp 		= Std::ComboTabla->new($conexionbd->conexion(),
			##															'tipo_impuesto', " isa_comprobantes.dbo.cmp_tipoimpuestos WHERE id_tipo_impuesto =  '".$arreglo->[$x]{'id_tipo_impuesto'}."'" , 
			##															'id_tipo_impuesto' , 'nombre_tipo_impuesto');		
			##	$txt_agregar_imp .= "<br>Tipo: " . $v_combo_tipos_imp->gethtml();
			##
			##	#==== Campo importe impuesto
			##	my $campoaux = Std::HTMLObject->new();	
			##	$campoaux->setproperty('tipo','text');
			##	$campoaux->setproperty('name','importe_impuesto');
			##	$campoaux->setproperty('value',$forminput->getfield('importe_impuesto'));
			##	my $atributos=undef;
			##	$atributos->{'size'}='8';
			##	$atributos->{'maxlength'}='10';
			##	$campoaux->setproperty('atributos',$atributos);
			##	$campoaux->setproperty('validacion','decimal');
			##	$campoaux->setproperty('nulos','N');
			##	
			##	$txt_agregar_imp .= " Importe: " . $campoaux->gethtml()."<br><br>";
			##	$campoaux->getvalidacionsubmit();
			##	
			##	#==== Campo observacion
			##	my $campoaux = Std::HTMLObject->new();	
			##	$campoaux->setproperty('tipo','text');
			##	$campoaux->setproperty('name','observaciones_impuesto');
			##	$campoaux->setproperty('value',$forminput->getfield('observaciones_impuesto'));
			##	my $atributos=undef;
			##	$atributos->{'size'}='10';
			##	$atributos->{'maxlength'}='255';
			##	$campoaux->setproperty('atributos',$atributos);
			##	#$campoaux->setproperty('validacion','uppercase');
			##	$campoaux->setproperty('nulos','Y');
			##	
			##	$txt_agregar_imp .= " Observaciones: " . $campoaux->gethtml()."<br>";
			##	$validaciones.= $campoaux->getvalidacionsubmit();
			##	
			##}	
			#==== Botón
			if ($comprobante->getProperty('tabla_carga_impuestos')){
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','submit');
				$campoaux->setproperty('name','botonImpuesto');
				$campoaux->setproperty('value','AgregarImpuesto');
				$txt_agregar_imp .= " <br>" . $campoaux->gethtml();		
				$camposform->{'tabla_carga_impuestos'}	= $comprobante->getProperty('tabla_carga_impuestos')  . "<br />" . $txt_agregar_imp ;
			}else{
				$camposform->{'tabla_carga_impuestos'}	= '' ;

			}
			
			$camposform->{'tabla_impuestos'}	= $comprobante->getProperty('tabla_impuestos')  . "<br />";
				
			$camposform->{'preview'}	= '<iframe src = "/share/scripts/viewerjs-0.5.8/ViewerJS/?zoom=1.10#' .  $ruta_archivo .  '" width="600" height="450" allowfullscreen webkitallowfullscreen></iframe>';
			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','botonGuardar');
			$campoaux->setproperty('value','Guardar');
			
			#==== Botón
			my $campoaux1 = Std::HTMLObject->new();	
			$campoaux1->setproperty('tipo','submit');
			$campoaux1->setproperty('name','botonRevisar');
			$campoaux1->setproperty('value','Guardar y Pasar a En Proceso');
			$camposform->{'boton'} 	= $campoaux->gethtml() . '  ' . $campoaux1->gethtml() ;
			 
			$camposform->{'botonera'}	= $comprobante->getBotonera();

						
			$camposform->{'action_form'}	= $Cmp::Config::cgiabmcomprobantesweb . "?action=update&id_comprobante=" . $comprobante->getProperty('id_comprobante');
			
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
			if ($param->getparam("jqueryDialogMsg")){
				my $script_msg = $Std::Config::script_dialog_show_msg;

				$pantalla .= $script_msg;
			}
	}
	elsif ($action eq "para_descartar")
	{
		    # -- --------------------------------------
            # -- Guardar motivo del descarte
            # -- --------------------------------------
			$Std::Config::debugging_digikol->ShowOnDebug('Action : para_descartar  --- Comprobante  ---> ' . $id_comprobante_input . ' <br>');
			my $camposform;
			my $validaciones="";
			my $comprobante = Cmp::Comprobantes_Web->new($conexionbd->conexion(), $id_comprobante_input);
			
			my $tempform = Std::Template->new();
			$tempform->setruta($Cmp::Config::formdescartecompweb);
			$tempform->setheaderhtml(0);
		
			$camposform->{'txt_errores'}	= $txt_errores;
			

			#==== Campo ID COMPROBANTE
			my $campoauxID = Std::HTMLObject->new();	
			$campoauxID->setproperty('tipo','hidden');
			$campoauxID->setproperty('name','id_comprobante');
			$campoauxID->setproperty('value',$comprobante->getProperty('id_comprobante'));
			
			$camposform->{'tipo_comprobante'}	= $comprobante->getProperty('cod_tipo_comprobante');
			$camposform->{'nro_comprobante'} 	= $comprobante->getProperty('nro_comprobante');
			$camposform->{'importe'} 			= $comprobante->getProperty('importe');
			
			 #==== Campo Observaciones
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','motivo');
			$campoaux->setproperty('content','');
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'motivo'} 	= $campoaux->gethtml();
			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Descartar comprobante');
			$camposform->{'boton'} 	= $campoaux->gethtml() . ' ' . $campoauxID->gethtml();
			
			$camposform->{'botonera'} 	= "";

						
			$camposform->{'action_form'}	= $Cmp::Config::cgiabmcomprobantesweb . "?action=descartar&id_comprobante=" . $comprobante->getProperty('id_comprobante');
			
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
	}	
	elsif ($action eq "update")
	{
			my $camposform;
			my $validaciones="";
			
			my $comprobante = Cmp::Comprobantes_Web->new($conexionbd->conexion(), $id_comprobante_input);
			
			$comprobante->setProperty( 'id_comprobante', $forminput->getfield('id_comprobante') );
			$comprobante->setProperty( 'id_sucursal', $forminput->getfield('id_sucursal') );
			$comprobante->setProperty( 'nro_comprobante', $forminput->getfield('nro_comprobante') );
			$comprobante->setProperty( 'cod_estado', $forminput->getfield('cod_estado') );
						
			my $fecha_aux = Std::Fecha->new($forminput->getfield('fecha_emision'));
			$comprobante->setProperty( 'fecha_emision',    $fecha_aux->getFecha('DB') );

			$comprobante->setProperty( 'buque', $forminput->getfield('buque') );
			$comprobante->setProperty( 'operacion', $forminput->getfield('operacion') );
			$comprobante->setProperty( 'observaciones', $forminput->getfield('observaciones') );
			$comprobante->setProperty( 'importe_total', $forminput->getfield('importe_total') );
			$comprobante->setProperty( 'cotizacion', $forminput->getfield('cotizacion') );
			$comprobante->setProperty( 'cod_tipo_comprobante', $forminput->getfield('tipocomp') );
			$comprobante->setProperty( 'id_tipo_comp_afip', $forminput->getfield('id_tipo_comp_afip') );
			$comprobante->setProperty( 'id_moneda', $forminput->getfield('moneda') );
			$comprobante->setProperty( 'cod_provee', $forminput->getfield('cod_provee') );
			
			my $errores = $comprobante->actualizoComprobante();

			if ($errores)
			{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al actualizar comprobante:<br><br>" . $errores;
				 $pantalla .= "<br><br><a href=\"" . $Cmp::Config::cgiabmcomprobantesweb . "?action=view&id_comprobante=" . $comprobante->getProperty('id_comprobante') . "\">Click Aquí</a> para volver al comprobante";
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			}
			else
			{
				if ( $cambiar_a_enproceso )
				{
					if ($comprobante->getProperty('operacion') && 
										($comprobante->getProperty('cod_estado') ne "DE") && 
										($comprobante->getProperty('cod_estado') ne "PR")
						)

					{
						if ($comprobante->setenproceso())
							{
								$pantalla .= "El Comprobante se confirmó exitosamente.<br>\n";
								
							}
						else
							{
								$Std::Config::debugging_digikol->ShowOnDebug('ERROR EN SETPROCESO<br>');
								$pantalla .= "Error al procesar el Web Service.<br>" 
													.  $comprobante->{'error_message'}  . "<br>\n";
								$Std::Config::debugging_digikol->ShowOnDebug('MSG Web Servcice -> ' . $comprobante->{'error_message'} . '<br>');
							}
					}
					else
					{
						 $pantalla .= "El Comprobante ya se encuentra confirmado o descartardo o no se cargó el nro. de operación<br>\n";
						 
					}
				}	

				my $id_sucursal_aux = $comprobante->getProperty('id_sucursal');
				if (!$id_sucursal_aux)
					{$id_sucursal_aux = 1;}
					
				$pantalla .= "<br><br><a href=\"" . $Cmp::Config::cgiliscomprobantesweb . "?action=listar&id_sucursal=" . $id_sucursal_aux . "&estado=RE"  . "\">Click Aquí</a> para volver al listado";
			}											   											   
	}
	elsif ($action eq "addimpuesto")
	{
			my $camposform;
			my $validaciones="";
			
			my $comprobante = Cmp::Comprobantes_Web->new($conexionbd->conexion(), $id_comprobante_input);
			
			$comprobante->setProperty( 'id_comprobante', $forminput->getfield('id_comprobante') );
			$comprobante->setProperty( 'id_sucursal', $forminput->getfield('id_sucursal') );
			$comprobante->setProperty( 'nro_comprobante', $forminput->getfield('nro_comprobante') );
			$comprobante->setProperty( 'cod_estado', $forminput->getfield('cod_estado') );
						
			my $fecha_aux = Std::Fecha->new($forminput->getfield('fecha_emision'));
			$comprobante->setProperty( 'fecha_emision',    $fecha_aux->getFecha('DB') );

			$comprobante->setProperty( 'buque', $forminput->getfield('buque') );
			$comprobante->setProperty( 'operacion', $forminput->getfield('operacion') );
			$comprobante->setProperty( 'observaciones', $forminput->getfield('observaciones') );
			$comprobante->setProperty( 'importe_total', $forminput->getfield('importe_total') );
			$comprobante->setProperty( 'id_tipo_comp_afip', $forminput->getfield('id_tipo_comp_afip') );
			$comprobante->setProperty( 'cotizacion', $forminput->getfield('cotizacion') );
			$comprobante->setProperty( 'cod_tipo_comprobante', $forminput->getfield('tipocomp') );
			$comprobante->setProperty( 'id_moneda', $forminput->getfield('moneda') );
			$comprobante->setProperty( 'cod_provee', $forminput->getfield('cod_provee') );
			
			my $errores = $comprobante->addImpuesto($forminput->getfield('tipo_impuesto'),$forminput->getfield('importe_impuesto'),$forminput->getfield('observaciones_impuesto'));
						
			if ($errores)
			{
				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al actualizar comprobante:<br><br>" . $errores;
				$pantalla .= "<br><br><a href=\"" . $Cmp::Config::cgiabmcomprobantesweb . "?action=view&id_comprobante=" . $comprobante->getProperty('id_comprobante') . "\">Click Aquí</a> para volver al comprobante";
				$pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
					
			}else{
				$pantalla = "Se ha agregado el impuesto.";
				
				##$pantalla = "Se ha agregado el impuesto.<br><br><a href=\"" . $Cmp::Config::cgiabmcomprobantesweb . "?action=view&id_comprobante=" . $comprobante->getProperty('id_comprobante') . "\">Click Aquí</a> para volver al comprobante";

				my $msg_jquery = "<span class=\"" . $Std::Theme::EstiloTextoVerde . "\">Se ha agregado el impuesto.<br><br>";
				my $dialogMessage = $msg_jquery; 
				$dialogMessage =~ s/"/\\"/g;
				my $script = $Std::Config::script_dialog_redirect;
				$script =~ s/\{\{dialogMessage\}\}/$dialogMessage/sg;
				$pantalla .= $script;	
			}
			##else
			##{
			##	$errores = $comprobante->actualizoComprobante();
			##
			##	if ($errores)
			##	{
			##	 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al actualizar comprobante:<br><br>" . $errores;
			##	 $pantalla .= "<br><br><a href=\"" . $Cmp::Config::cgiabmcomprobantesweb . "?action=view&id_comprobante=" . $comprobante->getProperty('id_comprobante') . "\">Click Aquí</a> para volver al comprobante";
			##	 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			##	}
			##	else
			##	{
			##		
			##	}
			##}		
	}
	elsif ($action eq "removeimp")
	{
		my $comprobante = Cmp::Comprobantes_Web->new($conexionbd->conexion(), $id_comprobante_input);
		
		if ($comprobante->getProperty('id_comprobante'))
			{
				if ($linea_input)
					{
						if ($comprobante->borraImpuesto($linea_input, $param->getparam('importe_imp')))
							{
								##$pantalla .= "El Impuesto se eliminó exitosamente.<br>\n<a href=\"" . $Cmp::Config::cgiabmcomprobantesweb . "?action=view&id_comprobante=" . $comprobante->getProperty('id_comprobante') . "\">Click Aquí</a> para volver al comprobante";

								$pantalla .= "El Impuesto se eliminó exitosamente.";

								my $msg_jquery = "<span class=\"" . $Std::Theme::EstiloTextoVerde . "\">El Impuesto se eliminó exitosamente.<br>";

								my $dialogMessage = $msg_jquery;
								$dialogMessage =~ s/"/\\"/g;
								my $script = $Std::Config::script_dialog_redirect;
								$script =~ s/\{\{dialogMessage\}\}/$dialogMessage/sg; 
								$pantalla .= $script;
							}
						else
							{
								$pantalla .= "Error al eliminar el impuesto.<br>\n<a href=\"" . $Cmp::Config::cgiabmcomprobantesweb . "?action=view&id_comprobante=" . $comprobante->getProperty('id_comprobante') . "\">Click Aquí</a> para volver al comprobante";
								$action = 'view';
							}
					}
				else
					{
						 $pantalla .= "Error al recibir la linea del impuesto.<br>\n<a href=\"" . $Cmp::Config::cgiabmcomprobantesweb . "?action=view&id_comprobante=" . $comprobante->getProperty('id_comprobante') . "\">Click Aquí</a> para volver al comprobante";
						 $action = 'view';
					}		
			}
		else
			{
				 $pantalla .= "El Parámetro ID de comprobante es inválido.<br>\n";
				 $action = 'view';
			}		
	}	
	elsif ($action eq "view") 
	{
		    # -- --------------------------------------
            # -- Nuevo comprobante
            # -- --------------------------------------

			my $tempform = Std::Template->new();
			
			$tempform->setruta($Cmp::Config::formabmcomprobantesweb);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			my $comprobante = Cmp::Comprobantes_Web->new($conexionbd->conexion(), $id_comprobante_input);

			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'tabla_movs'}		= "";

			
			#==== Empresa
			my $query      = Std::Query->new($conexionbd->conexion());
			
			my $queryst="
							SELECT empresa_nombre, empresa_base, dir_docum 
								FROM " . $Cmp::Config::tablaempresas  . "  e 
								WHERE id_sucursal = " . $comprobante->getProperty('id_sucursal') . " 
					    ";
			my $query_rec = $query->queryrecord($queryst);
			my $txt_nombre_empresa = $query_rec->{'empresa_nombre'};			
			my $empresa_base 	= $query_rec->{'empresa_base'};
			my $dir_docum 		= $query_rec->{'dir_docum'};

			my $tabla_proveedores = $query_rec->{'empresa_base'} . ".dbo.CPA01 as proveedores"; 
			
			#==== Proveedor
			my $query      = Std::Query->new($conexionbd->conexion());			
			my $queryst="
							SELECT NOM_PROVEE
								FROM " . $tabla_proveedores . "  
								WHERE cod_provee = '" . $comprobante->getProperty('cod_provee') . "'
					    ";

			my $query_rec = $query->queryrecord($queryst);
			my $txt_nombre_proveedor = $query_rec->{'NOM_PROVEE'};			
			
			if ($dir_docum eq $Ope::Config::dir_ar){
				my $new_path = Ope::Documento->getImgRoute($Cmp::Config::prefijo_img_web.$comprobante->getProperty('id_comprobante'));
				$dir_docum = $Ope::Config::dir_ar."/".$new_path;
			}							   
			my $ruta_archivo = $Cmp::Config::urlimagenesweb . "/" . $dir_docum . '/' . $Cmp::Config::prefijo_img_web . $comprobante->getProperty('id_comprobante') . '.' . $Cmp::Config::ext_img_web;
			
			my $v_combo_comprobantes	= $comprobante->ArmoComboTipoComp();
			my $v_combo_tipo_comp_afip	= $comprobante->ArmoComboTipoCompAfip();
			my $v_combo_estados 		= $comprobante->ArmoComboEstados();
			my $v_combo_monedas			= $comprobante->ArmoComboMonedas();
				
						
			#==== MUESTRO CAMPOS
			$camposform->{'txt_errores'}	= $txt_errores;

			#==== Campos
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_comprobante');
			$campoaux->setproperty('value',$comprobante->getProperty('id_comprobante'));
			$camposform->{'id_comprobante'}	= $campoaux->gethtml() . $comprobante->getProperty('id_comprobante');

			$camposform->{'id_sucursal'}		= $txt_nombre_empresa .  "(" . $comprobante->getProperty('id_sucursal') . ")";
			$camposform->{'tipo_comprobante'} 	= $v_combo_comprobantes->getdescripcion($comprobante->getProperty('cod_tipo_comprobante'));
			$camposform->{'id_tipo_comp_afip'} 	= $v_combo_tipo_comp_afip->getdescripcion($comprobante->getProperty('id_tipo_comp_afip'));
			$camposform->{'nro_comprobante'} 	= $comprobante->getProperty('nro_comprobante');
			$camposform->{'cod_provee'}		 	= $txt_nombre_proveedor . " (" . $comprobante->getProperty('cod_provee') . ")";
			$camposform->{'moneda'} 			= $v_combo_monedas->getdescripcion($comprobante->getProperty('id_moneda'));
			$camposform->{'cotizacion'} 		= $comprobante->getProperty('cotizacion');
			$camposform->{'cod_estado'} 		= $v_combo_estados->getdescripcion($comprobante->getProperty('cod_estado'));
			$camposform->{'fecha_emision'}		= $comprobante->getProperty('fecha_emision');
			$camposform->{'buque'} 				= $comprobante->getProperty('buque');
			$camposform->{'operacion'} 			= $comprobante->getDescOperacion($comprobante->getProperty('operacion'));
			$camposform->{'observaciones'}		= $comprobante->getProperty('observaciones');
			$camposform->{'importe'}			= $comprobante->getProperty('importe');
			$camposform->{'importe_total'}		= $comprobante->getProperty('importe_total');
			
			my $qr;
			if ($comprobante->getProperty('qr') eq '1'){
				if ($comprobante->getProperty('edit_qr') eq '1'){
					$qr = "EDITADO";
				}else{
					$qr = "SI";
				}
			}else{
				$qr = "NO";
			}
			
			$camposform->{'qr'}					= $qr;
			
			$comprobante->getImpuestosData("view");
			##$camposform->{'importe_total'}		= $comprobante->getProperty('importe') + $comprobante->getProperty('importe_impuestos');
			
			###### IMPUESTOS
			$camposform->{'tabla_impuestos'}	= $comprobante->getProperty('tabla_impuestos'); 
			$camposform->{'tabla_carga_impuestos'}	= "";

			##$camposform->{'action_form'}	= $Cmp::Config::cgiabmcomprobantesweb . "?action=addimpuesto&id_comprobante=" . $comprobante->getProperty('id_comprobante');
		
			$camposform->{'preview'}	= '<iframe src = "/share/scripts/viewerjs-0.5.8/ViewerJS/?zoom=1.10#' .  $ruta_archivo .  '" width="600" height="450" allowfullscreen webkitallowfullscreen></iframe>';

			#==== Campo type_code
			#my $v_combo_id_type 		= &armocomboTipocomprobante('id_type',$comprobante->getProperty( 'id_type'));
			#$camposform->{'id_type'}	= $v_combo_id_type->getdescripcion($comprobante->getProperty( 'id_type'));

			#==== Campo act_estado
			#$camposform->{'act_estado'}	= $comprobante->getProperty('desc_estado');

			$camposform->{'boton'}	= "";
			
			$camposform->{'botonera'}	= $comprobante->getBotonera();

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
						
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
	}	
	else
		{$pantalla = "Acción Inválida";}
		
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('ABM de Comprobantes Web');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}

sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;

	my $txt_errores     ="";
		
	if (($nextaction eq "descartar") || ($nextaction eq "setenproceso"))
		{
		 if (!$id_comprobante_input)
			{
			 $txt_errores .= "El Parámetro ID de comprobante es inválido.<br>\n";
			 $nextaction = 'view';
			}

		 return $action, $txt_errores;
		}
	elsif ($nextaction eq "update")
		{
			 if (!($forminput->getfield('id_comprobante')))
			 	{
				 $txt_errores .= "No se detecto el Identificador del comprobante.<br>\n";
				 $nextaction = 'edit';
			 	}

			 if (!($forminput->getfield('id_sucursal')))
			 	{
				 $txt_errores .= "Debe Seleccionar la sucursal.<br>\n";
				 $nextaction = 'edit';
			 	}

			 if (!($forminput->getfield('importe_total')))
			 	{
				 $txt_errores .= "Debe ingresar el importe total del comprobante.<br>\n";
				 $nextaction = 'edit';
			 	}
		}
	elsif ($nextaction eq "addimpuesto")
		{
			 if (!($forminput->getfield('id_comprobante')))
			 	{
				 $txt_errores .= "No se detecto el Identificador del comprobante.<br>\n";
				 $nextaction = 'view';
			 	}

			 if (!($forminput->getfield('importe_impuesto')))
			 	{
				 $txt_errores .= "Debe Ingresar el Importe del Impuesto.<br>\n";
				 $nextaction = 'view';
			 	}

			 if (!($forminput->getfield('tipo_impuesto')))
			 	{
				 $txt_errores .= "Debe seleccionar un tipo de impuesto.<br>\n";
				 $nextaction = 'view';
			 	}
		}			 
   return $nextaction, $txt_errores;
}

sub armocomboTipoOwner{
	my $campo_owner				= shift;
	my $tipo_owner_selected 	= shift;
	
	if (!$tipo_owner_selected)
		{$tipo_owner_selected = "LINEA";}
		
	my $combotowner= Std::ComboOpciones->new($campo_owner,$tipo_owner_selected);
	
	$combotowner->addopcion('LINEA','Línea');
	$combotowner->addopcion('LEASING','Leasing');
	$combotowner->addopcion('OTROS','Otros');

	return $combotowner;
}
sub armocomboEstadocomprobante{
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
