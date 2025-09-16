#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal - MOVIMIENTOS BANCARIOS
# Release : Luciano Salvoni
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use POSIX;
use Std::Config;
use Tango::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Cmp::Config;
use Ope::Config;
use Ope::Operacion;
use Ope::Prestador;
use Ope::Certificado; 
use Ope::Buque;
use Ope::Cliente;
use Fin::MovimientoBancario;
use Fin::Config;
use Std::HTMLObject;
use Seg::ABM;
use Spreadsheet::WriteExcel;
use MIME::QuotedPrint;
use MIME::Base64;
use Crw::Config;
use Crw::CrwOps;

my $param 					= Std::Parametros->new();
my $action					= $param->getparam("action");
my $action2					= $param->getparam("action2");
my $ops 					= $param->getparam("ops");
##Estas acciones, son las que tienen archivo adjunto, que rompe al objeto form, entonces tengo que meter este pedazo de código para poder subir el archivo adjunto y tambien para asignar variables que luego voy a usar en lugar del $forminput
if (!($action))
	{$action = "sel_ope";}

my $query			= "";

if ( $action eq "alta" or $action eq "guardar"){
	
	$CGI::POST_MAX = 4096 * 10000;   
	my $upload_dir = "../../";  
	$query = new CGI;  
	my $filename ="";
	my ($sec,$min,$hour,$mday,$mon,$year,$wday,$yday,$isdst) = localtime;
	$mon += 1;
	my $datetime = sprintf "%02d%02d%04d%02d%02d%02d", $mon, $mday, $year, $hour, $min, $sec;
	
	$ops = $query->param("ops");


}


my $conexionbd = Std::BD->conecto();
 
my $forminput	= Std::Forms->new();

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();
##
##my $grupo_usu	 = $usuario->getGrupoUsuario();	
##
my $id_programa="crwloagingfiles";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);




	

#-------------------------------------------------------------------------------------------------------------------------------
# Al  cambiar la forma del form, el objeto form no funciona correctamente y es necesario traer los campos del form como parametros.
#-------------------------------------------------------------------------------------------------------------------------------
##my $fid_empresa			= $query->param("id_empresa");

my $txt_errores = "";
##($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);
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
	
	my $crwops = Crw::CrwOps->new($conexionbd->conexion());  

	if ($action eq "alta")
	{
		    # -- --------------------------------------
            # -- formulario de alta del archivo xlsx
            # -- --------------------------------------
	my $mensaje = "";
	
			if ($action2 eq 'guardar'){

				my $mensaje_err = "";
				
				if ($query->param("id_categoria") eq '9' and !$query->param("observaciones")){
					$mensaje_err = "If you selected the category 'BKP ALL' you must enter something in the comments field.<br><br>";
					$mensaje = "<br>" . $mensaje_err . "<br>" ;
				}
				
				if (!$mensaje_err){
					
					
					my $query1     	= Std::Query->new(($conexionbd->conexion()));
					my $queryst 	= " SELECT NEXT VALUE FOR  id_archivo_nav_crw AS nro_archivo_next " ;
					my $nro_archivo_next_rec      = $query1->queryrecord($queryst);
					my $nro_archivo_next = $nro_archivo_next_rec->{'nro_archivo_next'};
					if (!$nro_archivo_next ){ 
							$mensaje_err = " Error: couldn't find nex file number in sequence. Contact the system Admin.. ";
							$mensaje = "<br>" . $mensaje_err . "<br>" ;
					}else{
						
						my $errores="";
						
						my $carpeta_archivos = $Crw::Config::dirarchivos;
						
						my $ext_archivo = $crwops->getExtArchivo($query->param("id_categoria")); 
						
						my $id_archivo = $nro_archivo_next;
						$crwops->setProperty('ext_archivo'	,  $ext_archivo);
						my $archivo = $carpeta_archivos  .  "/" . $id_archivo . "." . $ext_archivo ;
						
						if ( -e $archivo ){
							$mensaje_err = "Error: This file was previously uploaded. Contact the administrator. ";
							$mensaje = "<br>" . $mensaje_err . "<br>" ;
						}else{
							my $upload_filehandle = $query->upload("xlsx_file");
							if ( !$upload_filehandle ){
								$mensaje = "<br>Error: No file selected. <br><br>" ;
							}else{
								
								open (OUTFILE, "> " . $archivo);
								binmode(OUTFILE);	
								while (my $bytesread = read($upload_filehandle, my $buffer, 1024))
									{print OUTFILE $buffer;}
								close (OUTFILE);
								
					
								# grabo comprobante en la base
								$crwops->setProperty('id_archivo', $id_archivo);
								
								$crwops->setProperty('id_operacion'	,  $ops);
								$crwops->setProperty('id_cliente'	,  $query->param("id_cliente"));
								$crwops->setProperty('id_categoria'	,  $query->param("id_categoria"));
								$crwops->setProperty('id_archivo'	,  $id_archivo);
								$crwops->setProperty('observaciones',  $query->param("observaciones"));
								
								$errores = $crwops->readXLSX($archivo, $query->param("id_categoria"), $query->param("id_cliente")); 
					
								if ($errores){
									$mensaje = "An error has ocurred uploading the file.<br>" ;
									$mensaje .= " ".$errores."<br>" ;
									
								}else{
									$mensaje = "<span class=\"mensajeok\">The file has been uploaded successfully.<br><br>" ;
								} 
							}	
						} ### else if hay imagen.
					
				
					}		
				}

			}
			
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Crw::Config::formxlsx);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones = "";
			
			##Inicio la operacion con el id que seleccionaron en la pantalla anterior, para traer sus datos
			my $operacionaux = Ope::Operacion->new($conexionbd->conexion(), $ops);
			my $buqueaux 	 = Ope::Buque->new($conexionbd->conexion(), $operacionaux->getProperty('id_buque'));
			my $clienteaux 	 = Ope::Cliente->new($conexionbd->conexion(), 
												$operacionaux->getProperty('id_sucursal'),
												$operacionaux->getProperty('id_cliente'));
			
			my $puertos 	 = $crwops->getPuertosOpe($ops);
			
			(my $fecha_entrada, my $fecha_salida) = $crwops->getFechasInOut($ops);
			
			##Campos de la operacion, para mostrar en la cabecera del formulario
			$camposform->{'ops'} 			= $operacionaux->getProperty('nro_ext_operacion');
			$camposform->{'vessel'} 		= $buqueaux->getProperty('nombre');
			$camposform->{'cliente'} 		= $clienteaux->getProperty('descripcion');
			$camposform->{'ports'} 			= $puertos;
			$camposform->{'fecha_entrada'}	= $fecha_entrada;
			$camposform->{'fecha_salida'} 	= $fecha_salida;
			
			
			$camposform->{'tabla_archivos'} = $crwops->armoTablaArchivos($ops);
			
			$camposform->{'status'} = "Open";
			my $btn_cerrar = "Close";
			my $upd_value = 1;
			my $text = "closed";
			
			if ($crwops->getProperty('cerrado')){
				$camposform->{'status'} = "Closed";
				$btn_cerrar = "Open";
				$upd_value = 0;
				$text = "opened";
			}
			
			$camposform->{'valorised'} = "No";
			
			if ($crwops->getProperty('valorizado')){
				$camposform->{'valorised'} = "Yes";
					if ($crwops->getProperty('cerrado')){
						$camposform->{'boton_status'} = '';
					}else{
						#==== Botón boton_status
						$camposform->{'boton_status'} = '<tr ><td  id = "boton_status"  class="celdatextoresaltado" >
						<input name="boton" id="boton"  type="button" value="'.$btn_cerrar.'" onclick="location.href=\''.$Crw::Config::crw_importar_xlsx .'?action=cierre&text='.$text.'&upd_value='.$upd_value.'&ops='.$ops.'\';" class="botonform">
						</td></tr>';
					}
			}else{
				#==== Botón boton_status
				$camposform->{'boton_status'} = '<tr ><td  id = "boton_status"  class="celdatextoresaltado" >
				<input name="boton" id="boton"  type="button" value="'.$btn_cerrar.'" onclick="location.href=\''.$Crw::Config::crw_importar_xlsx .'?action=cierre&text='.$text.'&upd_value='.$upd_value.'&ops='.$ops.'\';" class="botonform">
				</td></tr>';
			}
			

			#==== Campo hidden id_operacion
			my $campoaux = Std::HTMLObject->new();	   
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','ops');
			$campoaux->setproperty('value',$ops);
			$camposform->{'id_operacion'}	= $campoaux->gethtml();

			#==== Campo hidden id_cliente
			my $campoaux = Std::HTMLObject->new();	   
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_cliente');
			$campoaux->setproperty('value',$operacionaux->getProperty('id_cliente'));
			$camposform->{'id_cliente'}	= $campoaux->gethtml();

			$camposform->{'txt_errores'} = $txt_errores."<br>";
			$camposform->{'txt_errores'}.= $mensaje."<br>";
			
			
			 
			if ($crwops->getProperty('cerrado')){
				$camposform->{'adjunto'}			= '';
				$camposform->{'categoria'}			= '';
				$camposform->{'categoria_name'}		= '';
				$camposform->{'observaciones'}		= '';
				$camposform->{'observaciones_name'}	= '';
				$camposform->{'boton'} 				= '';
			}else{
				
				$camposform->{'categoria_name'}		= 'Category:';
				$camposform->{'observaciones_name'}	= 'Comments:';

				$camposform->{'adjunto'}  = '<td height="40" class="celdatextoresaltado" width="150px;">File:</td><td width="300px;"> <input name="xlsx_file"  id="xlsx_file" type="file" value="1" title="">	</td>';
			
				#==== combo categoria 
				my $v_categories = $crwops->armoComboCategorias('7');
				$camposform->{'categoria'} .= $v_categories->gethtml();
				
				#==== Campo Observaciones
				my $campoaux = Std::HTMLObject->new();	 
				$campoaux->setproperty('tipo','textarea'); 
				$campoaux->setproperty('name','observaciones');
				$campoaux->setproperty('content','');
				my $atributos=undef;
				$atributos->{'cols'}='40';
				$campoaux->setproperty('atributos',$atributos);
				$camposform->{'observaciones'} 	= $campoaux->gethtml();

				#==== Botón grabar
				my $campoaux = Std::HTMLObject->new();	
				$campoaux->setproperty('tipo','submit');  
				$campoaux->setproperty('name','boton');
				$campoaux->setproperty('value','Save');
				$camposform->{'boton'} 	= $campoaux->gethtml();
				$camposform->{'action_form'}	= $Crw::Config::crw_importar_xlsx . '?action=alta&action2=guardar' ;
				$camposform->{'botonera'} 	= "";
			}
			
			$camposform->{'hidden_campos'} 	= ""; 
  
						
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
	}  

	elsif ($action eq "sel_ope")
	{
		    # -- --------------------------------------
            # -- Alta  comprobante
            # -- --------------------------------------
			
			my $tempform = Std::Template->new();
			  
			$tempform->setruta($Crw::Config::formope);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

			$camposform->{'txt_errores'}	= $txt_errores;
			 
			#==== combo sucursal
			my $v_sucursal = $crwops->armoComboSucursales();
			$camposform->{'sucursal'} .= $v_sucursal->gethtml();
			
			
			#==== combo operaciones
			my $v_ops = $crwops->armoComboOperacionesNavi();
			$camposform->{'ops'} .= "<div class=\"ui-widget\" >"  . 
												$v_ops->gethtml('Y', '', 'value', 'asc') . 
												  "</div>" ;
			
			$camposform->{'hidden_campos'} 	= "";
			
			#==== Botón next 
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit'); 
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Next');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			$camposform->{'action_form'}	= $Crw::Config::crw_importar_xlsx . '?action=alta' ;
			$camposform->{'botonera'} 	= ""; 

						
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
	}	
	elsif ($action eq "delete")
	{
		# Elimino datos excel
		
		$crwops->setProperty('id_crw_mov',	 $param->getparam("id_crw_mov"));
		$crwops->setProperty('id_modelo',	 $param->getparam("id_modelo"));
		$crwops->setProperty('id_cliente',	 $param->getparam("id_cliente"));
		$crwops->setProperty('id_categoria', $param->getparam("id_categoria"));
		
		my $errores="";
		my $ext_archivo = $param->getparam("ext_archivo");

		$errores.=$crwops->borroCrwMov($ext_archivo);
		
		$Std::Config::debugging_digikol->ShowOnDebug('Delete crw movs : x' . $errores . 'x  <br>'); 
		
		if ($errores)
			{
			 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">An error has ocurred:<br><br>";
			 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Return\" class=\"botonform\">";
			 
			}
		else
			{
			my $id_archivo 	= $param->getparam("id_archivo");

			my $filename = $Crw::Config::dirarchivos. $id_archivo . "." . $ext_archivo;			
			unlink($filename); 
			$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">The information has been deleted successfully.<br><br>" ;
			$pantalla .= '<input name="boton" id="boton"  type="button" value="Return" class="botonform" onclick="location.href=\''.$Crw::Config::crw_importar_xlsx . '?action=alta&ops='.$param->getparam("id_operacion").'\';">';
			}
	}
	elsif ($action eq "cierre")
	{
		# Elimino datos excel
		
		$crwops->setProperty('id_crw_mov',	$param->getparam("id_crw_mov"));
		$crwops->setProperty('id_operacion',$param->getparam("ops"));
		$crwops->setProperty('upd_value',	$param->getparam("upd_value"));
		
		my $errores="";

		$errores.=$crwops->cierreMov();
		
		$Std::Config::debugging_digikol->ShowOnDebug('errores cierre crw movs : x' . $errores . 'x  <br>'); 
		
		if ($errores)
			{
			 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">An error has ocurred:<br><br>";
			 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Return\" class=\"botonform\">";
			 
			}
		else
			{

			$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">This operation has been ".$param->getparam('text').".<br><br>" ;
			$pantalla .= '<input name="boton" id="boton"  type="button" value="Return" class="botonform" onclick="location.href=\''.$Crw::Config::crw_importar_xlsx . '?action=alta&ops='.$param->getparam("ops").'\';">';
			}
	}
	else 
		{$pantalla = "Acción Inválida";}
		 
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario); 
	$mensaje->settitulo('Crew Expenses - Loading');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}


##my $crw_off = Crw::CrwOff->new($conexionbd->conexion());
##

	    
	   
	   
	   
 
 



1;