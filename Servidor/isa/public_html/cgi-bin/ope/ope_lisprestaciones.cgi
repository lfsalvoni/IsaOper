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
use Ope::Sucursal;
use Std::HTMLObject;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="lisprestaciones";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $action				= $param->getparam("action");

if (!($action))
	{$action = "filtros";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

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

	if ($action eq "filtros")
		{
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formlisprestaciones);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
					
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion()); 
			(	$camposform->{'id_sucursal'},
				$camposform->{'proveedor'},
				$camposform->{'articulo'},
				$camposform->{'script_combos'})= $sucursal_aux->armoComboSucursalesProveeItems(
															  1
															, $forminput->getfield('proveedor')
															, $forminput->getfield('articulo')
															, 'id_sucursal' 
															, 'proveedor'
															, 'articulo'
															, 'prestaciones'
															, $usuario->getProperty('id_usuario'));		
			#==== Combo Proveedores
			# my $v_combo_proveedores	= Std::ComboTabla->new($conexionbd->conexion(),'proveedor', $Tango::Config::tablaproveedores , $Tango::Config::campo_id_proveedor , $Tango::Config::campo_desc_proveedor, $forminput->getfield('proveedor'),'','');
			# $camposform->{'proveedor'}= $v_combo_proveedores->gethtml('Y');

			#==== Combo Artículos
			# my $v_combo_articulo	= Std::ComboTabla->new($conexionbd->conexion(),'articulo', 'isa_items', 'id_item' , 'descripcion', $forminput->getfield('articulo'),'','');
			# $camposform->{'articulo'}= $v_combo_articulo->gethtml('Y');

			#==== Combo Puertos
			# my $v_combo_puertos	= Std::ComboTabla->new($conexionbd->conexion(),'puerto', 'isa_puertos', 'id_puerto' , 'descripcion', $forminput->getfield('puerto'),'','');
			# $camposform->{'puerto'}= $v_combo_puertos->gethtml('Y');

			#==== Combo Default
			$camposform->{'default'}		= &ArmoComboDefault($forminput->getfield('default'));
			
			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Prestadores');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgilisprestaciones . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "listar")
		{			
			#Grabo la cotización por Default
			#=== Cargo el Array de Puertos

			my $fechaaux = Std::Fecha->new();
			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(), $forminput->getfield('id_sucursal'));
			
			my $queryst="";
			$queryst.="SELECT ";
			$queryst.=" prov." . $Tango::Config::campo_id_proveedor. " as codigo_proveedor, ";
			$queryst.=" prov." . $Tango::Config::campo_desc_proveedor . " as nombre_proveedor, ";
			$queryst.=" isa_items.id_item				 	as id_item, ";
			$queryst.=" isa_items.descripcion			 	as desc_item, ";
			$queryst.=" isa_items.forma_calculo			 	as forma_calculo, ";
			$queryst.=" isa_prestaciones.id_puerto			as id_puerto, ";
			$queryst.=" isa_puertos.descripcion				as desc_puerto, ";
			$queryst.=" isa_prestaciones.precio_unitario	as precio, ";
			$queryst.=" isa_prestaciones.bonificacion_isa	as bonificacion_isa, ";
			$queryst.=" isa_prestaciones.prestador_default	as prestador_default, ";
			$queryst.=" isa_prestaciones.id_sucursal		as id_sucursal ";
			$queryst.="FROM ";
			$queryst.="	" . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaproveedores . " prov , ";
			$queryst.="  isa_items, ";
			$queryst.="  isa_prestaciones ";
			$queryst.="      LEFT OUTER JOIN isa_puertos ON isa_puertos.id_puerto		= isa_prestaciones.id_puerto ";
			$queryst.="WHERE isa_items.id_item				= isa_prestaciones.id_item ";
			$queryst.="  AND isa_items.id_sucursal			= isa_prestaciones.id_sucursal ";
			$queryst.="  AND isa_prestaciones.id_proveedor	= prov." . $Tango::Config::campo_id_proveedor;
			$queryst.="  AND isa_prestaciones.id_sucursal	= " . $forminput->getfield('id_sucursal');

			

			if ($forminput->getfield('proveedor'))
				{$queryst.="  AND isa_prestaciones.id_proveedor= " . $forminput->getfield('proveedor');}

			if ($forminput->getfield('articulo'))
				{$queryst.="  AND isa_items.id_item = " . $forminput->getfield('articulo');}	
					
			if ($forminput->getfield('default'))
				{$queryst.="  AND isa_prestaciones.prestador_default = '" . $forminput->getfield('default') . "' ";}	

			$Std::Config::debugging_digikol->ShowOnDebug('Query Proveedor: ' . $queryst . '<br>');	
			$queryst.="  ORDER BY nombre_proveedor , desc_item, desc_puerto ";
					
			
			my $queryitems	= Std::Query->new($conexionbd->conexion());
			$queryitems->querymultiple($queryst);
			my $arregloitems	= $queryitems->getfilas();		   
			my $cantitems		= $queryitems->getcantfilas();

			my $obj_prestador = Ope::Prestador->new($conexionbd->conexion());				
		    my $listado_html	="";
		
		    $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width=\"95%\">\n";
		    $listado_html .= "<tr>\n";

			#==== Header de la Columna Sucursal
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_suc');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Sucursal');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Header de la Columna Articulo
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_item');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Item');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		
			#==== Header de la Columna Puerto
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Puerto');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		
			#==== Header de la Columna Proveedor
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_proveedor');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Proveedor');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		
			#==== Header de la Columna Precio
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_precio');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content','Precio');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		
			#==== Header de la Columna Bonificacion
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_bonificacion');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
			$tag->setproperty('content','Bonificación a ISA');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		
			#==== Header de la Columna Default
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_default');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Def');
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
		
		    for (my $x_items=0; $x_items<$cantitems; $x_items++)
			 {
		        $listado_html .= "<tr>\n";
				
				#==== Detalle de la Columna Proveedor
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','suc_' . $x_items);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content', $sucursal_aux->getProperty('nombre_sucursal'));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna item
				
				### Seteo imagen para el boton de Ayuda de Artículos
				my $tagimghelp	= Std::HTMLObject->new();	
				$tagimghelp->setproperty('tipo','img');
				$tagimghelp->setproperty('name','img_help');
				$tagimghelp->setproperty('alt','Ver más información del Artículo');
				my $atributos=undef;
				$atributos->{'height'}='20';
				$atributos->{'border'}='0';
				$tagimghelp->setproperty('src',$Std::Theme::botonhelp);
				$tagimghelp->setproperty('atributos',$atributos);	
				# my $linktag = Std::HTMLObject->new();	
				# $linktag->setproperty('tipo', 'link');
				# $linktag->setproperty('name', 'linkinfoarticulo');
				# $linktag->setproperty('href', "javascript:AbroPopupViewEntidad('items','" . 
												# $arregloitems->[$x_items]{'id_item'} . "');");
				# $linktag->setproperty('content',$tagimghelp->gethtml());
				# my $atributos=undef;
				# $linktag->setproperty('atributos',$atributos);

				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','item_' . $x_items);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arregloitems->[$x_items]{'desc_item'} );
											### . " " . $linktag->gethtml());
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
		
				#==== Detalle de la Columna Puerto
				my $content = $arregloitems->[$x_items]{'desc_puerto'};
				if ($content eq "")
					{
						if ($arregloitems->[$x_items]{'id_puerto'} eq "GEN")
							{$content = "Todos los Puertos";}
						else
							{$content = "Puerto desconocido: ".$arregloitems->[$x_items]{'id_puerto'};}
					}
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','puerto_' . $x_items);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Proveedor
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','item_' . $x_items);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arregloitems->[$x_items]{'nombre_proveedor'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Precio
				my $content="";
				if ($arregloitems->[$x_items]{'forma_calculo'} eq "SI")
					{$content="x Sistema";}
				else
					{
						my $numero = Std::Numero->new($arregloitems->[$x_items]{'precio'});
						$content=$numero->FormatoNumero('MONEDA');
					}
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','precio' . $x_items);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
		
				#==== Detalle de la Columna Bonificacion
				my $content="";
				my $numero = Std::Numero->new($arregloitems->[$x_items]{'bonificacion_isa'} / 100);
				$content=$numero->FormatoNumero('PORCENTAJE');
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','bonificacion' . $x_items);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
		
				#==== Detalle de la Columna Default
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','default_' . $x_items);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$arregloitems->[$x_items]{'prestador_default'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
		
				#==== Detalle de la Columna Acciones
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','acciones_' . $x_items);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$obj_prestador->getBotonera(
										$arregloitems->[$x_items]{'id_sucursal'},
										$arregloitems->[$x_items]{'codigo_proveedor'},
										$arregloitems->[$x_items]{'id_item'},
										$arregloitems->[$x_items]{'desc_item'}));
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
		
			   $listado_html .= "</tr>\n";
			 }
		
		   $listado_html .= "</table>\n";

			if ($cantitems == 0)
				{$pantalla = "No hay prestaciones.";}
			else
				{$pantalla = $listado_html;}			
		}
	else
		{my $pantalla = "Acción Inválida";}
		
	#===== ARMO PANTALLA

	my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	$mensaje->setusuario($usuario);
	$mensaje->settitulo('Listados de prestaciones');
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

sub ArmoComboDefault {
	my $selected		= shift;
	
	if (!$selected)
		{ $selected = 'S'; }

	my $combotipo= Std::ComboOpciones->new('default',$selected); 

	$combotipo->addopcion('S','Por Defecto');
	$combotipo->addopcion('N','Alternativo');
	

	return $combotipo->gethtml('Y');
}

1;
