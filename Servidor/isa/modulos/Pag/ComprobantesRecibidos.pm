#!/usr/bin/perl 
##############################################################################
# Nombre Clase: 	ComprobantesRecibidos
# Ubicación:		Pag
# Descripción: 		Administra Comprobantes Recibidos
#
# Version:				1.00
# Fecha de Release:		29-11-2016
# Autor:				Martha Quinteros
##############################################################################
package Pag::ComprobantesRecibidos;
use strict;

use Std::Fecha;
use Std::Hora;
use Date::Simple('date','today','ymd');
use PDF::API2;
use PDF::Table;
use Number::Format;
# mm = 25.4 / 72 (postscript points per inch)
use constant mm => 25.4 / 72;
use Ope::Config;
my $curr_page_num=1;

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_sucursal		= shift;


	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( !$id_sucursal ) 
		{ $object->inicializoComprobantesRecibidos();}

	return $object;
}

sub getDatosComprobantesRecibidos {
	my $object      	= shift;
	my $id_sucursal		= shift;
	my $id_propuesta 	= shift;

	my $fechaaux = Std::Fecha->new();
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT id_sucursal, ";
	$queryst.= " t_comp, n_comp, cod_provee, ";
	$queryst.= $fechaaux->getSqlServerSelect('fecha_recibido', 'fecha_recibido') . " ";
	$queryst.=" FROM isa_comprobantes_cpa_recibidos ";
	$queryst.=" WHERE id_sucursal = " . $id_sucursal . " ";

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_sucursal', 	  	$query_rec->{'id_sucursal'} );
	$object->setProperty('t_comp', 				$query_rec->{'t_comp'} );
	$object->setProperty('n_comp', 				$query_rec->{'n_comp'} );
	$object->setProperty('cod_provee', 	  		$query_rec->{'cod_provee'} );
	$object->setProperty('fecha_recibido', 		$query_rec->{'fecha_recibido'} );
	$object->setProperty('usuario_recep', 	  	$query_rec->{'usuario_recep'} );
	
	

	return 1;
}

sub inicializoComprobantesRecibidos{
	my $object = shift;

	$object->setProperty('id_propuesta',   			'');
	$object->setProperty('id_sucursal', 	  		'');
	$object->setProperty('fecha_pago_estimada', 	'');
	$object->setProperty('fecha_creacion', 			'');
	$object->setProperty('fecha_modificacion',		'');
	$object->setProperty('id_usuario', 	  			'');
	$object->setProperty('estado', 	  				'');
	$object->setProperty('habilitada',  			'');
	
	$object->setProperty('CANTLINES',   0 ); 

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

sub insert {
	
	my $object = shift; 

		
	my $result 			= "";
		
	
	$Std::Config::debugging_digikol->ShowOnDebug('Begin transaccion Comprobantes Recibidos <br>');
	my $query	= Std::Query->new($object->{'CONEXION'});		
	$query->inittran(); 
	
	#  INSERT 
	$Std::Config::debugging_digikol->ShowOnDebug('Comprobantes Recibidos: Inserto registro ....<br>' );
	 
	$result = $object->graboComprobantesCPArecibidos();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló insert .....<br>');
		$query->rollbacktran(); 
		return ( $result );
	}
	
	
	$query->committran(); 
	##$query->rollbacktran(); 

	return ($result);	
	
	
}	

sub deleteComprobantesCPAImputados {

	my $object	= shift;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Begin transaccion Depura tabla comprobantes recibidos <br>');
	my $query	= Std::Query->new($object->{'CONEXION'});		
	$query->inittran(); 
	
	my $result = "";
	
	
	my $txtconsulta 	= " DELETE  isa_comprobantes_cpa_recibidos ";
	$txtconsulta   	   .= "		WHERE EXISTS ( SELECT 1 FROM isa_comprobantes_cpa_tango ct
										WHERE isa_comprobantes_cpa_recibidos.cod_provee = ct.COD_PROVEE COLLATE Latin1_General_BIN 
									AND isa_comprobantes_cpa_recibidos.t_comp = ct.T_COMP COLLATE Latin1_General_BIN 
									AND isa_comprobantes_cpa_recibidos.n_comp = ct.N_COMP COLLATE Latin1_General_BIN 
									AND (ct.ESTADO <> 'PEN' AND ct.ESTADO <> 'CTA') ) ";
	
	

	$Std::Config::debugging_digikol->ShowOnDebug('query : ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	if ($result) 
	{
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló depuracion en tabla de comprobantes recibidos.....<br>');
		$query->rollbacktran(); 
		return ($result );
	}	
	
	$query->committran(); 
	##$query->rollbacktran(); 

	return ($result);	
}

sub deleteReglon { 

	my $object		= shift;
	my $t_comp		= shift;
	my $n_comp		= shift;
	my $cod_provee	= shift;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Begin transaccion Propuesta Delete <br>');
	my $query	= Std::Query->new($object->{'CONEXION'});		
	$query->inittran(); 
	my $result = $object->deleteRenglonPropuesta( $t_comp, $n_comp, $cod_provee);
	if ($result) 
	{
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló borro renglones.....<br>');
		$query->rollbacktran(); 
		return ($result );
	}	
	
	my $txtconsulta = "";
	$txtconsulta .= " UPDATE isa_propuesta_pagos_cab  ";
	$txtconsulta .= "   SET fecha_modificacion 	= getdate() ";
	$txtconsulta .= " WHERE 1=1 ";
	$txtconsulta .= " AND id_propuesta = " 	. $object->getProperty('id_propuesta') 		. " ";	
	   
	$Std::Config::debugging_digikol->ShowOnDebug('Propuesta:update cabecera: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	if ($result) 
	{
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló update cabecera ..<br>');
		$query->rollbacktran(); 
		return ($result );
	}	
	
	$query->committran(); 
	##$query->rollbacktran(); 

	return ($result);	
	
	
} 

sub getTablaComprobantesRecibidos {

	my $object		= shift;
	my $salida		= shift;
	
	my $query      	= Std::Query->new( $object->{'CONEXION'} );
	my $fechaaux 	= Std::Fecha->new();
	my $queryst		= "";
	
	
	$queryst.=" SELECT cr.id_sucursal, cr.t_comp, cr.n_comp, ";
	$queryst.=" UNIDADES, cr.usuario_recep, ";
	$queryst.= $fechaaux->getSqlServerSelect('fecha_recibido', 'fecha_recibido') . ", ";
	$queryst.= $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.=" p.nom_provee ";
	$queryst.=" FROM isa_comprobantes_cpa_recibidos cr, isa_comprobantes_cpa_tango ic, isa_proveedores_tango p ";
	$queryst.=" WHERE 1=1 ";
	$queryst.="   AND cr.COD_PROVEE 	= ic.cod_provee COLLATE latin1_general_bin ";
	$queryst.="   AND cr.N_COMP 		= ic.n_comp COLLATE latin1_general_bin ";
	$queryst.="   AND cr.T_COMP 		= ic.t_comp COLLATE latin1_general_bin ";
	$queryst.="   AND ( ic.ESTADO = 'CTA' OR ic.ESTADO = 'PEN' )";
	$queryst.="   AND ic.COD_PROVEE 	= p.COD_PROVEE ";
	$queryst.=" ORDER BY cr.COD_PROVEE ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('COMPROBANTESRECIBIDOS.PM --> Comprobantes recibidos : ' . $queryst . " --- "  . '<br>');
	my $querycomp		= Std::Query->new($object->{'CONEXION'});
	$querycomp->querymultiple($queryst);
	my $arreglocomps	= $querycomp->getfilas();
	my $cantcomps   	= $querycomp->getcantfilas();
	my $listado_html	="";
	
	if (!$salida)
	{
		$listado_html .= "<table border=\"1\" cellpadding=\"0\" cellspacing=\"0\" width=\"95%\">\n";
		$listado_html .= "   <tr>\n";
	
		#==== Header de la Columna Tipo Comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nom_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Proveedor');
		my $atributos=undef;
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
		
	
		#==== Header de la Columna Fecha Emisión
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_emis');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha Emisión');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna  Unidades
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_total');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Importe en USD');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Fecha Recibido
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_recib');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha Recibido');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
			
		
		#==== Header de la Columna Usuario recepción
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_recib');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Usuario Recepción');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		$listado_html .= "   </tr>\n";
		 
	}	

	my $arreglo_listado;
	
	for (my $x_comp=0; $x_comp<$cantcomps; $x_comp++)
	{
	
		if (!$salida)
		{
			$listado_html .= "   <tr>\n";
	    
			#==== Detalle de la Columna Proveedor
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','provee_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'nom_provee'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna T_COMP
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tcomp_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'t_comp'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna N_COMP
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','ncomp_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'n_comp'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
					
			#==== Detalle de la Columna Fecha Emision
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fecha_emision_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'FECHA_EMIS'});
			my $atributos=undef;
			$atributos->{'width'}='80';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();	
			
			#==== Detalle de la Columna Unidades
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','unidades_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'UNIDADES'});
			my $atributos=undef;
			$atributos->{'width'}='80';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();	
			
			#==== Detalle de la Columna Fecha recibido
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fecha_recibido_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'fecha_recibido'});
			my $atributos=undef;
			$atributos->{'width'}='80';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();	
			
			#==== Detalle de la Columna usuario
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','usuario_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'usuario_recep'});
			my $atributos=undef;
			$atributos->{'width'}='80';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();	
			
			$listado_html .= "   </tr>\n";
		} else {
			## salida excel
			$arreglo_listado->[$x_comp]{'nom_provee'}		= $arreglocomps->[$x_comp]{'nom_provee'};
			$arreglo_listado->[$x_comp]{'t_comp'}			= $arreglocomps->[$x_comp]{'t_comp'};
			$arreglo_listado->[$x_comp]{'n_comp'}			= $arreglocomps->[$x_comp]{'n_comp'};
			$arreglo_listado->[$x_comp]{'fecha_emis'}		= $arreglocomps->[$x_comp]{'FECHA_EMIS'};
			$arreglo_listado->[$x_comp]{'unidades'}			= $arreglocomps->[$x_comp]{'UNIDADES'};
			$arreglo_listado->[$x_comp]{'fecha_recibido'}	= $arreglocomps->[$x_comp]{'fecha_recibido'};
			$arreglo_listado->[$x_comp]{'usuario_recep'}	= $arreglocomps->[$x_comp]{'usuario_recep'};
				
		}	
			
	} ## fin de los comprobantes
	
	if (!$salida)
	{
	
		## Imprimo ultima línea
		$listado_html .= "<tr>\n";
		## Imprimo linea totalizadora del proveedor
		
		#==== Header de la Columna Cliente
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_proveedor' . $cantcomps);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		#==== Header de la Columna Relleno
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','relleno_' . $cantcomps);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content', '');
		my $atributos=undef;
		$atributos->{'colspan'}='2';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
										
			
		#==== Header de la Columna Relleno
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','relleno1_' . $cantcomps);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content', '');
		my $atributos=undef;
		$atributos->{'colspan'}='2';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Relleno
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','relleno2_' . $cantcomps);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content', '');
		my $atributos=undef;
		$atributos->{'colspan'}='2';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		$listado_html .= "   </tr>\n";
		
		$listado_html .= "</table>\n";	
	} else {
	
		$listado_html = imprimoListadoRecibidosExcel($arreglo_listado, $cantcomps);
	}	
	
	return $listado_html;


}


sub imprimoListadoRecibidosExcel
{

	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $file_name = "CompCPArecibidos" .  $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  Genero archivo excel..... ' . $cantoperaciones .  '<br>');
	
	
	# Creo el Archivo Excel  
	# Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
	$worksheet->set_column(0, 0, 90);
	$worksheet->set_column(1, 1, 15);
	$worksheet->set_column(2, 4, 25);
	$worksheet->set_column(3, 4, 25);
	$worksheet->set_column(4, 4, 25);
	$worksheet->set_column(5, 11, 20);
	$worksheet->set_column(6, 13, 30);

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
	    $f_price_head->set_align('left');
	    $f_price_head->set_num_format('#,##0.00');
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
	    my $formato_texto = $workbook->add_format();
		$formato_texto->set_bold();
	    $formato_texto->set_size(12);
	    $formato_texto->set_align('left');
		$formato_texto->set_border(1);
		$formato_texto->set_border_color('black');

	    # Create a format for the stock price
	    my $f_price = $workbook->add_format();
	    $f_price->set_size(12);
	    $f_price->set_align('right');
	    ##$f_price->set_num_format('0.00');
		$f_price->set_num_format('#,##0.00');
		$f_price->set_border(1);
		$f_price->set_border_color('black');

	 	# Create a format for the stock price
	    my $formato_price = $workbook->add_format();
		$formato_price->set_bold();
	    $formato_price->set_size(12);
	    $formato_price->set_align('right');
	    ##$f_price->set_num_format('0.00');
		$formato_price->set_num_format('#,##0.00');
		$formato_price->set_border(1);
		$formato_price->set_border_color('black');
	
	    # Create a format for the stock volume
	    my $f_date = $workbook->add_format();
	    $f_date->set_size(12);
	    $f_date->set_align('left');
	    $f_date->set_num_format('dd.mm.yyyy');
		$f_date->set_border(1);
		$f_date->set_border_color('black');
		
		# Create a format for the stock price
	    my $f_date_head = $workbook->add_format();
	    $f_date_head->set_bold();
	    $f_date_head->set_size(12);
	    $f_date_head->set_align('left');
	    $f_date_head->set_num_format('dd.mm.yyyy');
		$f_date_head->set_border(2);
		$f_date_head->set_border_color('black');
		$f_date_head->set_bg_color('silver');
		
				
		my $head_line = 1;
		$worksheet->write($head_line, 0, 'COMPROBANTES RECIBIDOS DE PROVEEDORES '	   , $header);
		$worksheet->write($head_line, 1,  today->day . '-'. today->month . '-' . today->year  , $f_date_head);
		$head_line += 3;
		$worksheet->write($head_line, 0, 'PROVEEDOR '		,$header);
	    $worksheet->write($head_line, 1, 'TIPO'  			,$header);
		$worksheet->write($head_line, 2, 'NRO.'  			,$header);
		$worksheet->write($head_line, 3, 'FECHA EMISION'  	,$header);
		$worksheet->write($head_line, 4, 'IMPORTE EN USD'  	,$header);
		$worksheet->write($head_line, 5, 'FECHA RECIBIDO'  	,$header);
		$worksheet->write($head_line, 6, 'USUARIO RECEPCION',$header);
						
			
	    my $rec_line = $head_line + 1;	
		for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
		{
			# Armo Linea
		
			$worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'nom_provee'}		, 	$f_text);
			$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'t_comp'}			,  	$f_text);
			$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'n_comp'}			,  	$f_text);
			$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'fecha_emis'}		,  	$f_date);
			$worksheet->write($rec_line, 4, $arreglo_listado->[$x_operaciones]{'unidades'}			,  	$f_price);
			$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'fecha_recibido'}	,  	$f_date);
			$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'usuario_recep'}		,  	$f_text);
			
			$rec_line += 1;
		} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
		
		return $file_name;



}


sub updateDetalle { 

	my $object		= shift;
		
	$Std::Config::debugging_digikol->ShowOnDebug('Begin transaccion Propuesta Update Detalle <br>');
	my $query	= Std::Query->new($object->{'CONEXION'});		
	$query->inittran(); 
	my $result = "";
	my $txtconsulta = "";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Propuesta: getMaxLine: ' . $object->getMaxLine() . " --- "  . '<br>');
    for ( my $i = 1; $i <= $object->getMaxLine(); $i++) {
		
		### Verifico si es un reclamo y en ese caso lo grabo además en una tabla de reclamos por 
		$txtconsulta = "";
		$txtconsulta .= "UPDATE isa_propuesta_pagos_det  ";
		$txtconsulta .= "  SET estado_pago = '" . $object->getLineProperty('L_ESTADO_PAGO', $i) .  "' ";
		$txtconsulta .= "  , id_lote = '" . $object->getLineProperty('L_LOTE_PAGO', $i) .  "' ";
		$txtconsulta .= " WHERE 1=1 ";
		$txtconsulta .= " AND  t_comp 		=  '" 	. $object->getLineProperty('L_T_COMP', $i) 		. "' ";	
	   	$txtconsulta .= " AND  n_comp 		= '"  	. $object->getLineProperty('L_N_COMP', $i)		. "'";	
		$txtconsulta .= " AND  cod_provee  	= '"  	. $object->getLineProperty('L_COD_PROVEE', $i)	. "'";
	  	 
		
		$Std::Config::debugging_digikol->ShowOnDebug('Propuesta: update de renglones: ' . $txtconsulta . " --- "  . '<br>');
		$result .= $query->ejecutatran($txtconsulta);
	}	
			
	if ( !$result)
	{
		$query->committran(); 
	}else{	
		$query->rollbacktran(); 
	}
	
	return ($result);	
} 

sub delete {
	
	my $object = shift; 
		
	my $result 			= "";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Begin transaccion Propuesta Delete <br>');
	my $query	= Std::Query->new($object->{'CONEXION'});		
	$query->inittran(); 
	
	#  Delete renglones
	$Std::Config::debugging_digikol->ShowOnDebug('Propuesta: ..borro renglones ....<br>' . $object->getProperty('id_propuesta'));
	$result = $object->deleteRenglonPropuesta();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló borro renglones.....<br>');
		$query->rollbacktran(); 
		return ($result );
	}	
	#  Delete de la Cabecera
	$Std::Config::debugging_digikol->ShowOnDebug('Propuesta: Delete cabecera ....<br>' );
	#
	$result = $object->deleteCabeceraPropuesta();
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..falló delete cabecera.....<br>');
		$query->rollbacktran(); 
		return ($result );
	}
	
	$query->committran(); 
	##$query->rollbacktran(); 

	return ($result);	
	
	
}	

sub update {
	my $object	= shift;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Begin transaccion Propuesta  de UPDATE<br>');
	my $query	= Std::Query->new($object->{'CONEXION'});		
	$query->inittran(); 
	
	my $txtconsulta = "";
	my $result		= "";
  
	$txtconsulta = "";
	$txtconsulta .= " UPDATE isa_propuesta_pagos_cab  ";
	$txtconsulta .= "   SET estado 				= '" . $object->getProperty('estado') . "' ";
	$txtconsulta .= "   , fecha_modificacion 	= getdate() ";
	$txtconsulta .= " WHERE 1=1 ";
	$txtconsulta .= " AND id_propuesta = " 	. $object->getProperty('id_propuesta') 		. " ";	
	$txtconsulta .= " AND id_sucursal = " 	. $object->getProperty('id_sucursal') 		. " ";
	   
	$Std::Config::debugging_digikol->ShowOnDebug('Propuesta:update cabecera: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	if ($result) 
	{	
		$Std::Config::debugging_digikol->ShowOnDebug('No continuo ..Falló update .....<br>');
		$query->rollbacktran(); 
		return ( $result );
	}	
	
	$query->committran(); 
	##$query->rollbacktran(); 

	return ($result);	
	
}
sub deleteRenglonPropuesta{
	my $object		= shift;
	my $t_comp		= shift;
	my $n_comp		= shift;
	my $cod_provee	= shift;
	
	my $query       = Std::Query->new( $object->{'CONEXION'});
	my $txtconsulta = "";
	my $result		= "";
	$Std::Config::debugging_digikol->ShowOnDebug('Propuesta: En deleteRenglonPropuesta ... <br>');
  
	$txtconsulta = "";
	$txtconsulta .= " DELETE isa_propuesta_pagos_det  ";
	$txtconsulta .= " WHERE 1=1 ";
	$txtconsulta .= " AND id_propuesta = " 	. $object->getProperty('id_propuesta') 		. " ";	
    if ( $t_comp and $n_comp and $cod_provee)
	{
		$txtconsulta .= " AND t_comp	 = '" 	.  $t_comp 		. "' ";	
		$txtconsulta .= " AND n_comp 	 = '" 	.  $n_comp 		. "' ";	
		$txtconsulta .= " AND cod_provee = '" 	.  $cod_provee	. "' ";	
	}	
	
	$Std::Config::debugging_digikol->ShowOnDebug('Propuesta:delete de renglones: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
		
	return $result;

}	

sub deleteCabeceraPropuesta{
	my $object	= shift;
	
	my $query       = Std::Query->new( $object->{'CONEXION'});
	my $txtconsulta = "";
	my $result		= "";
	$Std::Config::debugging_digikol->ShowOnDebug('Propuesta: En deleteCabeceraPropuesta ... <br>');
  
	$txtconsulta = "";
	$txtconsulta .= " DELETE isa_propuesta_pagos_cab  ";
	$txtconsulta .= " WHERE 1=1 ";
	$txtconsulta .= " AND id_propuesta = " 	. $object->getProperty('id_propuesta') 		. " ";	
	   
	$Std::Config::debugging_digikol->ShowOnDebug('Propuesta:delete de cabecera: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
		
	return $result;

}	


sub graboComprobantesCPArecibidos {
	my $object	= shift;
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $result		= "";
	my $txtconsulta = "";
	
	$txtconsulta = " INSERT INTO isa_comprobantes_cpa_recibidos " ;
	$txtconsulta .= "    ( id_sucursal , t_comp, n_comp, cod_provee, fecha_recibido, usuario_recep  )";
    $txtconsulta .= " VALUES  ( ";
	$txtconsulta .= "'" 	. 	$object->getProperty('id_sucursal') . "' ";	
	$txtconsulta .= " , '" 	. 	$object->getProperty('t_comp') . "' ";	
	$txtconsulta .= " , '" 	. 	$object->getProperty('n_comp') . "' ";	
	$txtconsulta .= " , '" 	. 	$object->getProperty('cod_provee') . "' ";	
	$txtconsulta .= " , getdate() ";	
	$txtconsulta .= " , '" 	. 	$object->getProperty('usuario_recep') . "' )"; 

	$Std::Config::debugging_digikol->ShowOnDebug('query : ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	
	if ( $result )
		{ return $result;}
		
}


sub getLineProperty {
	my $object = shift;
	my $campo  = shift;
	my $linea   = shift; 

	return $object->{$campo}->{$linea};
}

sub setLineProperty {
	my $object = shift;
	my $campo  = shift;
	my $linea   = shift; 
	my $valor  = shift;

	$object->{$campo}->{$linea} = $valor;
	return $object->{$campo}->{$linea};
}

sub getNextLine {
    my $object = shift; 
	$object->{'CANTLINES'}++;
	return $object->{'CANTLINES'};
}
sub getMaxLine {
    my $object = shift; 
	return $object->{'CANTLINES'};
}

sub addLine{
	my $object		= shift;
	my $t_comp		= shift;
	my $n_comp		= shift;
	my $cod_provee	= shift;
	my $estado_pago	= shift;
	my $lote_pago	= shift;
		
	my $errores = "";

	 $Std::Config::debugging_digikol->ShowOnDebug('T_COMP en addLine: ' .  $t_comp .  " <br>");
	 $Std::Config::debugging_digikol->ShowOnDebug('N_COMP en addLine: ' .  $n_comp .  " <br>");
	 $Std::Config::debugging_digikol->ShowOnDebug('COD_PROVEE en addLine: ' .  $cod_provee  .  " <br>");
	my $indice=$object->getNextLine();

	 $Std::Config::debugging_digikol->ShowOnDebug('INDICE en addLine: ' .  $indice .  " <br>");
	# INICIALIZO VALORES DEFAULT PARA LINEAS DE FACTURAS
	$object->setLineProperty('L_T_COMP',   	$indice, $t_comp);
	$object->setLineProperty('L_N_COMP', 	$indice, $n_comp);
	$object->setLineProperty('L_COD_PROVEE', $indice, $cod_provee);
	$object->setLineProperty('L_ESTADO_PAGO', $indice, $estado_pago);
	$object->setLineProperty('L_LOTE_PAGO', $indice, $lote_pago);
	
	return $errores;
}

## Verifica que haya propuesta para la semana en curso.
sub existePropuesta {
	my $object 				= shift;
	my $fecha_pago_estimada	= shift;
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT id_propuesta propuesta ";
	$queryst.=" FROM isa_propuesta_pagos_cab ";
	$queryst.=" WHERE 1=1 ";
	if ( $fecha_pago_estimada)
	{
		$queryst.=" AND  DATEPART( wk, fecha_pago_estimada ) = DATEPART(wk,CONVERT(datetime, '" . 
								$fecha_pago_estimada . "', 105))";
	}else{	
		##$queryst.=" WHERE  ( DATEPART( wk, fecha_pago_estimada ) = DATEPART(wk,getdate())";
	}	
	$queryst.="  AND  estado = 'BORRADOR'  ";
	$Std::Config::debugging_digikol->ShowOnDebug('Existe propuesta para esta semana ??? : ' . $queryst . " --- "  . '<br>');
	my $query_rec = $query->queryrecord($queryst);
	
	my $result = "";
	
	if ( $query_rec->{'propuesta'})
	{
		$result = "Ya existe propuesta para esta fecha";
	}
	
	return ($query_rec->{'propuesta'} , $result );


}
sub getCantComprobantes{
	my $object	= shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT count(*) as cant_comprobantes ";
	$queryst.=" FROM isa_propuesta_pagos_det";
	$queryst.=" WHERE id_propuesta = " . $object->getProperty('id_propuesta');
	
	$Std::Config::debugging_digikol->ShowOnDebug('Propuesta: getCantComprobantes ??? : ' . $queryst . " --- "  . '<br>');
	my $query_rec = $query->queryrecord($queryst);
	
	return ($query_rec->{'cant_comprobantes'}  );
}

sub getTablaDetalle {
	my $object	= shift;
	my $salida	= shift;
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $fechaaux = Std::Fecha->new();
	my $queryst="";
	
	
	$queryst.=" SELECT pd.*, ";
	$queryst.=" COTIZACION, IMPORTE_TO, UNIDADES, ESTADO, MON_CTE ,";
	$queryst.= $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.= " DATEDIFF ( day, FECHA_EMIS, '" . $object->getProperty('fecha_pago_estimada') . "' ) antiguedad,  ";
	$queryst.=" p.nom_provee, p.N_CUIT , ic.COD_SECTOR ";
	$queryst.=" FROM isa_propuesta_pagos_det pd, isa_comprobantes_cpa_tango ic, isa_proveedores_tango p ";
	$queryst.=" WHERE pd.id_propuesta 	= " . $object->getProperty('id_propuesta');
	$queryst.="   AND pd.COD_PROVEE 	= ic.cod_provee COLLATE latin1_general_bin ";
	$queryst.="   AND pd.N_COMP 		= ic.n_comp COLLATE latin1_general_bin ";
	$queryst.="   AND pd.T_COMP 		= ic.t_comp COLLATE latin1_general_bin ";
	$queryst.="   AND ic.COD_PROVEE 	= p.COD_PROVEE ";
	$queryst.=" ORDER BY pd.COD_PROVEE ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('CONSULTA DE COMPROBANTES : ' . $queryst . " --- "  . '<br>');
	my $querycomp		= Std::Query->new($object->{'CONEXION'});
	$querycomp->querymultiple($queryst);
	my $arreglocomps	= $querycomp->getfilas();
	my $cantcomps   	= $querycomp->getcantfilas();
	my $listado_html	="";

	$Std::Config::debugging_digikol->ShowOnDebug('SALIDA : ' . $salida . " --- "  . '<br>');
	if ( !$salida)
	{
		$listado_html .= "<table border=\"1\" cellpadding=\"0\" cellspacing=\"0\" width=\"95%\">\n";
		$listado_html .= "   <tr>\n";
	
		#==== Header de la Columna Tipo Comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_nom_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Proveedor');
		my $atributos=undef;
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
		
		#==== Header de la Columna COD_SECTOR
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cod_sector');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Operacion');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Fecha Emisión
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_emis');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha Emisión');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
	
		#==== Header de la Columna Moneda
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_moneda');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Importe en $');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna  Unidades
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_total');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Importe en USD');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Importe Total Pesos
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_total');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Importe Dolarizado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Estado Pago
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_estado_pago');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Estado');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Importe Total Pesos
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_estado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Estado Comp');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Antiguedad.
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_antiguedad');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Antiguedad');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
				
		$listado_html .= "   </tr>\n";
		 
		
		
		### Inicializo Variables para corte de control de proveedores
		my $eslaprimeravez		= "S";
		my $proveedorant		= "";
		my $proveedescant		= "";
		my $total_pesos 		= 0.00;
		my $total_dolares 		= 0.00;
		my $total_dolarizado	= 0.00;
		my $total_gral_pesos	= 0.00;
		my $total_gral_dol		= 0.00;
		my $total_gral_dolarizado	= 0.00;
		my $importe_dolarizado  = 0.00;
		my $importe_pesos		= 0,00;
		my $importe_dolares		= 0.00;
		

		for (my $x_comp=0; $x_comp<$cantcomps; $x_comp++)
		{
	    
			if ($arreglocomps->[$x_comp]{'COD_PROVEE'} ne $proveedorant)
				{
				   ### Cambio de Proveedor
					 $Std::Config::debugging_digikol->ShowOnDebug('Proveedor : '. $arreglocomps->[$x_comp]{'COD_PROVEE'}. ' <br>');
					#Actualizo variables para el corte de control por proveedor
					if ( $eslaprimeravez eq "S")
					{
						$eslaprimeravez = "N";
					}else{
					
						$Std::Config::debugging_digikol->ShowOnDebug('Cambie el proveedor. Imprimo totales <br>');
						$Std::Config::debugging_digikol->ShowOnDebug('Proveedorant: ' . $proveedorant . ' <br>');
						$Std::Config::debugging_digikol->ShowOnDebug('Proveedescant: ' . $proveedescant . ' <br>');
						$listado_html .= "<tr>\n";
						## Imprimo linea totalizadora del proveedor
						  #==== Header de la Columna Cliente
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','tit_proveedor' . $x_comp);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
						$tag->setproperty('content',$proveedescant);
						my $atributos=undef;
						$atributos->{'colspan'}='5';
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();

						my $content="";
						my $numero = Std::Numero->new($total_pesos);
						$content=$numero->FormatoNumero('MONEDA');

						#==== Header de la Columna Importe en Pesos
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','Total_importe_pesos_' . $x_comp);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
						$tag->setproperty('content', $content);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						$numero = Std::Numero->new($total_dolares);
						$content=$numero->FormatoNumero('MONEDA');

						#==== Header de la Columna Importe en Dolares
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','Total_importe_dolares_' . $x_comp);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
						$tag->setproperty('content', $content);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						$numero = Std::Numero->new($total_dolarizado);
						$content=$numero->FormatoNumero('MONEDA');
						#==== Header de la Columna Importe en Dolarizado
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','Total_importe_dolares_' . $x_comp);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
						$tag->setproperty('content', $content);
						my $atributos=undef;
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
						
						#==== Header de la Columna Importe en Dolarizado
						my $tag = Std::HTMLObject->new();	
						$tag->setproperty('tipo','celda');
						$tag->setproperty('name','relleno_' . $x_comp);
						$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
						$tag->setproperty('content', '');
						my $atributos=undef;
						$atributos->{'colspan'}='3';
						$tag->setproperty('atributos',$atributos);
						$listado_html.=$tag->gethtml();
										
						$listado_html .= "   </tr>\n";
						
						
						$total_gral_dol 		= $total_gral_dol + $total_dolares;
						$total_gral_pesos 		= $total_gral_pesos + $total_pesos;
						$total_gral_dolarizado 	= $total_gral_dolarizado + $total_dolarizado;
						
						$total_dolares 		= 0.00;
						$total_pesos 		= 0.00;
						$total_dolarizado 	= 0.00;
					}
					$proveedorant 	= $arreglocomps->[$x_comp]{'COD_PROVEE'};
					$proveedescant	= $arreglocomps->[$x_comp]{'nom_provee'};
					
			}

			$Std::Config::debugging_digikol->ShowOnDebug('Eslaprimeravez : '. $eslaprimeravez. ' <br>');
			$listado_html .= "<tr>\n";
			#==== Detalle de la Columna Proveedor
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','provee_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'nom_provee'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna T_COMP
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','tcomp_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'T_COMP'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna N_COMP
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','ncomp_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'N_COMP'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna COD_SECTOR
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','n_cod_sector_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'COD_SECTOR'});
			my $atributos=undef;
			##$atributos->{'width'}='120';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Fecha Emision
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fecha_emision_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'FECHA_EMIS'});
			my $atributos=undef;
			$atributos->{'width'}='80';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
				
			$Std::Config::debugging_digikol->ShowOnDebug('Eslaprimeravez : '. $arreglocomps->[$x_comp]{'IMPORTE_TO'} . ' <br>');
			$Std::Config::debugging_digikol->ShowOnDebug('Eslaprimeravez : '. $arreglocomps->[$x_comp]{'COTIZACION'} . ' <br>');
			
			if ( $arreglocomps->[$x_comp]{'T_COMP'} eq 'N/C' or 
					$arreglocomps->[$x_comp]{'T_COMP'} eq 'O/P' or 
					$arreglocomps->[$x_comp]{'T_COMP'} eq 'PRC' )
			{
					$arreglocomps->[$x_comp]{'IMPORTE_TO'} = $arreglocomps->[$x_comp]{'IMPORTE_TO'} * -1;
					$arreglocomps->[$x_comp]{'UNIDADES'} = $arreglocomps->[$x_comp]{'UNIDADES'} * -1;
			}		
			
			if ( $arreglocomps->[$x_comp]{'MON_CTE'} == 1 )
			{
				### El comprobante está en pesos
				my $cotiz = $arreglocomps->[$x_comp]{'COTIZACION'};
				if (  $cotiz == 0.00)
				{	
					$cotiz = 1;
				}	
					
				$total_pesos 		= $total_pesos + $arreglocomps->[$x_comp]{'IMPORTE_TO'};
				$importe_dolarizado = $arreglocomps->[$x_comp]{'IMPORTE_TO'} / $cotiz;
				$importe_pesos		= $arreglocomps->[$x_comp]{'IMPORTE_TO'};
				$importe_dolares	= 0.00;
			} else {
				### El comprobante está en dolares
				$total_dolares			= $total_dolares + $arreglocomps->[$x_comp]{'UNIDADES'};
				$importe_dolarizado 	= $arreglocomps->[$x_comp]{'UNIDADES'} ;
				$importe_dolares		= $arreglocomps->[$x_comp]{'UNIDADES'};
				$importe_pesos			= 0.00;
			}
			$total_dolarizado		= $total_dolarizado + $importe_dolarizado;
			
			#==== Detalle de la Columna importe en pesos
			my $content="";
			my $numero = Std::Numero->new($importe_pesos);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','imp_pesos_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna importe en dolares
			my $content="";
			my $numero = Std::Numero->new($importe_dolares);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','imp_dolares_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna importe dolarizado
			my $content="";
			my $numero = Std::Numero->new($importe_dolarizado);
			$content=$numero->FormatoNumero('MONEDA');

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','imp_dolarizado_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$content);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			my $est_pago = "";
			
			if ( $arreglocomps->[$x_comp]{'estado_pago'} eq "S")
			{
				$est_pago="Sin Analizar";
			}elsif 	($arreglocomps->[$x_comp]{'estado_pago'} eq "P")
			{
				$est_pago="Pagar";
			}else{
				$est_pago="No Pagar";
			}	
				
			#==== Detalle de la Columna Estado
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','estado_pago_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$est_pago);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Estado
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','estado_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'ESTADO'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Antiguedad
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','anti_' . $x_comp);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomps->[$x_comp]{'antiguedad'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			
			
		} ## fin de los comprobantes
	
		## Imprimo ultima línea
		$listado_html .= "<tr>\n";
		## Imprimo linea totalizadora del proveedor
		#==== Header de la Columna Cliente
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_proveedor' . $cantcomps);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content',$proveedescant);
		my $atributos=undef;
		$atributos->{'colspan'}='5';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $content="";
		my $numero = Std::Numero->new($total_pesos);
		$content=$numero->FormatoNumero('MONEDA');

		#==== Header de la Columna Importe en Pesos
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','Total_importe_pesos_' . $cantcomps);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
						
		$numero = Std::Numero->new($total_dolares);
		$content=$numero->FormatoNumero('MONEDA');

		#==== Header de la Columna Importe en Dolares
		my $tag = Std::HTMLObject->new();	
		 $tag->setproperty('tipo','celda');
		 $tag->setproperty('name','Total_importe_dolares_' . $cantcomps);
		 $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
						
		$numero = Std::Numero->new($total_dolarizado);
		$content=$numero->FormatoNumero('MONEDA');				
		#==== Header de la Columna Importe en Dolarizado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','Total_importe_dolares_' . $cantcomps);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		 $tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
							
		#==== Header de la Columna Relleno
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','relleno_' . $cantcomps);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content', '');
		my $atributos=undef;
		$atributos->{'colspan'}='3';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
										
		$listado_html .= "   </tr>\n";
		$total_gral_dol 		= $total_gral_dol + $total_dolares;
		$total_gral_pesos 		= $total_gral_pesos + $total_pesos;
		$total_gral_dolarizado 	= $total_gral_dolarizado + $total_dolarizado;
		 
		#### Imprimo linea de totales
		$listado_html .= "   <tr>\n";
		#==== Header de la Columna TOTAL GRAL
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','totales_' . $cantcomps + 1);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content', 'TOTAL PROPUESTA');
		my $atributos=undef;
		$atributos->{'colspan'}='5';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		$numero = Std::Numero->new($total_gral_pesos);
		$content=$numero->FormatoNumero('MONEDA');
		#==== Header de la Columna TOTAL GRAL
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','totales_pesos_' . $cantcomps + 1);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml(); 
		
		$numero = Std::Numero->new($total_gral_dol);
		$content=$numero->FormatoNumero('MONEDA');
		#==== Header de la Columna TOTAL GRAL
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','totales_dol_' . $cantcomps + 1);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml(); 
		
		$numero = Std::Numero->new($total_gral_dolarizado);
		$content=$numero->FormatoNumero('MONEDA');
		#==== Header de la Columna TOTAL GRAL
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','totales_dolarizado_' . $cantcomps + 1);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml(); 
		
		#==== Header de la Columna Relleno
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','relleno_' . $cantcomps + 1);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content', '');
		my $atributos=undef;
		$atributos->{'colspan'}='4';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		$listado_html .= "</table>\n";	
		$listado_html .= "   </tr>\n";
	} elsif ( $salida eq 'EX')
		{
			$listado_html = $object->getPropuestaExcel( $arreglocomps, $cantcomps);
			
	}else{			
		## pdf
			$listado_html = $object->getPropuestaPDF( $arreglocomps, $cantcomps);
	}	
	
	return $listado_html;

}

sub getPropuestaExcel{
	my $object			= shift;
	my $arreglocomps	= shift;
	my $cantcomps		= shift;
	
	my $file_name = "PropPagoBorrador_" . $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/PropuestaPagoBorrador.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();
		
		
	    # Set the column width for columns 1, 2, 3 and 4
		$worksheet->set_column(0, 0, 40);
	    $worksheet->set_column(1, 1, 10);
		$worksheet->set_column(2, 2, 17);
		$worksheet->set_column(3, 3, 15);
		$worksheet->set_column(4, 4, 16);
		$worksheet->set_column(5, 5, 13);
		$worksheet->set_column(6, 6, 17);
	    $worksheet->set_column(7, 7, 17);
		$worksheet->set_column(8, 8, 12);
		$worksheet->set_column(9, 9, 17);
		
		
		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $header = $workbook->add_format();
	    $header->set_bold();
	    $header->set_size(12);
		$header->set_border(2);
		$header->set_border_color('black');
		$header->set_bg_color('silver');
		
		# Agrego el Encabezado
	    # Create a format for the column headings
	    my $headerGral = $workbook->add_format();
	    $headerGral->set_bold();
	    $headerGral->set_size(12);
		$headerGral->set_border(2);
		$headerGral->set_border_color('white');
		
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
		
		my $head_line = 1;
		
		$worksheet->write($head_line, 0, 'PROPUESTA DE PAGO SEMANAL', $headerGral);
		
		$head_line = 4;
		
		$worksheet->write($head_line, 0, 'NOMBRE PROVEE', 	$header);
	    $worksheet->write($head_line, 1, 'T_COMP',			$header);
		$worksheet->write($head_line, 2, 'N_COMP' , 		$header);
		$worksheet->write($head_line, 3, 'OPERACION',		$header);
	    $worksheet->write($head_line, 4, 'FECHA_EMIS', 		$header);
		$worksheet->write($head_line, 5, 'IMPORTE_$', 		$f_price_head);	
		$worksheet->write($head_line, 6, 'IMPORTE_U$S',		$f_price_head);		
		$worksheet->write($head_line, 7, 'DOLARIZADO',		$f_price_head);		
		$worksheet->write($head_line, 8, 'ESTADO',			$header);	
		$worksheet->write($head_line, 9, 'ANTIGUEDAD',		$header);				
		
		
	my $rec_line = $head_line + 1;	
	
	my $proveedorant 	= "";
	my $proveedescant 	= "";
	my $eslaprimeravez 	= "S"; 
	my $total_pesos				= 0.00;
	my $total_dolares			= 0.00;
	my $total_dolarizado 		= 0.00;
	my $total_gral_dolares		= 0.00;
	my $total_gral_pesos		= 0.00;
	my $total_gral_dolarizado	= 0.00;
	my $importe_pesos			= 0.00;
	my $importe_dolares			= 0.00;
	my $importe_dolarizado		= 0.00;
	
	
	for (my $x_comp=0; $x_comp < $cantcomps; $x_comp++)
	{
		if ($arreglocomps->[$x_comp]{'COD_PROVEE'} ne $proveedorant)
		{
			### Cambio de Proveedor
			$Std::Config::debugging_digikol->ShowOnDebug('Proveedor : '. $arreglocomps->[$x_comp]{'COD_PROVEE'}. ' <br>');
			#Actualizo variables para el corte de control por proveedor
			if ( $eslaprimeravez eq "S")
			{
				$eslaprimeravez = "N";
			}else{
					
				$Std::Config::debugging_digikol->ShowOnDebug('Cambie el proveedor. Imprimo totales <br>');
				$Std::Config::debugging_digikol->ShowOnDebug('Proveedorant: ' . $proveedorant . ' <br>');
				$Std::Config::debugging_digikol->ShowOnDebug('Proveedescant: ' . $proveedescant . ' <br>');
				
				$worksheet->write($rec_line, 0, 'Total ' . $proveedescant  ,	$header);  	# Nombre provee
				$worksheet->write($rec_line, 1, '' 				, 	$header);  	# t_comp
				$worksheet->write($rec_line, 2, ''				,   $header);	# n_comp
				$worksheet->write($rec_line, 3, '' 				,  	$header);	# fecha de emision
				$worksheet->write($rec_line, 4, '' 				,   $header); 	# cuit
		
			    $worksheet->write($rec_line, 5, $total_pesos, 		$f_price_head); 
				$worksheet->write($rec_line, 6, $total_dolares, 	$f_price_head); 
				$worksheet->write($rec_line, 7, $total_dolarizado, 	$f_price_head); 
		
				$worksheet->write($rec_line, 8, '' ,   	$header); 	# estado
				$worksheet->write($rec_line, 9, '' ,   	$header); 	# antiguedad
	
				$rec_line += 1;
								
				$total_gral_dolares 	= $total_gral_dolares  		+ $total_dolares;
				$total_gral_pesos 		= $total_gral_pesos 		+ $total_pesos;
				$total_gral_dolarizado	= $total_gral_dolarizado	+ $total_dolarizado;
						
				$total_dolares 		= 0.00;
				$total_pesos 		= 0.00;
				$total_dolarizado 	= 0.00;
			}
			$proveedorant 	= $arreglocomps->[$x_comp]{'COD_PROVEE'};
			$proveedescant	= $arreglocomps->[$x_comp]{'nom_provee'};
					
		}

		
		$worksheet->write($rec_line, 0, $arreglocomps->[$x_comp]{'nom_provee'} , 	$f_text);
		$worksheet->write($rec_line, 1, $arreglocomps->[$x_comp]{'T_COMP'} , 	  	$f_text);
		$worksheet->write($rec_line, 2, $arreglocomps->[$x_comp]{'N_COMP'} ,    	$f_text);
		$worksheet->write($rec_line, 3, $arreglocomps->[$x_comp]{'COD_SECTOR'} ,	$f_text);
		$worksheet->write($rec_line, 4, $arreglocomps->[$x_comp]{'FECHA_EMIS'} ,  	$f_date);
	

		if ( $arreglocomps->[$x_comp]{'T_COMP'} eq 'N/C' or 	
					 $arreglocomps->[$x_comp]{'T_COMP'} eq 'O/P' or 
					 $arreglocomps->[$x_comp]{'T_COMP'} eq 'PRC')
		{
				$arreglocomps->[$x_comp]{'IMPORTE_TO'} = $arreglocomps->[$x_comp]{'IMPORTE_TO'} * -1;
				$arreglocomps->[$x_comp]{'UNIDADES'} = $arreglocomps->[$x_comp]{'UNIDADES'} * -1;
		}		
				
		if ( $arreglocomps->[$x_comp]{'MON_CTE'} == 1 )
		{
			### El comprobante está en pesos
			$total_pesos 		= $total_pesos + $arreglocomps->[$x_comp]{'IMPORTE_TO'};
			$importe_dolarizado = $arreglocomps->[$x_comp]{'IMPORTE_TO'} / $arreglocomps->[$x_comp]{'COTIZACION'} ;
			$importe_pesos		= $arreglocomps->[$x_comp]{'IMPORTE_TO'};
			$importe_dolares	= 0.00;
		} else {
			### El comprobante está en dolares
			$total_dolares			= $total_dolares + $arreglocomps->[$x_comp]{'UNIDADES'};
			$importe_dolarizado 	= $arreglocomps->[$x_comp]{'UNIDADES'} ;
			$importe_dolares		= $arreglocomps->[$x_comp]{'UNIDADES'};
			$importe_pesos			= 0.00;
		}
		
		$total_dolarizado	= $total_dolarizado + $importe_dolarizado;
		
		$worksheet->write($rec_line, 5, $importe_pesos, 		$f_price); 
		$worksheet->write($rec_line, 6, $importe_dolares, 		$f_price); 
		$worksheet->write($rec_line, 7, $importe_dolarizado, 	$f_price); 
		
		$worksheet->write($rec_line, 8, $arreglocomps->[$x_comp]{'ESTADO'} ,   		$f_text); 	# estado
		$worksheet->write($rec_line, 9, $arreglocomps->[$x_comp]{'antiguedad'} ,   	$f_text); 	# antiguedad
		
	
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
	$worksheet->write($rec_line, 0, 'Total ' . $proveedescant 	, 	$header);  	# Nombre provee
	$worksheet->write($rec_line, 1, '' 							, 	$header);  	# t_comp
	$worksheet->write($rec_line, 2, ''						 	,   $header);	# n_comp
	$worksheet->write($rec_line, 3, '' 							,  	$header);	# fecha de emision
	$worksheet->write($rec_line, 4, '' 							,   $header); 	# cuit
	
	$worksheet->write($rec_line, 5, $total_pesos, 		$f_price_head); 
	$worksheet->write($rec_line, 6, $total_dolares, 	$f_price_head); 
	$worksheet->write($rec_line, 7, $total_dolarizado, 	$f_price_head); 
		
	$worksheet->write($rec_line, 8, '' ,   	$header); 	# estado
	$worksheet->write($rec_line, 9, '' ,   	$header); 	# antiguedad
	
	$rec_line += 1;
	$total_gral_dolares 	= $total_gral_dolares  		+ $total_dolares;
	$total_gral_pesos 		= $total_gral_pesos 		+ $total_pesos;
	$total_gral_dolarizado	= $total_gral_dolarizado	+ $total_dolarizado;
	
	
	$worksheet->write($rec_line, 0, 'TOTAL GENERAL' , 	$header);  	# Nombre provee
	$worksheet->write($rec_line, 1, '' 				, 	$header);  	# t_comp
	$worksheet->write($rec_line, 2, ''				,    $header);	# n_comp
	$worksheet->write($rec_line, 3, '' 				,  	$header);	# fecha de emision
	$worksheet->write($rec_line, 4, ''				,   	$header); 	# cuit
	 
	$worksheet->write($rec_line, 5, $total_gral_pesos, 			$f_price_head); 
	$worksheet->write($rec_line, 6, $total_gral_dolares, 		$f_price_head); 
	$worksheet->write($rec_line, 7, $total_gral_dolarizado, 	$f_price_head); 
		
	$worksheet->write($rec_line, 8, '' ,   	$header); 	# estado
	$worksheet->write($rec_line, 9, '' ,   	$header); 	# antiguedad	 
		# Cierro el Archivo Excel 
	$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	
	return $file_name;

	
}	

sub   pdfPrintEncabezadoPropuesta {
       my $pdftable       = shift;
       my $pdf            = shift;
       my $page           = shift;
       my $encabezado     = shift; 
       my $logo           = shift;
       my $num_page   	  = shift;

	   my $font_size     = 10; 
	   
	 $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintEncabezadoPropuesta -> Agrego el logo  <br>');                         
	 $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintEncabezadoPropuesta -> Numero PAGINA ' . $num_page.  '<br>' );

     # Si se quiere el LOGO descomentar esta seccion
#     my $photo = $page->gfx;
     ##die("No pudo abrir el archivo: $!") unless -e $logo;
#     my $photo_file = $pdf->image_gif($logo);
#     $photo->image( $photo_file, 240 / mm, 180 / mm, 50 / mm, 18 / mm );
     # FIN Si se quiere el LOGO descomentar esta seccion

    my $curr_start_y  = 0;
    my $pages_spanned = 0;
	$page->mediabox(297/mm, 210/mm);
    my $curr_page    = $page; 
    
	$Std::Config::debugging_digikol->ShowOnDebug('pdfPrintEncabezadoPropuesta -> Tabla Encabezado  <br>');                         

    # build the table layout
    ($curr_page, $pages_spanned, $curr_start_y) = $pdftable->table(
         # required params
         $pdf,
         $page,
         $encabezado,
		 x => 18/mm,
		 -w => 220/mm,
         start_y => 200/mm, #595
         next_y  => 200/mm,
         -start_h => 100,
         next_h  => 100,
         # some optional params
         -padding => 2,
         padding_right => 3,
         padding_left  => 3,
		 # Con white no se ven las lineas
		 border_color => 'white',
		# border_color => '#CCCCCC',
        # background_color_odd  => 'lightblue',
        # background_color_even => "#CCCCCC", #cell background color for even rows
         header_props          => { 
             bg_color   => "#FFFFFF",
             font       => $pdf->corefont("Arial Bold", -encoding => "latin1"),
             font_size  => 14,
             #font_color => "#006600",
             repeat     => 1,
         },
         column_props => [
            {
                min_w => 30/mm,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
            {
                min_w => 100/mm,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
                #font_color=> 'white',
                #background_color => '#8CA6C5',
            },
            {
                min_w => 40/mm,
                justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
			},
            {
                min_w => 20/mm,                
				justify => "left",
                font => $pdf->corefont("Arial", -encoding => "latin1"),
                font_size => $font_size,
			},
         ],
         cell_props => [
           [#This is the first(header) row of the table and here wins header_props
           ],
           [#Row 2 
           ],
           [#Row 3
           ],
           [#Row 4
           ],
#           # etc.
         ],
    );

   $Std::Config::debugging_digikol->ShowOnDebug('pdfPrintEncabezadoPropuesta -> Fin Encabezado <br>');                         

  return ($curr_page, $num_page + 1, $curr_start_y);

}    

sub getPropuestaPDF{
	my $object			= shift;
	my $arreglocomps	= shift;
	my $cantcomps		= shift;

	# Inicializo PDF 
	my $pdftable 	= new PDF::Table;
	my $directorio = $Ope::Config::dirarchivosPropuestas;
	my $archivo    = $directorio . "Propuesta_Sem" . $object->getProperty('semana') . "_2015.pdf";
 
	my $pdf = new PDF::API2(-file => $archivo);
	my $page = $pdf->page();
	# A4 as defined by PDF::API2 is h=842=297/mm w=595=210/mm for portrait
	# mm = 25.4 / 72 (postscript points per inch)
	$page->mediabox(297/mm, 210/mm);

	$Std::Config::debugging_digikol->ShowOnDebug('Archivo:  ' . $archivo . ' <br>'); 

	

	my $logo= 'G:\Servidor\isa\public_html\share\grafs\logo.gif';
	#my $logo= '//isa-agents/datos/SERVIDOR_APACHE/Isa/public_html/share/grafs/logo.gif';
    $Std::Config::debugging_digikol->ShowOnDebug('LOGO:  ' . $logo . ' <br>');                         


	my $encabezado ; 
	my $curr_page     		= $page;
	my $prev_page     		= $page;
	my $curr_start_y  		= 0;
	my $curr_head_y  		= 0;
	$curr_page_num 		= 1;
	my $page_spawned 		= 1;
    my $next_page_start_y 	= 505; #$curr_start_y ;
    my $next_page_start_y2 	= 505; #$curr_start_y ;

	
	#==================================================================================
	#ZONA : ENCABEZADO DE LA PROPUESTA
	##==================================================================================

    $Std::Config::debugging_digikol->ShowOnDebug('FECHA:  ' . $object->getProperty('fecha_pago_estimada') . ' <br>');                         

	my $obj_fecha = Std::Fecha->new($object->getProperty('fecha_pago_estimada'), 'DB');
		
	$$encabezado[0] = ['', '         PROPUESTA DE PAGO SEMANAL', '', ''];
    $$encabezado[1] = ['N° de Propuesta:'
	                 , $object->getProperty('id_propuesta')
					 , 'Fecha Pago Estimada: '
					 , $obj_fecha->getFecha()];
	$$encabezado[2] = [ '', '', 'Hoja: '
					 , $curr_page_num];
	
	
	###GENERO LLAMADA A TABLA             
	(my $curr_page, $curr_page_num, my $curr_start_y) =  
	                                    pdfPrintEncabezadoPropuesta($pdftable
										                   , $pdf
														   , $curr_page
														   , $encabezado
														   , $logo
	                                                       , $curr_page_num
														   );

         
	 $Std::Config::debugging_digikol->ShowOnDebug('Despues pdfPrintEncabezadoPropuesta -> Numero PAGINA ' . $curr_page_num.  '<br>' );
	 $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y:  ' . $curr_start_y . ' <br>');                         
    
	# Inicio Tabla
	$curr_start_y = 505;
	
	# ==================================================================================
	# FIN ZONA ENCABEZADO
	# ==================================================================================
	
	# ==================================================================================
	# ZONA : DETALLE PROVEEDORES
	# ==================================================================================
	my $bodyImputacion ; 
	my $linea			= 1;
	my $body_index		= 0;
			
	$$bodyImputacion [$body_index] = [ 'Nombre Provee.'
										, 'T_COMP '
										, 'N_COMP'
										, 'Operacion'
										, 'Fecha'
										, 'IMP_$' 
										, 'IMP_U$S'
										, 'DOLARIZADO'
										, 'Estado'
										, 'Antiguedad']; 
#	($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneProp5Col( $pdftable
#																	, $pdf
#																	, $curr_page
#																	, $bodyImputacion
#																	, $curr_start_y
#																	, $next_page_start_y2 
#																	, "#CCCCCC"
#																	);
	$body_index++;
	
	my $importe_to			= "";
	my $unidades			= "";
	my $total_pesos			= 0.00;
	my $importe_pesos		= 0.00;
	my $importe_dolarizado  = 0.00;
	my $importe_dolares		= 0.00;
	my $total_pesos			= 0.00;
	my $total_dolares		= 0.00;
	my $total_dolarizado	= 0.00;
	my $proveedorant		= -1;
	my $eslaprimeravez		= "S";
	my $proveedescant		= "";
	my $total_gral_dolares	= 0.00;
	my $total_gral_pesos	= 0.00;
	my $total_gral_dolarizado	= 0.00;
	
	my $header_bg_color = ""; 
	my $print_at_line	= 30;
	my $print_group     = 30;
	
	###Comprobantes imputados.
	for (my $x_comp = 0; $x_comp <= $cantcomps ; $x_comp++) 
	{
		$Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - Linea:  ' .   $x_comp
                                                     . ' Cbtte ' . $arreglocomps->[$x_comp]{'T_COMP'}
                                                     . ' - ' .  $arreglocomps->[$x_comp]{'N_COMP'}
                                                     . ' <br>');
													 
		if ($arreglocomps->[$x_comp]{'COD_PROVEE'} ne $proveedorant)
		{
			### Cambio de Proveedor
			$Std::Config::debugging_digikol->ShowOnDebug('Proveedor : '. $arreglocomps->[$x_comp]{'COD_PROVEE'}. ' <br>');
			#Actualizo variables para el corte de control por proveedor
			if ( $eslaprimeravez eq "S")
			{
				$eslaprimeravez = "N";
			}else{
					
				$Std::Config::debugging_digikol->ShowOnDebug('Cambie el proveedor. Imprimo totales <br>');
				$Std::Config::debugging_digikol->ShowOnDebug('Proveedorant: ' . $proveedorant . ' <br>');
				$Std::Config::debugging_digikol->ShowOnDebug('Proveedescant: ' . $proveedescant . ' <br>');
				
				#Formateo el nro para que tenga separadores de miles
				my $numero = Number::Format->new(	-thousands_sep   => '.',
											-decimal_point   => ','	,
											-decimal_fill	 => 1,
											-decimal_digits => 2);
				my $total_pesos_fmt			= $numero->format_number($total_pesos);
				my $total_dolares_fmt		= $numero->format_number($total_dolares);
				my $total_dolarizado_fmt	= $numero->format_number($total_dolarizado);
				
				$$bodyImputacion [$body_index] = [ 'Total ' . $proveedescant 
								, ''
								, ''
								, ''    
								, ''
								, $total_pesos_fmt
								, $total_dolares_fmt           
								, $total_dolarizado_fmt
								, '' 
								, '' ]; 
				$body_index++;				
				$$bodyImputacion [$body_index] = [ ' '
								, ''
								, ''
								, ''    
								, ''
								, ''
								, ''          
								, ''
								, '' 
								, '' ]; 

				$body_index++;				

    			$total_gral_dolares 	= $total_gral_dolares  		+ $total_dolares;
				$total_gral_pesos 		= $total_gral_pesos 		+ $total_pesos;
				$total_gral_dolarizado	= $total_gral_dolarizado	+ $total_dolarizado;
						
				$total_dolares 		= 0.00;
				$total_pesos 		= 0.00;
				$total_dolarizado 	= 0.00;
			}
			$proveedorant 	= $arreglocomps->[$x_comp]{'COD_PROVEE'};
			$proveedescant	= $arreglocomps->[$x_comp]{'nom_provee'};
					
		}		

		$importe_to	= $arreglocomps->[$x_comp]{'IMPORTE_TO'};
		$unidades 	= $arreglocomps->[$x_comp]{'UNIDADES'};
		
													 
		if ( $arreglocomps->[$x_comp]{'T_COMP'}	eq 'N/C' or $arreglocomps->[$x_comp]{'T_COMP'}	eq 'O/P'
				or $arreglocomps->[$x_comp]{'T_COMP'}	eq 'PRC')
		{
					$importe_to = $importe_to * -1;
					$unidades 	= $unidades * -1;
		}	
		
		if ( $arreglocomps->[$x_comp]{'MON_CTE'} == 1 )
		{
			# El comprobante está en pesos
			$total_pesos 		= $total_pesos + $importe_to;
			$importe_dolarizado = $importe_to / $arreglocomps->[$x_comp]{'COTIZACION'} ;
			$importe_pesos		= $importe_to;
			$importe_dolares	= 0.00;
		} else {
			# El comprobante está en dolares
			$total_dolares			= $total_dolares + $unidades;
			$importe_dolarizado 	= $unidades ;
			$importe_dolares		= $unidades;
			$importe_pesos			= 0.00;
		}
		$total_dolarizado		= $total_dolarizado + $importe_dolarizado;
		#Formateo el nro para que tenga separadores de miles
		my $numero = Number::Format->new(	-thousands_sep   => '.',
											-decimal_point   => ','	,
											-decimal_fill	 => 1,
											-decimal_digits => 2);
		my $importe_pesos_fmt		= $numero->format_number($importe_pesos);
		my $importe_dolares_fmt		= $numero->format_number($importe_dolares);
		my $importe_dolarizado_fmt	= $numero->format_number($importe_dolarizado);
		
		# if ( $arreglocomps->[$x_comp]{'T_COMP'}	eq 'N/C' or $arreglocomps->[$x_comp]{'T_COMP'}	eq 'O/P'
				# or $arreglocomps->[$x_comp]{'T_COMP'}	eq 'PRC') 
		# {
				# $importe_pesos_fmt 			= "<" . $importe_pesos_fmt 		. ">"; 
				# $importe_dolares_fmt     	= "<" . $importe_dolares_fmt 	. ">"; 
				# $importe_dolarizado_fmt     = "<" . $importe_dolarizado_fmt . ">"; 
		# } 
		my $obj_l_fecha_emis = "";
		if ($x_comp != $cantcomps) {
			my $obj_l_fecha_emis = Std::Fecha->new($arreglocomps->[$x_comp]{'FECHA_EMIS'}, 'DB');
			
			$$bodyImputacion [$body_index] = [ $arreglocomps->[$x_comp]{'nom_provee'} 
									, $arreglocomps->[$x_comp]{'T_COMP'} 
									, $arreglocomps->[$x_comp]{'N_COMP'}
									, $arreglocomps->[$x_comp]{'COD_SECTOR'}     
									, $obj_l_fecha_emis->getFecha()
									, $importe_pesos_fmt
									, $importe_dolares_fmt           
									, $importe_dolarizado_fmt
									, $arreglocomps->[$x_comp]{'ESTADO'}  
									, $arreglocomps->[$x_comp]{'antiguedad'} ]; 
			$body_index++; 
		} else {
			$$bodyImputacion [$body_index] = [ "" 
									, ""
									, ""
									, ""
									, ""
									, "" 
									, ""           
									, ""
									, "" 
									, "" ]; 
			$body_index++; 
		}
		
#		if ($print_at_line == $x_comp) {
#			$Std::Config::debugging_digikol->ShowOnDebug(' Impresion Print at line:  ' .   $print_at_line
#                                                    . ' <br>');
#			($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneProp5Col( $pdftable
#																	, $pdf
#																	, $curr_page
#																	, $bodyImputacion
#																	, $curr_start_y
#																	, $next_page_start_y2 
#																	, "#FFFFFF" # Normal "#FFFFFF" ormalHeader "#CCCCCC"
#																	);
#			$print_at_line++;
#			#Valido si me pase una pagina
#			$bodyImputacion = [];
#			$body_index     = 0; 
#		}

		if ($prev_page != $curr_page) {
		
			$print_at_line = $print_at_line + $print_group;
			$Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - cambio de página. <br>');                         
			


			$$encabezado[0] = ['', '         PROPUESTA DE PAGO SEMANAL', '', ''];
			$$encabezado[1] = ['N° de Propuesta:'
							, $object->getProperty('id_propuesta')
							, 'Fecha Pago Estimada: '
							, $obj_fecha->getFecha()];
			$$encabezado[2] = [  '', '', 'Hoja: '
							, $curr_page_num];
	
	
			#GENERO LLAMADA A TABLA             
			(my $curr_page, $curr_page_num, my $curr_start_y) =  
	                                    pdfPrintEncabezadoPropuesta($pdftable
										                   , $pdf
														   , $curr_page
														   , $encabezado
														   , $logo
	                                                       , $curr_page_num
														   );

         
			$Std::Config::debugging_digikol->ShowOnDebug('Despues pdfPrintEncabezadoOP -> Numero PAGINA ' . $curr_page_num.  '<br>' );
			$Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y:  ' . $curr_start_y . ' <br>');      
            $prev_page   = $curr_page; 
			
			$$bodyImputacion [0] = [ 'Nombre Provee.'
										, 'T_COMP '
										, 'N_COMP'
										, 'Operacion'
										, 'Fecha'
										, 'IMP_$' 
										, 'IMP_U$S'
										, 'DOLARIZADO'
										, 'Estado'
										, 'Antiguedad']; 
			($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneProp5Col( $pdftable
																	, $pdf
																	, $curr_page
																	, $bodyImputacion
																	, $curr_start_y
																	, $next_page_start_y2 
																	, "#CCCCCC"
																	);
		}	
	} ## Fin comprobantes


	#==================================================================================
	#SUB-ZONA : TOTAL GENERAL PROPUESTA
	#==================================================================================	
		
	
	#Formateo el nro para que tenga separadores de miles
	my $numero = Number::Format->new(	-thousands_sep   => '.',
										-decimal_point   => ','	,
										-decimal_fill	 => 1,
										-decimal_digits => 2);
	my $total_gral_pesos_fmt			= $numero->format_number($total_gral_pesos);
	my $total_gral_dolares_fmt		= $numero->format_number($total_gral_dolares);
	my $total_gral_dolarizado_fmt	= $numero->format_number($total_gral_dolarizado);

	$$bodyImputacion [$body_index] = [ 'TOTALES' 
							, '   '
							, '               ' 
							, '     '
							, '          '
							, $total_gral_pesos_fmt
							, $total_gral_dolares_fmt
							, $total_gral_dolarizado_fmt
							, ''
							,'' ]; 

    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y2:  ' . $curr_start_y . ' <br>');                         

	#Agrego linea a linea para controlar el salto de pagina.
	#INICIO MMQT 13-AGO-04
	($curr_page, $curr_start_y, $page_spawned) = pdfPrintZoneProp5Col( $pdftable
																	, $pdf
																	, $curr_page
																	, $bodyImputacion
																	, $curr_start_y
																	, $next_page_start_y2 
																	, "#FFFFF" 
																	, $object->getProperty('id_propuesta')
																	, $obj_fecha->getFecha()
																	);
								
    $Std::Config::debugging_digikol->ShowOnDebug(' GeneroPDFOP - curr_start_y3:  ' . $curr_start_y . ' <br>');                         

	$curr_start_y = $curr_start_y - 5; 

    $Std::Config::debugging_digikol->ShowOnDebug('Grabo PDF: ' . $archivo .  ' <br>');
	$pdf->saveas();

	return $archivo;	

}	

sub   pdfPrintZoneProp5Col {
       my $pdftable 	= shift;
       my $pdf      	= shift;
       my $page     	= shift;
       my $texto 		= shift; 
       my $start_y  	= shift;
       my $next_start_y 	= shift; 
	   my $head_bg_color	= shift; 
	   my $id_propuesta     = shift;
	   my $fecha            = shift;
	   
	 $Std::Config::debugging_digikol->ShowOnDebug('.     pdfPrintZoneProp5Col -> Inicio  <br>');                         
	   my $font_size     = 8; 
	 
	 # Esto es para que si en algun momento la tabla se va a 
	 # crear debajo del area de impresion le demos un inicio 
	 $page->mediabox(297/mm, 210/mm);

	 if ( $start_y <= 60  ) {
		$start_y = $next_start_y;
		$page    =  $pdf->page();
		$page->mediabox(297/mm, 210/mm);
    
	 }

	 my $start_h = (535 - ( 595 - $start_y)); 
 
	 $Std::Config::debugging_digikol->ShowOnDebug('.     pdfPrintZoneProp5Col -> start_y  ' 		. $start_y 		. ' <br>');                         
	 $Std::Config::debugging_digikol->ShowOnDebug('.     pdfPrintZoneProp5Col -> start_h  ' 		. $start_h 		. ' <br>');                         
	 $Std::Config::debugging_digikol->ShowOnDebug('.     pdfPrintZoneProp5Col -> next_start_y  ' 	. $next_start_y . ' <br>');                         
     
	my $header_font = ""; 
	$header_font = "Arial Bold";


	(my $end_page, my $pages_spanned, my $table_bot_y)= $pdftable->table(
				 # required params
				 $pdf,
				 $page,
				 $texto,
				 x => 18/mm,
			    -w => 260/mm,
				 start_y => $start_y,
				 next_y  => $next_start_y,
				 ##-start_h => 400,
				 # 676 Es la posicion de Inicio de Todas las Paginas
				 # 616 es todo lo que quiero imprimir en cada pagina
				 -start_h => $start_h, #616 - ( 676 - $start_y),
				 #-start_h => 500,
				 next_h   => $start_h,
				 # some optional params
				 -padding => 2,
				 padding_right => 4,
				 padding_left  => 4,
				 font_size => $font_size, 
				 #padding_top => 1, 
				 #padding_bottom => 1, 
				 draw_border => 'vline', # tline, hline, vline, bline, all
				 # background_color_odd  => 'lightblue',
				 # background_color_even => "#CCCCCC", #cell background color for even rows
				 new_page_func => sub {
						my $next_page = $pdf->page();
						$next_page->mediabox(297/mm, 210/mm);
						my $pdftable 	= new PDF::Table;

						my $encabezado ; 
						my $curr_page;
						my $pages_spanned;
						my $curr_start_y;
						my $mm = 25.4 / 72;
						
						$$encabezado[0] = ['', '         PROPUESTA DE PAGO SEMANAL', '', ''];
						$$encabezado[1] = ['N° de Propuesta:'
										, $id_propuesta #$object->getProperty('id_propuesta')
										, 'Fecha Pago Estimada: '
										, $fecha #$obj_fecha->getFecha()
										];
						$$encabezado[2] = [  '', '', 'Hoja: '
										, $curr_page_num++];

						# build the table layout
						($curr_page, $pages_spanned, $curr_start_y) = $pdftable->table(
							 # required params
							 $pdf,
							 $next_page,
							 $encabezado,
							 x => 18/mm,
							 -w => 220/mm,
							 start_y => 200/mm, #595
							 next_y  => 200/mm,
							 -start_h => 100,
							 next_h  => 100,
							 # some optional params
							 -padding => 2,
							 padding_right => 3,
							 padding_left  => 3,
							 # Con white no se ven las lineas
							 border_color => 'white',
							 header_props          => { 
								 bg_color   => "#FFFFFF",
								 font       => $pdf->corefont("Arial Bold", -encoding => "latin1"),
								 font_size  => 14,
								 #font_color => "#006600",
								 repeat     => 1,
							 },
							 column_props => [
								{
									min_w => 30/mm,
									justify => "left",
									font => $pdf->corefont("Arial", -encoding => "latin1"),
									font_size => 10,
									#font_color=> 'white',
									#background_color => '#8CA6C5',
								},
								{
									min_w => 100/mm,
									justify => "left",
									font => $pdf->corefont("Arial", -encoding => "latin1"),
									font_size => 10,
									#font_color=> 'white',
									#background_color => '#8CA6C5',
								},
								{
									min_w => 40/mm,
									justify => "left",
									font => $pdf->corefont("Arial", -encoding => "latin1"),
									font_size => 10,
								},
								{
									min_w => 20/mm,                
									justify => "left",
									font => $pdf->corefont("Arial", -encoding => "latin1"),
									font_size => 10,
								},
							 ],
							 cell_props => [
							   [#This is the first(header) row of the table and here wins header_props
							   ],
							   [#Row 2 
							   ],
							   [#Row 3
							   ],
							 ],
						);
						return $next_page;
					},
		         header_props          => { 
		             bg_color   => "#CCCCCC",
		             font       => $pdf->corefont($header_font , -encoding => "latin1"),
		             font_size  => $font_size,
		             repeat     => 1,
		         },
				 column_props => [
					{
						min_w => 60/mm,
						#justify => "center",
						justify => "left",
						font => $pdf->corefont("Arial", -encoding => "latin1"),
						font_size => $font_size,
						#font_color=> 'white',
						#background_color => '#8CA6C5',
					},
					{
						min_w => 16/mm,
						justify => "center",
						font => $pdf->corefont("Arial", -encoding => "latin1"),
						font_size => $font_size,
						#font_color=> 'white',
						#background_color => '#8CA6C5',
					},
					{
						min_w => 25/mm,
						justify => "center",
						font => $pdf->corefont("Arial", -encoding => "latin1"),
						font_size => $font_size,
						#font_color=> 'white',
						#background_color => '#8CA6C5',
					},
					{
						min_w => 18/mm,
						justify 	=> "center",
						font => $pdf->corefont("Arial", -encoding => "latin1"),
						font_size => $font_size,
					},
					{
						min_w => 18/mm,
						justify 	=> "center",
						font 		=> $pdf->corefont("Arial", -encoding => "latin1"),
						font_size 	=> $font_size,
					},
					{
						min_w => 25/mm,
						justify 	=> "right",
						font 		=> $pdf->corefont("Arial", -encoding => "latin1"),
						font_size 	=> $font_size,
					},
					{
						min_w => 25/mm,
						justify 	=> "right",
						font 		=> $pdf->corefont("Arial", -encoding => "latin1"),
						font_size 	=> $font_size,
					},
					{
						min_w => 25/mm,
						justify 	=> "right",
						font 		=> $pdf->corefont("Arial", -encoding => "latin1"),
						font_size 	=> $font_size,
					},
					{
						min_w => 15/mm,
						justify 	=> "center",
						font 		=> $pdf->corefont("Arial", -encoding => "latin1"),
						font_size 	=> $font_size,
					},
					{
						min_w => 21/mm,
						justify 	=> "center",
						font 		=> $pdf->corefont("Arial", -encoding => "latin1"),
						font_size 	=> $font_size,
					}
					],
				 cell_props => [
				   [#This is the first(header) row of the table and here wins header_props
				   ],
				   [#Row 2 
				   ],
				   [#Row 3
				   ],
				   [#Row 4
				   ],
				   [#Row 5
				   ],
				   [#Row 6
				   ],
				   [#Row 7
				   ],
				   [#Row 8
				   ],
				   [#Row 9
				   ],
				   [#Row 10
				   ],				   
				 ],
			);		

	$Std::Config::debugging_digikol->ShowOnDebug('.     pdfPrintZoneOP5Col -> Fin <br>');                         

	return ($end_page, $table_bot_y, $pages_spanned);

}    
	
sub getBotonera {
	my $object 			= shift;
	my $permisos		= shift;
	my $botoneraparam 	= shift;
	my $boton_tipo		= shift;

	my $txtbotonera="";
	my $v_propuesta = "";
	my $message = "";

   	
	$Std::Config::debugging_digikol->ShowOnDebug("En botonera <br>");
	
	if ($botoneraparam eq "FULL")
	    {
		$txtbotonera.="<table width=\"0\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
		$txtbotonera.=" <tr> \n";
		
	 	
		
		# Acción alta
		if (!$permisos->tienepermiso('alta'))
			{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botonagregarnohabilit . 
					"\" width=\"100\" border=\"0\" alt=\"No se puede agregar\"></td>\n";}
		else
			{
				($v_propuesta, $message) = $object->existePropuesta();
				if ( $v_propuesta )
				{
					$txtbotonera.="  <td><img src=\"" . $Seg::Config::botonagregargdeinhab . 
					"\" width=\"100\" border=\"0\" alt=\"No se puede agregar\"></td>\n";
				}else{
					$txtbotonera.="  <td><a href=\"" . $Pag::Config::cgiabmpropuestas . "?action=cargar-fecha\"><img src=\"" . 
						$Seg::Config::botonagregargde . "\" width=\"100\" border=\"0\" alt=\"Agregar\"></a></td>\n";
				}
			}	
		# Acción modificación
		if (!$permisos->tienepermiso('modificacion') or $object->getProperty('estado') eq 'FINAL')
			{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneditargdeinhab . "\" width=\"100\" border=\"0\" alt=\"No se puede modificar\"></td>\n";}
		else
			{$txtbotonera.="  <td><a href=\"" .$Pag::Config::cgiabmpropuestas . "?action=filtros&id_propuesta=" . $object->getProperty('id_propuesta') 
													.  " \"><img src=\"" . $Seg::Config::botoneditargde . "\" width=\"100\" border=\"0\" alt=\"Editar\"></a></td>\n";}
		# Acción baja
		if (!$permisos->tienepermiso('baja') or $object->getProperty('estado') eq 'FINAL')
			{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" width=\"100\" border=\"0\" alt=\"No se puede eliminar\"></td>\n";}
		else
			{$txtbotonera.="  <td><a href=\"javascript:eliminaentidad('" . $object->getProperty('id_propuesta') . "','" . 
																		$object->getProperty('descripcion') . "','" . 
												$Pag::Config::cgiabmpropuestas . "?action=delete&id_propuesta=" . 
												$object->getProperty('id_propuesta')  . 
												 "');\"><img src=\"" . $Seg::Config::botoneliminargde . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></a></td>\n";}
		# Acción consulta
		$txtbotonera.="  <td><a href=\"" . $Pag::Config::cgiabmpropuestas . "?action=consulta\"><img src=\"" . 
							$Seg::Config::botonconsultargde . "\" width=\"100\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		$txtbotonera.="  <td><a href=\"" . $Pag::Config::cgiabmpropuestas . "?action=imprimir&id_propuesta=" . 
							$object->getProperty('id_propuesta') . "\"><img src=\"" . 
								$Seg::Config::botonimprimirgde . "\" width=\"100\" border=\"0\"></a></td>\n";
		$txtbotonera.=" </tr>\n";
		$txtbotonera.="</table>\n";
	    }
	elsif ($botoneraparam eq "INICIAL")
	    {	    	
		
		$Std::Config::debugging_digikol->ShowOnDebug("voy por la botonera inicial <br>");
		$txtbotonera.="<table width=\"0\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
		$txtbotonera.=" <tr> \n";
		
		($v_propuesta, $message) =  $object->existePropuesta();

		$Std::Config::debugging_digikol->ShowOnDebug("Propuesta en curso para edit--> " . $v_propuesta .  "<br>");
		$Std::Config::debugging_digikol->ShowOnDebug("Message para edit --> " . $message .  "<br>");
	 	if ( $v_propuesta )
		{
		 $Std::Config::debugging_digikol->ShowOnDebug("No entiendo");
		 $txtbotonera.="  <td><img src=\"" . $Seg::Config::botonagregargdeinhab . 
			 "\" width=\"100\" border=\"0\" alt=\"No se puede agregar\"></td>\n";
		 }else{
			$txtbotonera.="  <td><a href=\"" . $Pag::Config::cgiabmpropuestas . "?action=cargar-fecha\"><img src=\"" . 
						$Seg::Config::botonagregargde . "\" width=\"100\" border=\"0\" alt=\"Agregar\"></a></td>\n";
		 }
			
		$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneditargdeinhab . "\" width=\"100\" border=\"0\" alt=\"Editar\"></td>\n";
		$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></td>\n";
		$txtbotonera.="  <td><a href=\"" .   $Pag::Config::cgiabmpropuestas . "?action=consulta\"><img src=\"" . 
							$Seg::Config::botonconsultargde . "\" width=\"100\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		$txtbotonera.="  <td><a href=\"javascript:window.print();\"><img src=\"" . 
							$Seg::Config::botonimprimirgde . "\" width=\"100\" border=\"0\"></a></td>\n";
		$txtbotonera.=" </tr>\n";
		$txtbotonera.="</table>\n";
	    }

	return $txtbotonera;
}

sub generoLote {

	my $object	=	shift;
	my $id_lote	=	shift;
	my $desc_lote = shift;
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	## Primero valido que no esté este lote cargado para la propuesta actual.
	my $queryst = '';
	
	$queryst = " SELECT 1 as existe FROM isa_propuesta_lotes WHERE 1=1 " ;
	$queryst .= "  AND id_propuesta 	=  "  . $object->getProperty('id_propuesta');
	$queryst .= "  AND id_lote 			=  "  . $id_lote;
	$queryst .= "  AND desc_lote 		=  '"  . $desc_lote . "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Propuesta: generoLote ***  : ' . $queryst . " --- "  . '<br>');
	my $query_rec = $query->queryrecord($queryst);
	
	if ( $query_rec->{'existe'}  )
	{
		return " El lote ya existe para esta propuesta " ;
	}
	
	## Inserto el lote
	
	$queryst  = " INSERT INTO isa_propuesta_lotes VALUES ( ";
	$queryst .=  $object->getProperty('id_propuesta')  . ",  ";
	$queryst .=  $id_lote . ", ";
	$queryst .=  "'" . $desc_lote . "' )";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Propuesta: insert de Lote *** : ' . $queryst . " --- "  . '<br>');
	my $result = $query->ejecutatran($queryst);
		
	return $result;

}

sub getBotoneraLote{
	my $object 			= shift;
	my $permisos		= shift;
	my $botoneraparam 	= shift;
	my $boton_tipo		= shift;

	my $txtbotonera="";
	my $v_propuesta = "";
	my $message = "";

   	
	$Std::Config::debugging_digikol->ShowOnDebug("En botonera <br>");
	
	if ($botoneraparam eq "FULL")
	    {
		$txtbotonera.="<table width=\"0\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
		$txtbotonera.=" <tr> \n";
		
	 	
		
		# Acción alta
		if (!$permisos->tienepermiso('alta'))
			{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botonagregarnohabilit . 
					"\" width=\"100\" border=\"0\" alt=\"No se puede agregar\"></td>\n";}
		else
			{
				($v_propuesta, $message) = $object->existePropuesta();
				if ( $v_propuesta )
				{
					$txtbotonera.="  <td><img src=\"" . $Seg::Config::botonagregargdeinhab . 
					"\" width=\"100\" border=\"0\" alt=\"No se puede agregar\"></td>\n";
				}else{
					$txtbotonera.="  <td><a href=\"" . $Pag::Config::cgiabmlotes . "?action=cargar-fecha\"><img src=\"" . 
						$Seg::Config::botonagregargde . "\" width=\"100\" border=\"0\" alt=\"Agregar\"></a></td>\n";
				}
			}	
		# Acción modificación
		if (!$permisos->tienepermiso('modificacion') or $object->getProperty('estado') eq 'FINAL')
			{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneditargdeinhab . "\" width=\"100\" border=\"0\" alt=\"No se puede modificar\"></td>\n";}
		else
			{$txtbotonera.="  <td><a href=\"" .$Pag::Config::cgiabmlotes . "?action=filtros&id_propuesta=" . $object->getProperty('id_propuesta') 
													.  " \"><img src=\"" . $Seg::Config::botoneditargde . "\" width=\"100\" border=\"0\" alt=\"Editar\"></a></td>\n";}
		# Acción baja
		if (!$permisos->tienepermiso('baja') or $object->getProperty('estado') eq 'FINAL')
			{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" width=\"100\" border=\"0\" alt=\"No se puede eliminar\"></td>\n";}
		else
			{$txtbotonera.="  <td><a href=\"javascript:eliminaentidad('" . $object->getProperty('id_propuesta') . "','" . 
																		$object->getProperty('descripcion') . "','" . 
												$Pag::Config::cgiabmlotes . "?action=delete&id_propuesta=" . 
												$object->getProperty('id_propuesta')  . 
												 "');\"><img src=\"" . $Seg::Config::botoneliminargde . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></a></td>\n";}
		# Acción consulta
		$txtbotonera.="  <td><a href=\"" . $Pag::Config::cgiabmlotes . "?action=consulta\"><img src=\"" . 
							$Seg::Config::botonconsultargde . "\" width=\"100\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		$txtbotonera.="  <td><a href=\"" . $Pag::Config::cgiabmlotes . "?action=imprimir&id_propuesta=" . 
							$object->getProperty('id_propuesta') . "\"><img src=\"" . 
								$Seg::Config::botonimprimirgde . "\" width=\"100\" border=\"0\"></a></td>\n";
		$txtbotonera.=" </tr>\n";
		$txtbotonera.="</table>\n";
	    }
	elsif ($botoneraparam eq "INICIAL")
	    {	    	
		
		$Std::Config::debugging_digikol->ShowOnDebug("voy por la botonera inicial <br>");
		$txtbotonera.="<table width=\"0\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
		$txtbotonera.=" <tr> \n";
		
		$txtbotonera.="  <td><a href=\"" . $Pag::Config::cgiabmlotes . "?action=cargar-lote\"><img src=\"" . 
						$Seg::Config::botonagregargde . "\" width=\"100\" border=\"0\" alt=\"Agregar\"></a></td>\n";
					
		$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneditargdeinhab . "\" width=\"100\" border=\"0\" alt=\"Editar\"></td>\n";
		$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></td>\n";
		$txtbotonera.="  <td><a href=\"" .   $Pag::Config::cgiabmlotes . "?action=consulta\"><img src=\"" . 
							$Seg::Config::botonconsultargde . "\" width=\"100\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		$txtbotonera.="  <td><a href=\"javascript:window.print();\"><img src=\"" . 
							$Seg::Config::botonimprimirgde . "\" width=\"100\" border=\"0\"></a></td>\n";
		$txtbotonera.=" </tr>\n";
		$txtbotonera.="</table>\n";
	    }

	return $txtbotonera;
}
1;
