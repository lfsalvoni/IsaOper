#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Cwd;
use CGI::Carp qw(fatalsToBrowser);
use File::Basename;   
use Std::Config;
use Tango::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Numero;
use Seg::Permisos;
use Seg::Usuario;
use Seg::Mensaje;
use Ope::Config;
use Ope::Operacion;
use Ope::Prestador;
use Ope::Buque;
use Ope::Certificado;
use Std::HTMLObject;
use Cmp::Config;
use Win32::Internet;

# Porción de código para levantar el archivo seleccionado
#-----------------------------------------------------------------------------------------------------------------------------#
$CGI::POST_MAX = 1024 * 5000;  
my $upload_dir = "../../certificados/";  
my $query = new CGI;  
my $filename ="";
my $filename =$query->param("archmov");
my ($sec,$min,$hour,$mday,$mon,$year,$wday,$yday,$isdst) = localtime;
$mon += 1;
my $datetime = sprintf "%02d%02d%04d%02d%02d%02d", $mon, $mday, $year, $hour, $min, $sec;
#-----------------------------------------------------------------------------------------------------------------------------#
my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="addcertificados";

my $param 				= Std::Parametros->new();
my $id_buque_input		= $param->getparam("id_buque");
my $id_certificado 		= $param->getparam("id_certificado");
my $archivo				= $param->getparam("archivo");
my $action				= $param->getparam("action");

my $forminput	= Std::Forms->new();
if ($forminput->getfield('id_buque'))
	{$id_buque_input = $forminput->getfield('id_buque');}

my $arreglocertificados ;
my $cantcertificados = 0;

$Std::Config::debugging_digikol->ShowOnDebug('Accion  -> ' . $action);	

my $txt_errores = "";

#-------------------------------------------------------------------------------------------------------------------------------
# Al  cambiar la forma del form, el objeto form no funciona correctamente y es necesario traer los campos del form como parametros.
#-------------------------------------------------------------------------------------------------------------------------------
my $id_tipo_certificado	= $query->param("id_tipo_certificado");
my $observacion		= $query->param("observacion");		

# -- --------------------------------------
# --  Cargo objetos
# -- --------------------------------------
my $buque_aux	= Ope::Buque->new($conexionbd->conexion());
my $certificado_aux = Ope::Certificado->new($conexionbd->conexion());
	
&PresentoPantalla($action, $txt_errores);
	
exit 1;

# -- --------------------------------------
# -- Funciones
# -- --------------------------------------
sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;				
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";

	if ( $action eq "view")
	{
		my $tempform = Std::Template->new();
		$tempform->setruta($Ope::Config::formaddcertificados);
		$tempform->setheaderhtml(0);

		my $camposform;
		my $validaciones="";
		$camposform->{'txt_errores'} = "";

		$camposform->{'txt_errores'}	= $txt_errores;		

		&muestroInfoCabecera( \$camposform, $buque_aux );

		#==== Campo categoria tipo certificado
		my $v_tipo_certificado	= Std::ComboTabla->new($conexionbd->conexion(),'id_tipo_certificado', 'isa_tipo_certificados' , 'id_tipo_certificado' , 'descripcion', '','','');
		$camposform->{'id_tipo_certificado'}= $v_tipo_certificado->gethtml('N');

		#==== Campo observacion
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','textarea');
		$campoaux->setproperty('name','observacion');
		$campoaux->setproperty('value',$certificado_aux->getProperty('observacion'));
		my $atributos=undef;
		$atributos->{'cols'}='40';
		$campoaux->setproperty('atributos',$atributos);
		$camposform->{'observacion'} 	= $campoaux->gethtml();
		$validaciones.= $campoaux->getvalidacionsubmit();
		
		#==== Botón grabar
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','submit');
		$campoaux->setproperty('name','boton');
		$campoaux->setproperty('value','Grabar Certificado');
		$camposform->{'boton'} 	= $campoaux->gethtml();
		$camposform->{'action_form'}	= $Ope::Config::cgicargarcertificados . '?action=agregar_cert&id_buque=' . $id_buque_input;

		#==== Setea la tabla de certificados
		($camposform->{'tabla_certificados'}) = $certificado_aux->getTablaCertificados($arreglocertificados, $cantcertificados, $id_buque_input);

		my $campoaux = Std::HTMLObject->new();
		$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

		$camposform->{'boton_view'} 	= $certificado_aux->armoboton("Ver buque", 'VIEW', $id_buque_input);

		$camposform->{'txt_errores'}	= $txt_errores;


		$tempform->setcampos($camposform);
		$pantalla = $tempform->parsear();
			
	} elsif ($action eq "agregar_cert")
		{
			
			my $upload_filehandle = $query->upload("archmov");

			if ($filename =~ /[.]pdf$/i) {
    			
    			$filename = $id_tipo_certificado . '-' . $id_buque_input . '-' . int (rand(1500)) . '.pdf';

				open ( UPLOADFILE, ">$upload_dir/$filename" ) or die "$!";
				binmode UPLOADFILE;

				while ( <$upload_filehandle> )
				{
					print UPLOADFILE;
				}

				close UPLOADFILE;

				$certificado_aux->setProperty('id_tipo_certificado',	 $id_tipo_certificado);	
				$certificado_aux->setProperty('observacion',	 		 $observacion);	
				$certificado_aux->setProperty('id_buque',              	 $id_buque_input);
				$certificado_aux->setProperty('archivo',    	     	 $filename);
				$certificado_aux->setProperty('usuario', 		    	 $usuario->getcampo('id_usuario'));

				my $errores="";
				$errores.=$certificado_aux->graboCertificado();

				$pantalla = "El certificado se ha cargado con exito.<br><br>Para volver a la pantalla anterior haga <a href=\"" . $Ope::Config::cgicargarcertificados . 
																	"?action=view&id_buque=" . $id_buque_input . "\">Click Aqui</a>";
			}
			else {
			    $pantalla = "El certificado no se ha cargado, debe tener formato PDF.<br><br>Para volver a la pantalla anterior haga <a href=\"" . $Ope::Config::cgicargarcertificados . 
																"?action=view&id_buque=" . $id_buque_input . "\">Click Aqui</a>";
			}	 
	   }
	elsif ($action eq "delete")
		{
			# Elimino Certificado

			my $errores="";
			$errores.=$certificado_aux->borroCertificado($id_buque_input, $id_certificado);
			
			$Std::Config::debugging_digikol->ShowOnDebug('Delete isa_buques_certificados : x' . $errores . 'x  <br>'); 
			
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al eliminar el buque:<br><br>" . $errores;
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
				
				}
			else
				{$pantalla = "El certificado se ha borrado con exito.<br><br>Para volver a la pantalla anterior haga <a href=\"" . $Ope::Config::cgicargarcertificados . 
																"?action=view&id_buque=" . $id_buque_input . "\">Click Aqui</a>";}
		}   
	else
		{$pantalla = "Acción Inválida";}
		
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Cargar Certificados');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}

sub muestroInfoCabecera {

	my $camposform			= shift;
	my $action				= shift;

	# Cargo información buque 
	my $object = Ope::Buque->new($conexionbd->conexion(),$id_buque_input);

	#### Seteo el nombre de la bandera
	my $query = Std::Query->new($conexionbd->conexion());
	my $bandera = $object->getProperty('bandera');
	my $query_stmt  = "";
	$query_stmt   = "  SELECT nombre"; 
	$query_stmt   .= " FROM  isa_paises ";
	$query_stmt   .= " WHERE  id_pais = '" . $bandera . "'" ;
	my $bandera_rec = $query->queryrecord($query_stmt);
	my $bandera_name = $bandera_rec->{'nombre'};

	#### Seteo el tipo de buque
	my $query = Std::Query->new($conexionbd->conexion());
	my $tipo = $object->getProperty('tipo_buque');
	my $query_stmt  = "";
	$query_stmt   = "  SELECT descripcion"; 
	$query_stmt   .= " FROM  isa_tipo_buques ";
	$query_stmt   .= " WHERE  id_tipo_buque = '" . $tipo . "'" ;
	my $tipo_rec = $query->queryrecord($query_stmt);
	my $tipo_name = $tipo_rec->{'descripcion'};

	#### Seteo el size
	my $query = Std::Query->new($conexionbd->conexion());
	my $size = $object->getProperty('size');
	my $query_stmt  = "";
	$query_stmt   = "  SELECT descripcion"; 
	$query_stmt   .= " FROM  isa_param_buques ";
	$query_stmt   .= " WHERE  id_size = '" . $size . "'" ;
	my $size_rec = $query->queryrecord($query_stmt);
	my $size_name = $size_rec->{'descripcion'};


	$$camposform->{'imo'}	= $object->getProperty('imo');
	$$camposform->{'nombre'}	= $object->getProperty('nombre');
	$$camposform->{'eslora'}	= $object->getProperty('eslora');
	$$camposform->{'manga'}	= $object->getProperty('manga');
	$$camposform->{'puntal'}	= $object->getProperty('puntal');
	$$camposform->{'coeficiente_fiscal'}	= $object->getProperty('coeficiente_fiscal');
	$$camposform->{'calado'}	= $object->getProperty('calado');
	$$camposform->{'tonel'}	= $object->getProperty('tonel');
	$$camposform->{'tonel_bruto'}	= $object->getProperty('tonel_bruto');
	$$camposform->{'size'}	= $size_name;
	$$camposform->{'tipo_buque'}	= $tipo_name;
	$$camposform->{'bandera'}	= $bandera_name;
	$$camposform->{'dwt'}	= $object->getProperty('dwt');
	$$camposform->{'id_estado'}	= $object->getProperty('id_estado');			
	
	return;
}








1;