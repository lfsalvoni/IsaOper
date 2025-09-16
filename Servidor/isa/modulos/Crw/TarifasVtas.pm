#!/usr/bin/perl 
##############################################################################
# Nombre Clase: 		Tarifas_Vtas
# Ubicación:			Crw
# Descripción: 		Administra TarifasVtas
#
# Fecha de Release:	05/10/2020
# Autor:					Martha Quinteros 
# Comentarios : 		Administrador de Tarifas de Ventas
##############################################################################
package Crw::TarifasVtas;
use strict;

sub new {
	my $class        	= shift;
	my $conexion     = shift;
	my $id_sucursal	= shift;
	my $id_tarifa		= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $id_tarifa ne "" and $id_sucursal ne "" ) {
		$object->getDatosTarifaVta($id_sucursal, $id_tarifa);
	}
	else {
		$object->inicializoTarifaVta( $id_sucursal);
	}

	return $object;
}


sub getDatosTarifaVta {
	my $object       	= shift;
	my $id_sucursal		= shift;
	my $id_tarifa 		= shift;

	my $fechaaux	= Std::Fecha->new();
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $queryst="";
	$queryst.=" SELECT	ii.id_sucursal,
							ii.id_tarifario,
							ii.id_temporada, 
							ii.nombre_tarif, ";
	##$queryst.= 	$fechaaux->getSqlServerSelect('fecha_desde', 'fecha_desde') . ",";
	##$queryst.= 	$fechaaux->getSqlServerSelect('fecha_hasta', 'fecha_hasta') . " ,";
	$queryst.= 	$fechaaux->getSqlServerSelect('fecha_alta', 'fecha_alta') . " ,";
	$queryst.= 	$fechaaux->getSqlServerSelect('fecha_modif', 'fecha_modif') . " ,";
	$queryst.= 	" ii. cod_client ,
						user_modif, user_alta, 
					   isu.nombre_sucursal, isu.nombre_db, isu.schema_db ";
	$queryst.=" FROM nav_tarifaVenta_cab ii, isa_sucursales isu ";
	$queryst.=" WHERE ii.id_sucursal = isu.id_sucursal"; 
	$queryst.="  AND  ii.id_sucursal 	= " . $id_sucursal;
	$queryst.="  AND  ii.id_tarifario 		= " . $id_tarifa . " ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('QUERY OBJ tarifavta:' . $queryst	. '... <br>');

	my $query_rec = $query->queryrecord($queryst);

	# #=======================================
	# # Asigno Datos al resto de los campos
	# #=======================================
	$object->setProperty('id_sucursal',	   		$query_rec->{'id_sucursal'} );
	$object->setProperty('id_tarifa',			$query_rec->{'id_tarifario'} );
	$object->setProperty('id_temporada', 	  	$query_rec->{'id_temporada'} );
	$object->setProperty('cod_client', 	  		$query_rec->{'cod_client'} );
	$object->setProperty('nombre_tarif',  		$query_rec->{'nombre_tarif'} );
	$object->setProperty('observaciones', 	  	$query_rec->{'observaciones'} );
	$object->setProperty('fecha_alta',  		$query_rec->{'fecha_alta'} );
	$object->setProperty('user_alta',  			$query_rec->{'user_alta'} );
	$object->setProperty('fecha_modif',  		$query_rec->{'fecha_modif'} );
	$object->setProperty('user_modif',  		$query_rec->{'user_modif'} );
	$object->setProperty('nombre_sucursal', 	$query_rec->{'nombre_sucursal'} );
	$object->setProperty('nombre_db', 		  	$query_rec->{'nombre_db'} );
	$object->setProperty('schema_db', 		  	$query_rec->{'schema_db'} );
	

	return 1;
}


sub inicializoTarifaVta {
	my $object 		= shift;
	my $id_sucursal	= shift;

	$object->setProperty('id_sucursal',	   		$id_sucursal);
	$object->setProperty('id_temporada',		   		'');
	$object->setProperty('id_tarifario', 	  	'');
	$object->setProperty('cod_client', 	  		'');
	$object->setProperty('nombre_tarif', '');
	$object->setProperty('fecha_desde',		'');
	$object->setProperty('fecha_hasta', 	  		'');
	$object->setProperty('observaciones', 	  	'');
	$object->setProperty('fecha_alta',  	'');
	$object->setProperty('user_alta', 		  	'');
	$object->setProperty('fecha_modif', 		  	'');
	$object->setProperty('user_modif', 		  	'');
	$object->setProperty('fecha_cierra', 		  	'');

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


sub graboCabeceraTarifaVta {

	my $object  = shift;
	
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	
	my $queryst 		= " SELECT NEXT VALUE FOR " . 
								$object->getProperty('sucursal_dblink') . 
							"SEQUENCE_ID_TARIFAVTA AS id_tarifa " ;
	my $id_tarifa_rec     = $query->queryrecord($queryst);
			
	my $id_tarifa = $id_tarifa_rec->{'id_tarifa'};
	if (!$id_tarifa ) 
		{ return " No se pudo conseguir ID para el id de tarifa - nav_tarifaVenta_cab ";}
		
	$txtconsulta .= " INSERT INTO nav_tarifaVenta_cab 
							( id_sucursal, id_temporada, id_tarifario, cod_client, 
							nombre_tarif, observaciones, fecha_alta, user_alta, 
							fecha_modif, user_modif ) "; 
    $txtconsulta .= " VALUES ( ";
    $txtconsulta .= "  " . $object->getProperty('id_sucursal')  . " ";
	$txtconsulta .= ", " . $object->getProperty('id_temporada')  . " ";
	$txtconsulta .= ", " . $id_tarifa  . " ";
	$txtconsulta .= ", '" . $object->getProperty('cod_client')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('nombre_tarif')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('observaciones')  . "' ";
	$txtconsulta .= ", getdate() ";  # fecha_alta
	$txtconsulta .= ", '" . $object->getProperty('user_alta')  . "' ";
	$txtconsulta .= ", getdate() ";
	$txtconsulta .= ", '" . $object->getProperty('user_alta')  . "' ) ";  ## usuario del modif.
	
	
	$Std::Config::debugging_digikol->ShowOnDebug('Insert nav_tarifaVenta_cab: ' . $txtconsulta . '  <br>'); 
	
	my $txt_errores = $query->ejecuta($txtconsulta);
	
	if ( !$txt_errores)
		{$object->setProperty('id_tarifa', $id_tarifa);}
	
	return $txt_errores;

} 


sub graboTarifaLinea {
	my $object 				= shift;
	my $query_tran			= shift;
	

	my $validaciones = "";
	
	my $query = Std::Query->new( $object->{'CONEXION'} );

	my $txtconsulta = "";
	$txtconsulta .= " SELECT max(id_linea) + 1 as linea ";
	$txtconsulta .= "   FROM nav_tarifaVenta_det ";
	$txtconsulta .= "  WHERE id_tarifario = " . $object->getProperty('id_tarifa');
		$Std::Config::debugging_digikol->ShowOnDebug(' grabotarifaLinea --LINEA  -> ' .	$txtconsulta . ' <br>');

	my $id_rec       = $query->queryrecord($txtconsulta);
	my $linea = $id_rec->{'linea'};
	if ( !$linea ) {
		$linea = 1;
	}
	
	#===========================================
	# Grabo la Tabla Detalle tarifa
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO nav_tarifaVenta_det ( ";
	$txtconsulta .= "   id_tarifario, ";
	$txtconsulta .= "   id_linea, ";
	$txtconsulta .= "   id_puerto, ";
	$txtconsulta .= "   id_item, ";
	$txtconsulta .= "   id_metric, ";
	$txtconsulta .= "   importe, ";
	$txtconsulta .= "   id_moneda, ";
	$txtconsulta .= "   val_desde, ";
	$txtconsulta .= "   val_hasta, ";
	$txtconsulta .= "   id_route, ";
	$txtconsulta .= "   remarks ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    " . $object->getProperty('id_tarifa')		. " ,";
	$txtconsulta .= "    " . $linea									. " ,";
	$txtconsulta .= "   '" . $object->getProperty('id_puerto')		. "' ,";
	$txtconsulta .= "    " . $object->getProperty('id_item')		. ",";
	$txtconsulta .= "    '" . $object->getProperty('id_metric')	. "',";
	$txtconsulta .= "   " . $object->getProperty('importe'). ",";
	$txtconsulta .= "    '" . $object->getProperty('id_moneda')			. "' ,";
	$txtconsulta .= "    '" . $object->getProperty('val_desde')			. "' ,";
	$txtconsulta .= "    '" . $object->getProperty('val_hasta')			. "' ,";
	$txtconsulta .= "    '" . $object->getProperty('id_route')			. "' ,";
	$txtconsulta .= "   '" . $object->getProperty('remarks')	. "' ";
	$txtconsulta .= " ) ";
	$Std::Config::debugging_digikol->ShowOnDebug(' grabotarifaLinea  -> ' .	$txtconsulta . ' <br>');
	my $txt_errores = $query_tran->ejecutatran($txtconsulta);


	
	return $txt_errores;
}


sub deleteTarifaLineas {
	my $object 		= shift;
	my $query_tran	= shift;
	
	my $txtconsulta   = ""; 
	$txtconsulta   .= "DELETE FROM nav_tarifaVenta_det  "; 
	$txtconsulta   .= "  WHERE id_tarifario = " .$object->getProperty('id_tarifa')." and id_item = '".$object->getProperty('id_item')."' ";
		
	my $txt_errores = $query_tran->ejecutatran($txtconsulta);


	
	return $txt_errores;
}


sub cierroTarifaVta {
	my $object = shift;

	
	my $query = Std::Query->new( $object->{'CONEXION'} );
	#=======================================
	# Cierro TarifaVta
	#=======================================
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE nav_tarifaVenta_cab  ";
	$txtconsulta .= "   SET fecha_cierre 		= getdate() ";
	$txtconsulta .= "   , 	user_modif	= '" . 	$object->getProperty('user_modif') 	. "' ";
	$txtconsulta .= "   , 	fecha_modif	= getdate() ";
	$txtconsulta .= " WHERE ";
	$txtconsulta .= "   	id_tarifario 	= " . $object->getProperty('id_tarifa') ;
	$txtconsulta .= " AND   id_sucursal 	= " . $object->getProperty('id_sucursal');
	
	$Std::Config::debugging_digikol->ShowOnDebug('TarifasVtas.pm --> cierroTarifaVta  : *** ' . $txtconsulta . '<br>');  
	$query->ejecuta($txtconsulta);
	
} 

sub GetDetalleTarifa() {
	my $object				= shift;
	my $id_grupo_categoria	= shift;
	
	   
	#=== Query
	my $queryst="";
	$queryst.=" SELECT distinct ";
	$queryst.=" 	tc.id_tarifario, ";
	$queryst.=" 	tc.nombre_tarif, ";
	$queryst.=" 	td.id_puerto, ";
	$queryst.=" 	ipu.descripcion as nombre_puerto, ";
	$queryst.=" 	tr.cod_route as route, ";
	$queryst.=" 	tc.id_sucursal, ";
	$queryst.=" 	td.id_metric, ";
	$queryst.=" 	im.metric, ";
	$queryst.=" 	td.id_moneda, ";
	$queryst.=" 	td.id_linea, ";
	$queryst.=" 	isuc.nombre_sucursal, ";
	$queryst.=" 	td.id_item, ";
	$queryst.=" 	td.importe, ";
	$queryst.=" 	td.val_desde, ";
	$queryst.=" 	td.val_hasta, ";
	$queryst.=" 	td.remarks ";
	$queryst.=" FROM nav_tarifaVenta_cab tc, isa_sucursales isuc,  nav_tarifaVenta_det td
											left join isa_puertos ipu  on ( td.id_puerto = ipu.id_puerto ) 
											left join nav_transportation_routes  tr ON ( td.id_route = tr.id_route )";
	$queryst.=" left join nav_item_metrics im on im.id_metric = td.id_metric and td.id_item = im.id_item";
	$queryst.=" join nav_items_category cci on cci.id_item = td.id_item ";
	$queryst.=" join (select id_grupo_categoria from nav_crw_categories group by id_grupo_categoria) ncc on cci.id_grupo_categoria = ncc.id_grupo_categoria ";
	$queryst.=" WHERE tc.id_tarifario 			= " . $object->getProperty('id_tarifa');
	$queryst.="  AND  tc.id_sucursal	= isuc.id_sucursal ";
	$queryst.="  AND  tc.id_tarifario	= td.id_tarifario ";
	$queryst.="  AND  ncc.id_grupo_categoria	= '".$id_grupo_categoria."' ";
	
	
	$queryst.="  ORDER BY td.id_item, ipu.descripcion, tr.cod_route,  td.id_linea  ";
	$Std::Config::debugging_digikol->ShowOnDebug('TarifasVentas.pm --> GetDetalleTarifa:  ' . $queryst . '<br>'); 
	my $query		= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);
	my $arregloitems	= $query->getfilas();
	my $cantitems   	= $query->getcantfilas();


	return $arregloitems, $cantitems;
}

sub GetTbTarifasServiciosVta() {
	my $object			= shift;
	my $action			= shift;
	my $permisos		= shift;
	
	my $queryst="";


	$queryst.=" SELECT id_grupo_categoria, grupo_categoria from nav_crw_categories where id_grupo_categoria <> 5 group by id_grupo_categoria, grupo_categoria order by grupo_categoria";
	$Std::Config::debugging_digikol->ShowOnDebug('categorias id_grupo:  ' . $queryst . '<br>'); 
	my $query		= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);
	my $arreglo_c	= $query->getfilas();
	my $c   		= $query->getcantfilas();
	
    my $listado_html	="";
	my $validaciones	="";



    for (my $x=0; $x<$c; $x++)
	{
	
		(my $arreglo_tarifas, my $cant) = $object->GetDetalleTarifa($arreglo_c->[$x]{'id_grupo_categoria'});
		
		$listado_html .= "<b>".$arreglo_c->[$x]{'grupo_categoria'}."<b><hr>";
		
		$listado_html .= "<table width=\"900\" border=1 cellpadding=1 cellspacing=1>\n";
		
		#==== Header de la Columna Item
		##my $tag = Std::HTMLObject->new();
		##$tag->setproperty('tipo','celda');
		##$tag->setproperty('name','tit_orden');
		##$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		##$tag->setproperty('content','#');
		##my $atributos=undef;
		##$tag->setproperty('atributos',$atributos);
		##$listado_html.=$tag->gethtml();
	
		#==== Header de la Columna Item
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_item');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Service');
		my $atributos=undef;
		$atributos->{'width'}='250';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Item
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_route');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Route');
		my $atributos=undef;
		$atributos->{'width'}='100';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Item
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_metric');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Metric');
		my $atributos=undef;
		$atributos->{'width'}='100';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		#==== Header de la Columna rango from
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_rangefrom');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Range From');
		my $atributos=undef;
		$atributos->{'width'}='50';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna rango item
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_rangeto');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Range to');
		my $atributos=undef;
		$atributos->{'width'}='50';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		#==== Header de la Columna Puerto
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_puerto');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Port');
		my $atributos=undef;
		$atributos->{'width'}='150';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna formula_calculo
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_currency');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Currency');
		my $atributos=undef;
		$atributos->{'width'}='25';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna formula_calculo
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_importe');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Price');
		my $atributos=undef;
		$atributos->{'width'}='75';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Valor1
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_remarks');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Remarks');
		my $atributos=undef;
		$atributos->{'width'}='100';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna acciones
		##my $tag = Std::HTMLObject->new();
		##$tag->setproperty('tipo','celda');
		##$tag->setproperty('name','tit_acciones');
		##$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		##$tag->setproperty('content','Actions');
		##my $atributos=undef;
		##$tag->setproperty('atributos',$atributos);
		##$listado_html.=$tag->gethtml();
		
			
		for (my $x_items=0; $x_items<$cant; $x_items++)
		{
			$listado_html .= "<tr>\n";
		
			$Std::Config::debugging_digikol->ShowOnDebug('TarifaVentas.pm --> id_linea:  ' . $arreglo_tarifas->[$x_items]{'id_linea'} . '<br>'); 
			
			##my $tag = Std::HTMLObject->new();
			##$tag->setproperty('tipo','celda');
			##$tag->setproperty('name','linea_' . $x_items);
			##$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
			##$tag->setproperty('content',$arreglo_tarifas->[$x_items]{'id_linea'});
			##my $atributos=undef;
			##$tag->setproperty('atributos',$atributos);
			##$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Item
			### Busco descripción del artículo 
			my $obj_articulo = Ope::Articulo->new($object->{'CONEXION'},$arreglo_tarifas->[$x_items]{'id_sucursal'}, 
																		$arreglo_tarifas->[$x_items]{'id_item'});
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','item_' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
			$tag->setproperty('content', $obj_articulo->getProperty('descripcion'));
			my $atributos=undef;
			$atributos->{'width'}='250';

			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();		
			
			my $ruta;
			
			if ($arreglo_tarifas->[$x_items]{'route'}){
				$ruta = $arreglo_tarifas->[$x_items]{'route'};
			}else{
				$ruta = '-';
			}
			
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','route_' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
			$tag->setproperty('content',$ruta);
			my $atributos=undef;
			$atributos->{'width'}='100';
			$atributos->{'style'}='text-align:center';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();	
			
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','metric_' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
			$tag->setproperty('content',$arreglo_tarifas->[$x_items]{'metric'});
			my $atributos=undef;
			$atributos->{'width'}='100';

			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();	
	
			my $val_desde;
			
			if ($arreglo_tarifas->[$x_items]{'val_desde'} > 0){
				$val_desde = $arreglo_tarifas->[$x_items]{'val_desde'};
			}else{
				$val_desde = '-';
			} 
			
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','rangefrom' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
			$tag->setproperty('content',$val_desde);
			my $atributos=undef;
			$atributos->{'style'}='text-align:center';
			$atributos->{'width'}='50';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();	
	
			my $val_hasta;
			
			if ($arreglo_tarifas->[$x_items]{'val_hasta'} > 0){
				$val_hasta = $arreglo_tarifas->[$x_items]{'val_hasta'};
			}else{
				$val_hasta = '-';
			}
			
			
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','rangeto' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
			$tag->setproperty('content',$val_hasta);
			my $atributos=undef;
			$atributos->{'width'}='50';
			$atributos->{'style'}='text-align:center';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();	
			
			my $nom_puerto = $arreglo_tarifas->[$x_items]{'nombre_puerto'};
			if ( !$arreglo_tarifas->[$x_items]{'id_puerto'})
				{ 	$nom_puerto = 'ALL PORTS'; } 
			
			#==== Detalle de la Columna Puerto
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','puerto_' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
			$tag->setproperty('content', $nom_puerto);
			my $atributos=undef;
			$atributos->{'width'}='150';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		
			my $moneda = 'USD';
			
			if (  $arreglo_tarifas->[$x_items]{'id_moneda'} eq 1){	
				$moneda = 'PES';
			}
			#==== Detalle de la Columna formula calculo
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','moneda_' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
			$tag->setproperty('content', $moneda);
			my $atributos=undef;
			$atributos->{'width'}='25';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna formula calculo
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','importe_' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
			$tag->setproperty('content', $arreglo_tarifas->[$x_items]{'importe'});
			my $atributos=undef;
			$atributos->{'width'}='75';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna valor 1 
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','remarks_' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
			$tag->setproperty('content', $arreglo_tarifas->[$x_items]{'remarks'});
			my $atributos=undef;
			$atributos->{'width'}='100';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
					
					
			##my $tag = Std::HTMLObject->new();
			##$tag->setproperty('tipo','celda');
			##$tag->setproperty('name','acciones_' . $x_items);
			##$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			##$tag->setproperty('content', '');
			##my $atributos=undef;
			##$tag->setproperty('atributos',$atributos);
			##$listado_html.=$tag->gethtml();
	
		$listado_html .= "</tr>\n";
		}
	
	#==== Imprimo Fila Final
	if ($cant == 0)
		{
			#==== Operación sin ítems
		$listado_html .= "<tr>\n";
	
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','no_hay_items');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','This Category has no items');
			my $atributos=undef;
			$atributos->{'colspan'}='9';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
		$listado_html .= "</tr>\n";
		}
	else
		{
			$listado_html .= "<tr>\n";
	
			
			#====  Pie de la Columna Puerto
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#====  Pie de la Columna Puerto
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_route');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
			#====  Pie de la Columna item
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_item');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#====  Pie de la Columna item
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_metric');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#====  Pie de la Columna tipo servicio
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_tipo_servicio');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
			
			#==== Pie de la Columna valor1
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_valor1');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna valor1
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_currency');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
				#==== Pie de la Columna valor1
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_currency');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
				#==== Pie de la Columna valor1
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_currency');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
			###==== Pie de la Columna Acciones
			##my $tag = Std::HTMLObject->new();
			##$tag->setproperty('tipo','celda');
			##$tag->setproperty('name','fin_acciones');
			##$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			##$tag->setproperty('content','');
			##my $atributos=undef;
			##$tag->setproperty('atributos',$atributos);
			##$listado_html.=$tag->gethtml();
	
		$listado_html .= "</tr>\n";
		}

		$listado_html .= "</table>\n<hr>";

	}
	
   return $listado_html, $validaciones;
}


sub getBotonera {
	my $object 			= shift;
	my $permisos		= shift;
	my $botoneraparam 	= shift;

	my $txtbotonera="";

   	

	my $cgiaux=$Seg::Config::cgiabmgen;
	
	$Std::Config::debugging_digikol->ShowOnDebug("En botonera <br>");
	
	# if ($botoneraparam eq "FULL")
	    # {
		# $txtbotonera.="<table width=\"0\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
		# $txtbotonera.=" <tr> \n";
		
	 	
		
		# # Acción alta
		# if (!$permisos->tienepermiso('alta'))
			# {$txtbotonera.="  <td><img src=\"" . $Seg::Config::botonagregarnohabilit . "\" width=\"100\" border=\"0\" alt=\"No se puede agregar\"></td>\n";}
		# else
			# {$txtbotonera.="  <td><a href=\"" . $Ope::Config::cgiitems . "?action=alta\"><img src=\"" . $Seg::Config::botonagregargde . "\" width=\"100\" border=\"0\" alt=\"Agregar\"></a></td>\n";}
		# # Acción modificación
		# if (!$permisos->tienepermiso('modificacion'))
			# {$txtbotonera.="  <td><img src=\"" . $Seg::Configbotoneditargdeinhab. "\" width=\"100\" border=\"0\" alt=\"No se puede modificar\"></td>\n";}
		# else
			# {$txtbotonera.="  <td><a href=\"" .$Ope::Config::cgiitems . "?action=edit&id_sucursal=" . $object->getProperty('id_sucursal') 
													# . "&id_item=" . $object->getProperty('id_item') . " \"><img src=\"" . $Seg::Config::botoneditargde . "\" width=\"100\" border=\"0\" alt=\"Editar\"></a></td>\n";}
		# # Acción baja
		# if (!$permisos->tienepermiso('baja'))
			# {$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" width=\"100\" border=\"0\" alt=\"No se puede eliminar\"></td>\n";}
		# else
			# {$txtbotonera.="  <td><a href=\"javascript:eliminaentidad('" . $object->getProperty('id_item') . "','" . $object->getProperty('descripcion') . "','" . 
												# $Ope::Config::cgiitems . "?action=delete&id_sucursal=" . $object->getProperty('id_sucursal')  . 
												# "&id_item=" . $object->getProperty('id_item') . "');\"><img src=\"" . $Seg::Config::botoneliminargde . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></a></td>\n";}
		# # Acción consulta
		# $txtbotonera.="  <td><a href=\"" . $Ope::Config::cgiitems . "?action=consulta\"><img src=\"" . $Seg::Config::botonconsultargde . "\" width=\"100\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		# $txtbotonera.="  <td><a href=\"javascript:window.print();\"><img src=\"" . $Seg::Config::botonimprimirgde . "\" width=\"100\" border=\"0\"></a></td>\n";
		# $txtbotonera.=" </tr>\n";
		# $txtbotonera.="</table>\n";
	    # }
	if ($botoneraparam eq "INICIAL")
	    {	    	
		
		$Std::Config::debugging_digikol->ShowOnDebug("voy por la botonera inicial <br>");
		$txtbotonera.="<table width=\"0\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
		$txtbotonera.=" <tr> \n";

	 	 
		$txtbotonera.="  <td><a href=\"" .  $Crw::Config::cgiabmtarifVta . "?action=alta\"\"><img src=\"" . $Seg::Config::botonagregargde . "\" width=\"100\" border=\"0\" alt=\"Agregar\"></a></td>\n";
		$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneditargdeinhab . "\" width=\"100\" border=\"0\" alt=\"Editar\"></td>\n";
		$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></td>\n";
		$txtbotonera.="  <td><a href=\"" .   $Crw::Config::cgiabmtarifVta . "?action=consulta\"><img src=\"" . $Seg::Config::botonconsultargde . "\" width=\"100\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		$txtbotonera.=" </tr>\n";
		$txtbotonera.="</table>\n";
	    }

	return $txtbotonera;
}

sub comboEstadoTarifas{

	my $object	= shift;
	my $campo	= shift;
	
	
	my $comboregla= Std::ComboOpciones->new($campo, 'A');
	
	$comboregla->addopcion('A','Activos');
	$comboregla->addopcion('I','Inactivos');
	$comboregla->addopcion('T','Todos');

	return $comboregla;
}

sub comboTemporadas{

	my $object	= shift;
	my $campo	= shift;
	
	
	my $combotemp= Std::ComboOpciones->new($campo, '2020');
	
	
	$combotemp->addopcion('2020','2020');
	$combotemp->addopcion('2021','2021');

	return $combotemp;
}

sub listoTarifasVentas {

	my $object 		= shift;
	my $id_cliente 	= shift;
	my $tabla 		= shift;
	
	my $queryst = "";
	my $fechaaux	= Std::Fecha->new();
	my $querytv = Std::Query->new( $object->{'CONEXION'} );
    

  	$queryst.=" SELECT  tv.id_sucursal, c.razon_soci as nombre_cliente, id_temporada, id_tarifario, nombre_tarif, ";
	##$queryst.= 	$fechaaux->getSqlServerSelect('fecha_desde', 'fecha_desde') . ",";
	##$queryst.= 	$fechaaux->getSqlServerSelect('fecha_hasta', 'fecha_hasta') . " ,";
	##$queryst.= 	$fechaaux->getSqlServerSelect('fecha_cierre', 'fecha_cierre') . ", ";
	$queryst.=" 	tv.cod_client , isuc.nombre_sucursal ";
	$queryst.=" FROM  	isa_sucursales isuc, 
						nav_tarifaVenta_cab tv
	left join " . $tabla . $Tango::Config::tablaclientes . " c on tv.cod_client =  c." . $Tango::Config::campo_id_cliente . "

						";
	$queryst.=" WHERE 1 = 1 ";
	$queryst.="  AND  tv.id_sucursal	= isuc.id_sucursal ";
	 
	if ($id_cliente){
		$queryst.="  AND  tv.cod_client	= '".$id_cliente."' ";
	}
	
	$queryst.=" ORDER BY id_temporada desc, c.razon_soci  "; 
			
	$Std::Config::debugging_digikol->ShowOnDebug('Listado de tarifas de venta: ' . $queryst . '  <br>');                         
	$querytv->querymultiple($queryst);
	my $arreglo_ac		= $querytv->getfilas();		   
	my $cant_ac			= $querytv->getcantfilas();
	
	
	return ( $cant_ac, $arreglo_ac);  
}

sub getGrillaTarifas {

	my $object			= shift;
	my $cant_ac		= shift;
	my $arreglo_ac	= shift;
	
	my $fondo = "#DDDDDD";
	my $txtdetallecampos = "";
	
	 $txtdetallecampos.="<table width=\"100%\" border=\"0\" cellspacing=\"4\" cellpadding=\"0\" bgcolor=\"". $fondo . "\">\n";
	 $txtdetallecampos.="        <tr> \n";
	 $txtdetallecampos.="          <td class=\"textonormalnegrobold\" width=\"15%\" height=\"29\" align=\"left\">SEASON </td>\n";
	 $txtdetallecampos.="          <td class=\"textonormalnegrobold\" width=\"30%\" height=\"29\" align=\"left\">CLIENT </td>\n";
	 $txtdetallecampos.="          <td class=\"textonormalnegrobold\" width=\"15%\" height=\"29\" align=\"left\">ACTIONS</td>\n";	
	 $txtdetallecampos.="            </tr>\n";
	 $txtdetallecampos.=" </table>\n";
	

	for (my $tindice=0; $tindice<$cant_ac; $tindice++)
	{
		 
		 		 
		 if ($fondo eq "#DDDDDD")
              {$fondo = "#EEEEEE";}
         else
              {$fondo = "#DDDDDD";}
			  
			  
			  
		 $txtdetallecampos.="<table width=\"100%\" border=\"0\" cellspacing=\"4\" cellpadding=\"0\" bgcolor=\"". $fondo . "\">\n";
		 $txtdetallecampos.="        <tr> \n";
		 $txtdetallecampos.="          <td class=\"textonormalnegrobold\" width=\"15%\" height=\"29\" align=\"left\">" . 
												$arreglo_ac->[$tindice]{'id_temporada'} . " </td>\n";
		 $txtdetallecampos.="          <td class=\"textonormalnegrobold\" width=\"30%\" height=\"29\" align=\"left\">" . 
												$arreglo_ac->[$tindice]{'nombre_cliente'} . " </td>\n";
	
		 $txtdetallecampos.="          <td width=\"30%\" height=\"29\"><div align=\"center\">\n";
		 $txtdetallecampos.="          <table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\">\n";
		 $txtdetallecampos.="            <tr>\n";		 

	 	 $txtdetallecampos.="              <td><a href=\"" . $Crw::Config::cgiabmtarifVta   . 	"?action=view&id_sucursal=" .
											$arreglo_ac->[$tindice]{'id_sucursal'} . "&id_tarifa=" .
											$arreglo_ac->[$tindice]{'id_tarifario'} 	  . "\"><img src=\"" . 
											$Std::Theme::botonconsultar . "\" height=\"25\" border=\"0\" title=\"View\"></a></td>
											<td><a href=\"" . $Crw::Config::cgiabmtarifVta   . "?action=delete&id_sucursal=" .
											$arreglo_ac->[$tindice]{'id_sucursal'} . "&id_tarifa=" .
											$arreglo_ac->[$tindice]{'id_tarifario'} 	  . "\"><img src=\"" . 
											$Std::Theme::botoneliminar . "\" height=\"25\" border=\"0\" title=\"Delete\"></a></td>
											<td><a href=\"" . $Crw::Config::cgiabmtarifVta   . "?action=clone&id_sucursal=" .
											$arreglo_ac->[$tindice]{'id_sucursal'} . "&id_tarifa=" .
											$arreglo_ac->[$tindice]{'id_tarifario'} 	  . "\"><img src=\"" . 
											$Std::Theme::botonpreliquidar . "\" height=\"25\" border=\"0\" title=\"Clone rate\"></a></td>
											\n";
		##if ( !$arreglo_ac->[$tindice]{'fecha_cierre'} )								
		##{
		##	$txtdetallecampos.="              <td><a href=\"" . $Crw::Config::cgiabmtarifVta   . "?action=edit&id_sucursal=" .
		##									$arreglo_ac->[$tindice]{'id_sucursal'} . "&id_regla=" .
		##									$arreglo_ac->[$tindice]{'id_tarifario'} 	  . "\"><img src=\"" . 
		##									$Std::Theme::botoneditar . "\" height=\"25\" border=\"0\" alt=\"Editar\"></a></td>\n";									
		##	$txtdetallecampos.="              <td><a href=\"" . $Crw::Config::cgiabmtarifVta   . "?action=cerrar&id_sucursal=" .
		##									$arreglo_ac->[$tindice]{'id_sucursal'} . "&id_regla=" .
		##									$arreglo_ac->[$tindice]{'id_tarifario'} 	  . "\"><img src=\"" . 
		##									$Std::Theme::botoncerrar . "\" height=\"25\" border=\"0\" alt=\"Cerrar\"></a></td>\n";									
		##}									
		 $txtdetallecampos.="            </tr>\n";
		 $txtdetallecampos.="          	</table>\n";		 
		 
		 $txtdetallecampos.="        </div></td>\n";
		 $txtdetallecampos.="        </tr>\n";
		 $txtdetallecampos.=" </table>\n";
	}

		
    	return $txtdetallecampos;
}


sub imprimoExcelTarifario {
	
	my $object       	= shift;
	my $id_tarifario	= shift;

    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "tarifariosnavi_" . $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/tarifariosnavi.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
    # Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
    my $worksheet = $workbook->add_worksheet();
	
	
    # Set the column width for columns 1, 2, 3 and 4
	$worksheet->set_column(0, 0, 25);
    $worksheet->set_column(1, 1, 40);
	$worksheet->set_column(2, 2, 18);
	$worksheet->set_column(3, 3, 18);
	$worksheet->set_column(4, 4, 18);
    $worksheet->set_column(5, 5, 18);
	$worksheet->set_column(6, 6, 25);
    $worksheet->set_column(7, 7, 18);
	$worksheet->set_column(8, 8, 12);
	$worksheet->set_column(9, 9, 25);

	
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
	

	$worksheet->write($head_line, 0, 'Categorie', 	$header);
    $worksheet->write($head_line, 1, 'Service',		$header);
	$worksheet->write($head_line, 2, 'Route' , 		$header);
    $worksheet->write($head_line, 3, 'Metric', 		$header);
	$worksheet->write($head_line, 4, 'Range From', 	$header);
	$worksheet->write($head_line, 5, 'Range to', 	$header);	
	$worksheet->write($head_line, 6, 'Port',		$header);		
	$worksheet->write($head_line, 7, 'Currency',	$header);		
	$worksheet->write($head_line, 8, 'Price',		$f_price_head);	
	$worksheet->write($head_line, 9, 'Remarks',		$header);	

	my $queryst="";
	$queryst.=" SELECT 
	ncc.grupo_categoria,
 	tc.id_tarifario, 
 	tc.nombre_tarif, 
 	td.id_puerto, 
 	ipu.descripcion as nombre_puerto, 
 	tr.cod_route as route, 
 	tc.id_sucursal, 
 	td.id_metric, 
 	im.metric, 
 	td.id_moneda, 
 	td.id_linea, 
 	isuc.nombre_sucursal, 
 	td.id_item, 
 	td.importe, 
 	td.val_desde, 
 	td.val_hasta, 
 	td.remarks 
	FROM nav_tarifaVenta_cab tc, isa_sucursales isuc,  nav_tarifaVenta_det td
	left join isa_puertos ipu  on ( td.id_puerto = ipu.id_puerto ) 
	left join nav_transportation_routes  tr ON ( td.id_route = tr.id_route )
	left join nav_item_metrics im on im.id_metric = td.id_metric and td.id_item = im.id_item
	join nav_items_category cci on cci.id_item = td.id_item 
	join (select id_grupo_categoria, grupo_categoria from nav_crw_categories group by id_grupo_categoria, grupo_categoria) ncc on cci.id_grupo_categoria = ncc.id_grupo_categoria 
	
	WHERE tc.id_tarifario =  '".$id_tarifario."'
	AND  tc.id_sucursal	= isuc.id_sucursal 
	AND  tc.id_tarifario	= td.id_tarifario
	  
	ORDER BY grupo_categoria, td.id_item, ipu.descripcion, tr.cod_route,  td.id_linea ";
	$Std::Config::debugging_digikol->ShowOnDebug('TarifasVentas.pm --> GetDetalleTarifa:  ' . $queryst . '<br>'); 
	
	my $query		= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);
	my $arreglo	= $query->getfilas();
	my $cant   	= $query->getcantfilas();	
		
		
	my $rec_line = $head_line + 1;	
	my $moneda = ""; 
	for (my $x=0; $x < $cant; $x++)
	{
		# Armo Linea
		
		my $obj_articulo = Ope::Articulo->new($object->{'CONEXION'},$arreglo->[$x]{'id_sucursal'}, 
																		$arreglo->[$x]{'id_item'});
			
		$worksheet->write($rec_line, 0, $arreglo->[$x]{'grupo_categoria'} , 		$f_text);
		$worksheet->write($rec_line, 1, $obj_articulo->getProperty('descripcion'), 	$f_text);

		my $ruta;
		if ($arreglo->[$x]{'route'}){
			$ruta = $arreglo->[$x]{'route'};
		}else{
			$ruta = '-';
		}
		
		$worksheet->write($rec_line, 2, $ruta, $f_text);
		$worksheet->write($rec_line, 3, $arreglo->[$x]{'metric'}, $f_text);
		
		my $val_desde;
		if ($arreglo->[$x]{'val_desde'} > 0){
			$val_desde = $arreglo->[$x]{'val_desde'};
		}else{
			$val_desde = '-';
		} 
		
		$worksheet->write($rec_line, 4, $val_desde, $f_text); 

		my $val_hasta;
		if ($arreglo->[$x]{'val_hasta'} > 0){
			$val_hasta = $arreglo->[$x]{'val_hasta'};
		}else{
			$val_hasta = '-';
		} 		
		
		$worksheet->write($rec_line, 5, $val_hasta, $f_text); 
		
		my $nom_puerto = $arreglo->[$x]{'nombre_puerto'};
		if ( !$arreglo->[$x]{'id_puerto'})
			{ 	$nom_puerto = 'ALL PORTS'; } 
			
		$worksheet->write($rec_line, 6, $nom_puerto, $f_text); 

		my $moneda = 'USD';
		
		if (  $arreglo->[$x]{'id_moneda'} eq 1){	
			$moneda = 'PES';
		}
			
		$worksheet->write($rec_line, 7, $moneda, 					$f_text); 
		$worksheet->write($rec_line, 8, $arreglo->[$x]{'importe'}, 	$f_price); 
		$worksheet->write($rec_line, 9, $arreglo->[$x]{'remarks'}, 	$f_text); 
		
	
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución ope_lisgerenciales.cgi \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;

}

sub borroTarifario{ 
	my $object			= shift; 
	my $id_tarifa_input = shift;
	my $query = Std::Query->new($object->{'CONEXION'}); 
	
	$query->inittran(); 

	#===========================================	 
	# Borro tabla  
	#===========================================	 
	my $query_stmt   = ""; 
	$query_stmt   .= "DELETE FROM nav_tarifaVenta_cab  "; 
	$query_stmt   .= "  WHERE id_tarifario = " .$id_tarifa_input ; 

	my $txt_errores .= $query->ejecutatran($query_stmt);

	my $query_stmt   = ""; 
	$query_stmt   .= "DELETE FROM nav_tarifaVenta_det   "; 
	$query_stmt   .= "  WHERE id_tarifario = " . $id_tarifa_input ; 

	my $txt_errores .= $query->ejecutatran($query_stmt);	
	
	
	if ($txt_errores){
		$query->rollbacktran();
	}else{
		$query->committran(); 
	}

	return $txt_errores; 
	
}

sub checkRateExist () {
	my $object	= shift;
	
	my $query= Std::Query->new($object->{'CONEXION'});
	my $queryst="";
	$queryst.=" SELECT count (*) as cant
				FROM nav_tarifaVenta_cab
				where id_temporada = '".$object->getProperty('id_temporada')."' and cod_client = '".$object->getProperty('cod_client')."' and id_sucursal = '".$object->getProperty('id_sucursal')."' ";
	
	my $q_rec 	  	= $query->queryrecord($queryst);
	my $cant 	= $q_rec->{'cant'};	
	
	return $cant;
	
}

sub cloneRate {
	my $object 	 	= shift;
	my $id_tarifa 	= shift;
	
	my $query_tran    = Std::Query->new($object->{'CONEXION'});

	my $queryst 		= " SELECT NEXT VALUE FOR " . 
								$object->getProperty('sucursal_dblink') . 
							"SEQUENCE_ID_TARIFAVTA AS id_tarifa " ;
	my $id_tarifa_rec     = $query_tran->queryrecord($queryst);
			
	$id_tarifa = $id_tarifa_rec->{'id_tarifa'};
	
	my $txtconsulta = "";
	$txtconsulta .= " 	INSERT INTO nav_tarifaVenta_cab
						(id_sucursal, id_temporada, id_tarifario, cod_client, observaciones, fecha_alta, user_alta, fecha_modif,user_modif)
						values ('".$object->getProperty('id_sucursal')."', '".$object->getProperty('id_temporada')."', '".$id_tarifa."', '".$object->getProperty('cod_client')."', 'Rate cloned automatically',
						getdate(), '".$object->getProperty('id_usuario')."', getdate(), '".$object->getProperty('id_usuario')."')
	";
	$Std::Config::debugging_digikol->ShowOnDebug(' insert tarifario clonado cabecera --LINEA  -> ' .	$txtconsulta . ' <br>');

	my $txt_errores .= $query_tran->ejecutatran($txtconsulta);
	
	#===========================================
	# Grabo la Tabla Detalle tarifa
	#===========================================
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO nav_tarifaVenta_det ( ";
	$txtconsulta .= "   id_tarifario, ";
	$txtconsulta .= "   id_linea, id_item, id_metric, val_desde, val_hasta, id_puerto, id_route, id_moneda, 
								importe, remarks) ";
	$txtconsulta .= " 	SELECT '".$id_tarifa."', id_linea, id_item, id_metric, val_desde, val_hasta, id_puerto, id_route, id_moneda, 
								importe, remarks
								FROM nav_tarifaVenta_det
								where id_tarifario = '".$object->getProperty('id_tarifa_original')."' 
								";
	$Std::Config::debugging_digikol->ShowOnDebug(' insert tarifario clonado  -> ' .	$txtconsulta . ' <br>');
	my $txt_errores .= $query_tran->ejecutatran($txtconsulta);


	
	return $txt_errores, $id_tarifa;
}

1;
