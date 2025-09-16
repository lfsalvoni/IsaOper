#!C:\perl\bin\perl.exe 
##############################################################################
# Programa Principal - Valorisation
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
my $id_operacion 			= $param->getparam("id_operacion");
my $id_cliente	 			= $param->getparam("id_cliente");
my $id_categoria			= $param->getparam("id_categoria");
my $action2					= $param->getparam("action2");

my $conexionbd = Std::BD->conecto();
 
my $forminput	= Std::Forms->new();

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();
##
##my $grupo_usu	 = $usuario->getGrupoUsuario();	
##
my $id_programa="crwvalorisation";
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

	if ($action eq "view")
	{
		    # -- --------------------------------------
            # -- Para ver las valirazones
            # -- --------------------------------------
			
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Crw::Config::formvalorisation);
			$tempform->setheaderhtml(0);
			
			my $mensaje;

			if ($action2 eq "update"){	

				my $linea = 0;
				my $flag = 0;
				my $txt_errores ="";
				
				
				my $cant_rec = $forminput->getfield('h_cant_rec');
				my $query_tran    = Std::Query->new($conexionbd->{'CONEXION'});
				$query_tran->inittran(); 	
		
				for ( my $x_rec=0; $x_rec < $cant_rec ; $x_rec++)
				{
														
					$crwops->setProperty('monto',		$forminput->getfield('monto_' . $x_rec));
					$crwops->setProperty('monto_usd',	$forminput->getfield('monto_usd_' . $x_rec));
					$crwops->setProperty('id_registro',	$forminput->getfield('id_' . $x_rec));
					
					if ($id_categoria eq $Crw::Config::cat_imm_off){
						$crwops->setProperty('monto_errand_upon',	$forminput->getfield('monto_errand_upon_' . $x_rec));

					}


					$Std::Config::debugging_digikol->ShowOnDebug(' grabar --unidad  -> ' .	$forminput->getfield('id_sub_unidad_' . $x_rec) . ' <br>'); 
		
					
					# #Grabo la cotización por Default
					$txt_errores .= $crwops->updateValorisation($forminput->getfield('id_' . $x_rec),$forminput->getfield('nombre_tabla'),$query_tran,$id_categoria);
										
				}  ### En for
		
				if (!$txt_errores){
					
					$query_tran->committran();
		
					$mensaje .= "<span class=\"mensajeok\"><br><br>The valorization has been successfully updated.</span><br>";
				}else{
					$query_tran->rollbacktran();
		
					$mensaje = "<br><br>The has been an error updating de valorization: <br><br>" . 
					$txt_errores  . "<br>Please contact the administrator.<br>";
				}
			}elsif ($action2 eq 'valorizar'){
		

				my $errores="";
		
				$errores.=$crwops->valorizar($id_operacion, $id_cliente, $forminput->getfield('cotiz'));
				
				$Std::Config::debugging_digikol->ShowOnDebug('valorizar crw movs : x' . $errores . 'x  <br>'); 
				
				if ($errores)
					{
						$mensaje .= "<br><br><span class=\"mensajeerror\">There was an error during the valorisation:<br><br>".$errores."<br><br><br><br>";
					}
				else
					{
						$mensaje .= "<br><br><span class=\"mensajeok\">The operation has been valorised<br><br><br><br>" ;
					}
		
			}
		
			my $camposform;
			my $validaciones = "";
			 
			##Inicio la operacion con el id que seleccionaron en la pantalla anterior, para traer sus datos
			my $operacionaux = Ope::Operacion->new($conexionbd->conexion(), $id_operacion);
			my $buqueaux 	 = Ope::Buque->new($conexionbd->conexion(), $operacionaux->getProperty('id_buque'));
			my $clienteaux 	 = Ope::Cliente->new($conexionbd->conexion(), 
												$operacionaux->getProperty('id_sucursal'),
												$operacionaux->getProperty('id_cliente'));
			
			my $puertos 	 = $crwops->getPuertosOpe($id_operacion);
			
			(my $fecha_entrada, my $fecha_salida) = $crwops->getFechasInOut($id_operacion);
			
			##Campos de la operacion, para mostrar en la cabecera del formulario
			$camposform->{'ops'} 			= $operacionaux->getProperty('nro_ext_operacion');
			$camposform->{'vessel'} 		= $buqueaux->getProperty('nombre');
			$camposform->{'cliente'} 		= $clienteaux->getProperty('descripcion');
			$camposform->{'ports'} 			= $puertos;
			$camposform->{'fecha_entrada'}	= $fecha_entrada;
			$camposform->{'fecha_salida'} 	= $fecha_salida;
			
			#==== Campo de Cotización
			my $numero = Std::Numero->new($operacionaux->getProperty('cotizacion'));
			my $content	= $numero->FormatoNumero('NUMERO',3);
			
			$camposform->{'cotiz'} 			= '$'.$content;

			
			$camposform->{'tabla_archivos'} = $crwops->armoTablaArchivos($id_operacion);
			
			$camposform->{'status'} = "Open";
			my $btn_cerrar = "Close";
			my $upd_value = 1;
			my $text = "closed";
			
			$camposform->{'boton_revalorizar'} = '';
			$camposform->{'boton_download_on'} = '';
			$camposform->{'boton_download_off'} = '';
			
			if ($crwops->getProperty('cerrado')){
				$camposform->{'status'} = "Closed";
				$btn_cerrar = "Open";
				$upd_value = 0;
				$text = "opened";
				$camposform->{'boton_revalorizar'} = "	
				<input name='boton' id='boton'  type='button' value='Re-Valorise' onclick=\"window.open(\'".$Crw::Config::crw_expenses . '?action=cotizar&id_operacion='.$id_operacion.'&id_cliente='.$id_cliente."','_self');\" class='botonform'>"; 
			}
			
			
			if ($crwops->getProperty('cerrado') and ($id_cliente eq '4' or $id_cliente eq '5')){
				
				$camposform->{'boton_download_on'} = " <br><br><input name='boton' id='boton'  type='button' value='Download Royal Upload ON' onclick=\"window.open(\'".$Crw::Config::crw_valorisation."?action=xls_royal&id_operacion=".$id_operacion."&id_categoria=".$id_categoria."&id_cliente=".$id_cliente."&on_off=ON', '_blank');\" class='botonform'></div> ";

				$camposform->{'boton_download_off'} = " <br><br><input name='boton' id='boton'  type='button' value='Download Royal Upload OFF' onclick=\"window.open(\'".$Crw::Config::crw_valorisation."?action=xls_royal&id_operacion=".$id_operacion."&id_categoria=".$id_categoria."&id_cliente=".$id_cliente."&on_off=OFF', '_blank');\" class='botonform'></div> ";
				
			}
			$camposform->{'valorised'} = "No";
			
			if ($crwops->getProperty('valorizado')){
				$camposform->{'valorised'} = "Yes";
			}
			#==== Botón boton_status
			$camposform->{'boton_status'} = '<input name="boton" id="boton"  type="button" value="'.$btn_cerrar.'" onclick="location.href=\''.$Crw::Config::crw_importar_xlsx .'?action=cierre&text='.$text.'&upd_value='.$upd_value.'&ops='.$id_operacion.'\';" class="botonform">';

			#==== Campo hidden id_operacion
			my $campoaux = Std::HTMLObject->new();	   
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_operacion');
			$campoaux->setproperty('value',$id_operacion);
			$camposform->{'id_operacion'}	= $campoaux->gethtml();

			#==== Campo hidden id_cliente
			my $campoaux = Std::HTMLObject->new();	   
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','id_cliente');
			$campoaux->setproperty('value',$operacionaux->getProperty('id_cliente'));
			$camposform->{'id_cliente'}	= $campoaux->gethtml();

			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'txt_errores'}   .= $mensaje;

			$camposform->{'hidden_campos'} 	= ""; 
			

			
			$camposform->{'action_form'}	= $Crw::Config::crw_valorisation."?action=view&action2=update&id_operacion=".$id_operacion."&id_categoria=".$id_categoria."&id_cliente=".$id_cliente;
		
			$crwops->setProperty( 'id_operacion', $id_operacion );
			$crwops->setProperty( 'id_cliente', $id_cliente );

			#==== Botón boton_return
			$camposform->{'boton_return'} = '<input name="boton" id="boton"  type="button" value="Return" onclick="location.href=\''.$Crw::Config::crw_expenses.'\';" class="botonform">';
			
			$camposform->{'solapas'} = $crwops->getSolapasCategories($id_categoria);
			
			my $tablacategoria = "";
			
			if ($id_categoria eq 'crew_rates'){
				$tablacategoria = $crwops->crewRatesTable($id_operacion, $id_cliente);
			}else{
				$tablacategoria = $crwops->categoriesTables($id_operacion, $id_cliente, $id_categoria);
			}
			
			$camposform->{'tabla_categoria'} =  "<br>" . $tablacategoria . "<br>";

						
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
	}
	elsif ($action eq "xls")
	{
		# -- --------------------------------------
        # -- descargar excel
        # -- --------------------------------------
		my $nombre_tabla = $param->getparam("nombre_tabla");
		my $id_modelo	 = $param->getparam("id_modelo");
		
		my $tempform = Std::Template->new();
		
		my $file = $crwops->generateXls($id_categoria, $id_operacion, $id_cliente);		
		
		$pantalla= "The excel file has been generated<br><a target=_blank href=\"" . $Crw::Config::dirarchivosexcel  . $file .  "\">Click here to download</a>.";
		
	}
	elsif ($action eq "xls_cliente")
	{
		# -- --------------------------------------
        # -- descargar excel
        # -- --------------------------------------
		my $nombre_tabla = $param->getparam("nombre_tabla");
		my $id_modelo	 = $param->getparam("id_modelo");
		
		my $tempform = Std::Template->new();
		
		my $file;
		
		if ($id_categoria eq '1' or $id_categoria eq '2'){
			$file = $crwops->generateXlsImm($id_categoria, $id_operacion, $id_cliente);		
		}
		elsif ($id_categoria eq '3'){
			$file = $crwops->generateXlsVisas($id_categoria, $id_operacion, $id_cliente);		
		}
		elsif ($id_categoria eq '4' or $id_categoria eq '5'){
			$file = $crwops->generateXlsTrf($id_categoria, $id_operacion, $id_cliente);		
		}

		elsif ($id_categoria eq '6' or $id_categoria eq '7'){
			$file = $crwops->generateXlsHtl($id_categoria, $id_operacion, $id_cliente);		
		}
		elsif ($id_categoria eq 'crew_rates'){
			$file = $crwops->generateXlRates($id_categoria, $id_operacion, $id_cliente);		
		}	else
		{$pantalla = "Acción Inválida";}
				
		$pantalla= "The excel file has been generated<br><a target=_blank href=\"" . $Crw::Config::dirarchivosexcel  . $file .  "\">Click here to download</a>.";
		
	}	
	elsif ($action eq "xls_royal")
	{
		# -- --------------------------------------
        # -- descargar excel
        # -- --------------------------------------
		my $nombre_tabla = $param->getparam("nombre_tabla");
		my $id_modelo	 = $param->getparam("id_modelo");
		my $on_off	 = $param->getparam("on_off");
		
		my $tempform = Std::Template->new();
		
		my $file;
		
		$file = $crwops->generateXlsRoyal($id_operacion, $id_cliente, $on_off);		

				
		$pantalla= "The excel file has been generated<br><a target=_blank href=\"" . $Crw::Config::dirarchivosexcel  . $file .  "\">Click here to download</a>.";
		
	}
	else 
		{$pantalla = "Acción Inválida";}
		 
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario); 
	$mensaje->settitulo('Crew Expenses - Valorisation');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}


##my $crw_off = Crw::CrwOff->new($conexionbd->conexion());
##

	    
	   
	   
	   
 
 



1;