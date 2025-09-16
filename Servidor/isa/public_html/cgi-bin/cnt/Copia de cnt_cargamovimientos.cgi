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
use Cnt::Config;
use Cnt::Container;
use Cnt::Movimiento;
use Std::HTMLObject;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="cnt_cargamovimientos";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_movimiento_input	= $param->getparam("id");
my $action				= $param->getparam("action");

$Std::Config::debugging_digikol->ShowOnDebug('Action -> ' . $action . '<br>');
if (!($action))
	{$action = "alta";}
	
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
my $forminput	= Std::Forms->new();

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

	if ((($action eq 'alta' or $action eq 'det' or $action eq 'savemov' ) and $id_container eq "") # Nuevo contenedor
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

	if ($action eq "alta")
		{
		    # -- --------------------------------------
            # -- Nuevo Contenedor
            # -- --------------------------------------

			my $tempform = Std::Template->new();
			
			$tempform->setruta($Cnt::Config::formcargamov);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

			$camposform->{'txt_errores'}			= $txt_errores;
			$camposform->{'tabla_movs'}				= "";
			$camposform->{'botonera_movimiento'}	= "";
			
			#==== Campo type_code
			#my $v_combo_tipo_mov 		= Std::ComboTabla->new($conexionbd->conexion(),'tipo_mov', 'cnt_cod_movimientos WHERE id_linea =' 
			#												. $Cnt::Config::linea . ' ' , 'tipo_mov', 'tipo_mov_descrip', $forminput->getfield('tipo_mov'),'','');
			my $v_combo_tipo_mov 		= &armocomboTipoMovimiento('tipo_mov',$forminput->getfield('tipo_mov'));
			$camposform->{'tipo_mov'}	= $v_combo_tipo_mov->gethtml('', '', 'value', 'ASC');
			
			#==== Campo fecha_mov
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_mov');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_mov'}	= $campoaux->gethtml();
								
			$camposform->{'origen'}	= "";
            
			#==== Campo Tipo Owner
			my $v_combo_depot 		= Std::ComboTabla->new($conexionbd->conexion(),'pol', 'cnt_depots', 'id_depot', 'descripcion', $forminput->getfield('pol'),'','');
			$camposform->{'pol'}	= $v_combo_depot->gethtml('Y');

			
			#==== Campo act_cargo
			$v_combo_depot 		=  Std::ComboTabla->new($conexionbd->conexion(),'pod', 'cnt_depots', 'id_depot', 'descripcion', $forminput->getfield('pod'),'','');
			$camposform->{'pod'}	= $v_combo_depot->gethtml('Y');
			
			#==== Campo act_estado
			my $v_combo_depot 		= Std::ComboTabla->new($conexionbd->conexion(),'fnd', 'cnt_depots', 'id_depot', 'descripcion', $forminput->getfield('fnd'),'','');
			$camposform->{'fnd'}	= $v_combo_depot->gethtml('Y');
			
			#==== Campo act_estado
			my $v_combo_viajes		= &armoComboViajes();
			$camposform->{'id_viaje'}      =  $v_combo_viajes->gethtml('Y', '', 'value', 'desc');
			
			#==== Campo act_estado
			my $v_combo_condition 		= armoComboCondition('condition', $forminput->getfield('condition'));
			$camposform->{'condition'}	= $v_combo_condition->gethtml('Y');
            #==== Campo Observaciones
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','observaciones');
			$campoaux->setproperty('content',$forminput->getfield('observaciones'));
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'observaciones'} 	= $campoaux->gethtml();
			
			#==== Campo cant. de contenedores
    		my $numero = Std::Numero->new(0);
    		my $content	= $numero->FormatoNumero('NUMERO');

    		my $campoaux = Std::HTMLObject->new();	
    		$campoaux->setproperty('tipo','text');
    		$campoaux->setproperty('name','cant_containers');
    		$campoaux->setproperty('value',$content);
    		my $atributos=undef;
			$atributos->{'size'}='5';
			$atributos->{'maxlength'}='4';
    		$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','entero');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
    		$camposform->{'cant_containers'} 	= $campoaux->gethtml();

			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Siguiente');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Cnt::Config::cgicargamovimientos . "?action=det";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "det")	{	
		
			
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Cnt::Config::formcargamovcont);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

			## Genero hiddens con los datos de la cabecera.
			armoHiddensCabeceraMov($forminput,  \$camposform);
			$Std::Config::debugging_digikol->ShowOnDebug('Movimiento: ' . $forminput->getfield('tipo_mov') . '<br>');
			if ( ($forminput->getfield('tipo_mov') eq 'DAM_PEDAUT') or ($forminput->getfield('tipo_mov') eq 'DAM_AUTORIZ'))
			{
				$camposform->{'tabla_contenedores'} = armoTablaContenedoresOS($forminput->getfield('cant_containers'), $forminput->getfield('tipo_mov'));
			}else{	
				$camposform->{'tabla_contenedores'} = armoTablaContenedores($forminput->getfield('cant_containers'));
			}	
			$camposform->{'txt_errores'}	= $txt_errores;
			
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Grabar movimiento');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Cnt::Config::cgicargamovimientos . "?action=savemov";

					
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
	} elsif ( $action eq 'savemov'){
	
		my $result = "";
		my $nro_mov = 0;
		my $error = 'N';
		my $arreglocontenedores;
		
		$movimientoaux = Cnt::Movimiento->new($conexionbd->conexion());
		#Guardar cabecera mov
		$movimientoaux->setProperty('id_linea', 	$Cnt::Config::linea );
		$movimientoaux->setProperty('tipo_mov', 	$forminput->getfield('tipo_mov') );
		$movimientoaux->setProperty('fecha_mov', 	$forminput->getfield('fecha_mov') );
		$movimientoaux->setProperty('origen', 		"M" ); # Carga del movimiento manual
		$movimientoaux->setProperty('observaciones', $forminput->getfield('observaciones') );
		$movimientoaux->setProperty('pod', 			$forminput->getfield('pod') );
		$movimientoaux->setProperty('pol', 			$forminput->getfield('pol') );
		$movimientoaux->setProperty('fnd', 			$forminput->getfield('fnd') );
		$movimientoaux->setProperty('id_viaje', 	$forminput->getfield('id_viaje') );
		$movimientoaux->setProperty('condition', 	$forminput->getfield('condition') );
		$movimientoaux->setProperty('cant_containers', 	$forminput->getfield('cant_containers') );
		
		($arreglocontenedores, my $indcont ) = graboArregloMovimiento($forminput,$movimientoaux);
		
		$movimientoaux->setProperty('usuario_carga', 	$usuario->getcampo('id_usuario'));
		$movimientoaux->setProperty('archivo', 			'');
		
		($nro_mov,$result, $txt_errores) = $movimientoaux->insert($arreglocontenedores, $indcont,$forminput->getfield('tipo_mov'));
			
		if ( $result ne "") { 
				$txt_errores .="<br>El movimiento no pudo grabarse por los siguientes errores : <br>" ;
				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\"><br>" . $txt_errores . "<br>" . $result ;
				$pantalla .= "<br><br>Para ir a la pantalla de consulta de movimientos <a href=\"" . $Cnt::Config::cgilismovimientos . 	"\">Click Aquí</a>";
		}else{
				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Movimiento creado ! <br><br>" ;
				$pantalla .= "<br><br>Para ir a la pantalla de consulta del movimiento <a href=\"" . $Cnt::Config::cgilismovimientos . 	"\">Click Aquí</a>";
		}	
		
		
	}elsif ($action eq "view")
		{
		    $movimientoaux	= Cnt::Movimiento->new($conexionbd->conexion(),$id_movimiento_input);

			my $tempform = Std::Template->new();
			$tempform->setruta($Cnt::Config::formcargamov);
			$tempform->setheaderhtml(0);
		
		
			my $camposform;
			my $validaciones="";

			$camposform->{'txt_errores'}	= $txt_errores;
			$camposform->{'botonera_movimiento'} = $movimientoaux->getBotonera('GRANDE');
			
			$camposform->{'tipo_mov'}			= $movimientoaux->getProperty('tipo_mov_descrip');
			$camposform->{'fecha_mov'}			= $movimientoaux->getProperty('fecha_mov');
			$camposform->{'origen'}				= $movimientoaux->getProperty('origen');
            $camposform->{'cant_containers'}	= $movimientoaux->getCantidadContainers();
			
			$camposform->{'pol'}			= $movimientoaux->getProperty('pol');
			$camposform->{'pod'}			= $movimientoaux->getProperty('pod');
			$camposform->{'fnd'}			= $movimientoaux->getProperty('fnd');
			$camposform->{'id_viaje'}      	=  $movimientoaux->getProperty('id_viaje');
			$camposform->{'condition'}		= $movimientoaux->getProperty('condition');
            $camposform->{'observaciones'} 	= $movimientoaux->getProperty('observaciones');
			
			($camposform->{'tabla_movs'}, $validaciones)		= $movimientoaux->GetTablaMovimientos();
			
			#==== Botón
			$camposform->{'boton'} 	= "";
			
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}
	elsif ($action eq "delete")
		{
			#Elimino el movimiento
			my $result = "";
		    $movimientoaux	= Cnt::Movimiento->new($conexionbd->conexion(),$id_movimiento_input);
			$result=$movimientoaux->eliminoMovimiento();
			if ( $result eq ""){
				$pantalla = "El movimiento ha sido eliminado exitosamente.<br><br><a href=\"" . $Cnt::Config::cgilismovimientos ."\">Click Aquí</a> para volver al listado de Movimientos.";
			}else{	
				$pantalla = "No se pudo borrar el movimiento.<br> Errores: " . $result . "<br><a href=\"" . $Cnt::Config::cgilismovimientos ."\">Click Aquí</a> para volver al listado de Movimientos.";
			}	
	}
	elsif ($action eq "edit")
		{
			# -- --------------------------------------
            # -- Edición  cabecera movimiento
            # -- --------------------------------------

			my $camposform;
			my $validaciones="";

			$movimientoaux	= Cnt::Movimiento->new($conexionbd->conexion(),$id_movimiento_input);
						
			my $tempform = Std::Template->new();
			$tempform->setruta($Cnt::Config::formcargamov);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";

			$camposform->{'txt_errores'}			= $txt_errores;
			$camposform->{'tabla_movs'}				= "";
			$camposform->{'botonera_movimiento'}	= "";

			if (!$txt_errores)
				{
					$forminput->setfield('fecha_mov',	  	$movimientoaux->getProperty('fecha_mov'));
					$forminput->setfield('origen',	      	$movimientoaux->getProperty('origen'));
					$forminput->setfield('pol',	 	  		$movimientoaux->getProperty('pol'));
					$forminput->setfield('pod',	 	 	  	$movimientoaux->getProperty('pod'));
					$forminput->setfield('fnd', 			$movimientoaux->getProperty('fnd'));
					$forminput->setfield('id_viaje', 	  	$movimientoaux->getProperty('id_viaje'));
					$forminput->setfield('condition',		$movimientoaux->getProperty('condition'));
					$forminput->setfield('observaciones', 	$movimientoaux->getProperty('observaciones'));
				}

			#==== Campo tipo_mov
			
			$camposform->{'tipo_mov'}			= $movimientoaux->getProperty('tipo_mov_descrip');
			$camposform->{'origen'}				= $movimientoaux->getProperty('origen');
			$camposform->{'cant_containers'}	= $movimientoaux->getCantidadContainers();
			
			#==== Campo fecha_mov
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','fecha_mov');
			$campoaux->setproperty('value',$forminput->getfield('fecha_mov'));
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','fecha');
			$campoaux->setproperty('helper','calendario');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'fecha_mov'}	= $campoaux->gethtml();
								
			
			#==== Campo pol
			my $v_combo_depot 		= Std::ComboTabla->new($conexionbd->conexion(),'pol', 'cnt_depots', 'id_depot', 'descripcion', $forminput->getfield('pol'),'','');
			$camposform->{'pol'}	= $v_combo_depot->gethtml('Y');

			
			#==== Campo act_cargo
			$v_combo_depot 		=  Std::ComboTabla->new($conexionbd->conexion(),'pod', 'cnt_depots', 'id_depot', 'descripcion', $forminput->getfield('pod'),'','');
			$camposform->{'pod'}	= $v_combo_depot->gethtml('Y');
			
			#==== Campo act_estado
			my $v_combo_depot 		= Std::ComboTabla->new($conexionbd->conexion(),'fnd', 'cnt_depots', 'id_depot', 'descripcion', $forminput->getfield('fnd'),'','');
			$camposform->{'fnd'}	= $v_combo_depot->gethtml('Y');
			
			#==== Campo act_estado
			my $v_combo_viajes		= &armoComboViajes($forminput->getfield('id_viaje'));
			$camposform->{'id_viaje'}      =  $v_combo_viajes->gethtml('Y', '', 'value', 'desc');
			
			#==== Campo act_estado
			my $v_combo_condition 		= armoComboCondition('condition', $forminput->getfield('condition'));
			$camposform->{'condition'}	= $v_combo_condition->gethtml('Y');
            
			#==== Campo Observaciones
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','textarea');
			$campoaux->setproperty('name','observaciones');
			$campoaux->setproperty('content',$forminput->getfield('observaciones'));
			my $atributos=undef;
			$atributos->{'cols'}='40';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'observaciones'} 	= $campoaux->gethtml();
								
			#==== Botón
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Actualizar Movimiento');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Cnt::Config::cgicargamovimientos . "?action=update&id=" . $id_movimiento_input;

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
					
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
	}elsif ($action eq "update")
		{			
			#Actualizo datos de cabecera
			$movimientoaux	= Cnt::Movimiento->new($conexionbd->conexion(),$id_movimiento_input);

			my $errores="";
			$Std::Config::debugging_digikol->ShowOnDebug('Llamo a actualizar......<br>');
			$movimientoaux->setProperty('fecha_mov',		$forminput->getfield('fecha_mov'));
			$movimientoaux->setProperty('origen',			$forminput->getfield('origen'));
			$movimientoaux->setProperty('pol',				$forminput->getfield('pol'));
			$movimientoaux->setProperty('pod',				$forminput->getfield('pod'));
			$movimientoaux->setProperty('fnd',				$forminput->getfield('fnd'));
			$movimientoaux->setProperty('id_viaje',			$forminput->getfield('id_viaje'));
			$movimientoaux->setProperty('observaciones',	$forminput->getfield('observaciones'));
			$movimientoaux->setProperty('condition'	,		$forminput->getfield('condition'));

			$errores.=$movimientoaux->actualizoCabeceraMovimiento();
											   										
			if ($errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al actualizar el movimiento:<br><br>" . $errores;
				 $pantalla .= "<br><br><a href=\"" . $Cnt::Config::cgicargamovimientos . "?action=view&id=" . $movimientoaux->getProperty('nro_mov') . "\">Click Aquí</a> para volver a el movimiento";
				}
			else
				{$pantalla .= "El movimiento se ha actualizado con éxito! <br><br><a href=\"" . $Cnt::Config::cgicargamovimientos . "?action=view&id=" . $movimientoaux->getProperty('nro_mov') . "\">Click Aquí</a> para volver a el movimiento";}											   											   
			
	}else
		{$pantalla = "Acción Inválida";}
		
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Cargar Movimientos');
	$mensaje->setcuerpo($pantalla);
	$mensaje->mostrar();

	return 1;
}

sub armocomboCargoContenedor {
	my $campo_tipo		= shift;
	my $cargo_selected 	= shift;
	

	#===========================================
	# Traigo Tipos de contenedor
	#===========================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.="  id_cargo				 	as id_cargo, ";
	$queryst.="  cargo_code				 	as cargo_code, ";
	$queryst.="  cargo_name				 	as cargo_desc, ";
	$queryst.="  tz_cargo_code			 	as tz_cargo_code ";
	$queryst.=" FROM cnt_containers_cargo ";
	
	my $queryarticulos	= Std::Query->new($conexionbd->conexion());
	$queryarticulos->querymultiple($queryst);		
	my $arregloarticulos	= $queryarticulos->getfilas();		   
	my $cantarticulos   	= $queryarticulos->getcantfilas();

	my $combotipo= Std::ComboOpciones->new($campo_tipo); 

    for (my $x_articulos=0; $x_articulos<$cantarticulos; $x_articulos++)
	 {
		$combotipo->addopcion($arregloarticulos->[$x_articulos]{'tz_cargo_code'}, 
							$arregloarticulos->[$x_articulos]{'tz_cargo_code'} . " - " . $arregloarticulos->[$x_articulos]{'cargo_desc'}  );
	 }
	 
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
	$combotipo->addopcion('','' );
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

sub graboArregloMovimiento{

	my $forminput 		= shift;
	my $movimientoaux 	= shift;
	
	my $arreglocontenedores;
	my $result = "";
	my $id_container = "";
    
    my $cont =  $movimientoaux->getProperty('cant_containers');
	my $ind	= 0;
    for ( my $x_registro= 0; $x_registro < $cont; $x_registro++) 
	{
        
        $id_container         = $forminput->getfield('id_container_' . $x_registro);
		if ( $id_container ) {
			my $contenedor	= Cnt::Container->new($conexionbd->conexion(), $id_container);
			$arreglocontenedores->[$ind]{'id_container'} 	= $forminput->getfield('id_container_' . $x_registro);
			if ( $movimientoaux->getProperty('tipo_mov') eq 'DAM_PEDAUT' or $movimientoaux->getProperty('tipo_mov') eq 'DAM_AUTORIZ'){
				$arreglocontenedores->[$ind]{'fecha_ingreso'}    = $contenedor->getFechaIngresoPrimerMov();
			}else{
				$arreglocontenedores->[$ind]{'fecha_ingreso'}    = $forminput->getfield('fecha_ingreso_' . $x_registro);
			}	
			$arreglocontenedores->[$ind]{'peso_bruto'}		= $forminput->getfield('peso_bruto_' . $x_registro);
			$arreglocontenedores->[$ind]{'peso_neto'}		= $forminput->getfield('peso_neto_' . $x_registro);
			$arreglocontenedores->[$ind]{'carga'}			= $forminput->getfield('carga_' . $x_registro);
			$arreglocontenedores->[$ind]{'booking'}			= $forminput->getfield('booking_' . $x_registro);
			$arreglocontenedores->[$ind]{'id_depot'}		= $forminput->getfield('id_depot_' . $x_registro);
			$arreglocontenedores->[$ind]{'value_real'}		= $forminput->getfield('value_real_' . $x_registro);
			$arreglocontenedores->[$ind]{'value_usd'}		= $forminput->getfield('value_usd_' . $x_registro);
			$arreglocontenedores->[$ind]{'id_client'}		= $forminput->getfield('id_client_' . $x_registro);
			$arreglocontenedores->[$ind]{'remarks'}			= $forminput->getfield('remarks_' . $x_registro);
			$arreglocontenedores->[$ind]{'cod_autorizacion'}	= $forminput->getfield('cod_autorizacion_' . $x_registro);
			
			$ind++;
        }									  
    } 

	return ($arreglocontenedores, $ind);
}
sub armoTablaContenedoresOS{
	my $cant_containers = shift;
	my $tipo_mov		= shift;
	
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
	
	#==== Header de la Columna Contenedor
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_id_estado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Estado' );
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Depot
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_depot');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Depot');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Valor
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_valor');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Valor.Real');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Valor USD
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_valor_usd');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Valor.USD');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	if ( $tipo_mov eq 'DAM_PEDAUT'){
		#==== Header de la Columna Cliente
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cliente');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Cliente');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}else{
		#==== Header de la Columna Cod Autorización
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_autorizacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Cod. Autorización');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}	
	
	#==== Header de la Columna Remarks
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_remarks');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Remarks');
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
		if ( $tipo_mov eq 'DAM_PEDAUT'){
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkinfocontainers' . $x_contenedores);
			$linktag->setproperty('href', 	"javascript:AbroPopupHelpConlink('containers', '"
										. 'id_container_' 	. $x_contenedores . "', '"
										. 'id_estado_' 		. $x_contenedores . "', '" 
										. $Cnt::Config::cgiliscontenedores . "?action=listar&tipo=popup&tipomov=" . 
										$tipo_mov . "');");
		}else{								
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkinfocontainers' . $x_contenedores);
			$linktag->setproperty('href', 	"javascript:AbroPopupMovimientosConlink('containers', '"
										. 'id_container_' 	. $x_contenedores . "', '"
										. 'id_estado_' 		. $x_contenedores . "', '" 
										. 'id_depot_' 		. $x_contenedores . "', '" 
										. 'value_real_'		. $x_contenedores . "', '" 
										. 'value_usd_' 		. $x_contenedores . "', '" 
										. 'remarks_' 		. $x_contenedores . "', '" 
										. $Cnt::Config::cgiliscontenedores . "?action=listar&tipo=popup&tipomov=" . 
										$tipo_mov . "');");
		}								
		$linktag->setproperty('content',$tagimghelp->gethtml());
		my $atributos=undef;
		$linktag->setproperty('atributos',$atributos);

		#==== Detalle de la Columna Containers
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','text');
		$tag->setproperty('name', 'id_container_' . $x_contenedores);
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
	
		
		#==== Detalle de la Columna Containers
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','id_estado_' . $x_contenedores);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content', '' );
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
        
		
		#depot
		my $v_combo_depots 		= Std::ComboTabla->new($conexionbd->conexion(),'id_depot_' .  $x_contenedores, 'cnt_depots', 'id_depot', 'descripcion', '','','');
		$listado_html .= "<td>\n" ; 
        $listado_html.= $v_combo_depots->gethtml('Y');
        $listado_html .= "</td>\n" ; 
		
		#valor
		my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','text');
    	$tag->setproperty('name','value_real_' . $x_contenedores);
    	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
        $tag->setproperty('value', '');
    	my $atributos=undef;
		$atributos->{'size'}='6';
		$atributos->{'maxlength'}='6';
	   	$tag->setproperty('atributos',$atributos);
    
        $listado_html .= "<td>\n" ; 
        $listado_html.=$tag->gethtml();
        $listado_html .= "</td>\n" ; 
		
		#valor USD
		my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','text');
    	$tag->setproperty('name','value_usd_' . $x_contenedores);
    	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
        $tag->setproperty('value', '');
    	my $atributos=undef;
		$atributos->{'size'}='6';
		$atributos->{'maxlength'}='6';
	   	$tag->setproperty('atributos',$atributos);
    
        $listado_html .= "<td>\n" ; 
        $listado_html.=$tag->gethtml();
        $listado_html .= "</td>\n" ; 

		if ( $tipo_mov eq 'DAM_PEDAUT'){
			#cliente
			my $v_combo_clients 		= Std::ComboTabla->new($conexionbd->conexion(),'id_client_' .  $x_contenedores, 'cnt_clients', 'id_client', 'descripcion', '','','');
			$listado_html .= "<td>\n" ; 
			$listado_html.= $v_combo_clients->gethtml('Y');
			$listado_html .= "</td>\n" ; 
		}else{
			#valor
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','text');
			$tag->setproperty('name','cod_autorizacion_' . $x_contenedores);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('value', '');
			my $atributos=undef;
			$atributos->{'size'}='12';
			$atributos->{'maxlength'}='12';
			$tag->setproperty('atributos',$atributos);
			$tag->setproperty('nulos','S');
			$tag->setproperty('validacion','uppercase');
			
			$listado_html .= "<td>\n" ; 
			$listado_html.=$tag->gethtml();
			$listado_html .= "</td>\n" ; 
		}
		
		#remarks
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','textarea');
		$tag->setproperty('name','remarks_' . $x_contenedores);
		$tag->setproperty('content','');
		my $atributos=undef;
		$atributos->{'cols'}='40';
		$tag->setproperty('atributos',$atributos);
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

sub armoTablaContenedores{

	my $cant_containers 	= shift;
	my $tipo_mov			= shift;
	
	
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

sub armocomboTipoMovimiento{
	my $id_viaje_selected 	= shift;
	
	#====================================================================================
	# Traigo todos los movimientos
	#====================================================================================
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" tipo_mov 	, orden,  ";
	$queryst.=" tipo_mov_descrip + ' (' + mov_code + ')' as descripcion ";
	$queryst.=" FROM cnt_cod_movimientos ";
	$queryst.=" WHERE id_linea = 1 ";
	$queryst.=" AND   load_mode = 'M' ";
	$queryst.=" ORDER BY orden ASC ";

	$Std::Config::debugging_digikol->ShowOnDebug('Query -> ' . $queryst . '<br>');

	my $queryoperacion	= Std::Query->new($conexionbd->conexion());
	$queryoperacion->querymultiple($queryst);
	my $arreglooperacion	= $queryoperacion->getfilas();
	my $cantoperacion   	= $queryoperacion->getcantfilas();


	my $combotipo= Std::ComboOpciones->new('tipo_mov', $id_viaje_selected);

	for (my $x_operacion=0; $x_operacion<$cantoperacion; $x_operacion++)
	{
		$combotipo->addopcion($arreglooperacion->[$x_operacion]{'tipo_mov'},$arreglooperacion->[$x_operacion]{'orden'} . '-' .  $arreglooperacion->[$x_operacion]{'descripcion'});
	}

	return $combotipo;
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