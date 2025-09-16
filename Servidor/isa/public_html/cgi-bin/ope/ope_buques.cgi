#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal - ABM DE BUQUES
# Release : Alvaro Lazaro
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
use Ope::Config;
use Ope::Operacion;
use Ope::Prestador;
use Ope::Certificado;
use Ope::Buque;
use Std::HTMLObject;
use Seg::ABM;
use Spreadsheet::WriteExcel;
use MIME::QuotedPrint;
use Excel::Writer::XLSX;
use MIME::Base64;


my $conexionbd = Std::BD->conecto();

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $grupo_usu	 = $usuario->getGrupoUsuario();	

my $id_programa="abm-buques";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------

my $param 					= Std::Parametros->new();
my $id_buque_input			= $param->getparam("id_buque");
my $action					= $param->getparam("action");
my $tipo_input				= $param->getparam("tipo");
## Agrego parametro para saber si viene de un abm en particular lfs
my $vienede					= $param->getparam("vienede");

if (!($action))
	{$action = "select";}

my $forminput	= Std::Forms->new();
if ($forminput->getfield('id_buque'))
	{$id_buque_input = $forminput->getfield('id_buque');}

my $arreglobuques ;
my $cantbuques = 0;

my $txt_errores = "";

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action, $grupo_usu);

&PresentoPantalla($action, $txt_errores);

exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;

	#===== ARMO FORMULARIO
	my $pantalla = "";
			
	#==== Si corresponde segun el grupo de usuario, pongo el asterisco de obligatorio
	my $asterisco_grp_usu;
	
	if ($grupo_usu eq 'dis' or $grupo_usu eq 'admdis' or $grupo_usu eq 'adm'){
		$asterisco_grp_usu 	= '(*)';
	}else{
		$asterisco_grp_usu 	= '';	
	}

	if ( $action eq "select")
	{
	
			my $tempform = Std::Template->new();
			$tempform->setruta($Seg::Config::baseabmgenerico);
			$tempform->setheaderhtml(0);
			
			my $buque_aux = Ope::Buque->new($conexionbd->conexion());

			my $camposform;
			my $validaciones="";
			my $txt_errores = "";
		
			$camposform->{'botonera'}= $buque_aux->getBotonera($permisos, 'INICIAL');
			$camposform->{'detalle_template'}= 'Por favor, Seleccione una opcion para continuar';
			$camposform->{'txt_errores'}	= $txt_errores;
			
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
	
	}elsif($action eq "alta")
		{
			my $tempform = Std::Template->new();

			$tempform->setruta($Ope::Config::formbuquesaddedit);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";

			my $buque_aux = Ope::Buque->new($conexionbd->conexion());
			
			$camposform->{'asterisco_grp_usu'} 	= $asterisco_grp_usu ;
            #==== Campo IMO
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','imo');
			$campoaux->setproperty('value',$forminput->getfield('imo'));
			my $atributos=undef;
			$atributos->{'size'}='8';
			$atributos->{'maxlength'}='7';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','naturalcero');
			$campoaux->setproperty('nulos','N');
			$camposform->{'imo'}  =  $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();	
					
			#==== Campo nombre del barco
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nombre');
			$campoaux->setproperty('value',$forminput->getfield('nombre'));
			my $atributos=undef;
			$atributos->{'size'}='30';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','N');
			$camposform->{'nombre'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

            #==== Campo eslora
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','eslora');
			$campoaux->setproperty('value',$forminput->getfield('eslora'));
			my $atributos=undef;
			$atributos->{'size'}='7';
			$atributos->{'maxlength'}='6';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'eslora'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

             #==== Campo manga
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','manga');
			$campoaux->setproperty('value',$forminput->getfield('manga'));
			my $atributos=undef;
			$atributos->{'size'}='6';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'manga'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

             #==== Campo puntal
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','puntal');
			$campoaux->setproperty('value',$forminput->getfield('puntal'));
			my $atributos=undef;
			$atributos->{'size'}='6';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','N');
			$campoaux->setproperty('validacion','decimal');
			$camposform->{'puntal'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo tipo de medida del calado
			my $campoaux = Std::HTMLObject->new();
			my $v_combo_um	= &armocomboUMedidaDraft('medida', '');
			$camposform->{'medida'}	= $v_combo_um->gethtml();
			$camposform->{'TIT_MEDIDA_CALADO'} ='';

			#==== Campo calado
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','calado');
			$campoaux->setproperty('value',$forminput->getfield('calado'));
			my $atributos=undef;
			$atributos->{'size'}='6';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'calado'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

            #==== Campo tonel de registro neto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','tonel');
			$campoaux->setproperty('value',$forminput->getfield('tonel'));
			my $atributos=undef;
			$atributos->{'size'}='8';
			$atributos->{'maxlength'}='7';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','naturalcero');
			$campoaux->setproperty('nulos','N');
			$camposform->{'tonel'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

            #==== Campo tonel de registro bruto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','tonel_bruto');
			$campoaux->setproperty('value',$forminput->getfield('tonel_bruto'));
			my $atributos=undef;
			$atributos->{'size'}='8';
			$atributos->{'maxlength'}='7';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','naturalcero');
			$campoaux->setproperty('nulos','N');
			$camposform->{'tonel_bruto'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
	        #==== Campo bandera
			my $v_bandera	= Std::ComboTabla->new($conexionbd->conexion(),'bandera', 'isa_paises' , 'id_pais' , 'nombre', $forminput->getfield('bandera'));
			$camposform->{'bandera'}= $v_bandera->gethtml('Y');

            #==== Campo tipo de buque
			my $v_tipo_buque			= &armocomboTipoBuque('tipo_buque', $forminput->getfield('tipo_buque'));
			$camposform->{'tipo_buque'}	= $v_tipo_buque->gethtml('Y');


            #==== Campo dwt
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','dwt');
			$campoaux->setproperty('value',$forminput->getfield('dwt'));
			my $atributos=undef;
			$atributos->{'size'}='8';
			$atributos->{'maxlength'}='7';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','naturalcero');
			$campoaux->setproperty('nulos','N');
			$camposform->{'dwt'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo id_estado
			my $v_id_estado	= &ArmoComboEstado('id_estado', 'OK');
			$camposform->{'id_estado'}= $v_id_estado->gethtml('N');

            #==== Campo Cargo holds
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','cargo_holds');
			$campoaux->setproperty('value',$forminput->getfield('cargo_holds'));
			my $atributos=undef;
			$atributos->{'size'}='8';
			$atributos->{'maxlength'}='2';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','natural');
			$camposform->{'cargo_holds'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
            #==== Campo Call sign
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','call_sign');
			$campoaux->setproperty('value',$forminput->getfield('call_sign'));
			my $atributos=undef;
			$atributos->{'size'}='8';
			$atributos->{'maxlength'}='7';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'call_sign'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();
			
			#==== Campo salida oculto y vacio
			$camposform->{'salida'} 	='';
			$camposform->{'TIT_SALIDA'} ='';

			$camposform->{'txt_errores'}	= $txt_errores;
			
			## Si viene del abm de cotizaciones, no muestro botonera porque es un popup lfs
			if ($vienede eq "cotizacion"){
				$camposform->{'txt_botonera'}	= "";
			}else{
				$camposform->{'txt_botonera'}	= $buque_aux->getBotonera($permisos, 'INICIAL');
			}
			

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Guardar');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			my $tipo_popup = "";

			if ($tipo_input eq "popup"){
				$tipo_popup = "&tipo=popup";
			}
			if ($vienede eq "cotizacion"){
				$vienede = "&vienede=cotizacion";
			}			
			
			$camposform->{'action_form'}	= $Ope::Config::cgibuques . "?action=guardar" .$tipo_popup.$vienede;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "guardar")
		{
			#Grabo el buque
			my $buque_aux	= Ope::Buque->new($conexionbd->conexion());

			#==== Calculo calado si la medida elegida es Metros
			my $calado = $forminput->getfield('calado');
			
			if ( $forminput->getfield('medida') eq 'M')
			{
				$calado = $calado * 3.28084;	
			}

			my $nombre = $forminput->getfield('nombre');
			$nombre =~ tr/[a-z]/[A-Z]/;
		
			$buque_aux->setProperty('imo',              	 $forminput->getfield('imo'));
			$buque_aux->setProperty('nombre',		         $nombre);	
			$buque_aux->setProperty('eslora',    	    	 $forminput->getfield('eslora'));
			$buque_aux->setProperty('manga', 		    	 $forminput->getfield('manga'));
			$buque_aux->setProperty('puntal',   			 $forminput->getfield('puntal'));
			$buque_aux->setProperty('coeficiente_fiscal',    $forminput->getfield('coeficiente_fiscal'));
			$buque_aux->setProperty('calado',       		 $calado);
			$buque_aux->setProperty('tonel',     			 $forminput->getfield('tonel'));
			$buque_aux->setProperty('tonel_bruto',           $forminput->getfield('tonel_bruto'));
			$buque_aux->setProperty('bandera',           	 $forminput->getfield('bandera'));
			$buque_aux->setProperty('tipo_buque',         	 $forminput->getfield('tipo_buque'));
			$buque_aux->setProperty('size',          	 	 $forminput->getfield('size'));
			$buque_aux->setProperty('dwt',          	 	 $forminput->getfield('dwt'));
			$buque_aux->setProperty('id_estado',      	 	 $forminput->getfield('id_estado'));
			$buque_aux->setProperty('cargo_holds',      	 $forminput->getfield('cargo_holds'));
			$buque_aux->setProperty('call_sign',      	 	 $forminput->getfield('call_sign'));
			$buque_aux->setProperty('id_usuario',      	 	 $usuario->getProperty('id_usuario'));
			
        
			my $errores="";
			my $buque_exist	= Ope::Buque->new($conexionbd->conexion());

			$errores.=$buque_aux->graboBuque();

			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la generaci�n del buque:<br><br>" . $errores . "<br>" ;
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
				
				}
			else
				{
				## Si viene del abm de cotizaciones, cierro popup y actualizo el combo del abm cotizaciones lfs
					if ($vienede eq "cotizacion"){
					
						my $campotipobuque;
						my $v_tipo_buque	= Std::ComboTabla->new($conexionbd->conexion(),'tipo_buque', 'isa_tipo_buques' , 'id_tipo_buque' , 'descripcion', $buque_aux->getProperty('tipo_buque'),'','');
						
						$campotipobuque->{'tipo_buque'}= $v_tipo_buque->gethtml('', 'consulta');
						
						$pantalla = "<script type='text/javascript'>
						window.opener.updateComboBuque('".$buque_aux->getProperty('id_buque')."', '".$buque_aux->getProperty('nombre')." ( ".$buque_aux->getProperty('dwt')." ) - ".$campotipobuque->{'tipo_buque'}."');
						window.close();
						</script>";
						
					}else{				
					$pantalla = "El buque se ha generado con exito.<br><br>Para visualizarlo <a href=\"" . $Ope::Config::cgibuques .
																	"?action=view&imo=" . $buque_aux->getProperty('imo') .  
																	"&id_buque=" . $buque_aux->getProperty('id_buque') . "\">Click Aqui</a>";
					}
				}
		}
	elsif ($action eq "actualizar")
		{
			#Actualizo Buque

			#==== Calculo calado si la medida elegida es Metros
			my $calado = $forminput->getfield('calado');
			
			if ( $forminput->getfield('medida') eq 'M')
			{
				$calado = $calado * 3.28084;	
			}

			my $nombre = $forminput->getfield('nombre');
			$nombre =~ tr/[a-z]/[A-Z]/;

			my $buque_aux	= Ope::Buque->new($conexionbd->conexion());
			$buque_aux->setProperty('id_buque',				$id_buque_input);
			$buque_aux->setProperty('nombre',		 		$nombre);
			$buque_aux->setProperty('eslora',		 		$forminput->getfield('eslora'));
			$buque_aux->setProperty('manga',			 	$forminput->getfield('manga'));
			$buque_aux->setProperty('puntal',			 	$forminput->getfield('puntal'));
			$buque_aux->setProperty('calado',		 		$calado);
			$buque_aux->setProperty('tonel',			 	$forminput->getfield('tonel'));
			$buque_aux->setProperty('tonel_bruto',  		$forminput->getfield('tonel_bruto'));
			$buque_aux->setProperty('bandera',		 		$forminput->getfield('bandera'));
			$buque_aux->setProperty('tipo_buque',		 	$forminput->getfield('tipo_buque'));
			$buque_aux->setProperty('id_estado',		 	$forminput->getfield('id_estado'));
			$buque_aux->setProperty('dwt',		 	 		$forminput->getfield('dwt'));
			$buque_aux->setProperty('coeficiente_fiscal',	$forminput->getfield('coeficiente_fiscal'));
			$buque_aux->setProperty('size',		 			$forminput->getfield('size'));
			$buque_aux->setProperty('imo',		 			$forminput->getfield('imo'));
			$buque_aux->setProperty('cargo_holds',      	$forminput->getfield('cargo_holds'));
			$buque_aux->setProperty('call_sign',      	 	$forminput->getfield('call_sign'));
			$buque_aux->setProperty('id_usuario',      	 	$usuario->getProperty('id_usuario'));
			



			my $errores="";
			$errores.=$buque_aux->actualizoBuque();
			
			$Std::Config::debugging_digikol->ShowOnDebug('Update isa_buques : x' . $errores . 'x  <br>'); 
			
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la modificacion del buque:<br><br>" . $errores;
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
				
				}
			else
				{$pantalla = "El buque se ha actualizado con exito.<br><br>Para visualizarlo <a href=\"" . $Ope::Config::cgibuques .
																"?action=view&imo=" . $buque_aux->getProperty('imo') .  
																"&id_buque=" . $buque_aux->getProperty('id_buque') . "\">Click Aqui</a>";}
		}
	elsif ($action eq "view")
		{
		
			my $buque_aux = Ope::Buque->new($conexionbd->conexion(), $id_buque_input);
			
			my $tempform = Std::Template->new();

			$tempform->setruta($Ope::Config::formbuquesview);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";
			
            #==== Campo imo
			$camposform->{'imo'} 	= $buque_aux->getProperty('imo');

            #==== Campo nombre del buque
			$camposform->{'nombre'} 	= $buque_aux->getProperty('nombre');

            #==== Campo eslora
			$camposform->{'eslora'} 	= $buque_aux->getProperty('eslora');

            #==== Campo manga
			$camposform->{'manga'}  	= $buque_aux->getProperty('manga');

            #==== Campo puntal
			$camposform->{'puntal'} 	= $buque_aux->getProperty('puntal');

			#==== Campo coeficiente fiscal
			$camposform->{'coeficiente_fiscal'} 	='';
			$camposform->{'TIT_COEFICIENTE_FISCAL'} ='Coeficiente fiscal:';
			$camposform->{'coeficiente_fiscal'} 	= $buque_aux->getProperty('coeficiente_fiscal');

			#==== Campo coeficiente fiscal hasta
			$camposform->{'coeficiente_fiscal_hasta'} 	='';
			$camposform->{'TIT_COEFICIENTE_FISCAL_HASTA'} ='';


			#==== Campo MEDIDA
			$camposform->{'medida'} 	='';
			$camposform->{'TIT_MEDIDA_CALADO'} ='';

            #==== Campo calado maximo
            $camposform->{'calado'} 	= $buque_aux->getProperty('calado');
            
            #==== Campo tonel de registro neto
			$camposform->{'tonel'}  	= $buque_aux->getProperty('tonel');

            #==== Campo tonel de registro bruto
			$camposform->{'tonel_bruto'}    = $buque_aux->getProperty('tonel_bruto');

            #==== Campo bandera
			my $v_bandera	= Std::ComboTabla->new($conexionbd->conexion(),'bandera', 'isa_paises' , 'id_pais' , 'nombre', $buque_aux->getProperty('bandera'),'','');
			$camposform->{'bandera'}= $v_bandera->gethtml('', 'consulta');

             #==== Campo tipo de buque
			my $v_tipo_buque	= Std::ComboTabla->new($conexionbd->conexion(),'tipo_buque', 'isa_tipo_buques' , 'id_tipo_buque' , 'descripcion', $buque_aux->getProperty('tipo_buque'),'','');
			$camposform->{'tipo_buque'}= $v_tipo_buque->gethtml('', 'consulta');

			#==== Campo size
			$camposform->{'TIT_SIZE'} ='Size:';
			my $v_size	= Std::ComboTabla->new($conexionbd->conexion(),'size', 'isa_param_buques' , 'id_size' , 'descripcion', $buque_aux->getProperty('size'),'','');
			$camposform->{'size'}= $v_size->gethtml('', 'consulta');

            #==== Campo DWT 
            $camposform->{'dwt'} 	= $buque_aux->getProperty('dwt');

            #==== Campo id_estado
			my $v_id_estado	= &ArmoComboEstado('id_estado', $buque_aux->getProperty('id_estado'));
			$camposform->{'id_estado'}= $v_id_estado->getdescripcion($buque_aux->getProperty('id_estado'));

			
            #==== Campo cargo holds (bodegas)
			$camposform->{'cargo_holds'}    = $buque_aux->getProperty('cargo_holds');

            #==== Campo call sign
			$camposform->{'call_sign'}    	= $buque_aux->getProperty('call_sign');

			my $arreglocertificados ;
			my $cantcertificados = 0;
			
			my $certificado_aux = Ope::Certificado->new($conexionbd->conexion());

			($camposform->{'tabla_certificados'}) = $certificado_aux->getTablaCertificados($arreglocertificados, $cantcertificados, $id_buque_input);
			
			#==== Campo salida oculto y vacio
			$camposform->{'salida'} 	='';
			$camposform->{'TIT_SALIDA'} ='';		
		
			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'boton'}	= '';
			$camposform->{'txt_botonera'}	= $buque_aux->getBotonera($permisos, 'FULL');
			$camposform->{'script_combos'}	= '';

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();

	}
	elsif($action eq "consulta")
		{
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formbuquesconsulta);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			my $buque_aux = Ope::Buque->new($conexionbd->conexion());

			#==== Imo
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','imo');
			$campoaux->setproperty('value','');
			$campoaux->setproperty('validacion','natural');
			$campoaux->setproperty('nulos','S');
			my $atributos=undef;
			$atributos->{'size'}='8';
			$atributos->{'maxlength'}='7';
			$campoaux->setproperty('atributos',$atributos);
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'imo'}	= $campoaux->gethtml();

			#==== Nombre
			my $v_combo_buques 				= &ArmoComboBuques($usuario->getSucursalUsuario());
			$camposform->{'nombre'}			= "<div class=\"ui-widget\" >"  . 
												$v_combo_buques->gethtml('Y', '', 'value', 'asc') . 
												  "</div>" ;

			#==== Eslora
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','eslora');
			$campoaux->setproperty('value','');
			$campoaux->setproperty('nulos','S');
			my $atributos=undef;
			$atributos->{'size'}='6';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'eslora'}	= $campoaux->gethtml();

			#==== Manga
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','manga');
			$campoaux->setproperty('value','');
			$campoaux->setproperty('nulos','S');
			my $atributos=undef;
			$atributos->{'size'}='6';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'manga'}	= $campoaux->gethtml();

			#==== Puntal
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','puntal');
			$campoaux->setproperty('value','');
			$campoaux->setproperty('nulos','S');
			my $atributos=undef;
			$atributos->{'size'}='6';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'puntal'}	= $campoaux->gethtml();

			#==== Coeficiente fiscal desde
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','coeficiente_fiscal');
			$campoaux->setproperty('value','');
			$campoaux->setproperty('validacion','natural');
			$campoaux->setproperty('nulos','S');
			my $atributos=undef;
			$atributos->{'size'}='6';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'coeficiente_fiscal'}	= $campoaux->gethtml();
			$camposform->{'TIT_COEFICIENTE_FISCAL'} ='Coeficiente fiscal desde:';
			
			#==== Coeficiente fiscal hasta
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','coeficiente_fiscal_hasta');
			$campoaux->setproperty('value','');
			$campoaux->setproperty('validacion','natural');
			$campoaux->setproperty('nulos','S');
			my $atributos=undef;
			$atributos->{'size'}='6';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'coeficiente_fiscal_hasta'}	= $campoaux->gethtml();
			$camposform->{'TIT_COEFICIENTE_FISCAL_HASTA'} ='Coeficiente fiscal hasta:';

			#==== Campo MEDIDA
			$camposform->{'medida'} 	='';
			$camposform->{'TIT_MEDIDA_CALADO'} ='';

			#==== Calado
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','calado');
			$campoaux->setproperty('value','');
			$campoaux->setproperty('nulos','S');
			my $atributos=undef;
			$atributos->{'size'}='4';
			$atributos->{'maxlength'}='2';
			$campoaux->setproperty('atributos',$atributos);
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'calado'}	= $campoaux->gethtml();

			#==== Tonel neto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','tonel');
			$campoaux->setproperty('value','');
			$campoaux->setproperty('nulos','S');
			my $atributos=undef;
			$atributos->{'size'}='8';
			$atributos->{'maxlength'}='7';
			$campoaux->setproperty('atributos',$atributos);
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'tonel'}	= $campoaux->gethtml();

			#==== Tonel bruto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','tonel_bruto');
			$campoaux->setproperty('value','');
			$campoaux->setproperty('nulos','S');
			my $atributos=undef;
			$atributos->{'size'}='8';
			$atributos->{'maxlength'}='7';
			$campoaux->setproperty('atributos',$atributos);
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'tonel_bruto'}	= $campoaux->gethtml();

			#==== Bandera
			my $v_combo_bandera 		= Std::ComboTabla->new($conexionbd->conexion(),'bandera', 'isa_paises' , 'id_pais', 'nombre', $forminput->getfield('bandera'),'','');
			$camposform->{'bandera'}	= $v_combo_bandera->gethtml('Y');

			#==== Tipo buque
			if ( $usuario->getSucursalUsuario() eq '7'){
				my $v_combo_tipo 		= Std::ComboTabla->new($conexionbd->conexion(),'tipo_buque', 'isa_tipo_buques' , 
														'id_tipo_buque', 'descripcion', 'CRUISE','CRUISE','', 'Y');
				$camposform->{'tipo_buque'}	= 'CRUISE';
			}else{
				my $v_combo_tipo 		= Std::ComboTabla->new($conexionbd->conexion(),'tipo_buque', 'isa_tipo_buques' , 'id_tipo_buque', 'descripcion', $forminput->getfield('tipo_buque'),'','');
				$camposform->{'tipo_buque'}	= $v_combo_tipo->gethtml('Y');
			}


			#==== Campo Size
			my $v_size	= Std::ComboTabla->new($conexionbd->conexion(),'size', 'isa_param_buques' , 'id_size' , 'descripcion', $buque_aux->getProperty('bandera'),'Y','Y','','Y');
			$camposform->{'size'}= $v_size->gethtml('Y');
			$camposform->{'TIT_SIZE'} ='Size:';
								
			#==== DWT
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','dwt');
			$campoaux->setproperty('value','');
			$campoaux->setproperty('nulos','S');
			my $atributos=undef;
			$atributos->{'size'}='8';
			$atributos->{'maxlength'}='7';
			$campoaux->setproperty('atributos',$atributos);
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'dwt'}	= $campoaux->gethtml();

			#==== Estado
			my $v_combo_estados 	= &ArmoComboEstado('id_estado', 'OK', $forminput->getfield('id_estado'));
			$camposform->{'id_estado'}        = $v_combo_estados->gethtml('N');

			#==== Cargo holds
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','cargo_holds');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='8';
			$atributos->{'maxlength'}='2';
			$campoaux->setproperty('atributos',$atributos);
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'cargo_holds'}	= $campoaux->gethtml();
			
			#==== Call signs
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','call_sign');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='20';
			$atributos->{'maxlength'}='20';
			$campoaux->setproperty('atributos',$atributos);
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'call_sign'}	= $campoaux->gethtml();

			#==== Salida
			my $v_combo_salida		= &armocombosalida('salida',    $forminput->getfield('salida'));
			$camposform->{'salida'}    		= $v_combo_salida->gethtml();
			$camposform->{'TIT_SALIDA'} ='Salida:';
			
			
			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'txt_botonera'}	= $buque_aux->getBotonera($permisos, 'INICIAL');	

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Buques');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgibuques . "?action=listar";
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
					
		}	
	elsif ($action eq "edit")
		{
			# Edito Buque
		
			my $buque_aux = Ope::Buque->new($conexionbd->conexion(), $id_buque_input);
			my $tempform = Std::Template->new();

			$tempform->setruta($Ope::Config::formbuquesaddedit);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";

			$camposform->{'asterisco_grp_usu'} 	= $asterisco_grp_usu ;
			$camposform->{'id_buque'}	= "(" . $buque_aux->getProperty('id_buque') . ") " . $buque_aux->getProperty('nombre');

			#==== Campo IMO
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','imo');
			$campoaux->setproperty('value',$buque_aux->getProperty('imo'));
			my $atributos=undef;
			$atributos->{'size'}='8';
			$atributos->{'maxlength'}='7';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','naturalcero');
			$campoaux->setproperty('nulos','N');
			$camposform->{'imo'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			 #==== Campo nombre del buque
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nombre');
			$campoaux->setproperty('value',$buque_aux->getProperty('nombre'));
			my $atributos=undef;
			$atributos->{'size'}='30';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','N');
			$camposform->{'nombre'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();	

			#==== Campo eslora
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','eslora');
			$campoaux->setproperty('value',$buque_aux->getProperty('eslora'));
			my $atributos=undef;
			$atributos->{'size'}='7';
			$atributos->{'maxlength'}='6';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'eslora'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo manga
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','manga');
			$campoaux->setproperty('value',$buque_aux->getProperty('manga'));
			my $atributos=undef;
			$atributos->{'size'}='6';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'manga'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo puntal
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','puntal');
			$campoaux->setproperty('value',$buque_aux->getProperty('puntal'));
			my $atributos=undef;
			$atributos->{'size'}='6';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'puntal'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo Calado maximo
			my $campoaux = Std::HTMLObject->new();	

			my $v_combo_um	= &armocomboUMedidaDraft('medida', '');
			$camposform->{'medida'}	= $v_combo_um->gethtml();
			$camposform->{'TIT_MEDIDA_CALADO'} ='';

			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','calado');
			$campoaux->setproperty('value',$buque_aux->getProperty('calado'));
			my $atributos=undef;
			$atributos->{'size'}='6';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$camposform->{'calado'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo tonel de registro neto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','tonel');
			$campoaux->setproperty('value',$buque_aux->getProperty('tonel'));
			my $atributos=undef;
			$atributos->{'size'}='8';
			$atributos->{'maxlength'}='7';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','naturalcero');
			$campoaux->setproperty('nulos','N');
			$camposform->{'tonel'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo tonel de registro bruto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','tonel_bruto');
			$campoaux->setproperty('value',$buque_aux->getProperty('tonel_bruto'));
			my $atributos=undef;
			$atributos->{'size'}='8';
			$atributos->{'maxlength'}='7';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','naturalcero');
			$campoaux->setproperty('nulos','N');
			$camposform->{'tonel_bruto'} 	= $campoaux->gethtml();
			$validaciones.= $campoaux->getvalidacionsubmit();

			#==== Campo bandera
			my $v_bandera	= Std::ComboTabla->new($conexionbd->conexion(),'bandera', 'isa_paises' , 'id_pais' , 'nombre', $buque_aux->getProperty('bandera'),'','');
			$camposform->{'bandera'}= $v_bandera->gethtml('N');

			#==== Campo tipo de buque
			my $v_tipo_buque			= &armocomboTipoBuque('tipo_buque', $buque_aux->getProperty('tipo_buque'));
			$camposform->{'tipo_buque'}	= $v_tipo_buque->gethtml('N');

			#==== Campo DWT
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','dwt');
			$campoaux->setproperty('value',$buque_aux->getProperty('dwt'));
			my $atributos=undef;
			$atributos->{'size'}='8';
			$atributos->{'maxlength'}='7';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','naturalcero');
			$camposform->{'dwt'} 	= $campoaux->gethtml();
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
	
			#==== Campo id_estado
			my $v_id_estado	= &ArmoComboEstado('id_estado', $buque_aux->getProperty('id_estado'));
			$camposform->{'id_estado'}= $v_id_estado->gethtml('N');

			#==== Cargo holds
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','cargo_holds');
			$campoaux->setproperty('value',$buque_aux->getProperty('cargo_holds'));
			my $atributos=undef;
			$atributos->{'size'}='8';
			$atributos->{'maxlength'}='2';
			$campoaux->setproperty('atributos',$atributos);
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'cargo_holds'}	= $campoaux->gethtml();
			
			#==== Call signs
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','call_sign');
			$campoaux->setproperty('value',$buque_aux->getProperty('call_sign'));
			my $atributos=undef;
			$atributos->{'size'}='20';
			$atributos->{'maxlength'}='20';
			$campoaux->setproperty('atributos',$atributos);
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'call_sign'}	= $campoaux->gethtml();


			#==== Campo salida
			$camposform->{'salida'} 	='';
			$camposform->{'TIT_SALIDA'} ='';
			
			
			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'txt_botonera'}	= $buque_aux->getBotonera($permisos, 'FULL');
			$camposform->{'script_combos'}	= ""; 
			

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Actualizar');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Ope::Config::cgibuques . "?action=actualizar&id_buque=" . $id_buque_input;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	
	elsif ($action eq "delete")
		{
			# Elimino Buque

			my $buque_aux = Ope::Buque->new($conexionbd->conexion(), $id_buque_input);

			my $errores="";
			$errores.=$buque_aux->borroBuque();
			
			$Std::Config::debugging_digikol->ShowOnDebug('Delete isa_buques : x' . $errores . 'x  <br>'); 
			
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al eliminar el buque:<br><br>" . $errores;
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
				
				}
			else
				{$pantalla = "El buque se ha borrado con exito.<br><br>Para continuar <a href=\"" . $Ope::Config::cgibuques .
																"?action=select\">Click Aqui</a>";}
		}
	elsif ($action eq "listar")
		{		
			# Listo Buque (Excel o Pantalla)

			my $buque_aux = Ope::Buque->new($conexionbd->conexion());
			($arreglobuques, $cantbuques) = $buque_aux->obtengoInfoBuque($forminput, $usuario->getSucursalUsuario());
		   
			my $resultado =&listoBuques($arreglobuques, $cantbuques, $forminput->getfield('salida'));

			#=== Arma listado en excel o por pantalla
			if ( $forminput->getfield('salida') eq 'EX'){
			 $pantalla= "Archivo Generado! Para verlo haga <a target=_blank href=\"" . $Ope::Config::dirarchivosexcel  . $resultado .  "\">Click Aqui</a>.";
			}else
			 {$pantalla=$resultado;}
		}
	elsif ($action eq "view_buque_popup")
		{

			my $tempform = Std::Template->new();
			my $buque_aux = Ope::Buque->new($conexionbd->conexion(), $id_buque_input);
			$tempform->setruta($Ope::Config::formbuquepopup);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			my $linkref		= "";


			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'txt_botonera'}	= $buque_aux->getBotoneraPopUp($permisos, 'INICIAL');
			

			my $tipo_buque = $buque_aux->getProperty('tipo_buque');
			my $bandera = $buque_aux->getProperty('bandera');
			my $size = $buque_aux->getProperty('size');
			my $query = Std::Query->new($conexionbd->conexion());

			#### Seteo el nombre de la bandera
			my $query_stmt  = "";
			$query_stmt   = "  SELECT nombre"; 
			$query_stmt   .= " FROM  isa_paises ";
			$query_stmt   .= " WHERE  id_pais = '" .  $bandera . "' ";
			my $bandera_rec = $query->queryrecord($query_stmt);
			my $bandera_nom = $bandera_rec->{'nombre'};

			#### Seteo el nombre del tipo de buque
			my $query_stmt  = "";
			$query_stmt   = "  SELECT descripcion"; 
			$query_stmt   .= " FROM  isa_tipo_buques ";
			$query_stmt   .= " WHERE  id_tipo_buque = '" . $tipo_buque . "' " ;
			my $tipo_rec = $query->queryrecord($query_stmt);
			my $tipo_nom = $tipo_rec->{'descripcion'};


			#### Seteo el nombre del Size
			my $query_stmt  = "";
			$query_stmt   = "  SELECT descripcion"; 
			$query_stmt   .= " FROM  isa_param_buques ";
			$query_stmt   .= " WHERE  id_size = '" . $size . " '" ;
			my $size_rec = $query->queryrecord($query_stmt);
			my $size_nom = $size_rec->{'descripcion'};
			
			$camposform->{'id_buque'}		= $buque_aux->getProperty('id_buque_op');
			$camposform->{'imo'}	= $buque_aux->getProperty('imo');
			$camposform->{'nombre_buque'}	= $buque_aux->getProperty('nombre');
			$camposform->{'dwt'}			= $buque_aux->getProperty('dwt');
			$camposform->{'eslora'}			= $buque_aux->getProperty('eslora');
			$camposform->{'manga'}			= $buque_aux->getProperty('manga');
			$camposform->{'puntal'}			= $buque_aux->getProperty('puntal');
			$camposform->{'coeficiente_fiscal'}			= $buque_aux->getProperty('coeficiente_fiscal');
			$camposform->{'cb_medida_tbn'}	= "";
			$camposform->{'calado'}			= $buque_aux->getProperty('calado');
			$camposform->{'tonel'}			= $buque_aux->getProperty('tonel');
			$camposform->{'tonel_bruto'}	= $buque_aux->getProperty('tonel_bruto');
			$camposform->{'bandera'}		= $bandera_nom;
			$camposform->{'tipo_buque'}		= $tipo_nom;
			$camposform->{'size'}			= $size_nom;
			$camposform->{'dwt'}			= $buque_aux->getProperty('dwt');
			$camposform->{'txt_errores'}	= "";
			$camposform->{'campos_hidden'}	= "";
			$camposform->{'cargo_holds'}	= $buque_aux->getProperty('cargo_holds');
			$camposform->{'call_sign'}		= $buque_aux->getProperty('call_sign');

			#==== Setea la tabla de certificados
			my $arreglocertificados ;
			my $cantcertificados = 0;

			my $certificado_aux = Ope::Certificado->new($conexionbd->conexion(),$buque_aux->getProperty('id_buque'));
						
			my $query = Std::Query->new($conexionbd->conexion());
			my $query_stmt  = "";
			$query_stmt   = "  SELECT distinct 'R' as tiene"; 
			$query_stmt   .= " FROM isa_buques_certificados";
			$query_stmt   .= " WHERE  id_buque = '" .  $buque_aux->getProperty('id_buque') . "' ";
			my $cert_rec = $query->queryrecord($query_stmt);
			my $cert = $cert_rec->{'tiene'};

			if ($cert eq 'R'){
				($camposform->{'tabla_certificados'}) = $certificado_aux->getTablaCertificados($arreglocertificados, $cantcertificados, $buque_aux->getProperty('id_buque'));
			}else{
				($camposform->{'tabla_certificados'}) = 'NO HAY CERTIFICADOS CARGADOS';
			}		
			
			$camposform->{'boton'}	= "<input type=\"button\" onclick=\"javascript:window.close()\" name=\"boton\" value=\"Cerrar\" class=\"botonform\">";
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "check_nombre_buque")
		{
			my $buque_aux = Ope::Buque->new($conexionbd->conexion());
			my $nombre = $param->getparam("nombre_input");
			my $buque_exist = $buque_aux->checkBuqueName($nombre);
			
			if ($buque_exist->{"id_buque"}){
				$pantalla = '<div id ="cuerpo">';
				$pantalla .= '<p>Atención: Ya existe un buque con un nombre similar al que está dando de alta:</p>';
				$pantalla .= '<table border="0" cellpadding="5">';
				$pantalla .= '			
					<tr> 
						<td class="celdatexto">Nombre:</td>
						<td colspan="4" class="celdatexto">'.$buque_exist->{"nombre"}.'</td>
					</tr>
					<br>
					<tr>
						<td class="celdatexto">Bandera:</td>
						<td colspan="4" class="celdatexto">'.$buque_exist->{"pais"}.' </td>
					</tr>
					<tr>
						<td class="celdatexto">Tipo de buque:</td>
						<td colspan="4" class="celdatexto">'.$buque_exist->{"tipo_buque"}.' </td>
					</tr>
					<tr>
						<td class="celdatexto">Eslora:</td>
						<td colspan="4" class="celdatexto">'.$buque_exist->{"eslora"}.' </td>
					</tr>
					<tr>
						<td class="celdatexto">Manga:</td>
						<td colspan="4" class="celdatexto">'.$buque_exist->{"manga"}.' </td>
					</tr>
					<tr>
						<td class="celdatexto">Puntal:</td>
						<td colspan="4" class="celdatexto">'.$buque_exist->{"puntal"}.' </td>
					</tr>
					<tr>
						<td class="celdatexto">Calado:</td>
						<td colspan="4" class="celdatexto">'.$buque_exist->{"calado"}.' </td>
					</tr>
					<tr>
						<td class="celdatexto">Coeficiente fiscal:</td>
						<td colspan="4" class="celdatexto">'.$buque_exist->{"coeficiente_fiscal"}.' </td>
					</tr>
					<tr>
						<td class="celdatexto">DWT:</td>
						<td colspan="4" class="celdatexto">'.$buque_exist->{"dwt"}.' </td>
					</tr>
					';
				$pantalla .= '</table>';
				$pantalla .= '<p>Si usted considera que este buque es el mismo que está intentando agregar, pero le faltan datos, <b><a href="/cgi-bin/ope/ope_buques.cgi?action=edit&id_buque='.$buque_exist->{"id_buque"}.'">puede cargarlos haciendo click aquí</a></b>.</p>';
				$pantalla .= '<p>Caso contrario, si el buque que está ingresando es realmente nuevo, ignore este mensaje.</p>';
				$pantalla .= '</div>';
			}
		}
		else
			 {$pantalla = "Acción Inválida";}

	   	#===== ARMO PANTALLA

	    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	    if ($tipo_input eq "popup")
			{$mensaje->settemplate($Std::Config::templatehelppopup);}

	    $mensaje->setusuario($usuario);
    	$mensaje->settitulo('ABM Buques');
    	$mensaje->setcuerpo($pantalla);
    	$mensaje->mostrar();

	return 1;
}

sub armocomboUMedidaDraft{
	my $tipo_carga	    = shift;
	my $tipo_selected 	= shift;
	
	if (!$tipo_selected)
		{$tipo_selected = "F";}
		
	my $combotipocarga= Std::ComboOpciones->new($tipo_carga,$tipo_selected);
	
	$combotipocarga->addopcion('F','Feets');
	$combotipocarga->addopcion('M','Metres');
	
	
	return $combotipocarga;
}
sub ArmoComboEstado {

	my $id_name			= shift;
	my $id_estado		= shift;
	

	
	my $combotipo= Std::ComboOpciones->new($id_name, $id_estado);
	$combotipo->addopcion('OK','Activo');
	$combotipo->addopcion('IN','Inactivo');
	
	
	return $combotipo;
}

sub armocombosalida{
	my $salida     	= shift;
	my $salida_selected 	= shift;
	
	if (!$salida_selected)
		{$salida_selected = "PT";}
		
	my $combosalida= Std::ComboOpciones->new($salida,$salida_selected);
	
	$combosalida->addopcion('PT'   ,'PANTALLA');
	$combosalida->addopcion('EX'  ,'EXCEL');
	
	return $combosalida;
}

sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;
	my $grupo_usu	 = shift;		

	my $buque_aux = Ope::Buque->new($conexionbd->conexion(), $id_buque_input);
	### Analizo si los campos son iguales para ver si el buque no esta ingresado..
	my $imo_exist="";
	$imo_exist = $buque_aux->existeImo($forminput, $id_buque_input);
	### Analizo el imo para la edicion
	my $imo="";
	$imo = $buque_aux->buscoImo($forminput);
	
	
	my $call_sign_exist="";

	if ($forminput->getfield('call_sign')){
		$call_sign_exist = $buque_aux->existeCallSign($forminput, $id_buque_input);
	}
				
	my $query = Std::Query->new($conexionbd->conexion());
	my $query_stmt  = "";
	$query_stmt   = "  SELECT id_clase as clase"; 
	$query_stmt   .= " FROM  isa_tipo_buques ";
	$query_stmt   .= " WHERE  id_tipo_buque = '" .  $forminput->getfield('tipo_buque') . "' ";
	my $clase_rec = $query->queryrecord($query_stmt);
	my $clase = $clase_rec->{'clase'};

	$Std::Config::debugging_digikol->ShowOnDebug('  clase ' . $clase .  '<br>');



	if ($nextaction eq "guardar")
		{
			### Analizo si los campos son iguales para ver si el buque no esta ingresado..
			my $buque_exist="";
			$buque_exist = $buque_aux->existeBuque($forminput, $id_buque_input);
			
			my $calado = $forminput->getfield('calado');
			if ( $forminput->getfield('medida') eq 'M')
				{$calado = $calado * 3.28084;}
			### Analizo el size para validar la carga o la edicion dependiendo la parametrizacion

			$buque_aux->setProperty('eslora',    	    	 $forminput->getfield('eslora'));
			$buque_aux->setProperty('manga', 		    	 $forminput->getfield('manga'));
			$buque_aux->setProperty('puntal',   			 $forminput->getfield('puntal'));
			$buque_aux->setProperty('calado',       		 $calado);
			$buque_aux->setProperty('tonel',     			 $forminput->getfield('tonel'));
			$buque_aux->setProperty('tonel_bruto',           $forminput->getfield('tonel_bruto'));
			$buque_aux->setProperty('dwt',          	 	 $forminput->getfield('dwt'));
			$buque_aux->setProperty('tipo_buque',         	 $forminput->getfield('tipo_buque'));			
			$buque_aux->setProperty('cargo_holds',         	 $forminput->getfield('cargo_holds'));			
			$buque_aux->setProperty('call_sign',         	 $forminput->getfield('call_sign'));			
			    
			my $size="";

			$size.=$buque_aux->buscoSize();

			if ($forminput->getfield('tipo_buque') ne 'CRU')
				{
					if ( $clase ne ""  && !($size)  )
					{
						$txt_errores .= "Revisar los datos ingresados, ya que no coinciden con la parametrizacion estandar de los buques.<br>\n";
						$nextaction =  'alta';	
					}
				}	
			if ($imo_exist  && $forminput->getfield('id_estado') eq "OK")
			{
				$txt_errores .= "El imo ingresado ya corresponde a un buque activo (".$imo_exist.").<br>\n";
				$nextaction	  = 'alta';	
			}
			if ($buque_exist && $forminput->getfield('id_estado') eq "OK")
			{
				$txt_errores .= "El buque ya se encuentra en la base de datos.<br>\n";
				$nextaction	  = 'alta';
			}
			 if (!($forminput->getfield('imo')))
		 	{
			 $txt_errores .= "Debe ingresar el IMO.<br>\n";
			 $nextaction = 'alta';
		 	}

			 if (!($forminput->getfield('nombre')))
		 	{
			 	$txt_errores .= "Debe ingresar un nombre.<br>\n";
			 	$nextaction = 'alta';
		 	}

			 if (!($forminput->getfield('eslora')))
		 	{
				 $txt_errores .= "Debe ingresar la eslora.<br>\n";
				 $nextaction = 'alta';
		 	}

			 if (!($forminput->getfield('manga')))
		 	{
				 $txt_errores .= "Debe ingresar la manga.<br>\n";
				 $nextaction = 'alta';
		 	}

			 if (!($forminput->getfield('puntal')))
		 	{
				 $txt_errores .= "Debe ingresar el puntal.<br>\n";
				 $nextaction = 'alta';
		 	}

			 if (!($forminput->getfield('calado')))
		 	{
				 $txt_errores .= "Debe ingresar el calado.<br>\n";
				 $nextaction = 'alta';
		 	}

			 if (!($forminput->getfield('tonel')))
		 	{
			 $txt_errores .= "Debe ingresar el tonel neto.<br>\n";
			 $nextaction = 'alta';
		 	}

			 if (!($forminput->getfield('tonel_bruto')))
		 	{
				 $txt_errores .= "Debe ingresar el tonel bruto.<br>\n";
				 $nextaction = 'alta';
		 	}

			 if (!($forminput->getfield('bandera')))
		 	{
				 $txt_errores .= "Debe ingresar la bandera.<br>\n";
				 $nextaction = 'alta';
		 	}

			 if (!($forminput->getfield('tipo_buque')))
		 	{
				 $txt_errores .= "Debe ingresar el tipo de buque.<br>\n";
				 $nextaction = 'alta';
		 	}
			 if (!($forminput->getfield('dwt')))
		 	{
				 $txt_errores .= "Debe ingresar el DWT.<br>\n";
				 $nextaction = 'alta';
		 	}
			 	 if (!($forminput->getfield('dwt')))
		 	{
				 $txt_errores .= "Debe ingresar el DWT.<br>\n";
				 $nextaction = 'alta';
		 	}
			 	 if (!($forminput->getfield('id_estado')))
		 	{
				 $txt_errores .= "Debe ingresar el estado.<br>\n";
				 $nextaction = 'alta';
			}
			
			if ($forminput->getfield('cargo_holds') <= 0 and $forminput->getfield('cargo_holds') ne ''){
				$txt_errores .= "La cantidad de cargo holds debe ser mayor a cero.<br>\n";
				$nextaction = 'alta';
			}
			
			##No puede haber dos call sign iguales 
			if ($call_sign_exist and $forminput->getfield('call_sign') and $forminput->getfield('id_estado') eq "OK")
			{
				$txt_errores .= "El call sign ingresado ya corresponde a un buque cargado en la base de datos.<br>\n";
				$nextaction	  = 'alta';	
			}
			
			##Agrego las validaciones de cargo holds y call sign para el tipo de buque BC
			if( $forminput->getfield('tipo_buque') eq 'BC')
			{
				if ($forminput->getfield('cargo_holds') eq '')
				{
					$txt_errores .= "Debe ingresar la cantidad de cargo holds.<br>\n";
					$nextaction = 'alta';
				}
				
				if (!($forminput->getfield('call_sign')))
				{
					$txt_errores .= "Debe ingresar el call sign.<br>\n";
					$nextaction = 'alta';
				}				

			}
		 }
		 elsif ($nextaction eq "actualizar"){
			my $call_sign="";
			
			if ($forminput->getfield('call_sign')){
				$call_sign = $buque_aux->buscoCallSign();
			}
			
			my $calado = $forminput->getfield('calado');
			if ( $forminput->getfield('medida') eq 'M')
				{$calado = $calado * 3.28084;}
			### Analizo el size para validar la carga o la edicion dependiendo la parametrizacion
	
			$buque_aux->setProperty('eslora',    	    	 $forminput->getfield('eslora'));
			$buque_aux->setProperty('manga', 		    	 $forminput->getfield('manga'));
			$buque_aux->setProperty('puntal',   			 $forminput->getfield('puntal'));
			$buque_aux->setProperty('calado',       		 $calado);
			$buque_aux->setProperty('tonel',     			 $forminput->getfield('tonel'));
			$buque_aux->setProperty('tonel_bruto',           $forminput->getfield('tonel_bruto'));
			$buque_aux->setProperty('dwt',          	 	 $forminput->getfield('dwt'));
			$buque_aux->setProperty('tipo_buque',         	 $forminput->getfield('tipo_buque'));			
			$buque_aux->setProperty('cargo_holds',         	 $forminput->getfield('cargo_holds'));			
			$buque_aux->setProperty('call_sign',         	 $forminput->getfield('call_sign'));			
				
			my $size="";
	
			$size=$buque_aux->buscoSize();
			
			
	
			if ($forminput->getfield('tipo_buque') ne 'CRU')
				{
					if (  $clase ne ""  && !($size)  )
					{
						$txt_errores .= "Revisar los datos ingresados, ya que no coinciden con la parametrizacion estandar de los buques.<br>\n";
						$nextaction = 'edit';	
					}
				}	
			### Analizo si el imo es el mismo que el buque en cuestion para editar o si se ha cambiado, busca en la base que no exista el mismo
			
			if($imo_exist && $forminput->getfield('id_estado') eq "OK"){
				$txt_errores .= "El imo ingresado ya corresponde a un buque activo (".$imo_exist.").<br>\n";
				$nextaction = 'edit';
			}
	
			if (!($forminput->getfield('nombre')))
			{
			$txt_errores .= "Debe ingresar un nombre.<br>\n";
			$nextaction = 'edit';
			}
	
			if (!($forminput->getfield('eslora')))
			{
				$txt_errores .= "Debe ingresar la eslora.<br>\n";
				$nextaction = 'edit';
			}
	
			if (!($forminput->getfield('manga')))
			{
				$txt_errores .= "Debe ingresar la manga.<br>\n";
				$nextaction = 'edit';
			}
	
			if (!($forminput->getfield('puntal')))
			{
				$txt_errores .= "Debe ingresar el puntal.<br>\n";
				$nextaction = 'edit';
			}
	
			if (!($forminput->getfield('calado')))
			{
				$txt_errores .= "Debe ingresar el calado.<br>\n";
				$nextaction = 'edit';
			}
	
			if (!($forminput->getfield('tonel')))
			{
				$txt_errores .= "Debe ingresar el tonel neto.<br>\n";
				$nextaction = 'edit';
			}
	
			if (!($forminput->getfield('tonel_bruto')))
			{
				$txt_errores .= "Debe ingresar el tonel bruto.<br>\n";
				$nextaction = 'edit';
			}
	
			if (!($forminput->getfield('bandera')))
			{
				$txt_errores .= "Debe ingresar la bandera.<br>\n";
				$nextaction = 'edit';
			}
	
			if (!($forminput->getfield('tipo_buque')))
			{
				$txt_errores .= "Debe ingresar el tipo de buque.<br>\n";
				$nextaction = 'edit';
			}
			if (!($forminput->getfield('dwt')))
			{
				$txt_errores .= "Debe ingresar el DWT.<br>\n";
				$nextaction = 'edit';
			}
			if (!($forminput->getfield('dwt')))
			{
				$txt_errores .= "Debe ingresar el DWT.<br>\n";
				$nextaction = 'edit';
			}
			if (!($forminput->getfield('id_estado')))
			{
				$txt_errores .= "Debe ingresar el estado.<br>\n";
				$nextaction = 'edit';
			}		
			
			if ($forminput->getfield('cargo_holds') <= 0 and $forminput->getfield('cargo_holds') ne ''){
				$txt_errores .= "La cantidad de cargo holds debe ser mayor a cero.<br>\n";
				$nextaction = 'edit';
			}

			##No puede haber dos call sign iguales
			if ($call_sign_exist and $forminput->getfield('call_sign') and $forminput->getfield('id_estado') eq "OK")
			{
				$txt_errores .= "El call sign ingresado ya corresponde a un buque cargado en la base de datos.<br>\n";
				$nextaction	  = 'edit';	
			}
			
			## Agrego las validaciones de cargo holds y call sign para los tipo de buque BC
			if ($forminput->getfield('tipo_buque') eq 'BC')
			{
	
				if ($forminput->getfield('cargo_holds') eq '')
				{
					$txt_errores .= "Debe ingresar la cantidad de cargo holds.<br>\n";
					$nextaction = 'edit';
				}
				
				if (!($forminput->getfield('call_sign')))
				{
					$txt_errores .= "Debe ingresar el call sign.<br>\n";
					$nextaction = 'edit';
				}				
			}	
		}

   return $nextaction, $txt_errores;
}

sub listoBuques(){


    my $arreglobuques  = shift;
    my $cantbuques     = shift;
	my $salida				= shift;
    
	my $listado_html	="";		
	if ( $salida ne 'EX'){
    
		$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
		$listado_html .= "<tr>\n";

		#==== Header de la Columna Nombre
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nombre');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Nombre');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Bandera
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_bandera');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Bandera');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna dwt
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_dwt');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Dwt');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna coeficiente fiscal
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_coeficiente_fiscal');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Coeficiente fiscal');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna imo
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_imo');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Imo');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Acciones
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_acciones');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Acciones');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	}	

	my $arreglo_listado;
	
	my $muestro_ope	= 1;
	my $ind_buq	= 0;

						
	for (my $x_buques=0; $x_buques<$cantbuques; $x_buques++)
		{
			my $buque_aux	= Ope::Buque->new($conexionbd->conexion(), $arreglobuques->[$x_buques]{'id_buque'});

			#### Seteo el nombre de la bandera
			my $query = Std::Query->new($conexionbd->conexion());
			my $bandera = $arreglobuques->[$x_buques]{'bandera'};
			my $query_stmt  = "";
			$query_stmt   = "  SELECT nombre"; 
			$query_stmt   .= " FROM  isa_paises ";
			$query_stmt   .= " WHERE  id_pais = '" . $bandera . "'" ;
    		my $bandera_rec = $query->queryrecord($query_stmt);
			my $bandera_name = $bandera_rec->{'nombre'};

				#==== Grabo los campos en el excel	
				if ( $salida eq 'EX')
					{
						$arreglo_listado->[$ind_buq]{'imo'}			 			= $arreglobuques->[$x_buques]{'imo'};
						$arreglo_listado->[$ind_buq]{'nombre'}			 		= $arreglobuques->[$x_buques]{'nombre'};
						$arreglo_listado->[$ind_buq]{'eslora'}			 		= $arreglobuques->[$x_buques]{'eslora'};
						$arreglo_listado->[$ind_buq]{'manga'}			 		= $arreglobuques->[$x_buques]{'manga'};
						$arreglo_listado->[$ind_buq]{'puntal'}			 		= $arreglobuques->[$x_buques]{'puntal'};
						$arreglo_listado->[$ind_buq]{'coeficiente_fiscal'}		= $arreglobuques->[$x_buques]{'coeficiente_fiscal'};
						$arreglo_listado->[$ind_buq]{'calado'}			 		= $arreglobuques->[$x_buques]{'calado'};
						$arreglo_listado->[$ind_buq]{'tonel'}			 		= $arreglobuques->[$x_buques]{'tonel'};
						$arreglo_listado->[$ind_buq]{'tonel_bruto'}			 	= $arreglobuques->[$x_buques]{'tonel_bruto'};
						$arreglo_listado->[$ind_buq]{'bandera'}			 		= $arreglobuques->[$x_buques]{'bandera'};
						$arreglo_listado->[$ind_buq]{'tipo_buque'}			 	= $arreglobuques->[$x_buques]{'tipo_buque'};
						$arreglo_listado->[$ind_buq]{'size'}			 		= $arreglobuques->[$x_buques]{'size'};
						$arreglo_listado->[$ind_buq]{'dwt'}			 			= $arreglobuques->[$x_buques]{'dwt'};
						$arreglo_listado->[$ind_buq]{'id_estado'}			 	= $arreglobuques->[$x_buques]{'id_estado'};
						$arreglo_listado->[$ind_buq]{'cargo_holds'}			 	= $arreglobuques->[$x_buques]{'cargo_holds'};
						$arreglo_listado->[$ind_buq]{'call_sign'}			 	= $arreglobuques->[$x_buques]{'call_sign'};
						$ind_buq++;
					}else{		
						$listado_html .= "<tr>\n";
						
						#==== Detalle de la Columna nombre
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','nombre_' . $x_buques);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$arreglobuques->[$x_buques]{'nombre'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
				        #==== Detalle de la Columna bandera
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','bandera_' . $x_buques);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $bandera_name);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						#==== Detalle de la Columna dwt
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','dwt_' . $x_buques);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$arreglobuques->[$x_buques]{'dwt'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						#==== Detalle de la Columna coeficiente fiscal
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','coeficiente_fiscal_' . $x_buques);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', ceil ($arreglobuques->[$x_buques]{'coeficiente_fiscal'}));
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						#==== Detalle de la Columna imo
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','imo_' . $x_buques);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content', $arreglobuques->[$x_buques]{'imo'});
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
				       	#==== Detalle de la Columna Acciones
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','acciones_' . $x_buques);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
						$tag->setproperty('content',$buque_aux->getBotonera($permisos));
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();	
						$listado_html .= "</tr>\n";
					}			
		           

	} # Fin del for de buques		
	
	if ($cantbuques == 0)
	    {$listado_html = "No se encontro la informacion solicitada. Para volver a la pantalla de consulta haga <a href=\"" . $Ope::Config::cgibuques .
																"?action=consulta"  . "\">Click Aqui</a>";}
    else
	 { 	
	 
		if ( $salida eq 'EX' ) {
			$listado_html = imprimoListadoResumenExcel($arreglo_listado, $ind_buq);
		}else{	
        
			$listado_html .= "<tr>\n";
			
			#==== Pie de la Columna Nombre
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_nombre');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Pie de la Columna bandera
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_bandera');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

	        #==== Pie de la Columna dwt
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_dwt');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna coeficiente fiscal
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_coeficiente_fiscal');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna imo
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_imo');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Acciones
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_acciones');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			$listado_html .= "</tr>\n";
		 	
			$listado_html .= "</table>\n";		
		}
	}		
	return $listado_html;
    
}
sub imprimoListadoResumenExcel{


	my $arreglo_listado	= shift;
	my $cantbuques		= shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "Buques.xlsx";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');

	open F_LOG, "> ../../log/generarListadoBuques.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;
		my $workbook  = Excel::Writer::XLSX->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
	    $worksheet->set_column(0, 3, 20);
		$worksheet->set_column(4, 4, 20);
	    $worksheet->set_column(5, 11, 15);
	    $worksheet->set_column(12, 13, 50);

		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');


	    # Create a format for the stock price
	    my $f_price_head = $workbook->add_format();
	    $f_price_head->set_bold();
	    $f_price_head->set_size(12);
	    $f_price_head->set_align('right');
	    $f_price_head->set_num_format('0.00');
		$f_price_head->set_border(2);
		$f_price_head->set_border_color('black');
		$f_price_head->set_bg_color('silver');
		
	    # Create a format for the stock price
	    my $f_text = $workbook->add_format();
	    $f_text->set_size(12);
	    $f_text->set_align('left');
		$f_text->set_border(1);
		$f_text->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    $f_price->set_num_format('0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 		
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		
		my $head_line = 3;
		
	 	$worksheet->write($head_line, 0, 'IMO', 		$header);	
		$worksheet->write($head_line, 1, 'NOMBRE', 		$header);
	    $worksheet->write($head_line, 2, 'ESLORA', 			$header);
		$worksheet->write($head_line, 3, 'MANGA',			$header);
		$worksheet->write($head_line, 4, 'PUNTAL',			$header);
		$worksheet->write($head_line, 5, 'COEFICIENTE FISCAL',			$header);
		$worksheet->write($head_line, 6, 'CALADO',			$header);
		$worksheet->write($head_line, 7, 'TONEL NETO' , 			$header);
	    $worksheet->write($head_line, 8, 'TONEL BRUTO', 		$header);
		$worksheet->write($head_line, 9, 'BANDERA', 		$header);
		$worksheet->write($head_line, 10, 'TIPO DE BUQUE', 			$header);
		$worksheet->write($head_line, 11, 'SIZE', 			$header);
		$worksheet->write($head_line, 12, 'DWT', 	$header);
	    $worksheet->write($head_line, 13, 'ESTADO', 			$header);
		
	my $rec_line = $head_line + 1;	
	for (my $x_buques=0; $x_buques < $cantbuques; $x_buques++)
	{
		my $query = Std::Query->new($conexionbd->conexion());
		my $tipo_buque = $arreglo_listado->[$x_buques]{'tipo_buque'};
		my $bandera = $arreglo_listado->[$x_buques]{'bandera'};
		my $size = $arreglo_listado->[$x_buques]{'size'};

		#### Seteo el nombre de la bandera
		my $query_stmt  = "";
		$query_stmt   = "  SELECT nombre"; 
		$query_stmt   .= " FROM  isa_paises ";
		$query_stmt   .= " WHERE  id_pais = '" .  $bandera . "' ";
		my $bandera_rec = $query->queryrecord($query_stmt);
		my $bandera_nom = $bandera_rec->{'nombre'};

		#### Seteo el nombre del tipo de buque
		my $query_stmt  = "";
		$query_stmt   = "  SELECT descripcion"; 
		$query_stmt   .= " FROM  isa_tipo_buques ";
		$query_stmt   .= " WHERE  id_tipo_buque = '" . $tipo_buque . "' " ;
		my $tipo_rec = $query->queryrecord($query_stmt);
		my $tipo_nom = $tipo_rec->{'descripcion'};


		#### Seteo el nombre del Size
		my $query_stmt  = "";
		$query_stmt   = "  SELECT descripcion"; 
		$query_stmt   .= " FROM  isa_param_buques ";
		$query_stmt   .= " WHERE  id_size = '" . $size . " '" ;
		my $size_rec = $query->queryrecord($query_stmt);
		my $size_nom = $size_rec->{'descripcion'};

		# Armo Linea
		$worksheet->write($rec_line, 0, $arreglo_listado->[$x_buques]{'imo'} , 	$f_text);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_buques]{'nombre'} , 	$f_text);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_buques]{'eslora'} , 	$f_text);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_buques]{'manga'} , 	$f_text);
		$worksheet->write($rec_line, 4, $arreglo_listado->[$x_buques]{'puntal'} , 	$f_text);
		$worksheet->write($rec_line, 5, ceil ($arreglo_listado->[$x_buques]{'coeficiente_fiscal'}) , 	$f_text);
		$worksheet->write($rec_line, 6, $arreglo_listado->[$x_buques]{'calado'} , 	$f_text);
		$worksheet->write($rec_line, 7, $arreglo_listado->[$x_buques]{'tonel'} , 	$f_text);
		$worksheet->write($rec_line, 8, $arreglo_listado->[$x_buques]{'tonel_bruto'} , 	$f_text);
		$worksheet->write($rec_line, 9, $bandera_nom , 	$f_text);
		$worksheet->write($rec_line, 10, $tipo_nom , 	$f_text);
		$worksheet->write($rec_line, 11, $size_nom , 	$f_text);
		$worksheet->write($rec_line, 12, $arreglo_listado->[$x_buques]{'dwt'} , 	$f_text);
		$worksheet->write($rec_line, 13, $arreglo_listado->[$x_buques]{'id_estado'} , 	$f_text);
		$worksheet->write($rec_line, 14, $arreglo_listado->[$x_buques]{'cargo_holds'} , 	$f_text);
		$worksheet->write($rec_line, 15, $arreglo_listado->[$x_buques]{'call_sign'} , 	$f_text);
		
		$rec_line += 1;
	} # Fin del detalle de movimientos
		$rec_line += 1;
		# Cierro el Archivo Excel 
		$workbook->close();	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_buques.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
} # Fin Funcion  Movimientos

sub ArmoComboBuques {
	my $sucur_def = shift;

	#====================================================================================
	# Traigo Operaciones que estén Nominadas, Con Ordenes de Compra Emitidas o Abiertas.
	#====================================================================================
	my $queryst="";
	$queryst.=" SELECT b.id_buque, b.nombre nombre_buque, b.DWT ";
	$queryst.=" FROM isa_buques b " ;
	$queryst.=" WHERE  b.id_estado = 'OK' " ;
	if ( $sucur_def == '7'){
		$queryst.="AND b.tipo_buque = 'CRU'";
	}
	$queryst.=" ORDER BY  b.nombre " ;

     ##$Std::Config::debugging_digikol->ShowOnDebug('Combo Operaciones -> ' . $queryst . "<br> ");            
	my $querybuques	= Std::Query->new($conexionbd->conexion());
	$querybuques->querymultiple($queryst);
	my $arreglobuques	= $querybuques->getfilas();
	my $cantbuques   	= $querybuques->getcantfilas();
	
	my $onblur			= "myajax.Link('/cgi-bin/seg/seg_traigodescentidad.cgi?entidad=buques&valor='+this.value, 'nombre')";
	$Std::Config::debugging_digikol->ShowOnDebug('Combo on blur -> ' . $onblur . "<br> "); 
	
	my $combotipo= Std::ComboOpciones->new('nombre', '', '', '',	'', '', $onblur);

    for (my $x_buque=0; $x_buque<$cantbuques; $x_buque++)
	 {
		$combotipo->addopcion($arreglobuques->[$x_buque]{'id_buque'},$arreglobuques->[$x_buque]{'nombre_buque'}  . " ( " . $arreglobuques->[$x_buque]{'DWT'} . " ) " );
	 }

	return $combotipo;
}

sub armocomboTipoBuque {
	my $campo_tipo		= shift;
	my $tipo_selected 	= shift;
	
	#===========================================
	# Traigo temporadas
	#===========================================
	my $queryst="";
	$queryst.="SELECT id_tipo_buque, descripcion ";
	$queryst.=" FROM isa_tipo_buques where id_tipo_buque <> 'OT' order by descripcion ";
	
	my $query	= Std::Query->new($conexionbd->conexion());
	$query->querymultiple($queryst);		
	my $arreglo	= $query->getfilas();		   
	my $cant   	= $query->getcantfilas();

	my $combotipo= Std::ComboOpciones->new($campo_tipo, $tipo_selected); 

    for (my $x =0; $x <$cant; $x ++){
		$combotipo->addopcion($arreglo->[$x]{'id_tipo_buque'},$arreglo->[$x]{'descripcion'} );
	}
	 
	return $combotipo;

}

1;