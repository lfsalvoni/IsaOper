#!C:\perl\bin\perl.exe -w 
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use Std::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Correos;
use Std::Fecha;
# Agregados Seguridad
use Seg::Config;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Seg::Preferencias;

my $conexionbd = Std::BD->conecto(); 

# Agregados Seguridad
my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $nombre_pagina = "Preferencias";

my $id_programa   = "seg-preferencias";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

#print "Content-type: text/html\n\n";
#print "Testing:\n\n";

##############################################################################
#           OBTENCION DE PARAMETROS Y SELECCION DE OBJECTOS
##############################################################################

my $param = Std::Parametros->new();
my $action= $param->getparam("action"); 

my $forminput = Std::Forms->new();

##############################################################################
#                PROCESO DE SELECCION DE ACCION A REALIZAR
##############################################################################

if ( $action eq '' ){
	$action = 'blank';
}

if (!$permisos->tienepermiso('modificacion')) {
	# No tiene Permisos...
	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	 
	$mensaje->setusuario($usuario);
	$mensaje->settitulo($nombre_pagina);
	$mensaje->setcuerpo("<br> Usted no tiene permisos para realizar esta acción. <br> ");
	$mensaje->mostrar();

}

if ($action eq 'blank') {
	&PresentoPantalla($action);
} elsif ($action eq 'update') {
	   (my $estatodook, my $mensajeerror)=&validaciones($action,$forminput);
	   	if ($estatodook eq "no")
   			{&PresentoPantalla("correccion",$forminput,$mensajeerror);}
 	   	else
			{
			 &procesoupdate($forminput);

			 my $usuario = Seg::Usuario->new($conexionbd->conexion());

			 my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
				 
			 $mensaje->setusuario($usuario);
			 $mensaje->settitulo($nombre_pagina);
			 $mensaje->setcuerpo("<br> Los datos se han actualizado exitosamente.<br><br>Por favor, cierre su sesión e ingrese nuevamente al sistema. ");
			 $mensaje->mostrar();
			}
} else {
	# Error Accion no Manejada
	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	 
	$mensaje->setusuario($usuario);
	$mensaje->settitulo($nombre_pagina);
	$mensaje->setcuerpo("<br> Accion NO Manejada por este proceso .... <br> ");
	$mensaje->mostrar();

}

sub procesoupdate{
	my $formulario = shift;
	
	
	my $pwdencriptado= Std::Encripto->new($conexionbd->conexion(), $formulario->getfield("password"));
	
	my $queryaux="UPDATE seg_usuarios SET ";
	$queryaux.="password = '" . $pwdencriptado->getencriptado() . "' ";
	$queryaux.="WHERE id_usuario = '" . $usuario->getcampo('id_usuario') . "' ";

	my $query = Std::Query->new($conexionbd->conexion()); 
	$query->ejecuta($queryaux); 
		
	my $preferencias = Seg::Preferencias->new($conexionbd->conexion());

	$preferencias->setcampo('id_usuario',$usuario->getcampo('id_usuario'));
	$preferencias->setcampo('prog_startup',$formulario->getfield("prog_startup"));
	$preferencias->setcampo('directo1',$formulario->getfield("directo1"));
	$preferencias->setcampo('directo2',$formulario->getfield("directo2"));
	$preferencias->setcampo('directo3',$formulario->getfield("directo3"));
	$preferencias->setcampo('directo4',$formulario->getfield("directo4"));
	$preferencias->setcampo('directo5',$formulario->getfield("directo5"));
	
	$preferencias->update_db();
}

sub validaciones {
	my $tipoaccion = shift;
	my $formulario = shift;

	my $estatodook="si";
	my $mensajeerror="";
	
	# VALIDO CAMPOS
	################
	if ($formulario->getfield('password') eq "")
			{
			 $mensajeerror.="Debe ingresar el password<br>\n";
			 $estatodook="no";
			}
		
	if ($formulario->getfield('confpassword') eq "")
			{
			 $mensajeerror.="Debe ingresar el campo de confirmación de password<br>\n";
			 $estatodook="no";
			}		

	if ($formulario->getfield('confpassword') ne $formulario->getfield('password'))
			{
			 $mensajeerror.="Los passwords no coinciden<br>\n";
			 $estatodook="no";
			}		

	if (length($formulario->getfield('password')) < 6)
			{
			 $mensajeerror.="El password debe contener al menos 6 caracteres<br>\n";
			 $estatodook="no";
			}

	 my @retorno=($estatodook, $mensajeerror);
	 return @retorno;
}

sub PresentoPantalla{
	my $action 		= shift;
	my $formulario	= shift;
	my $txt_errores	= shift;
	
	#===== ARMO FORMULARIO
	my $tempform = Std::Template->new();
	
	my $camposform;
	my $preferencias = Seg::Preferencias->new($conexionbd->conexion(), $usuario->getcampo('id_usuario'));
	
	$tempform->setruta($Seg::Config::formpreferencias);
	$tempform->setheaderhtml(0);
	$camposform->{'action_form'}	= $Seg::Config::cgiPreferencias . "?action=update" ;

	if ($action eq 'blank' ) {

		$camposform->{'password'}		= $usuario->getcampo('password');
		$camposform->{'confpassword'}	= $usuario->getcampo('password');
		$camposform->{'prog_startup'} = $usuario->armocomboprogramas($preferencias->getcampo('prog_startup'),'prog_startup',1);
		$camposform->{'directo1'}	= $usuario->armocomboprogramas($preferencias->getcampo('directo1'),'directo1');
		$camposform->{'directo2'}	= $usuario->armocomboprogramas($preferencias->getcampo('directo2'),'directo2');
		$camposform->{'directo3'}	= $usuario->armocomboprogramas($preferencias->getcampo('directo3'),'directo3');
		$camposform->{'directo4'}	= $usuario->armocomboprogramas($preferencias->getcampo('directo4'),'directo4');
		$camposform->{'directo5'}	= $usuario->armocomboprogramas($preferencias->getcampo('directo5'),'directo5');
	}
	elsif ($action eq 'correccion' ) {
		$camposform->{'password'}		= $formulario->getfield('password');
		$camposform->{'confpassword'}	= $formulario->getfield('confpassword');

		$camposform->{'prog_startup'}	= $usuario->armocomboprogramas($formulario->getfield('prog_startup'),'prog_startup',1);
		$camposform->{'directo1'}	= $usuario->armocomboprogramas($formulario->getfield('directo1'),'directo1');
		$camposform->{'directo2'}	= $usuario->armocomboprogramas($formulario->getfield('directo2'),'directo2');
		$camposform->{'directo3'}	= $usuario->armocomboprogramas($formulario->getfield('directo3'),'directo3');
		$camposform->{'directo4'}	= $usuario->armocomboprogramas($formulario->getfield('directo4'),'directo4');
		$camposform->{'directo5'}	= $usuario->armocomboprogramas($formulario->getfield('directo5'),'directo5');
	}

	$camposform->{'txt_errores'}	= $txt_errores;

	$tempform->setcampos($camposform);
			

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
 
	$mensaje->setusuario($usuario);
	$mensaje->settitulo($nombre_pagina);
	$mensaje->setcuerpo($tempform->parsear());
	$mensaje->mostrar();
}
