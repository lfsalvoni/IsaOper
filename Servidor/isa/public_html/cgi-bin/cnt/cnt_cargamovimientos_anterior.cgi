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
my $id_container_input	= $param->getparam("id");
my $action				= $param->getparam("action");

$Std::Config::debugging_digikol->ShowOnDebug('Action -> ' . $action . '<br>');
if (!($action))
	{$action = "alta";}
	
if (!tienePermisos($permisos, $action, $id_container_input)) { 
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
	} elsif ((($action eq 'edit' ) and $id_container ne "") 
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
	my $movimientoaux = Cnt::Movimiento->new($conexionbd->conexion());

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

			$camposform->{'txt_errores'}	= $txt_errores;
			
			#==== Campo type_code
			my $v_combo_tipo_mov 		= Std::ComboTabla->new($conexionbd->conexion(),'tipo_mov', 'cnt_cod_movimientos WHERE id_linea =' 
															. $Cnt::Config::linea . ' ' , 'tipo_mov', 'tipo_mov_descrip', $forminput->getfield('tipo_mov'),'','');
			##my $v_combo_tipo_mov 		= &armocomboTipoMovimiento('tipo_mov',$forminput->getfield('tipo_mov'));
			$camposform->{'tipo_mov'}	= $v_combo_tipo_mov->gethtml();
			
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
								
			#==== Campo origen
			my $v_combo_origen 		= armoComboOrigen('origen', $forminput->getfield('origen'));
			$camposform->{'origen'}	= $v_combo_origen->gethtml('Y');
            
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
			
			#==== Boton Check
    		my $campoaux = Std::HTMLObject->new();	
	    	$campoaux->setproperty('tipo','button');
		    $campoaux->setproperty('name','boton_check');
			$campoaux->setproperty('value','Check All');
			my $atributos=undef;    
			$atributos->{'onclick'} ='checkAll(document.fcargamovcont.asignarmov); ';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'boton_check'} 	= $campoaux->gethtml();
			    
			#==== Boton Unckeck
    		my $campoaux = Std::HTMLObject->new();	
	    	$campoaux->setproperty('tipo','button');
		    $campoaux->setproperty('name','boton_uncheck');
			$campoaux->setproperty('value','UnCheck All');
			my $atributos=undef;
			$atributos->{'onclick'} ='uncheckAll(document.fcargamovcont.asignarmov); ';
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'boton_uncheck'} 	= $campoaux->gethtml();
			
			$camposform->{'tabla_contenedores'} = armoTablaContenedores($forminput->getfield('id_viaje'));
			$camposform->{'txt_errores'}	= $txt_errores;
			
			#==== Campo type_code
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
		
		$Std::Config::debugging_digikol->ShowOnDebug('Begin transaccion <br>');
		my $query	= Std::Query->new($conexionbd->conexion());		
		$query->inittran(); 
		
		#Guardar cabecera mov
		$movimientoaux->setProperty('id_linea', 	$Cnt::Config::linea );
		$movimientoaux->setProperty('tipo_mov', 	$forminput->getfield('tipo_mov') );
		$movimientoaux->setProperty('fecha_mov', 	$forminput->getfield('fecha_mov') );
		$movimientoaux->setProperty('origen', 		$forminput->getfield('origen') );
		$movimientoaux->setProperty('observaciones', $forminput->getfield('observaciones') );
		$movimientoaux->setProperty('pod', 			$forminput->getfield('pod') );
		$movimientoaux->setProperty('pol', 			$forminput->getfield('pol') );
		$movimientoaux->setProperty('fnd', 			$forminput->getfield('fnd') );
		$movimientoaux->setProperty('id_viaje', 	$forminput->getfield('id_viaje') );
		$movimientoaux->setProperty('condition', 	$forminput->getfield('condition') );
		
		($result, $nro_mov) = $movimientoaux->graboMovimientoCabecera();
		
		if ( $result ){
			$error = 'Y';
		}else{	
		#  Se grabó la cabecera con exito
			$Std::Config::debugging_digikol->ShowOnDebug('NroMovGrabado: ' .  $nro_mov . '<br>');
			$movimientoaux->setProperty('nro_mov', 	$nro_mov );
			$result.= graboDetalleMovimiento($forminput,$movimientoaux);
			if ( !$result){
				$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Movimiento creado ! <br><br>" ;
				$pantalla .= "<br><br>Para ir a la pantalla de consulta del movimiento <a href=\"" . $Cnt::Config::cgiliscontenedores . 	"\">Click Aquí</a>";
			}	
			else{ $error = 'Y'; }
		}
		if ( $error eq 'N'){
			$query->committran();
		}else{	
			$pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">No pudo grabarse el movimiento ! <br><br>" ;
			$pantalla .= "<br><br>ERRORES:<br> " . $result . " <br>";
			$pantalla .= "<br><br>Para ir a la pantalla de consulta del movimiento <a href=\"" . $Cnt::Config::cgiliscontenedores . 	"\">Click Aquí</a>";
		}
		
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
	$queryst.="  cargo_name				 	as cargo_desc ";
	$queryst.=" FROM cnt_containers_cargo ";
	
	my $queryarticulos	= Std::Query->new($conexionbd->conexion());
	$queryarticulos->querymultiple($queryst);		
	my $arregloarticulos	= $queryarticulos->getfilas();		   
	my $cantarticulos   	= $queryarticulos->getcantfilas();

	my $combotipo= Std::ComboOpciones->new($campo_tipo); 

    for (my $x_articulos=0; $x_articulos<$cantarticulos; $x_articulos++)
	 {
		$combotipo->addopcion($arregloarticulos->[$x_articulos]{'id_cargo'},$arregloarticulos->[$x_articulos]{'cargo_desc'} );
	 }
	 
	return $combotipo;
}

sub armocomboBookings {
	my $campo_tipo	= shift;
	my $r_selected 	= shift;
	my $id_viaje	= shift;
	
	

	#===========================================
	# Traigo Tipos de contenedor
	#===========================================
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.="  booking			";
	$queryst.=" FROM cnt_bookings ";
	if ( $id_viaje ne " " or !$id_viaje) {
		$queryst.=" WHERE id_viaje = " . $id_viaje;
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
	
	$Std::Config::debugging_digikol->ShowOnDebug('NroMov en graboDetalle:  ' . $movimientoaux->getProperty('nro_mov')  .  " <br>");
	my $x_registro = -1;
	my $result = "";
    
    my $contmov =  $forminput->getfield('asignarmov');
    foreach $x_registro (split(',', $contmov)) {
        $Std::Config::debugging_digikol->ShowOnDebug('h_id_container:  ' . $forminput->getfield('h_id_container_' . $x_registro)  .  " <br>");

        $id_container         = $forminput->getfield('h_id_container_' . $x_registro);
        $id_estado_util       = $forminput->getfield('h_estado_' . $x_registro);
        $fecha_ingreso        = $forminput->getfield('fecha_ingreso_' . $x_registro);
        $peso_bruto	          = $forminput->getfield('peso_bruto_' . $x_registro);
        $peso_neto			  = $forminput->getfield('peso_neto_' . $x_registro);
        $id_cargo		      = $forminput->getfield('carga_' . $x_registro);
        $booking	          = $forminput->getfield('booking_' . $x_registro);
        
        if ( !$result ){
			$result = $movimientoaux->graboMovimientoDetalle($x_registro + 1, $id_container, $id_estado_util, $fecha_ingreso, $peso_bruto, $peso_neto, $id_cargo, $booking);
		}else{
			$Std::Config::debugging_digikol->ShowOnDebug('Error al cargar detalle del movimiento <br>');
		}			
											  
    } 

}
sub armoTablaContenedores{

	my $id_viaje 	= shift;
	
	my $listado_html = "";
	my $pantalla	= "";

	my $fechaaux = Std::Fecha->new();
	
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.=" * ";
	$queryst.="FROM cnt_containers ";
	$queryst.=" ORDER BY id_container ";
	
	my $querycomprobantes	= Std::Query->new($conexionbd->conexion());
	$querycomprobantes->querymultiple($queryst);
	my $arreglocomprobantes	= $querycomprobantes->getfilas();		   
	my $cantcomprobantes		= $querycomprobantes->getcantfilas();


    my $listado_html	="";

    $listado_html .= "<table border=\"0\" cellpadding=2 cellspacing=2 width=\"95%\">\n";
    $listado_html .= "<tr>\n";

	#==== Header de la Columna Contenedor
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_id_container');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Contenedor');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Tipo
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_tipo');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Tipo');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();


	#==== Header de la Columna Estado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_estado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Estado');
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

	#==== Header de la Columna Estado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_pbruto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Peso.Bruto');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Estado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_pneto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Peso.Neto');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Estado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_booking');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Booking');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Estado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha_ingreso');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha.Ingreso.....');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Asignacion mov
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_asigmov');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Seleccionar');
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

    $listado_html .= "</tr>\n";
				
    for (my $x_contenedores=0; $x_contenedores<$cantcomprobantes; $x_contenedores++)
	 {

		$listado_html .= "<tr>\n";
	    
		#==== Detalle de la Columna Nro
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','id_container_' . $x_contenedores);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglocomprobantes->[$x_contenedores]{'id_container'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Campo tipo_mov oculto
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','hidden');
		$campoaux->setproperty('name','h_id_container_' . $x_contenedores);
		$campoaux->setproperty('value', $arreglocomprobantes->[$x_contenedores]{'id_container'});
		my $atributos=undef;
		$campoaux->setproperty('atributos',$atributos);
		$listado_html.= $campoaux->gethtml();
	
	    #==== Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tipo_' . $x_contenedores);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglocomprobantes->[$x_contenedores]{'id_type'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
		#==== Detalle de la Columna Proveedor
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','estado_' . $x_contenedores);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglocomprobantes->[$x_contenedores]{'act_estado'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Campo tipo_mov oculto
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','hidden');
		$campoaux->setproperty('name','h_estado_' . $x_contenedores);
		$campoaux->setproperty('value', $arreglocomprobantes->[$x_contenedores]{'act_estado'});
		my $atributos=undef;
		$campoaux->setproperty('atributos',$atributos);
		$listado_html.= $campoaux->gethtml();
		
		
		#==== Campo act_cargo
		my $v_combo_cargo 		= &armocomboCargoContenedor('carga_' . $x_contenedores,'');
		$listado_html .= "<td>\n" ; 
        $listado_html.= $v_combo_cargo->gethtml();
        $listado_html .= "</td>\n" ; 
		
		#==== Detalle de la Columna Importe a Aplicar
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','text');
    	$tag->setproperty('name','peso_bruto_' . $x_contenedores);
    	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
        $tag->setproperty('value', '');
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    
        $listado_html .= "<td>\n" ; 
        $listado_html.=$tag->gethtml();
        $listado_html .= "</td>\n" ; 

		#==== Detalle de la Columna Importe a Aplicar
    	my $tag = Std::HTMLObject->new();	
    	$tag->setproperty('tipo','text');
    	$tag->setproperty('name','peso_neto_' . $x_contenedores);
    	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
        $tag->setproperty('value', '');
    	my $atributos=undef;
    	$tag->setproperty('atributos',$atributos);
    
        $listado_html .= "<td>\n" ; 
        $listado_html.=$tag->gethtml();
        $listado_html .= "</td>\n" ; 
		
		#==== Campo act_cargo
		my $v_combo_booking 		= &armocomboBookings('booking_' . $x_contenedores,'', $id_viaje);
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
			
		#==== Detalle de la Columna Check asignacionmov
		my $tag = Std::HTMLObject->new();	
        $tag->setproperty('tipo','checkbox');
        $tag->setproperty('name','asignarmov');
        $tag->setproperty('value',$x_contenedores);
    	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
             		
        my $atributos=undef;
        $atributos->{'maxlength'}='10';
        $atributos->{'checked'}= 1;
         
        $tag->setproperty('atributos',$atributos);
        $listado_html .= "<td>\n" ; 
        $listado_html.=$tag->gethtml();
        $listado_html .= "</td>\n" ; 
		
		#==== Detalle de la Columna Acciones
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_contenedores);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();			 	

		$listado_html .= "</tr>\n";
	 }

    $listado_html .= "</table>\n";

	if ($cantcomprobantes == 0)
		{$pantalla = "No hay contenedores.";}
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


	my $combotipo= Std::ComboOpciones->new('id_viaje');

    for (my $x_operacion=0; $x_operacion<$cantoperacion; $x_operacion++)
	{
		$combotipo->addopcion($arreglooperacion->[$x_operacion]{'id_viaje'},$arreglooperacion->[$x_operacion]{'nombre_buque'} . " - " . $arreglooperacion->[$x_operacion]{'codigo_viaje'});
	}

	return $combotipo;
}
1;