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
use Cmp::Comprobantes;
use Std::HTMLObject;
#use Spreadsheet::WriteExcel;
#use MIME::QuotedPrint;
#use MIME::Base64;
use Date::Simple('date','today','ymd');
use Tango::Config;
use CGI::Carp qw(fatalsToBrowser);
###use diagnostics;
use warnings;
use REST::Client;
use Data::Dumper;
use MIME::Base64;

# Porción de código para levantar el archivo seleccionado
#-----------------------------------------------------------------------------------------------------------------------------
$CGI::POST_MAX = 1024 * 10000;  
my $upload_dir = "../../";  
my $query = new CGI;  
my $filename ="";
my ($sec,$min,$hour,$mday,$mon,$year,$wday,$yday,$isdst) = localtime;
$mon += 1;
my $datetime = sprintf "%02d%02d%04d%02d%02d%02d", $mon, $mday, $year, $hour, $min, $sec;
#----------------------------------------------------------------------------------------------------------------------------- 


my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="digitalizador";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 							= Std::Parametros->new();
my $id_comprobante_input= $param->getparam("id_comprobante");
my $linea_input					= $param->getparam("linea");
my $action							= $param->getparam("action");

if (!($action))
	{$action = "alta";}
	

#-------------------------------------------------------------------------------------------------------------------------------
# Al  cambiar la forma del form, el objeto form no funciona correctamente y es necesario traer los campos del form como parametros.
#-------------------------------------------------------------------------------------------------------------------------------
my $fid_empresa		= $query->param("id_empresa");
my $fid_proveedor		= $query->param("id_proveedor");	
my $ft_comp				= $query->param("t_comp");	
my $fn_comp				= $query->param("n_comp");	
my $ffecha_emis			= $query->param("fecha_emis");	

	

my $txt_errores = "";
($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);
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
	
	my $comprobante_aux = Cmp::Comprobantes->new($conexionbd->conexion()); 

	if ($action eq "alta")
	{
		    # -- --------------------------------------
            # -- Alta  comprobante
            # -- --------------------------------------
			
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Cmp::Config::formdigitalizador);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

			$camposform->{'txt_errores'}	= $txt_errores;
			
			#==== Campo Puerto
			( $camposform->{'id_empresa'}, $camposform->{'id_proveedor'},
				,$camposform->{'script_combos'})= $comprobante_aux->armoComboSucursalesProveedores(
																				'',
																				'',
																				'id_empresa',
																				'id_proveedor',
																				'digitalizador',
																				$usuario->getProperty('id_usuario'));
																				
			
			my $v_combo_comprobantes	= &ArmoComboComprobantes();
			$camposform->{'t_comp'}	= $v_combo_comprobantes->gethtml('Y');
			
			#==== Nro de  comprobante
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','n_comp');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='14';
			$atributos->{'maxlength'}='14';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'n_comp'}	= $campoaux->gethtml();
				
			#==== Fecha de Emisión del comprobante
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_emis');
			$campoaux->setproperty('value','' );
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_emis'}	= $campoaux->gethtml();																	
			
			#==== Botón grabar
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Grabar');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			$camposform->{'action_form'}	= $Ope::Config::cgiabmdigitalizador . '?action=guardar' ;
			$camposform->{'botonera'} 	= "";

						
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
	}
	elsif ($action eq "guardar")
	{
			
			$comprobante_aux->setProperty('id_empresa', 	$fid_empresa);
			$comprobante_aux->setProperty('cod_provee',		$fid_proveedor);
			$comprobante_aux->setProperty('tipo_comp', 		$ft_comp);
			$comprobante_aux->setProperty('nro_comp', 		$fn_comp);
			$comprobante_aux->setProperty('fecha_vto', 		$ffecha_emis);
			
			my $id_imagen = "";
			
			# valido existencia
			my $txt_errores 			= $comprobante_aux->existeComprobante();
			my $mensaje_err 	= "";
			
			if ( $txt_errores )
			{
				$mensaje_err = " El comprobante ya fue digitalizado. Revisar !!!. ";
				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $mensaje_err . "<br>" ;
				$pantalla .= "<br><br>Para ir a la pantalla de consulta <a href=\"" . $Cmp::Config::cgiliscomprobantes .	 "\">Click Aquí</a>";
			} else 
			{
				
				$comprobante_aux->cargoInfoExtraComprobante();
			
				my $query1      						= Std::Query->new(($conexionbd->conexion()));
				my $queryst 							= " SELECT NEXT VALUE FOR  isa_comprobantes.dbo.ID_IMAGEN_ESCANEADA AS nro_imagen_next " ;
				my $nro_imagen_next_rec      = $query1->queryrecord($queryst);
				my $nro_imagen_next = $nro_imagen_next_rec->{'nro_imagen_next'};
				if (!$nro_imagen_next ) 
					{ 
						$mensaje_err = " No se puede obtener nro de imagen. Comunicarse con el administrador  !!!. ";
						$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $mensaje_err . "<br>" ;
						$pantalla .= "<br><br>Para ir a la pantalla de consulta <a href=\"" . $Cmp::Config::cgiliscomprobantes .	 "\">Click Aquí</a>";
				} else 
				{		
						my $dir_docum;
						my $id_imagen = 'D' . $nro_imagen_next;
						if ($comprobante_aux->getProperty('dir_docum') eq $Ope::Config::dir_ar){
							my $new_path = Ope::Documento->getImgRoute($id_imagen);
							$dir_docum = $Ope::Config::dir_ar."/".$Cmp::Config::dir_ar."/".$new_path;
						}else{
							$dir_docum = $comprobante_aux->getProperty('dir_docum');
						}
						
						my $archivo = $Cmp::Config::dirimagenes  .  "/" . $dir_docum  . "/" . $id_imagen . "." . $Cmp::Config::ext_img ;
						
						if ( -e $archivo )
						{
							$mensaje_err = " La imagen ya existe el sistema. Comunicarse con el administrador  !!!. ";
							$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $mensaje_err . "<br>" ;
							$pantalla .= "<br><br>Para ir a la pantalla de consulta <a href=\"" . $Cmp::Config::cgiliscomprobantes .	 "\">Click Aquí</a>";
						} else 
						{
							my $upload_filehandle = $query->upload("archivo_comprobante");
							if ( !$upload_filehandle )
							{
								$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>No se subió archivo...por favor cargar. <br>" ;
								$pantalla .= "<br><br>Para ir a la pantalla de consulta <a href=\"" . $Cmp::Config::cgiliscomprobantes .	 "\">Click Aquí</a>";
							} else 
							{
								open (OUTFILE, "> " . $archivo);
								binmode(OUTFILE);	
								while (my $bytesread = read($upload_filehandle, my $buffer, 1024))
									{print OUTFILE $buffer;}
								close (OUTFILE);

								# grabo comprobante en la base
								$comprobante_aux->setProperty('id_imagen', $id_imagen);
							
								$mensaje_err = $comprobante_aux->insert();
							
								if ($mensaje_err)
								{
									$mensaje_err = " El comprobante no pudo cargarse . Comunicarse con el administrador  !!!. ";
									$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $mensaje_err . "<br>" ;
									$pantalla .= "<br><br>Para ir a la pantalla de consulta <a href=\"" . $Cmp::Config::cgiliscomprobantes .	 "\">Click Aquí</a>";
								} else 
								{
									$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br> El comprobante se ha creado con exito!. <br>" ;
									$pantalla .= "<br><br>Para seguir cargando  <a href=\"" . $Cmp::Config::cgiabmdigitalizador .	 "\">Click Aquí</a>";
									$pantalla .= "<br><br>Para ir a la pantalla de consulta <a href=\"" . $Cmp::Config::cgiliscomprobantes .	 "\">Click Aquí</a>";
								}
							}	
						} ### else if hay imagen.
				} # else se pudo tomar nro.		
								
			} # else existe el comprobante en la base.  
	 }
	else
		{$pantalla = "Acción Inválida";}
		
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Digitalizador');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}

sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;

	my $txt_errores     ="";
	
	if ($nextaction eq "guardar")
	{
			if (!$fn_comp)
			 	{
				 $txt_errores .= "Debe cargar comprobante.<br>\n";
				 $nextaction = 'alta';
			 	}
			my $v_comprobante_size = length($fn_comp);
			if (  $v_comprobante_size < $Tango::Config::size_comprob )
			{
				$txt_errores .="<br> El nro. de comprobante debe tener al menos 14 caracteres. <br>";
					 $nextaction = 'alta';
			}
			my $punto_vta = substr($fn_comp, 1, 5);
			$Std::Config::debugging_digikol->ShowOnDebug('Punto de venta ' . $punto_vta . ' '  . $fid_empresa . '<br>');
		
			if ( ($punto_vta < 1 || $punto_vta > 99998 ) &&  ($fid_empresa eq 1 || $fid_empresa eq 28 ))
			{
				$txt_errores .= "El punto de Venta debe estar entre 00001 y 99998.<br>\n";
				 $nextaction = 'alta';
			}	
			if (!$fid_proveedor)
			 	{
				 $txt_errores .= "Debe cargar Proveedor.<br>\n";
				 $nextaction = 'alta';
			 	}
			if (!$ffecha_emis)
			 	{
				 $txt_errores .= "Debe cargar Fecha de emision.<br>\n";
				 $nextaction = 'alta';
			 	}
			if (!$ft_comp)
			 	{
				 $txt_errores .= "Debe cargar Tipo de Comprobante.<br>\n";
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
sub armocomboEstadocomprobante{
	my $campo				= shift;
	my $estado_selected 	= shift;
	
	if (!$estado_selected)
		{$estado_selected = "OK";}
		
	my $combotowner= Std::ComboOpciones->new($campo,$estado_selected);
	
	$combotowner->addopcion('OK','Ok');
	$combotowner->addopcion('OS','A reparar');
	
	return $combotowner;
}

sub ArmoComboComprobantes {
	
	my $combotipo= Std::ComboOpciones->new('t_comp',''); 
		
	$combotipo->addopcion('FAC','Factura');
	$combotipo->addopcion('N/C','Notas de Crédito');
	$combotipo->addopcion('N/D','Notas de Débito');
	$combotipo->addopcion('REC','Recibo');
	$combotipo->addopcion('OPF','Orden de Pago de Fondos');
	$combotipo->addopcion('O/P','Orden de Pago');

	return $combotipo;
}

1;
