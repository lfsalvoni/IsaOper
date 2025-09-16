#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use CGI::Carp qw ( fatalsToBrowser );  
use File::Basename; 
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
use Pag::Config;
use Pag::Reclamo;
use Std::HTMLObject;
use Win32::Internet;

# Porción de código para levantar el archivo seleccionado
#-----------------------------------------------------------------------------------------------------------------------------
$CGI::POST_MAX = 1024 * 5000;  
my $upload_dir = "../../";  
my $query = new CGI;  
my $filename ="";
my $filename =$query->param("archmov");
my ($sec,$min,$hour,$mday,$mon,$year,$wday,$yday,$isdst) = localtime;
$mon += 1;
my $datetime = sprintf "%02d%02d%04d%02d%02d%02d", $mon, $mday, $year, $hour, $min, $sec;
#----------------------------------------------------------------------------------------------------------------------------- 
my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="pag_cargarreclamos";

my $param 				= Std::Parametros->new();
my $id_movimiento_input	= $param->getparam("id");
my $action				= $param->getparam("action");

if ( !$action )
{
	$action = "cargar_arch";
}	
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);



#-------------------------------------------------------------------------------------------------------------------------------
# Al  cambiar la forma del form, el objeto form no funciona correctamente y es necesario traer los campos del form como parametros.
#-------------------------------------------------------------------------------------------------------------------------------



my $forminput	= Std::Forms->new();



if (!tienePermisos($permisos, $action)) { 
	# No tiene Permisos...
	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	 
	 
	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Cargar Reclamos');
	$mensaje->setcuerpo("<br> Usted no tiene permisos para realizar esta acción. <br> ");
	$mensaje->mostrar();

}
	
					
# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------


my $txt_errores = "";

&PresentoPantalla($action, $txt_errores);
	
exit 1;

# -- --------------------------------------
# -- Funciones
# -- --------------------------------------

sub tienePermisos () {
	my $permisos	    = shift;
	my $action	        = shift;
	
	
	my $tienePermiso = 0;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Action -> ' . $action . '<br>');

	if (	$action eq 'importar'  or
			$action eq 'cargar_arch'   )
	{
		$tienePermiso = $permisos->tienepermiso('alta');
	} elsif ((($action eq 'edit' or $action eq 'update') ) 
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
	my $reclamoaux;
	
	if ( $action eq "cargar_arch")
	{
		$Std::Config::debugging_digikol->ShowOnDebug('Form ' . $Pag::Config::formcargaarchivos . ' <br>');
		my $tempform = Std::Template->new();
			
			$tempform->setruta($Pag::Config::formcargaarchivos);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			$camposform->{'txt_errores'} = "";
			
			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Grabar Reclamos');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			
			$camposform->{'action_form'}	= $Pag::Config::cgicargarreclamos . "?action=importar";

					
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
	} elsif ($action eq "importar")
		{
			my $cant_reclamos	= "";
			my $primer_registro	= 0;
			my $ind_recl		= 0;
			my $registro;
			my $arreglorecl;
			my $result	= "";
			my $nro_mov = 0;
			my $archivo = "";

			# Guardo el archivo en el directorio histórico public_html/archivos_containers/mov_automaticos
			if (!$filename) {
			
				$txt_errores ="<br>El movimiento no pudo grabarse por los siguientes errores : <br>" ;
				$txt_errores .=" No pudo encontrarse el archivo ...<br>";
				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
				return 1;
			} else{	
				$archivo = $Pag::Config::dirarchivoreclamos  . $datetime . "_reclamos.txt";
				open (OUTFILE, "> " . $archivo);
				binmode(OUTFILE);	
				while (my $bytesread = read($filename, my $buffer, 1024))
					{print OUTFILE $buffer;}
				close (OUTFILE);
			}
			
		   ### Abro archivo de contenedores vacios.
			open(F_RECLAMOS, $archivo )|| die "lo siento, no puedo encontrar " . $archivo . "\n";   
			while(<F_RECLAMOS>)               
			{                             

				my @registro = split(";", $_);  # la variable especial $_ contiene la línea actual
					
				# if ( length($registro[0]) > 3 or  length($registro[0]) < 3)
				# {
					# next;
				# }	
					
				$arreglorecl->[$ind_recl]{'cod_provee'} 		= $registro[0];			
				$arreglorecl->[$ind_recl]{'tipo_comp'} 			= $registro[1];
				$arreglorecl->[$ind_recl]{'nro_comp'} 			= $registro[2];
				
				$ind_recl++;
				
											
			} # Recorro el archivo y grabé el arreglo con los datos útiles    
			close(F_RECLAMOS);

			$Std::Config::debugging_digikol->ShowOnDebug('Ind_disp ' . $ind_recl . ' <br>');
			my $mensajes = "";
			my $insert_result = "";
			### GRABO Reclamos
			if ( $ind_recl > 0 ){
				$reclamoaux = Pag::Reclamo->new($conexionbd->conexion());
				($insert_result,$mensajes) = $reclamoaux->insert($arreglorecl, $ind_recl);
				$txt_errores .=  "<br>" . $mensajes;
				$result .= $insert_result;
			}	
						
			if (!$ind_recl  ) {			
				$txt_errores .=  "<br>" . "El Archivo no contiene registros para el tipo de accion seleccionado";
				$result .= "No hay registros disponibles para insertar" ;
			
			}
	
			if (!$result) {
			 $pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Todos Los reclamos fueron agregados ! <br><br>" ;
			}
			$pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br><br>" ;
			

			 
	} 
	else
		{$pantalla = "Acción Inválida";}
		
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Cargar Reclamos');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}




1;