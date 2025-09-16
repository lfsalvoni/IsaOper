#!/usr/bin/perl 
##############################################################################
# Nombre Clase: 	Prestador
# Ubicación:		Ope
# Descripción: 		Administra Prestadores
#
# Version:				1.00
# Fecha de Release:		05/09/2007
# Autor:				Diego Arcusin
##############################################################################
package Ope::Prestador;
use strict;

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_sucursal		= shift;
	my $id_prestador	= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $id_prestador ne "" and $id_sucursal ne "") {
		$object->getDatosPrestador($id_sucursal, $id_prestador);
	}
	else {
		$object->inicializoPrestador();
	}

	return $object;
}

sub getDatosPrestador {
	my $object      	= shift;
	my $id_sucursal		= shift;
	my $id_proveedor 	= shift;

	
	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal);
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" " . $Tango::Config::campo_id_proveedor 		. " as codigo_proveedor, ";
	$queryst.=" " . $Tango::Config::campo_desc_proveedor    . " as nombre_proveedor, ";
	$queryst.=" " . $Tango::Config::campo_cod_ext_proveedor . " as cod_ext_proveedor ";
	$queryst.=" FROM " .  $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaproveedores . " ";
	$queryst.=" WHERE " . $Tango::Config::campo_id_proveedor . " = " . $id_proveedor . " ";

	##$Std::Config::debugging_digikol->ShowOnDebug('Query Proveedor: ' . $queryst . '<br>');

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty( 'codigo',		   		$query_rec->{'codigo_proveedor'} );
	$object->setProperty( 'descripcion', 	  	$query_rec->{'nombre_proveedor'} );
	$object->setProperty( 'cod_ext_proveedor', 	$query_rec->{'cod_ext_proveedor'} );
	$object->setProperty( 'id_sucursal', 		$id_sucursal );

	return 1;
}
sub getDatosCondComprPrestador {
	my $object       = shift;
	
	my $sucursal_aux = Ope::Sucursal->new( $object->{'CONEXION'} , $object->getProperty('id_sucursal'));
	

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.="     COD_CONDIC , ";
	$queryst.=" 	DESC_CONDI, ";
	$queryst.=" 	A_VENCER ";
	$queryst.=" FROM "  . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacondcompra . " ";
	$queryst.=" WHERE COD_CONDIC = '" . $object->getProperty('cond_compr') . "' ";

	$Std::Config::debugging_digikol->ShowOnDebug('Prestador -- > getDatosCondComprPrestador : ' . $queryst . '<br>');

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	# Compatibilidad
	$object->setProperty( 'cod_condic', 		$query_rec->{'COD_CONDIC'} );
	$object->setProperty( 'desc_condi', 		$query_rec->{'DESC_CONDI'} );
	$object->setProperty( 'a_vencer', 			$query_rec->{'A_VENCER'} );
	
}
sub getDatosFromCod {
	my $object       	= shift;
	my $id_sucursal		= shift;
	my $cod_proveedor 	= shift;

	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal);
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" " . $Tango::Config::campo_id_proveedor			 . " as codigo_proveedor, ";
	$queryst.=" " . $Tango::Config::campo_desc_proveedor 		 . " as nombre_proveedor, ";
	$queryst.=" " . $Tango::Config::campo_cod_ext_proveedor		 . " as cod_ext_proveedor ";
	$queryst.=" FROM " . $sucursal_aux->getProperty('dblink') .  $Tango::Config::tablaproveedores . " ";
	$queryst.=" WHERE " . $Tango::Config::campo_cod_ext_proveedor . " = '" . $cod_proveedor . "' ";

	##$Std::Config::debugging_digikol->ShowOnDebug('PRESTADOR.pm -- getDatosFromCod -->: ' . $queryst . '<br>');

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty( 'codigo',		   		$query_rec->{'codigo_proveedor'} );
	$object->setProperty( 'descripcion', 	  	$query_rec->{'nombre_proveedor'} );
	$object->setProperty( 'cod_ext_proveedor', 	$query_rec->{'cod_ext_proveedor'} );
	$object->setProperty( 'id_sucursal', 		$id_sucursal );
	

	return 1;
}

sub inicializoPrestador{
	my $object = shift;

	$object->setProperty( 'codigo',   			   '' );
	$object->setProperty( 'descripcion',          '' );
	$object->setProperty( 'id_sucursal',          '' );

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

sub GetComboPrestadores {
	my $object			= shift;
	my $id_sucursal		= shift;
	my $id_puerto		= shift;
	my $id_item			= shift;
	my $id_proveedor_sel= shift;

	
	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal);
	
	#===========================================
	# Traigo Prestador del Item
	#===========================================
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" " . $Tango::Config::campo_id_proveedor . " as codigo_proveedor, ";
	$queryst.=" "  . $Tango::Config::campo_desc_proveedor . " as nombre_proveedor ";
	$queryst.=" FROM isa_prestaciones, ";
	$queryst.="	" . $sucursal_aux->getProperty('dblink') .  $Tango::Config::tablaproveedores . " ";
	$queryst.=" WHERE id_puerto 	= '" . $id_puerto . "' ";
	$queryst.="   AND id_item		=  " . $id_item;
	$queryst.="   AND id_sucursal	=  " . $id_sucursal;
	$queryst.="   AND isa_prestaciones.id_proveedor = " . $Tango::Config::campo_id_proveedor;
	$queryst.=" ORDER BY " . $Tango::Config::tablaproveedores . "." . $Tango::Config::campo_desc_proveedor;

	my $queryprestadores = Std::Query->new($object->{'CONEXION'});
	$queryprestadores->querymultiple($queryst);		
	my $arregloprestadores	= $queryprestadores->getfilas();		   
	my $cantprestadores   	= $queryprestadores->getcantfilas();

	my $combotipo= Std::ComboOpciones->new('prestador',$id_proveedor_sel); 

    for (my $x_prestadores=0; $x_prestadores<$cantprestadores; $x_prestadores++)
	 {
		$combotipo->addopcion($arregloprestadores->[$x_prestadores]{'codigo_proveedor'},$arregloprestadores->[$x_prestadores]{'nombre_proveedor'});
	 }
	 
	return $combotipo;
}

sub getDatosCondComprPrestador {
	my $object       = shift;
	
	my $sucursal_aux = Ope::Sucursal->new( $object->{'CONEXION'} , $object->getProperty('id_sucursal'));
	

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.="     COD_CONDIC , ";
	$queryst.=" 	DESC_CONDI, ";
	$queryst.=" 	A_VENCER ";
	$queryst.=" FROM "  . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacondcompra . " ";
	$queryst.=" WHERE COD_CONDIC = '" . $object->getProperty('cond_compr') . "' ";

	$Std::Config::debugging_digikol->ShowOnDebug('Prestador -- > getDatosCondComprPrestador : ' . $queryst . '<br>');

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	# Compatibilidad
	$object->setProperty( 'cod_condic', 		$query_rec->{'COD_CONDIC'} );
	$object->setProperty( 'desc_condi', 		$query_rec->{'DESC_CONDI'} );
	$object->setProperty( 'a_vencer', 			$query_rec->{'A_VENCER'} );
	
}

sub GetComboEspecialPrestadores {
	my $object			= shift;
	my $id_sucursal		= shift;
	my $id_puerto		= shift;
	my $id_item			= shift;
	my $id_proveedor_sel= shift;
	
	
	$Std::Config::debugging_digikol->ShowOnDebug("Consulta de función: GetComboEspecialPrestadores: --> "
								. $id_sucursal . ' <br>');

	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal);
	
	#===========================================
	# Traigo Prestador del Item
	#===========================================
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" " . $Tango::Config::campo_id_proveedor . " as codigo_proveedor, ";
	$queryst.=" " . $Tango::Config::campo_desc_proveedor . " as nombre_proveedor, ";
	$queryst.=" isa_prestaciones.precio_unitario as precio_unitario ";
	$queryst.=" FROM isa_prestaciones, ";
	$queryst.="	" . $sucursal_aux->getProperty('dblink') .  $Tango::Config::tablaproveedores . " prov ";
	$queryst.=" WHERE id_puerto 					= '" . $id_puerto . "' ";
	$queryst.="   AND id_item						=  " . $id_item;
### linea agregada 22/10/2024
	$queryst.="   AND id_sucursal					=  " . $id_sucursal;
### fin- linea agregada 22/10/2024
	$queryst.="   AND isa_prestaciones.id_proveedor = " . $Tango::Config::campo_id_proveedor;
	$queryst.="   AND prov.fecha_inha 				= '1800-01-01 00:00:00.000'";
	$queryst.=" ORDER BY " . $Tango::Config::campo_desc_proveedor;

	$Std::Config::debugging_digikol->ShowOnDebug("Consulta de función: GetComboEspecialPrestadores: --> "
								. $queryst . ' <br>');
	my $queryprestadores = Std::Query->new($object->{'CONEXION'});
	$queryprestadores->querymultiple($queryst);		
	my $arregloprestadores	= $queryprestadores->getfilas();		   
	my $cantprestadores   	= $queryprestadores->getcantfilas();

	my $txt_combo="";
	my $txt_java="";
	my $precio_selected="";

	if ($id_proveedor_sel eq "")
		{$id_proveedor_sel=$arregloprestadores->[0]{'codigo_proveedor'};}

	$txt_java.="<SCRIPT LANGUAGE=\"JavaScript\">\n";
	$txt_java.="\n";
	$txt_java.="<!-- Begin\n";
	$txt_java.="var precios_prestadores = new Array(" . $cantprestadores . ");\n";
	
	$txt_combo.="<select name=\"prestador\" onChange=\"muestroprecio()\">\n";

    for (my $x_prestadores=0; $x_prestadores<$cantprestadores; $x_prestadores++)
	 {
	 	if ($arregloprestadores->[$x_prestadores]{'codigo_proveedor'} eq $id_proveedor_sel)
	 		{
	 		 $txt_combo.= "<option value=\"" . $arregloprestadores->[$x_prestadores]{'codigo_proveedor'} . "\" selected>" . $arregloprestadores->[$x_prestadores]{'nombre_proveedor'} . "</option>\n";
	 		 $precio_selected=$arregloprestadores->[$x_prestadores]{'precio_unitario'};	 		
	 		}
	 	else
		 	{$txt_combo.= "<option value=\"" . $arregloprestadores->[$x_prestadores]{'codigo_proveedor'} . "\">" . $arregloprestadores->[$x_prestadores]{'nombre_proveedor'} . "</option>\n";}

		$txt_java.="precios_prestadores[" . $x_prestadores . "] = \"" . $arregloprestadores->[$x_prestadores]{'precio_unitario'} . "\";\n";
	 }

	$txt_java.="\n";
	$txt_java.="function muestroprecio() {\n";
	$txt_java.="var precioindex = document.itemcotizacion.prestador.selectedIndex;\n";
	$txt_java.="if (precios_prestadores[precioindex] != \"\");\n";
	$txt_java.="	{\n";
	$txt_java.="	 document.itemcotizacion.precio_unitario.value = precios_prestadores[precioindex];\n";
	$txt_java.="	 document.itemcotizacion.total_bruto.value = document.itemcotizacion.precio_unitario.value * document.itemcotizacion.cant.value;\n";
	$txt_java.="	 document.itemcotizacion.total_dto_invisible.value=document.itemcotizacion.total_bruto.value * (document.itemcotizacion.descuento_invisible.value / 100);\n";
	$txt_java.="	 document.itemcotizacion.total_dto_visible.value=document.itemcotizacion.total_bruto.value * (document.itemcotizacion.descuento_visible.value / 100);\n";
	$txt_java.="	 document.itemcotizacion.total_neto.value=document.itemcotizacion.total_bruto.value - document.itemcotizacion.total_dto_visible.value - document.itemcotizacion.total_dto_invisible.value;\n";
	$txt_java.="	}\n";
	$txt_java.="}\n";
	$txt_java.="// End -->\n";
	$txt_java.="</SCRIPT>\n";

	return ($txt_combo, $txt_java, $precio_selected);
}

sub getDatosPrestadorTango {
	my $object       = shift;
	
	my $sucursal_aux = Ope::Sucursal->new( $object->{'CONEXION'} , $object->getProperty('id_sucursal'));
	

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.="     citi_opera , ";
	$queryst.=" 	citi_tipo, ";
	$queryst.=" 	cond_iva, ";
	$queryst.=" 	cond_compr, ";
	$queryst.=" 	n_cuit, ";
	$queryst.=" 	nom_provee, ";
	$queryst.=" 	orden, ";
	$queryst.=" 	clausula, ";
	$queryst.=" 	domicilio,  ";
	$queryst.=" 	c_postal,  ";
	$queryst.=" 	localidad,  ";
	$queryst.=" 	n_ing_brut, ";
	$queryst.=" 	CBU, ";
	$queryst.=" 	cod_rubro, ";
	$queryst.=" 	cod_provee, ";
	$queryst.=" 	id_cpa01 ";
	$queryst.=" FROM "  . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaproveedores . " ";
	$queryst.=" WHERE " . $Tango::Config::campo_cod_ext_proveedor  . " = " . $object->getProperty('cod_ext_proveedor') . " ";

	###$Std::Config::debugging_digikol->ShowOnDebug('Query Proveedor Tango : ' . $queryst . '<br>');

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	# Compatibilidad
	$object->setProperty( 'cod_ext_proveedor', 	$query_rec->{'cod_provee'} );
	$object->setProperty( 'descripcion', 		$query_rec->{'nom_provee'} );
	$object->setProperty( 'codigo', 			$query_rec->{'id_cpa01'} );
	
	# Compatibilidad
	$object->setProperty( 'nom_provee', 	$query_rec->{'nom_provee'} );
	$object->setProperty( 'n_cuit', 		$query_rec->{'n_cuit'} );
	$object->setProperty( 'cod_provee', 	$query_rec->{'cod_provee'} );
	$object->setProperty( 'cond_iva', 		$query_rec->{'cond_iva'} );
	$object->setProperty( 'cond_compr', 	$query_rec->{'cond_compr'} );
	$object->setProperty( 'citi_opera', 	$query_rec->{'citi_opera'} );
	$object->setProperty( 'citi_tipo', 		$query_rec->{'citi_tipo'} );
	$object->setProperty( 'orden', 	  		$query_rec->{'orden'} );
	$object->setProperty( 'clausula', 		$query_rec->{'clausula'} );
	$object->setProperty( 'domicilio',		$query_rec->{'domicilio'} );
	$object->setProperty( 'c_postal', 		$query_rec->{'c_postal'} );
	$object->setProperty( 'localidad', 		$query_rec->{'localidad'} );
	$object->setProperty( 'n_ing_brut', 	$query_rec->{'n_ing_brut'} );
	$object->setProperty( 'CBU', 			$query_rec->{'CBU'} );
	$object->setProperty( 'cod_rubro', 		$query_rec->{'cod_rubro'} );
	
	return $query_rec;
}

sub getDatosCondComprPrestador {
	my $object       = shift;
	
	my $sucursal_aux = Ope::Sucursal->new( $object->{'CONEXION'} , $object->getProperty('id_sucursal'));
	

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.="     COD_CONDIC , ";
	$queryst.=" 	DESC_CONDI, ";
	$queryst.=" 	A_VENCER ";
	$queryst.=" FROM "  . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacondcompra . " ";
	$queryst.=" WHERE COD_CONDIC = '" . $object->getProperty('cond_compr') . "' ";

	$Std::Config::debugging_digikol->ShowOnDebug('Prestador -- > getDatosCondComprPrestador : ' . $queryst . '<br>');

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	# Compatibilidad
	$object->setProperty( 'cod_condic', 		$query_rec->{'COD_CONDIC'} );
	$object->setProperty( 'desc_condi', 		$query_rec->{'DESC_CONDI'} );
	$object->setProperty( 'a_vencer', 			$query_rec->{'A_VENCER'} );
	
}

sub getPrestadorDefaultItemCabecera {
	my $object			= shift;
	my $id_sucursal		= shift;
	my $id_item			= shift;


	    return $object->getPrestadorDefaultItemPuerto('GEN',$id_sucursal, $id_item);

}

sub getPrestadorDefaultItemPuerto {
	my $object			= shift;
	my $id_puerto		= shift;
	my $id_sucursal		= shift;
	my $id_item			= shift;

	my $retorna;
	
	### ============================================================
	### === Traigo los datos del prestador default para el Item
	### ============================================================
	my $queryst="";
	$queryst.=" SELECT * ";
	$queryst.=" FROM isa_prestaciones ";
	$queryst.=" WHERE id_puerto 	= '" . $id_puerto . "' ";
	$queryst.="   AND id_item		=  " . $id_item;
	$queryst.="   AND id_sucursal	=  " . $id_sucursal;
	$queryst.="   AND prestador_default	= 'S'";

	my $query = Std::Query->new($object->{'CONEXION'});
	###$Std::Config::debugging_digikol->ShowOnDebug('Operacion.pm --> getPrestadorDefaultItemPuerto --> Query Prestadores : ' . $queryst . '<br>');
	my $query_prestador= $query->queryrecord($queryst);

	
	if (!$query_prestador->{'precio_unitario'})
		{$query_prestador->{'precio_unitario'} = 0;}

	if (!$query_prestador->{'bonificacion_isa'})
		{$query_prestador->{'bonificacion_isa'} = 0;}

		
	$retorna->{'id_proveedor'} 		= $query_prestador->{'id_proveedor'};
	$retorna->{'bonificacion_isa'} 	= $query_prestador->{'bonificacion_isa'};
	$retorna->{'precio_unitario'} 	= $query_prestador->{'precio_unitario'};
	
	return $retorna;
}

sub getPrestador {
	my $object			= shift;
	my $id_puerto		= shift;
	my $id_item			= shift;
	my $id_sucursal		= shift;
	my $id_proveedor	= shift;

	my $queryst="";
	$queryst.=" SELECT * ";
	$queryst.=" FROM isa_prestaciones ";
	$queryst.=" WHERE id_puerto 	= '" . $id_puerto . "' ";
	$queryst.="   AND id_item		=  " . $id_item;
	$queryst.="   AND id_proveedor	=  " . $id_proveedor;
	$queryst.="   AND id_sucursal	=  " . $id_sucursal;

	my $query_prestador= Std::Query->new($object->{'CONEXION'});

	return $query_prestador->queryrecord($queryst);
}

sub resetPrestaciones{ 
	my $object		= shift; 
	my $articulo	= shift; 

	my $query = Std::Query->new($object->{'CONEXION'}); 
	
	#===========================================	 
	# Borro tabla  
	#===========================================	 
	my $query_stmt   = ""; 
	$query_stmt   .= "DELETE FROM isa_prestaciones  "; 
	$query_stmt   .= "  WHERE id_proveedor 	= " . $object->getProperty('codigo'); 
	$query_stmt   .= "    AND id_sucursal 	= " . $object->getProperty('id_sucursal'); 
	$query_stmt   .= "    AND id_item 		= " . $articulo; 

	$Std::Config::debugging_digikol->ShowOnDebug('Query RESET PRESTACIONES : ' . $query_stmt . '<br>');

	$query->ejecuta($query_stmt); 

	return 1; 
} 

sub graboPrestacion {
	my $object        = shift;
	my $id_articulo	  = shift;
	my $id_puerto     = shift;
	my $precio		  = shift;
	##my $bonificacion  = shift;
	my $default		  = shift;

	if ($precio eq "")
		{$precio = "NULL";}

	# if ($bonificacion eq "")
		# {$bonificacion = "NULL";}

	my $query       = Std::Query->new( $object->{'CONEXION'} );
	#======================================================================	 
	# Si es el nuevo Default Actualizo los otros prestadores del puerto
	#======================================================================	 
	
	if ( $default eq 'S')
	{
		my $query_stmt   = ""; 
		$query_stmt   .= "UPDATE isa_prestaciones  "; 
		$query_stmt   .= "  SET prestador_default = 'N' "; 
		$query_stmt   .= "  WHERE id_puerto = '" . $id_puerto . "' "; 
		$query_stmt   .= "    AND id_item 	=  " . $id_articulo; 
		$query_stmt   .= "    AND id_sucursal	=  " . $object->getProperty('id_sucursal');

		$query->ejecuta($query_stmt); 
	}	

	#===========================================
	# Grabo la Tabla de Prestaciones
	#===========================================
	##my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_prestaciones ( ";
	$txtconsulta .= "   id_sucursal, ";
	$txtconsulta .= "   id_proveedor, ";
	$txtconsulta .= "   id_puerto, ";
	$txtconsulta .= "   id_item, ";
	$txtconsulta .= "   precio_unitario, ";
	##$txtconsulta .= "   bonificacion_isa, ";
	$txtconsulta .= "   prestador_default ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    " . $object->getProperty('id_sucursal') 	. 	" ,";
	$txtconsulta .= "    " . $object->getProperty('codigo') 		. 	" ,";
	$txtconsulta .= "   '" . $id_puerto 							. 	"',";
	$txtconsulta .= "    " . $id_articulo 							. 	" ,";
	$txtconsulta .= "    " . $precio						 		.   " ,";
	###$txtconsulta .= "    " . $bonificacion					 		.   " ,";
	$txtconsulta .= "   '" . $default								.   "' ";
	$txtconsulta .= " ) ";

	$query->ejecuta($txtconsulta);		
}

sub getBotonera() {
	my $object			= shift;
	my $id_sucursal		= shift;
	my $id_proveedor	= shift;
	my $id_articulo		= shift;
	my $desc_articulo	= shift;
	my $tipo 			= shift;

	my $txt_botonera="";

	my $tagimgedit 	= Std::HTMLObject->new();
	$tagimgedit->setproperty('tipo','img');
	$tagimgedit->setproperty('name','img_edit');
	$tagimgedit->setproperty('alt','Editar Atributos de ' . $desc_articulo . ' para este prestador');

	my $tagimgdelete	= Std::HTMLObject->new();
	$tagimgdelete->setproperty('tipo','img');
	$tagimgdelete->setproperty('name','img_delete');
	$tagimgdelete->setproperty('alt','Eliminar el Artículo ' . $desc_articulo . ' de este prestador');

	my $atributos=undef;
	$atributos->{'height'}='25';
	$atributos->{'border'}='0';

	if ($tipo eq "GRANDE")
		{
			$tagimgedit->setproperty('src',$Std::Theme::botoneditargde);
			$tagimgedit->setproperty('atributos',$atributos);

			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminargde);
			$tagimgdelete->setproperty('atributos',$atributos);
		}
	else
		{
			$tagimgedit->setproperty('src',$Std::Theme::botoneditar);
			$tagimgedit->setproperty('atributos',$atributos);

			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminar);
			$tagimgdelete->setproperty('atributos',$atributos);
		}

	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\">\n";
	$txt_botonera.="	<tr>\n";

	# Armo celda de Edición
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkeditar');
	$linktag->setproperty('href', $Ope::Config::cgiprecios . "?action=edit&id_sucursal=" . $id_sucursal . 
																"&proveedor=" . $id_proveedor . "&articulo=" . $id_articulo);
	$linktag->setproperty('content',$tagimgedit->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','editar');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content',$linktag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();


	# Armo celda de Eliminación
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkdelete');
	$linktag->setproperty('href', "javascript:elimina('el ítem " . $desc_articulo . "','" . 
														$Ope::Config::cgiprecios . "?action=delete&id_sucursal=" . 
														$id_sucursal . "&proveedor=" . $id_proveedor . "&articulo=" . $id_articulo . "');");
	$linktag->setproperty('content',$tagimgdelete->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','delete');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content',$linktag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

1;
