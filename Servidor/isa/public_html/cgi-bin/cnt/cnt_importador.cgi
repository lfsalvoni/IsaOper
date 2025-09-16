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
use Cnt::Config;
use Cnt::Container;
use Cnt::Movimiento;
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

my $id_programa="cnt_importador";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_movimiento_input	= $param->getparam("id");
my $action				= $param->getparam("action");

#-------------------------------------------------------------------------------------------------------------------------------
# Al  cambiar la forma del form, el objeto form no funciona correctamente y es necesario traer los campos del form como parametros.
#-------------------------------------------------------------------------------------------------------------------------------
my $fecha_ingreso_input	= $query->param("fecha");
my $id_viaje_input		= $query->param("id_viaje");	
my $chk_movdep_input	= $query->param("chk_movdep");	
my $id_depot_input		= $query->param("id_depot");			


my $forminput	= Std::Forms->new();

##-------------------------------------------------------------------------------------------------------------------------------
# Selecciono la acción según el archivo a importar, pues todos tienen distinto formato
##-------------------------------------------------------------------------------------------------------------------------------
if ($action eq 'importar') { 
  $action = $query->param('archivo_terminal') ;
  if (!$query->param('archivo_terminal')) 
     {$action = 'importar_error';}

} 


if (!tienePermisos($permisos, $action, $id_movimiento_input)) { 
	# No tiene Permisos...
	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	 
	 
	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Carga de Movimientos');
	$mensaje->setcuerpo("<br> Usted no tiene permisos para realizar esta acción. <br> ");
	$mensaje->mostrar();

}
	
					
# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------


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

	if (((	$action eq 'importar' or $action eq 'imp_vacios' or	$action eq 'imp_llenos' or $action eq 'imp_io' or 
			$action eq 'descarga' or $action eq 'carga_llenos' or
			$action eq 'cargar_arch' or $action eq 'savemov' ) 
			and $id_container eq "") # Nuevo contenedor
	    )
	{
		$tienePermiso = $permisos->tienepermiso('alta');
	} elsif ((($action eq 'edit' or $action eq 'update') and $id_container ne "") 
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
	my $movimientoaux;
	
	if ( $action eq "cargar_arch")
	{

		my $tempform = Std::Template->new();
			
			$tempform->setruta($Cnt::Config::formcargaarchivos);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			$camposform->{'txt_errores'} = "";
			#==== Campo archivo_terminal
			my $v_combo_archterm 		= armoComboArchTerminal('archivo_terminal');
			$camposform->{'archivo_terminal'}	= $v_combo_archterm->gethtml('Y');
			
			#==== Campo fecha_ingreso
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha'}	= $campoaux->gethtml();
			
			#==== Campo act_estado
			my $v_combo_viajes		= &armoComboViajes();
			$camposform->{'id_viaje'}      =  $v_combo_viajes->gethtml('Y', '', 'value', 'desc');
			
			#==== Campo Tipo Owner
			my $v_combo_depot 			= Std::ComboTabla->new($conexionbd->conexion(),'id_depot', 'cnt_depots', 'id_depot', 'descripcion', '','','');
			$camposform->{'id_depot'}	= $v_combo_depot->gethtml('Y');

			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Grabar movimiento de archivo');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			
			$camposform->{'action_form'}	= $Cnt::Config::cgiimportador . "?action=importar";

					
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
	} elsif ($action eq "imp_vacios")
		{
			my $cant_containers	= "";
			my $primer_registro	= 0;
			my $ind_disp		= 0;
			my $ind_dispOS		= 0;
			my $ind_reserv		= 0;
			my $ind_repair		= 0;
			my $arreglocontdispOK;
			my $arreglocontdispOS;
			my $arreglocontreserv;
			my $arreglocontrepair;
			my $result	= "";
			my $nro_mov = 0;
			my $archivo = "";

			# Guardo el archivo en el directorio histórico public_html/archivos_containers/mov_automaticos
			if (!$filename) {
			
				$txt_errores ="<br>El movimiento no pudo grabarse por los siguientes errores : <br>" ;
				$txt_errores .=" No pudo generarse el archivo ...<br>";
				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
				return 1;
			} else{	
				$archivo = $Cnt::Config::dirarchivoscontenedores  . $datetime . "_vacios.txt";
				open (OUTFILE, "> " . $archivo);
				binmode(OUTFILE);	
				while (my $bytesread = read($filename, my $buffer, 1024))
					{print OUTFILE $buffer;}
				close (OUTFILE);
			}
			
		   ### Abro archivo de contenedores vacios.
			open(F_VACIOS, $archivo )|| die "lo siento, no puedo encontrar " . $archivo . "\n";   
			while(<F_VACIOS>)               
			{                             

				my @registro = split(",", $_);  # la variable especial $_ contiene la línea actual
									
				my $mov = $registro[4];
				$mov	=~ s/"//ig;
				my $movi = substr($mov, 0, 11);
				
				if ( $movi eq 'DISPONIBLES')
				{
					my $estado 		= $registro[24];
					$estado 		=~ s/"//ig;
					
					my $desc_estado = $registro[25];
					$desc_estado 	=~ s/"//ig;
					
					if ( $estado eq 'OK' ) 
					{
						##$Std::Config::debugging_digikol->ShowOnDebug('Estado ' . $desc_estado . ' <br>');
						if ( $desc_estado  eq 'REPAIRED' ){
							
							$arreglocontrepair->[$ind_repair]{'mov'} 			= $registro[4];
							$arreglocontrepair->[$ind_repair]{'mov'} 			=~ s/"//ig;
							$arreglocontrepair->[$ind_repair]{'id_container'} 	= $registro[17];
							$arreglocontrepair->[$ind_repair]{'id_container'} 	=~ s/"//ig;
							$arreglocontrepair->[$ind_repair]{'tipo'} 			= $registro[23];
							$arreglocontrepair->[$ind_repair]{'tipo'} 			=~ s/"//ig;
							$arreglocontrepair->[$ind_repair]{'estado'} 		= $registro[24];
							$arreglocontrepair->[$ind_repair]{'estado'} 		=~ s/"//ig;
							$arreglocontrepair->[$ind_repair]{'desc_estado'} 	= $registro[25];
							$arreglocontrepair->[$ind_repair]{'desc_estado'} 	=~ s/"//ig;
							$arreglocontrepair->[$ind_repair]{'fecha_ingreso'} 	= $registro[26];
							$arreglocontrepair->[$ind_repair]{'fecha_ingreso'} 	=~ s/"//ig;
							$arreglocontrepair->[$ind_repair]{'carga'} 			= $registro[28];
							$arreglocontrepair->[$ind_repair]{'carga'} 			=~ s/"//ig;
							$arreglocontrepair->[$ind_repair]{'id_depot'} 		= 'ZAE01';
							$ind_repair++;
						}else{
							$arreglocontdispOK->[$ind_disp]{'mov'} 				= $registro[4];
							$arreglocontdispOK->[$ind_disp]{'mov'} 				=~ s/"//ig;
							$arreglocontdispOK->[$ind_disp]{'id_container'} 	= $registro[17];
							$arreglocontdispOK->[$ind_disp]{'id_container'} 	=~ s/"//ig;
							$arreglocontdispOK->[$ind_disp]{'tipo'} 			= $registro[23];
							$arreglocontdispOK->[$ind_disp]{'tipo'} 			=~ s/"//ig;
							$arreglocontdispOK->[$ind_disp]{'estado'} 			= $registro[24];
							$arreglocontdispOK->[$ind_disp]{'estado'} 			=~ s/"//ig;
							$arreglocontdispOK->[$ind_disp]{'desc_estado'} 		= $registro[25];
							$arreglocontdispOK->[$ind_disp]{'desc_estado'} 		=~ s/"//ig;
							$arreglocontdispOK->[$ind_disp]{'fecha_ingreso'} 	= $registro[26];
							$arreglocontdispOK->[$ind_disp]{'fecha_ingreso'} 	=~ s/"//ig;
							$arreglocontdispOK->[$ind_disp]{'carga'} 			= $registro[28];
							$arreglocontdispOK->[$ind_disp]{'carga'} 			=~ s/"//ig;
							$arreglocontdispOK->[$ind_disp]{'id_depot'} 		= 'ZAE01';
							$ind_disp++;
						}	
					}else{	
						$arreglocontdispOS->[$ind_dispOS]{'mov'} 			= $registro[4];
						$arreglocontdispOS->[$ind_dispOS]{'mov'} 			=~ s/"//ig;
						$arreglocontdispOS->[$ind_dispOS]{'id_container'} 	= $registro[17];
						$arreglocontdispOS->[$ind_dispOS]{'id_container'} 	=~ s/"//ig;
						$arreglocontdispOS->[$ind_dispOS]{'tipo'} 			= $registro[23];
						$arreglocontdispOS->[$ind_dispOS]{'tipo'} 			=~ s/"//ig;
						$arreglocontdispOS->[$ind_dispOS]{'estado'} 		= $registro[24];
						$arreglocontdispOS->[$ind_dispOS]{'estado'} 		=~ s/"//ig;
						$arreglocontdispOS->[$ind_dispOS]{'desc_estado'} 	= $registro[25];
						$arreglocontdispOS->[$ind_dispOS]{'desc_estado'} 	=~ s/"//ig;
						$arreglocontdispOS->[$ind_dispOS]{'fecha_ingreso'} 	= $registro[26];
						$arreglocontdispOS->[$ind_dispOS]{'fecha_ingreso'} 	=~ s/"//ig;
						$arreglocontdispOS->[$ind_dispOS]{'carga'} 			= $registro[28];
						$arreglocontdispOS->[$ind_dispOS]{'carga'} 			=~ s/"//ig;
						$ind_dispOS++;
					}	
				}elsif ( $mov eq 'RESERVADOS')
				{
					$arreglocontreserv->[$ind_reserv]{'mov'} 			= $registro[4];
					$arreglocontreserv->[$ind_reserv]{'mov'} 			=~ s/"//ig;
					$arreglocontreserv->[$ind_reserv]{'id_container'} 	= $registro[17];
					$arreglocontreserv->[$ind_reserv]{'id_container'} 	=~ s/"//ig;
					$arreglocontreserv->[$ind_reserv]{'tipo'} 			= $registro[23];
					$arreglocontreserv->[$ind_reserv]{'tipo'} 			=~ s/"//ig;
					$arreglocontreserv->[$ind_reserv]{'estado'} 		= $registro[24];
					$arreglocontreserv->[$ind_reserv]{'estado'} 		=~ s/"//ig;
					$arreglocontreserv->[$ind_reserv]{'desc_estado'} 	= $registro[25];
					$arreglocontreserv->[$ind_reserv]{'desc_estado'} 	=~ s/"//ig;
					$arreglocontreserv->[$ind_reserv]{'fecha_ingreso'} 	= $registro[26];
					$arreglocontreserv->[$ind_reserv]{'fecha_ingreso'} 	=~ s/"//ig;
					$arreglocontreserv->[$ind_reserv]{'carga'} 			= $registro[28];
					$arreglocontreserv->[$ind_reserv]{'carga'} 			=~ s/"//ig;
					$arreglocontreserv->[$ind_reserv]{'booking'} 		= $registro[31];
					$arreglocontreserv->[$ind_reserv]{'booking'} 		=~ s/"//ig;
					$ind_reserv++;
				}
											
			} # Recorro el archivo y grabé el arreglo con los datos útiles    
			close(F_VACIOS);

			$Std::Config::debugging_digikol->ShowOnDebug('Ind_disp ' . $ind_disp . ' <br>');
			my $mensajes = "";
			my $insert_result = "";
			### GRABO MOVIMIENTOS "DISPONIBLES OK
			if ( $ind_disp > 0 ){
				$movimientoaux = Cnt::Movimiento->new($conexionbd->conexion());
				$movimientoaux->setProperty('usuario_carga', 	$usuario->getcampo('id_usuario'));
				$movimientoaux->setProperty('archivo', 			$archivo);
				$movimientoaux->setProperty('origen', 			'T');
				($nro_mov,$insert_result,$mensajes) = $movimientoaux->insert($arreglocontdispOK, $ind_disp,'STK_MTY_VACIOS');
				$txt_errores .=  "<br>" . $mensajes;
				$result .= $insert_result;
			}	
				
			### GRABO MOVIMIENTOS "DISPONIBLES OS ( DAÑADOS)
			if ( $ind_dispOS > 0){
				my $movimientoaux1 = Cnt::Movimiento->new($conexionbd->conexion());
				$movimientoaux1->setProperty('usuario_carga', 	$usuario->getcampo('id_usuario'));
				$movimientoaux1->setProperty('archivo', 			$archivo);
				$movimientoaux1->setProperty('origen', 			'T');
				($nro_mov,$insert_result,$mensajes) = $movimientoaux1->insert($arreglocontdispOS,  $ind_dispOS, 'STK_MTY_OS');
				$txt_errores .=  "<br>" . $mensajes;
				$result .= $insert_result ;
			} 
			### GRABO MOVIMIENTOS  RESERVADOS
			if ( $ind_reserv > 0 ){
				my $movimientoaux2 = Cnt::Movimiento->new($conexionbd->conexion());
				$movimientoaux2->setProperty('usuario_carga', 	$usuario->getcampo('id_usuario'));
				$movimientoaux2->setProperty('archivo', 			$archivo);
				$movimientoaux2->setProperty('origen', 			'T');
				($nro_mov,$insert_result, $mensajes) = $movimientoaux2->insert($arreglocontreserv, $ind_reserv, 'STK_RESERV');
				$txt_errores .=  "<br>" . $mensajes;
				$result .= $insert_result ;
			} 
			
			### GRABO MOVIMIENTOS  CONTENEDORES REPARADOS
			if ( $ind_repair > 0 ){
				my $movimientoaux3 = Cnt::Movimiento->new($conexionbd->conexion());
				$movimientoaux3->setProperty('usuario_carga', 	$usuario->getcampo('id_usuario'));
				$movimientoaux3->setProperty('archivo', 			$archivo);
				$movimientoaux3->setProperty('origen', 			'T');
				($nro_mov,$insert_result,$mensajes) = $movimientoaux3->insert($arreglocontrepair, $ind_repair,'REPARADO');
				$txt_errores .=  "<br>" . $mensajes;
				$result .= $insert_result ;
			} 
			
			if (!$ind_disp and !$ind_dispOS and !$ind_reserv  and !$ind_repair ) {			
				$txt_errores .=  "<br>" . "El Archivo no contiene registros para el tipo de accion seleccionado";
				$result .= "No hay registros disponibles para insertar" ;
			
			}
			
			
#			 if ( $result ) { 
#					my $mensaje_error = "";
#					if ( $txt_errores ){
#						$mensaje_error .="<br>El movimiento no pudo grabarse por los siguientes errores : <br>" . $txt_errores;
#					}	 
#					$pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $mensaje_error . "<br>";
#			 }else{	
#				 $pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Movimiento creado ! <br><br>" ;
#				 $pantalla .= "<br><br>Para ir a la pantalla de consulta del movimiento <a href=\"" . $Cnt::Config::cgilismovimientos . 	"\">Click Aquí</a>";
#			 }
			if (!$result) {
			 $pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Todos los Tipos de Movimiento Fueron Creados ! <br><br>" ;
			}
			$pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br><br>" ;
			$pantalla .= "<br><br>Para ir a la pantalla de consulta del movimiento <a href=\"" . $Cnt::Config::cgilismovimientos . 	"\">Click Aquí</a>";

			 
		} elsif ($action eq "imp_io")
		{
			my $cant_containers	= "";
			my $primer_registro	= 0;
			my $ind_disp		= 0;
			my $ind_inos		= 0;
			my $ind_out			= 0;
			my $ind_outos		= 0;
			my $ind_outoff		= 0;
			my $arreglocontIN_OK;
			my $arreglocontIN_OS;
			my $arreglocontOUT_OK;
			my $arreglocontOUT_OS;
			my $arreglocontOUT_OFF;
			my $result	= "";
			my $nro_mov = 0;
			my $archivo = "";
			my $insert_result = "";

			# Guardo el archivo en el directorio histórico public_html/archivos_containers/mov_automaticos
			if (!$filename) {
			
				$txt_errores ="<br>El movimiento no pudo grabarse por los siguientes errores : <br>" ;
				$txt_errores .=" No pudo generarse el archivo ...<br>";
				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
				return 1;
			} else{	
				$archivo = $Cnt::Config::dirarchivoscontenedores  . $datetime . "_io.txt";
				open (OUTFILE, "> " . $archivo);
				binmode(OUTFILE);	
				while (my $bytesread = read($filename, my $buffer, 1024))
					{print OUTFILE $buffer;}
				close (OUTFILE);
			}
			
		   ### Abro archivo de contenedores vacios.
			open(F_IOs, $archivo )|| die "lo siento, no puedo encontrar " . $archivo . "\n";   
			while(<F_IOs>)               
			{                             

				my @registro = split(",", $_);  # la variable especial $_ contiene la línea actual
									
				my $mov 		= $registro[21];
				$mov			=~ s/"//ig;
				my $estado 		= $registro[23];
				$estado 		=~ s/"//ig;
				my $booking		= $registro[22];
				$booking 		=~ s/"//ig;
				
								
				if ( $mov eq 'IN') ## Movimientos de ingreso de contenedores
				{
					if ( $estado eq 'OK' ) 
					{
						$arreglocontIN_OK->[$ind_disp]{'mov'} 				= $registro[21];
						$arreglocontIN_OK->[$ind_disp]{'mov'} 				=~ s/"//ig;
						$arreglocontIN_OK->[$ind_disp]{'id_container'} 		= $registro[17];
						$arreglocontIN_OK->[$ind_disp]{'id_container'} 		=~ s/"//ig;
						$arreglocontIN_OK->[$ind_disp]{'tipo'} 				= $registro[25];
						$arreglocontIN_OK->[$ind_disp]{'tipo'} 				=~ s/"//ig;
						$arreglocontIN_OK->[$ind_disp]{'booking'} 			= $registro[22];
						$arreglocontIN_OK->[$ind_disp]{'booking'} 			=~ s/"//ig;
						$arreglocontIN_OK->[$ind_disp]{'estado'} 			= $registro[23];
						$arreglocontIN_OK->[$ind_disp]{'estado'} 			=~ s/"//ig;
						$arreglocontIN_OK->[$ind_disp]{'fecha_ingreso'} 	= substr($registro[24], 0, 10);
						$arreglocontIN_OK->[$ind_disp]{'fecha_ingreso'} 	=~ s/"//ig;
						$Std::Config::debugging_digikol->ShowOnDebug('Fecha Ingreso: ' . $arreglocontIN_OK->[$ind_disp]{'fecha_ingreso'} . ' <br>');
						$arreglocontIN_OK->[$ind_disp]{'seal1'} 			= $registro[26];
						$arreglocontIN_OK->[$ind_disp]{'seal1'} 			=~ s/"//ig;
						$arreglocontIN_OK->[$ind_disp]{'seal2'} 			= $registro[27];
						$arreglocontIN_OK->[$ind_disp]{'seal2'} 			=~ s/"//ig;
						$arreglocontIN_OK->[$ind_disp]{'peso_bruto'} 		= $registro[28] . '.' . $registro[29];
						$arreglocontIN_OK->[$ind_disp]{'peso_bruto'} 		=~ s/"//ig;
						
						$ind_disp++;
					}else{	
						$arreglocontIN_OS->[$ind_inos]{'mov'} 				= $registro[21];
						$arreglocontIN_OS->[$ind_inos]{'mov'} 				=~ s/"//ig;
						$arreglocontIN_OS->[$ind_inos]{'id_container'} 		= $registro[17];
						$arreglocontIN_OS->[$ind_inos]{'id_container'} 		=~ s/"//ig;
						$arreglocontIN_OS->[$ind_inos]{'tipo'} 				= $registro[25];
						$arreglocontIN_OS->[$ind_inos]{'tipo'} 				=~ s/"//ig;
						$arreglocontIN_OS->[$ind_inos]{'booking'} 			= $registro[22];
						$arreglocontIN_OS->[$ind_inos]{'booking'} 			=~ s/"//ig;
						$arreglocontIN_OS->[$ind_inos]{'estado'} 			= $registro[23];
						$arreglocontIN_OS->[$ind_inos]{'estado'} 			=~ s/"//ig;
						$arreglocontIN_OS->[$ind_inos]{'fecha_ingreso'} 	= substr($registro[24], 0, 10);
						$arreglocontIN_OS->[$ind_inos]{'fecha_ingreso'} 	=~ s/"//ig;
						$Std::Config::debugging_digikol->ShowOnDebug('Fecha Ingreso: ' . $arreglocontIN_OS->[$ind_inos]{'fecha_ingreso'} . ' <br>');
						$arreglocontIN_OS->[$ind_inos]{'seal1'} 			= $registro[26];
						$arreglocontIN_OS->[$ind_inos]{'seal1'} 			=~ s/"//ig;
						$arreglocontIN_OS->[$ind_inos]{'seal2'} 			= $registro[27];
						$arreglocontIN_OS->[$ind_inos]{'seal2'} 			=~ s/"//ig;
						$arreglocontIN_OS->[$ind_inos]{'peso_bruto'} 		= $registro[28] . '.' . $registro[29];
						$arreglocontIN_OS->[$ind_inos]{'peso_bruto'} 		=~ s/"//ig;
						$ind_inos++;
					}	
				}elsif ( $mov eq 'OUT') # movimientos de salida de contenedores.
				{
					$Std::Config::debugging_digikol->ShowOnDebug('booking: ' . $booking . ' <br>');
					$Std::Config::debugging_digikol->ShowOnDebug('substr booking: ' . substr($booking, 0, 6) . ' <br>');
					if ( substr($booking, 0, 7) eq "OFFHIRE")
					{
						# Genero movimiento de offhire al leasing.
						$arreglocontOUT_OFF->[$ind_outoff]{'mov'} 				= $registro[21];
						$arreglocontOUT_OFF->[$ind_outoff]{'mov'} 				=~ s/"//ig;
						$arreglocontOUT_OFF->[$ind_outoff]{'id_container'} 		= $registro[17];
						$arreglocontOUT_OFF->[$ind_outoff]{'id_container'} 		=~ s/"//ig;
						$arreglocontOUT_OFF->[$ind_outoff]{'tipo'} 				= $registro[25];
						$arreglocontOUT_OFF->[$ind_outoff]{'tipo'} 				=~ s/"//ig;
						$arreglocontOUT_OFF->[$ind_outoff]{'booking'} 			= "";
						$arreglocontOUT_OFF->[$ind_outoff]{'estado'} 			= $registro[23];
						$arreglocontOUT_OFF->[$ind_outoff]{'estado'} 			=~ s/"//ig;
						$arreglocontOUT_OFF->[$ind_outoff]{'fecha_ingreso'} 	= substr($registro[24], 0, 10);
						$arreglocontOUT_OFF->[$ind_outoff]{'fecha_ingreso'} 	=~ s/"//ig;
						$arreglocontOUT_OFF->[$ind_outoff]{'fecha_mov'} 		= $registro[24];
						$arreglocontOUT_OFF->[$ind_outoff]{'fecha_mov'} 		=~ s/"//ig;
						$arreglocontOUT_OFF->[$ind_outoff]{'seal1'} 			= $registro[26];
						$arreglocontOUT_OFF->[$ind_outoff]{'seal1'} 			=~ s/"//ig;
						$arreglocontOUT_OFF->[$ind_outoff]{'seal2'} 			= $registro[27];
						$arreglocontOUT_OFF->[$ind_outoff]{'seal2'} 			=~ s/"//ig;
						$arreglocontOUT_OFF->[$ind_outoff]{'peso_bruto'} 		= $registro[28] . '.' . $registro[29];
						$arreglocontOUT_OFF->[$ind_outoff]{'peso_bruto'} 		=~ s/"//ig;
						$arreglocontOUT_OFF->[$ind_outoff]{'id_depot'} 			= $id_depot_input;
						$ind_outoff++;
					}	
					else 
					{ # Otros movimientos de salida.
						if ( $estado eq 'OK' ) 
						{
							# Movimiento de salida con estado ok
							$arreglocontOUT_OK->[$ind_out]{'mov'} 				= $registro[21];
							$arreglocontOUT_OK->[$ind_out]{'mov'} 				=~ s/"//ig;
							$arreglocontOUT_OK->[$ind_out]{'id_container'} 		= $registro[17];
							$arreglocontOUT_OK->[$ind_out]{'id_container'} 		=~ s/"//ig;
							$arreglocontOUT_OK->[$ind_out]{'tipo'} 				= $registro[25];
							$arreglocontOUT_OK->[$ind_out]{'tipo'} 				=~ s/"//ig;
							$arreglocontOUT_OK->[$ind_out]{'booking'} 			= $registro[22];
							$arreglocontOUT_OK->[$ind_out]{'booking'} 			=~ s/"//ig;
							$arreglocontOUT_OK->[$ind_out]{'estado'} 			= $registro[23];
							$arreglocontOUT_OK->[$ind_out]{'estado'} 			=~ s/"//ig;
							$arreglocontOUT_OK->[$ind_out]{'fecha_ingreso'} 	= substr($registro[24], 0, 10);
							$arreglocontOUT_OK->[$ind_out]{'fecha_ingreso'} 	=~ s/"//ig;
							$Std::Config::debugging_digikol->ShowOnDebug('Fecha Ingreso: ' . $arreglocontOUT_OK->[$ind_out]{'fecha_ingreso'} . ' <br>');
							$arreglocontOUT_OK->[$ind_out]{'peso_bruto'} 		= $registro[28] . '.' . $registro[29];
							$arreglocontOUT_OK->[$ind_out]{'peso_bruto'} 		=~ s/"//ig;
							$arreglocontOUT_OK->[$ind_out]{'id_depot'} 			='ZAE01';
							
							$ind_out++;
						}else{	
							# Movimiento de salida con estado defectuoso
							$arreglocontOUT_OS->[$ind_outos]{'mov'} 				= $registro[21];
							$arreglocontOUT_OS->[$ind_outos]{'mov'} 				=~ s/"//ig;
							$arreglocontOUT_OS->[$ind_outos]{'id_container'} 		= $registro[17];
							$arreglocontOUT_OS->[$ind_outos]{'id_container'} 		=~ s/"//ig;
							$arreglocontOUT_OS->[$ind_outos]{'tipo'} 				= $registro[25];
							$arreglocontOUT_OS->[$ind_outos]{'tipo'} 				=~ s/"//ig;
							$arreglocontOUT_OS->[$ind_outos]{'estado'} 			= $registro[23];
							$arreglocontOUT_OS->[$ind_outos]{'estado'} 			=~ s/"//ig;
							$arreglocontOUT_OS->[$ind_outos]{'booking'} 			= $registro[22];
							$arreglocontOUT_OS->[$ind_outos]{'booking'} 			=~ s/"//ig;
							$arreglocontOUT_OS->[$ind_outos]{'fecha_ingreso'} 	= substr($registro[24], 0, 10);
							$arreglocontOUT_OS->[$ind_outos]{'fecha_ingreso'} 	=~ s/"//ig;
							$Std::Config::debugging_digikol->ShowOnDebug('Fecha Ingreso: ' . $arreglocontOUT_OS->[$ind_outos]{'fecha_ingreso'} . ' <br>');
							$arreglocontOUT_OS->[$ind_outos]{'peso_bruto'} 		= $registro[28] . '.' . $registro[29];
							$arreglocontOUT_OS->[$ind_outos]{'peso_bruto'} 		=~ s/"//ig;
							$ind_outos++;
						}
					} # Fin if otros movimientos de salida.		
				}
											
			} # Recorro el archivo y grabé el arreglo con los datos útiles    
			close(F_IOs);

			my $mensajes = "";
			### GRABO MOVIMIENTOS  " IN  OK"
			if ( $ind_disp > 0 ){
				$movimientoaux = Cnt::Movimiento->new($conexionbd->conexion());
				$movimientoaux->setProperty('usuario_carga', 	$usuario->getcampo('id_usuario'));
				$movimientoaux->setProperty('archivo', 			$archivo);
				$movimientoaux->setProperty('origen', 			'T');
				($nro_mov,$insert_result ,$mensajes) = $movimientoaux->insert($arreglocontIN_OK, $ind_disp,'IN_OK');
				$txt_errores .=  "<br>" . $mensajes;
				$result .= $insert_result ;				
			}	
			
			### GRABO MOVIMIENTOS  "IN OS
			if ( $ind_inos > 0 ) {
				my $movimientoaux1 = Cnt::Movimiento->new($conexionbd->conexion());
				$movimientoaux1->setProperty('usuario_carga', 	$usuario->getcampo('id_usuario'));
				$movimientoaux1->setProperty('archivo', 			$archivo);
				$movimientoaux1->setProperty('origen', 			'T');
				($nro_mov,$insert_result ,$mensajes) = $movimientoaux1->insert($arreglocontIN_OS,  $ind_inos, 'IN_OS');
				$txt_errores .=  "<br>" . $mensajes;
				$result .= $insert_result ;				
			} 
			### GRABO MOVIMIENTOS  "OUT OK"
			if ( $ind_out > 0 ) {
				 my $movimientoaux2 = Cnt::Movimiento->new($conexionbd->conexion());
				$movimientoaux2->setProperty('usuario_carga', 	$usuario->getcampo('id_usuario'));
				$movimientoaux2->setProperty('archivo', 			$archivo);
				$movimientoaux2->setProperty('origen', 			'T');
				($nro_mov,$insert_result ,$mensajes) = $movimientoaux2->insert($arreglocontOUT_OK, $ind_out, 'OUT_MTY_OK');
				$txt_errores .=  "<br>" . $mensajes;
				$result .= $insert_result ;
			}	
			
			### GRABO MOVIMIENTOS  "OUT OS
			if ( $ind_outos > 0 ){
				my $movimientoaux3 = Cnt::Movimiento->new($conexionbd->conexion());
				$movimientoaux3->setProperty('usuario_carga', 	$usuario->getcampo('id_usuario'));
				$movimientoaux3->setProperty('archivo', 			$archivo);
				$movimientoaux3->setProperty('origen', 			'T');
				($nro_mov,$insert_result ,$mensajes) = $movimientoaux3->insert($arreglocontOUT_OS, $ind_outos, 'OUT_MTY_OS');
				$txt_errores .=  "<br>" . $mensajes;
				$result .= $insert_result ;
			}
			
			### GRABO MOVIMIENTOS  "OUT OFFHIRE"
			if ( $ind_outoff > 0 ){
				my $movimientoaux4 = Cnt::Movimiento->new($conexionbd->conexion());
				$movimientoaux4->setProperty('usuario_carga', 	$usuario->getcampo('id_usuario'));
				$movimientoaux4->setProperty('archivo', 			$archivo);
				$movimientoaux4->setProperty('origen', 			'T');
				$Std::Config::debugging_digikol->ShowOnDebug('Fecha Mov: ' . $arreglocontOUT_OFF->[0]{'fecha_mov'} . ' <br>');
				($nro_mov,$insert_result ,$mensajes) = $movimientoaux4->insert($arreglocontOUT_OFF, $ind_outoff, 'RTN_LEAS', $arreglocontOUT_OFF->[0]{'fecha_mov'});
				$txt_errores .=  "<br>" . $mensajes;
				$result .= $insert_result ;
			}
			
			if (!$ind_disp and !$ind_inos and !$ind_out and !$ind_outos and !$ind_outoff) {			
				$txt_errores .=  "<br>" . "El Archivo no contiene registros para el tipo de accion seleccionado";
				$result .= "No hay registros disponibles para insertar" ;
			
			}
#			if ( $result ) { 
#				$txt_errores .="<br>El movimiento no pudo grabarse por los siguientes errores : <br>" ;
#				$pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
#			}else{	
#				$pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Movimiento creado ! <br><br>" ;
#				$pantalla .= "<br><br>Para ir a la pantalla de consulta del movimiento <a href=\"" . $Cnt::Config::cgilismovimientos . 	"\">Click Aquí</a>";
#			}

			if (!$result) {
			 $pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Todos los Tipos de Movimiento Fueron Creados ! <br><br>" ;
			}
			$pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br><br>" ;
			$pantalla .= "<br><br>Para ir a la pantalla de consulta del movimiento <a href=\"" . $Cnt::Config::cgilismovimientos . 	"\">Click Aquí</a>";
			
		}elsif ($action eq "carga_llenos")
		{
			my $cant_containers	= "";
			my $primer_registro	= 0;
			my $ind_disp		= 0;
			my $arreglocontLOAD;
			my $result	= "";
			my $nro_mov = 0;
			my $archivo = "";

			# Guardo el archivo en el directorio histórico public_html/archivos_containers/mov_automaticos
			if (!$filename) {
			
				$txt_errores ="<br>El movimiento no pudo grabarse por los siguientes errores : <br>" ;
				$txt_errores .=" No pudo generarse el archivo ...<br>";
				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
				return 1;
			} else{	
				$archivo = $Cnt::Config::dirarchivoscontenedores  . $datetime . "_cargallenos.txt";
				open (OUTFILE, "> " . $archivo);
				binmode(OUTFILE);	
				while (my $bytesread = read($filename, my $buffer, 1024))
					{print OUTFILE $buffer;}
				close (OUTFILE);
			}
			
		   ### Abro archivo de contenedores vacios.
			open(F_CARLLENOS, $archivo )|| die "lo siento, no puedo encontrar " . $archivo . "\n";  
			# Para pasar el primer registro lo salto con una varialble
			my $reg_tit = 1;
			while(<F_CARLLENOS>)               
			{             
				
				my @registro = split("	", $_);  # la variable especial $_ contiene la línea actual
				if ( $reg_tit ne 1)
				{
					$Std::Config::debugging_digikol->ShowOnDebug('Reg0 Contenedor ' . $registro[0] . ' <br>');
					$Std::Config::debugging_digikol->ShowOnDebug('Reg4 Type ISO' . $registro[4] . ' <br>');
					$Std::Config::debugging_digikol->ShowOnDebug('Reg10 SEAL' . $registro[10] . ' <br>');
					$Std::Config::debugging_digikol->ShowOnDebug('Reg14 shiiper remark' . $registro[14] . ' <br>');
					$Std::Config::debugging_digikol->ShowOnDebug('Reg16 booking' . $registro[16] . ' <br>');
					$Std::Config::debugging_digikol->ShowOnDebug('Reg19 line' . $registro[19] . ' <br>');
					if ( $registro[0] ne ""){
						$arreglocontLOAD->[$ind_disp]{'id_container'} 		= $registro[0];
						$arreglocontLOAD->[$ind_disp]{'tipo'} 				= $registro[4];
						$arreglocontLOAD->[$ind_disp]{'fecha_ingreso'} 		= $fecha_ingreso_input; 
						$arreglocontLOAD->[$ind_disp]{'seal1'} 				= $registro[10];
						$arreglocontLOAD->[$ind_disp]{'booking'} 			= $registro[16];
						$arreglocontLOAD->[$ind_disp]{'id_linea'} 			= $registro[19];
						$arreglocontLOAD->[$ind_disp]{'remark'} 			= $registro[14];
						$ind_disp++;
					}
				}else{
					$reg_tit = 0;
				}	
			} # Recorro el archivo y grabé el arreglo con los datos útiles    
			close(F_CARLLENOS);

			$Std::Config::debugging_digikol->ShowOnDebug('Ind_disp ' . $ind_disp . ' <br>');
			my $mensajes = "";
			my $insert_result = "";
			### GRABO MOVIMIENTOS  "LOAD FULL"
			if ( $ind_disp > 0 ){
				$movimientoaux = Cnt::Movimiento->new($conexionbd->conexion());
				$movimientoaux->setProperty('usuario_carga', 	$usuario->getcampo('id_usuario'));
				$movimientoaux->setProperty('archivo', 			$archivo);
				$movimientoaux->setProperty('origen', 			'T');
				$movimientoaux->setProperty('id_viaje', 		$id_viaje_input);
				$movimientoaux->setProperty('pol', 			'ZAE00');
				$movimientoaux->setProperty('pod', 			'LAD00');
				$movimientoaux->setProperty('fnd', 			'LAD00');
				($nro_mov,$insert_result,$mensajes) = $movimientoaux->insert($arreglocontLOAD, $ind_disp,'LOAD_FULL');
				$txt_errores .=  "<br>" . $mensajes;
				$result .= $insert_result ;
			}	

			if (!$ind_disp ) {			
				$txt_errores .=  "<br>" . "El Archivo no contiene registros para el tipo de accion seleccionado";
				$result .= "No hay registros disponibles para insertar" ;
			
			}
			
#			if ( $result ) { 
#				$txt_errores .="<br>El movimiento no pudo grabarse por los siguientes errores : <br>" ;
#				$pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
#			}else{	
#				$pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Movimiento creado ! <br><br>" ;
#				$pantalla .= "<br><br>Para ir a la pantalla de consulta del movimiento <a href=\"" . $Cnt::Config::cgilismovimientos . 	"\">Click Aquí</a>";
#			}
			if (!$result) {
			 $pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Todos los Tipos de Movimiento Fueron Creados ! <br><br>" ;
			}
			$pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br><br>" ;
			$pantalla .= "<br><br>Para ir a la pantalla de consulta del movimiento <a href=\"" . $Cnt::Config::cgilismovimientos . 	"\">Click Aquí</a>";
							
		}elsif ($action eq "descarga")
		{
			my $cant_containers	= "";
			my $primer_registro	= 0;
			my $ind_disp		= 0;
			my $arreglocont;
			my $result	= "";
			my $nro_mov = 0;
			my $archivo = "";

			# Guardo el archivo en el directorio histórico public_html/archivos_containers/mov_automaticos
			if (!$filename) {
			
				$txt_errores ="<br>El movimiento no pudo grabarse por los siguientes errores : <br>" ;
				$txt_errores .=" No pudo generarse el archivo ...<br>";
				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
				return 1;
			} else{	
				$archivo = $Cnt::Config::dirarchivoscontenedores  . $datetime . "_descarga.txt";
				open (OUTFILE, "> " . $archivo);
				binmode(OUTFILE);	
				while (my $bytesread = read($filename, my $buffer, 1024))
					{print OUTFILE $buffer;}
				close (OUTFILE);
			}
			
		   ### Abro archivo de contenedores vacios.
			open(F_DESCs, $archivo )|| die "lo siento, no puedo encontrar " . $archivo . "\n";   
			while(<F_DESCs>)               
			{                             

				my @registro = split(",", $_);  # la variable especial $_ contiene la línea actual
									
				$arreglocont->[$ind_disp]{'id_container'} 		= $registro[0];
				$arreglocont->[$ind_disp]{'id_container'} 		=~ s/"//ig;
				$arreglocont->[$ind_disp]{'tipo'} 				= $registro[1];
				$arreglocont->[$ind_disp]{'tipo'} 				=~ s/"//ig;
				$arreglocont->[$ind_disp]{'condition'} 		= $registro[5]; 
				$arreglocont->[$ind_disp]{'condition'} 		=~ s/"//ig;
				$arreglocont->[$ind_disp]{'fecha_ingreso'} 		= $fecha_ingreso_input; 
				$ind_disp++;
										
			} # Recorro el archivo y grabé el arreglo con los datos útiles    
			close(F_DESCs);

			$Std::Config::debugging_digikol->ShowOnDebug('Indice Discharge ' . $ind_disp . ' <br>');
			my $mensajes = "";
			my $insert_result  = "";
			### GRABO MOVIMIENTOS  " DESCARGA"
			if ( $ind_disp > 0 ){
				$movimientoaux = Cnt::Movimiento->new($conexionbd->conexion());
				$movimientoaux->setProperty('usuario_carga', 	$usuario->getcampo('id_usuario'));
				$movimientoaux->setProperty('archivo', 			$archivo);
				$movimientoaux->setProperty('origen', 			'T');
				$movimientoaux->setProperty('id_viaje', 		$id_viaje_input);
				$movimientoaux->setProperty('pol', 			'LAD00');
				$movimientoaux->setProperty('pod', 			'ZAE00');
				$movimientoaux->setProperty('fnd', 			'ZAE00');
				($nro_mov,$insert_result,$mensajes) = $movimientoaux->insert($arreglocont, $ind_disp,'DESCARGA_VACIO');
				$txt_errores .=  "<br>" . $mensajes;
				$result .= $insert_result ;
			}	
			$Std::Config::debugging_digikol->ShowOnDebug('Checkbox valor:' . $chk_movdep_input . ' <br>');
			### GRABO MOVIMIENTOS  " Movimiento de deposito" solo si marco el checkbox  para el movimiento de stock
			if ( $chk_movdep_input eq 'Y'){
				if ( $ind_disp > 0 ){
					my $movimientoaux1	= Cnt::Movimiento->new($conexionbd->conexion());
					$movimientoaux1->setProperty('usuario_carga', 	$usuario->getcampo('id_usuario'));
					$movimientoaux1->setProperty('archivo', 			$archivo);
					$movimientoaux1->setProperty('origen', 			'T');
					$movimientoaux1->setProperty('id_viaje', 		$id_viaje_input);
					$movimientoaux1->setProperty('pol', 			'ZAE00');
					$movimientoaux1->setProperty('pod', 			$id_depot_input);
					$movimientoaux1->setProperty('fnd', 			$id_depot_input);
					($nro_mov,$insert_result,$mensajes) = $movimientoaux1->insert($arreglocont, $ind_disp,'MOV_DEPOTS');
					$txt_errores .=  "<br>" . $mensajes;
					$result .= $insert_result ;
				}	
			}

			if (!$ind_disp  ) {			
				$txt_errores .=  "<br>" . "El Archivo no contiene registros para el tipo de accion seleccionado";
				$result .= "No hay registros disponibles para insertar" ;
			
			}
#			if ( $result ) { 
#				$txt_errores .="<br>El movimiento no pudo grabarse por los siguientes errores : <br>" ;
#				$pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
#			}else{	
#				$pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Movimiento creado ! <br><br>" ;
#				$pantalla .= "<br><br>Para ir a la pantalla de consulta del movimiento <a href=\"" . $Cnt::Config::cgilismovimientos . 	"\">Click Aquí</a>";
#			}
			if (!$result) {
			 $pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Todos los Tipos de Movimiento Fueron Creados ! <br><br>" ;
			}
			$pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br><br>" ;
			$pantalla .= "<br><br>Para ir a la pantalla de consulta del movimiento <a href=\"" . $Cnt::Config::cgilismovimientos . 	"\">Click Aquí</a>";
								
		} elsif ($action eq "imp_llenos")
		{
			my $cant_containers	= "";
			my $primer_registro	= 0;
			my $ind		= 0;
			my $arreglocontllenos;
			my $result	= "";
			my $nro_mov = 0;
			my $archivo = "";

			# Guardo el archivo en el directorio histórico public_html/archivos_containers/mov_automaticos
			if (!$filename) {
			
				$txt_errores ="<br>El movimiento no pudo grabarse por los siguientes errores : <br>" ;
				$txt_errores .=" No pudo generarse el archivo ...<br>";
				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
				return 1;
			} else{	
				$archivo = $Cnt::Config::dirarchivoscontenedores  . $datetime . "_llenos.txt";
				open (OUTFILE, "> " . $archivo);
				binmode(OUTFILE);	
				while (my $bytesread = read($filename, my $buffer, 1024))
					{print OUTFILE $buffer;}
				close (OUTFILE);
			}
			
		   ### Abro archivo de contenedores vacios.
			open(F_LLENOS, $archivo )|| die "lo siento, no puedo encontrar " . $archivo . "\n";   
			while(<F_LLENOS>)               
			{                             

				my @registro = split(",", $_);  # la variable especial $_ contiene la línea actual
				
				$arreglocontllenos->[$ind]{'id_container'} 	= $registro[20];
				$arreglocontllenos->[$ind]{'id_container'} 	=~ s/"//ig;
					##$Std::Config::debugging_digikol->ShowOnDebug('Array Container ' . $arreglocontllenos->[$ind]{'id_container'} . ' <br>');
				$arreglocontllenos->[$ind]{'tipo'} 			= $registro[26];
				$arreglocontllenos->[$ind]{'tipo'} 			=~ s/"//ig;
					##$Std::Config::debugging_digikol->ShowOnDebug('Ind_disp ' . $arreglocontllenos->[$ind]{'tipo'} . ' <br>');
				$arreglocontllenos->[$ind]{'peso_bruto'} 		= $registro[27] . '.' . $registro[28];
				$arreglocontllenos->[$ind]{'peso_bruto'} 		=~ s/"//ig;
					##$Std::Config::debugging_digikol->ShowOnDebug('Ind_disp ' . $arreglocontllenos->[$ind]{'peso_bruto'} . ' <br>');
				$arreglocontllenos->[$ind]{'peso_neto'} 		= $registro[29]. '.' . $registro[30];
				$arreglocontllenos->[$ind]{'peso_neto'} 		=~ s/"//ig;
					##$Std::Config::debugging_digikol->ShowOnDebug('Ind_disp ' . $arreglocontllenos->[$ind]{'peso_neto'} . ' <br>');
				$arreglocontllenos->[$ind]{'fecha_ingreso'} 	= $registro[31];
				$arreglocontllenos->[$ind]{'fecha_ingreso'} 	=~ s/"//ig;
					##$Std::Config::debugging_digikol->ShowOnDebug('Ind_disp ' . $arreglocontllenos->[$ind]{'fecha_ingreso'} . ' <br>');
				$arreglocontllenos->[$ind]{'seal1'} 			= $registro[34];
				$arreglocontllenos->[$ind]{'seal1'} 			=~ s/"//ig;
					##$Std::Config::debugging_digikol->ShowOnDebug('Ind_disp ' . $arreglocontllenos->[$ind]{'seal1'} . ' <br>');
				$arreglocontllenos->[$ind]{'seal2'} 			= $registro[35];
				$arreglocontllenos->[$ind]{'seal2'} 			=~ s/"//ig;
					##$Std::Config::debugging_digikol->ShowOnDebug('Ind_disp ' . $arreglocontllenos->[$ind]{'seal2'} . ' <br>');
				$arreglocontllenos->[$ind]{'booking'} 			= $registro[36];
				$arreglocontllenos->[$ind]{'booking'} 			=~ s/"//ig;
					##$Std::Config::debugging_digikol->ShowOnDebug('Ind_disp ' . $arreglocontllenos->[$ind]{'booking'} . ' <br>');
				$ind++;
								
			} # Recorro el archivo y grabé el arreglo con los datos útiles    
			close(F_LLENOS);

			$Std::Config::debugging_digikol->ShowOnDebug('Ind_disp ' . $ind . ' <br>');
			my $mensajes = "";
			my $insert_result  = "";
			### GRABO MOVIMIENTOS "DISPONIBLES OK
			if ( $ind > 0 ) {
				$movimientoaux = Cnt::Movimiento->new($conexionbd->conexion());
				$movimientoaux->setProperty('usuario_carga', 	$usuario->getcampo('id_usuario'));
				$movimientoaux->setProperty('archivo', 			$archivo);
				$movimientoaux->setProperty('origen', 			'T');
				($nro_mov,$insert_result,$mensajes) = $movimientoaux->insert($arreglocontllenos, $ind,'STK_LLENOS');
				$txt_errores .=  "<br>" . $mensajes;
				$result .= $insert_result ;
			}	
			if (!$ind  ) {			
				$txt_errores .=  "<br>" . "El Archivo no contiene registros para el tipo de accion seleccionado";
				$result .= "No hay registros disponibles para insertar" ;
			
			}
#			if ( $result ) { 
#				 $txt_errores .="<br>El movimiento no pudo grabarse por los siguientes errores : <br>" ;
#				 $pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
#			 }else{	
#				 $pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Movimiento creado ! <br><br>" ;
#				 $pantalla .= "<br><br>Para ir a la pantalla de consulta del movimiento <a href=\"" . $Cnt::Config::cgilismovimientos . 	"\">Click Aquí</a>";
#			 }
			if (!$result) {
			 $pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Todos los Tipos de Movimiento Fueron Creados ! <br><br>" ;
			}
			$pantalla .= "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br><br>" ;
			$pantalla .= "<br><br>Para ir a la pantalla de consulta del movimiento <a href=\"" . $Cnt::Config::cgilismovimientos . 	"\">Click Aquí</a>";
				
			 
		} # Fin imp_llenos
	else
		{$pantalla = "Acción Inválida";}
		
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Importador');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}

sub armoComboArchTerminal {
	my $campo_tipo		= shift;
		

	my $combotipo= Std::ComboOpciones->new($campo_tipo); 

	$combotipo->addopcion('descarga', 'Detalle Descarga en Terminal' );
    $combotipo->addopcion('imp_vacios', 'Detalle Disponibles Terminal' );
	$combotipo->addopcion('imp_llenos', 'Detalle Llenos Terminal' );
	$combotipo->addopcion('imp_io', 'Detalle Entrada/Salida Terminal' );	
	$combotipo->addopcion('carga_llenos', 'Detalle Carga a buque' );	
	return $combotipo;
}

sub armocomboBookings {
	my $campo_tipo	= shift;
	my $r_selected 	= shift;
	my $id_viaje	= shift;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Viaje: xx' . $id_viaje . 'xx <br>');

	#===========================================
	# Traigo Tipos de contenedor
	#===========================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.="  booking			";
	$queryst.=" FROM cnt_bookings ";
	if ( $id_viaje ne " " ) {
		if ( $id_viaje ){
			$Std::Config::debugging_digikol->ShowOnDebug('Viaje: xx' . $id_viaje . 'xx <br>');
			$queryst.=" WHERE id_viaje = " . $id_viaje;
		}	
	}
	my $queryarticulos	= Std::Query->new($conexionbd->conexion());
	$queryarticulos->querymultiple($queryst);		
	my $arregloarticulos	= $queryarticulos->getfilas();		   
	my $cantarticulos   	= $queryarticulos->getcantfilas();

	
	my $combotipo= Std::ComboOpciones->new($campo_tipo); 

    for (my $x_articulos=0; $x_articulos<$cantarticulos; $x_articulos++)
	 {
		$combotipo->addopcion($arregloarticulos->[$x_articulos]{'booking'},$arregloarticulos->[$x_articulos]{'booking'} );
	 }
	 
	return $combotipo;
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
			 if (!($forminput->getfield('tipo_mov')))
			 	{
				 $txt_errores .= "Debe Seleccionar un Movimiento.<br>\n";
				 $nextaction = 'alta';
			 	}

			 if (!($forminput->getfield('fecha_mov')))
			 	{
				 $txt_errores .= "Debe Seleccionar fecha del movimiento.<br>\n";
				 $nextaction = 'alta';
			 	}

			 
		}
			 
   return $nextaction, $txt_errores;
}

sub graboDetalleMovimiento{

	my $forminput 		= shift;
	my $movimientoaux 	= shift;
	
	my $id_container    = "";
    my $id_estado_util  = "";
    my $fecha_ingreso   = "";
    my $peso_bruto	    = "";
    my $peso_neto		= "";
    my $id_cargo		= "";
    my $booking	        = "";
	
	$Std::Config::debugging_digikol->ShowOnDebug('NroMov en graboDetalle:  ' . $movimientoaux->getProperty('cant_containers')  .  " <br>");
	my $x_registro = -1;
	my $result = "";
    
    my $cont =  $movimientoaux->getProperty('cant_containers');
    for ( my $x_registro= 0; $x_registro < $cont; $x_registro++) {
        $Std::Config::debugging_digikol->ShowOnDebug('id_container:  ' . $forminput->getfield('id_container_' . $x_registro)  .  " <br>");

        $id_container         = $forminput->getfield('id_container_' . $x_registro);
		
		if ( $id_container ) {
			$fecha_ingreso        = $forminput->getfield('fecha_ingreso_' . $x_registro);
			$peso_bruto	          = $forminput->getfield('peso_bruto_' . $x_registro);
			$peso_neto			  = $forminput->getfield('peso_neto_' . $x_registro);
			$id_cargo		      = $forminput->getfield('carga_' . $x_registro);
			$booking	          = $forminput->getfield('booking_' . $x_registro);
        
			if ( !$result ){
				$result = $movimientoaux->graboMovimientoDetalle($x_registro + 1, $id_container, $fecha_ingreso, $peso_bruto, $peso_neto, $id_cargo, $booking);
			}else{
				$Std::Config::debugging_digikol->ShowOnDebug('Error al cargar detalle del movimiento <br>');
			}			
		}else{
				$Std::Config::debugging_digikol->ShowOnDebug('No se graba movimiento vacio <br>');
		}									  
    } 

}
sub armoTablaContenedores{

	my $cant_containers 	= shift;
	
	
	my $listado_html = "";
	my $pantalla	= "";

	my $fechaaux = Std::Fecha->new();
	
	my $listado_html	="";

    $listado_html .= "<table border=\"0\" cellpadding=2 cellspacing=2 width=\"95%\">\n";
    $listado_html .= "<tr>\n";

	#==== Header de la Columna Contenedor
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_id_container');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Contenedor....................' );
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Estado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_carga');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Carga');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Peso Bruto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_pbruto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Peso.Bruto');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Peso Neto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_pneto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Peso.Neto');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Booking
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_booking');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Booking');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna fecha Ingreso
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha_ingreso');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha.Ingreso.....');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
    $listado_html .= "</tr>\n";
				
    for (my $x_contenedores=0; $x_contenedores<$cant_containers; $x_contenedores++)
	 {

		$listado_html .= "<tr>\n";
	    
		
		#==== Detalle de la Columna Containers
		### Seteo imagen para el boton de Ayuda de Containers
		my $tagimghelp	= Std::HTMLObject->new();	
		$tagimghelp->setproperty('tipo','img');
		$tagimghelp->setproperty('name','img_help_container' . $x_contenedores);
		$tagimghelp->setproperty('alt','Ver Contenedores');
		my $atributos=undef;
		$atributos->{'height'}='16';
		$atributos->{'border'}='0';
		$tagimghelp->setproperty('src',$Std::Theme::botonhelp);
		$tagimghelp->setproperty('atributos',$atributos);
	
		my $linktag = Std::HTMLObject->new();	
		$linktag->setproperty('tipo', 'link');
		$linktag->setproperty('name', 'linkinfocontainers' . $x_contenedores);
		$linktag->setproperty('href', "javascript:abroventana('" . $Cnt::Config::cgiliscontenedores . "?action=listar&tipo=popup" . "');");
		$linktag->setproperty('content',$tagimghelp->gethtml());
		my $atributos=undef;
		$linktag->setproperty('atributos',$atributos);

		#==== 
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','text');
		$tag->setproperty('name','id_container_' . $x_contenedores);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','' . " " . $linktag->gethtml() );
		my $atributos=undef;
		$atributos->{'size'}='12';
		$atributos->{'maxlength'}='12';
		$tag->setproperty('atributos',$atributos);
		$tag->setproperty('nulos','S');
		$tag->setproperty('validacion','uppercase');
		
		$listado_html .= "<td>\n" ; 
        $listado_html.=$tag->gethtml();
        $listado_html .= "</td>\n" ; 
		
		#==== Campo act_cargo
		my $v_combo_cargo 		= &armocomboCargoContenedor('carga_' . $x_contenedores,'');
		$listado_html .= "<td>\n" ; 
        $listado_html.= $v_combo_cargo->gethtml();
        $listado_html .= "</td>\n" ; 
		
		#==== Detalle de la Columna peso bruto
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','text');
    	$tag->setproperty('name','peso_bruto_' . $x_contenedores);
    	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
        $tag->setproperty('value', '');
    	my $atributos=undef;
		$atributos->{'size'}='6';
		$atributos->{'maxlength'}='6';
	   	$tag->setproperty('atributos',$atributos);
    
        $listado_html .= "<td>\n" ; 
        $listado_html.=$tag->gethtml();
        $listado_html .= "</td>\n" ; 

		#==== Detalle de la Columna peso neto
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','text');
    	$tag->setproperty('name','peso_neto_' . $x_contenedores);
    	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
        $tag->setproperty('value', '');
    	my $atributos=undef;
		$atributos->{'size'}='6';
		$atributos->{'maxlength'}='6';
	   	$tag->setproperty('atributos',$atributos);
    
        $listado_html .= "<td>\n" ; 
        $listado_html.=$tag->gethtml();
        $listado_html .= "</td>\n" ; 
		
		#==== Campo bookings
		my $v_combo_booking 		= &armocomboBookings('booking_' . $x_contenedores,'', '');
		$listado_html .= "<td>\n" ; 
        $listado_html.= $v_combo_booking->gethtml('Y');
        $listado_html .= "</td>\n" ; 
    
        #==== Detalle de la Columna fecha ingreso
    	my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','text');
		$tag->setproperty('name','fecha_ingreso_' . $x_contenedores);
		$tag->setproperty('value','');
		my $atributos=undef;
		$atributos->{'size'}='12';
		$atributos->{'maxlength'}='10';
		$tag->setproperty('atributos',$atributos);
		$tag->setproperty('validacion','fecha');
		$tag->setproperty('helper','calendario');
		$tag->setproperty('nulos','S');
		my $validaciones= $tag->getvalidacionsubmit();
		
		$listado_html .= "<td>\n" ; 
        $listado_html.=$tag->gethtml();
        $listado_html .= "</td>\n" ; 
			
		$listado_html .= "</tr>\n";
	 }

    $listado_html .= "</table>\n";

	if ($cant_containers == 0)
		{$pantalla = "No carga contenedores para este movimiento.";}
	else
		{$pantalla = $listado_html;}

	return $pantalla;

}

sub armoHiddensCabeceraMov {
	my $forminput	= shift;
	my $camposform	= shift;
	
	#==== Campo tipo_mov oculto
	my $campoaux = Std::HTMLObject->new();	
	$campoaux->setproperty('tipo','hidden');
	$campoaux->setproperty('name','tipo_mov');
	$campoaux->setproperty('value', $forminput->getfield('tipo_mov'));
	my $atributos=undef;
	$campoaux->setproperty('atributos',$atributos);
	$$camposform->{'camp_hiddens'} 	= $campoaux->gethtml();

	#==== Campo Cotizacion Oculto
	my $campoaux = Std::HTMLObject->new();	
	$campoaux->setproperty('tipo','hidden');
	$campoaux->setproperty('name','fecha_mov');
	$campoaux->setproperty('value',$forminput->getfield('fecha_mov'));
	my $atributos=undef;
	$campoaux->setproperty('atributos',$atributos);
	$$camposform->{'camp_hiddens'} 	.= " " .  $campoaux->gethtml();
	
	#==== Campo Origen Oculto
	my $campoaux = Std::HTMLObject->new();	
	$campoaux->setproperty('tipo','hidden');
	$campoaux->setproperty('name','origen');
	$campoaux->setproperty('value',$forminput->getfield('origen'));
	my $atributos=undef;
	$campoaux->setproperty('atributos',$atributos);
	$$camposform->{'camp_hiddens'} 	.= " " .  $campoaux->gethtml();
	
	#==== Campo Origen Oculto
	my $campoaux = Std::HTMLObject->new();	
	$campoaux->setproperty('tipo','hidden');
	$campoaux->setproperty('name','observaciones');
	$campoaux->setproperty('value',$forminput->getfield('observaciones'));
	my $atributos=undef;
	$campoaux->setproperty('atributos',$atributos);
	$$camposform->{'camp_hiddens'} 	.= " " .  $campoaux->gethtml();
	
	#==== Campo Origen Oculto
	my $campoaux = Std::HTMLObject->new();	
	$campoaux->setproperty('tipo','hidden');
	$campoaux->setproperty('name','pod');
	$campoaux->setproperty('value',$forminput->getfield('pol'));
	my $atributos=undef;
	$campoaux->setproperty('atributos',$atributos);
	$$camposform->{'camp_hiddens'} 	.= " " .  $campoaux->gethtml();
	
	#==== Campo Origen Oculto
	my $campoaux = Std::HTMLObject->new();	
	$campoaux->setproperty('tipo','hidden');
	$campoaux->setproperty('name','pol');
	$campoaux->setproperty('value',$forminput->getfield('pod'));
	my $atributos=undef;
	$campoaux->setproperty('atributos',$atributos);
	$$camposform->{'camp_hiddens'} 	.= " " .  $campoaux->gethtml();
	
	
	#==== Campo Origen Oculto
	my $campoaux = Std::HTMLObject->new();	
	$campoaux->setproperty('tipo','hidden');
	$campoaux->setproperty('name','fnd');
	$campoaux->setproperty('value',$forminput->getfield('fnd'));
	my $atributos=undef;
	$campoaux->setproperty('atributos',$atributos);
	$$camposform->{'camp_hiddens'} 	.= " " .  $campoaux->gethtml();
	
	#==== Campo Origen Oculto
	my $campoaux = Std::HTMLObject->new();	
	$campoaux->setproperty('tipo','hidden');
	$campoaux->setproperty('name','id_viaje');
	$campoaux->setproperty('value',$forminput->getfield('id_viaje'));
	my $atributos=undef;
	$campoaux->setproperty('atributos',$atributos);
	$$camposform->{'camp_hiddens'} 	.= " " .  $campoaux->gethtml();

	#==== Campo Origen Oculto
	my $campoaux = Std::HTMLObject->new();	
	$campoaux->setproperty('tipo','hidden');
	$campoaux->setproperty('name','condition');
	$campoaux->setproperty('value',$forminput->getfield('condition'));
	my $atributos=undef;
	$campoaux->setproperty('atributos',$atributos);
	$$camposform->{'camp_hiddens'} 	.= " " .  $campoaux->gethtml();

	#==== Campo cant_containers oculto
	my $campoaux = Std::HTMLObject->new();	
	$campoaux->setproperty('tipo','hidden');
	$campoaux->setproperty('name','cant_containers');
	$campoaux->setproperty('value',$forminput->getfield('cant_containers'));
	my $atributos=undef;
	$campoaux->setproperty('atributos',$atributos);
	$$camposform->{'camp_hiddens'} 	.= " " .  $campoaux->gethtml();
}
sub armoComboCondition{
	my $campo_condition				= shift;
	my $condition_selected 	= shift;
	
	if (!$condition_selected)
		{$condition_selected = "E";}
		
	my $combotowner= Std::ComboOpciones->new($campo_condition,$condition_selected);
	
	$combotowner->addopcion('E','Empty');
	$combotowner->addopcion('F','Full');
	$combotowner->addopcion('','');

	return $combotowner;
}

sub armoComboOrigen{
	my $campo_origen				= shift;
	my $origen_selected 	= shift;
	
	if (!$origen_selected)
		{$origen_selected = "T";}
		
	my $combotowner= Std::ComboOpciones->new($campo_origen,$origen_selected);
	
	$combotowner->addopcion('T','Terminal');
	$combotowner->addopcion('M','Manual');
	$combotowner->addopcion('O','Otros');

	return $combotowner;
}

sub armoComboViajes{

	my $id_viaje_selected 	= shift;
	
	#====================================================================================
	# Traigo todos los viajes
	#====================================================================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" cnt_buques.id_buque 	as codigo_buque, ";
	$queryst.=" cnt_buques.nombre 		as nombre_buque, ";
	$queryst.=" cnt_viajes.* ";
	$queryst.="FROM cnt_viajes, ";
	$queryst.="		cnt_buques ";
	$queryst.="WHERE cnt_viajes.id_buque			= cnt_buques.id_buque ";
	$queryst.=" ORDER BY cnt_viajes.id_viaje DESC ";


	my $queryoperacion	= Std::Query->new($conexionbd->conexion());
	$queryoperacion->querymultiple($queryst);
	my $arreglooperacion	= $queryoperacion->getfilas();
	my $cantoperacion   	= $queryoperacion->getcantfilas();


	my $combotipo= Std::ComboOpciones->new('id_viaje', $id_viaje_selected);
	$combotipo->addopcion('','');

    for (my $x_operacion=0; $x_operacion<$cantoperacion; $x_operacion++)
	{
		$combotipo->addopcion($arreglooperacion->[$x_operacion]{'id_viaje'},$arreglooperacion->[$x_operacion]{'nombre_buque'} . " - " . $arreglooperacion->[$x_operacion]{'codigo_viaje'});
	}

	return $combotipo;
}
1;