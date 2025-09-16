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
use Cmp::Usuarios_Web;
use Std::HTMLObject;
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

my $id_programa="abmusuarioswebcmp";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 					= Std::Parametros->new();
my $id_sucursal_input		= $param->getparam("id_sucursal");
my $id_usuario_input		= $param->getparam("id_usuario_prov");
my $linea_input		= $param->getparam("linea");
my $action					= $param->getparam("action");

if (!($action))
	{$action = "listado";}
	
if (!tienePermisos($permisos, $action, $id_usuario_input)) { 
	# No tiene Permisos...
	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	 
	 
	$mensaje->setusuario($usuario);
	$mensaje->settitulo('ABM de Usuarios Web');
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
	my $id_usuario_prov    = shift;
	
	my $tienePermiso = 0;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Action -> ' . $action . '<br>');

	if ($action eq 'alta' or $action eq 'inicio' or $action eq 'add') {
		$tienePermiso = $permisos->tienepermiso('alta');
	} elsif ((($action eq 'edit' or $action eq 'update' ) and $id_usuario_prov ne "") 
	   ) {
	    $Std::Config::debugging_digikol->ShowOnDebug( 'Tengo permisos de modificación....');
		$tienePermiso = $permisos->tienepermiso('modificacion');
	} elsif ($action eq 'view' or $action eq 'listado' or $action eq 'listar') {
		$tienePermiso = $permisos->tienepermiso('consulta');
	} elsif ($action eq 'delete' ) {
		$tienePermiso = $permisos->tienepermiso('baja');
	}
	
	return $tienePermiso ;
	
}

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";

	if ($action eq "inicio")
		{
		    # -- --------------------------------------
            # -- Inicio seleccionando sucursal
            # -- --------------------------------------
			my $camposform;
			my $validaciones="";
			my $usuario_web = Cmp::Usuarios_Web->new($conexionbd->conexion());
			
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Cmp::Config::formseleccioneempresa);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

			$camposform->{'txt_errores'}	= $txt_errores;

			#==== Campo ID SUCURSAL
            my $v_combo_sucursales	= Std::ComboTabla->new($conexionbd->conexion(),'id_sucursal', $Cmp::Config::tablaempresas , 'id_sucursal' , 'empresa_nombre', $id_sucursal_input,'','');
			$camposform->{'id_sucursal'}= $v_combo_sucursales->gethtml('N');
			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Continuar');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'botonera'}	= $usuario_web->getBotonera("GRANDE");

			$camposform->{'action_form'}	= $Cmp::Config::cgiabmusuariosweb . "?action=alta";
			
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "listado")
		{
			my $usuario_web = Cmp::Usuarios_Web->new($conexionbd->conexion());

			# Action que presenta la pantalla de filtros.
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Cmp::Config::formlisusuariosweb);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

            #==== Empresa
            my $v_combo_empresas	= Std::ComboTabla->new($conexionbd->conexion(),'id_sucursal', $Cmp::Config::tablaempresas , 'id_sucursal' , 'empresa_nombre', $forminput->getfield('id_sucursal'),'','');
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
					
			#==== ID de Usuario
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','id_usuario_prov');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='13';
			$atributos->{'maxlength'}='13';
			$campoaux->setproperty('atributos',$atributos);
			####$campoaux->setproperty('validacion','natural');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'id_usuario_prov'}	= $campoaux->gethtml();

            #==== NOMBRE
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nombre');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='30';
			$atributos->{'maxlength'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'nombre'}	= $campoaux->gethtml();
			
            #==== APELLIDO
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','apellido');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='30';
			$atributos->{'maxlength'}='80';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'apellido'}	= $campoaux->gethtml();
			
            #==== EMAIL_USUARIO
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','email_usuario');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='30';
			$atributos->{'maxlength'}='80';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'email_usuario'}	= $campoaux->gethtml();
							
			$camposform->{'txt_errores'}	= $txt_errores;			

			#==== Boton Listar	
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Usuarios');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'botonera'}	= $usuario_web->getBotonera("GRANDE");

			$camposform->{'action_form'}	= $Cmp::Config::cgiambusuariosweb . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
		}					
	elsif ($action eq "listar")
		{
			$Std::Config::debugging_digikol->ShowOnDebug('Entro en accion listar.... <br>');
			
			my $l_id_usuario_prov = $forminput->getfield('id_usuario_prov');
			my $l_id_sucursal 		= $forminput->getfield('id_sucursal');
			my $l_code_provee		= $forminput->getfield('code_provee');			
			my $l_provee_nombre		= $forminput->getfield('provee_nombre');			
			my $nombre 				= $forminput->getfield('nombre');
			my $apellido 			= $forminput->getfield('apellido');
			my $email_usuario 		= $forminput->getfield('email_usuario');

			my $obj_usuario_web = Cmp::Usuarios_Web->new($conexionbd->conexion());
			
			$pantalla = $obj_usuario_web->getBotonera("GRANDE") . "<br>";

			$Std::Config::debugging_digikol->ShowOnDebug('Cree objeto usuario_web <br>');
			my $resultado= $obj_usuario_web->listoUsuarios(
											  $l_id_usuario_prov
											, $l_id_sucursal  
											, $l_code_provee
											, $l_provee_nombre
											, $nombre		
											, $apellido
											, $email_usuario
											);
											
			$pantalla.=$resultado;
		}
	elsif ($action eq "edit")
		{
		    # -- --------------------------------------
            # -- Editar Usuario
            # -- --------------------------------------
			my $camposform;
			my $validaciones="";
			my $usuario_web = Cmp::Usuarios_Web->new($conexionbd->conexion(), $id_usuario_input);

			if (!$txt_errores)
				{
					$forminput->setfield('id_usuario_prov'	, $usuario_web->getProperty('id_usuario_prov'));
					$forminput->setfield('id_sucursal'		, $usuario_web->getProperty('id_sucursal'));
					$forminput->setfield('cod_provee'		, $usuario_web->getProperty('cod_provee'));
					$forminput->setfield('nombre'			, $usuario_web->getProperty('nombre'));
					$forminput->setfield('apellido'			, $usuario_web->getProperty('apellido'));
					$forminput->setfield('email_usuario'	, $usuario_web->getProperty('email_usuario'));
					$forminput->setfield('password'			, $usuario_web->getProperty('password'));
					$forminput->setfield('habilitado'		, $usuario_web->getProperty('habilitado'));
					$forminput->setfield('usuario_interno'	, $usuario_web->getProperty('usuario_interno'));
					$forminput->setfield('observaciones'	, $usuario_web->getProperty('observaciones'));
				}			
			
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Cmp::Config::formabmusuariosweb);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

			$camposform->{'txt_errores'}	= $txt_errores;

			if (!$usuario_web->setDataEmpresaProveedor())
				{
					$camposform->{'txt_errores'} = $usuario_web->getProperty('error_message');
				}
				
			#==== Campo ID USUARIO
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_usuario_prov');
			$campoaux->setproperty('value',$usuario_web->getProperty('id_usuario_prov'));
			$camposform->{'id_usuario_prov'}	= $campoaux->gethtml() . $usuario_web->getProperty('id_usuario_prov');
			
			#==== Campo ID SUCURSAL
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_sucursal');
			$campoaux->setproperty('value',$usuario_web->getProperty('id_sucursal'));
			$camposform->{'id_sucursal'}	= $campoaux->gethtml() . $usuario_web->getProperty('empresa_nombre') . " (" . $usuario_web->getProperty('id_sucursal') . ")";

            #==== Proveedor
            my $v_combo_proveedores	= Std::ComboTabla->new($conexionbd->conexion(),'cod_provee', $usuario_web->getProperty('tabla_proveedores') , 'cod_provee' , 'nom_provee', $forminput->getfield('cod_provee'),'','');
			$camposform->{'cod_provee'}= $v_combo_proveedores->gethtml('N');
			
			#==== Campo Nombre
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nombre');
			$campoaux->setproperty('value',$forminput->getfield('nombre'));
			my $atributos=undef;
			$atributos->{'size'}='30';
			$atributos->{'maxlength'}='45';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','N');
			$camposform->{'nombre'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Campo Apellido
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','apellido');
			$campoaux->setproperty('value',$forminput->getfield('apellido'));
			my $atributos=undef;
			$atributos->{'size'}='30';
			$atributos->{'maxlength'}='60';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','N');
			$camposform->{'apellido'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo ID SUCURSAL
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','email_usuario');
			$campoaux->setproperty('value',$usuario_web->getProperty('email_usuario'));
			$camposform->{'email_usuario'}	= $campoaux->gethtml() . $usuario_web->getProperty('email_usuario');

			#==== Campo Password
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','password');
			$campoaux->setproperty('value',$forminput->getfield('password'));
			my $atributos=undef;
			$atributos->{'size'}='30';
			$atributos->{'maxlength'}='80';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','N');
			$camposform->{'password'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo Habilitado
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','checkbox');
			$campoaux->setproperty('name','habilitado');
			$campoaux->setproperty('value','1');				
			my $atributos=undef;
			$atributos->{'maxlength'}='10';
			if ($forminput->getfield('habilitado'))
				{$campoaux->setproperty('checked',1);}
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'habilitado'} = $campoaux->gethtml();
			
			#==== Campo usuario_interno
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','checkbox');
			$campoaux->setproperty('name','usuario_interno');
			$campoaux->setproperty('value','1');				
			my $atributos=undef;
			$atributos->{'maxlength'}='10';
			if ($forminput->getfield('usuario_interno'))
				{$campoaux->setproperty('checked',1);}
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'usuario_interno'} = $campoaux->gethtml();
			
            #==== Campo Observaciones
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','observaciones');
			$campoaux->setproperty('content',$forminput->getfield('observaciones'));
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'observaciones'} 	= $campoaux->gethtml();
			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Aplicar cambios');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Cmp::Config::cgiabmusuariosweb . "?action=update&id_usuario_prov=" . $usuario_web->getProperty('id_usuario_prov');
			
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
			
			$camposform->{'botonera'} = "";
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();		
		}
	elsif ($action eq "alta")
		{
		    # -- --------------------------------------
            # -- Alta de Usuario
            # -- --------------------------------------
			my $camposform;
			my $validaciones="";
			my $usuario_web = Cmp::Usuarios_Web->new($conexionbd->conexion());

			my $tempform = Std::Template->new();
			
			$tempform->setruta($Cmp::Config::formabmusuariosweb);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

			$camposform->{'txt_errores'}	= $txt_errores;
			my $valor_habilitado = $forminput->getfield('habilitado');
			my $valor_usuario_interno = $forminput->getfield('usuario_interno');
			
			if (!$txt_errores)
				{$valor_habilitado = 1;
				 $valor_usuario_interno = '';
				}
				
			#==== Campo ID USUARIO
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_usuario_prov');
			$campoaux->setproperty('value',$usuario_web->getProperty('id_usuario_prov'));
			$camposform->{'id_usuario_prov'} = $campoaux->gethtml() . "Asignado autom&aacute;ticamente";

			#==== Campo ID SUCURSAL
			my $query  = Std::Query->new($conexionbd->conexion());
			
			my $queryst="
							SELECT empresa_nombre, empresa_base, dir_docum 
								FROM " . $Cmp::Config::tablaempresas  . "  e 
								WHERE id_sucursal = " . $forminput->getfield('id_sucursal') . " 
					    ";
			my $query_rec = $query->queryrecord($queryst);
			my $txt_nombre_empresa = $query_rec->{'empresa_nombre'};			
			my $empresa_base = $query_rec->{'empresa_base'};

			my $tabla_proveedores = $query_rec->{'empresa_base'} . ".dbo.CPA01 as proveedores"; 
						
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_sucursal');
			$campoaux->setproperty('value',$forminput->getfield('id_sucursal'));
			$camposform->{'id_sucursal'}	= $campoaux->gethtml() . $txt_nombre_empresa . " (" . $forminput->getfield('id_sucursal') . ") 
			<a href='" . $Cmp::Config::cgiabmusuariosweb . "?action=inicio'>Cambiar</a>";

            #==== Proveedor
			my $v_combo_proveedores = &armocomboProveedores('cod_provee',$usuario_web->getProperty('cod_provee'),$tabla_proveedores);
			$camposform->{'cod_provee'}= $v_combo_proveedores->gethtml('N');
			
			#==== Campo Nombre
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nombre');
			$campoaux->setproperty('value',$forminput->getfield('nombre'));
			my $atributos=undef;
			$atributos->{'size'}='30';
			$atributos->{'maxlength'}='45';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','N');
			$camposform->{'nombre'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Campo Apellido
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','apellido');
			$campoaux->setproperty('value',$forminput->getfield('apellido'));
			my $atributos=undef;
			$atributos->{'size'}='30';
			$atributos->{'maxlength'}='60';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','N');
			$camposform->{'apellido'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo Email Usuario
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','email_usuario');
			$campoaux->setproperty('value',$forminput->getfield('email_usuario'));
			my $atributos=undef;
			$atributos->{'size'}='30';
			$atributos->{'maxlength'}='255';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','N');
			$camposform->{'email_usuario'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo Password
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','password');
			$campoaux->setproperty('value',$forminput->getfield('password'));
			my $atributos=undef;
			$atributos->{'size'}='30';
			$atributos->{'maxlength'}='80';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','N');
			$camposform->{'password'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo Habilitado
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','checkbox');
			$campoaux->setproperty('name','habilitado');
			$campoaux->setproperty('value','1');				
			my $atributos=undef;
			$atributos->{'maxlength'}='10';
			if ($valor_habilitado)
				{$campoaux->setproperty('checked',1);}
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'habilitado'} = $campoaux->gethtml();
			
			#==== Campo usuario_interno
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','checkbox');
			$campoaux->setproperty('name','usuario_interno');
			$campoaux->setproperty('value','1');				
			my $atributos=undef;
			$atributos->{'maxlength'}='10';
			if ($valor_usuario_interno)
				{$campoaux->setproperty('checked',1);}
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'usuario_interno'} = $campoaux->gethtml();
			
            #==== Campo Observaciones
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','observaciones');
			$campoaux->setproperty('content',$forminput->getfield('observaciones'));
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'observaciones'} 	= $campoaux->gethtml();
			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Ingresar Usuario');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Cmp::Config::cgiabmusuariosweb . "?action=add";
			
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
			
			$camposform->{'botonera'} = "";
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "update")
		{
			my $camposform;
			my $validaciones="";
			
			my $usuario_web = Cmp::Usuarios_Web->new($conexionbd->conexion(), $forminput->getfield('id_usuario_prov'));
			
			if (!$usuario_web->getProperty('id_usuario_prov'))
				{
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al modificar el usuario:<br><br>No se pudo cargar el usuario</span>";
				}
			else
				{
					my $value_habilitado = 0;
					if ($forminput->getfield('habilitado'))
						{$value_habilitado = 1;}
					
					my $value_usuario_interno = 0;
					if ($forminput->getfield('usuario_interno'))
						{$value_usuario_interno = 1;}
						
					$usuario_web->setProperty( 'id_usuario_prov',$forminput->getfield('id_usuario_prov') );
					$usuario_web->setProperty( 'id_sucursal', 	$forminput->getfield('id_sucursal') );
					$usuario_web->setProperty( 'cod_provee', 	$forminput->getfield('cod_provee') );
					$usuario_web->setProperty( 'nombre', 		$forminput->getfield('nombre') );
					$usuario_web->setProperty( 'apellido', 		$forminput->getfield('apellido') );
					$usuario_web->setProperty( 'email_usuario', $forminput->getfield('email_usuario') );
					$usuario_web->setProperty( 'password', 		$forminput->getfield('password') );
					$usuario_web->setProperty( 'habilitado', 	$value_habilitado );
					$usuario_web->setProperty( 'usuario_interno', 	$value_usuario_interno );
					$usuario_web->setProperty( 'observaciones', $forminput->getfield('observaciones') );
						
					if (!$usuario_web->actualizoUsuario())
						{
						 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al modificar el usuario:<br><br>" . $usuario_web->getProperty('error_message');
						 $pantalla .= "<br><br><a href=\"" . $Cmp::Config::cgiabmusuariosweb . "?action=view&id_usuario_prov=" . $usuario_web->getProperty('id_usuario_prov') . "\">Click Aquí</a> para volver al usuario";
						 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
						}
					else
						{
							$pantalla = "El usuario fue modificado exitosamente.<br><br><a href=\"" . $Cmp::Config::cgiabmusuariosweb . "?action=view&id_usuario_prov=" . $usuario_web->getProperty('id_usuario_prov') . "\">Click Aquí</a> para volver al usuario";
						}	   											   
				}
		}
	elsif ($action eq "delete")
		{
			my $camposform;
			my $validaciones="";
			
			my $usuario_web = Cmp::Usuarios_Web->new($conexionbd->conexion(), $id_usuario_input);
							
			if (!$usuario_web->getProperty('id_usuario_prov'))
				{
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al eliminar el usuario:<br><br>No se pudo cargar el usuario</span>";
				}
			else
				{
					if (!$usuario_web->eliminoUsuario())
						{
						 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al modificar el usuario:<br><br>" . $usuario_web->getProperty('error_message' . "</span>");
						}
					else
						{
							$pantalla = "El usuario fue eliminado exitosamente.<br><br>";
						}	   											   
				}	
		}
	elsif ($action eq "add")
		{
			my $camposform;
			my $validaciones="";
			
			my $usuario_web = Cmp::Usuarios_Web->new($conexionbd->conexion());
			
			my $value_habilitado = 0;
			my $value_usuario_interno = 0;
			$Std::Config::debugging_digikol->ShowOnDebug('Habilitado -> ' . $forminput->getfield('habilitado') . '<br>');
			
			if ($forminput->getfield('habilitado'))
				{$value_habilitado = 1;}
				
			if ($forminput->getfield('usuario_interno'))
				{$value_usuario_interno = 1;}
				
			$usuario_web->setProperty( 'id_usuario_prov', '' );
			$usuario_web->setProperty( 'id_sucursal', 	$forminput->getfield('id_sucursal') );
			$usuario_web->setProperty( 'cod_provee', 	$forminput->getfield('cod_provee') );
			$usuario_web->setProperty( 'nombre', 		$forminput->getfield('nombre') );
			$usuario_web->setProperty( 'apellido', 		$forminput->getfield('apellido') );
			$usuario_web->setProperty( 'email_usuario', $forminput->getfield('email_usuario') );
			$usuario_web->setProperty( 'password', 		$forminput->getfield('password') );
			$usuario_web->setProperty( 'habilitado', 	$value_habilitado );
			$usuario_web->setProperty( 'usuario_interno', 	$value_usuario_interno );
			$usuario_web->setProperty( 'observaciones', $forminput->getfield('observaciones') );
				
			if (!$usuario_web->ingresoUsuario())
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al dar de alta el usuario:<br><br>" . $usuario_web->getProperty('error_message');
				 $pantalla .= "<br><br><a href=\"" . $Cmp::Config::cgiabmusuariosweb . "?action=view&id_usuario_prov=" . $usuario_web->getProperty('id_usuario_prov') . "\">";
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
				}
			else
				{
					$pantalla = "El usuario fue agregado exitosamente.<br><br><a href=\"" . $Cmp::Config::cgiabmusuariosweb . "?action=view&id_usuario_prov=" . $usuario_web->getProperty('id_usuario_prov') . "\">Click Aquí</a> para volver al usuario";
				}											   											   
		}
	elsif ($action eq "view") {
		    # -- --------------------------------------
            # -- Ver Usuario
            # -- --------------------------------------

			my $tempform = Std::Template->new();
			
			$tempform->setruta($Cmp::Config::formabmusuariosweb);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			my $usuario_web = Cmp::Usuarios_Web->new($conexionbd->conexion(), $id_usuario_input);

			if (!$usuario_web->getProperty('id_usuario_prov'))
				{
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al mostrar el usuario:<br><br>No se pudo cargar el usuario</span>";
				}
			else
				{
					$camposform->{'txt_errores'}	= $txt_errores;
					
					#==== Empresa
					if (!$usuario_web->setDataEmpresaProveedor())
						{
							$camposform->{'txt_errores'} = $usuario_web->getProperty('error_message');
						}
											
					#==== MUESTRO CAMPOS
					$camposform->{'txt_errores'}	= $txt_errores;

					#==== Campo ID USUARIO
					my $campoaux = Std::HTMLObject->new();	
					$campoaux->setproperty('tipo','hidden');
					$campoaux->setproperty('name','id_usuario_prov');
					$campoaux->setproperty('value',$usuario_web->getProperty('id_usuario_prov'));
					$camposform->{'id_usuario_prov'}= $campoaux->gethtml() . $usuario_web->getProperty('id_usuario_prov');

					$camposform->{'id_sucursal'}	= $usuario_web->getProperty('empresa_nombre') .  " (" . $usuario_web->getProperty('id_sucursal') . ")";
					$camposform->{'nombre'} 		= $usuario_web->getProperty('nombre');
					$camposform->{'apellido'} 		= $usuario_web->getProperty('apellido');
					$camposform->{'email_usuario'} 	= $usuario_web->getProperty('email_usuario');
					$camposform->{'password'} 		= $usuario_web->getProperty('password');
					
					my $txt_habilitado = "No";
					if ($usuario_web->getProperty('habilitado'))
						{$txt_habilitado = "Si";}
						
					my $txt_usuario_interno = "No";
					if ($usuario_web->getProperty('usuario_interno'))
						{$txt_usuario_interno = "Si";}
						
					$camposform->{'habilitado'} 	= $txt_habilitado;
					$camposform->{'usuario_interno'} 	= $txt_usuario_interno;
					$camposform->{'observaciones'} 	= $usuario_web->getProperty('observaciones');
					
					$camposform->{'cod_provee'}		 	= $usuario_web->getProperty('nom_provee') . " (" . $usuario_web->getProperty('cod_provee') . ")";
					
					$camposform->{'boton'}	= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
					
					$camposform->{'botonera'}	= $usuario_web->getBotonera("GRANDE");

					my $campoaux = Std::HTMLObject->new();
					$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
								
					$tempform->setcampos($camposform);
					$pantalla = $tempform->parsear();
				}
	}	
	else
		{$pantalla = "Acción Inválida";}
		
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('ABM de Usuarios Web');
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
		 if (!$forminput->getfield('id_sucursal'))
			{
			 $txt_errores .= "Debe Seleccionar una sucursal para continuar.<br>\n";
			 $nextaction = 'inicio';
			}

		 return $action, $txt_errores;
		}
	elsif ($nextaction eq "update")
		{
			 if (!($forminput->getfield('id_usuario_prov')))
			 	{
				 $txt_errores .= "No se detecto el Identificador del usuario.<br>\n";
				 $nextaction = 'edit';
			 	}
				
			 if (!($forminput->getfield('id_sucursal')))
			 	{
				 $txt_errores .= "Debe Seleccionar la sucursal.<br>\n";
				 $nextaction = 'edit';
			 	}

			 if (!($forminput->getfield('cod_provee')))
			 	{
				 $txt_errores .= "Debe Seleccionar el Proveedor.<br>\n";
				 $nextaction = 'edit';
			 	}

			 if (!($forminput->getfield('nombre')))
			 	{
				 $txt_errores .= "Debe ingresar el nombre.<br>\n";
				 $nextaction = 'edit';
			 	}

			 if (!($forminput->getfield('apellido')))
			 	{
				 $txt_errores .= "Debe ingresar el apellido.<br>\n";
				 $nextaction = 'edit';
			 	}

			 if (!($forminput->getfield('email_usuario')))
			 	{
				 $txt_errores .= "Debe ingresar el Email.<br>\n";
				 $nextaction = 'edit';			
			 	}
			  else
				{
				   my $queryst.=" 
								SELECT *
									FROM cmp_usuarios_prov
									WHERE email_usuario = '" . $forminput->getfield('email_usuario') . "' 
									  AND id_sucursal = '" . $forminput->getfield('id_sucursal') . "' 
									  AND id_usuario_prov != '" . $forminput->getfield('id_usuario_prov') . "' 
							  ";
			
					my $query     = Std::Query->new($conexionbd->conexion());
					 $Std::Config::debugging_digikol->ShowOnDebug('consulta: ' . $queryst . '<br>');
					my $query_rec = $query->queryrecord($queryst);

					if ($query_rec->{'id_usuario_prov'})
						{
						 $txt_errores .= "El Email ya está siendo utilizado por el usuario con id " . $query_rec->{'id_usuario_prov'} .  ".<br>\n";
						 $nextaction = 'edit';
						}
				}

			if (!($forminput->getfield('password')))
			 	{
				 $txt_errores .= "Debe ingresar el Password.<br>\n";
				 $nextaction = 'edit';
			 	}			
		}
	elsif ($nextaction eq "add")
		{		
			 if (!($forminput->getfield('id_sucursal')))
			 	{
				 $txt_errores .= "Debe Seleccionar la sucursal.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if (!($forminput->getfield('id_sucursal')))
			 	{
				 $txt_errores .= "Debe Seleccionar la sucursal.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if (!($forminput->getfield('cod_provee')))
			 	{
				 $txt_errores .= "Debe Seleccionar el Proveedor.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if (!($forminput->getfield('nombre')))
			 	{
				 $txt_errores .= "Debe ingresar el nombre.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if (!($forminput->getfield('apellido')))
			 	{
				 $txt_errores .= "Debe ingresar el apellido.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if (!($forminput->getfield('email_usuario')))
			 	{
				 $txt_errores .= "Debe ingresar el Email.<br>\n";
				 $nextaction = 'alta';			
			 	}
			  else
				{
				   my $queryst.=" 
								SELECT *
									FROM cmp_usuarios_prov
									WHERE email_usuario = '" . $forminput->getfield('email_usuario') . "' 
									  AND id_sucursal = '" . $forminput->getfield('id_sucursal') . "' 
							  ";
				$Std::Config::debugging_digikol->ShowOnDebug('consulta en alta: ' . $queryst . '<br>');
					my $query     = Std::Query->new($conexionbd->conexion());
					my $query_rec = $query->queryrecord($queryst);

					if ($query_rec->{'id_usuario_prov'})
						{
						 $txt_errores .= "El Email ya está siendo utilizado por el usuario con id " . $query_rec->{'id_usuario_prov'} .  ".<br>\n";
						 $nextaction = 'alta';
						}
				}

			if (!($forminput->getfield('password')))
			 	{
				 $txt_errores .= "Debe ingresar el Password.<br>\n";
				 $nextaction = 'alta';
			 	}			
		}
		 
   return $nextaction, $txt_errores;
}

sub armocomboProveedores {
	my $campo_tipo		= shift;
	my $tipo_selected 	= shift;
	my $tabla 			= shift;

	#===========================================
	# Traigo Tipos de contenedor
	#===========================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.="  cod_provee, ";
	$queryst.="  NOM_PROVEE + ' (' + N_CUIT + ')' as nom_provee ";
	$queryst.=" FROM ".$tabla." order by 2 ";
	
	my $query	= Std::Query->new($conexionbd->conexion());
	$query->querymultiple($queryst);		
	my $arreglo	= $query->getfilas();		   
	my $cant   	= $query->getcantfilas();

	my $combotipo= Std::ComboOpciones->new($campo_tipo); 

    for (my $x_articulos=0; $x_articulos<$cant; $x_articulos++)
	 {
		$combotipo->addopcion($arreglo->[$x_articulos]{'cod_provee'},$arreglo->[$x_articulos]{'nom_provee'});
	 }
	 
	return $combotipo;
}

1;
