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
use Ope::Prestador;
use Ope::Articulo;
use Std::HTMLObject;

my $conexionbd = Std::BD->conecto();

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="usuarios-sucursales";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 					= Std::Parametros->new();
my $id_usuario_input		= $param->getparam("id_usuario");
my $id_sucursal_input		= $param->getparam("id_sucursal");
my $action					= $param->getparam("action");

if (!($action))
	{$action = "select";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();
if ($forminput->getfield('id_usuario'))
	{$id_usuario_input = $forminput->getfield('id_usuario');}
if ($forminput->getfield('id_sucursal'))
	{$id_sucursal_input = $forminput->getfield('id_sucursal');}	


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

	if ( $action eq "select")
	{
	
			my $tempform = Std::Template->new();

			$tempform->setruta($Seg::Config::baseabmgenerico);
			$tempform->setheaderhtml(0);
			
			my $usuario_aux = Seg::Usuario->new($conexionbd->conexion());

			my $camposform;
			my $validaciones="";
			my $txt_errores = "";
			
			$camposform->{'botonera'}= $usuario_aux->getBotonera($permisos, 'INICIAL');
			$camposform->{'detalle_template'}= 'Por favor, Seleccione una opcion para continuar';
			$camposform->{'txt_errores'}	= $txt_errores;
			
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
	
	}elsif($action eq "alta")
		{
			my $tempform = Std::Template->new();

			$tempform->setruta($Seg::Config::formusuariosucursal);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";

			my $usuario_aux = Seg::Usuario->new($conexionbd->conexion());	
			
			$camposform->{'tit_id_sucursal'}	= "Sucursal:" ;
			#==== Campo usuarios
			my $v_combo_usuarios 				= Std::ComboTabla->new($conexionbd->conexion(),'id_usuario', 'seg_usuarios' ,
																						'id_usuario', 'nombre', 
																						$forminput->getfield('id_usuario'));			
			$camposform->{'id_usuario'}			= $v_combo_usuarios->gethtml('N', '', 'value', 'asc');

			#==== Campo Sucursales
			my $v_combo_sucursales				= Std::ComboTabla->new($conexionbd->conexion(),'id_sucursal', 'isa_sucursales' , 
																					'id_sucursal', 'nombre_sucursal', $forminput->getfield('id_sucursal'),'Y','5');
			$camposform->{'id_sucursal'}		= $v_combo_sucursales->gethtml('N');
			
			$camposform->{'tabla_sucursales'}	= "" ;
			
			$camposform->{'txt_errores'}		= $txt_errores;

			$camposform->{'txt_botonera'}		= $usuario_aux->getBotonera($permisos, 'INICIAL');
			
			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Guardar');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Seg::Config::cgiusuariosucursal . "?action=guardar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "guardar")
		{
			#Grabo la cotización por Default
			my $usuario_aux	= Seg::Usuario->new($conexionbd->conexion(), $id_usuario_input );
			
			my $errores="";
			
			$errores.= $usuario_aux->borroSucursalUsuario();
			my @d_sucursal = split(',', $forminput->getfield('id_sucursal'));
			my $elements= @d_sucursal;
			$Std::Config::debugging_digikol->ShowOnDebug('d_sucursal elements....' . $elements );
			foreach my $val (@d_sucursal) {
				$Std::Config::debugging_digikol->ShowOnDebug(' + recorrer '
										. $val
										. '<br>');
										
			$usuario_aux->setProperty('id_sucursal',		 $val);
						
			$errores.=$usuario_aux->graboSucursalesUsuarios();			
			}
				
			
			$Std::Config::debugging_digikol->ShowOnDebug('Insert seg_sucursalesusuarios : x' . $errores . 'x  <br>'); 
			
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores durante la generación de la Sucursal Usuario:<br><br>" . $errores;
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
				
				}
			else
				{$pantalla = "La asociación se ha realizado con éxito.<br><br>Para visualizarlo <a href=\"" . $Seg::Config::cgiusuariosucursal .
																"?action=view&id_usuario=" . $id_usuario_input . "\">Click Aquí</a>";}
		}
	elsif ($action eq "view")
		{
		
			my $usuario_aux = Seg::Usuario->new($conexionbd->conexion(), $id_usuario_input);
			
			my $tempform = Std::Template->new();

			$tempform->setruta($Seg::Config::formusuariosucursal);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";
			
			$camposform->{'id_usuario'}		= $usuario_aux->getProperty('nombre');
			$camposform->{'tit_id_sucursal'}	= "" ;
			$camposform->{'id_sucursal'}	= "" ;
			
			$camposform->{'tabla_sucursales'} = $usuario_aux->getTablaSucursales($permisos);

			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'boton'}	= '';
			$camposform->{'txt_botonera'}	= $usuario_aux->getBotonera($permisos, 'FULL');
			$camposform->{'script_combos'}	= '';

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();

	}
	elsif($action eq "consulta")
		{
			my $tempform = Std::Template->new();

			$tempform->setruta($Seg::Config::formusuariosucursal);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";
			
			my $v_combo_usuarios 				= Std::ComboTabla->new($conexionbd->conexion(),'id_usuario', 'seg_usuarios' ,
																						'id_usuario', 'nombre', 
																						$forminput->getfield('id_usuario'));			
			$camposform->{'id_usuario'}			= $v_combo_usuarios->gethtml('Y', '', 'value', 'asc');

			my $v_combo_sucursales				= Std::ComboTabla->new($conexionbd->conexion(),'id_sucursal', 'isa_sucursales' , 
																					'id_sucursal', 'nombre_sucursal', $forminput->getfield('id_sucursal'),'','');
			$camposform->{'id_sucursal'}		= $v_combo_sucursales->gethtml('Y');
			$camposform->{'tit_id_sucursal'}	= "Sucursal:" ;
			$camposform->{'tabla_sucursales'}	= "" ;

			my $usuario_aux = Seg::Usuario->new($conexionbd->conexion());	

			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'txt_botonera'}	= $usuario_aux->getBotonera($permisos, 'INICIAL');
			
			
			

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Seg::Config::cgiusuariosucursal . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "edit")
		{
		
			my $usuario_aux = Seg::Usuario->new($conexionbd->conexion(),$id_usuario_input);
			my $tempform = Std::Template->new();

			$tempform->setruta($Seg::Config::formusuariosucursal);
			$tempform->setheaderhtml(0);

			my $camposform;
			my $validaciones="";

			
			
			$camposform->{'id_usuario'}	= $usuario_aux->getProperty('nombre');
			my $v_combo_sucursales		= Std::ComboTabla->new($conexionbd->conexion(),'id_sucursal', 'isa_sucursales' , 
														'id_sucursal', 'nombre_sucursal', '','Y','5');
			$camposform->{'id_sucursal'}		= $v_combo_sucursales->gethtml('N');
			$camposform->{'tit_id_sucursal'}	= "Sucursal:";
			
			$camposform->{'tabla_sucursales'}	= "";
			
			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'txt_botonera'}	= $usuario_aux->getBotonera($permisos, 'FULL');
			$camposform->{'script_combos'}	= ""; 
			

			my $campoaux = Std::HTMLObject->new();
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Actualizar');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			
			$camposform->{'action_form'}	= $Seg::Config::cgiusuariosucursal . "?action=guardar&id_usuario="
																				. $id_usuario_input;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');

			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	
	elsif ($action eq "delete")
		{
			my $usuario_aux = Seg::Usuario->new($conexionbd->conexion(),$id_usuario_input);

			my $errores="";
			$errores.=$usuario_aux->borroSucursalUsuario($id_sucursal_input);
			
					
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al eliminar la sucursal:<br><br>" . $errores;
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
				
				}
			else
				{$pantalla = "La sucursal se ha desasociado con éxito.<br><br>Para continuar <a href=\"" . $Seg::Config::cgiusuariosucursal .
																"?action=select\">Click Aquí</a>";}
		}
	elsif ($action eq "listar")
		{
			my $tempform = Std::Template->new();

			$tempform->setruta($Seg::Config::baseabmgenerico);
			$tempform->setheaderhtml(0);
			
			my $usuario_aux = Seg::Usuario->new($conexionbd->conexion());
			
			my $cant_items 		= 0;
			my $arreglo_suc_x_usr;
			
			my $camposform;
			my $validaciones="";
			my $txt_errores = "";
			
			(my $cant_suc_x_usr, my $arreglo_suc_x_usr) = &ArmoConsulta($forminput);
			
			if ( $cant_suc_x_usr eq '0')
			{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">No hay Sucursales por Usuario para la selección realizada <br><br>" ;
				 $pantalla .= "<input type=\"button\" onclick=\"javascript:window.history.back()\" name=\"boton\" value=\"Volver\" class=\"botonform\">";
			}
			else{
				$pantalla = &listoUsuarios($cant_suc_x_usr, $arreglo_suc_x_usr);
			}
			
			$camposform->{'botonera'}= $usuario_aux->getBotonera($permisos, 'INICIAL');
			$camposform->{'detalle_template'}= $pantalla;
			$camposform->{'txt_errores'}	= $txt_errores;
			
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
			
			
				
		}
	else
		{my $pantalla = "Acción Inválida";}

	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('ABM Sucursales por Usuario');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}

sub listoUsuarios{

	my $cant_suc_x_usr		= shift;
	my $arreglo_suc_x_usr	= shift;
	
	my $fondo;
	my $txtdetallecampos = "";

	for (my $tindice=0; $tindice<$cant_suc_x_usr; $tindice++)
	{
		 
		 		 
		 if ($fondo eq "#DDDDDD")
              {$fondo = "#EEEEEE";}
         else
              {$fondo = "#DDDDDD";}

		 $txtdetallecampos.="<table width=\"100%\" border=\"0\" cellspacing=\"4\" cellpadding=\"0\" bgcolor=\"". $fondo . "\">\n";
		 $txtdetallecampos.="        <tr> \n";
		 $txtdetallecampos.="          <td class=\"textonormalnegrobold\" width=\"30%\" height=\"29\" align=\"left\">" . 
												$arreglo_suc_x_usr->[$tindice]{'nombre'} . " </td>\n";
		 $txtdetallecampos.="          <td class=\"textonormalnegrobold\" width=\"30%\" height=\"29\" align=\"left\">" . 
												$arreglo_suc_x_usr->[$tindice]{'nombre_sucursal'} . " </td>\n";
		 $txtdetallecampos.="          <td width=\"14%\" height=\"29\"><div align=\"right\">\n";
		 $txtdetallecampos.="          <table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\">\n";
		 $txtdetallecampos.="            <tr>\n";		 

	 	 $txtdetallecampos.="              <td><a href=\"" . $Seg::Config::cgiusuariosucursal   . "?action=view&id_usuario=" .
											$arreglo_suc_x_usr->[$tindice]{'id_usuario'} . "\"><img src=\"" . 
											$Seg::Config::botonconsultar . "\" height=\"25\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		 $txtdetallecampos.="              <td><a href=\"" . $Seg::Config::cgiusuariosucursal   . "?action=edit&id_usuario=" .
											$arreglo_suc_x_usr->[$tindice]{'id_usuario'} .  "\"><img src=\"" . 
											$Seg::Config::botoneditar . "\" height=\"25\" border=\"0\" alt=\"Editar\"></a></td>\n";
				
		 $txtdetallecampos.="            </tr>\n";
		 $txtdetallecampos.="          	</table>\n";		 
		 
		 $txtdetallecampos.="        </div></td>\n";
		 $txtdetallecampos.="        </tr>\n";
		 $txtdetallecampos.=" </table>\n";
	}

		
    	return $txtdetallecampos;
}

sub ArmoConsulta {

	my $forminput 	= shift;
	
	my $queryst = "";
    
    $queryst.="SELECT su.*, isu.id_sucursal, isu.nombre_sucursal ";
	$queryst.="FROM seg_usuarios su, isa_sucursales isu, seg_sucursalesusuarios ssu ";
	$queryst.="WHERE 1 = 1 "; 
	$queryst.=" AND  ssu.id_sucursal = isu.id_sucursal "; 
	$queryst.=" AND  ssu.id_usuario  = su.id_usuario ";
	# Filtros
	if ($forminput->getfield('id_sucursal') ne "")
		{$queryst.="  AND ssu.id_sucursal = " . $forminput->getfield('id_sucursal');}

	if ($forminput->getfield('id_usuario') ne "" && $forminput->getfield('id_usuario') ne '0')
		{$queryst.="  AND ssu.id_usuario = '" . $forminput->getfield('id_usuario') . "' ";}
	
	if ($forminput->getfield('nombre_usuario') ne "")
		{$queryst.="  AND su.nombre_usuario like '%" . $forminput->getfield('nombre_usuario') . "%' ";}
		
	if ($forminput->getfield('nombre_sucursal') ne "")
		{$queryst.="  AND isu.nombre_sucursal = '" . $forminput->getfield('nombre_sucursal') . "'";}

    $queryst.=" ORDER BY su.id_usuario "; 
			
	$Std::Config::debugging_digikol->ShowOnDebug('Listado ISA Sucursales por Usuario: ' . $queryst . '  <br>');                         
	my $query_suc_x_usr	= Std::Query->new($conexionbd->conexion());
	$query_suc_x_usr->querymultiple($queryst);
	my $arreglo_suc_x_usr		= $query_suc_x_usr->getfilas();		   
	my $cant_suc_x_usr			= $query_suc_x_usr->getcantfilas();
	
	
	return ( $cant_suc_x_usr, $arreglo_suc_x_usr);  
}



sub ValidoInput() {
	my $conexiondb		= shift;
	my $nextaction		= shift;

	my $txt_errores="";

	if ($nextaction eq "select")
		{
		 $nextaction = 'select';
		 return $action, $txt_errores;
		}
	elsif ($nextaction eq "sucursales")
		{
			 if (!($id_sucursal_input))
			 	{
				 $txt_errores .= "Debe Seleccionar una Sucursal.<br>\n";
				 $nextaction = 'select';
			 	}
		}
	elsif ($nextaction eq "edit")
		{
			 if (!($id_usuario_input))
			 	{
				 $txt_errores .= "Debe Seleccionar una Sucursal.<br>\n";
				 $nextaction = 'select';
			 	}

			
		}
	elsif ($nextaction eq "update")
		{
			 if (!($id_sucursal_input))
			 	{
				 $txt_errores .= "Debe Seleccionar una Sucursal.<br>\n";
				 $nextaction = 'select';
			 	}
	
		}

   return $nextaction, $txt_errores;
}


1;