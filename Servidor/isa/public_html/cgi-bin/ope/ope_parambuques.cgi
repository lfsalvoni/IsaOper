#!C:\perl\bin\perl.exe
##############################################################################
# Programa Param buques
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use Date::Simple('date','today','ymd');
use CGI;
use Std::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Ope::Config;
use Std::HTMLObject;
use MIME::QuotedPrint;
use MIME::Base64;
use Ope::Cliente;


my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="parambuques";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_operacion_input	= $param->getparam("id");
my $id_sucursal_input	= $param->getparam("id_sucursal");
my $id_puerto_input		= $param->getparam("puerto");
my $cliente				= $param->getparam("cliente");
my $action				= $param->getparam("action");
my $action2				= $param->getparam("action2");

$action = "table";

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";
my $arreglooperaciones ;
my $cantoperaciones = 0;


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
	if ($action eq "table")
		{
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formparambuques);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			
			my $buqueaux	= Ope::Buque->new($conexionbd->conexion());
			
			my $mensaje;
			my $errores;
	
			if ($action2 eq 'update_params'){
				
				my $cant_rec = $forminput->getfield('cant_size');
			
				my $query_tran    = Std::Query->new($conexionbd->{'CONEXION'});
			
				$query_tran->inittran(); 	
	
				for ( my $x_rec=1; $x_rec <= $cant_rec ; $x_rec++)
				{
					
					my $id_size = $forminput->getfield('id_size_'.$x_rec);
							
					if ($id_size){
						$errores .= $buqueaux->updateParamBuques($query_tran,$id_size, $forminput);
					}
					
					
				}		
				
				if (!$errores){
				
					$query_tran->committran();
		
					$mensaje .= "<span class=\"mensajeok\"><br><br>The parameters have been updated.</span><br>";
				}else{
					$query_tran->rollbacktran();
		
					$mensaje = "<br><br>There was an error updating: <br><br>" . 
					$errores  . "<br>Please contact the administrator.<br>";
				}
			}
			
			$camposform->{'txt_errores'}   .= $mensaje;

			
			($camposform->{'param_table'}, $validaciones )	= $buqueaux->tableParamBuques();

			
			$camposform->{'action_form'}	= $Ope::Config::cgilismovs . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Guardar');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgiparambuques . "?action=table&action2=update_params";

		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}   else
		{ $pantalla = "Acción Inválida";}
		
		#===== ARMO PANTALLA

	    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	    $mensaje->setusuario($usuario);
    	$mensaje->settitulo('Par&aacute;metros de buques');
    	$mensaje->setcuerpo($pantalla);
    	$mensaje->mostrar();
		
	return 1;
}