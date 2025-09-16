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
use Ope::Config;
use Ope::Cliente;
use Ope::Buque;
use Ope::Operacion;
use Ope::Sucursal;
use Ope::Calculos;
use Std::HTMLObject;
use Ope::OpeListado;
use File::Copy;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="descargarimagenes";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_operacion_input	= $param->getparam("id");
my $action				= $param->getparam("action");

my $forminput	= Std::Forms->new();

if ( !$action)
{
	$action = 'filtros';
}

$Std::Config::debugging_digikol->ShowOnDebug('Action -> ' . $action . '<br>');
# Valido permisos


# if (!tienePermisos($permisos, $action )) { 
	# # No tiene Permisos...
	# my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
	 
	# $mensaje->setusuario($usuario);
	# $mensaje->settitulo('Descargar Imagenes');
	# $mensaje->setcuerpo("<br> Usted no tiene permisos para realizar esta acción. <br> ");
	# $mensaje->mostrar();

# }




my $txt_errores = "";



# ($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);
# $Std::Config::debugging_digikol->ShowOnDebug('Action -> ' . $action . '<br>');
# $Std::Config::debugging_digikol->ShowOnDebug('txt_errores -> ' . $txt_errores . '<br>');


&PresentoPantalla($action, $txt_errores);
	
exit 1;


sub tienePermisos () {
	my $permisos	    = shift;
	my $action	        = shift;

	my $tienePermiso = 0;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Action -> ' . $action . '<br>');

	if ($action eq 'proformar' or $action eq 'prenominar' or $action eq 'nominar' or $action eq 'generaroc') # Nueva cotizacion
	{
		$tienePermiso = $permisos->tienepermiso('alta');
	} elsif ($action eq 'presubmitted' or $action eq 'submitted' ) {
	    $Std::Config::debugging_digikol->ShowOnDebug( 'Tengo permisos de modificación....');
		$tienePermiso = $permisos->tienepermiso('especial1');
	}elsif ($action eq 'precerrar' or $action eq 'cerrar' ) {
	    $Std::Config::debugging_digikol->ShowOnDebug( 'Tengo permisos de modificación....');
		$tienePermiso = $permisos->tienepermiso('especial3');	
	} elsif ($action eq 'cambio-estado' or $action eq 'cambioaoc' or $action eq 'cambio') {
	    $Std::Config::debugging_digikol->ShowOnDebug( 'Tengo permisos especiales....');
		$tienePermiso = $permisos->tienepermiso('especial2');
	} elsif ($action eq 'descartar') {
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

	my $fechaaux	= Std::Fecha->new();
	
	
	if ($action eq "descargar")
		{			
			my $operacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			
			my $queryst.=" SELECT  id_orden, t_comp, n_comp, cod_provee, id_imagen, " . 
							$fechaaux->getSqlServerSelect('fecha_attached', 'fecha_attached') . " , usuario_attached,
							observaciones, tipo_imagen, id_sucursal";
	        $queryst.=" FROM ImagenesxOpe(" . $id_operacion_input . ")"; 
			if ( $forminput->getfield('h_tipo_imagen'))
			{
					 $queryst.=" WHERE tipo_imagen = '" . $forminput->getfield('h_tipo_imagen') . "' " ;
			}
			if ( $forminput->getfield('h_tipo_comp'))
			{
					 $queryst.=" AND t_comp = '" . $forminput->getfield('h_tipo_comp') . "' " ;
			}			
	        $queryst.=" ORDER BY fecha_attached DESC  "; 
	
		    $Std::Config::debugging_digikol->ShowOnDebug('Query Mov : ' . $queryst . '  <br>');                             
	        my $query		= Std::Query->new($conexionbd->conexion());
	        $query->querymultiple($queryst);
			my $arreglomovxope	= $query->getfilas();		   
	        my $cantmovxope		= $query->getcantfilas();
			
			my $path = 'G:/Servidor/isa/public_html/img_imagenes/' . $id_operacion_input;
					
			my $error;
			mkdir $path or $error = $!;
			unless (-d $path) {
				die "Cannot create directory '$path': $error";
			}
			my $arch_destino 	= "";
			my $arch_origen 	= "";
			 $Std::Config::debugging_digikol->ShowOnDebug('PATH :' . $path . ' <br>'); 
			my $prestadoraux = Ope::Prestador->new($conexionbd->conexion());			 
			for ( my $i=0; $i < $cantmovxope; $i++)
			{
				my $v_pre = "";
				if ( $arreglomovxope->[$i]{'tipo_imagen'} eq 'OPERACION')
				{
					$v_pre = "GEN";
				}else {
					$prestadoraux->getDatosFromCod($arreglomovxope->[$i]{'id_sucursal'},$arreglomovxope->[$i]{'cod_provee'});
					$v_pre = $prestadoraux->getProperty('descripcion');
				}
				
				
				my $new_path = Ope::Documento->getImgRouteView($arreglomovxope->[$i]{'id_imagen'});
								
				$arch_origen = $Std::Config::unidad_disco.'/Servidor/isa/public_html/imagenes/ar'
								. '/' . $new_path .'';
				my $extension = ($arch_origen =~ /(\.[^\.]+)$/) ? $1 : '';

				$arch_destino = 'G:/Servidor/isa/public_html/img_imagenes/' . $id_operacion_input
								. '/' . $v_pre . '_' . $arreglomovxope->[$i]{'id_imagen'} .  $extension. '';
				

				$Std::Config::debugging_digikol->ShowOnDebug('Origen' . $arch_origen . ' <br>');   
				$Std::Config::debugging_digikol->ShowOnDebug('Destino' . $arch_destino . ' <br>');   
				copy($arch_origen, $arch_destino) or die "Copy failed: $!";
			}
			if ($txt_errores)
				{
				 $pantalla = "<span class=\"" . $Std::Theme::EstiloTextoNormal . "\">Se han producido los siguientes errores al submitir la operación:<br><br>" . $txt_errores;
				 $pantalla .= "<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";
				}
			else
				{
					### Incorporo llamada para mandar mail....
					# my $opelistaux	= Ope::OpeListado->new($conexionbd->conexion(), $operacion->getProperty('id_operacion'));
					# $opelistaux->ArmoArchivos();
					
					$pantalla = "Descarga exitosa!!..<br><br><a href=\"" . $Ope::Config::cgicotizar . "?action=view&id=" . $operacion->getProperty('id_operacion') . "\">Click Aquí</a> para volver a la operación";							
					
				}
		}
	elsif ($action eq "verificarimg")
		{
			my $camposform;
			my $validaciones="";
			
			if ( !$id_operacion_input)
				{ $id_operacion_input = $forminput->getfield('id_operacion');}
			
			$Std::Config::debugging_digikol->ShowOnDebug('descargar--> Operacion =>>>>' . $id_operacion_input . ' <br>');	

			my $tempform = Std::Template->new();
			$tempform->setruta($Ope::Config::formdescarga);
			$tempform->setheaderhtml(0);

			my $cotizacion	= Ope::Operacion->new($conexionbd->conexion(),$id_operacion_input);
			$camposform->{'nro_ext_operacion'}	= $cotizacion->getProperty('nro_ext_operacion');
			
			
			my $queryst.=" SELECT  id_orden, t_comp, n_comp, cod_provee, id_imagen, " . 
							$fechaaux->getSqlServerSelect('fecha_attached', 'fecha_attached') . " , usuario_attached,
							observaciones, tipo_imagen, id_sucursal";
	        $queryst.=" FROM ImagenesxOpe(" . $id_operacion_input . ")"; 
			if ( $forminput->getfield('tipo_imagen'))
			{
					 $queryst.=" WHERE tipo_imagen = '" . $forminput->getfield('tipo_imagen') . "' " ;
			}
			if ( $forminput->getfield('tipo_comp'))
			{
					 $queryst.=" AND t_comp = '" . $forminput->getfield('tipo_comp') . "' " ;
			}			
	        $queryst.=" ORDER BY fecha_attached DESC  "; 
	
		    $Std::Config::debugging_digikol->ShowOnDebug('Query Mov : ' . $queryst . '  <br>');                             
	        my $query		= Std::Query->new($conexionbd->conexion());
	        $query->querymultiple($queryst);
			my $arreglomovxope	= $query->getfilas();		   
	        my $cantmovxope		= $query->getcantfilas();
			
			
			if ( $cantmovxope == 0 )
			{
				$camposform->{'txt_errores'}	= "No hay imagenes para esta operacion";
			}else {
			
				$camposform->{'txt_errores'}	= "";
			}
			#==== Campo tipo_imagen
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','h_tipo_imagen');
			$campoaux->setproperty('value',$forminput->getfield('tipo_imagen'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);

			my $campos_hidden= $campoaux->gethtml();
			
			#==== Campo tipo_comp
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','hidden');
			$campoaux->setproperty('name','h_tipo_comp');
			$campoaux->setproperty('value',$forminput->getfield('tipo_comp'));
			my $atributos=undef;
			$campoaux->setproperty('atributos',$atributos);
			
			 $campos_hidden.= $campoaux->gethtml();
			
			$camposform->{'tabla_comprobantes'}	= &armoTablaComprobantes($arreglomovxope, $cantmovxope) . 
													$campos_hidden;
			
			#==== Botóns
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Descargar');
			$camposform->{'action_form'}	= $Ope::Config::cgidescargarimg . "?action=descargar&id=" . $id_operacion_input;
			$camposform->{'boton'} 	= $campoaux->gethtml();
				
					
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "filtros")
		{
		    # -- --------------------------------------
            # -- buscar : Acción de Selección de la operación a preliquidar
            # -- --------------------------------------
    
			my $tempform = Std::Template->new();

			$tempform->setruta($Ope::Config::formsfiltrosdescarga);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
			
			my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());
					
			#==== Tipo de Comprobante
			my $v_combo_operacion		    = $operacionaux->ArmoComboOperaciones("'OC','SB'");
			$camposform->{'id_operacion'}	= $v_combo_operacion->gethtml('Y', '', 'value', 'asc');

            #==== Proveedor
			### Tiene que ser un combo asociado con la operacion..
			
			#==== Tipo imagen
			my $v_tipo_imagen	= &ArmoComboTipoImagen('tipo_imagen', '');
			$camposform->{'tipo_imagen'}= $v_tipo_imagen->gethtml('N');
			
			#==== comprobantes
			my $v_comprobantes	= &ArmoComboTipoComp('tipo_comp', '');
			$camposform->{'tipo_comp'}= $v_comprobantes->gethtml('Y');
			
			#==== Boton Submit
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Siguiente');
			$camposform->{'boton'} 	= $campoaux->gethtml();

			$camposform->{'action_form'}	= $Ope::Config::cgidescargarimg . "?action=verificarimg";

			#my $campoaux = Std::HTMLObject->new();
			#$camposform->{'validaciones'}	=  $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
	}	
	
			
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Descarga de imagenes de operacion');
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

	if ($nextaction eq "nominar")
		{

			 if (!($forminput->getfield('nro_ext_operacion')))
			 	{
				 $txt_errores .= "Debe ingresar el Nro de la Operación.<br>\n";
				 $nextaction = 'prenominar';

				 return $action, $txt_errores;
			 	}
			 if (($forminput->getfield('h_id_buque') eq 0 ))
			 	{
					if (!$forminput->getfield('buque_nuevo'))
					{
						$Std::Config::debugging_digikol->ShowOnDebug('Nominar--buque_nuevo en if 2  : >' . $forminput->getfield('buque_nuevo') . 'x' );
						$txt_errores .= "No se puede nominar una operación sin buque. Asigne un buque.<br>\n";
						$nextaction = 'prenominar';
						$Std::Config::debugging_digikol->ShowOnDebug('txt_errores  : >' . $txt_errores );
						##return $action, $txt_errores;
					}	
			 	}

			if ( $forminput->getfield('h_id_cliente') eq $Ope::Config::cliente_generico_ar)
			 	{
					if (!$forminput->getfield('cliente_nuevo'))
					{
						$Std::Config::debugging_digikol->ShowOnDebug('Nominar--buque_nuevo en if 2  : >' . $forminput->getfield('cliente_nuevo') . 'x' );
						$txt_errores .= " No se puede nominar una operación sin cliente. Asigne un cliente  <br>\n";
						$nextaction = 'prenominar';
					}	
				 ##return $action, $txt_errores;
			 	}			
				
			#=== Cargo el Array de Puertos
			my $query= Std::Query->new($conexiondb);
			my $registro=$query->queryrecord("SELECT * FROM isa_operaciones_cab WHERE nro_ext_operacion = '" . $forminput->getfield('nro_ext_operacion') . "' ");		

			if ($registro->{'nro_ext_operacion'})
			 	{
				 $txt_errores .= "Ya existe una Operación con el Nro " . $registro->{'nro_ext_operacion'} . "<br>\n";
				 $nextaction = 'prenominar';

				 ##return $action, $txt_errores;
			 	}
			

		}

   return $nextaction, $txt_errores;
}

sub ArmoComboTipoImagen {

	my $id_name			= shift;
	my $tipo_imagen		= shift;
	

	
	my $combotipo= Std::ComboOpciones->new($id_name, $tipo_imagen);
	$combotipo->addopcion('COMPROBANTE','Comprobantes');
	$combotipo->addopcion('OPERACION','Generales');
	
	
	return $combotipo;
}

sub ArmoComboTipoComp {

	my $id_name			= shift;
	my $tipo_comp		= shift;
	

	
	my $combotipo= Std::ComboOpciones->new($id_name, $tipo_comp);
	$combotipo->addopcion('FAC','Facturas');
	$combotipo->addopcion('N/C','Notas de crédito');
	$combotipo->addopcion('NCI','Notas de crédito Interna');
	$combotipo->addopcion('PRO','Pro');
	$combotipo->addopcion('N/D','Notas de débito');
	
	return $combotipo;
}

sub armoTablaComprobantes 
{

	my $arreglomovxope	= shift;
	my $cantmovxope		= shift;

	my $listado_html = "<table border=1 cellpadding=0 cellspacing=0 width=\"95%\">\n";
	$listado_html .= "<tr>\n";
	
	#==== Header de la Columna Nombre Proveedor
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_tipo_imangen');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Tipo Imagen');
	my $atributos=undef;
	$atributos->{'size'}='25';
	$atributos->{'maxlength'}='25';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
			
	#==== Header de la Columna Nombre Proveedor
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nombre_provee');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Proveedor');
	my $atributos=undef;
	$atributos->{'size'}='600';
	$atributos->{'maxlength'}='600';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Tipo Comprobante
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_t_comp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Tipo');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Numero
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_n_comp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nro.');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Numero
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_observaciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Observación');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	$listado_html .= "</tr>\n";
	
	for (my $x_comprobantes=0; $x_comprobantes<$cantmovxope; $x_comprobantes++)
	{
	 
		$listado_html .= "<tr>\n";
		my $proveedoraux = Ope::Prestador->new($conexionbd->conexion());
		$proveedoraux->getDatosFromCod($arreglomovxope->[$x_comprobantes]{'id_sucursal'},$arreglomovxope->[$x_comprobantes]{'cod_provee'});
		
		#==== Detalle de la Columna Nombre Proveedor
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tipo_imagen_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglomovxope->[$x_comprobantes]{'tipo_imagen'});
		my $atributos=undef;
		$atributos->{'size'}='1000';
		$atributos->{'maxlength'}='1000';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Nombre Proveedor
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nombre_provee_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content', $proveedoraux->getProperty('descripcion'));
		my $atributos=undef;
		$atributos->{'size'}='1000';
		$atributos->{'maxlength'}='1000';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
			
		#==== Detalle de la Columna Tipo
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tipo_' . $x_comprobantes);
		$tag->setproperty('clasecss', $Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglomovxope->[$x_comprobantes]{'t_comp'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
		#==== Detalle de la Columna Nro.
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nro_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglomovxope->[$x_comprobantes]{'n_comp'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Nro.
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','observ_' . $x_comprobantes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arreglomovxope->[$x_comprobantes]{'observaciones'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
	} ## For de comprobantes.

    
	$Std::Config::debugging_digikol->ShowOnDebug('Cantidad de comprobantes antes de imprimir:  ' . $cantmovxope .  " <br>");	
	if ($cantmovxope eq  0)
		{$listado_html .= "No hay comprobantes.";}
	$listado_html.='</table>';	
	
	return $listado_html;
}

1;