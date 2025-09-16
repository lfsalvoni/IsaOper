#!C:\Perl\bin\perl.exe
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
use Tango::Config;
#use Spreadsheet::WriteExcel;
#use MIME::QuotedPrint;
#use MIME::Base64;
use Date::Simple('date','today','ymd');

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="liscomprobanteswebcmp";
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
my $operacion_input		= $param->getparam("id_operacion");
my $id_sucursal_input   = $param->getparam("id_sucursal");
my $estado_input		= $param->getparam("estado");
my $tipo_listado_input	= $param->getparam("tipo_listado");

if (!($action))
	{$action = "comprobantes";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action, $forminput);
 $Std::Config::debugging_digikol->ShowOnDebug('Accion: ' . $action . '<br>');
 
 if ($forminput->getfield('id_sucursal'))
	{$id_sucursal_input = $forminput->getfield('id_sucursal');}	
	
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
			my $sucur_usu	 = $usuario->getSucursalUsuario();
			(my $arreglosucursales, my $cantsucursales) = $usuario->getDatosUsuarioSucursales();

			my @ids = map { $_->{id_sucursal} } @$arreglosucursales;

			# creo condicion con las sucursales separadas por coma y excluyo las que no corresponden
			my $condicion = " WHERE id_sucursal IN (" . join(", ", @ids) . ") and id_sucursal not in (2, 3, 4, 5, 6, 9, 8)";

			if ( $sucur_usu eq 10 and $usuario->getGrupoUsuario() eq 'pagcru')
				{	$condicion = " WHERE id_empresa = 34 " ;}
			
			
			$tempform->setruta($Cmp::Config::formliscomprobantesweb);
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
			my $cmpaux = Cmp::Comprobantes_Web->new($conexionbd->conexion());
			my $v_combo_comprobantes	= $cmpaux->ArmoComboTipoComp();
			$camposform->{'tipocomp'}	= $v_combo_comprobantes->gethtml('Y');
						
			#==== Estado de Comprobante
			my $v_combo_estados 		= $cmpaux->ArmoComboEstados('RE');
			$camposform->{'estado'}	= $v_combo_estados->gethtml('Y','','value');

            #==== Empresa
            my $v_combo_empresas	= Std::ComboTabla->new($conexionbd->conexion(),'id_sucursal', $Cmp::Config::tablaempresas . $condicion , 'id_sucursal' , 'empresa_nombre',$sucur_usu,'','');
			$camposform->{'id_sucursal'}= $v_combo_empresas->gethtml('N');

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

			#==== Buque
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','buque');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='50';
			$atributos->{'maxlength'}='50';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'buque'}	= $campoaux->gethtml();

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
            my $v_combo_tipo_proveedores = Std::ComboTabla->new($conexionbd->conexion(),'tipo_provee', $Tango::Config::tablatipo_provee , 
											$Tango::Config::campo_cod_rubro , 
											$Tango::Config::campo_desc_rubro, $forminput->getfield('tipo_provee'),'','');
			$camposform->{'tipo_provee'} = $v_combo_tipo_proveedores->gethtml('Y');
			
			$camposform->{'titulo_adm'}		= "Excluir Administrativos: ";
					
			#==== Generar checkbox
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','checkbox');
			$campoaux->setproperty('name','cb_adm');
			$campoaux->setproperty('value','N');
			my $atributos=undef;
			$campoaux->setproperty('checked',0);
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'cb_adm'}	= $campoaux->gethtml();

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

			my $v_combo_salida					= &armocombosalida('impresion',    $forminput->getfield('salida'));
			$camposform->{'impresion'}    		= $v_combo_salida->gethtml();				
				
			$camposform->{'txt_errores'}	= $txt_errores;			

			#==== Boton Listar	
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Comprobantes');
			$camposform->{'boton'} 	= $campoaux->gethtml();


			$camposform->{'action_form'}	= $Cmp::Config::cgiliscomprobantesweb . "?action=listar";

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
			my $l_id_sucursal 	= $id_sucursal_input;
			my $l_id_imagen 	= $forminput->getfield('id_imagen');
			my $l_buque			= $forminput->getfield('buque');
			my $l_code_provee 	= $forminput->getfield('code_provee');
			my $l_provee_nombre	= $forminput->getfield('provee_nombre');
			my $l_tipo_provee	= $forminput->getfield('tipo_provee');
			my $l_cb_adm		= $forminput->getfield('cb_adm');
			my $l_salida		= $forminput->getfield('impresion');
			my $l_fecha_desde	= $forminput->getfield('fecha_desde');
			my $l_fecha_hasta	= $forminput->getfield('fecha_hasta');
			my $l_estado		= $forminput->getfield('cod_estado');
			my $l_tipo_listado	= $tipo_listado_input;
			
			if ( $estado_input ) 
				{$l_estado = $estado_input;}
				
			my $cmp = Cmp::Comprobantes_Web->new($conexionbd->conexion());
			$Std::Config::debugging_digikol->ShowOnDebug('Cree objeto comprobante <br>');
			my $resultado 		= "";
			
			$Std::Config::debugging_digikol->ShowOnDebug('Operacion: ' . $operacion_input . ' <br>');
			if ( $operacion_input )
			{
				
				my $tempform = Std::Template->new();
				$tempform->setruta($Cmp::Config::formconcomprobantesweb);
				$tempform->setheaderhtml(0);
				my $camposform;

				$camposform->{'boton'} 	= &armoboton("Cerrar", 'CLOSE');
				$Std::Config::debugging_digikol->ShowOnDebug('Antes de llamar a funcion ver....<br>');
				$camposform->{'tabla'}	= $cmp->listoComprobantes(
											  $l_id_sucursal
											, $l_id_imagen  
											, $l_code_provee
											, $l_provee_nombre
											, $l_tipo_provee
											, $l_cuit		
											, $l_tipo_comp
											, $l_nro_comp
											, $l_salida
											, $l_fecha_desde
											, $l_fecha_hasta
											, $l_estado
											, $permisos->tienepermiso('modificacion')
											, $operacion_input	
											, $l_tipo_listado	
											, $l_cb_adm
											, $l_buque
											);

				$tempform->setcampos($camposform);
				$pantalla = $tempform->parsear();
			}
			else
			{
				$Std::Config::debugging_digikol->ShowOnDebug('Voy x listado full <br>');
				$resultado= $cmp->listoComprobantes(
											  $l_id_sucursal
											, $l_id_imagen  
											, $l_code_provee
											, $l_provee_nombre
											, $l_tipo_provee
											, $l_cuit		
											, $l_tipo_comp
											, $l_nro_comp
											, $l_salida
											, $l_fecha_desde
											, $l_fecha_hasta
											, $l_estado
											, $permisos->tienepermiso('modificacion')
											, $operacion_input
											, $l_tipo_listado
											, $l_cb_adm
											, $l_buque
											);
				if ( $forminput->getfield('impresion') eq 'EX')								
					{$pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Cmp::Config::dirarchivosexcel  . $resultado .  "\">Click Aquí</a>.";}
				else	
					{$pantalla=$resultado;}							
			}								
			

		}
	else
		{my $pantalla = "Acción Inválida";}
		
	if ($forminput->getfield('salida') eq 'EX') 
	  {
			print $pantalla ;

	 } else {	
        #===== ARMO PANTALLA

    	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
		 
		if ( $operacion_input )
		{
			$Std::Config::debugging_digikol->ShowOnDebug('Operacion: ' . $operacion_input . ' <br>');
			$mensaje->settemplate($Std::Config::templatehelppopup);
		}	
	 

	     $mensaje->setusuario($usuario);
    	 $mensaje->settitulo('Listados de Comprobantes Web');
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
