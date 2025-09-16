#!/usr/bin/perl 
##############################################################################
# Nombre Clase: 	Plan de Cuentas
# Ubicación:		Ope
# Descripción: 		Administra Plan de cuentas
#
# Version:				1.00
# Fecha de Release:		
# Autor:				Martha Quinteros 
# Comentarios : 		Plan de cuentas
##############################################################################
package Ope::PlanCuenta;
use strict;

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_planCuenta	= shift;


	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $id_planCuenta ) 
	{
		$object->getDatosPlanCuenta( $id_planCuenta);
	} else {
		$object->inicializoPlanCuenta( $id_planCuenta);
	}

	return $object;
}

sub getDatosPlanCuenta
{
	my $object       	= shift;
	my $id_planCuenta	= shift;
	my $id_estado		= shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $queryst="";
	
	
	$queryst.=" SELECT *";
	$queryst.=" FROM nav_planCuentas " ;
	$queryst.=" WHERE  1=1 " ;
	if ( $id_planCuenta )
	{
		$queryst.=" AND  id_planCuentas =  " . $id_planCuenta ; 
	}
	if ( $id_estado )
	{
		$queryst.=" AND status =  " . $id_estado ; 
	}
	$Std::Config::debugging_digikol->ShowOnDebug('QUERY DATOS PLAN CUENTA:'	. $queryst	. '... <br>');
	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_plancuentas',	$query_rec->{'id_planCuentas'} );
	$object->setProperty('nombre_plan',		$query_rec->{'nombre_plan'} );
	$object->setProperty('fecha_alta', 	  	$query_rec->{'fecha_alta'} );
	$object->setProperty('id_estado', 	  	$query_rec->{'id_estado'} );
	$object->setProperty('fecha_modif', 	$query_rec->{'fecha_modif'} );
	

	return 1;
}


## ------------------------------------------------------------------
## Devuelve un arreglo con todos los planes de Cuenta.
##
## ------------------------------------------------------------------
sub getPlanCuentas 
{
	my $object       	= shift;
	my $id_plancuenta	= shift;
	my $id_estado		= shift;
	
	

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $queryst="";
	
	$Std::Config::debugging_digikol->ShowOnDebug('ID_ESTADO'	. $id_estado	. '... <br>');
	
	
	$queryst.=" SELECT * ";
	$queryst.=" FROM nav_planCuentas ";
	$queryst.=" WHERE 1 = 1 ";
	
	if ( $id_plancuenta ) 
	{
	 $queryst.=" AND  id_planCuentas =  " .  $id_plancuenta .  " "  ;
	}
		
	if ( $id_estado ) 
	{
		$queryst.=" AND  status =  '" .  $id_estado .  "' "  ;
	}
	$queryst.=" ORDER BY nombre_plan " ;
	$Std::Config::debugging_digikol->ShowOnDebug('QUERY DATOS PLAN CUENTA:'	. $queryst	. '... <br>');
	
	$query->querymultiple($queryst);
	
	
	return ($query->getcantfilas(), $query->getfilas()) ;
}



sub getDetallePlanCuentas
{
	my $object 			= shift;
			
	
		
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	
	my $queryst="";
	
	$queryst.=" SELECT pc.id_planCuentas, pc.nombre_plan,pcd.id_depto, pcd.nombre_depto, pci.id_item,
				pci.nombre_item, pci.id_sucursal , suc.nombre_sucursal, ii.descripcion as nombre_item_navi, pci.order_list ";
	$queryst.=" FROM nav_PlanCuentas pc,  nav_planCuentasDeptos pcd, nav_PlanCuentasItems pci , isa_items ii, isa_sucursales suc ";
	$queryst.=" WHERE 1=1  ";
	$queryst.=" AND pc.id_planCuentas = pcd.id_planCuentas " ;
	$queryst.=" AND pc.id_planCuentas = " . $object->getProperty('id_plancuentas') ;
	$queryst.=" AND pc.id_planCuentas = pci.id_planCuentas ";
	$queryst.=" AND pcd.id_depto = pci.id_depto ";
	$queryst.=" AND pci.id_item = ii.id_item ";
	$queryst.=" AND pci.id_sucursal = ii.id_sucursal ";
	$queryst.=" AND pci.id_sucursal = suc.id_sucursal ";
	$queryst.=" ORDER BY nombre_depto, order_list, nombre_item ";
	
	
	$Std::Config::debugging_digikol->ShowOnDebug('QUERY DATOS PLAN CUENTA:'	. $queryst	. '... <br>');
	$query->querymultiple($queryst);
	
	return ($query->getcantfilas(), $query->getfilas()) ;

}

sub getDatosItemPlanCuentas
{
	my $object 			= shift;
	my $item			= shift;
	my $id_sucursal		= shift;
			
	
		
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	
	my $queryst="";
	
	$queryst.=" SELECT pci.* ";
	$queryst.=" FROM  nav_PlanCuentasItems pci ";
	$queryst.=" WHERE 1=1  ";
	$queryst.=" AND pci.id_item 			= " . $item  ;
	$queryst.=" AND pci.id_sucursal 			= " . $id_sucursal ;
	$queryst.=" AND pci.id_planCuentas 		= " . $object->getProperty('id_plancuentas') ;
	$queryst.=" ORDER BY order_list, nombre_item ";
	
	
	$Std::Config::debugging_digikol->ShowOnDebug('QUERY getDatosItemPlanCuentas:'	. $queryst	. '... <br>');
	my $query_rec = $query->queryrecord($queryst);;
	
	return $query_rec ;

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


sub inicializoPlanCuenta{
	my $object 		= shift;
	my $id_sucursal	= shift;

	$object->setProperty('id_plancuentas',	'');
	$object->setProperty('fecha_alta',	'');
	$object->setProperty('id_estado',	'');
	
	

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

sub graboPlanCuenta {

	my $object   = shift;
	
	
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );

	#### Inserto el buque en la base de datos
	my $txtconsulta = "";
	$txtconsulta .= " INSERT INTO nav_clientes_plan_cuentas ( id_sucursal, id_cliente, fecha_alta, id_estado )"; 
    $txtconsulta .= " VALUES ( '";
  	$txtconsulta .= " " . $object->getProperty('id_sucursal')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('id_cliente')  . "' ";
	$txtconsulta .= ", getdate() ";
	$txtconsulta .= ", 1 ) ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Insert plan de cuentas : ' . $txtconsulta . '  <br>'); 
	
	my $txt_errores = $query->ejecuta($txtconsulta);

	return $txt_errores;
}



sub getPlanCuentasCliente {

	my $object 		= shift;
	my $id_cliente	= shift;
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $queryst="";
	
	
	$queryst.=" SELECT id_planCuentas ";
	$queryst.=" FROM nav_PlanCuentasClientes " ;
	$queryst.=" WHERE  1=1 " ;
	if ( $id_cliente )
	{
		$queryst.=" AND  id_cliente =  " . $id_cliente ; 
	}
	
	$Std::Config::debugging_digikol->ShowOnDebug('getPlanCuentasCliente --> ID_PLANCUENTA para el cliente ingresado :'	. $queryst	. '... <br>');
	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	return	$query_rec->{'id_planCuentas'};


}
	



sub getBotonera() {
	my $object 	= shift;
	my $tipo 	= shift;

	my $txt_botonera="";

	### Seteo imagen para el boton Editar cotización
	my $tagimgedit 	= Std::HTMLObject->new();
	$tagimgedit->setproperty('tipo','img');
	$tagimgedit->setproperty('name','img_edit');
	$tagimgedit->setproperty('alt','Editar Plan de Cuentas');

	### Seteo imagen para el boton Editar Inhabilitado
	my $tagimgeditinhab 	= Std::HTMLObject->new();
	$tagimgeditinhab->setproperty('tipo','img');
	$tagimgeditinhab->setproperty('name','img_edit');
	$tagimgeditinhab->setproperty('alt','No se puede editar el plan de cuentas');

	### Seteo imagen para el boton Ver o Consultar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_view');
	if ($tipo eq "INICIAL")
		{$tagimgview->setproperty('alt','Consulta de Plan de Cuentas');}
	else
		{$tagimgview->setproperty('alt','Ver Plan de cuentas');}

	
	### Seteo imagen para el boton Eliminar Inhabilitado
	my $tagimgdeleteinhab	= Std::HTMLObject->new();
	$tagimgdeleteinhab->setproperty('tipo','img');
	$tagimgdeleteinhab->setproperty('name','img_delete');
	$tagimgdeleteinhab->setproperty('alt','No se puede eliminar el plan de cuentas');

	
	my $atributos=undef;
	if ($tipo eq "INICIAL")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgedit->setproperty('src',$Std::Theme::botoneditargde);
			$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditargdeinhab);
			$tagimgview->setproperty('src',$Std::Theme::botonconsultargde);
			$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminargdeinhab);
			
			# $Std::Config::debugging_digikol->ShowOnDebug("voy por la botonera inicial <br>");
		# $txtbotonera.="<table width=\"0\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
		# $txtbotonera.=" <tr> \n";

	 	 
		# $txtbotonera.="  <td><a href=\"" .  $Ope::Config::cgiplandecuentas . "?action=alta\"\"><img src=\"" . $Seg::Config::botonagregargde . "\" width=\"100\" border=\"0\" alt=\"Agregar\"></a></td>\n";
		# $txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneditargdeinhab . "\" width=\"100\" border=\"0\" alt=\"Editar\"></td>\n";
		# $txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></td>\n";
		# $txtbotonera.="  <td><a href=\"" .   $Ope::Config::cgiplandecuentas . "?action=consulta\"><img src=\"" . $Seg::Config::botonconsultargde . "\" width=\"100\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		# $txtbotonera.="  <td><a href=\"javascript:window.print();\"><img src=\"" . $Seg::Config::botonimprimirgde . "\" width=\"100\" border=\"0\"></a></td>\n";
		# $txtbotonera.=" </tr>\n";
		# $txtbotonera.="</table>\n";
			
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgedit->setproperty('src',$Std::Theme::botoneditar);
			$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditarinhab);
			$tagimgview->setproperty('src',$Std::Theme::botonconsultar);
			$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminarinhab);
					
		}

	$tagimgedit->setproperty('atributos',$atributos);
	$tagimgeditinhab->setproperty('atributos',$atributos);
	$tagimgview->setproperty('atributos',$atributos);
	$tagimgdeleteinhab->setproperty('atributos',$atributos);
	
	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	# Armo celda de Visualizacion
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	if ($tipo eq "GRANDE")
		{$linktag->setproperty('href', $Ope::Config::cgiplandecuentas);}
	else
		{$linktag->setproperty('href', $Ope::Config::cgiplandecuentas . "?action=view&id_plan=" . $object->getProperty('id_plancuentas'));}
	$linktag->setproperty('content',$tagimgview->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','ver');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content',$linktag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}



sub getNombreDeptoPlanCuentas {
	my $object  	= shift;
	my $id_depto 	= shift;
	

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	$query_stmt = "  SELECT nombre_depto
					 FROM nav_PlanCuentasDeptos ";
	$query_stmt .= " WHERE id_depto 			= ".$id_depto.
					" AND id_planCuentas 	= ".$object->getProperty('id_plancuentas') ;
					
	$Std::Config::debugging_digikol->ShowOnDebug('getNombreDeptoPlanCuentas : ' . $query_stmt . '  <br>'); 				
	my $query_rec = $query->queryrecord($query_stmt);

	#=======================================
	# Asigno Datos
	#=======================================
	my $nombre_depto = $query_rec->{'nombre_depto'};


	return $nombre_depto;
}

sub getNombreItemPlanCuentas {
	my $object  	= shift;
	my $id_item 	= shift;
	my $id_sucursal	= shift;
	

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	$query_stmt = "  SELECT nombre_item
					 FROM nav_PlanCuentasItems ";
	$query_stmt .= " WHERE id_item 			= ".$id_item.
					" AND id_planCuentas 	= ".$object->getProperty('id_plancuentas') . 
					" AND id_sucursal 		= ".$id_sucursal." ";
	$Std::Config::debugging_digikol->ShowOnDebug('getNombreItemPlanCuentas : ' . $query_stmt . '  <br>'); 	
	my $query_rec = $query->queryrecord($query_stmt);

	#=======================================
	# Asigno Datos
	#=======================================
	my $nombre_item = $query_rec->{'nombre_item'};


	return $nombre_item;
}


sub getDeptoItemPlanCuentas {
	my $object  	= shift;
	my $id_item 	= shift;
	my $id_sucursal	= shift;
	

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	$query_stmt = "  SELECT pcd.nombre_depto
					 FROM nav_PlanCuentasItems pci , nav_planCuentasDeptos pcd ";
	$query_stmt .= " WHERE id_item 			= ".$id_item.
					" AND pci.id_planCuentas= ".$object->getProperty('id_plancuentas') . 
					" AND id_sucursal 		= ".$id_sucursal  .
					" AND pci.id_depto 		= pcd.id_depto	" . 
					" AND pci.id_PlanCuentas= pcd.id_PlanCuentas ";
				

	my $query_rec = $query->queryrecord($query_stmt);

	#=======================================
	# Asigno Datos
	#=======================================
	my $nombre_depto = $query_rec->{'nombre_depto'};


	return $nombre_depto;


}


sub deleteNombreItemPlanCuentas {
	
	my $object 		= shift;
	my $query_tran	= shift;
	
	my $txtconsulta   = ""; 
	$txtconsulta   .= "DELETE FROM nav_PlanCuentasItems  "; 
	$txtconsulta   .= "  WHERE id_item 			= " .$object->getProperty('id_item').
						"  AND id_sucursal 		= '".$object->getProperty('id_sucursal').
						"' AND id_planCuentas 	= '".$object->getProperty('id_plancuentas')."'   ";
		
	$Std::Config::debugging_digikol->ShowOnDebug(' deleteNombreItemPlanCuentas -> ' .	$txtconsulta . ' <br>');

	my $txt_errores = $query_tran->ejecutatran($txtconsulta);

	return $txt_errores;
}

sub graboItemNombrePlanCuentas {
	my $object 				= shift;
	my $query_tran			= shift;
	
	my $query = Std::Query->new( $object->{'CONEXION'} );

	#===========================================
	# Grabo nombre Item en plan de cuentas
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO nav_PlanCuentasItems ( ";
	$txtconsulta .= "   id_planCuentas, ";
	$txtconsulta .= "   id_depto, ";
	$txtconsulta .= "   id_sucursal, ";
	$txtconsulta .= "   id_item, ";
	$txtconsulta .= "   nombre_item, ";
	$txtconsulta .= "   fecha_alta ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "   " . $object->getProperty('id_plancuentas')		. " ,";
	$txtconsulta .= "   " . $object->getProperty('id_depto')		. " ,";
	$txtconsulta .= "   " . $object->getProperty('id_sucursal')		. " ,";
	$txtconsulta .= "   " . $object->getProperty('id_item')		. " ,";
	$txtconsulta .= "   '" . $object->getProperty('nombre_item')		. "' ,";
	$txtconsulta .= "   getdate()";
	$txtconsulta .= " ) ";
	$Std::Config::debugging_digikol->ShowOnDebug(' graboNombreItems en Plan de cuentas  -> ' .	$txtconsulta . ' <br>');
	my $txt_errores = $query_tran->ejecutatran($txtconsulta);

	return $txt_errores;

}


1;
