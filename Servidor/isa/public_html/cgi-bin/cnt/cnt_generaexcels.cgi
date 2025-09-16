#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Tango::Config;
use Tango::OC;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Hora;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Cnt::Config;
use Cnt::Movimiento;
use Std::HTMLObject;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="generarexcels";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_movimiento_input	= $param->getparam("id");
my $action				= $param->getparam("action");

my $forminput	= Std::Forms->new();

if (!($action))
	{$action = "generar";}

my $txt_errores = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);

&PresentoPantalla($action, $txt_errores);
	
exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";

	if ($action eq "generar")
		{			
			my $movimientoaux	= Cnt::Movimiento->new($conexionbd->conexion(),$id_movimiento_input);
			$Std::Config::debugging_digikol->ShowOnDebug("Movimiento: " . $movimientoaux->getProperty('tipo_mov') . "... <br>");    
			if ( $movimientoaux->getProperty('tipo_mov') eq 'DESCARGA_VACIO' ){
			
				$Std::Config::debugging_digikol->ShowOnDebug("Genero excel DISCHARGE.... <br>");       
				my $file_name = $movimientoaux->generarXlsDischarge();		
				$pantalla = "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Cnt::Config::dirarchivosexcel  . $file_name .  "\">Click Aquí</a>.";
				
			} elsif (($movimientoaux->getProperty('tipo_mov') eq 'LOAD_FULL')){
		
				$Std::Config::debugging_digikol->ShowOnDebug("Genero excel LDF.... <br>");       
				my $file_name = $movimientoaux->generarXlsLoadCarga();		
				$pantalla = "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Cnt::Config::dirarchivosexcel  . $file_name .  "\">Click Aquí</a>.";
				
			}elsif (($movimientoaux->getProperty('tipo_mov') eq 'OUT_MTY_OK')){
		
				$Std::Config::debugging_digikol->ShowOnDebug("Genero excel DMT.... <br>");       
				my $file_name = $movimientoaux->generarXlsDispatched();		
				$pantalla = "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Cnt::Config::dirarchivosexcel  . $file_name .  "\">Click Aquí</a>.";
				
			}elsif (($movimientoaux->getProperty('tipo_mov') eq 'MOV_DEPOTS')){
		
				$Std::Config::debugging_digikol->ShowOnDebug("Genero excel TRM.... <br>");       
				my $file_name = $movimientoaux->generarXlsMovDepositos();		
				$pantalla = "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Cnt::Config::dirarchivosexcel  . $file_name .  "\">Click Aquí</a>.";
				
			}elsif (($movimientoaux->getProperty('tipo_mov') eq 'STK_MTY_VACIOS') or ($movimientoaux->getProperty('tipo_mov') eq 'REPARADO')){
				$Std::Config::debugging_digikol->ShowOnDebug("Genero excel RMTs y RPD.... <br>");       
				my $file_name = $movimientoaux->generarXlsReceivedyRpd();		
				$pantalla = "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Cnt::Config::dirarchivosexcel  . $file_name .  "\">Click Aquí</a>.";
			}
			elsif( ($movimientoaux->getProperty('tipo_mov') eq 'DAM_PEDAUT') or ($movimientoaux->getProperty('tipo_mov') eq 'DAM_AUTORIZ')){
				$Std::Config::debugging_digikol->ShowOnDebug("Genero excel DAMAGES.... <br>");       
				my $file_name = $movimientoaux->generarXlsDamages();		
				$pantalla = "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Cnt::Config::dirarchivosexcel  . $file_name .  "\">Click Aquí</a>.";
			}
			elsif( ($movimientoaux->getProperty('tipo_mov') eq 'RTN_LEAS') or ($movimientoaux->getProperty('tipo_mov') eq 'MOV_LEAS')){
				$Std::Config::debugging_digikol->ShowOnDebug("Genero excel .... <br>");       
				my $file_name = $movimientoaux->generarXlsLeasings();		
				$pantalla = "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Cnt::Config::dirarchivosexcel  . $file_name .  "\">Click Aquí</a>.";
			}
			else 
				{$pantalla = "No hay una plantilla para este movimiento.... <br> <br> Para continuar seleccione un Movimiento haciendo <a href=\"" . 
							$Cnt::Config::cgilismovimientos . "\">Click Aquí</a>.";}	
		}
	else
		{$pantalla = "Para continuar seleccione un Movimiento haciendo <a href=\"" . $Cnt::Config::cgilismovimientos . "\">Click Aquí</a>.";}
		
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Generar Planillas');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}

sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;

	my $txt_errores="";
	
	if ($nextaction eq "proformar")
		{
		 $nextaction = 'proformar';
		 return $action, $txt_errores;
		}

   return $nextaction, $txt_errores;
}

1;