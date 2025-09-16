#!/usr/bin/perl 
##############################################################################
# Nombre Clase: 	Articulo
# Ubicación:		Ope
# Descripción: 		Administra Articulos
#
# Version:				1.00
# Fecha de Release:		05/09/2007
# Autor:				Diego Arcusin
# Version:				2.00
# Fecha de Release:		03/11/2014
# Autor:				Martha Quinteros 
# Comentarios : 		Actualización regional
##############################################################################
package Ope::Articulo;
use strict;
use Ope::PlanCuenta;				
sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_sucursal		= shift;
	my $id_articulo		= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $id_articulo ne "" and $id_sucursal ne "" ) {
		$object->getDatosArticulo($id_sucursal, $id_articulo);
	}
	else {
		$object->inicializoArticulo( $id_sucursal);
	}

	return $object;
}


sub getDatosArticulo {
	my $object       	= shift;
	my $id_sucursal		= shift;
	my $id_articulo 	= shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT ii.*, isu.nombre_sucursal, isu.nombre_db, isu.schema_db ";
	$queryst.=" FROM isa_items ii, isa_sucursales isu ";
	$queryst.=" WHERE ii.id_sucursal = isu.id_sucursal"; 
	$queryst.="  AND  ii.id_sucursal 	= " . $id_sucursal;
	$queryst.="  AND  ii.id_item 		= '" . $id_articulo . "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('QUERY OBJ ARTICULO:'
											. $queryst	. '... <br>');

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_sucursal',	   		$query_rec->{'id_sucursal'} );
	$object->setProperty('id_item',		   		$query_rec->{'id_item'} );
	$object->setProperty('descripcion', 	  	$query_rec->{'descripcion'} );
	$object->setProperty('id_sub_rubro', 	  	$query_rec->{'id_sub_rubro'} );
	$object->setProperty('id_tipo', 	  		$query_rec->{'id_tipo'} );
	$object->setProperty('id_tipo_facturacion', $query_rec->{'id_tipo_facturacion'} );
	$object->setProperty('detalle_voucher',		$query_rec->{'detalle_voucher'} );
	$object->setProperty('id_unidad', 	  		$query_rec->{'id_unidad'} );
	$object->setProperty('forma_calculo',  		$query_rec->{'forma_calculo'} );
	$object->setProperty('formula',  			$query_rec->{'formula'} );
	$object->setProperty('calcula_x_default',  	$query_rec->{'calcula_x_default'} );
	$object->setProperty('cant_x_default',  	$query_rec->{'cant_x_default'} );
	$object->setProperty('id_estado', 		  	$query_rec->{'id_estado'} );
	$object->setProperty('nombre_sucursal', 	$query_rec->{'nombre_sucursal'} );
	$object->setProperty('nombre_db', 		  	$query_rec->{'nombre_db'} );
	$object->setProperty('schema_db', 		  	$query_rec->{'schema_db'} );
	$object->setProperty('tipo_carga', 		  	$query_rec->{'tipo_carga'} );
	$object->setProperty('orden_impresion',	  	$query_rec->{'orden_impresion'} );
	$object->setProperty('primer_puerto', 	  	$query_rec->{'primer_puerto'} );
	$object->setProperty('ultimo_puerto', 	  	$query_rec->{'ultimo_puerto'} );
	$object->setProperty('servfull', 		  	$query_rec->{'servfull'} );
	$object->setProperty('servopa', 		  	$query_rec->{'servopa'} );
	$object->setProperty('servcharter', 	  	$query_rec->{'servcharter'} );
	$object->setProperty('tipo_costa', 		  	$query_rec->{'tipo_costa'} );
	$object->setProperty('bonificable', 		$query_rec->{'bonificable'} );
	

	return 1;
}

sub getUnidadMedidaCompra{
	my $object = shift;
	
	
	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $object->getProperty('id_sucursal'));
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	
	my $queryst="";
	$queryst.=" SELECT uc.ID_MEDIDA_COMPRA ";
	$queryst.=" FROM " . 	$sucursal_aux->getProperty('dblink') . $Tango::Config::tablaarticulos . ' a , ' . 
							$sucursal_aux->getProperty('dblink') . $Tango::Config::tablaarticulosUCompra . ' uc ';	
	$queryst.=" WHERE a.COD_ARTICU	= '" . $object->getProperty('cod_tango') . "' ";
	$queryst.="   AND a.ID_STA11 	= uc.ID_STA11 " ;

	
	$Std::Config::debugging_digikol->ShowOnDebug('Articulo.pm --> getUnidadMedidaCompra : '	. $queryst	. '... <br>');
	my $query_rec = $query->queryrecord($queryst);

	return $query_rec->{'ID_MEDIDA_COMPRA'};

}

sub getDatosArticuloFromTango {
	my $object      	= shift;
	my $id_sucursal		= shift;
	my $cod_articulo 	= shift;

	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal);
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT isa_items.* ";
	$queryst.=" FROM isa_items, ";
	$queryst.="  " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaarticulos . ' a ';	
	$queryst.=" WHERE a." . $Tango::Config::campo_cod_articulo . " = '" . $cod_articulo . "' ";
	$queryst.="   AND isa_items.id_item 	= a." . $Tango::Config::campo_id_articulo;
	$queryst.="   AND isa_items.id_sucursal = " . $id_sucursal ;
	
$Std::Config::debugging_digikol->ShowOnDebug('QUERY getDatosArticuloFromTango:'
											. $queryst	. '... <br>');


	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_sucursal',		   	$query_rec->{'id_sucursal'} );
	$object->setProperty('id_item',		   		$query_rec->{'id_item'} );
	$object->setProperty('descripcion', 	  	$query_rec->{'descripcion'} );
	$object->setProperty('id_sub_rubro', 	  	$query_rec->{'id_sub_rubro'} );
	$object->setProperty('id_tipo', 	  		$query_rec->{'id_tipo'} );
	$object->setProperty('id_tipo_facturacion', $query_rec->{'id_tipo_facturacion'} );
	$object->setProperty('detalle_voucher', 	$query_rec->{'detalle_voucher'} );
	$object->setProperty('id_unidad', 	  		$query_rec->{'id_unidad'} );
	$object->setProperty('forma_calculo',  		$query_rec->{'forma_calculo'} );
	$object->setProperty('formula',  			$query_rec->{'formula'} );
	$object->setProperty('calcula_x_default',  	$query_rec->{'calcula_x_default'} );
	$object->setProperty('cant_x_default',  	$query_rec->{'cant_x_default'} );
	$object->setProperty('id_estado', 		  	$query_rec->{'id_estado'} );
	$object->setProperty('cod_tango',	   		$cod_articulo );

	return 1;
}

sub getCodTango {
	my $object      = shift;

    my $sucursal_aux= Ope::Sucursal->new( $object->{'CONEXION'}, $object->getProperty('id_sucursal'));
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT " . $Tango::Config::campo_cod_articulo;
	$queryst.=" FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaarticulos;
	$queryst.=" WHERE " . $Tango::Config::campo_id_articulo . " = " . $object->getProperty('id_item') . " ";

	my $query_rec = $query->queryrecord($queryst);

	$object->setProperty('cod_tango',	   		$query_rec->{$Tango::Config::campo_cod_articulo} );

	return 1;
}


sub inicializoArticulo{
	my $object 		= shift;
	my $id_sucursal	= shift;

	$object->setProperty('id_sucursal',	   		$id_sucursal);
	$object->setProperty('id_item',		   		'');
	$object->setProperty('id_sub_rubro', 	  	'');
	$object->setProperty('id_tipo', 	  		'');
	$object->setProperty('id_tipo_facturacion', '');
	$object->setProperty('detalle_voucher',		'');
	$object->setProperty('id_unidad', 	  		'');
	$object->setProperty('descripcion', 	  	'');
	$object->setProperty('calcula_x_default',  	'');
	$object->setProperty('id_estado', 		  	'');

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

sub getGeneraOC {
	my $object = shift;
	my $retorno=0;
	
	if ($object->getProperty('id_tipo_facturacion') eq "OCR"
	   or $object->getProperty('id_tipo_facturacion') eq "OCM" )
		{$retorno=1;}

	return $retorno;
}

sub getModificaPrecioOC {
	my $object = shift;
	my $retorno=0;
	
	if ($object->getProperty('id_tipo_facturacion') eq "OCM" )
		{$retorno=1;}

	return $retorno;
}
sub dependeDeLaOperacion {
	my $object = shift;
	my $retorno=0;
	
	if ($object->getProperty('id_tipo') eq "OP")
		{$retorno=1;}

	return $retorno;
}

sub dependeDelPuerto {
	my $object = shift;
	my $retorno=0;
	
	if ($object->getProperty('id_tipo') eq "PU")
		{$retorno=1;}

	return $retorno;
}

sub precioPorSistema {
	my $object = shift;
	my $retorno=0;
	
	if ($object->getProperty('forma_calculo') eq "SI")
		{$retorno=1;}

	return $retorno;
}

sub getDescUnidad {
	my $object       = shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT * ";
	$queryst.=" FROM isa_unidades ";
	$queryst.=" WHERE id_unidad = '" . $object->getProperty('id_unidad') . "' ";

	my $query_rec = $query->queryrecord($queryst);

	return $query_rec->{'descripcion'};
}

sub graboItem {

	my $object  = shift;
	
	
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= " INSERT INTO isa_items ( id_sucursal, id_item, descripcion, id_sub_rubro, id_tipo, ";
    $txtconsulta .= "                         id_unidad, forma_calculo, formula, calcula_x_default, cant_x_default, ";
	$txtconsulta .= "                         id_estado, id_tipo_facturacion , detalle_voucher, bonificable)"; 
    $txtconsulta .= " VALUES ( ";
    $txtconsulta .= " " . $object->getProperty('id_sucursal')  . " ";
	$txtconsulta .= ", " . $object->getProperty('id_item')  . " ";
	$txtconsulta .= ", '" . $object->getProperty('descripcion')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('id_sub_rubro')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('id_tipo')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('id_unidad')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('forma_calculo')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('formula')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('calcula_x_default')  . "' ";
	$txtconsulta .= ", " . $object->getProperty('cant_x_default')  . " ";
	$txtconsulta .= ", '" . $object->getProperty('id_estado')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('id_tipo_facturacion')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('detalle_voucher')  	 . "' ";
	$txtconsulta .= ", '" . $object->getProperty('bonificable')  . "');  ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Insert isa_items : ' . $txtconsulta . '  <br>'); 
	
	my $txt_errores = $query->ejecuta($txtconsulta);
	
	return $txt_errores;

} 


sub actualizoItem {

	my $object  = shift;
	
	
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= " UPDATE isa_items ";
	$txtconsulta .= "   SET  descripcion 		= 	'" . $object->getProperty('descripcion')  	. "' ";
	$txtconsulta .= ",       id_sub_rubro		= 	'" . $object->getProperty('id_sub_rubro')  	. "' ";
	$txtconsulta .= ", 		 id_tipo			= 	'" . $object->getProperty('id_tipo') 		 . "' ";
	$txtconsulta .= ", 		 id_unidad			= 	'" . $object->getProperty('id_unidad')  	. "' ";
	$txtconsulta .= ", 		 forma_calculo		= 	'" . $object->getProperty('forma_calculo')  . "' ";
	$txtconsulta .= ", 		 formula			= 	'" . $object->getProperty('formula')  		. "' ";
	$txtconsulta .= ", 		 calcula_x_default	= 	'" . $object->getProperty('calcula_x_default')  . "' ";
	$txtconsulta .= ",		 cant_x_default		= 	 " . $object->getProperty('cant_x_default')  	. " ";
	$txtconsulta .= ", 		 id_estado			=	'" . $object->getProperty('id_estado')  		. "' ";
	$txtconsulta .= ", 		 id_tipo_facturacion=	'" . $object->getProperty('id_tipo_facturacion'). "' ";
	$txtconsulta .= ", 		 detalle_voucher	=	'" . $object->getProperty('detalle_voucher'). "' ";
	$txtconsulta .= ", 		 bonificable		=	'" . $object->getProperty('bonificable'). "' ";$txtconsulta .= " WHERE  id_sucursal 	= " . $object->getProperty('id_sucursal')  				. " ";
	$txtconsulta .= "   AND  id_item 		= " . $object->getProperty('id_item')  					. "; ";

	$Std::Config::debugging_digikol->ShowOnDebug('Update isa_items : ' . $txtconsulta . '  <br>'); 
	
	my $txt_errores = $query->ejecuta($txtconsulta);
	
	return $txt_errores;

} 


sub borroItem{ 
	my $object		= shift; 
	

	my $query = Std::Query->new($object->{'CONEXION'}); 
	
	#===========================================	 
	# Borro tabla  
	#===========================================	 
	my $query_stmt   = ""; 
	$query_stmt   .= "DELETE FROM isa_items  "; 
	$query_stmt   .= "  WHERE id_item = " . $object->getProperty('id_item'); 
	$query_stmt   .= "    AND id_sucursal = " .$object->getProperty('id_sucursal'); 

	my $txt_errores = $query->ejecuta($query_stmt); 

	return $txt_errores; 
} 
# sub getBotonera() {
	# my $object			= shift;
	# my $id_sucursal		= shift;
	# my $id_item			= shift;
	# my $tipo			= shift;
	

	# my $txt_botonera="";

	# my $tagimgedit 	= Std::HTMLObject->new();
	# $tagimgedit->setproperty('tipo','img');
	# $tagimgedit->setproperty('name','img_edit');
	# $tagimgedit->setproperty('alt','Editar Articulo');

	# my $tagimgdelete	= Std::HTMLObject->new();
	# $tagimgdelete->setproperty('tipo','img');
	# $tagimgdelete->setproperty('name','img_delete');
	# $tagimgdelete->setproperty('alt','Eliminar el Artículo ');

	# my $atributos=undef;
	# $atributos->{'height'}='25';
	# $atributos->{'border'}='0';

	# if ($tipo eq "GRANDE")
		# {
			# $tagimgedit->setproperty('src',$Std::Theme::botoneditargde);
			# $tagimgedit->setproperty('atributos',$atributos);

			# $tagimgdelete->setproperty('src',$Std::Theme::botoneliminargde);
			# $tagimgdelete->setproperty('atributos',$atributos);
		# }
	# else
		# {
			# $tagimgedit->setproperty('src',$Std::Theme::botoneditar);
			# $tagimgedit->setproperty('atributos',$atributos);

			# $tagimgdelete->setproperty('src',$Std::Theme::botoneliminar);
			# $tagimgdelete->setproperty('atributos',$atributos);
		# }

	# $txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\">\n";
	# $txt_botonera.="	<tr>\n";

	# # Armo celda de Agregar
	# my $linktag = Std::HTMLObject->new();
	# $linktag->setproperty('tipo', 'link');
	# $linktag->setproperty('name', 'linkeditar');
	# $linktag->setproperty('href', $Ope::Config::cgiitems . "?action=alta");
	# $linktag->setproperty('content',$tagimgedit->gethtml());
	# my $atributos=undef;
	# $linktag->setproperty('atributos',$atributos);

	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','editar');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	# $tag->setproperty('content',$linktag->gethtml());
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $txt_botonera.=$tag->gethtml();


	# # Armo celda de Eliminación
	# my $linktag = Std::HTMLObject->new();
	# $linktag->setproperty('tipo', 'link');
	# $linktag->setproperty('name', 'linkdelete');
	# $linktag->setproperty('href', "javascript:elimina('el ítem " . $id_item . "','" . $Ope::Config::cgiitems . "?action=delete&item=" . $id_item . "&sucursal=" . $id_sucursal . "');");
	# $linktag->setproperty('content',$tagimgdelete->gethtml());
	# my $atributos=undef;
	# $linktag->setproperty('atributos',$atributos);

	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','delete');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	# $tag->setproperty('content',$linktag->gethtml());
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $txt_botonera.=$tag->gethtml();

	# $txt_botonera.="	</tr>\n";
	# $txt_botonera.="</table>\n";

	# return $txt_botonera;
# }

sub getBotonera {
	my $object 			= shift;
	my $permisos		= shift;
	my $botoneraparam 	= shift;

	my $txtbotonera="";

   	

	my $cgiaux=$Seg::Config::cgiabmgen;
	
	$Std::Config::debugging_digikol->ShowOnDebug("En botonera <br>");
	
	if ($botoneraparam eq "FULL")
	    {
		$txtbotonera.="<table width=\"0\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
		$txtbotonera.=" <tr> \n";
		
	 	
		
		# Acción alta
		if (!$permisos->tienepermiso('alta'))
			{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botonagregarnohabilit . "\" width=\"100\" border=\"0\" alt=\"No se puede agregar\"></td>\n";}
		else
			{$txtbotonera.="  <td><a href=\"" . $Ope::Config::cgiitems . "?action=alta\"><img src=\"" . $Seg::Config::botonagregargde . "\" width=\"100\" border=\"0\" alt=\"Agregar\"></a></td>\n";}
		# Acción modificación
		if (!$permisos->tienepermiso('modificacion'))
			{$txtbotonera.="  <td><img src=\"" . $Seg::Configbotoneditargdeinhab. "\" width=\"100\" border=\"0\" alt=\"No se puede modificar\"></td>\n";}
		else
			{$txtbotonera.="  <td><a href=\"" .$Ope::Config::cgiitems . "?action=edit&id_sucursal=" . $object->getProperty('id_sucursal') 
													. "&id_item=" . $object->getProperty('id_item') . " \"><img src=\"" . $Seg::Config::botoneditargde . "\" width=\"100\" border=\"0\" alt=\"Editar\"></a></td>\n";}
		# Acción baja
		if (!$permisos->tienepermiso('baja'))
			{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" width=\"100\" border=\"0\" alt=\"No se puede eliminar\"></td>\n";}
		else
			{$txtbotonera.="  <td><a href=\"javascript:eliminaentidad('" . $object->getProperty('id_item') . "','" . $object->getProperty('descripcion') . "','" . 
												$Ope::Config::cgiitems . "?action=delete&id_sucursal=" . $object->getProperty('id_sucursal')  . 
												"&id_item=" . $object->getProperty('id_item') . "');\"><img src=\"" . $Seg::Config::botoneliminargde . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></a></td>\n";}
		# Acción consulta
		$txtbotonera.="  <td><a href=\"" . $Ope::Config::cgiitems . "?action=consulta\"><img src=\"" . $Seg::Config::botonconsultargde . "\" width=\"100\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		$txtbotonera.="  <td><a href=\"javascript:window.print();\"><img src=\"" . $Seg::Config::botonimprimirgde . "\" width=\"100\" border=\"0\"></a></td>\n";
		$txtbotonera.=" </tr>\n";
		$txtbotonera.="</table>\n";
	    }
	elsif ($botoneraparam eq "INICIAL")
	    {	    	
		
		$Std::Config::debugging_digikol->ShowOnDebug("voy por la botonera inicial <br>");
		$txtbotonera.="<table width=\"0\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
		$txtbotonera.=" <tr> \n";

	 	 
		$txtbotonera.="  <td><a href=\"" .  $Ope::Config::cgiitems . "?action=alta\"\"><img src=\"" . $Seg::Config::botonagregargde . "\" width=\"100\" border=\"0\" alt=\"Agregar\"></a></td>\n";
		$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneditargdeinhab . "\" width=\"100\" border=\"0\" alt=\"Editar\"></td>\n";
		$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></td>\n";
		$txtbotonera.="  <td><a href=\"" .   $Ope::Config::cgiitems . "?action=consulta\"><img src=\"" . $Seg::Config::botonconsultargde . "\" width=\"100\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		$txtbotonera.="  <td><a href=\"javascript:window.print();\"><img src=\"" . $Seg::Config::botonimprimirgde . "\" width=\"100\" border=\"0\"></a></td>\n";
		$txtbotonera.=" </tr>\n";
		$txtbotonera.="</table>\n";
	    }

	return $txtbotonera;
}

sub ArmoTablaPuertosVoucher () {
	my $object		= shift;
	my $id_item 	= shift;
	my $forminput 	= shift;
	my $id_sucursal	= shift;
	my $disabled	= shift;

	my $arreglopuertos;
	my $cantpuertos = 0;

	#=== Cargo el Array de Puertos
	my $querypuertos= Std::Query->new($object->{'CONEXION'});
	my $txt_query = "SELECT '0' as id_puerto, 'GENERICO' as descripcion ";
	##Si la sucursal es navi, agrego sus puertos
	if ($id_sucursal eq '7'){
		$txt_query .= " UNION SELECT id_puerto, descripcion FROM isa_puertos WHERE cruable = 'Y'  ORDER BY id_puerto";
	}
	$querypuertos->querymultiple($txt_query );
	$arreglopuertos	= $querypuertos->getfilas();
	$cantpuertos   	= $querypuertos->getcantfilas(); 
	 

    my $listado_html	="";
    my $validaciones	="";
    $listado_html .= "<table border=1 cellpadding=2 cellspacing=0>\n";
	
	
	#==== Header de la Columna Puerto
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_puerto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Puerto');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	
	#==== Header de la Columna Voucher
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_detalle_voucher');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Descripci&oacute;n');
	my $atributos=undef;
	$atributos->{'width'}='300';
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Campo cantidad de registros
	my $tag2 = Std::HTMLObject->new();	
	$tag2->setproperty('tipo','hidden');
	$tag2->setproperty('name','cant_puertos');
	$tag2->setproperty('id','cant_puertos');
	$tag2->setproperty('value',$cantpuertos);
	my $atributos=undef;
	$tag2->setproperty('atributos',$atributos);
	$listado_html.=$tag2->gethtml();


	
    for (my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
	 {
	 	my $id_puerto	= $arreglopuertos->[$x_puertos]{'id_puerto'};
	 	my $desc_puerto	= $arreglopuertos->[$x_puertos]{'descripcion'};

		$listado_html .= "<tr>\n";
		#==== Detalle de la Columna Puerto
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','puerto_' . $x_puertos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$desc_puerto);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $voucher;
		my $observaciones;
		if ($object->getProperty('id_item')){
			$voucher = $object->getVoucherPuerto($id_item, $id_puerto, $id_sucursal);
		}
		
		if ($forminput){
			if ($forminput->getfield('detalle_voucher_'.$x_puertos)){
				$voucher = $forminput->getfield('detalle_voucher_'.$x_puertos);
			}
		}
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','id_puerto_' . $x_puertos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('value',$id_puerto);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','textarea');
		$campoaux->setproperty('name', 'detalle_voucher_'.$x_puertos);
		$campoaux->setproperty('value',$voucher);
		$campoaux->setproperty('content',$voucher);

		my $atributos=undef;
		if ($disabled){
			$atributos->{'disabled'}='true';
		}
		$atributos->{'size'}='300';
		$atributos->{'width'}='800';
		$atributos->{'maxlength'}='1024';
		$atributos->{'style'}='align:center';
		$atributos->{'rows'}='3';
		$atributos->{'cols'}='70';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		my $content= $campoaux->gethtml();
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','detalle_voucher_'.$x_puertos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		$listado_html .= "</tr>\n";
	 }

   $listado_html .= "<tr>\n";

   $listado_html .= "</table>\n";

   return $listado_html, $validaciones;
}

sub ArmoTablaItemsPlanCuenta () {
	my $object				= shift;
	##my $disabled			= shift;


	my $planCuentasaux 							= Ope::PlanCuenta->new($object->{'CONEXION'});
	my ($cantPlanCuentas, $arregloPlanCuentas) 	= $planCuentasaux->getPlanCuentas('',1);
	# my $arregloclientes;
	# my $cantclientes = 0;

	#=== Cargo el Array de Planes de cuentas
	# my $queryclientes= Std::Query->new($object->{'CONEXION'});
	# my $txt_query = " SELECT id_planCuentas, nombre_plan
					   # FROM  nav_planCuentas p
					   # ORDER BY nombre_plan ";	
					   
	# $Std::Config::debugging_digikol->ShowOnDebug('QUERY DATOS PLAN CUENTA:'	. $txt_query	. '... <br>');				   
	
	# $queryclientes->querymultiple($txt_query );
	# $arregloclientes	= $queryclientes->getfilas();
	# $cantclientes   	= $queryclientes->getcantfilas(); 
	 

    my $listado_html	="";
    my $validaciones	="";
    $listado_html .= "<table border=1 cellpadding=2 cellspacing=0>\n";
	
	
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_plan');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Plan de Cuentas');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nombre');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nombre Item');
	my $atributos=undef;
	$atributos->{'width'}='500';
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nombre');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Departamento');
	my $atributos=undef;
	$atributos->{'width'}='150';
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	
	#==== Campo cantidad de registros
	my $tag2 = Std::HTMLObject->new();	
	$tag2->setproperty('tipo','hidden');
	$tag2->setproperty('name','cantclientes');
	$tag2->setproperty('id','cantclientes');
	$tag2->setproperty('value',$cantPlanCuentas);
	my $atributos=undef;
	$tag2->setproperty('atributos',$atributos);
	$listado_html.=$tag2->gethtml();


	
    for (my $x_clientes=0; $x_clientes<$cantPlanCuentas; $x_clientes++)
	 {
		$Std::Config::debugging_digikol->ShowOnDebug('PLAN CUENTAS  -> ' .	$arregloPlanCuentas->[$x_clientes]{'id_planCuentas'} . ' <br>');
		$planCuentasaux->setProperty('id_plancuentas', $arregloPlanCuentas->[$x_clientes]{'id_planCuentas'});

		my $reg_planitem = 	$planCuentasaux->getDatosItemPlanCuentas($object->getProperty('id_item'), $object->getProperty('id_sucursal'));
	 	$listado_html .= "<tr>\n";
		#==== Detalle de la Columna Puerto
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','plan_' . $x_clientes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arregloPlanCuentas->[$x_clientes]{'nombre_plan'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $nombre_item 	= '';
		my $id_depto_old 	= '';
		my $observaciones;
		if ($reg_planitem->{'id_item'}){
			$nombre_item 	= $reg_planitem->{'nombre_item'};
			$id_depto_old 	= $reg_planitem->{'id_depto'};
		}
		
				
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','id_plan_' . $x_clientes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('value',$arregloPlanCuentas->[$x_clientes]{'id_planCuentas'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','textarea');
		$campoaux->setproperty('name', 'nombre_item_'.$x_clientes);
		$campoaux->setproperty('value',$nombre_item);
		$campoaux->setproperty('content',$nombre_item);
		my $atributos=undef;
		# if ($disabled){
			# $atributos->{'disabled'}='true';
		# }
		$atributos->{'size'}='300';
		$atributos->{'width'}='800';
		$atributos->{'maxlength'}='1024';
		$atributos->{'style'}='align:center';
		$atributos->{'rows'}='2';
		$atributos->{'cols'}='50';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		my $content= $campoaux->gethtml();
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','nombre_item_'.$x_clientes);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		#==== Campo tipo buque
		my $v_combo_deptos 		= Std::ComboTabla->new($object->{'CONEXION'}, 'id_depto'.$x_clientes, 
										"nav_planCuentasDeptos WHERE id_planCuentas = " . $arregloPlanCuentas->[$x_clientes]{'id_planCuentas'} ,
										'id_depto', 'nombre_depto', 
										$id_depto_old,'','');
		my $combo_deptos		= $v_combo_deptos->gethtml('Y', '', 'value', 'asc');
		##my $v_combo_deptos  = $object->ArmoComboDeptosPlanes('id_depto'.$x_clientes, $id_depto_old,$arregloPlanCuentas->[$x_clientes]{'id_planCuentas'});
		##my $combo_deptos	    = $v_combo_deptos->gethtml('Y','', $id_depto_old, 'asc');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$combo_deptos);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.="      " . $tag->gethtml();
		
		
		$listado_html .= "</tr>\n";
	 }

   $listado_html .= "<tr>\n";

   $listado_html .= "</table>\n";

   return $listado_html, $validaciones;
}
sub getVoucherPuerto () {
	my $object			= shift;
	my $id_item			= shift;
	my $id_puerto		= shift;
	my $id_sucursal		= shift;
	
	my $query= Std::Query->new($object->{'CONEXION'});
	my $queryst="";
	$queryst.=" SELECT *
				FROM isa_vouchers_items_puertos
				WHERE id_item = '".$id_item."' and id_puerto = '".$id_puerto."' and id_sucursal = '".$id_sucursal."' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('voucher puerto  -> ' .	$queryst . ' <br>');
	
	my $q_rec 	= $query->queryrecord($queryst);
	my $voucher = $q_rec->{'detalle_voucher'};	
	
	return $voucher;
	
}

sub deleteVouchersPuertos {
	
	my $object 		= shift;
	my $query_tran	= shift;
	
	my $txtconsulta   = ""; 
	$txtconsulta   .= "DELETE FROM isa_vouchers_items_puertos  "; 
	$txtconsulta   .= "  WHERE id_item = " .$object->getProperty('id_item')."  and id_sucursal = '".$object->getProperty('id_sucursal')."'  ";
		
	$Std::Config::debugging_digikol->ShowOnDebug(' delete_vouchers -> ' .	$txtconsulta . ' <br>');

	my $txt_errores = $query_tran->ejecutatran($txtconsulta);

	return $txt_errores;
}


sub graboDetalleVoucher {
	my $object 				= shift;
	my $query_tran			= shift;
	
	my $query = Std::Query->new( $object->{'CONEXION'} );

	#===========================================
	# Grabo la Tabla Detalle Voucher
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_vouchers_items_puertos ( ";
	$txtconsulta .= "   id_puerto, ";
	$txtconsulta .= "   id_item, ";
	$txtconsulta .= "   id_sucursal, ";
	$txtconsulta .= "   detalle_voucher, ";
	$txtconsulta .= "   id_usuario ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "   '" . $object->getProperty('id_puerto')		. "' ,";
	$txtconsulta .= "   '" . $object->getProperty('id_item')		. "' ,";
	$txtconsulta .= "   '" . $object->getProperty('id_sucursal')		. "' ,";
	$txtconsulta .= "   '" . $object->getProperty('detalle_voucher')		. "' ,";
	$txtconsulta .= "   '" . $object->getProperty('id_usuario')	. " ' ";
	$txtconsulta .= " ) ";
	$Std::Config::debugging_digikol->ShowOnDebug(' graboDetalleVoucher  -> ' .	$txtconsulta . ' <br>');
	my $txt_errores = $query_tran->ejecutatran($txtconsulta);

	return $txt_errores;

}
1;
