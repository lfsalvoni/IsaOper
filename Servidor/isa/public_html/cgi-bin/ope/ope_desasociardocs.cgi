#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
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
use Ope::Config;
use Ope::Operacion;
use Ope::Cliente;
use Ope::Documento;
use Std::HTMLObject;
use Tango::Factura;
use Tango::NC;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="desasociardocs";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_operacion_input	= $param->getparam("id");
my $id_parada_input		= $param->getparam("parada");
my $id_linea_input		= $param->getparam("linea");
my $tipo_comprobante	= $param->getparam("tcomp");
my $tipo_imagen			= $param->getparam("timg");
my $action				= $param->getparam("action");

# if (!($action))
	# {$action = "add";}

$Std::Config::debugging_digikol->ShowOnDebug('Accion  -> ' . $action);	
# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();
my $txt_errores = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);

&PresentoPantalla($action, $txt_errores);
	
exit 1;



sub PresentoPantalla{
	my $action 			= shift;
	my $txt_errores 	= shift;
	my $p_listado		= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";
	# -- --------------------------------------
	# --  Cargo objetos
	# -- --------------------------------------
	
		
	my $camposform;
		
	if ($action eq "desasociar_doc")
		{			
		    
			my $tempform = Std::Template->new();
			my $validaciones="";
			
			$tempform->setruta($Ope::Config::formadesasocdocumentos);
			$tempform->setheaderhtml(0);
			
			$camposform->{'txt_errores'}	= "";	
			$camposform->{'tit_sucursal'} = 'Sucursal: ';
			
			my $v_combo_sucursal		= &armocombosucursal($usuario->getSucursalUsuario());			
			$camposform->{'id_sucursal'}    		= $v_combo_sucursal->gethtml();
			
			$camposform->{'tit_imagen'} = 'Codigo imagen: ';
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','id_imagen');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='13';
			$atributos->{'maxlength'}='13';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'id_imagen'}	= $campoaux->gethtml();
			
			$camposform->{'tabla'}	= "";
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Desasociar');
			my $b_volver = "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			$camposform->{'boton'} 	= $campoaux->gethtml() . '	' .  $b_volver;
			
			$camposform->{'action_form'}	= $Ope::Config::cgidesasociardocs . '?action=borrar_doc';
		
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
				
		} elsif ($action eq "borrar_doc")
		{			
		    
			my $tempform = Std::Template->new();
			my $validaciones="";
			
			$tempform->setruta($Ope::Config::formadesasocdocumentos);
			$tempform->setheaderhtml(0);
			
			$camposform->{'tit_imagen'} = "";
			$camposform->{'tit_sucursal'} = "";
			my $documentoaux 	= Ope::Documento->new($conexionbd->conexion());
			$documentoaux->setProperty('id_imagen', $forminput->getfield('id_imagen'));						
			my $b_volver = "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			# Verifico haber que la imagen ya no haya sido grabada.	
			 if ( $documentoaux->existeImagen() )
			{
				$documentoaux 	= Ope::Documento->new($conexionbd->conexion(),
										'',
										$forminput->getfield('id_imagen'));
				$Std::Config::debugging_digikol->ShowOnDebug('Tipo imagen ' . 
				$documentoaux->getProperty('tipo_imagen') .  " <br>");
				
				if ( $forminput->getfield('id_sucursal') == $documentoaux->getProperty('id_sucursal'))
				{
					$camposform->{'tit_sucursal'} = "Sucursal:";			
					$camposform->{'id_sucursal'}  = $documentoaux->getProperty('nombre_sucursal');			
				
					#==== Campo id_sucursal Oculto
					my $tag_suc = Std::HTMLObject->new();	
					$tag_suc->setproperty('tipo','hidden');
					$tag_suc->setproperty('name','h_id_sucursal');
					$tag_suc->setproperty('value',$documentoaux->getProperty('id_sucursal'));
					my $atributos=undef;
					$tag_suc->setproperty('atributos',$atributos);
					
					#==== Campo tipocomp Oculto
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','hidden');
					$tag->setproperty('name','id_imagen');
					$tag->setproperty('value',$documentoaux->getProperty('id_imagen'));
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$camposform->{'id_imagen'} = $tag->gethtml() . " " . 
												$tag_suc->gethtml();
					
					($camposform->{'tabla'}, $validaciones ) = $documentoaux->GetTablaDocumentos( '', 'FULL');
					$Std::Config::debugging_digikol->ShowOnDebug("Vuelvo a desasociar... <br>");				
					my $campoaux = Std::HTMLObject->new();	
					$campoaux->setproperty('tipo','submit');
					$campoaux->setproperty('name','boton');
					$campoaux->setproperty('value','Desasociar');
					
					$camposform->{'boton'} 	= $campoaux->gethtml() . '	' .  $b_volver;
				
					$camposform->{'action_form'}	= $Ope::Config::cgidesasociardocs . '?action=delete_doc';
					$Std::Config::debugging_digikol->ShowOnDebug('Tipo imagen 2 ' .  $documentoaux->getProperty('tipo_imagen') .  " <br>");
					# my $campoaux = Std::HTMLObject->new();
					# $camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
				} else {
					$camposform->{'id_sucursal'} 	= "";
					$camposform->{'tabla'}			= "";
					$camposform->{'id_imagen'}		= "";
					$camposform->{'boton'} 	= $b_volver;
					$txt_errores ="<br> La imagen es de otra sucursal - Corregir selección... <br>";
					
				}	
			}else{	
					$camposform->{'id_sucursal'} 	= "";
					$camposform->{'tabla'}			= "";
					$camposform->{'id_imagen'}		= "";
					$camposform->{'boton'} 	= $b_volver;
					$txt_errores ="<br> La imagen no pudo ser desasociada porque no existe... <br>";
					
			}
			
			$camposform->{'txt_errores'}	= $txt_errores;	
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();		
					
		}elsif ($action eq "delete_doc")
		{			
		
				$Std::Config::debugging_digikol->ShowOnDebug('Imagen ' .  
							$forminput->getfield('id_imagen') .  " <br>");
				$Std::Config::debugging_digikol->ShowOnDebug('Sucursal ' .  
							$forminput->getfield('h_id_sucursal') .  " <br>");			
				my $documentoaux 	= Ope::Documento->new($conexionbd->conexion(),
									$forminput->getfield('h_id_sucursal'),
									$forminput->getfield('id_imagen'));
		  		$txt_errores.=$documentoaux->borrarImagen();
				if ( $txt_errores )
				{
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al querer borrar al imagen:<br><br>" . $txt_errores;
					$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgilisoperaciones . "\">Click Aquí</a>";
				}else{	
				
					# Modifico el log de registro de comprobantes.
					if ( $documentoaux->getProperty('tipo_imagen') eq 'COMPROBANTE' )
					{
						$txt_errores.= &actualizoLogComprobantes($documentoaux);
					}	
					$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Imagen  " . $documentoaux->getProperty('id_imagen') . " borrada !! <br><br>" ;
					$pantalla .= "<br><br>Para ir a la pantalla de consulta de la operacion <a href=\"" . $Ope::Config::cgilisoperaciones . "\">Click Aquí</a>";
				}			
		}else
		{ $pantalla = "Acción Inválida";}
	
	 #===== ARMO PANTALLA

	 my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
    $mensaje->setusuario($usuario);
   	$mensaje->settitulo('Desasociar Imagenes');
   	$mensaje->setcuerpo($pantalla);
   	$mensaje->mostrar();
    
  return 1;
}
			
sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;

	my $txt_errores="";
	
	if ($nextaction eq "alta")
		{
		 $nextaction = 'alta';
		 return $action, $txt_errores;
		}

   return $nextaction, $txt_errores;
}

sub armocombosucursal() { 
	my $sucur_def = shift;
	#====================================================================================
	# Traigo Operaciones que estén Nominadas, Con Ordenes de Compra Emitidas o Abiertas.
	#====================================================================================
	my $queryst ="";
	$queryst.=" SELECT * ";
	$queryst.=" FROM isa_sucursales ";
	if ($sucur_def == '7')
	{
		$queryst.=" WHERE id_sucursal in ('7','8','10')";
	}
	
	my $queryoperacion	= Std::Query->new($conexionbd->conexion());
	$queryoperacion->querymultiple($queryst);
	my $arreglooperacion	= $queryoperacion->getfilas();
	my $cantoperacion   	= $queryoperacion->getcantfilas();


	my $combotipo= Std::ComboOpciones->new('id_sucursal', '', '');

	##$combotipo->addopcion('','');
    for (my $x_operacion=0; $x_operacion<$cantoperacion; $x_operacion++)

	 {
		$combotipo->addopcion($arreglooperacion->[$x_operacion]{'id_sucursal'}, 
							$arreglooperacion->[$x_operacion]{'nombre_sucursal'} );
	 }

	return $combotipo;
}

sub actualizoLogComprobantes(){
	
	my $documentoaux	= shift;
	
	my $queryst="";
	my $query	= Std::Query->new($documentoaux->{'CONEXION'});		
	$query->inittran(); 
	my $result = "";

	$queryst.="UPDATE isa_log_comprobantes_tango SET estado = 'INACTIVO' ";
	$queryst.=" WHERE t_comp 	= '" . $documentoaux->getProperty('t_comp') . "' ";
	$queryst.=" AND n_comp 		= '" . $documentoaux->getProperty('n_comp') . "' ";
	$queryst.=" AND cod_provee 	= '" . $documentoaux->getProperty('cod_provee') . "' ";
	$queryst.=" AND id_sucursal = '" . $documentoaux->getProperty('id_sucursal') . "' ";
	$Std::Config::debugging_digikol->ShowOnDebug('Actualizo log !!!!! : ' . $queryst . " --- "  . '<br>');
	$result = $query->ejecutatran($queryst);
		
	if ( $result eq "" ) 
	{
			$query->committran(); 
	}	
	return $result;
	
}	
