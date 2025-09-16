#!/usr/bin/perl 
##############################################################################
# Nombre Clase: 		Documento
# Ubicación:		Ope
# Descripción: 		Administra Documentos
#
# Version:			1.00
# Fecha de Release:	05/09/2010
# Autor:			Martha Quinteros
##############################################################################
package Ope::Documento;
use strict;
use Std::Numero;
use Ope::Config;
use Cmp::Comprobantes_Web;

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_sucursal		= shift;
	my $id_imagen		= shift;	
	

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ($id_imagen ne "" ) {
		$object->getDatosImagen($id_sucursal, $id_imagen);
	}
	else {
		$object->inicializoImagen();
	}

	return $object;
}

sub getDatosImagen {
	my $object      	= shift;
	my $id_sucursal		= shift;
	my $id_imagen 		= shift;
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT ioi.*, isuc.nombre_sucursal ";
	$queryst.=" FROM isa_operaciones_imagenes ioi, isa_sucursales isuc ";
	$queryst.=" WHERE ioi.id_imagen = '" . $id_imagen . "' ";
	## $queryst.="   AND ioi.id_sucursal = '" . $id_sucursal . "' ";
	$queryst.="   AND ioi.id_sucursal =  isuc.id_sucursal ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Query Documento : ' 
						. $queryst . " --- "  . '<br>');

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_imagen',			$query_rec->{'id_imagen'} );
	$object->setProperty('id_sucursal',			$query_rec->{'id_sucursal'} );
	$object->setProperty('nombre_sucursal',		$query_rec->{'nombre_sucursal'} );
	$object->setProperty('id_operacion', 	  	$query_rec->{'id_operacion'} );
	$object->setProperty('tipo_imagen', 	  	$query_rec->{'tipo_imagen'} );
	$object->setProperty('parada', 				$query_rec->{'parada'} );
	$object->setProperty('linea', 				0 );
	$object->setProperty('id_item', 			0 );
	$object->setProperty('t_comp',  			$query_rec->{'t_comp'} );
	$object->setProperty('n_comp', 	 			$query_rec->{'n_comp'} );
	$object->setProperty('cod_provee',			$query_rec->{'cod_provee'} );
	$object->setProperty('fecha_attached',   	$query_rec->{'fecha_attached'} );
	$object->setProperty('usuario_attached', 	$query_rec->{'usuario_attached'} );
	$object->setProperty('observaciones', 		$query_rec->{'observaciones'} );

	
	return 1;
}

sub inicializoImagen{
	my $object = shift;

	$object->setProperty('id_imagen',			'' );
	$object->setProperty('id_sucursal',			'' );
	$object->setProperty('id_operacion', 	  	'' );
	$object->setProperty('tipo_imagen', 	  	'' );
	$object->setProperty('parada', 				'' );
	$object->setProperty('linea', 				0 );
	$object->setProperty('id_item', 			0 );
	$object->setProperty('t_comp',  			'' );
	$object->setProperty('n_comp', 	 			'');
	$object->setProperty('cod_provee',			'' );
	$object->setProperty('fecha_attached',   	'' );
	$object->setProperty('usuario_attached', 	'' );
	$object->setProperty('observaciones', 		'' );

	return 1;
}

sub getProperty {
	my $object = shift;
	my $campo  = shift;

	return $object->{$campo};
}

sub setProperty {
	my $object = shift;
	my $campo  = shift;
	my $valor  = shift;
	$object->{$campo} = $valor;
	return $object->{$campo};
}

sub insert_imagen {
	my $object        = shift;
	
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	
	#===========================================
	# Grabo la Tabla de Imagenes
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_operaciones_imagenes ( ";
	$txtconsulta .= "   id_imagen, ";
	$txtconsulta .= "   id_sucursal, ";
	$txtconsulta .= "   id_operacion, ";
	$txtconsulta .= "   tipo_imagen, ";
	$txtconsulta .= "   parada, ";
	$txtconsulta .= "   linea, ";
	$txtconsulta .= "   id_item, ";
	$txtconsulta .= "   t_comp, ";
	$txtconsulta .= "   n_comp, ";
	$txtconsulta .= "   cod_provee, ";
	$txtconsulta .= "   fecha_attached, ";
	$txtconsulta .= "   usuario_attached, ";
	$txtconsulta .= "   observaciones ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    '" . $object->getProperty('id_imagen') 				. 	"' ,";
	$txtconsulta .= "   " 	. $object->getProperty('id_sucursal') 				. 	",";
	$txtconsulta .= "   " 	. $object->getProperty('id_operacion') 				. 	",";
	$txtconsulta .= "   '" 	. $object->getProperty('tipo_imagen') 				. 	"',";
	$txtconsulta .= "    " 	. $object->getProperty('parada') 					 . 	" ,";
	$txtconsulta .= "    " 	. $object->getProperty('linea')						 .  " ,";
	$txtconsulta .= "    " 	. $object->getProperty('id_item')					 .  " ,";
	$txtconsulta .= "   '" 	. $object->getProperty('t_comp')						 .  "', ";
	$txtconsulta .= "   '" 	. $object->getProperty('n_comp')						 .  "', ";
	$txtconsulta .= "   '" 	. $object->getProperty('cod_provee')					 .  "', ";
	$txtconsulta .= "   " 	. 'getdate()'					 	. " , ";
	$txtconsulta .= "   '" 	. $object->getProperty('usuario_attached')			 .  "', ";
	$txtconsulta .= "   '" 	. $object->getProperty('observaciones')				 .  "' ";
	$txtconsulta .= " ) ";

	my $result =$query->ejecuta($txtconsulta);		
	$Std::Config::debugging_digikol->ShowOnDebug('Insert IMAGEN!!!!! : (' . $txtconsulta . ") --- "  . '<br>');
	return $result;
}

sub existeImagen() {
	my $object			= shift;
	
    
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $result = "";

	$queryst.="SELECT 'Y' existe ";
	$queryst.=" FROM ";
	$queryst.="  isa_operaciones_imagenes ";
	$queryst.=" WHERE id_imagen = '" . $object->getProperty('id_imagen') . "' ";
	###$queryst.="  AND  id_sucursal = '" . $object->getProperty('id_sucursal') . "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Existe esta Imagen !!!!! : ' . $queryst . " --- "  . '<br>');
	my $existe_rec 			= $query->queryrecord($queryst);
	
	$Std::Config::debugging_digikol->ShowOnDebug('Existe esta Imagen  2 !!!!! : ' .  $existe_rec->{'existe'} . " --- "  . '<br>');
	return $existe_rec->{'existe'} ;
	
}	

sub existeArchivoImagen() {
	my $object			= shift;
	my $cod_barras		= shift;
	
    ## No modifico esta función hasta separar los directorios.
	my $dir_img = "";
	my $arch = "";
	$Std::Config::debugging_digikol->ShowOnDebug('Sucursal en existe archivo : ' . $object->getProperty('id_sucursal') . 
													" --- "  . '<br>');
	if ( $object->getProperty('id_sucursal') eq 1 )
	{
		###AR
		my $new_path = $object->getImgRouteView($cod_barras);
		$arch = $new_path;
	} elsif (	$object->getProperty('id_sucursal') eq 2 )
	{	
		###UK
		$Std::Config::debugging_digikol->ShowOnDebug('Path diruk en existe archivo : ' . $Ope::Config::dirimagenes_uk . 
													" --- "  . '<br>');
		$arch = $Ope::Config::dirimagenes_uk . '/' . $cod_barras . '.pdf';
		
	}	
	elsif (	$object->getProperty('id_sucursal') eq 3 )
	{		
		###UY
		$arch = $Ope::Config::dirimagenes_uy . '/' . $cod_barras . '.pdf';
	} elsif 	( $object->getProperty('id_sucursal') eq 4)
	{
		$arch =  $Ope::Config::dirimagenes_ch .  '/' . $cod_barras . '.pdf';
	} elsif 	( $object->getProperty('id_sucursal') eq 5)
	{
		$arch =  $Ope::Config::dirimagenes_idx .  '/' . $cod_barras . '.pdf';
	}elsif 	( $object->getProperty('id_sucursal') eq 6)
	{
		$arch = $Ope::Config::dirimagenes_uy . '/' . $cod_barras . '.pdf';
	}elsif 	( $object->getProperty('id_sucursal') eq 8)
	{
		$arch = $Ope::Config::dirimagenes_uy . '/' . $cod_barras . '.pdf';
	}elsif (	$object->getProperty('id_sucursal') eq 10 )
	{		
		###UY
		$arch = $Ope::Config::dirimagenes_ush . '/' . $cod_barras . '.pdf';
	}	else {
		my $new_path = $object->getImgRouteView($cod_barras);
		$arch = $new_path;
	}	
	$Std::Config::debugging_digikol->ShowOnDebug('ARCHIVO : ' . $arch . " --- "  . '<br>');
	
	unless (-e $arch) {
		$Std::Config::debugging_digikol->ShowOnDebug('El archivo no existe !!!!! : ' . $arch . " --- "  . '<br>');
		return 0;
	} 
	
	$Std::Config::debugging_digikol->ShowOnDebug('El archivo existe !!!!! : ' . $arch . " --- "  . '<br>');
	return 1;
	
}	
sub borrarImagen() {
	my $object			= shift;
	
    
	my $queryst="";
	my $query	= Std::Query->new($object->{'CONEXION'});		
	$query->inittran(); 
	my $result = "";
	my $comprobanteaux;
	my $tipo_comp =  $object->getProperty('t_comp');
	
	
	if ( $tipo_comp eq 'N/C')
	{
		$tipo_comp = 'NC';
	}	
	
	if ( $tipo_comp eq 'N/D')
	{
		$tipo_comp = 'ND';
	}	
	### Consulto si es una imagen de la web. En ese caso cambio el estado del comprobante a 
	### En Proceso
	my $id_comprobante =  substr($object->getProperty('id_imagen') ,1);
	
	$queryst ="select id_comprobante ";
	$queryst.=" FROM ";
	$queryst.="  isa_comprobantes.dbo.cmp_comprobantes_web ";
	$queryst.=" WHERE id_comprobante 	= '" . $id_comprobante . "' ";
	$queryst.=" AND cod_tipo_comprobante 	= '" . $tipo_comp . "' ";
	$queryst.="  AND nro_comprobante  		= '" . $object->getProperty('n_comp') . "' ";
	$queryst.="  AND cod_provee  	= '" . $object->getProperty('cod_provee') . "' ";
	my $existe_rec 			= $query->queryrecord($queryst);
	$Std::Config::debugging_digikol->ShowOnDebug('Documento.pm -- BorrarImagen --> ID COmprobante : ' .  $existe_rec->{'id_comprobante'} . " --- "  . '<br>');
	if ( $existe_rec->{'id_comprobante'} )
	{
		### Tengo que modificar el estado del comprobante a enproceso
		$comprobanteaux = Cmp::Comprobantes_Web->new( $object->{'CONEXION'}, 
									$existe_rec->{'id_comprobante'});
		$comprobanteaux->setenproceso();
		my $resultado = $comprobanteaux->setenproceso();

	}

	$Std::Config::debugging_digikol->ShowOnDebug('Documento.pm -- BorrarImagen --> Consulta : ' . $queryst . " --- "  . '<br>');
	
	

	$queryst ="DELETE ";
	$queryst.=" FROM ";
	$queryst.="  isa_operaciones_imagenes ";
	$queryst.=" WHERE id_imagen = '" . $object->getProperty('id_imagen') . "' ";
	$queryst.="  AND id_sucursal = '" . $object->getProperty('id_sucursal') . "' ";
	$Std::Config::debugging_digikol->ShowOnDebug('Borro imagen !!!!! : ' . $queryst . " --- "  . '<br>');
	
	
	$result = $query->ejecutatran($queryst);

	if ( $tipo_comp eq 'N/D' or $tipo_comp eq 'ND')
	{
		$queryst ="	DELETE FROM [isa].[dbo].[isa_nd_rel_stk_oc_det]
					WHERE [id_nd_rel_stk_oc_cab] IN (
						SELECT [id_nd_rel_stk_oc_cab]
						FROM [isa].[dbo].[isa_nd_rel_stk_oc_cab]
						WHERE [id_sucursal] = '" . $object->getProperty('id_sucursal') . "'
						AND [t_comp] = '" . $object->getProperty('t_comp') . "'
						AND [n_comp] = '" . $object->getProperty('n_comp') . "'
						AND [cod_provee] = '" . $object->getProperty('cod_provee') . "'
					) ";
		$Std::Config::debugging_digikol->ShowOnDebug('Borro relacion nd det !!!!! : ' . $queryst . " --- "  . '<br>');
		
		
		$result .= $query->ejecutatran($queryst);

		$queryst ="	DELETE FROM [isa].[dbo].[isa_nd_rel_stk_oc_cab]
					WHERE [id_sucursal] = '" . $object->getProperty('id_sucursal') . "'
					AND [t_comp] = '" . $object->getProperty('t_comp') . "'
					AND [n_comp] = '" . $object->getProperty('n_comp') . "'
					AND [cod_provee] = '" . $object->getProperty('cod_provee') . "' ";
		$Std::Config::debugging_digikol->ShowOnDebug('Borro relacion nd cab !!!!! : ' . $queryst . " --- "  . '<br>');
		
		
		$result .= $query->ejecutatran($queryst);
	
	}	
		
	if ( !$result ) 
	{
			$query->committran(); 
	}	
	return $result;
	
}	

# sub GetDocumentosAsociados() {
	# my $object			= shift;
	
		
	# my $queryst="";

	# Muestro todas las imagenes de la operación por tipo de imagen. No tomo encuenta la sucursal.
	# $queryst ="SELECT * ";
	# $queryst.="FROM isa_operaciones_imagenes ";
	# $queryst.="WHERE id_operacion 					= " . $object->getProperty('id_operacion');
	# $queryst.=" AND  tipo_imagen  = '" . $object->getProperty('tipo_imagen') . "' ";
	# $queryst.=" ORDER BY cod_provee, t_comp, n_comp ";
	# $Std::Config::debugging_digikol->ShowOnDebug('query documentos:' . $queryst  . ' <br>');		
	# my $queryitems		= Std::Query->new($object->{'CONEXION'});
	# $queryitems->querymultiple($queryst);
	# my $arregloitems	= $queryitems->getfilas();
	# my $cantitems   	= $queryitems->getcantfilas();

	# return ( $arregloitems, $cantitems);
# }	

sub getDatosDocumentos() {
	my $object			= shift;
	my $tipo			= shift;
	
	my $queryst="";

	$queryst ="SELECT * ";
	$queryst.="FROM isa_operaciones_imagenes ";
	$queryst.="WHERE id_operacion 					= " . $object->getProperty('id_operacion');
	if ( $tipo ){
		$queryst.=" AND  tipo_imagen  = '" . $tipo . "' ";
	}	
	$Std::Config::debugging_digikol->ShowOnDebug('Documento.pm -->getDatosDocumentos :' . $queryst  . ' <br>');		
	my $queryitems		= Std::Query->new($object->{'CONEXION'});
	$queryitems->querymultiple($queryst);
	my $arregloitems	= $queryitems->getfilas();
	my $cantitems   	= $queryitems->getcantfilas();
	
    return $arregloitems, $cantitems;
}	
	
sub GetTablaDocumentos() {
	my $object			= shift;
	my $action			= shift;
	my $tipo			= shift;
	
	my $queryst="";

	$queryst ="SELECT * ";
	$queryst.="FROM isa_operaciones_imagenes ";
	if ( $tipo eq 'FULL' ){
		$queryst.=" WHERE id_imagen 		= '" . $object->getProperty('id_imagen') . "' ";
		$queryst.="   AND id_sucursal		= '" . $object->getProperty('id_sucursal') . "' ";
	}else{	
		$queryst.="WHERE id_operacion 					= " . $object->getProperty('id_operacion');
		$queryst.=" AND  tipo_imagen  = '" . $object->getProperty('tipo_imagen') . "' ";
		if ( $object->getProperty('tipo_imagen') eq 'PUERTO')
			{	$queryst.=" AND  parada 					= " . $object->getProperty('parada');}
	}	
	$Std::Config::debugging_digikol->ShowOnDebug('query documentos:' . $queryst  . ' <br>');		
	my $queryitems		= Std::Query->new($object->{'CONEXION'});
	$queryitems->querymultiple($queryst);
	my $arregloitems	= $queryitems->getfilas();
	my $cantitems   	= $queryitems->getcantfilas();
	$Std::Config::debugging_digikol->ShowOnDebug('Recorro registros:' . $queryst  . ' <br>');	
    my $listado_html	="";
    my $validaciones	="";

    $listado_html .= "<table border=\"1\" cellpadding=\"1\" cellspacing=\"1\" width = \"99%\">\n";
	$listado_html .= "<tr>\n";
    #==== Header de la Columna Id de imagen
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_id_imagen');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','ID imagen');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	if ( $tipo eq 'FULL')
	{
		#==== Header de la Columna Operacion
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_operacion');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Operacion');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Header de la Columna Puerto
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_Puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Puerto');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Header de la Columna Id de imagen
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_comprobante');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Comprobante');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Header de la Columna Id de imagen
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tit_proveedor');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
			$tag->setproperty('content','Proveedor');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	}		
	#==== Header de la Columna observaciones
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_observaciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Observaciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Fecha Attached
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha Attach');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Usuario Attached
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_usuario');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Usuario Attach');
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
    for (my $x_items=0; $x_items<$cantitems; $x_items++)
	{
        $listado_html .= "<tr>\n";

		my $documentoaux = Ope::Documento->new( $object->{'CONEXION'}, 
						$arregloitems->[$x_items]{'id_sucursal'},
						$arregloitems->[$x_items]{'id_imagen'});
						
		#==== Detalle de la Columna imagen
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','idimagen_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arregloitems->[$x_items]{'id_imagen'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		if ( $tipo eq 'FULL'){
				#==== Detalle de la Columna Operacion
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','idoperacion_' . $x_items);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
				$tag->setproperty('content',$arregloitems->[$x_items]{'id_operacion'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna puerto
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','idpuerto_' . $x_items);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
				$tag->setproperty('content',$arregloitems->[$x_items]{'parada'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna Comprobante
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','idcomprobante_' . $x_items);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
				$tag->setproperty('content',$arregloitems->[$x_items]{'t_comp'} . '.' . $arregloitems->[$x_items]{'n_comp'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				#==== Detalle de la Columna imagen
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','idproveedor_' . $x_items);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
				$tag->setproperty('content',$arregloitems->[$x_items]{'cod_provee'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
		}
		#==== Detalle de la Columna observaciones
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','observaciones_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arregloitems->[$x_items]{'observaciones'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna fecha attached
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fecha_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arregloitems->[$x_items]{'fecha_attached'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','usuario_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChico);
		$tag->setproperty('content',$arregloitems->[$x_items]{'usuario_attached'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

			
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content', $documentoaux->getBotoneraImagenes());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
	}

   #==== Imprimo Fila Final
   if ($cantitems == 0)
   	{
		#==== Operación sin ítems
	   $listado_html .= "<tr>\n";

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','no_hay_items');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Esta Operación aún no documentos generales adjuntos.');
		my $atributos=undef;
		$atributos->{'colspan'}='5';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
   	}
   else
	{
        $listado_html .= "<tr>\n";

		#====  Pie de la Columna Rubro
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_imagen');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		if ( $tipo eq 'FULL' ){
		
			#====  Pie de la Columna SubRubro
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_operacion');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#====  Pie de la Columna item
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_parada');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#====  Pie de la Columna SubRubro
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_comprobante');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#====  Pie de la Columna item
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_proveedor');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

		}

		#====  Pie de la Columna SubRubro
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_observ');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#====  Pie de la Columna item
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_fecha');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		#====  Pie de la Columna item
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_usuario');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#====  Pie de la Columna item
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_acciones');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
	}

   $listado_html .= "</table>\n";

   return $listado_html, $validaciones;
}

## No se utiliza - 29/06/2015
# sub tieneImagenCbte(){
	
	# my $object			= shift;
	
    
	# my $queryst="";
	# my $query      = Std::Query->new( $object->{'CONEXION'} );
	# my $result = "";

	# $queryst.="SELECT 'Y' existe ";
	# $queryst.=" FROM ";
	# $queryst.="  isa_operaciones_imagenes ";
	# $queryst.=" WHERE t_comp = '" . $object->getProperty('t_comp') . "' ";
	# $queryst.=" AND n_comp = '" . $object->getProperty('n_comp') . "' ";
	# $queryst.=" AND cod_provee = '" . $object->getProperty('cod_provee') . "' ";
	# $queryst.=" AND id_sucursal = '" . $object->getProperty('id_sucursal') . "' ";
	# $Std::Config::debugging_digikol->ShowOnDebug('Existe imagen para este documento !!!!! : ' . $queryst . " --- "  . '<br>');
	# my $existe_rec 			= $query->queryrecord($queryst);
	
	# return $existe_rec->{'existe'} ;

# }

sub existeComprobante() {

    ## No fue modificada porque no se usa. 04/05/2015
	my $object			= shift;
	    
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $result = "";

	$queryst.="SELECT 'Y' existe ";
	$queryst.=" FROM ";
	$queryst.="  isa_comprobantes_cpa_tango ";
	$queryst.=" WHERE T_COMP	 = '" . $object->getProperty('T_COMP') . "' ";
	$queryst.="   AND N_COMP 	 =  '" . $object->getProperty('N_COMP') . "' ";
	$queryst.="   AND COD_PROVEE = '" . $object->getProperty('COD_PROVEE') . "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Existe Comprobante??? : ' . $queryst . " --- "  . '<br>');
	my $existe_rec 			= $query->queryrecord($queryst);
	
	return $existe_rec->{'existe'} ;
	
}	

# getBotoneraImagenes : No la modifico por ahora. 04/05/2015
sub getBotoneraImagenes() {
	my $object 			= shift;
	my $tipo			= shift;
	

	
	my $txt_botonera	= "";
	my $id_imagen 		= "";
	
	### Seteo imagen para el boton Ver o Consultar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_view');
	$tagimgview->setproperty('alt','Ver Imagen');
	
	### Seteo imagen para el boton Ver Inhabilitado
	my $tagimgviewinhab 	= Std::HTMLObject->new();
	$tagimgviewinhab->setproperty('tipo','img');
	$tagimgviewinhab->setproperty('name','img_view');
	$tagimgviewinhab->setproperty('alt','No hay imagen cargada');

	my $atributos=undef;
	if ($tipo eq "GRANDE")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';
			$tagimgview->setproperty('src',$Std::Theme::botonconsultargde);
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';
			$tagimgview->setproperty('src',		$Std::Theme::botonfacturaasociadaOC);
			$tagimgviewinhab->setproperty('src',$Std::Theme::botonfacturaasociadaOCinhab);
		}

	$tagimgview->setproperty('atributos',$atributos);
	$tagimgviewinhab->setproperty('atributos',$atributos);

	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	# Armo celda de Visualizacion
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	
	
	my $link_href;
	my $path;
	if ( $object->getProperty('id_sucursal') eq 1 )
	{	
	
		my $new_path = $object->getImgRouteView($object->getProperty('id_imagen'));
		$linktag->setproperty('href',  $new_path) ;
																																							
	}elsif 	( $object->getProperty('id_sucursal') eq 2)
	{
		$link_href = $object->find_file_with_extensions($Ope::Config::dirimagenes_uk . "/" . $object->getProperty('id_imagen'));
		
		$path = $link_href;
		
		$linktag->setproperty('href',  $path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 3)
	{
		$link_href = $object->find_file_with_extensions($Ope::Config::dirimagenes_uy . "/" . $object->getProperty('id_imagen'));
		
		$path = $link_href;

		$linktag->setproperty('href',  $path ) ;
	} elsif 	( $object->getProperty('id_sucursal') eq 4)
	{
		$link_href = $object->find_file_with_extensions($Ope::Config::dirimagenes_ch . "/" . $object->getProperty('id_imagen'));
		
		$path = $link_href;

		$linktag->setproperty('href',  $path ) ;
	} elsif 	( $object->getProperty('id_sucursal') eq 5)
	{
		$link_href = $object->find_file_with_extensions($Ope::Config::dirimagenes_idx . "/" . $object->getProperty('id_imagen'));

		$path = $link_href;

		$linktag->setproperty('href',  $path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 6)
	{
		$link_href = $object->find_file_with_extensions($Ope::Config::dirimagenes_uy . "/" . $object->getProperty('id_imagen'));
		
		$path = $link_href;

		$linktag->setproperty('href',  $path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 7)  ## NAVIJET
	{
		my $new_path = $object->getImgRouteView($object->getProperty('id_imagen'));
		$linktag->setproperty('href',  $new_path) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 8)
	{
		$link_href = $object->find_file_with_extensions($Ope::Config::dirimagenes_uy . "/" . $object->getProperty('id_imagen'));
	
		$path = $link_href;

		$linktag->setproperty('href',  $path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 9)
	{
		$link_href = $object->find_file_with_extensions($Ope::Config::dirimagenes_isb . "/" . $object->getProperty('id_imagen'));
		
		$path = $link_href;

		$linktag->setproperty('href',  $path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 10)
	{
		$link_href = $object->find_file_with_extensions($Ope::Config::dirimagenes_ush . "/" . $object->getProperty('id_imagen'));
		$path = $link_href;
													  
   
		$linktag->setproperty('href',  $path ) ;								  
	}
	else {
		my $new_path = $object->getImgRouteView($object->getProperty('id_imagen'));
		$linktag->setproperty('href',  $new_path) ;
	}
	##$linktag->setproperty('href',  $Ope::Config::dirimagenes . "/" . $object->getProperty('id_imagen') . "." 
	###																. $Ope::Config::ext_img ) ;
	#$linktag->setproperty('href', $Ope::Config::cgiviewimagenes . "?action=view&id=" . $id_imagen);
	$linktag->setproperty('content',$tagimgview->gethtml());
	my $atributos=undef;
	$atributos->{'target'}='_blank';
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','view');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	if  ( $object->getProperty('id_imagen')  )
		{$tag->setproperty('content',$linktag->gethtml());}
	else
		{$tag->setproperty('content',$tagimgviewinhab->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();
	

	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

sub getImgRoute() {

	my $object		= shift;
	my $id_imagen	= shift;
	my $remove_ext 	= shift;
	
	if ($remove_ext){
		$id_imagen =~ s{\.[^.]+$}{};
	}
	
	my $first_char = substr $id_imagen, 0, 1;
	my $sequence = substr($id_imagen,1);
	
	my $path;
	my $folder;
	
	#Si esta precedida por una D, W o N y es un numero menor a un millon
	if (($first_char eq $Ope::Config::pre_img_dig or $first_char eq $Ope::Config::pre_img_web or $first_char eq $Ope::Config::pre_img_nci) and ($sequence  =~ /^\d+$/ ) and ($sequence < $Ope::Config::sequence_limit)){
		
		$path = $first_char."/";
		
		$folder = $object->getSubRoute($sequence);
		
		$path .= $folder."/";
		
	}elsif(($first_char eq $Ope::Config::pre_img_web) and ($sequence  =~ /^\d+$/ ) and ($sequence > $Ope::Config::navi_start_number) ){
		#Si esta precedida por una W y es mayor a 7 millones, pertenece a imagenes de navi

		$path = $first_char."/".$Ope::Config::navi_start_number."/";
		
		$folder = $object->getSubRoute($sequence);
		
		$path .= $folder."/";
		
	}elsif ($id_imagen  =~ /^\d+$/  and $id_imagen < $Ope::Config::sequence_limit){
		##Si es un numero que no está precedido por ninguna letra y es menor al limite de la secuencia (por defecto 1 millon) (maximo soportado por la estructura de carpetas)
		$path = $Ope::Config::pre_img_et."/";
		
		$folder = $object->getSubRoute($id_imagen);
		
		$path .= $folder."/";
		
	}else{
		$path = $Ope::Config::pre_img_mis."/"; ## cuando no se cumple ningun criterio de secuencia, se manda a la carpeta de miscellaneus
	}
	
	return $path;
	
}	

sub getImgRouteView() {

	my $object		= shift;
	my $id_imagen	= shift;
	my $remove_ext 	= shift;
	
	if ($remove_ext){
		$id_imagen =~ s{\.[^.]+$}{};
	}
	
	my $first_char = substr $id_imagen, 0, 1;
	my $sequence = substr($id_imagen,1);
	
	my $path;
	my $folder;
	
	#Si esta precedida por una D, W o N y es un numero menor a un millon
	if (($first_char eq $Ope::Config::pre_img_dig or $first_char eq $Ope::Config::pre_img_web or $first_char eq $Ope::Config::pre_img_nci) and ($sequence  =~ /^\d+$/ ) and ($sequence < $Ope::Config::sequence_limit)){
		
		$path = $first_char."/";
		
		$folder = $object->getSubRoute($sequence);
		
		$path .= $folder."/";
		
	}elsif(($first_char eq $Ope::Config::pre_img_web) and ($sequence  =~ /^\d+$/ ) and ($sequence > $Ope::Config::navi_start_number) ){
		#Si esta precedida por una W y es mayor a 7 millones, pertenece a imagenes de navi

		$path = $first_char."/".$Ope::Config::navi_start_number."/";
		
		$folder = $object->getSubRoute($sequence);
		
		$path .= $folder."/";
		
	}elsif ($id_imagen  =~ /^\d+$/  and $id_imagen < $Ope::Config::sequence_limit){
		##Si es un numero que no está precedido por ninguna letra y es menor al limite de la secuencia (por defecto 1 millon) (maximo soportado por la estructura de carpetas)
		$path = $Ope::Config::pre_img_et."/";
		
		$folder = $object->getSubRoute($id_imagen);
		
		$path .= $folder."/";
		
	}else{
		$path = $Ope::Config::pre_img_mis."/"; ## cuando no se cumple ningun criterio de secuencia, se manda a la carpeta de miscellaneus
	}
	

	my $ruta_archivo = $object->find_file_with_extensions($Cmp::Config::dirimagenes_ar . "/" . $path . '/' . $id_imagen);

	return $ruta_archivo;
	
}

sub getSubRoute() {

	my $object		= shift;
	my $sequence	= shift;

	my $folder;
	my $folder_from;
	my $folder_to;
	
	my $number = $sequence + $Ope::Config::sequence_limit;  ###Siempre va a quedar un numero de 7 cifras que empieza con 1
	
	##empiezo a tomar de number los numeros a partir del segundo caracter, porque el primero va a ser siempre el 1 de un millon
	$folder_from .= substr($number, 1, 1); ##segundo caracter de number
	
	my $third_character_of_number = substr($number, 2, 1);
	
	if (!0 == $third_character_of_number % 2){
		$third_character_of_number = $third_character_of_number - 1;
	}
	
	$folder_from .= $third_character_of_number;
	$folder_from .= $Ope::Config::right_zeros;
	
	$folder_to = $folder_from + $Ope::Config::folder_interval;
	$folder_to += $Ope::Config::sequence_limit;
	$folder_to = substr($folder_to,1);
	
	$folder = $folder_from."-".$folder_to;
	
	return $folder;
	
}


# Función para buscar el archivo con diferentes extensiones
sub find_file_with_extensions {
	my $object		= shift;
	my $ruta_imagen	= shift;
	
	
	my @possible_extensions = ('pdf', 'xls', 'xlsx', 'jpeg', 'jpg', 'png');  # Agrega todas las extensiones que necesitas soportar



	foreach my $ext (@possible_extensions) {
		my $path = "$ruta_imagen.$ext";
		if (-e $path) {

            return $path;

        } 
	}
}

1;
