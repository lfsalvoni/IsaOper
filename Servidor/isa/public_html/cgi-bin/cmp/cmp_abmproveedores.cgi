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
use Cmp::Proveedor;
use Std::HTMLObject;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="proveedores";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_container_input	= $param->getparam("id");
my $action				= $param->getparam("action");


if (!($action))
	{$action = "alta";}
	
if (!tienePermisos($permisos, $action, $id_container_input)) { 
	# No tiene Permisos...
	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	 
	 
	$mensaje->setusuario($usuario);
	$mensaje->settitulo('ABM de Contenedores');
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
	my $id_container    = shift;
	
	my $tienePermiso = 0;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Action -> ' . $action . '<br>');

	if ((($action eq 'alta' or $action eq 'add' ) and $id_container eq "") # Nuevo contenedor
	    )
	{
		$tienePermiso = $permisos->tienepermiso('alta');
	} elsif ((($action eq 'edit' or $action eq 'update' ) and $id_container ne "") 
	   ) {
	    $Std::Config::debugging_digikol->ShowOnDebug( 'Tengo permisos de modificación....');
		$tienePermiso = $permisos->tienepermiso('modificacion');
	} elsif ($action eq 'view') {
		$tienePermiso = $permisos->tienepermiso('consulta');
	} elsif ($action eq 'delete' ) {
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
            # -- Nuevo Contenedor
            # -- --------------------------------------

			my $tempform = Std::Template->new();
			
			$tempform->setruta($Cmp::Config::formabmproveedor);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'tabla_movs'}			= "";

			#==== Campo COD PROVEE
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','cod_provee);
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='6';
			$atributos->{'maxlength'}='6';
			$campoaux->setproperty('atributos',$atributos);
			#$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'cod_provee'}	= $campoaux->gethtml();
								
			#==== Campo Nombre proveedor
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nom_provee);
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='60';
			$atributos->{'maxlength'}='60';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'nom_provee'}	= $campoaux->gethtml();
			
			#==== Campo CUIT
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','CUIT);
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='15';
			$atributos->{'maxlength'}='15';
			$campoaux->setproperty('atributos',$atributos);
			#$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'CUIT'}	= $campoaux->gethtml();
			
			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Crear Proveedor');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Cmp::Config::cgiabmproveedores . "?action=add";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "edit")
		{
			my $camposform;
			my $validaciones="";
	}
	elsif ($action eq "add")
		{
			my $camposform;
			my $validaciones="";
			
			my $proveedor = Cmp::Proveedor->new($conexionbd->conexion());
			$proveedor->setProperty( 'cod_provee', $forminput->getfield('cod_provee') );
			$proveedor->setProperty( 'nom_provee',     $forminput->getfield('nom_provee') );
			$proveedor->setProperty( 'CUIT', 	  $forminput->getfield('CUIT') );
			my $errores = $proveedor->graboProveedor();

			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al agregar el proveedor:<br><br>" . $errores;
				 $pantalla .= "<br><br><a href=\"" . $Cmp::Config::cgiabmproveedores . "?action=view&id_container=" . $proveedor->getProperty('cod_provee') . "\">Click Aquí</a> para volver al proveedor";
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
				 
				}
			else
				{$pantalla = "El proveedor se ha agregado exitosamente.<br><br><a href=\"" . $Cmp::Config::cgiabmproveedores . "?action=view&id=" . $contenedor->getProperty('id_container') . "\">Click Aquí</a> para volver al proveedor";}											   											   
	}
	elsif ($action eq "view") {
		    # -- --------------------------------------
            # -- Nuevo Contenedor
            # -- --------------------------------------

			my $tempform = Std::Template->new();
			
			$tempform->setruta($Cnt::Config::formabmcontenedor);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			my $contenedor = Cnt::Container->new($conexionbd->conexion(), $id_container_input);

			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'tabla_movs'}			= "";

			#==== Campo ID CONTAINER

			$camposform->{'id_container'}	= $contenedor->getProperty( 'id_container');
			$camposform->{'id_owner'}		= $contenedor->getProperty( 'id_owner');

						#==== Campo type_code
			my $v_combo_id_type 		= &armocomboTipoContenedor('id_type',$contenedor->getProperty( 'id_type'));
			$camposform->{'id_type'}	= $v_combo_id_type->getdescripcion($contenedor->getProperty( 'id_type'));

			#==== Campo Tipo Owner
			my $v_combo_tipo_owner 		= &armocomboTipoOwner('tipo_owner',$contenedor->getProperty( 'tipo_owner'));
			$camposform->{'tipo_owner'}	= $v_combo_tipo_owner->getdescripcion($contenedor->getProperty( 'tipo_owner'));
			
			#==== Campo act_cargo
			my $v_combo_cargo 		= &armocomboCargoContenedor('act_cargo', $contenedor->getProperty( 'act_cargo'));
			$camposform->{'act_cargo'}	= $v_combo_cargo->getdescripcion($contenedor->getProperty( 'act_cargo'));
			
			#==== Campo act_estado
			$camposform->{'act_estado'}	= $contenedor->getProperty('desc_estado');

			$camposform->{'boton'}	= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
	}	
	else
		{$pantalla = "Acción Inválida";}
		
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('ABM Containers');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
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
	elsif ($nextaction eq "add")
		{
			 if (!($forminput->getfield('id_container')))
			 	{
				 $txt_errores .= "Debe Seleccionar un Identificador para el contenedor.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if (!($forminput->getfield('id_type')))
			 	{
				 $txt_errores .= "Debe Seleccionar el tipo de contendor.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if (!($forminput->getfield('tipo_owner')))
			 	{
				 $txt_errores .= "Debe Seleccionar un tipo de Owner.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if ($forminput->getfield('id_owner') eq "")
			 	{
				 $txt_errores .= "Debe Seleccionar un Identificador de Owner.<br>\n";
				 $nextaction = 'alta';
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
sub armocomboEstadoContenedor{
	my $campo				= shift;
	my $estado_selected 	= shift;
	
	if (!$estado_selected)
		{$estado_selected = "OK";}
		
	my $combotowner= Std::ComboOpciones->new($campo,$estado_selected);
	
	$combotowner->addopcion('OK','Ok');
	$combotowner->addopcion('OS','A reparar');
	
	return $combotowner;
}

sub armocomboTipoContenedor {
	my $campo_tipo		= shift;
	my $tipo_selected 	= shift;
	

	#===========================================
	# Traigo Tipos de contenedor
	#===========================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.="  id_type				 	as id_type, ";
	$queryst.="  type_code				 	as type_code, ";
	$queryst.="  iso_code				 	as iso_code, ";
	$queryst.="  type_name				 	as type_desc ";
	$queryst.=" FROM cnt_containers_types ";
	
	my $queryarticulos	= Std::Query->new($conexionbd->conexion());
	$queryarticulos->querymultiple($queryst);		
	my $arregloarticulos	= $queryarticulos->getfilas();		   
	my $cantarticulos   	= $queryarticulos->getcantfilas();

	my $combotipo= Std::ComboOpciones->new($campo_tipo); 

    for (my $x_articulos=0; $x_articulos<$cantarticulos; $x_articulos++)
	 {
		$combotipo->addopcion($arregloarticulos->[$x_articulos]{'id_type'},$arregloarticulos->[$x_articulos]{'iso_code'} . ' - ' . 
								$arregloarticulos->[$x_articulos]{'type_code'});
	 }
	 
	return $combotipo;
}

sub armocomboCargoContenedor {
	my $campo_tipo		= shift;
	my $cargo_selected 	= shift;
	

	#===========================================
	# Traigo Tipos de contenedor
	#===========================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.="  id_cargo				 	as id_cargo, ";
	$queryst.="  cargo_code				 	as cargo_code, ";
	$queryst.="  cargo_name				 	as cargo_desc ";
	$queryst.=" FROM cnt_containers_cargo ";
	
	my $queryarticulos	= Std::Query->new($conexionbd->conexion());
	$queryarticulos->querymultiple($queryst);		
	my $arregloarticulos	= $queryarticulos->getfilas();		   
	my $cantarticulos   	= $queryarticulos->getcantfilas();

	my $combotipo= Std::ComboOpciones->new($campo_tipo); 

    for (my $x_articulos=0; $x_articulos<$cantarticulos; $x_articulos++)
	 {
		$combotipo->addopcion($arregloarticulos->[$x_articulos]{'id_cargo'},$arregloarticulos->[$x_articulos]{'cargo_desc'} );
	 }
	 
	return $combotipo;
}


1;