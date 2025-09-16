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
#use Spreadsheet::WriteExcel;
#use MIME::QuotedPrint;
#use MIME::Base64;
use Date::Simple('date','today','ymd');

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="liscomprobantescmp";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $action				= $param->getparam("action");
my $tipo_input			= $param->getparam("tipo");
my $tipocomp_input		= $param->getparam("tipocomp");
my $nro_input			= $param->getparam("nro");
my $linea_input			= $param->getparam("linea");
my $tipocomp_pago       = $param->getparam("tipocomp_pago");
my $kind_input			= $param->getparam("kind");
my $fac_input			= $param->getparam("fac");

if (!($action))
	{$action = "comprobantes";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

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

	if ($action eq "comprobantes")
		{
			# Action que presenta la pantalla de filtros.
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Cmp::Config::formliscomprobantes);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
					
			#==== Nro de Comprobante
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nro');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='14';
			$atributos->{'maxlength'}='14';
			$campoaux->setproperty('atributos',$atributos);
			####$campoaux->setproperty('validacion','natural');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'nro'}	= $campoaux->gethtml();

			#==== Tipo de Comprobante
			my $v_combo_comprobantes	= &ArmoComboTipoComp();
			$camposform->{'tipocomp'}	= $v_combo_comprobantes->gethtml('N');

			my $v_combo_empresas;			
            #==== Empresa
			
			
			##IMPORTANTE, se agrega este if para que el user aleiva solo vea lo de magma, cuando se agregue magma a isaoper, buscar una solucion mas elegante. - LFS 11/07/24
			if ($usuario->getcampo('id_usuario') eq 'aleiva'){
				$v_combo_empresas	= Std::ComboTabla->new($conexionbd->conexion(),'id_empresa', $Cmp::Config::tablaempresas  . ' WHERE id_empresa in (31) ' , 'id_empresa' , 'empresa_nombre', 1,'','');
				$camposform->{'id_empresa'}= $v_combo_empresas->gethtml('N');
			}else{
				if (($usuario->getSucursalUsuario() == '7') and ($usuario->getGrupoUsuario ne 'tan'))
				{
					$v_combo_empresas	= Std::ComboTabla->new($conexionbd->conexion(),'id_empresa', $Cmp::Config::tablaempresas  . ' WHERE id_empresa in (28, 30, 34) ' , 'id_empresa' , 'empresa_nombre', 1,'','');
					$camposform->{'id_empresa'}= $v_combo_empresas->gethtml('N');
				}elsif (($usuario->getSucursalUsuario() == '10') )
				{
					$v_combo_empresas	= Std::ComboTabla->new($conexionbd->conexion(),'id_empresa', $Cmp::Config::tablaempresas  . ' WHERE id_empresa in (34) ' , 'id_empresa' , 'empresa_nombre', 1,'','');
					$camposform->{'id_empresa'}= $v_combo_empresas->gethtml('N');
				}else{
					$v_combo_empresas	= Std::ComboTabla->new($conexionbd->conexion(),'id_empresa', $Cmp::Config::tablaempresas , 'id_empresa' , 'empresa_nombre', 1,'','');
					$camposform->{'id_empresa'}= $v_combo_empresas->gethtml('Y');
				}
			}

			#==== Code Provee
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','code_provee');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='20';
			$atributos->{'maxlength'}='20';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'code_provee'}	= $campoaux->gethtml();
			
			#==== Imagen
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','id_imagen');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='20';
			$atributos->{'maxlength'}='20';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'id_imagen'}	= $campoaux->gethtml();

			#==== Nombre Provee
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','provee_nombre');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='100';
			$atributos->{'maxlength'}='100';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'provee_nombre'}	= $campoaux->gethtml();

            #==== Proveedor
            #my $v_combo_proveedores	= Std::ComboTabla->new($conexionbd->conexion(),'proveedor', $Tango::Config::tablaproveedores , $Tango::Config::campo_cod_ext_proveedor , $Tango::Config::campo_desc_proveedor, $forminput->getfield('proveedor'),'','');
			#$camposform->{'proveedor'}= $v_combo_proveedores->gethtml('Y');

            #==== CUIT
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','cuit');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='13';
			$atributos->{'maxlength'}='13';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','natural');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'cuit'}	= $campoaux->gethtml();
			
			#==== Fecha recep Desde 
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_recep_desde');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_recep_desde'} = $campoaux->gethtml();

			#==== Fecha recep Hasta
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_recep_hasta');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_recep_hasta'} = $campoaux->gethtml();
			
			#==== Fecha emis Desde 
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_emis_desde');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_emis_desde'} = $campoaux->gethtml();

			#==== Fecha emis Hasta
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_emis_hasta');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_emis_hasta'} = $campoaux->gethtml();

			my $v_combo_salida				= &armocombosalida('impresion',    $forminput->getfield('salida'));
			$camposform->{'impresion'}    	= $v_combo_salida->gethtml();	

			#==== estado_comp
			my $v_combo_estado_comp			= &armocomboEstadoComprobante('estado_comp',$forminput->getfield('estado_comp'));
			$camposform->{'estado_comp'}	= $v_combo_estado_comp->gethtml('Y');
			
				
			$camposform->{'txt_errores'}	= $txt_errores;			

			#==== Boton Listar	
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Comprobantes');
			$camposform->{'boton'} 	= $campoaux->gethtml();


			$camposform->{'action_form'}	= $Cmp::Config::cgiliscomprobantes . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
		}		
	elsif ($action eq "listar")
		{		
			$Std::Config::debugging_digikol->ShowOnDebug('Entro en accion listar.... <br>');
			my $l_tipo_comp 	= $forminput->getfield('tipocomp');
			my $l_nro_comp 		= $forminput->getfield('nro');
			my $l_cuit 			= $forminput->getfield('cuit');
			my $l_id_empresa 	= $forminput->getfield('id_empresa');
			my $l_id_imagen 	= $forminput->getfield('id_imagen');
			my $l_code_provee 	= $forminput->getfield('code_provee');
			my $l_provee_nombre	= $forminput->getfield('provee_nombre');
			my $l_salida		= $forminput->getfield('impresion');
			my $l_fecha_recep_desde	= $forminput->getfield('fecha_recep_desde');
			my $l_fecha_recep_hasta	= $forminput->getfield('fecha_recep_hasta');
			my $l_fecha_emis_desde	= $forminput->getfield('fecha_emis_desde');
			my $l_fecha_emis_hasta	= $forminput->getfield('fecha_emis_hasta');
			my $l_estado_comp	= $forminput->getfield('estado_comp');
			my $cmp = Cmp::Comprobantes->new($conexionbd->conexion());
			$Std::Config::debugging_digikol->ShowOnDebug('Cree objeto comprobante <br>');
			my $resultado= $cmp->listoComprobantes(
											  $l_id_empresa
											, $l_id_imagen  
											, $l_code_provee
											, $l_provee_nombre
											, $l_cuit		
											, $l_tipo_comp
											, $l_nro_comp
											, $l_salida
											, $l_fecha_recep_desde
											, $l_fecha_recep_hasta
											, $l_fecha_emis_desde
											, $l_fecha_emis_hasta
											, $permisos->tienepermiso('baja')
											, $l_estado_comp
											);
			if ( $forminput->getfield('impresion') eq 'EX')								
				{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Cmp::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
			else	
				{$pantalla=$resultado;}

		}
	else
		{my $pantalla = "Acción Inválida";}
		
	if ($forminput->getfield('salida') eq 'EX') 
	  {
			print $pantalla ;

	 } else {	
        #===== ARMO PANTALLA

    	 my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	     $mensaje->setusuario($usuario);
    	 $mensaje->settitulo('Listados de Comprobantes');
	     $mensaje->setcuerpo($pantalla);
    	 $mensaje->mostrar();
	}	 
    return 1;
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


sub armocomboEstadoComprobante{
	my $campo_reclamo	= shift;
	my $rec_selected 	= shift;
	
		
	my $comoinicio_fin= Std::ComboOpciones->new($campo_reclamo,$rec_selected);
	
	$comoinicio_fin->addopcion('cargado','Cargadas');
	$comoinicio_fin->addopcion('nocargado','No cargadas');
	

	return $comoinicio_fin;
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

sub ArmoComboTipoComp {
	my $combotipo= Std::ComboOpciones->new('tipocomp','', '', 'Y',5); 

	$combotipo->addopcion('','');
	$combotipo->addopcion('FAC','Facturas');
	$combotipo->addopcion('N/C','Notas de Crédito');
	$combotipo->addopcion('N/D','Notas de Débito');
	$combotipo->addopcion('NCI','Notas de Crédito Interna');
	$combotipo->addopcion('O/P','Órdenes de Pago');
	$combotipo->addopcion('OPF','Órdenes de Pago de Fondos');
	$combotipo->addopcion('REC','Recibos');
	
	return $combotipo;
}

sub ArmoComboImpresion {
	my $combotipo= Std::ComboOpciones->new('impresion','S'); 

	$combotipo->addopcion('S','Standard');
	$combotipo->addopcion('F','Detallado');
	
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

1;
