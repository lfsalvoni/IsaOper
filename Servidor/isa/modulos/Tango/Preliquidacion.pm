#!/usr/bin/perl
##############################################################################
# Nombre Clase: 	Preliquidacion
# Ubicaci�n:		Tango
# Descripci�n: 		Administra la preliquidaci�n de los comprobantes emitidos por los proveedores
#
# Version:				1.00
# Fecha de Release:		09/12/2007
# Autor:				Martha Quinteros
##############################################################################
package Tango::Preliquidacion;
use strict;

use Ope::Prestador;
use Tango::OC;
use Ope::Articulo;
use PDF::API2;
use Ope::Buque;

use constant mm => 25.4 / 72;
use constant pt => 1;


sub new {
	my $class        	    = shift;
	my $conexion     	    = shift;
	my $id_preliquidacion 	  = shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

    
	if ( $id_preliquidacion	ne "" ) {
	    $object->getDatosPreliquidacion($id_preliquidacion);
		
	}
	else {
		$object->inicializoPreliquidacion();
	}

	return $object;
}

#--------------------------------------------------------------------------------------------------------------------
# Function: getDatosPreliquidacion
# Par�metros: 
#		Object: 	Objeto tipo preliquidacion
#		id_preliquidacion
#		
# Descripci�n: Carga el objeto de preliquidaci�n cabecera 
# Comentario realizado por MMQ.
#--------------------------------------------------------------------------------------------------------------------
sub getDatosPreliquidacion{
    
	### Obtengo los datos cabecera de la preliquidacion
	
    my $object    	        = shift;
    my $id_preliquidacion   = shift;
 
    my $fechaaux = Std::Fecha->new();
    my $query      = Std::Query->new( $object->{'CONEXION'} );
    my $queryst = "";
        
	$queryst.="SELECT ";
	$queryst.=" id_preliquidacion, ";
	$queryst.= $fechaaux->getSqlServerSelect('fecha_preliquidacion', 'fecha_preliquidacion') . ", ";
	$queryst.=" isa_preliquidaciones_cab.id_operacion ,";
	$queryst.=" isa_preliquidaciones_cab.id_cliente ,";
	$queryst.=" isa_preliquidaciones_cab.id_sucursal ,";
	$queryst.=" isa_preliquidaciones_cab.cotizacion ,";
	$queryst.=" isa_preliquidaciones_cab.parada_preliq ,";
	$queryst.=" isa_operaciones_cab.nro_ext_operacion, ";
	$queryst.=" isa_preliquidaciones_cab.comment_cliente, ";
	$queryst.=" isa_preliquidaciones_cab.id_planCuentas, ";
	$queryst.=" isa_preliquidaciones_cab.id_depto_cli, ";	
	$queryst.=" d.nombre_depto ";	
	$queryst.=" FROM ";
	$queryst.="  isa_preliquidaciones_cab 
						LEFT JOIN nav_plancuentasDeptos d ON ( d.id_plancuentas = isa_preliquidaciones_cab.id_planCuentas 
															AND d.id_depto = isa_preliquidaciones_cab.id_depto_cli) , ";
	$queryst.="  isa_operaciones_cab ";
	$queryst.=" WHERE isa_preliquidaciones_cab.id_preliquidacion = " . $id_preliquidacion;
	$queryst.=" AND isa_preliquidaciones_cab.id_operacion = isa_operaciones_cab.id_operacion ";
	$queryst.="  ORDER BY id_preliquidacion ";

	$Std::Config::debugging_digikol->ShowOnDebug('OBTENGO DATOS DE LA PRELIQUIDACION : ' . $queryst . '<br>');
    my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty( 'id_preliquidacion',   		$query_rec->{'id_preliquidacion'} );
	$object->setProperty( 'fecha_preliquidacion', 		$query_rec->{'fecha_preliquidacion'} );
	$object->setProperty( 'id_operacion', 		  	    $query_rec->{'id_operacion'} );
	$object->setProperty( 'id_cliente', 		  	    $query_rec->{'id_cliente'} );
	$object->setProperty( 'id_sucursal', 		  	    $query_rec->{'id_sucursal'} );
	$object->setProperty( 'cotizacion', 		  	    $query_rec->{'cotizacion'} );
	$object->setProperty( 'nro_ext_operacion',	  	    $query_rec->{'nro_ext_operacion'} );
	$object->setProperty( 'parada_preliq',		  	    $query_rec->{'parada_preliq'} );
	$object->setProperty( 'comment_cliente',		    $query_rec->{'comment_cliente'} );	
	$object->setProperty( 'id_plancuentas',		    	$query_rec->{'id_planCuentas'} );	
	$object->setProperty( 'id_depto_cli',		    	$query_rec->{'id_depto_cli'} );		
	$object->setProperty( 'nombre_depto',		    	$query_rec->{'nombre_depto'} );																								 
	return 1;
        
}    

sub getDatosComprobantesPreliquidacion() {
	my $object    	        = shift;
	

	my $fechaaux = Std::Fecha->new();
	my $listado_html	="";
	my $queryst="";

	$queryst.="SELECT ";
	$queryst.=" ipd.id_preliquidacion, ";
	$queryst.=" ipd.parada, ";
	$queryst.=" ipd.linea, ";
	$queryst.=" ipd.tipo_comp, ";
	$queryst.=" ipd.nro_comp, ";
	$queryst.=" ipd.cod_provee, ";
	$queryst.=" ipd.tipo_item, ";
	$queryst.=" ipd.id_item, ";
	##$queryst.=" ii.descripcion as desc_item , ";
	$queryst.=" ipd.importe_liq, ";
	$queryst.=" ipd.bonif_liq, ";
	$queryst.=" ipd.importe_aplicado, ";
	$queryst.=" ipd.id_sucursal_item ";
	$queryst.=" FROM isa_preliquidaciones_det ipd " ; 
	##$queryst.=" isa_preliquidaciones_cab ipc, "; 
	##$queryst.=" isa_items ii " ;
	$queryst.=" WHERE ipd.id_preliquidacion   = " . $object->getProperty('id_preliquidacion');
	##$queryst.=" AND   ipd.id_item             = ii.id_item " ;
	#$queryst.=" AND   ipd.id_preliquidacion   = ipc.id_preliquidacion " ;
	##$queryst.=" AND   ipd.id_sucursal_item    = ii.id_sucursal " ;
	$queryst.=" UNION ";
	$queryst.=" select  ";
	$queryst.=" 	 ipa.id_preliquidacion,  ";
	$queryst.=" 	 '' as parada,  ";
	$queryst.=" 	 '' as linea,  ";
	$queryst.=" 	 '' as tipo_comp, "; 
	$queryst.=" 	 '' as nro_comp,  ";
	$queryst.=" 	 '' as cod_provee,  ";
	$queryst.=" 	 'Ajustado' as tipo_item,  ";
	$queryst.=" 	 ipa.id_item,  ";
	$queryst.=" 	 ipa.importe as importe_liq,  ";
	$queryst.=" 	 '0' as bonif_liq,  ";
	$queryst.=" 	 '0'  as importe_aplicado,  ";
	$queryst.=" 	 ipa.id_sucursal as isa_sucursal_item ";
	$queryst.=" FROM isa_preliquidaciones_aju ipa	 ";
	$queryst.=" WHERE ipa.id_preliquidacion   = " . $object->getProperty('id_preliquidacion');
	$queryst.=" ORDER BY 1,7,3 ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('PRELIQUIDACION.PM : getDatosComprobantesPreliquidacion -> ' . $queryst . "<br> ");
	my $queryitemsliquidacion		= Std::Query->new($object->{'CONEXION'});
	$queryitemsliquidacion->querymultiple($queryst);
	my $arregloitemsliquidacion	= $queryitemsliquidacion->getfilas();
	my $cantitemsliquidacion   	= $queryitemsliquidacion->getcantfilas();

   return $arregloitemsliquidacion, $cantitemsliquidacion;
}

#--------------------------------------------------------------------------------------------------------------------
# Function: getTablaComprobantesPreliquidacion
# Par�metros: 
#		Object: 	Objeto Preliquidacion
#
# Descripci�n: Devuelve el c�digo HTML con un tabla con los siguientes datos. - Item, parada, codComprobante, proveedor, importe preliquidado, bonificacion.
# Creada por MMQ.
#--------------------------------------------------------------------------------------------------------------------
sub getTablaComprobantesPreliquidacion() {
	my $object    	        = shift;
	my $tipo_acciones		= shift;
	

	my $fechaaux = Std::Fecha->new();
	my $listado_html	="";
	my $queryst="";
	if ( ($object->getProperty('id_sucursal') eq 7 or $object->getProperty('id_sucursal') eq 8) and $object->getProperty('id_plancuentas'))
	{
		### Preliquidaciones NAVIJET
		
		$queryst.="SELECT ";
		$queryst.=" ipd.id_preliquidacion, ";
		$queryst.=" ipd.parada, ";
		$queryst.=" ipd.linea, ";
		$queryst.=" ipd.tipo_comp, ";
		$queryst.=" ipd.nro_comp, ";
		$queryst.=" ipd.cod_provee, ";
		$queryst.=" ipd.tipo_item, ";
		$queryst.=" ipd.id_item, ";
		$queryst.=" pci.nombre_item as desc_item , ";
		$queryst.=" pci.order_list as orden_impresion , ";
		$queryst.=" pci.id_depto as id_depto , ";
		$queryst.=" ipd.importe_liq, ";
		##$queryst.=" ipd.bonif_liq, ";
		$queryst.=" ipd.id_sucursal_item, ";
		$queryst.=" isuc.nombre_sucursal ";
		$queryst.=" FROM isa_preliquidaciones_det ipd, isa_items ii, nav_planCuentasItems pci , ";
		$queryst.=" isa_preliquidaciones_cab ipc, ";
		$queryst.=" isa_sucursales isuc " ;
		$queryst.=" WHERE ipd.id_preliquidacion   = " . $object->getProperty('id_preliquidacion');
		$queryst.=" AND   ipd.id_item   = ii.id_item " ;
		$queryst.=" AND   ipd.id_preliquidacion   = ipc.id_preliquidacion " ;
		$queryst.=" AND   ipd.id_sucursal_item   = ii.id_sucursal " ;
		$queryst.=" AND   ipd.id_sucursal_item   = isuc.id_sucursal " ;
		$queryst.=" AND   ii.id_item   			= pci.id_item " ;
		$queryst.=" AND   ii.id_sucursal    	= pci.id_sucursal " ;
		$queryst.=" AND   ipc.id_planCuentas 	 = pci.id_planCuentas " ;
		$queryst.=" UNION ";
		$queryst.=" select  ";
		$queryst.=" 	 ipa.id_preliquidacion,  ";
		$queryst.=" 	 '' as parada,  ";
		$queryst.=" 	 '' as linea,  ";
		$queryst.=" 	 '' as tipo_comp, "; 
		$queryst.=" 	 '' as nro_comp,  ";
		$queryst.=" 	 '' as cod_provee,  ";
		$queryst.=" 	 'Ajustado' as tipo_item,  ";
		$queryst.=" 	ipa.id_item, ";
		$queryst.=" 	pci.nombre_item as desc_item , ";
		$queryst.=" 	pci.order_list as orden_impresion , ";
		$queryst.=" 	pci.id_depto as id_depto , ";
		$queryst.=" 	 ipa.importe as importe_liq,  ";
		##$queryst.=" 	 '0' as bonif_liq,  ";
		$queryst.=" 	  ipa.id_sucursal as id_sucursal_item, ";
		$queryst.=" 	  isuc.nombre_sucursal ";
		$queryst.=" FROM isa_preliquidaciones_aju ipa, isa_preliquidaciones_cab ipc, isa_items ii, 
						isa_sucursales isuc, nav_planCuentasItems pci	 ";
		$queryst.=" WHERE ipa.id_preliquidacion   = " . $object->getProperty('id_preliquidacion');
		$queryst.=" AND   ipa.id_preliquidacion	= ipc.id_preliquidacion ";
		$queryst.=" AND   ipa.id_item  		= ii.id_item ";
		$queryst.=" AND   ipa.id_sucursal   = ii.id_sucursal ";
		$queryst.=" AND   ipa.id_sucursal   = isuc.id_sucursal " ;
		$queryst.=" AND   ii.id_item   			= pci.id_item " ;
		$queryst.=" AND   ii.id_sucursal    	= pci.id_sucursal " ;
		$queryst.=" AND   ipc.id_planCuentas 	 = pci.id_planCuentas " ;
		$queryst.=" ORDER BY 14, 1,2,11,10 ";
		
	}else 
	{	
	
		$queryst.="SELECT ";
		$queryst.=" ipd.id_preliquidacion, ";
		$queryst.=" ipd.parada, ";
		$queryst.=" ipd.linea, ";
		$queryst.=" ipd.tipo_comp, ";
		$queryst.=" ipd.nro_comp, ";
		$queryst.=" ipd.cod_provee, ";
		$queryst.=" ipd.tipo_item, ";
		$queryst.=" ipd.id_item, ";
		$queryst.=" ii.descripcion as desc_item , ";
		$queryst.=" ii.orden_impresion as orden_impresion , ";
		$queryst.=" ipd.importe_liq, ";
		##$queryst.=" ipd.bonif_liq, ";
		$queryst.=" ipd.id_sucursal_item, ";
		$queryst.=" isuc.nombre_sucursal ";
		$queryst.=" FROM isa_preliquidaciones_det ipd, isa_items ii, ";
		#$queryst.=" isa_preliquidaciones_cab ipc, "
		$queryst.=" isa_sucursales isuc " ;
		$queryst.=" WHERE ipd.id_preliquidacion   = " . $object->getProperty('id_preliquidacion');
		$queryst.=" AND   ipd.id_item   = ii.id_item " ;
		#$queryst.=" AND   ipd.id_preliquidacion   = ipc.id_preliquidacion " ;
		$queryst.=" AND   ipd.id_sucursal_item   = ii.id_sucursal " ;
		$queryst.=" AND   ipd.id_sucursal_item   = isuc.id_sucursal " ;
		$queryst.=" UNION ";
		$queryst.=" select  ";
		$queryst.=" 	 ipa.id_preliquidacion,  ";
		$queryst.=" 	 '' as parada,  ";
		$queryst.=" 	 '' as linea,  ";
		$queryst.=" 	 '' as tipo_comp, "; 
		$queryst.=" 	 '' as nro_comp,  ";
		$queryst.=" 	 '' as cod_provee,  ";
		$queryst.=" 	 'Ajustado' as tipo_item,  ";
		$queryst.=" 	 ipa.id_item,  ";
		$queryst.=" 	 ii.descripcion as desc_item ,  ";
		$queryst.=" 	 ii.orden_impresion as orden_impresion ,  ";
		$queryst.=" 	 ipa.importe as importe_liq,  ";
		##$queryst.=" 	 '0' as bonif_liq,  ";
		$queryst.=" 	  ipa.id_sucursal as id_sucursal_item, ";
		$queryst.=" 	  isuc.nombre_sucursal ";
		$queryst.=" FROM isa_preliquidaciones_aju ipa, isa_items ii, isa_sucursales isuc	 ";
		$queryst.=" WHERE ipa.id_preliquidacion   = " . $object->getProperty('id_preliquidacion');
		$queryst.=" AND   ipa.id_item  		= ii.id_item ";
		$queryst.=" AND   ipa.id_sucursal   = ii.id_sucursal ";
		$queryst.=" AND   ipa.id_sucursal   = isuc.id_sucursal " ;
		$queryst.=" ORDER BY 13, 1,2,10 " ;
	}	
	$Std::Config::debugging_digikol->ShowOnDebug('<br>ComprobantesPreliquidacion: ' . $queryst .  "<br>");
	my $queryitemsliquidacion		= Std::Query->new($object->{'CONEXION'});
	$queryitemsliquidacion->querymultiple($queryst);
	my $arregloitemsliquidacion	= $queryitemsliquidacion->getfilas();
	my $cantitemsliquidacion   	= $queryitemsliquidacion->getcantfilas();

	
    my $tot_importe	        = 0;
    my $tot_bonificacion	= 0;
    my $listado_html	    ="";

    $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width =  \"95%\">\n";
    
    #==== Header de la Columna Sucursal
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_suc');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Sucursal');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Item
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_item');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Item');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

    #==== Header de la Columna Parada
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_parada');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Parada');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

    #==== Header de la Columna Comprobante
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_tcomp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Comprobante');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	

	#==== Header de la Columna Cod Proveedor
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cod_provee');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Cod. Provee');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Importe Preliquidado
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_importe');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','PreLiquidado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Bonificacion
	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','tit_bonif');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	# $tag->setproperty('content','Bonificacion');
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $listado_html.=$tag->gethtml();
	
	if ( $tipo_acciones)
	{
		#==== Header de la Columna Acciones
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_acciones');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Acciones');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}

    for (my $x_itemsliq=0; $x_itemsliq<$cantitemsliquidacion; $x_itemsliq++)
	 { 	
		
        $listado_html .= "<tr>\n";
        
        #==== Acumulo Totalizadores
		$tot_importe        += $arregloitemsliquidacion->[$x_itemsliq]{'importe_liq'};
		##$tot_bonificacion   += $arregloitemsliquidacion->[$x_itemsliq]{'bonif_liq'};
				
		#==== Detalle de la Columna sucursal
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','isuc' . $x_itemsliq);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arregloitemsliquidacion->[$x_itemsliq]{'nombre_sucursal'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Item
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','item' . $x_itemsliq);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arregloitemsliquidacion->[$x_itemsliq]{'desc_item'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	    my $operacion_aux	= Ope::Operacion->new($object->{'CONEXION'}, $object->getProperty('id_operacion'));					
		my $parada_item = $operacion_aux->GetDatosParada('', $arregloitemsliquidacion->[$x_itemsliq]{'parada'});	
		
       	#==== Detalle de la Columna Parada
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','parada_' . $x_itemsliq);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$parada_item->{'desc_puerto'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

        #==== Detalle de la Columna Comprobante
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tcomp' . $x_itemsliq);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arregloitemsliquidacion->[$x_itemsliq]{'tipo_comp'} . '.' . $arregloitemsliquidacion->[$x_itemsliq]{'nro_comp'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

  		#==== Detalle de la Columna Proveedor
		my $proveedor_aux	= Ope::Prestador->new($object->{'CONEXION'});					
		$proveedor_aux->getDatosFromCod($arregloitemsliquidacion->[$x_itemsliq]{'id_sucursal_item'}, 
											$arregloitemsliquidacion->[$x_itemsliq]{'cod_provee'});
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','cod_provee_' . $x_itemsliq);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$proveedor_aux->getProperty('descripcion'));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Liquidado
		my $content="";
		my $numero = Std::Numero->new($arregloitemsliquidacion->[$x_itemsliq]{'importe_liq'});
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe' . $x_itemsliq);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Bonificacion
		# my $content="";
		# my $numero = Std::Numero->new($arregloitemsliquidacion->[$x_itemsliq]{'bonif_liq'});
		# $content=$numero->FormatoNumero('MONEDA');

		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','bonif' . $x_itemsliq);
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		# $tag->setproperty('content',$content);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		if ( $tipo_acciones eq 'check')
		{
			#==== Detalle de la Columna Acciones
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','checkbox');
			$tag->setproperty('name','borraritem');
			##$tag->setproperty('name','preliquidar_' . $x_comprobantes);
			$tag->setproperty('value',$x_itemsliq);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);

			my $atributos=undef;
			$atributos->{'maxlength'}='10';
			
			$tag->setproperty('atributos',$atributos);
			$listado_html .= "<td>\n" ; 
			$listado_html.=$tag->gethtml();
			
			# Hidden
			my $campoaux1 = Std::HTMLObject->new();	
			$campoaux1->setproperty('tipo','hidden');
			$campoaux1->setproperty('name','h_tipo_item_' . $x_itemsliq);
			$campoaux1->setproperty('value',$arregloitemsliquidacion->[$x_itemsliq]{'tipo_item'});
			my $atributos=undef;
			$campoaux1->setproperty('atributos',$atributos);
			$listado_html.=$campoaux1->gethtml();
			
			# Hidden
			my $campoaux1 = Std::HTMLObject->new();	
			$campoaux1->setproperty('tipo','hidden');
			$campoaux1->setproperty('name','h_id_sucursal_item_' . $x_itemsliq);
			$campoaux1->setproperty('value',$arregloitemsliquidacion->[$x_itemsliq]{'id_sucursal_item'});
			my $atributos=undef;
			$campoaux1->setproperty('atributos',$atributos);
			$listado_html.=$campoaux1->gethtml();
			
			
			my $campoaux2 = Std::HTMLObject->new();	
			$campoaux2->setproperty('tipo','hidden');
			$campoaux2->setproperty('name','h_parada_' . $x_itemsliq);
			$campoaux2->setproperty('value',$arregloitemsliquidacion->[$x_itemsliq]{'parada'});
			my $atributos=undef;
			$campoaux2->setproperty('atributos',$atributos);
			$listado_html.=$campoaux2->gethtml();
			
			my $campoaux3 = Std::HTMLObject->new();	
			$campoaux3->setproperty('tipo','hidden');
			$campoaux3->setproperty('name','h_linea_' . $x_itemsliq);
			$campoaux3->setproperty('value',$arregloitemsliquidacion->[$x_itemsliq]{'linea'});
			my $atributos=undef;
			$campoaux3->setproperty('atributos',$atributos);
			$listado_html.=$campoaux3->gethtml();
			
			my $campoaux4 = Std::HTMLObject->new();	
			$campoaux4->setproperty('tipo','hidden');
			$campoaux4->setproperty('name','h_id_item_' . $x_itemsliq);
			$campoaux4->setproperty('value',$arregloitemsliquidacion->[$x_itemsliq]{'id_item'});
			my $atributos=undef;
			$campoaux4->setproperty('atributos',$atributos);
			$listado_html.=$campoaux4->gethtml();
			
			my $campoaux5 = Std::HTMLObject->new();	
			$campoaux5->setproperty('tipo','hidden');
			$campoaux5->setproperty('name','h_tipo_comp_' . $x_itemsliq);
			$campoaux5->setproperty('value',$arregloitemsliquidacion->[$x_itemsliq]{'tipo_comp'});
			my $atributos=undef;
			$campoaux5->setproperty('atributos',$atributos);
			$listado_html.=$campoaux5->gethtml();
			
			my $campoaux6 = Std::HTMLObject->new();	
			$campoaux6->setproperty('tipo','hidden');
			$campoaux6->setproperty('name','h_nro_comp_' . $x_itemsliq);
			$campoaux6->setproperty('value',$arregloitemsliquidacion->[$x_itemsliq]{'nro_comp'});
			my $atributos=undef;
			$campoaux6->setproperty('atributos',$atributos);
			$listado_html.=$campoaux6->gethtml();
			
			$listado_html .= "</td>\n" ; 		
			
		} elsif ( $tipo_acciones eq 'simple')
		{
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','acciones_' . $x_itemsliq);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content', $object->getBotoneraPreliqItem($arregloitemsliquidacion->[$x_itemsliq]{'tipo_item'},
		                                $arregloitemsliquidacion->[$x_itemsliq]{'parada'},$arregloitemsliquidacion->[$x_itemsliq]{'linea'},
		                                $arregloitemsliquidacion->[$x_itemsliq]{'id_item'},
										$arregloitemsliquidacion->[$x_itemsliq]{'id_sucursal_item'},
										$arregloitemsliquidacion->[$x_itemsliq]{'tipo_comp'},
		                                $arregloitemsliquidacion->[$x_itemsliq]{'nro_comp'}
		                              ) );
		
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		}
			
			$listado_html .= "</tr>\n";
	 }

   #==== Verifico si no hay items en la liquidacion
   if ($cantitemsliquidacion == 0)
   	{
		#==== Liquidacion sin comprobantes
	   $listado_html .= "<tr>\n";

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','no_hay_comprobantes');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Esta Liquidacion a�n no tiene comprobantes.');
		my $atributos=undef;
		$atributos->{'colspan'}='5';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
   	}
   else
	 { 	
        $listado_html .= "<tr>\n";

		#==== Pie de la Columna Sucursal
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_suc');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
        #==== Pie de la Columna Item
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_item');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

        #==== Pie de la Columna Parada
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_parada');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Tipo
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_tipo');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

#	
		#==== Pie de la Columna Provee
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_cod_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($tot_importe);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_importe');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

        #==== Detalle de la Columna Bonificacion
		# my $content="";
		# my $numero = Std::Numero->new($tot_bonificacion);
		# $content=$numero->FormatoNumero('MONEDA');

		# my $tag = Std::HTMLObject->new();
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','fin_bonificacion');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		# $tag->setproperty('content',$content);
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		if ( $tipo_acciones)
		{
			#==== Detalle de la Columna Acciones
			
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_acciones_item');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		}
		
	   $listado_html .= "</tr>\n";
	 }
   
   $listado_html .= "</table>\n";

   return $listado_html;
}
sub getBotoneraComprobantesIsa() {
	my $object 	= shift;
	my $tcomp	= shift;
	my $ncomp	= shift;
	my $tipo 	= shift;

	my $txt_botonera="";

	my $tagimgdesaplicar	= Std::HTMLObject->new();
	$tagimgdesaplicar->setproperty('tipo','img');
	$tagimgdesaplicar->setproperty('name','img_desaplicar');
	$tagimgdesaplicar->setproperty('alt','Desaplicar');

	my $tagimgrehabilitar	= Std::HTMLObject->new();
	$tagimgrehabilitar->setproperty('tipo','img');
	$tagimgrehabilitar->setproperty('name','img_rehabilitar');
	$tagimgrehabilitar->setproperty('alt','Rehabilitar');

	my $atributos=undef;

	if ($tipo eq "GRANDE")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgdesaplicar->setproperty('src',$Std::Theme::botoneliminargde);
			$tagimgrehabilitar->setproperty('src',$Std::Theme::botonnominargde);
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgdesaplicar->setproperty('src',$Std::Theme::botoneliminar);
			$tagimgrehabilitar->setproperty('src',$Std::Theme::botonnominar);
		}

	$tagimgdesaplicar->setproperty('atributos',$atributos);
	$tagimgrehabilitar->setproperty('atributos',$atributos);
	

	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	# Armo celda de Desaplicar
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkdesaplicar');
	$linktag->setproperty('href', "javascript:confirmaurl('�Confirma la Desasociaci�n del comprobante " . $tcomp . " " . $ncomp . "?' ,'" . $Ope::Config::cgiliquidaroperacion . "?action=desasociar&tcomp=" . $tcomp . "&ncomp=" . $ncomp . "&id_preliquidacion=" . $object->getProperty('id_preliquidacion') . "');");
	$linktag->setproperty('content',$tagimgdesaplicar->gethtml());
	
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);
		
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','desaplicar');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content',$linktag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();
	
	
	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

sub getDatosComprobantesIsa() {
	my $object    	        = shift;
	
    my $fechaaux = Std::Fecha->new();

	my $listado_html	="";
	my $queryst="";

	$queryst.="SELECT ";
	$queryst.="  irt.T_COMP as tipo_comp, ";
	$queryst.="  irt.N_COMP as nro_comp, ";
	$queryst.= $fechaaux->getSqlServerSelect('irt.fecha_emis', 'fecha_emis') . ", ";
	$queryst.="  irt.unidades, ";
	$queryst.= $fechaaux->getSqlServerSelect('ipc.fecha_liquidado', 'fecha_liquidado') . " ";
	$queryst.=" FROM ";
	$queryst.="  isa_recibos_tango  irt, ";
	$queryst.="  isa_preliquidaciones_comprobantes ipc ";
	$queryst.=" WHERE 1 = 1 " ;
	$queryst.="   AND irt.N_COMP            = ipc.nro_comp COLLATE Latin1_General_BIN ";
	$queryst.="   AND irt.T_COMP            = ipc.tipo_comp COLLATE Latin1_General_BIN ";
	$queryst.="   AND ipC.id_preliquidacion = " . $object->getProperty('id_preliquidacion');
	$queryst.=" ORDER BY irt.t_comp, irt.n_comp ";
	$Std::Config::debugging_digikol->ShowOnDebug('Query tabla comprobantes : ' . $queryst .  "<br>");
	my $queryitemsliquidacion		= Std::Query->new($object->{'CONEXION'});
	$queryitemsliquidacion->querymultiple($queryst);
	my $arregloitemsliquidacion	= $queryitemsliquidacion->getfilas();
	my $cantitemsliquidacion   	= $queryitemsliquidacion->getcantfilas();

    my $tot_importe	        = 0;

    my $listado_html	    ="";

    $listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width =  \"95%\">\n";
    
    #==== Header de la Columna Tipo Comprobante
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_tcomp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Tipo');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Nro Comprobante
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_comp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Nro. Comprobante');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Fecha Cbte
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha_comp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha Comprobante');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Fecha
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha_aplicado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha Aplicado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

		#==== Header de la Columna Cotizado
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','unidades');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe');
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

	
    for (my $x_itemsliq=0; $x_itemsliq<$cantitemsliquidacion; $x_itemsliq++)
	 { 	
		
        $listado_html .= "<tr>\n";
        
        #==== Acumulo Totalizadores
		##$tot_importe        += $arregloitemsliquidacion->[$x_itemsliq]{'unidades'};
		
        #==== Detalle de la Columna Tipo Comprobante
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','t_comp_' . $x_itemsliq);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arregloitemsliquidacion->[$x_itemsliq]{'tipo_comp'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

        #==== Detalle de la Columna Nro Comprobante
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','n_comp_' . $x_itemsliq);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arregloitemsliquidacion->[$x_itemsliq]{'nro_comp'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

        #==== Detalle de la Columna Fecha Emis
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fecha_emis_' . $x_itemsliq);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arregloitemsliquidacion->[$x_itemsliq]{'fecha_emis'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

        #==== Detalle de la Columna Fecha Cbte
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fecha_liquidado_' . $x_itemsliq);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arregloitemsliquidacion->[$x_itemsliq]{'fecha_liquidado'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

        $Std::Config::debugging_digikol->ShowOnDebug('Unidades: ' . $arregloitemsliquidacion->[$x_itemsliq]{'unidades'} .  "<br>");

		#==== Detalle de la Columna Importe
		my $content="";
		my $numero = Std::Numero->new($arregloitemsliquidacion->[$x_itemsliq]{'unidades'});
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','importe' . $x_itemsliq);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Acciones
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_itemsliq);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content', $object->getBotoneraComprobantesIsa($arregloitemsliquidacion->[$x_itemsliq]{'tipo_comp'}, $arregloitemsliquidacion->[$x_itemsliq]{'nro_comp'}));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();	
		
	   $listado_html .= "</tr>\n";
	 }

   #==== Verifico si no hay items en la liquidacion
   if ($cantitemsliquidacion == 0)
   	{
		#==== Liquidacion sin comprobantes
	   $listado_html .= "<tr>\n";

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','no_hay_comprobantes');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Esta PreLiquidacion a�n no tiene comprobantes aplicados.');
		my $atributos=undef;
		$atributos->{'colspan'}='5';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
   	}
   else
	 { 	
        $listado_html .= "<tr>\n";

		#==== Pie de la Columna Tipo
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_tipo');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Nro
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_nro');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Fecha Emis
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_fecha_emis');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		#==== Pie de la Columna Fecha Emis
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_fecha_aplicado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Importe
		my $content="";
		#my $numero = Std::Numero->new($tot_importe);
		#$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_importe');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Acciones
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

   return $listado_html;
} #getComprobantesIsa


sub inicializoPreliquidacion{
	my $object = shift;

	$object->setProperty('id_preliquidacion',	'' );
	$object->setProperty('fecha_preliquidacion',		'' );
	$object->setProperty('id_operacion',		'' );
	$object->setProperty('id_cliente',		'' );
	$object->setProperty('cotizacion',		'' );
	$object->setProperty('nro_ext_operacion',		'' );
	$object->setProperty('parada_preliq',		'' );
	$object->setProperty('id_depto_cli',		'' );													  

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

sub GraboPreliquidacionesCabecera() {
	my $object			    = shift;
	my $id_sucursal			= shift;
	my $id_preliquidacion	= shift;
	my $id_operacion		= shift;
	my $id_cliente  		= shift;
	my $cotizacion  		= shift;
	my $parada_preliq		= shift;
	my $comment_cliente		= shift;
	my $id_plancuenta		= shift;
	my $id_depto_cli		= shift;							
	
	if ( !$id_plancuenta ) { $id_plancuenta = 0 ;}
	if ( !$id_depto_cli )  { $id_depto_cli = 0 ; }											   
	 $object->setProperty('id_sucursal', 		$id_sucursal);
    $object->setProperty('id_preliquidacion', 	$id_preliquidacion);
    $object->setProperty('id_operacion', 		$id_operacion);
    $object->setProperty('id_cliente', 			$id_cliente);
    $object->setProperty('cotizacion', 			$cotizacion);
	$object->setProperty('parada_preliq', 		$parada_preliq);
	$object->setProperty('comment_cliente', 	$comment_cliente);
	$object->setProperty('id_plancuenta', 		$id_plancuenta);
	$object->setProperty('id_depto_cli', 		$id_depto_cli);															 
    
	#=========================================
	# Grabo la Tabla de Preliquidaciones Cabecera
	#=========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_preliquidaciones_cab ( ";
	$txtconsulta .= "   id_sucursal, ";
	$txtconsulta .= "   id_preliquidacion, ";
	$txtconsulta .= "   id_operacion, ";
	$txtconsulta .= "   id_cliente, ";
	$txtconsulta .= "   cotizacion, ";
	$txtconsulta .= "   parada_preliq, ";
	$txtconsulta .= "   fecha_preliquidacion, ";
	$txtconsulta .= "   comment_cliente, ";
	$txtconsulta .= "   id_planCuentas, ";
	$txtconsulta .= "   id_depto_cli ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    " . $id_sucursal . ", "; 
	$txtconsulta .= "    " . $id_preliquidacion . ", "; 
	$txtconsulta .= "    " . $id_operacion					 	. " , ";
	$txtconsulta .= "    " . $id_cliente					 	. " , ";
	$txtconsulta .= "    " . $cotizacion					 	. " , ";
	$txtconsulta .= "    " . $parada_preliq					 	. " , ";
	$txtconsulta .= "    " . 'getdate()'					 	. ",  ";
	$txtconsulta .= "    '" . $comment_cliente				 	. "' , ";
	$txtconsulta .= "    " . $id_plancuenta				 	. ", ";
	$txtconsulta .= "    " . $id_depto_cli				 	. " ";
	$txtconsulta .= " ) ";

	$query->ejecuta($txtconsulta);
	
	
	return;
}

sub ActualizoPreliquidacionCabecera() { 
	my $object		 = shift;
	my $id_cliente   = shift;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Begin transaccion <br>');
	my $query	= Std::Query->new($object->{'CONEXION'});		
	my $result = "";
	my $errores = "";
	$query->inittran(); 
		
	#=========================================
	# Grabo la Tabla de Preliquidaciones Cabecera
	#=========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE isa_preliquidaciones_cab ";
	$txtconsulta .= "SET   id_cliente = " . $id_cliente . " ";
	$txtconsulta .= " WHERE  ";
	$txtconsulta .= "   id_preliquidacion = " . $object->getProperty('id_preliquidacion');
	
    $Std::Config::debugging_digikol->ShowOnDebug('Actualizacion: ' . $txtconsulta .  "<br>");

	my $result = $query->ejecutatran($txtconsulta);
	
	if ($result)
	{
		## salgo sin grabar
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..fall� actualizar preliquidaci�n.....<br>');
		$query->rollbacktran(); 
	 
		$errores = "No se pudo actualizar la cabecera de la preliquidacion : ". $result;
		return $errores;
	} else {
		$query->committran(); 
		return $result;
	}	
}

sub GraboPreliquidacionesAjuste() {
	my $object		 = shift;
	my $id_operacion = shift;
	my $id_cliente   = shift;
	my $id_item 	 = shift;
	my $importe      = shift;
	my $id_sucursal	 = shift;
	
	#=========================================
	# Grabo la Tabla de Preliquidaciones Cabecera
	#=========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_preliquidaciones_aju ( ";
	$txtconsulta .= "   id_sucursal, ";
	$txtconsulta .= "   id_preliquidacion, ";
	$txtconsulta .= "   id_operacion, ";
	$txtconsulta .= "   id_cliente, ";
	$txtconsulta .= "   id_item, ";
	$txtconsulta .= "   importe, ";
	$txtconsulta .= "   fecha_aju ";
	$txtconsulta .= ") VALUES ( ";
	if ( $id_sucursal )
	{
		$txtconsulta .=    $id_sucursal  . " , ";
	} else {	
		$txtconsulta .=    $object->getProperty('id_sucursal')  . " , ";
	}	
    if ($object->getProperty('id_preliquidacion')) {
	    $txtconsulta .= "    " . $object->getProperty('id_preliquidacion') . ", "; 
    } else {
	    $txtconsulta .= "    null, "; 
    }    
	$txtconsulta .=    $id_operacion  . " , ";
	$txtconsulta .=    $id_cliente  . " , ";
	$txtconsulta .=    $id_item  . " , ";
    if ($importe) {
	    $txtconsulta .=    $importe   . " , ";
	} else {
	    $txtconsulta .=   " null, ";
    }	    
    $txtconsulta .=    " getdate() "    ;
	$txtconsulta .= " ) ";

	$query->ejecuta($txtconsulta);
	
	return;
}

sub ActualizoPreliquidacionesAjuste() {
	my $object		 = shift;
	my $id_operacion = shift;
	my $id_cliente   = shift;
	my $id_item 	 = shift;
	my $importe      = shift;
	
	#=========================================
	# Grabo la Tabla de Preliquidaciones Cabecera
	#=========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE isa_preliquidaciones_aju  ";
	$txtconsulta .= "SET   id_preliquidacion = " . $object->getProperty('id_preliquidacion') . ", ";
	$txtconsulta .= "   importe = " . $importe . " ";
	$txtconsulta .= "WHERE  ";
	$txtconsulta .= "   id_operacion = " . $id_operacion . " AND ";
	$txtconsulta .= "   id_cliente = " . $id_cliente . " AND ";
	$txtconsulta .= "   id_item = " . $id_item . " ";

    $Std::Config::debugging_digikol->ShowOnDebug('Actualizacion: ' . $txtconsulta .  "<br>");

	$query->ejecuta($txtconsulta);
	
	return;
}


sub GraboPreliquidacionesDetalle() {
	my $object				= shift;
	my $tipo_comp			= shift;
	my $nro_comp			= shift;
	my $cod_provee			= shift;
	my $id_item    			= shift;
	my $importe     		= shift;
	my $importe_a_aplicar   = shift;
	my $bonif       		= shift;
	my $parada      		= shift;
	my $linea       		= shift;
	my $tipo_item   		= shift;
	my $id_sucursal_item    = shift;
	
	#=========================================
	# Grabo la Tabla de Preliquidaciones Cabecera
	#=========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_preliquidaciones_det ( ";
	$txtconsulta .= "   id_preliquidacion, ";
	$txtconsulta .= "   parada, ";
	$txtconsulta .= "   linea, ";
	$txtconsulta .= "   id_item, ";
	$txtconsulta .= "   tipo_item, ";
	$txtconsulta .= "   tipo_comp, ";
	$txtconsulta .= "   nro_comp, ";
	$txtconsulta .= "   cod_provee, ";
	$txtconsulta .= "   importe_liq, ";
	$txtconsulta .= "   bonif_liq, ";
	$txtconsulta .= "   importe_aplicado, ";
	$txtconsulta .= "   id_sucursal_item ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    " . $object->getProperty('id_preliquidacion') . ", "; 
	$txtconsulta .=    $parada  . " , ";
	$txtconsulta .=    $linea  . " , ";
	$txtconsulta .=    $id_item  . " , ";
	$txtconsulta .= "    '" . $tipo_item    . "' , ";
	$txtconsulta .= "    '" . $tipo_comp	. "' , ";
	$txtconsulta .= "    '" . $nro_comp 	. "' , ";
	$txtconsulta .= "    '" . $cod_provee   . "' , ";
    if ($importe) {
	    $txtconsulta .=    $importe   . " , ";
	} else {
	    $txtconsulta .=   " null, ";
    }	    
    if ($bonif) {
	    $txtconsulta .=    $bonif    . " , " ;
	} else {
	    $txtconsulta .=    " null, "    ;
    }
    if ($importe_a_aplicar) {
	    $txtconsulta .=    $importe_a_aplicar  . " , "  ;
	} else {
	    $txtconsulta .=    " null, "    ;
    }	
    $txtconsulta .=    $id_sucursal_item  ;
	$txtconsulta .= " ) ";

	$query->ejecuta($txtconsulta);
	
	return;
}

sub GraboPreliquidacionesVoucher {
	my $object				= shift;
	my $id_item				= shift; 
	my $id_sucursal			= shift;
	my $parada				= shift;
	my $id_puerto			= shift; 
	my $detalle_item		= shift; 
    my $monto_voucher		= shift; 
	my $fecha_partida		= shift; 
	
	$Std::Config::debugging_digikol->ShowOnDebug("Preliquidacion.pm: -- En grabo PreliquidacionesVoucher... <br>");
	my $obj_fecha_partida = Std::Fecha->new($fecha_partida);							
	#=========================================
	# Grabo la Tabla de Preliquidaciones Voucher
	#=========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_preliquidaciones_vouchers ( ";
	$txtconsulta .= "   id_preliquidacion, ";
	$txtconsulta .= "   id_item, ";
	$txtconsulta .= "   id_sucursal, ";
	$txtconsulta .= "   parada, ";
	$txtconsulta .= "   id_puerto, ";
	$txtconsulta .= "   detalle_item, ";
	$txtconsulta .= "   monto_voucher, ";
	$txtconsulta .= "   fecha_partida, ";
	$txtconsulta .= "   fecha_voucher ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    " . $object->getProperty('id_preliquidacion') . ", "; 
	$txtconsulta .= "    " . $id_item  . " , ";
	$txtconsulta .= "    " . $id_sucursal  . " , ";
	$txtconsulta .= "    " . $parada  . " , ";
	$txtconsulta .= "    '". $id_puerto  . "' , ";
	$txtconsulta .= "    '". $detalle_item  . "' , ";
	$txtconsulta .= "    " . $monto_voucher    . " , ";
	$txtconsulta .= "    '". $obj_fecha_partida->getFecha('DB') 	. "' , ";
	$txtconsulta .= " getdate() "; ### fecha_voucher
		    
	$txtconsulta .= " ) ";
    $Std::Config::debugging_digikol->ShowOnDebug('Insert Voucher: ' . $txtconsulta .  "<br>");

	$query->ejecuta($txtconsulta);
	
	return;
}
sub BorroPreliquidacionesVoucher { 
	my $object	= shift;
	
	#=========================================
	# Borro Vouchers generados anteriormente.
	#=========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "DELETE isa_preliquidaciones_vouchers ";
	$txtconsulta .= " WHERE id_preliquidacion = " . $object->getProperty('id_preliquidacion') . " "; 
	
	$Std::Config::debugging_digikol->ShowOnDebug('Borro Voucher Query: ' . $txtconsulta .  "<br>");
	$query->ejecuta($txtconsulta);
	
	return;
}

sub graboLineaLiquidacion {
	my $object 				= shift;
	##my $parada				= shift;
	my $id_item				= shift;
	my $desc_item_liq		= shift;
	my $id_sucursal_item	= shift;
	my $monto				= shift;
	my $linea_liq			= shift;

		
    $Std::Config::debugging_digikol->ShowOnDebug(' + graboLineaLiquidacion:....'
												. ' parada ' 			. $object->getProperty('parada_preliq')
	                                            . ' id_item ' 			. $id_item
												. ' id_sucursal_item '	. $id_sucursal_item
												. ' desc_item_liq ' . $desc_item_liq
												. '<br>');    
    my $validaciones = "";
	
	if (! $desc_item_liq ) {
		$validaciones .= " Se debe colocar una descripcion para el item . <br>";
	}

	if ( $validaciones ) {
		return $validaciones;	
	}
	
	### Genero Pedido de Venta
	
	
	
			#===========================================
			# Grabo la Tabla de Items de la Operacion
			#===========================================
			my $query       = Std::Query->new( $object->{'CONEXION'} );
			my $txtconsulta = "";
			$txtconsulta .= "INSERT INTO isa_liquidaciones ( ";
			$txtconsulta .= "   id_preliquidacion, ";
			$txtconsulta .= "   parada, ";
			$txtconsulta .= "   item, ";
			$txtconsulta .= "   desc_item_liq, ";
			$txtconsulta .= "   id_sucursal_item_liq, ";
			$txtconsulta .= "   monto, ";
			$txtconsulta .= "   linea_liq, ";
			$txtconsulta .= "   nro_pedido, ";
			$txtconsulta .= "   n_renglon ";
			$txtconsulta .= ") VALUES ( ";
			$txtconsulta .= "    " . $object->getProperty('id_preliquidacion')	. " ,";
			$txtconsulta .= "    " . $object->getProperty('parada_preliq')									. " ,";
			$txtconsulta .= "    " . $id_item					 				. " ,";
			$txtconsulta .= "   '" . $desc_item_liq								. "' ,";
			$txtconsulta .= "   '" . $id_sucursal_item								. "' ,";
			$txtconsulta .= "    " . $monto										. " ,";
			$txtconsulta .= "    " . $linea_liq 								. " ,";
			$txtconsulta .= "    '',"; # nro_pedido
			$txtconsulta .= "    0	"; # nro_renglon.
			$txtconsulta .= " ) ";

			$Std::Config::debugging_digikol->ShowOnDebug('Insert de graboLineaLiquidacion:....' . $txtconsulta . '<br>');    
			
			$query->ejecuta($txtconsulta);

	return $validaciones;
}

sub CancelarPedidoVenta {
	my $object	= shift;

	#=== CREO EL OBJETO PEDIDO DE VENTA
	my $obj_ped	= Tango::PED->new( $object->{'CONEXION'}, $object->getProperty('id_sucursal') , $object->getNroPedido() );

	my $errores = $obj_ped->cancelarPedido();
	
	return $errores;
	
}

sub GenerarPedidoVenta {
	my $object	= shift;
	
	#=== CREO EL OBJETO PEDIDO DE VENTA
	my $obj_ped	= Tango::PED->new( $object->{'CONEXION'} );

	#=== Consulta para Recorrer los �tems
	my $fechaaux	= Std::Fecha->new();

	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" 	isa_liquidaciones.id_preliquidacion, ";
	$queryst.=" 	isa_liquidaciones.parada, ";
	$queryst.=" 	isa_liquidaciones.item, ";
	$queryst.=" 	isa_liquidaciones.desc_item_liq, ";
	$queryst.=" 	isa_liquidaciones.id_sucursal_item_liq, ";
	$queryst.=" 	isa_liquidaciones.monto, ";
	$queryst.=" 	isa_liquidaciones.linea_liq ";
	$queryst.=" FROM isa_liquidaciones ";
	$queryst.=" WHERE id_preliquidacion 	= " . $object->getProperty('id_preliquidacion');
	$queryst.="  ORDER BY id_preliquidacion, linea_liq ";
	$Std::Config::debugging_digikol->ShowOnDebug('Preliquidacion.pm --> GenerarPedidoVenta --> : ' . $queryst .  "<br>");
	my $querypeds	= Std::Query->new($object->{'CONEXION'});
	$querypeds->querymultiple($queryst);
	my $arregloitems	= $querypeds->getfilas();
	my $cantitems   	= $querypeds->getcantfilas();
	
	## Seteo valores del objeto
	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $object->getProperty('id_sucursal'));
	$obj_ped->setProperty('id_sucursal', $sucursal_aux->getProperty('id_sucursal'));
	$obj_ped->setProperty('sucursal_dblink', $sucursal_aux->getProperty('dblink'));
	$Std::Config::debugging_digikol->ShowOnDebug('GENERAR PED VTA -- ID SUCURSAL CAB : ' . 
									$obj_ped->getProperty('id_sucursal') .  "<br>");
	my $cliente_aux = Ope::Cliente->new($object->{'CONEXION'},$object->getProperty('id_sucursal'), 
																$object->getProperty('id_cliente'));
	$Std::Config::debugging_digikol->ShowOnDebug('GENERAR PED VTA -- CLIENTE PED : ' . 
									$cliente_aux->getProperty('codigo_cliente') .  "<br>");
	$obj_ped->setProperty('COD_CLIENT', $cliente_aux->getProperty('codigo_cliente'));
	$obj_ped->setProperty('COTIZ', $object->getProperty('cotizacion'));
	my $operacionaux = Ope::Operacion->new($object->{'CONEXION'},$object->getProperty('id_operacion'));
	$obj_ped->setProperty('LEYENDA_1', $operacionaux->getProperty('nro_ext_operacion'));
	my $obj_buque	= Ope::Buque->new($object->{'CONEXION'},$operacionaux->getProperty('id_buque'));
	my $buque		= $obj_buque->getProperty('nombre');
	$obj_ped->setProperty('LEYENDA_5', $buque);
	$obj_ped->setProperty('LEYENDA_4', $object->getProperty('comment_cliente'));
	$obj_ped->setProperty('COD_CLASIF', $operacionaux->getProperty('nro_ext_operacion'));
	
	my $arreglo_parada = "";
	if ( $object->getProperty('parada_preliq')){
		$arreglo_parada = $operacionaux->GetDatosParada('',$object->getProperty('parada_preliq'));
		$obj_ped->setProperty('LEYENDA_2', $arreglo_parada->{'desc_puerto_gral'});
		$obj_ped->setProperty('LEYENDA_3', $arreglo_parada->{'entrada_real'}
	                                 . ' / '
									 . $arreglo_parada->{'salida_real'});
	}
	
		
	(my $nro_pedido, my $errores) = $obj_ped->insert($arregloitems, $cantitems);
	
	$Std::Config::debugging_digikol->ShowOnDebug('Nro Pedido : ' . $nro_pedido . ' errores: ' .
									$errores .  "<br>");
	return $errores;
}
	
sub tieneVouchers { 
	my $object	= shift;
	
	#=========================================
	# Chequeo la existencia de vouchers
	#=========================================
	my $query        = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta  = "";
	$txtconsulta	.=" SELECT ";
    $txtconsulta	.=" 'Y' as tiene_voucher ";
    $txtconsulta	.=" FROM isa_preliquidaciones_vouchers ";
    $txtconsulta	.=" WHERE	id_preliquidacion  = " 	. $object->getProperty('id_preliquidacion');
	
	$Std::Config::debugging_digikol->ShowOnDebug('Chequeo existencia de vouchers: ' . $txtconsulta .  "<br>");
    my $query_rec     	= $query->queryrecord($txtconsulta);
    my $existe_voucher 	= $query_rec->{'tiene_voucher'};
	
	return $existe_voucher;
}

### Esta funci�n ya no se usa m�s. 22/05/2015
###
sub ActualizoPreliquidacionesVoucher {
	
	my $object				= shift;
	my $id_item				= shift; 
	my $parada				= shift;
	my $id_puerto			= shift; 
	my $detalle_item		= shift; 
    my $monto_voucher		= shift; 
	my $fecha_partida		= shift; 
	
	$Std::Config::debugging_digikol->ShowOnDebug("En Actualizo PreliquidacionesVoucher... <br>");
	my $obj_fecha_partida = Std::Fecha->new($fecha_partida);														
	#=========================================
	# Grabo la Tabla de Preliquidaciones Voucher
	#=========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE isa_preliquidaciones_vouchers ";
	$txtconsulta .= " SET  detalle_item 	= '". $detalle_item  . "' , ";
	$txtconsulta .= "      id_puerto 		= '". $id_puerto  . "' , ";
	$txtconsulta .= "      fecha_partida 	= '". $obj_fecha_partida->getFecha('DB')  . "' , ";
	$txtconsulta .= "      fecha_voucher 	= getdate() ";
	$txtconsulta .= " WHERE id_preliquidacion = " . $object->getProperty('id_preliquidacion') . " "; 
	$txtconsulta .= " AND   id_item = " . $id_item  . " ";
	$txtconsulta .= " AND   parada =  ". $parada  . "  ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Actualizar Voucher: ' . $txtconsulta .  "<br>");

	$query->ejecuta($txtconsulta);
	
	return;
}


sub ImprimoVouchers(){

	my $object	= shift;

	my $fechaaux = Std::Fecha->new();
	my $fechahoy = Std::Fecha->new();
	# Defino archivo pdf a completar......
	my $directorio = $Std::Config::DirImpresiones;
    my $archivo    = $directorio . "/vouchers_" . $object->getProperty('id_preliquidacion') . ".pdf";
    my $pdf = PDF::API2->new(-file => $archivo);
	
	my $formato_base = "%mon %d, %Y";
	
	my $queryst="";
	$queryst.="SELECT ";
	$queryst.="  ipv.id_preliquidacion, ";
	$queryst.="  ipc.id_operacion, ";
	$queryst.="  ipv.id_puerto, ";
	$queryst.="  p.descripcion desc_puerto, ";
	$queryst.="  ipv.detalle_item, ";
	$queryst.="  ipv.id_sucursal, ";
	$queryst.="  ipv.monto_voucher, ";
	$queryst.= $fechaaux->getSqlServerSelect('ipv.fecha_partida	', 'fecha_partida', $formato_base) . ", ";
	$queryst.= $fechaaux->getSqlServerSelect('ipv.fecha_voucher', 'fecha_voucher', $formato_base) . " ";
	$queryst.=" FROM isa_preliquidaciones_cab ipc, ";
	$queryst.="  isa_preliquidaciones_vouchers ipv , isa_puertos p ";
	$queryst.=" WHERE 1 = 1 " ;
	$queryst.="   AND ipv.id_preliquidacion            = " . $object->getProperty('id_preliquidacion');
	$queryst.="   AND ipv.id_preliquidacion            = ipc.id_preliquidacion ";
	$queryst.="   AND ipv.id_puerto			           = p.id_puerto ";
	##$queryst.="   AND ipv.fecha_voucher		           = '" . $fechahoy->getFecha() . "' " ;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Query Preliquidaciones Vouchers : ' . $queryst .  "<br>");
	my $queryitemsvouchers		= Std::Query->new($object->{'CONEXION'});

	## Se cambia el seteo del idioma para esta session para que las fechas puedan figuraren ingl�s.
	$queryitemsvouchers->ejecutatran("SET LANGUAGE English");

	$queryitemsvouchers->querymultiple($queryst);

	## Se deja el seteo del idioma como se encuentra configurado el server.
	$queryitemsvouchers->ejecutatran("SET LANGUAGE Spanish");

	my $arregloitemsvouchers	= $queryitemsvouchers->getfilas();
	my $cantitemsvouchers   	= $queryitemsvouchers->getcantfilas();

	my $ope_aux 	=  Ope::Operacion->new($object->{'CONEXION'}, $object->getProperty('id_operacion'));
	my $obj_buque	= Ope::Buque->new($object->{'CONEXION'},$ope_aux->getProperty('id_buque'));
	my $buque		= $obj_buque->getProperty('nombre');
	
	
	my $logo = "";
    for (my $x_itemsvouch=0; $x_itemsvouch<$cantitemsvouchers; $x_itemsvouch++)
	{ 	
	
		
		if (($object->getProperty('id_sucursal') eq 1) || ($object->getProperty('id_sucursal') eq 6))
		{
			$logo= $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logo.gif';
		} elsif ($object->getProperty('id_sucursal') eq 2) {
			$logo= $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logoUK.gif';
		} elsif ($object->getProperty('id_sucursal') eq 3) {
			$logo= $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logoisaUY.gif';
		} elsif ($object->getProperty('id_sucursal') eq 4) {
			$logo= $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logoCH.gif';
		} elsif ($object->getProperty('id_sucursal') eq 7 || ($object->getProperty('id_sucursal') eq 8) ) {
			$logo= $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logoNAV.gif';
		} else {
			$logo= $Std::Config::unidad_disco . '\Servidor\isa\public_html\share\grafs\logo.gif';
		}	
		$Std::Config::debugging_digikol->ShowOnDebug('LOGO:  ' . $logo . ' <br>'); 
		$object->generar_pagina_pdf( $arregloitemsvouchers, $x_itemsvouch, $pdf, $logo , $buque);
	} 	
	
	$pdf->saveas();

	return $archivo;
	
	

}	
	
sub generar_pagina_pdf() {

	my $object				= shift;
    my $arregloitemsvoucher = shift;
	my $x_itemsvouch		= shift;
	my $pdf					= shift;
	my $logo				= shift;
	my $buque				= shift;
	
	# Definiciones de la p�gina 
    my $page = $pdf->page();
    $pdf->mediabox('A4');
	## FONT
	my $fnt = $pdf->corefont('Arial-Bold');
	
	
	## LOGO
	my $photo = $page->gfx;
    ##die("No pudo abrir el archivo: $!") unless -e $logo;
    my $photo_file = $pdf->image_gif($logo);
    $photo->image( $photo_file, 85 / mm, 250 / mm, 50 / mm, 24 / mm );	

	##  PUERTO
	my $gfx = $page->gfx;
    $gfx->textlabel(80,660 ,$fnt,16 , $arregloitemsvoucher->[$x_itemsvouch]{'desc_puerto'} . ' PORT');
	my $gfx = $page->gfx;
    $gfx->textlabel(450,660 ,$fnt,12 , $arregloitemsvoucher->[$x_itemsvouch]{'fecha_voucher'});
	

	### LINEA QUE ABRE ENCABEZADO DEL BUQUE
	my $v_line = $page->gfx;
	$v_line->strokecolor('black');
	$v_line->move(80, 610 );
	$v_line->line( 520, 610 );
	$v_line->stroke;

	my $gfx = $page->gfx;
    $gfx->textlabel(80,585 ,$fnt,24 ,'VESSEL: ' . $buque);
	my $gfx = $page->gfx;
    $gfx->textlabel(80,565 ,$fnt,16 ,'SAILED: ' .  $arregloitemsvoucher->[$x_itemsvouch]{'fecha_partida'} );
	
	my $v_line = $page->gfx;
	$v_line->strokecolor('black');
	$v_line->move(80, 560 );
	$v_line->line( 520, 560 );
	$v_line->stroke;
	### FIN LINEA  ENCABEZADO DEL BUQUE

	## DETALLE DEL ITEM. SE CORTA PARA MEJORAR LA VISUALIZACION	
	my $x_cord = 460;
	my $max_line = 35;
	my @d_item = split(' ', $arregloitemsvoucher->[$x_itemsvouch]{'detalle_item'});
	my $largo_linea = 0;
	my $largo_aux	 = 0;
	my $texto_item	= "";
	foreach my $val (@d_item) {
		
		$largo_aux = $largo_linea + length($val);
		$Std::Config::debugging_digikol->ShowOnDebug('largo_aux : ' . $largo_aux .  'max_line: ' . $max_line . "<br>");
		if ( $largo_aux > $max_line ) 
		{ 
			$Std::Config::debugging_digikol->ShowOnDebug('Armo otra linea: ' . $texto_item . ' largo_linea: ' . $largo_linea . " <br>");
			
			my $gfx = $page->gfx;
			$gfx->textlabel(80,$x_cord ,$fnt, 18 , $texto_item);
			$x_cord = $x_cord - 17;
			$largo_linea = 0;
			$texto_item = $val . " ";
			##$texto_item = "";
		}else{
			if ( !$largo_linea)
				{$texto_item  .= $val ;}
			else	
				{$texto_item  .= " " . $val ;}
			$largo_linea = $largo_linea + length($val) + 1;	
		}		
    }
	
	if ( $texto_item ne "" ) 
	{
			my $gfx = $page->gfx;
			$gfx->textlabel(80,$x_cord, $fnt, 18 , $texto_item);
	}
	$Std::Config::debugging_digikol->ShowOnDebug('X_CORD : ' . $x_cord .  "<br>");	
	$x_cord = $x_cord - 100;
	## MONTO DEL ITEM
	my $numero = Std::Numero->new($arregloitemsvoucher->[$x_itemsvouch]{'monto_voucher'});
	my $monto	= $numero->FormatoNumero('MONEDA');
	my $gfx = $page->gfx;
    ##$gfx->textlabel(250,340 ,$fnt, 22 ,'USD ' . $monto);
	$gfx->textlabel(250,$x_cord ,$fnt, 22 ,'USD ' . $monto);
	
	# PIE DE PAGINA
	my $txt = $page->text; 
	$txt->font($fnt, 8); 
	$txt->translate(200, 200); 
	$txt->lead(20); 
	
	my $pie_pagina1= "Av. del Libertador 602 - 9th Floor - C1001ABT - Buenos Aires - Argentina" ;
	if ($object->getProperty('id_sucursal') eq 2){
		$pie_pagina1= "Unit 10, Universal House. 88-94 Wentworth Street, E1 7SA, UK" ;
	} elsif  ($object->getProperty('id_sucursal') eq 3){
		$pie_pagina1= "Rincon 610 Of. 410 - CP 11000 - Montevideo - Uruguay" ;
	}elsif  ($object->getProperty('id_sucursal') eq 4){
		$pie_pagina1= "Chemin des Chalets 7 - CP 1279 - Chavannes de Bogis -  Switzerland" ;
	}elsif  ($object->getProperty('id_sucursal') eq 6){
		$pie_pagina1= "25 de mayo 713 - 8th floor. Of. 805-806 - CP 11000 - Montevideo - Uruguay" ;
	}	
	
	$txt->text($pie_pagina1 , -align => 'center'); 
	
	my $txt = $page->text; 
	$txt->font($fnt, 8); 
	$txt->translate(160, 190); 
	$txt->lead(20); 
	
	my $pie_pagina2= "Phone (+54 11) 4819-4100 - Fax (+54 11) 4819-4101 - disbursements\@isa-agents.com.ar";
	if ($object->getProperty('id_sucursal') eq 2)
	{
		$pie_pagina2= "                   Phone (+44) 7440782738  -  accounting\@isa-corporate.com ";
	} elsif ($object->getProperty('id_sucursal') eq 3){
		$pie_pagina2= "Phone (+598) 9341-5324 - Fax (+598) 9341-5324 - account\@southatlantic-agents.com " ;
	}elsif ($object->getProperty('id_sucursal') eq 4){
		$pie_pagina2= "Phone (+41) 22 510 0551  - Fax (+41) 22 776 0961  - corporate\@isa-suisse.com" ;
	}elsif  ($object->getProperty('id_sucursal') eq 6){
		$pie_pagina2= "                   		        Phone (+598) 2902 3265 -  disbursements\@isa-agents.com.ar" ;
	}		
	
	
	$txt->text($pie_pagina2, -align => 'center'); 

}

sub ImporteTotalPreLiquidacion(){
    my $object      = shift;
    
    my $queryst="";
	$queryst.="SELECT  sum(importe_liq) as importe, sum(bonif_liq) as bonificacion ";
	$queryst.=" FROM  isa_preliquidaciones_det " ;
	$queryst.=" WHERE id_preliquidacion   = " . $object->getProperty('id_preliquidacion');
	$queryst.=" UNION ";
	$queryst.="SELECT  sum(importe) as importe , null as bonificacion";
	$queryst.=" FROM  isa_preliquidaciones_aju " ;
	$queryst.=" WHERE id_preliquidacion   = " . $object->getProperty('id_preliquidacion');
	
    $Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . '<br>');
	my $queryimporte		= Std::Query->new($object->{'CONEXION'});
	$queryimporte->querymultiple($queryst);
	my $arregloimportepreliquidacion	= $queryimporte->getfilas();
	my $cantimportepreliquidacion   	= $queryimporte->getcantfilas();

    my $importe	        = 0;
    my $bonificacion	= 0;

    for (my $x_itemsliq=0; $x_itemsliq<$cantimportepreliquidacion; $x_itemsliq++)
	{ 	
		
        #==== Acumulo Totalizadores
		$importe         += $arregloimportepreliquidacion->[$x_itemsliq]{'importe'};
		$bonificacion    += $arregloimportepreliquidacion->[$x_itemsliq]{'bonificacion'};
	}
		
	$Std::Config::debugging_digikol->ShowOnDebug('Importe: ' . $importe . '<br>');
	$Std::Config::debugging_digikol->ShowOnDebug('Bonificacion: ' . $bonificacion . '<br>');
	return $importe, $bonificacion;
}

sub ImporteporItemPreLiquidacion(){
    my $object     			= shift;
    my $id_item    			= shift;
    my $tipo_item   		= shift;
    my $id_sucursal_item	= shift;
    
    
    my $queryst="";
    if ( $tipo_item eq 'Proformado'){
	    $queryst.="SELECT  sum(importe_liq) as importe ";
	    $queryst.=" FROM  isa_preliquidaciones_det " ;
	    $queryst.=" WHERE id_preliquidacion   = " . $object->getProperty('id_preliquidacion');
	    $queryst.=" AND   id_item   		  = " . $id_item;
		$queryst.=" AND   id_sucursal_item    = " . $id_sucursal_item;
	}else # Es ajuste
	{
	    $Std::Config::debugging_digikol->ShowOnDebug('Preliquidacion en Importe x item: ' . $object->getProperty('id_preliquidacion') .  "<br>");
	    $Std::Config::debugging_digikol->ShowOnDebug('tipo item: ' . $tipo_item .  "<br>");
	    $queryst.="SELECT  sum(importe) as importe ";
	    $queryst.=" FROM  isa_preliquidaciones_aju " ;
	    $queryst.=" WHERE id_preliquidacion is not null ";
	    $queryst.=" AND id_preliquidacion    = " . $object->getProperty('id_preliquidacion');
	    $queryst.=" AND   id_item   		 = " . $id_item;
		$queryst.=" AND   id_sucursal   	 = " . $id_sucursal_item;
	}
	
    $Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . '<br>');
	my $queryimporte		= Std::Query->new($object->{'CONEXION'});
	my $v_importe = $queryimporte->queryrecord($queryst);
	my $importe	= $v_importe->{'importe'};
	
	$Std::Config::debugging_digikol->ShowOnDebug('Importe: ' . $importe . '<br>');
	return $importe;
}

sub BonificacionTotalPreLiquidacion(){
    my $object      = shift;
    
    my $queryst="";
	$queryst.="SELECT  sum(bonif_liq) as bonif_liq ";
	$queryst.=" FROM  isa_preliquidaciones_det " ;
	$queryst.=" WHERE id_preliquidacion   = " . $object->getProperty('id_preliquidacion');
	
    ##$Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . '<br>');
	my $queryimporte		= Std::Query->new($object->{'CONEXION'});
	my $v_bonif = $queryimporte->queryrecord($queryst);
	my $bonif	= $v_bonif->{'bonif_liq'};
	
	return $bonif;
}	

sub BonificacionporItemPreLiquidacion(){
    my $object      = shift;
    my $id_item     = shift;
	my $id_sucursal_item = shift;
    
    
    my $queryst="";
	$queryst.="SELECT  sum(bonif_liq) as bonif_liq ";
	$queryst.=" FROM  isa_preliquidaciones_det " ;
	$queryst.=" WHERE id_preliquidacion   = " . $object->getProperty('id_preliquidacion');
	$queryst.=" AND   id_item  			  = " . $id_item;
	$queryst.=" AND   id_sucursal_item    = " . $id_sucursal_item;
	
	
    ##$Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . '<br>');
	my $queryimporte		= Std::Query->new($object->{'CONEXION'});
	my $v_bonif = $queryimporte->queryrecord($queryst);
	my $bonif	= $v_bonif->{'bonif_liq'};
	
	return $bonif;
}

sub DesAplicoItemPreliquidacion() {
	my $object		    	= shift;
	my $tipo_item       	= shift;
	my $parada          	= shift;
	my $linea           	= shift;
	my $id_item         	= shift;
	my $id_sucursal_item	= shift;
	my $tcomp           	= shift;
	my $ncomp           	= shift;

    my $query       = Std::Query->new( $object->{'CONEXION'} );
	
	# Chequeo que no tenga facturas asociadas al momento de desaplicar
	
	my $prel_tiene_facturas = $query->queryrecord( " SELECT distinct 'Y' as tiene FROM isa_preliquidaciones_comprobantes " 
														." WHERE id_preliquidacion = " . $object->getProperty('id_preliquidacion') );
	$Std::Config::debugging_digikol->ShowOnDebug('Tiene Facturas ISA : ' . $prel_tiene_facturas->{'tiene'} . '  <br>');    
	 
	if  ( $prel_tiene_facturas->{'tiene'} eq 'Y' )
    {
		return "Tiene Facturas de ISA";
	}
	
    $Std::Config::debugging_digikol->ShowOnDebug("Accion Desaplicar item <br> ");            
    #=========================================
	# Me fijo primero si es un ajuste o un item proformado
	#=========================================
    my $txtconsulta = "";
    
    if ( $tipo_item eq 'Ajustado'){
        # Ajuste
        #=========================================
    	# Borro de la tabla de preliquidaciones detalle
	    #=========================================
	    $txtconsulta .= "DELETE FROM isa_preliquidaciones_aju ";
	    $txtconsulta .= "   WHERE id_preliquidacion = " . $object->getProperty('id_preliquidacion')   . " ";
	    $txtconsulta .= "     AND id_item           = " . $id_item	  . " ";
		 $txtconsulta .= "    AND id_sucursal       = " . $id_sucursal_item	  . " ";
        
    }elsif ( $tipo_item eq 'Proformado'){
	    #=========================================
	    # Borro de la tabla de preliquidaciones detalle
	    #=========================================
		$txtconsulta .= "DELETE FROM isa_preliquidaciones_det ";
	    $txtconsulta .= "   WHERE id_preliquidacion = " . $object->getProperty('id_preliquidacion')   . " ";
	    $txtconsulta .= "     AND parada            = '" . $parada	  . "' ";
        $txtconsulta .= "     AND linea             = '" . $linea	  . "' ";
        $txtconsulta .= "     AND id_item           = '" . $id_item	  . "' ";
		 $txtconsulta .= "    AND id_sucursal_item  = '" . $id_sucursal_item	  . "' ";
        $txtconsulta .= "     AND tipo_comp         = '" . $tcomp	  . "' ";
        $txtconsulta .= "     AND nro_comp         = '" . $ncomp	  . "' ";
    }
    $Std::Config::debugging_digikol->ShowOnDebug('txtconsulta -> ' . $txtconsulta . "<br> ");                
	$query->ejecuta($txtconsulta);

	return;
}

# sub getImporteComprobantesAplicadosenTango() {

    # my $object              = shift;
    # my $nro_ext_operacion        = shift;

	# my $queryst = "";
				
	# $Std::Config::debugging_digikol->ShowOnDebug('Operacion : ' . $nro_ext_operacion . '  <br>');    
				
	# $queryst.=" SELECT  sum(unidades) dolares ";
	# $queryst.=" FROM ComprobantesEmitidosxOpe( '" . $nro_ext_operacion . "' )"; 
	# $queryst.=" WHERE T_COMP = 'FAC' OR T_COMP = 'N/C' " ;
					
	# my $queryimporte	= Std::Query->new($object->{'CONEXION'});
	# my $v_importe 		= $queryimporte->queryrecord($queryst);
	# my $importe_fac_cli = $v_importe->{'dolares'};
	
	# $Std::Config::debugging_digikol->ShowOnDebug('Importe facturado x operacion: ' . $importe_fac_cli . '<br>');
	# return $importe_fac_cli ;
# }

sub getImporteComprobantesAplicadosenTango() {

    my $object              = shift;
    my $nro_ext_operacion   = shift;
	my $id_sucursal			= shift;

	my $queryst = "";
				
	$Std::Config::debugging_digikol->ShowOnDebug('getImporteComprobantesAplicadosenTango -- Sucursal : '
													. $id_sucursal	 . '  <br>'); 
	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal	);
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $queryst="";
	
	## Tomo todos los comprobantes de la tabla de comprobantes de venta GVA12.
	$queryst.=" SELECT  sum(CASE WHEN t_comp in ('N/C', 'NCI', 'REC') 
									THEN unidades * ( -1) ELSE unidades 
							END ) dolares ";
	$queryst.=" FROM " .  $sucursal_aux->getProperty('dblink') . $Tango::Config::tablarecibos . " ";
	$queryst.=" WHERE ( T_COMP = 'FAC' OR T_COMP = 'N/C') " ;
	$queryst.="  AND LEYENDA = '" . $nro_ext_operacion . "' ";
					 
	$Std::Config::debugging_digikol->ShowOnDebug('FACTURAS ISA:  ' . $queryst . '<br>');				
	my $queryimporte	= Std::Query->new($object->{'CONEXION'});
	my $v_importe 		= $queryimporte->queryrecord($queryst);
	my $importe_fac_cli = $v_importe->{'dolares'};
	
	$Std::Config::debugging_digikol->ShowOnDebug('Importe facturado x operacion: ' . $importe_fac_cli . '<br>');
	return $importe_fac_cli ;
}

### No se usa mas.
# sub getImporteComprobantesAplicados() {

    # my $object              = shift;
    # my $id_operacion        = shift;
    # my $id_preliquidacion   = shift;
    
    
 	# my $queryst = "";
 	# if ( $id_preliquidacion ){
 	    # $queryst.=" SELECT ipcab.id_operacion, ipcab.id_preliquidacion, ";
 	# }else{    
	    # $queryst.=" SELECT ipcab.id_operacion, ";
	# }    
    # $queryst.="	 sum (( CASE irt.t_comp WHEN 'N/C' THEN irt.unidades *(-1) ELSE irt.unidades END ) ) as importe_liquidado " ;
	# $queryst.=" FROM ";
	# $queryst.="  isa_recibos_tango  irt, ";
	# $queryst.="  isa_preliquidaciones_comprobantes ipc,  ";
	# $queryst.="  isa_preliquidaciones_cab ipcab ";
	# $queryst.=" WHERE 1 = 1 " ;
	# $queryst.="   AND irt.N_COMP            = ipc.nro_comp COLLATE Latin1_General_BIN ";
	# $queryst.="   AND irt.T_COMP            = ipc.tipo_comp COLLATE Latin1_General_BIN ";
	
	# $queryst.="   AND ipc.id_preliquidacion = ipcab.id_preliquidacion " ;
	# if ( $id_preliquidacion ){
	    # $queryst.="   AND ipcab.id_preliquidacion = " . $id_preliquidacion ;
	# }    
	# $queryst.="   AND ipcab.id_operacion = " . $id_operacion ;
	# if ( $id_preliquidacion ){
	    # $queryst.=" GROUP by ipcab.id_operacion, ipcab.id_preliquidacion ";
	# }else{
	    # $queryst.=" GROUP by ipcab.id_operacion ";
	# }    
	# $Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . '<br>');
	# my $queryimporte		= Std::Query->new($object->{'CONEXION'});
	# my $v_importe = $queryimporte->queryrecord($queryst);
	# my $importe_liq	= $v_importe->{'importe_liquidado'};
	
	# $Std::Config::debugging_digikol->ShowOnDebug('Importe Liquidado x operacion: ' . $importe_liq . '<br>');
	# return $importe_liq;
# }
	

### No se usa m�s
sub AplicoComprobantesIsa() {
	my $object		    = shift;
	my $tipo_comp       = shift;
	my $nro_comp        = shift;

    # Valido Datos
    if (! $tipo_comp or ! $nro_comp ) {
        return "Debe seleccionarse alg�n comprobante para aplicar <br>";
    } 

	#=========================================
	# Borro de la tabla de preliquidaciones detalle
	#=========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_preliquidaciones_comprobantes ( ";
	$txtconsulta .= "   id_preliquidacion, ";
	$txtconsulta .= "   tipo_comp, ";
	$txtconsulta .= "   nro_comp, ";
	$txtconsulta .= "   fecha_liquidado ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    " . $object->getProperty('id_preliquidacion') . ", "; 
	$txtconsulta .= "    '" . $tipo_comp					 	. "' , ";
	$txtconsulta .= "    '" . $nro_comp      			 	. "' , ";
	$txtconsulta .= "    " . 'getdate()'					 	. "  ";
	$txtconsulta .= " ) ";

	$query->ejecuta($txtconsulta);

	return;
}

### No se usa m�s
sub DesaplicoComprobantesIsa() {
	my $object		    = shift;
	my $tipo_comp       = shift;
	my $nro_comp        = shift;

    # Valido Datos
    if (! $tipo_comp or ! $nro_comp ) {
        return "Debe seleccionarse alg�n comprobante para desaplicar <br>";
    } 

	#=========================================
	# Borro de la tabla de preliquidaciones detalle
	#=========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "DELETE FROM isa_preliquidaciones_comprobantes ";
	$txtconsulta .= " WHERE";
	$txtconsulta .= "   id_preliquidacion =  " . $object->getProperty('id_preliquidacion') . " "; 
	$txtconsulta .= " AND tipo_comp = '" . $tipo_comp					 	. "' ";
	$txtconsulta .= " AND nro_comp  = '" . $nro_comp      			 	. "'  ";
	

	$query->ejecuta($txtconsulta);

	return;
}

sub getBotoneraPreLiquidacion() {
	my $object 				= shift;
	my $tipo 				= shift;
	my $id_preliquidacion	= shift;
	my $existenFacs			= shift;				  
	my $nro_pedido			= shift;

	my $existePED;
	##si ya recibo el nro_pedido es porque ya se que existe, sino lo voy a buscar
	if ($nro_pedido){
		$existePED = 'Y';
	}else{
		$existePED = $object->existePED();
	}
	

	my $txt_botonera="";

	$Std::Config::debugging_digikol->ShowOnDebug('Preliquidacion.pm --> **** getBotoneraPreliquidacion **** <br>');
	$Std::Config::debugging_digikol->ShowOnDebug('Preliquidacion.pm --> **** getBotoneraPreliquidacion. TIPO: ' . $tipo . ' <br>');

	### Seteo imagen para el boton Ver o Consultar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_view');
	
	### Seteo imagen para el boton Asociar facturara ISA
	#my $tagimgasociar = Std::HTMLObject->new();
	#$tagimgasociar->setproperty('tipo','img');
	#$tagimgasociar->setproperty('name','img_asociar');
	
	### Seteo imagen para el boton Agregar Ajuste
	my $tagimgaju = Std::HTMLObject->new();
	$tagimgaju->setproperty('tipo','img');
	$tagimgaju->setproperty('name','Ajustar');
	
	### Seteo imagen para el boton Visualizar preliquidaci�n final
	my $tagimgajuinhab = Std::HTMLObject->new();
	$tagimgajuinhab->setproperty('tipo','img');
	$tagimgajuinhab->setproperty('name','img_ajusteinhab');
	
	### Seteo imagen para el boton Imprimir
	#my $tagimgimprimir = Std::HTMLObject->new();
	#$tagimgimprimir->setproperty('tipo','img');
	#$tagimgimprimir->setproperty('name','img_imprimir');
	
	### Seteo imagen para el boton Copiar
	my $tagimgcopiar = Std::HTMLObject->new();
	$tagimgcopiar->setproperty('tipo','img');
	$tagimgcopiar->setproperty('name','img_copiar');
	
	### Seteo imagen para el boton Copiar inhabilitar
	my $tagimgcopiarinhab = Std::HTMLObject->new();
	$tagimgcopiarinhab->setproperty('tipo','img');
	$tagimgcopiarinhab->setproperty('name','img_copiarinhab');
	
	### Seteo imagen para el boton Visualizar preliquidaci�n final
	my $tagimgvisualpre = Std::HTMLObject->new();
	$tagimgvisualpre->setproperty('tipo','img');
	$tagimgvisualpre->setproperty('name','img_visualpre');
	
	### Seteo imagen para el boton Visualizar preliquidaci�n final
	my $tagimgvisualpreinhab = Std::HTMLObject->new();
	$tagimgvisualpreinhab->setproperty('tipo','img');
	$tagimgvisualpreinhab->setproperty('name','img_visualpreinhab');
	
	
	### Seteo imagen para el boton Cancelar Pedido de Venta
	my $tagimgpedcancel = Std::HTMLObject->new();
	$tagimgpedcancel->setproperty('tipo','img');
	$tagimgpedcancel->setproperty('name','img_pedcancel');
	
	### Seteo imagen para el boton Cancelar Pedido de Venta
	my $tagimgpedcancelinhab = Std::HTMLObject->new();
	$tagimgpedcancelinhab->setproperty('tipo','img');
	$tagimgpedcancelinhab->setproperty('name','img_pedcancelinhab');
	
	### Seteo imagen para el boton Eliminar
	my $tagimgeliminar = Std::HTMLObject->new();
	$tagimgeliminar->setproperty('tipo','img');
	$tagimgeliminar->setproperty('name','img_borrar');
	
	
	### Seteo imagen para el boton Eliminar Inhabilitado
	my $tagimgeliminarinhab	= Std::HTMLObject->new();
	$tagimgeliminarinhab->setproperty('tipo','img');
	$tagimgeliminarinhab->setproperty('name','img_borrar');
	$tagimgeliminarinhab->setproperty('alt','No se puede eliminar la preliquidacion');

	### Seteo imagen para el boton imprimir nd
	my $tagimprimond	= Std::HTMLObject->new();
	$tagimprimond->setproperty('tipo','img');
	$tagimprimond->setproperty('name','img_nd');
	$tagimprimond->setproperty('alt','Imprimir ND');

	### Seteo imagen para el boton imprimir nd inhab
	my $tagimprimondinhab	= Std::HTMLObject->new();
	$tagimprimondinhab->setproperty('tipo','img');
	$tagimprimondinhab->setproperty('name','img_nd');
	$tagimprimondinhab->setproperty('alt','');						   
	
	### Seteo imagen para el boton Vouchers
	my $tagimgvoucher	= Std::HTMLObject->new();
	$tagimgvoucher->setproperty('tipo','img');
	$tagimgvoucher->setproperty('name','img_voucher');
	
	### Seteo imagen para el boton Eliminar Inhabilitado
	my $tagimgvoucherinhab	= Std::HTMLObject->new();
	$tagimgvoucherinhab->setproperty('tipo','img');
	$tagimgvoucherinhab->setproperty('name','img_voucher');
	$tagimgvoucherinhab->setproperty('alt','No se pueden imprimir vouchers si no se genero el pedido');
	
	if ($tipo eq "GRANDE"){
		$tagimgview->setproperty('alt','Consulta de Preliquidaciones');
		#$tagimgasociar->setproperty('alt','Asociar factura');
		#$tagimgimprimir->setproperty('alt','Imprimir Preliquidacion');
		$tagimgvisualpre->setproperty('alt','Generar Liquidaci�n');
		$tagimgpedcancel->setproperty('alt', 'Cancelar Pedido de Venta');
		$tagimgeliminar->setproperty('alt','Borrar Preliquidacion');
		$tagimgvoucher->setproperty('alt','Imprimir Vouchers');
	}else{
		$tagimgview->setproperty('alt','Ver Preliquidacion');
		#$tagimgasociar->setproperty('alt','Asociar factura');
		#$tagimgimprimir->setproperty('alt','Imprimir Preliquidacion');
		$tagimgvisualpre->setproperty('alt','Generar Liquidaci�n');
		$tagimgpedcancel->setproperty('alt', 'Cancelar Pedido de Venta');
		$tagimgaju->setproperty('alt','Agregar Ajuste');
		$tagimgeliminar->setproperty('alt','Borrar Preliquidacion');
		$tagimgcopiar->setproperty('alt','Copiar Preliquidacion');
	}
	my $atributos=undef;
	if ($tipo eq "GRANDE")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgview->setproperty('src',$Std::Theme::botonconsultargde);
			#$tagimgasociar->setproperty('src',$Std::Theme::botonasociarfacturagde);
			#$tagimgimprimir->setproperty('src',$Std::Theme::botonimprimirgde);
			$tagimgvisualpre->setproperty('src',$Std::Theme::botongenerarpedidosgde);
			$tagimgpedcancel->setproperty('src', $Std::Theme::botoncancelarpedidosgde);
			$tagimgpedcancelinhab->setproperty('src', $Std::Theme::botoncancelarpedidosgdeinhab);
			$tagimgvisualpreinhab->setproperty('src',$Std::Theme::botongenerarpedidosgdeinhab);
			$tagimgeliminar->setproperty('src',$Std::Theme::botoneliminargde);
			$tagimgeliminarinhab->setproperty('src',$Std::Theme::botoneliminargdeinhab);
			$tagimgvoucher->setproperty('src',$Std::Theme::botonvouchergde);
			$tagimgvoucherinhab->setproperty('src',$Std::Theme::botonvouchergdeinhab);
			
			#$tagimgaju->setproperty('src',$Std::Theme::botonajustargde);
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgview->setproperty('src',$Std::Theme::botonconsultar);
			#$tagimgasociar->setproperty('src',$Std::Theme::botonasociarfactura);
			#$tagimgimprimir->setproperty('src',$Std::Theme::botonimprimirproforma);
			$tagimgvisualpre->setproperty('src',$Std::Theme::botongenerarpedidos);
			$tagimgvisualpreinhab->setproperty('src',$Std::Theme::botongenerarpedidosinhab);
			$tagimgpedcancel->setproperty('src', $Std::Theme::botoncancelarpedidos);
			$tagimgpedcancelinhab->setproperty('src', $Std::Theme::botoncancelarpedidosinhab);
			$tagimgaju->setproperty('src',$Std::Theme::botonajustar);
			$tagimgajuinhab->setproperty('src',$Std::Theme::botonajustarinhab);
			$tagimgeliminar->setproperty('src',$Std::Theme::botoneliminar);
			$tagimgeliminarinhab->setproperty('src',$Std::Theme::botoneliminarinhab);
			$tagimprimond->setproperty('src',$Std::Theme::botonimprimirnd);
			$tagimprimondinhab->setproperty('src',$Std::Theme::botonimprimirndinhab);
			$tagimgcopiar->setproperty('src',$Std::Theme::botonpreliquidar);
			$tagimgcopiarinhab->setproperty('src',$Std::Theme::botonpreliquidarinhab);
		}

	$tagimgview->setproperty('atributos',$atributos);
	#$tagimgasociar->setproperty('atributos',$atributos);
	#$tagimgimprimir->setproperty('atributos',$atributos);
	$tagimgvisualpre->setproperty('atributos',$atributos);
	$tagimgvisualpreinhab->setproperty('atributos',$atributos);
	$tagimgpedcancel->setproperty('atributos',$atributos);
	$tagimgpedcancelinhab->setproperty('atributos',$atributos);
	$tagimgaju->setproperty('atributos',$atributos);
	$tagimgeliminar->setproperty('atributos',$atributos);
	$tagimgeliminarinhab->setproperty('atributos',$atributos);
	$tagimgvoucher->setproperty('atributos',$atributos);
	$tagimgvoucherinhab->setproperty('atributos',$atributos);
	$tagimgcopiar->setproperty('atributos',$atributos);
	$tagimgcopiarinhab->setproperty('atributos',$atributos);
	$tagimprimond->setproperty('atributos',$atributos);
	$tagimprimondinhab->setproperty('atributos',$atributos);													 

	$txt_botonera.="<table width=\"60\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	# Armo celda de Visualizacion
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	if ($tipo eq "GRANDE")
		{$linktag->setproperty('href', $Ope::Config::cgiliscomprobantes );}
	else
		{$linktag->setproperty('href', $Ope::Config::cgiliscomprobantes. "?action=view&tipocomp=PL&nro=" . $object->getProperty('id_preliquidacion'));}
		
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

	# Armo celda de Ajuste


	if ( $tipo ne "GRANDE"){
	    # Armo celda de Ajuste
	    my $linkaju = Std::HTMLObject->new();
	    $linkaju->setproperty('tipo', 'link');
	    $linkaju->setproperty('name', 'linkaju');
	    $linkaju->setproperty('href', $Ope::Config::cgiliquidaroperacion. "?action=altaajuste&id_preliquidacion=" 
		                            . $object->getProperty('id_preliquidacion'));
		$linkaju->setproperty('content',$tagimgaju->gethtml());
		my $atributos=undef;
			
		 my $tagaju = Std::HTMLObject->new();
	    $tagaju->setproperty('tipo','celda');
	    $tagaju->setproperty('name','ajustar');
	    $tagaju->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	
		if  ( $existePED eq 'Y' )
			{$tagaju->setproperty('content',$tagimgajuinhab->gethtml());}
		else
			{$tagaju->setproperty('content',$linkaju->gethtml());}
		 my $atributos=undef;
	    $linkaju->setproperty('atributos',$atributos);
		$txt_botonera.=$tagaju->gethtml();

    }
	#Armo celda de Visualizacion para la IMPRESION
	#my $linkimprimir = Std::HTMLObject->new();
	#$linkimprimir->setproperty('tipo', 'link');
	#$linkimprimir->setproperty('name', 'linkimprimir');
	
	# if ($tipo eq "GRANDE")
		# {$linkimprimir->setproperty('href', $Ope::Config::cgiliscomprobantes . "?action=imprimir&tipocomp=PL&nro=" . $object->getProperty('id_preliquidacion'));}
	# else
		# {$linkimprimir->setproperty('href', $Ope::Config::cgiliscomprobantes . "?action=imprimir&tipocomp=PL&nro=" . $object->getProperty('id_preliquidacion'));}
			
	#$linkimprimir->setproperty('content',$tagimgimprimir->gethtml());
	#my $atributos=undef;
	#$linkimprimir->setproperty('atributos',$atributos);
	
	
	#my $tagimp = Std::HTMLObject->new();
	# $tagimp->setproperty('tipo','celda');
	# $tagimp->setproperty('name','imprimir');
	# $tagimp->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	# $tagimp->setproperty('content',$linkimprimir->gethtml());
	# my $atributos=undef;
	# $tagimp->setproperty('atributos',$atributos);
	# $txt_botonera.=$tagimp->gethtml();

	# Armo celda de copiar
	if ( $tipo ne "GRANDE")
	{
		my $linkcopiar = Std::HTMLObject->new();
		$linkcopiar->setproperty('tipo', 'link');
		$linkcopiar->setproperty('name', 'linkcopiar');
		$linkcopiar->setproperty('href', $Ope::Config::cgiliquidaroperacion. "?action=copiar&id_preliquidacion=" 
										. $object->getProperty('id_preliquidacion'));
		$linkcopiar->setproperty('content',$tagimgcopiar->gethtml());
		my $atributos=undef;
				
		my $tagcopiar = Std::HTMLObject->new();
		$tagcopiar->setproperty('tipo','celda');
		$tagcopiar->setproperty('name','copiar');
		$tagcopiar->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tagcopiar->setproperty('content',$linkcopiar->gethtml());
		my $atributos=undef;
		$linkcopiar->setproperty('atributos',$atributos);
		$txt_botonera.=$tagcopiar->gethtml();
	}
    
	# Armo celda de Generaci�n de pedidos
	my $linkvisualpre = Std::HTMLObject->new();
	$linkvisualpre->setproperty('tipo', 'link');
	$linkvisualpre->setproperty('name', 'linkvisualpre');
	$linkvisualpre->setproperty('href', $Ope::Config::cgigenerarpedidos . "?action=armar_liquidacion&tipocomp=PL&nro=" . $object->getProperty('id_preliquidacion'));
	$linkvisualpre->setproperty('content',$tagimgvisualpre->gethtml());
	my $atributos=undef;
	$linkvisualpre->setproperty('atributos',$atributos);
	
	my $tagvip = Std::HTMLObject->new();
	$tagvip->setproperty('tipo','celda');
	$tagvip->setproperty('name','visualpre');
	$tagvip->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	
	if  ( $existePED eq 'Y')
		{$tagvip->setproperty('content',$tagimgvisualpreinhab->gethtml());}
	else

		{$tagvip->setproperty('content',$linkvisualpre->gethtml());}
		

	my $atributos=undef;
	$tagvip->setproperty('atributos',$atributos);
	$txt_botonera.=$tagvip->gethtml();
	
	
	# Armo celda de Cancelaci�n pedidos
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkcancel');
	$linktag->setproperty('href', $Ope::Config::cgigenerarpedidos . "?action=cancelar_pedido&tipocomp=PL&nro=" . $object->getProperty('id_preliquidacion'));
	$linktag->setproperty('content',$tagimgpedcancel->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','cancelar');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	
	if  ( $existePED eq 'Y')
		{
			if ($nro_pedido eq ''){
				$nro_pedido	= $object->getNroPedido();
			}

			if ($existenFacs eq ''){
				my $obj_ped		= Tango::PED->new( $object->{'CONEXION'}, $object->getProperty('id_sucursal'), $nro_pedido);
				$existenFacs 	= $obj_ped->existenFACTs();
			}
			
			if ( $existenFacs eq 'Y' ) 
			{
				$tag->setproperty('content', $tagimgpedcancelinhab->gethtml());
			}else{		
				$tag->setproperty('content',$linktag->gethtml());
			}
		}	
	else
		{$tag->setproperty('content', $tagimgpedcancelinhab->gethtml());}

	##$tag->setproperty('content',$linktag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	# Armo celda de Visualizacion para la ELIMINACION
	my $linkeliminar = Std::HTMLObject->new();
	$linkeliminar->setproperty('tipo', 'link');
	$linkeliminar->setproperty('name', 'linkeliminar');
	$linkeliminar->setproperty('href', "javascript:confirmaurl('�Confirma Borrar la preliquidaci�n " . $object->getProperty('id_preliquidacion') . "?' ,'" .  $Ope::Config::cgiliquidaroperacion. "?action=eliminar&id_preliquidacion=" . $object->getProperty('id_preliquidacion'). "');");
	$linkeliminar->setproperty('content',$tagimgeliminar->gethtml());
	my $atributos=undef;
	$linkeliminar->setproperty('atributos',$atributos);
	
	
	my $tagborra = Std::HTMLObject->new();
	$tagborra->setproperty('tipo','celda');
	$tagborra->setproperty('name','Borrar');
	$tagborra->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	## Verifico que la preliquidacion no tenga items para poder ser borrada
	my $query		= Std::Query->new( $object->{'CONEXION'});
	my $prel_tiene_items = $query->queryrecord( " SELECT distinct 'Y' as tiene FROM isa_preliquidaciones_det " 
														." WHERE id_preliquidacion = " . $object->getProperty('id_preliquidacion')
														. " UNION select distinct 'Y' as tiene from isa_preliquidaciones_aju  "
														. " WHERE id_preliquidacion = " . $object->getProperty('id_preliquidacion')	);
	$Std::Config::debugging_digikol->ShowOnDebug('Tiene Items : ' . $prel_tiene_items->{'tiene'} . '  <br>');    
	 
	if  ( $prel_tiene_items->{'tiene'} eq 'Y' )
		{$tagborra->setproperty('content',$tagimgeliminarinhab->gethtml());}
	else		{
		$tagborra->setproperty('content',$linkeliminar->gethtml());
	}
		

	my $atributos=undef;
	$tagborra->setproperty('atributos',$atributos);
	$txt_botonera.=$tagborra->gethtml();
	
	# Armo celda de Imprimir Vouchers
	my $linkvoucher = Std::HTMLObject->new();
	$linkvoucher->setproperty('tipo', 'link');
	$linkvoucher->setproperty('name', 'linkvoucher');
	
	if ($tipo eq "GRANDE") {
		## Verifico que la preliquidacion tenga un pedido de venta generado
		if  ( $existePED eq 'Y') {
				$Std::Config::debugging_digikol->ShowOnDebug('Tiene pedido!!  <br>');    
				$linkvoucher->setproperty('href', $Ope::Config::cgiliquidaroperacion . "?action=view_pedido&tipocomp=PL&id_preliquidacion=" . $object->getProperty('id_preliquidacion'));	
		} else {
				$linkvoucher->setproperty('href', $Ope::Config::cgiliquidaroperacion . "?action=view_items_vouchers&tipocomp=PL&id_preliquidacion=" . $object->getProperty('id_preliquidacion'));	
		}		
		$linkvoucher->setproperty('content',$tagimgvoucher->gethtml());
		my $atributos=undef;
		$linkvoucher->setproperty('atributos',$atributos);
		
		my $tagvoucher = Std::HTMLObject->new();
		$tagvoucher->setproperty('tipo','celda');
		$tagvoucher->setproperty('name','Voucher');
		$tagvoucher->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		## Verifico que la preliquidacion tenga items para poder imprimir los vouchers
		my $query		= Std::Query->new( $object->{'CONEXION'});
		my $prel_tiene_items = $query->queryrecord( " SELECT distinct 'Y' as tiene FROM isa_preliquidaciones_det " 
														." WHERE id_preliquidacion = " . $object->getProperty('id_preliquidacion')
														. " UNION select distinct 'Y' as tiene from isa_preliquidaciones_aju  "
														. " WHERE id_preliquidacion = " . $object->getProperty('id_preliquidacion')	);
		$Std::Config::debugging_digikol->ShowOnDebug('Tiene Items : ' . $prel_tiene_items->{'tiene'} . '  <br>');    
	 
		if  ( $prel_tiene_items->{'tiene'} eq 'Y' )
			{#Me fijo si tiene ordenes de compra para ver que bot�n de PDF mostrar. LFS
				if  ( $existePED eq 'Y') {
					$tagvoucher->setproperty('content',$linkvoucher->gethtml());
				}else {
					$tagvoucher->setproperty('content',$tagimgvoucherinhab->gethtml());
				}
			}
		else
			{$tagvoucher->setproperty('content',$tagimgvoucherinhab->gethtml());}
	
		my $atributos=undef;
		$tagvoucher->setproperty('atributos',$atributos);
		$txt_botonera.=$tagvoucher->gethtml();
	}else{
	
	
		my $prel_tiene_facturas = $query->queryrecord( " SELECT distinct 'Y' as tiene FROM isa_preliquidaciones_comprobantes " 
														." WHERE id_preliquidacion = " . $object->getProperty('id_preliquidacion') );
		$Std::Config::debugging_digikol->ShowOnDebug('Tiene Facturas ISA : ' . $prel_tiene_facturas->{'tiene'} . '  <br>');    
	 
		
			

	 
	
		if ($object->getProperty('id_sucursal') eq '7' or $object->getProperty('id_sucursal') eq '8'){
		
			##my $tagnd = Std::HTMLObject->new();
			##$tagnd->setproperty('tipo','link');
			##$tagnd->setproperty('name','linknd');
			##$tagnd->setproperty('href', "ope_impresion_nd.cgi?action=view_pedido&tipocomp=PL&id_preliquidacion=" . $object->getProperty('id_preliquidacion'));	
			##$tagnd->setproperty('content',$tagimprimond->gethtml());
			##
			##my $atributos=undef;
			##$atributos->{'target'}='_blank';
			##$tagnd->setproperty('atributos',$atributos);
			##$txt_botonera.= $tagnd->gethtml();
			
			
			# Armo celda de Visualizacion
			
			my $cliente_imprime_nd = $query->queryrecord( " SELECT distinct 'Y' as tiene FROM nav_excepciones_clientes_nd " 
														." WHERE id_cliente = " . $object->getProperty('id_cliente')." 
														and id_sucursal = " . $object->getProperty('id_sucursal')."  "
																															);
			$Std::Config::debugging_digikol->ShowOnDebug('cliente_imprime_nd : ' . $cliente_imprime_nd->{'tiene'} . '  <br>');    
			
			if ($existenFacs eq 'Y' and $cliente_imprime_nd->{'tiene'} ne 'Y' ) {
				my $linktag = Std::HTMLObject->new();
				$linktag->setproperty('tipo', 'link');
				$linktag->setproperty('name', 'linknd');
				$linktag->setproperty('href', "ope_impresion_nd.cgi?action=view_pedido&tipocomp=PL&id_preliquidacion=" . $object->getProperty('id_preliquidacion'));	
				$linktag->setproperty('content',$tagimprimond->gethtml());
				my $atributos=undef;
				$atributos->{'target'}='_blank';
				$linktag->setproperty('atributos',$atributos);
			
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','Imprimo Nd');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$linktag->gethtml());
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$txt_botonera.=$tag->gethtml();
			
			} else {
				
				my $linktag = Std::HTMLObject->new();
				$linktag->setproperty('tipo', 'celda');
				$linktag->setproperty('name', 'linknd');
				$linktag->setproperty('content',$tagimprimondinhab->gethtml());
				my $atributos=undef;
				$linktag->setproperty('atributos',$atributos);
			
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','Imprimo Nd');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$linktag->gethtml());
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$txt_botonera.=$tag->gethtml();				
				
				
			}
		
		}
	}
	
	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

sub existePED() 
{
	my $object			= shift;
	my $nro_linea		= shift;

		
	my $query      	= Std::Query->new( $object->{'CONEXION'} );
	my $queryst      = " SELECT  distinct 'Y' as pedido ";
	$queryst  		.= " FROM   isa_liquidaciones il";
	$queryst  		.= " WHERE  il.id_preliquidacion		= '" . $object->getProperty('id_preliquidacion') . "' ";  
	$queryst  		.= " AND    il.nro_pedido is not null ";
	$Std::Config::debugging_digikol->ShowOnDebug('Liquidacion : ' . $queryst  . ' <br>');		
	my $query_rec 		= $query->queryrecord($queryst);
	my $existe          = $query_rec->{'pedido'} ;
	my $nro_pedido		= "";
	my $obj_ped;
	
	## Si existe el Pedido igual valido que dicho pedido no haya sido cancelado.
	
	if ( $existe eq 'Y')
	{
		$nro_pedido = $object->getNroPedido();
		$Std::Config::debugging_digikol->ShowOnDebug('Pedido : ' . $nro_pedido  . ' <br>');
		$Std::Config::debugging_digikol->ShowOnDebug('Sucursal del pedido : ' . $object->getProperty('id_sucursal')  . ' <br>');
		$obj_ped	= Tango::PED->new($object->{'CONEXION'}, $object->getProperty('id_sucursal'),  $nro_pedido);
		if ( $obj_ped->cancelado() eq 'Y')
		{
			$existe = 'N';
		}	
	}
	
	return $existe;
}
#--------------------------------------------------------------------------------------------------------------------
# Function: getNroPedido
# Par�metros: 
#		Object: 	Objeto Preliquidacion
#
# Descripci�n: Devuelve el n�mero de pedido de venta de la preliquidacion dada
# Creada por MMQ.
#--------------------------------------------------------------------------------------------------------------------
sub getNroPedido() {
	my $object			= shift;
		
	my $query      	= Std::Query->new( $object->{'CONEXION'} );
	my $queryst      = " SELECT  distinct nro_pedido ";
	$queryst  		.= " FROM   isa_liquidaciones il";
	$queryst  		.= " WHERE  il.id_preliquidacion		= '" . $object->getProperty('id_preliquidacion') . "' ";  
	
	my $query_rec 	= $query->queryrecord($queryst);
	my $nro_pedido  = $query_rec->{'nro_pedido'} ; 
	$Std::Config::debugging_digikol->ShowOnDebug('nro pedido en isa_liquidaciones : ' . $nro_pedido  . ' <br>');	
	return $nro_pedido;
}
sub getBotoneraPreliqItem() {
    my $object 	    	= shift;
	my $tipo 	    	= shift;
	my $parada      	= shift;
    my $linea      		 = shift;
    my $id_item     	= shift;
	my $id_sucursal_item	= shift;
    my $tcomp       	= shift;
    my $ncomp       	= shift;
    
    
    $Std::Config::debugging_digikol->ShowOnDebug('Item en botonera .......: ' . $id_item . '<br>');

	my $txt_botonera="";

	my $tagimgdesaplicar	= Std::HTMLObject->new();
	$tagimgdesaplicar->setproperty('tipo','img');
	$tagimgdesaplicar->setproperty('name','img_desaplicar');
	$tagimgdesaplicar->setproperty('alt','Desaplicar');

		
	my $atributos=undef;

	if ($tipo eq "GRANDE")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgdesaplicar->setproperty('src',$Std::Theme::botoneliminargde);
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgdesaplicar->setproperty('src',$Std::Theme::botoneliminar);
		}

	$tagimgdesaplicar->setproperty('atributos',$atributos);
	
	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

    my $string_ref = $Ope::Config::cgiliquidaroperacion . "?action=desaplicar&id_preliquidacion=" . $object->getProperty('id_preliquidacion') . 
	                 "&tipo_item=" . $tipo . "&parada=" . $parada . "&linea=" . $linea . 
					 "&id_item=" . $id_item . "&id_sucursal_item="     . $id_sucursal_item . "&tcomp="     . $tcomp . "&ncomp=" . $ncomp;
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkdesaplicar');
	$linktag->setproperty('href', "javascript:confirmaurl('�Confirma la borrar el item de la preliquidacion " . 
	    $object->getProperty('id_preliquidacion') . "?' ,'" . $string_ref .  "');");
	$linktag->setproperty('content',$tagimgdesaplicar->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);
		
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','desaplicar');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content',$linktag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();
			
	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

sub armoListadoExcel {
    my $object          = shift;
	
	my $txt_listado="";
	my $tindice="";
	my $fondo="";
	my $x_ref = "";
	my $sep_campo		= "\t";
	my $sep_registro	= "\n";

   	my $cotizacion = 0;
	if ( $object->getProperty('cotizacion') ){
		$cotizacion = $object->getProperty('cotizacion');
	 }
   	
	$txt_listado .= armoEncabezadoExcel($sep_campo, $sep_registro);
	$txt_listado.= $sep_registro;
	$txt_listado	.= $object->getProperty('desc_cliente')                 . $sep_campo;
	$txt_listado	.= $object->getProperty('id_preliquidacion')            . $sep_campo;
	$txt_listado	.= " " . $object->getProperty('fecha_preliquidacion')    . $sep_campo;
	$txt_listado	.= $object->getProperty('nro_ext_operacion')            . $sep_campo;
	$txt_listado	.= $cotizacion            . $sep_campo;
	
	
	##########################################################################
	# Con el dato del puerto, obtengo todos los puertos y sus fechas de salida
	
	my $operacion	= Ope::Operacion->new($object->{'CONEXION'},$object->getProperty('id_operacion'));
	
	(my $arreglopuertos, my $cantpuertos, my $txt_errores ) = $operacion->GetDatosPuertosOperacion();
	
	if ( !$txt_errores ) {
	    $txt_listado.= $sep_registro;		
	    $txt_listado.= $sep_registro;
	    
	    $txt_listado	.= "Parada"                 . $sep_campo;
	    $txt_listado	.= "Fecha Salida Real"      . $sep_campo;
	    $txt_listado    .= $sep_registro;
	    
	    for (my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
	    {

	 	    $txt_listado	.= $arreglopuertos->[$x_puertos]{'puerto'}      . $sep_campo;
	 	    $txt_listado	.= " " . $arreglopuertos->[$x_puertos]{'salida_real'} . $sep_campo;
 	    	$txt_listado    .= $sep_registro;		


         }
	}
	
	
	$txt_listado.= $sep_registro;		
	$txt_listado.= $sep_registro;
	$txt_listado .= armoTituloDetalleExcel($sep_campo);
	$txt_listado.= $sep_registro;
	
	
	my $queryst="";

	$queryst.="SELECT ";
	$queryst.=" ipd.id_preliquidacion, ";
	$queryst.=" ipc.id_operacion, ";
	$queryst.=" ipd.parada, ";
	$queryst.=" ipd.id_item, ";
	$queryst.=" ipd.id_sucursal_item, ";
	$queryst.=" ii.descripcion as desc_item , ";
	$queryst.=" sum(ipd.importe_liq) as importe_x_item, ";
	$queryst.=" sum(ipd.bonif_liq)   as bonif_x_item";
	$queryst.=" FROM isa_preliquidaciones_cab ipc, isa_preliquidaciones_det ipd, isa_items ii " ;
	$queryst.=" WHERE ipd.id_preliquidacion   = " . $object->getProperty('id_preliquidacion');
	$queryst.=" AND   ipd.id_preliquidacion   = ipc.id_preliquidacion " ;
	$queryst.=" AND   ipd.id_item   		  = ii.id_item " ;
	$queryst.=" AND   ipd.id_sucursal_item   = ii.id_sucursal " ;
	$queryst.=" GROUP BY ipc.id_operacion, ipd.parada, ipd.id_preliquidacion, ipd.id_item, ii.descripcion" ;
	$queryst.=" UNION ";
	$queryst.="SELECT ";
	$queryst.=" ipa.id_preliquidacion, ";
	$queryst.=" ipc.id_operacion, ";
	$queryst.=" '' parada, ";
	$queryst.=" ipa.id_item, ";
	$queryst.=" ipa.id_sucursal as id_sucursal_item, ";
	$queryst.=" ii.descripcion as desc_item , ";
	$queryst.=" sum(ipa.importe) as importe_x_item, ";
	$queryst.=" 0  as bonif_x_item";
	$queryst.=" FROM isa_preliquidaciones_cab ipc, isa_preliquidaciones_aju ipa, isa_items ii " ;
	$queryst.=" WHERE ipa.id_preliquidacion   = " . $object->getProperty('id_preliquidacion');
	$queryst.=" AND   ipa.id_preliquidacion   = ipc.id_preliquidacion " ;
	$queryst.=" AND   ipa.id_item             = ii.id_item " ;
	$queryst.=" AND   ipc.id_sucursal         = ii.id_sucursal " ;
	$queryst.=" GROUP BY ipc.id_operacion, ipa.id_preliquidacion, ipa.id_item, ii.descripcion" ;
	
	my $queryitemsliquidacion		= Std::Query->new($object->{'CONEXION'});
	$queryitemsliquidacion->querymultiple($queryst);
	my $arregloitemsliquidacion	= $queryitemsliquidacion->getfilas();
	my $cantitemsliquidacion   	= $queryitemsliquidacion->getcantfilas();

    my $tot_importe_liq	= 0;
    my $tot_bonif_liq	= 0;

    for (my $x_itemsliq=0; $x_itemsliq<$cantitemsliquidacion; $x_itemsliq++)
	 { 	
		
        # Tengo que traer la descripci�n del item desde la oc de tango
#        my $obj_oc	= Tango::OC->new( $object->{'CONEXION'},$arregloitemsliquidacion->[$x_itemsliq]{'id_oc_tango'} );
#        my $renglon = $obj_oc->GetDatosLineaOC($arregloitemsliquidacion->[$x_itemsliq]{'id_linea_oc_tango'});
#
        my $obj_articulo = Ope::Articulo->new($object->{'CONEXION'}, 
								$arregloitemsliquidacion->[$x_itemsliq]{'id_sucursal_item'}	,
								$arregloitemsliquidacion->[$x_itemsliq]{'id_item'});
	    $obj_articulo->getCodTango();

#
        #==== Acumulo Totalizadores
		$tot_importe_liq    += $arregloitemsliquidacion->[$x_itemsliq]{'importe_x_item'};
		$tot_bonif_liq      += $arregloitemsliquidacion->[$x_itemsliq]{'bonif_x_item'};

        # Seteo Obj Operacion Vacio, seteo el id_operacion y
        # utilizo la funcion para obtener los datos de la parada
        my $ope_aux = Ope::Operacion->new($object->{'CONEXION'});
        $ope_aux->setProperty('id_operacion', $arregloitemsliquidacion->[$x_itemsliq]{'id_operacion'});                    
        my $parada_rec = $ope_aux->GetDatosParada('', $arregloitemsliquidacion->[$x_itemsliq]{'parada'});
		$txt_listado	.= $parada_rec->{'desc_puerto'}                  . $sep_campo;
		
		$txt_listado	.= $obj_articulo->getProperty('cod_tango')                  . $sep_campo;
		$txt_listado	.= $arregloitemsliquidacion->[$x_itemsliq]{'desc_item'}     . $sep_campo;
		$txt_listado	.= $arregloitemsliquidacion->[$x_itemsliq]{'importe_x_item'}   . $sep_campo;
        $txt_listado	.= $arregloitemsliquidacion->[$x_itemsliq]{'bonif_x_item'}     . $sep_campo;
		$txt_listado	.= $sep_registro;
	}
   $txt_listado	.= $sep_registro;	
   $txt_listado	.= 'TOTAL PRELIQUIDACION '           . $sep_campo;
   $txt_listado	    .= ' '           . $sep_campo;
   $txt_listado	    .= ' '           . $sep_campo;
   $txt_listado	    .= $tot_importe_liq         . $sep_campo;
   $txt_listado	    .= $tot_bonif_liq           . $sep_campo;
   return $txt_listado;	
}


sub armoEncabezadoExcel {
	my $p_sep_campo     =    shift;
	my $p_sep_registro  =    shift;

	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	$txt_encabezado .= "Content-Disposition: attachment;filename=preliquidacion.xls\n\n";

    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= "PRELIQUIDACION"	        . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= "Cliente"	            . $p_sep_campo ;
	$txt_encabezado .= "Nro Preliquidacion"	    . $p_sep_campo ;
	$txt_encabezado .= "Fecha Preliquidacion"	. $p_sep_campo ;
	$txt_encabezado .= "Operacion"	        	. $p_sep_campo ;
	$txt_encabezado .= "Cotizacion"	        	. $p_sep_campo ;

	return $txt_encabezado;		
}

sub armoTituloDetalleExcel {
	my $p_sep_campo = shift;

	my $txt_titulo = "";
	
	$txt_titulo .= "Parada"	            . $p_sep_campo ;
	$txt_titulo .= "CodItem"	            . $p_sep_campo ;
	$txt_titulo .= "Descripci�n"	        . $p_sep_campo ;
	$txt_titulo .= "Importe"    	       	. $p_sep_campo ;
	$txt_titulo .= "Bonificacion" 	       	. $p_sep_campo ;

	return $txt_titulo;		
}

sub BorroPreliquidacion()
{
	my $object	= shift;
	
	my $query		= Std::Query->new( $object->{'CONEXION'});
	my $prel_tiene_items = $query->queryrecord( " SELECT distinct 'Y' as tiene FROM isa_preliquidaciones_det " 
														." WHERE id_preliquidacion = " . $object->getProperty('id_preliquidacion')
														. " UNION select distinct 'Y' as tiene from isa_preliquidaciones_aju  "
														. " WHERE id_preliquidacion = " . $object->getProperty('id_preliquidacion')	);
	$Std::Config::debugging_digikol->ShowOnDebug('Tiene Items : ' . $prel_tiene_items->{'tiene'} . '  <br>');    
	 
	if  ( $prel_tiene_items->{'tiene'} eq 'Y' ){
		return "Tiene items la preliquidacion ";
	}	
	
	my $txtconsulta .= " DELETE FROM isa_preliquidaciones_cab ";
	   $txtconsulta .= "  WHERE id_preliquidacion = " . $object->getProperty('id_preliquidacion') ;
	   
    
    $Std::Config::debugging_digikol->ShowOnDebug('txtconsulta -> ' . $txtconsulta . "<br> ");                
	$query->ejecuta($txtconsulta);

	return;
}
	
1;
