#!/usr/bin/perl 
##############################################################################
# Nombre Clase: 	Comprobante_Web
# Ubicación:		Cmp
# Descripción: 		Administra Comprobantes de la Web de Proveedores
#
# Version:				1.00
# Fecha de Release:		05/09/2007
# Autor:				Diego Arcusin
##############################################################################
package Cmp::Comprobantes_Web;
use strict;

use Std::Config;
use Cmp::Config;
use Spreadsheet::WriteExcel;
use REST::Client;
use JSON;
use MIME::QuotedPrint;
use MIME::Base64;
use Data::Dumper;
use Cmp::Usuarios_Web;
use Mail::Sendmail;
use Ope::Config;
use Ope::Operacion;
use Ope::Buque;
use Ope::Documento;


sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_comprobante	= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $id_comprobante ne "") {
		$object->getDatosComprobanteWeb($id_comprobante);
	}
	else {
		$object->inicializoComprobanteWeb();
	}

	return $object;
}

sub getDatosComprobanteWeb {
	my $object		= shift;
	my $id_comprobante	= shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" 
				SELECT c.*, e.id_sucursal 
					FROM cmp_comprobantes_web c , cmp_empresas e 
					WHERE id_comprobante = '" . $id_comprobante . "' 
					  AND c.id_sucursal = e.id_sucursal
			  ";

	$Std::Config::debugging_digikol->ShowOnDebug('Comprobantes_Web.pm : getDatosComprobanteWeb --Query -> ' . $queryst . '<br>');

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_comprobante',	$query_rec->{'id_comprobante'} );
	$object->setProperty('id_sucursal',		$query_rec->{'id_sucursal'} );
	$object->setProperty('cod_provee', 	  	$query_rec->{'cod_provee'} );
	$object->setProperty('cod_tipo_comprobante', $query_rec->{'cod_tipo_comprobante'} );
	$object->setProperty('id_tipo_comp_afip', $query_rec->{'id_tipo_comp_afip'} );
	$object->setProperty('nro_comprobante', $query_rec->{'nro_comprobante'} );
	$object->setProperty('fecha_emision',  	$query_rec->{'fecha_emision'} );
	$object->setProperty('cod_estado',  	$query_rec->{'cod_estado'} );
	$object->setProperty('buque',  			$query_rec->{'buque'} );
	$object->setProperty('operacion',  		$query_rec->{'operacion'} );
	$object->setProperty('observaciones',  	$query_rec->{'observaciones'} );
	$object->setProperty('importe',  		$query_rec->{'importe'} );
	$object->setProperty('importe_total',  	$query_rec->{'importe_total'} );
	$object->setProperty('id_moneda',  		$query_rec->{'id_moneda'} );
	$object->setProperty('cotizacion',  	$query_rec->{'cotizacion'} );
	$object->setProperty('motivo_descarte',	$query_rec->{'motivo_descarte'} );
	$object->setProperty('qr',				$query_rec->{'qr'} );
	$object->setProperty('edit_qr',			$query_rec->{'edit_qr'} );

	return 1;
}

sub GetComprobanteISA{
	my $object		= shift;
	my $id_imagen	= shift;
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT tipo_comp, nro_comp , e.id_sucursal, cod_provee , e.id_sucursal ";
	$queryst.=" FROM cmp_comprobantes_web c , cmp_empresas e";
	$queryst.=" WHERE 1 = 1 "; 
	$queryst.="   AND c.id_sucursal = e.id_sucursal ";
	$queryst.="   AND c.id_imagen  = '" . $id_imagen . "' ";

	$Std::Config::debugging_digikol->ShowOnDebug('Consulta Imagen en BASE Comprobantes ---> ' . $queryst . ' <br>');
	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# retorno esos valores.
	#=======================================
	return ( $query_rec->{'tipo_comp'}, $query_rec->{'nro_comp'}, $query_rec->{'id_sucursal'}, 
				$query_rec->{'cod_provee'},
				$query_rec->{'id_sucursal'}
				);
	
}

sub inicializoComprobanteWeb{
	my $object = shift;

	$object->setProperty('id_sucursal',		'');
	$object->setProperty('cod_provee', 	  	'');
	$object->setProperty('CUIT', 	  		'');
	$object->setProperty('provee_nombre', 	'');
	$object->setProperty('tipo_comp', 	  	'');
	$object->setProperty('nro_comp', 		'');
	$object->setProperty('id_imagen', 	  	'');
	$object->setProperty('fecha_vto',  		'');
	$object->setProperty('fecha_recep', 	'');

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

sub armoHashSucursales {
	my $object      = shift;

	my %hash_sucursales = {};

	my $queryempresas      = Std::Query->new( $object->{'CONEXION'} );

	my $queryst="";
	$queryst .= " 
					SELECT * 
					  FROM cmp_empresas 
				";

	$queryempresas->querymultiple($queryst);
	
	my $arregloempresas	= $queryempresas->getfilas();		   
	my $cantempresas	= $queryempresas->getcantfilas();
	
	for (my $x_empresas=0; $x_empresas<$cantempresas; $x_empresas++)
		 {
			my $id_sucursal = $arregloempresas->[$x_empresas]{'id_sucursal'};
			
			$hash_sucursales{$id_sucursal} = $arregloempresas->[$x_empresas];
		 }
		 
	$object->setProperty('hash_sucursales', \%hash_sucursales);
}


sub getImpuestosTotal{

	my $object      = shift;
	my $action		= shift;
	
	my $queryst="";

	my $tot_impuestos = 0;
	
	$queryst.=" SELECT sum(importe) total_impuestos
					FROM cmp_imp_comprobantes_web 
					WHERE id_comprobante = '" . $object->getProperty('id_comprobante') . " '
				";
	my $query = Std::Query->new( $object->{'CONEXION'} );					
	my $reg_impuestos = $query->queryrecord($queryst);
		  
	if ( $reg_impuestos->{'total_impuestos'} )
    {
		$tot_impuestos =  $reg_impuestos->{'total_impuestos'};
	}
			  
	return 	$tot_impuestos;		
}			  
sub getImpuestosData {
	my $object      = shift;
	my $action		= shift;
	
	my $queryst="";

	my $tot_impuestos = 0;
	
	$queryst.=" SELECT *
					FROM cmp_imp_comprobantes_web 
					WHERE id_comprobante = '" . $object->getProperty('id_comprobante') . "' 
					ORDER BY linea
			  ";

	$Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . ' <br>');
	
	my $queryimpuestos	= Std::Query->new( $object->{'CONEXION'} );
	$queryimpuestos->querymultiple($queryst);
	my $arregloimpuestos	= $queryimpuestos->getfilas();		   
	my $cantimpuestos		= $queryimpuestos->getcantfilas();
			
	my $listado_html	="";
		
	$listado_html .= "<table border=1 cellpadding=1 cellspacing=0 width=\"100%\">\n";
	$listado_html .= "<tr>\n";

	#==== Header de la Columna Linea
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_linea');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Linea');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Tipo de Impuesto
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_tipo_imp');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Impuesto');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Importe
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_importe');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Importe');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Observaciones
	##my $tag = Std::HTMLObject->new();	
	##$tag->setproperty('tipo','celda');
	##$tag->setproperty('name','tit_observaciones');
	##$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	##$tag->setproperty('content','Observaciones');
	##my $atributos=undef;
	##$tag->setproperty('atributos',$atributos);
	##$listado_html.=$tag->gethtml();
	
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
				
	for (my $x_impuestos=0; $x_impuestos<$cantimpuestos; $x_impuestos++)
	 {

		$tot_impuestos += $arregloimpuestos->[$x_impuestos]{'importe'};
		$listado_html .= "<tr>\n";
											
		#==== Detalle de la Columna Linea
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','linea_' . $x_impuestos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arregloimpuestos->[$x_impuestos]{'linea'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		#==== Detalle de la Columna Tipo Impuesto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tipo_' . $x_impuestos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$arregloimpuestos->[$x_impuestos]{'nombre_tipo_impuesto'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
				
		#==== Detalle de la Columna Importe
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','impo_' . $x_impuestos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
		$tag->setproperty('content',$arregloimpuestos->[$x_impuestos]{'importe'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna Observaciones
		##my $tag = Std::HTMLObject->new();	
		##$tag->setproperty('tipo','celda');
		##$tag->setproperty('name','obs_' . $x_impuestos);
		##$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		##$tag->setproperty('content',$arregloimpuestos->[$x_impuestos]{'observaciones'});
		##my $atributos=undef;
		##$tag->setproperty('atributos',$atributos);
		##$listado_html.=$tag->gethtml();
		
		my $content_accion = $object->getBotoneraImp($object->getProperty('id_comprobante'), $arregloimpuestos->[$x_impuestos]{'linea'}, $arregloimpuestos->[$x_impuestos]{'importe'});
		if ( $action eq "view" )
		{
			$content_accion = "";
		}	
		#==== Detalle de la Columna Acciones
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_impuestos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$content_accion);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
		$listado_html.="	</td>\n";
		$listado_html .= "</tr>\n";		
	 }

	$listado_html .= "</table>\n";
	
	$object->setProperty('importe_impuestos', $tot_impuestos);
	if ($tot_impuestos)
		{
			$object->setProperty('tabla_impuestos', $listado_html);
		}
	else
		{
			$object->setProperty('tabla_impuestos', "");
		}
}

sub tablaCargaImpuestos {
	my $object      	= shift;
	my $id_comprobante	= shift;
					 
	
	my $queryst="";

	my $tot_impuestos = 0;
	
	$queryst.=" SELECT *
					FROM isa_comprobantes.dbo.cmp_tipoimpuestos 
					where id_tipo_impuesto not in (select id_tipo_impuesto from isa_comprobantes.dbo.cmp_imp_comprobantes_web where id_comprobante = '".$id_comprobante."')														
					ORDER BY nombre_tipo_impuesto
								 
				   
			  ";

	$Std::Config::debugging_digikol->ShowOnDebug('Query: ' . $queryst . ' <br>');
	
	my $queryimpuestos	= Std::Query->new( $object->{'CONEXION'} );
	$queryimpuestos->querymultiple($queryst);
	my $arregloimpuestos	= $queryimpuestos->getfilas();		   
	my $cantimpuestos		= $queryimpuestos->getcantfilas();
			
	my $listado_html	="";
		
	if ($cantimpuestos > 0){
		$listado_html .= "<table border=1 cellpadding=1 cellspacing=0 width=\"100%\">\n";
		$listado_html .= "<tr>\n";
	
		#==== Header de la Columna Tipo de Impuesto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_tipo_imp');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Impuesto');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Importe
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_importe');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Importe');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Observaciones
		##my $tag = Std::HTMLObject->new();	
		##$tag->setproperty('tipo','celda');
		##$tag->setproperty('name','tit_observaciones');
		##$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		##$tag->setproperty('content','Observaciones');
		##my $atributos=undef;
		##$tag->setproperty('atributos',$atributos);
		##$listado_html.=$tag->gethtml();
		
		$listado_html .= "</tr>\n";
					
		for (my $x_impuestos=0; $x_impuestos<$cantimpuestos; $x_impuestos++)
		{
	
			$tot_impuestos += $arregloimpuestos->[$x_impuestos]{'importe'};
			$listado_html .= "<tr>\n";
												
			#==== Detalle de la Columna Tipo Impuesto
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','nombre_tipo_' . $x_impuestos);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$arregloimpuestos->[$x_impuestos]{'nombre_tipo_impuesto'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Campo importe impuesto
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','hidden');
			$tag->setproperty('name','tipo_impuesto');
			$tag->setproperty('value',$arregloimpuestos->[$x_impuestos]{'id_tipo_impuesto'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
					
			#==== Detalle de la Columna Importe
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','impo_' . $x_impuestos);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
			#==== Campo importe impuesto
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','importe_impuesto');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='8';
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','decimal');
			$campoaux->setproperty('nulos','N');
			$tag->setproperty('content',$campoaux->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Observaciones
			##my $tag = Std::HTMLObject->new();	
			##$tag->setproperty('tipo','celda');
			##$tag->setproperty('name','obs_' . $x_impuestos);
			##$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			##
			###==== Campo observacion
			##my $campoaux = Std::HTMLObject->new();	
			##$campoaux->setproperty('tipo','text');
			##$campoaux->setproperty('name','observaciones_impuesto');
			##$campoaux->setproperty('value','');
			##my $atributos=undef;
			##$atributos->{'size'}='10';
			##$atributos->{'maxlength'}='255';
			##$campoaux->setproperty('atributos',$atributos);
			###$campoaux->setproperty('validacion','uppercase');
			##$campoaux->setproperty('nulos','Y');
			##
			##$tag->setproperty('content',$campoaux->gethtml());
			##my $atributos=undef;
			##$tag->setproperty('atributos',$atributos);
			##$listado_html.=$tag->gethtml();
			
			$listado_html.="	</td>\n";
			$listado_html .= "</tr>\n";		
		}
	
	
		$listado_html .= "</table>\n";
	}
	$object->setProperty('tabla_carga_impuestos', $listado_html);

}


sub getDatosPerIBB {
	my $object      = shift;
	my $action		= shift;
	
	my $queryst="";

	my $tot_impuestos = 0;
	
	$queryst.=" SELECT cw.*, i.*
					FROM cmp_imp_comprobantes_web cw , isa_comprobantes.dbo.cmp_tipoimpuestos i
					WHERE id_comprobante = '" . $object->getProperty('id_comprobante') . " '
					AND cw.id_tipo_impuesto = i.id_tipo_impuesto
					AND i.tipo_impuesto = 'PIBB'
					ORDER BY linea
			  ";

	$Std::Config::debugging_digikol->ShowOnDebug('Comprobantes_Web.pm -->getDatosPerIBB : ' . $queryst . ' <br>');
	
	my $queryimpuestos	= Std::Query->new( $object->{'CONEXION'} );
	$queryimpuestos->querymultiple($queryst);
	my $arregloimpuestos	= $queryimpuestos->getfilas();		   
	my $cantimpuestos		= $queryimpuestos->getcantfilas();
	
	return ($arregloimpuestos, $cantimpuestos);
}

sub getDatosPIVA {
	my $object      = shift;
	my $action		= shift;
	
	my $queryst="";

	my $tot_impuestos = 0;
	
	$queryst.=" SELECT cw.*, i.*
					FROM cmp_imp_comprobantes_web cw , isa_comprobantes.dbo.cmp_tipoimpuestos i
					WHERE id_comprobante = '" . $object->getProperty('id_comprobante') . " '
					AND cw.id_tipo_impuesto = i.id_tipo_impuesto
					AND i.tipo_impuesto = 'PIVA'
					ORDER BY linea
			  ";

	$Std::Config::debugging_digikol->ShowOnDebug('Comprobantes_Web.pm -->getDatosPerIBB : ' . $queryst . ' <br>');
	
	my $queryimpuestos	= Std::Query->new( $object->{'CONEXION'} );
	$queryimpuestos->querymultiple($queryst);
	my $arregloimpuestos	= $queryimpuestos->getfilas();		   
	my $cantimpuestos		= $queryimpuestos->getcantfilas();
	
	return ($arregloimpuestos, $cantimpuestos);
}

sub getDatosPGCIA {
	my $object      = shift;
	my $action		= shift;
	
	my $queryst="";

	my $tot_impuestos = 0;
	
	$queryst.=" SELECT cw.*, i.*
					FROM cmp_imp_comprobantes_web cw , isa_comprobantes.dbo.cmp_tipoimpuestos i
					WHERE id_comprobante = '" . $object->getProperty('id_comprobante') . " '
					AND cw.id_tipo_impuesto = i.id_tipo_impuesto
					AND i.tipo_impuesto = 'PGCIA'
					ORDER BY linea
			  ";

	$Std::Config::debugging_digikol->ShowOnDebug('Comprobantes_Web.pm -->getDatosPerGCIA : ' . $queryst . ' <br>');
	
	my $queryimpuestos	= Std::Query->new( $object->{'CONEXION'} );
	$queryimpuestos->querymultiple($queryst);
	my $arregloimpuestos	= $queryimpuestos->getfilas();		   
	my $cantimpuestos		= $queryimpuestos->getcantfilas();
	
	return ($arregloimpuestos, $cantimpuestos);
}

sub getDatosOtrosImpuestos 
{
	my $object      = shift;
	my $action		= shift;
	
	my $queryst="";

	my $tot_impuestos = 0;
	
	$queryst.=" SELECT cw.*, i.*
					FROM cmp_imp_comprobantes_web cw , isa_comprobantes.dbo.cmp_tipoimpuestos i
					WHERE id_comprobante = '" . $object->getProperty('id_comprobante') . " '
					AND cw.id_tipo_impuesto = i.id_tipo_impuesto
					AND (i.tipo_impuesto is NULL OR i.tipo_impuesto not like 'P%')
					ORDER BY linea
			  ";

	$Std::Config::debugging_digikol->ShowOnDebug('Comprobantes_Web.pm -->getDatosOtrosImpuestos : ' . $queryst . ' <br>');
	
	my $queryimpuestos	= Std::Query->new( $object->{'CONEXION'} );
	$queryimpuestos->querymultiple($queryst);
	my $arregloimpuestos	= $queryimpuestos->getfilas();		   
	my $cantimpuestos		= $queryimpuestos->getcantfilas();
	
	return ($arregloimpuestos, $cantimpuestos);
}

sub getRutaDirSucursal {
	my $object      = shift;
	my $id_sucursal = shift;

	$Std::Config::debugging_digikol->ShowOnDebug('id_sucursal: ' .  $id_sucursal . '<br>');	

	my $hash_ref = $object->{'hash_sucursales'};
	my %hash_sucursales = %$hash_ref;
	
	#print Dumper($hash_sucursales{$id_sucursal}); 

	return $Cmp::Config::dirimagenesweb . "/" . $hash_sucursales{$id_sucursal}{'dir_docum'};
}

sub listoComprobantes {
	my $object      	= shift;
	my $id_sucursal		= shift;
	my $id_imagen		= shift;
	my $cod_provee		= shift;
	my $provee_nombre	= shift;
	my $tipo_provee		= shift;
	my $cuit			= shift;
	my $tipo_comp		= shift;
	my $nro_comp		= shift;
	my $salida			= shift;
	my $fecha_desde		= shift;
	my $fecha_hasta		= shift;
	my $estado			= shift;
	my $permiso_edicion	= shift;
	my $id_operacion	= shift;
	my $tipo_listado	= shift;
	my $cb_adm			= shift;
	my $buque			= shift;

	
	my $queryst="";

	$queryst .= " SELECT *
					FROM cmp_empresas 
					WHERE id_sucursal = '" . $id_sucursal   . "' " ;

	my $query_empresa = Std::Query->new( $object->{'CONEXION'} );					
	my $reg_empresa = $query_empresa->queryrecord($queryst);

	#===========================================
	# ASIGNO TABLA DE PROVEEDORES DE LA SUCURSAL
	#===========================================	
	my $tabla_proveedores = $reg_empresa->{'empresa_base'} . ".dbo.CPA01 as proveedores"; 
	
	my $queryst="";

	$queryst.=" 
				SELECT c.id_sucursal,
					   e.empresa_nombre as empresa,
					   c.cod_provee,
					   proveedores.NOM_PROVEE,
					   proveedores.N_CUIT,
					   c.id_comprobante, 
					   c.id_sucursal, 
					   c.cod_provee, 
					   c.cod_tipo_comprobante, 
					   c.nro_comprobante, 
					   c.fecha_emision, 
					   c.cod_estado, 
					   c.importe, 
					   c.importe_total, 
					   c.qr,
					   c.edit_qr,
					   c.id_moneda,
					   c.buque,
					   c.operacion,
					   c.cotizacion,
					   c.nro_ext_operacion,
			   		   sum(cmp_imp_comprobantes_web.importe) as importe_impuestos
				FROM cmp_comprobantes_web c
						 LEFT JOIN cmp_imp_comprobantes_web ON cmp_imp_comprobantes_web.id_comprobante = c.id_comprobante,
						 cmp_empresas e, " .
						 $tabla_proveedores . "
					WHERE c.id_sucursal = e.id_sucursal
					  AND c.cod_provee  COLLATE Latin1_General_BIN = proveedores.cod_provee COLLATE Latin1_General_BIN
					 
			";
					  
	# Armo where con parametros
    if ($cod_provee  ne "") {
			$queryst.="  AND c.cod_provee like  '%" . $cod_provee   . "%' ";
	}
    if ($provee_nombre  ne "") {
			$queryst.="  AND proveedores.NOM_PROVEE like '%" . $provee_nombre   . "%' ";
	}
    if ($id_sucursal  ne "") {
			$queryst.="  AND c.id_sucursal =   '" . $id_sucursal   . "' ";
	}
	if ($id_imagen  ne "") {
			$queryst.="  AND c.id_comprobante like'%" . $id_imagen . "%' ";
	}
	if ($buque  ne "") {
			$queryst.="  AND c.buque like'%" . $buque . "%' ";
	}
    if ($cuit  ne "") {
			$queryst.="  AND replace( proveedores.N_CUIT, '-', '') = '" . $cuit   . "' ";
	}
	if ($cb_adm  ne "") {
			 $queryst.="  AND proveedores.COD_RUBRO not in ('01')"; #### codigo de proveedores administrativos
	}
	if ($tipo_provee  ne "" && !$cb_adm) {
			$queryst.="  AND proveedores.COD_RUBRO = '" . $tipo_provee   . "' ";
	}
    if ($tipo_comp  eq "FAC") {
			$queryst.="  AND c.cod_tipo_comprobante in  ('FAC','ND') ";
	}
	if ($tipo_comp  eq "NC") {
			$queryst.="  AND c.cod_tipo_comprobante in  ('N/C','NC') ";
	}

    if ($nro_comp  ne "") {
			$queryst.="  AND c.nro_comprobante =   '" . $nro_comp   . "' ";
	}
    if ($fecha_desde ne "")
	{
		 my $fecha_desde_fmt= Std::Fecha->new($fecha_desde);
		 if ($fecha_desde_fmt->esValida())
			 	{$queryst.="  AND CONVERT(date,c.fecha_modificacion) >= '" . $fecha_desde_fmt->getFecha('DB') . "' ";}			
	}

	if ($fecha_hasta ne "")
		{
			 my $fecha_hasta_fmt= Std::Fecha->new($fecha_hasta);
			 if ($fecha_hasta_fmt->esValida())
				 	{$queryst.="  AND CONVERT(date,c.fecha_modificacion) <= '" . $fecha_hasta_fmt->getFecha('DB') . "' ";}			
		}

	if ($estado ne "") {
			$queryst.="  AND c.cod_estado =   '" . $estado   . "' ";
	}
	
	if ($id_operacion ne "") {
			$queryst.="  AND c.operacion =   " . $id_operacion   . " ";
	}
		
	$queryst.=" 
				GROUP BY c.id_sucursal,
						e.empresa_nombre,
						c.cod_provee,
						proveedores.NOM_PROVEE,
						proveedores.N_CUIT,
						c.id_comprobante, 
						c.cod_tipo_comprobante, 
						c.nro_comprobante, 
						c.fecha_emision, 
						c.cod_estado, 
						c.importe,  
						c.importe_total, 
						c.qr, 
						c.edit_qr, 
						c.id_moneda,
						c.buque,
						c.operacion,
						c.cotizacion,
					   c.nro_ext_operacion

						
					   
				ORDER BY fecha_emision ASC, NOM_PROVEE ";	
	$Std::Config::debugging_digikol->ShowOnDebug('Listo Comprobantes Web: ' . $queryst . ' <br>');
	my $querycomprobantes	= Std::Query->new( $object->{'CONEXION'} );
	$querycomprobantes->querymultiple($queryst);
	my $arreglocomprobantes	= $querycomprobantes->getfilas();		   
	my $cantcomprobantes		= $querycomprobantes->getcantfilas();
	my $comprobanteaux = "";

	my $v_combo_comprobantes	= $object->ArmoComboTipoComp();
	my $v_combo_estados 		= $object->ArmoComboEstados();
	my $v_combo_monedas			= $object->ArmoComboMonedas();
			
	my $listado_html	="";

	
	if ( $salida eq 'EX'){
		
		$listado_html = $object->imprimoComprobantesExcel($arreglocomprobantes, $cantcomprobantes);
	}else	
	{
		
		$listado_html .= "<table border=0 cellpadding=1 cellspacing=1 width=\"100%\">\n";
		$listado_html .= "<tr>\n";

		#==== Header de la Columna Code_Provee
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_empresa');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Empresa');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Code_Provee
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Proveedor');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Provee_Nombre
		# my $tag = Std::HTMLObject->new();	
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','tit_provee_nombre');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		# $tag->setproperty('content','Nombre Proveedor');
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Comprobante
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_comprobante');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Comprobante');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Numero Comp
		# my $tag = Std::HTMLObject->new();	
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','tit_nro_comp');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		# $tag->setproperty('content','Numero Comp.');
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();

		#==== Header de la Columna Operacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Operacion');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Fecha Recep
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_fecha_recep');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha Emisión');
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

		#==== Header de la Columna Moneda
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_moneda');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Moneda');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Importe
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_importe');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Importe Total');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		

		#==== Header de la Columna QR
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_qr');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','QR');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Cotizacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_cotizacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Cotización');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Usuario
		# my $tag = Std::HTMLObject->new();	
		# $tag->setproperty('tipo','celda');
		# $tag->setproperty('name','tit_usuario');
		# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		# $tag->setproperty('content','Usuario');
		# my $atributos=undef;
		# $tag->setproperty('atributos',$atributos);
		# $listado_html.=$tag->gethtml();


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
					
		for (my $x_comprobantes=0; $x_comprobantes<$cantcomprobantes; $x_comprobantes++)
		 {

			$listado_html .= "<tr>\n";
			
			# $comprobanteaux = Cmp::Comprobantes->new( $object->{'CONEXION'} ,$arreglocomprobantes->[$x_comprobantes]{'id_sucursal'},
												# $arreglocomprobantes->[$x_comprobantes]{'cod_provee'},
												# $arreglocomprobantes->[$x_comprobantes]{'tipo_comp'},
												# $arreglocomprobantes->[$x_comprobantes]{'nro_comp'});
												
			#==== Detalle de la Columna Empresa
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','empresa_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'empresa'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		
			#==== Cod Proveedor
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name', 'proveedor_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'NOM_PROVEE'} . ' (' . 
										$arreglocomprobantes->[$x_comprobantes]{'cod_provee'} . ')' . ' (' . 
										$arreglocomprobantes->[$x_comprobantes]{'N_CUIT'} . ')');
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
					
			# #==== Detalle de la Columna Proveedor
			# my $tag = Std::HTMLObject->new();	
			# $tag->setproperty('tipo','celda');
			# $tag->setproperty('name','prov_' . $x_comprobantes);
			# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			# $tag->setproperty('content',);
			# my $atributos=undef;
			# $tag->setproperty('atributos',$atributos);
			# $listado_html.=$tag->gethtml();

			###==== Detalle de la Columna CUIT
			##my $tag = Std::HTMLObject->new();	
			##$tag->setproperty('tipo','celda');
			##$tag->setproperty('name','cuit_' . $x_comprobantes);
			##$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			##$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'N_CUIT'});
			##my $atributos=undef;
			##$tag->setproperty('atributos',$atributos);
			##$listado_html.=$tag->gethtml();
			
			#==== Tipo Comprobante
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','comprobante_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'cod_tipo_comprobante'} . '.' . $arreglocomprobantes->[$x_comprobantes]{'nro_comprobante'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
					
			#==== Detalle Nro. Comprobante
			# my $tag = Std::HTMLObject->new();	
			# $tag->setproperty('tipo','celda');
			# $tag->setproperty('name','nro_' . $x_comprobantes);
			# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			# $tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'nro_comprobante'});
			# my $atributos=undef;
			# $tag->setproperty('atributos',$atributos);
			# $listado_html.=$tag->gethtml();
					
			#==== Buque
			
			$Std::Config::debugging_digikol->ShowOnDebug('Operacion: ' .  $arreglocomprobantes->[$x_comprobantes]{'operacion'} . ' <br>');
			
			my $opera = "";
			if ( $arreglocomprobantes->[$x_comprobantes]{'operacion'})
			{
				my $operacionaux = Ope::Operacion->new($object->{'CONEXION'}, $arreglocomprobantes->[$x_comprobantes]{'operacion'});
				my $buqueaux	 = Ope::Buque->new($object->{'CONEXION'}, $operacionaux->getProperty('id_buque'));
				$opera 				= $operacionaux->getProperty('nro_ext_operacion') . ' - ' . $buqueaux->getProperty('nombre');
			} elsif  ($arreglocomprobantes->[$x_comprobantes]{'buque'} ne '')
			{
				$opera 		= $arreglocomprobantes->[$x_comprobantes]{'buque'};
			}else{
				$opera 		= $arreglocomprobantes->[$x_comprobantes]{'nro_ext_operacion'};
			}
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','buque_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content', $opera);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna Fecha Recepción
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cuit_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'fecha_emision'});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna Estado
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','estado_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$v_combo_estados->getdescripcion($arreglocomprobantes->[$x_comprobantes]{'cod_estado'}));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Moneda
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','importe_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$v_combo_monedas->getdescripcion($arreglocomprobantes->[$x_comprobantes]{'id_moneda'}));			
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();

			#==== Detalle de la Columna Importe	
			my $importe_total = $arreglocomprobantes->[$x_comprobantes]{'importe_total'};
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','importe_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$importe_total);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la QR
			my $qr;
			if ($arreglocomprobantes->[$x_comprobantes]{'qr'} eq '1'){
				if ($arreglocomprobantes->[$x_comprobantes]{'edit_qr'} eq '1'){
					$qr = "EDITADO";
				}else{
					$qr = "SI";
				}
			}else{
				$qr = "NO";
			}
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','qr_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$qr);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			
			my $edicion_activa = 0;
			if (($arreglocomprobantes->[$x_comprobantes]{'cod_estado'} ne "CA") 
					&& ($arreglocomprobantes->[$x_comprobantes]{'cod_estado'} ne "TA") 
					&& ($arreglocomprobantes->[$x_comprobantes]{'cod_estado'} ne "DE") 
					&&  ($permiso_edicion) 
					
				)		### ACA HAY QUE AGREGAR EL ESTADO DE OC GENERADA
				{
					$edicion_activa = 1;
				}
				
			#==== Detalle de la Columna Usuario
			# my $tag = Std::HTMLObject->new();	
			# $tag->setproperty('tipo','celda');
			# $tag->setproperty('name','usuario_' . $x_comprobantes);
			# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			# $tag->setproperty('content', $arreglocomprobantes->[$x_comprobantes]{'usuario'} );
			# my $atributos=undef;
			# $tag->setproperty('atributos',$atributos);
			# $listado_html.=$tag->gethtml();
			
			#==== cotizacion
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','cotizacion_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content',$arreglocomprobantes->[$x_comprobantes]{'cotizacion'});			
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna Acciones
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','acciones_' . $x_comprobantes);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$object->getBotoneraListado($arreglocomprobantes->[$x_comprobantes]{'id_comprobante'},$edicion_activa, $tipo_listado,
																	$arreglocomprobantes->[$x_comprobantes]{'id_sucursal'}));
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			
			$listado_html.="	</td>\n";
			$listado_html .= "</tr>\n";		
		 }

		$listado_html .= "</table>\n";
	}	
	my $retorno = ""; 
	if ($cantcomprobantes == 0)
		{$retorno = "No hay comprobantes.";}
	else
		{$retorno = $listado_html;}

	return $retorno;
}

sub getBotoneraListado{
	my $object 			= shift;
	my $id_comprobante 	= shift;
	my $edicion_activa 	= shift;
	my $tipo_listado	= shift;
	my $id_sucursal		= shift;

	my $txt_botonera="";
	
	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";
	$txt_botonera.="	  <td>\n";

	### Seteo imagen para el boton Ver o Consultar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_view');
	$tagimgview->setproperty('alt','Ver Comprobante');
		
	my $atributos=undef;
	$atributos->{'height'}='25';
	$atributos->{'border'}='0';
	$tagimgview->setproperty('src',$Std::Theme::botonconsultar);
	$tagimgview->setproperty('atributos',$atributos);
	
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	
	$Std::Config::debugging_digikol->ShowOnDebug('getBotoneraListado: ' . $tipo_listado . ' <br>');
	$Std::Config::debugging_digikol->ShowOnDebug('getBotoneraListado: ' . $id_sucursal . ' <br>');
	$Std::Config::debugging_digikol->ShowOnDebug('getBotoneraListado: ' . $Ope::Config::dirimagenes_ar . ' <br>');
	my $link_href;
	my $path;
	
	if ( $tipo_listado eq 'I')
	{
		# Armo celda de Visualizacion
		$Std::Config::debugging_digikol->ShowOnDebug('getBotoneraListado adentro : ' . $tipo_listado . ' <br>');
		
		if ( $id_sucursal eq 1 || $id_sucursal eq 7 )
		{
			my $new_path = Ope::Documento->getImgRouteView($Cmp::Config::prefijo_img_web.$id_comprobante);
			$linktag->setproperty('href',  $new_path ) ;
		}elsif 	($id_sucursal eq 2)
		{
			$link_href = $Ope::Config::dirimagenes_uk . "/" . $Cmp::Config::prefijo_img_web . $id_comprobante . "." . $Ope::Config::ext_img;
			if (-e $link_href) {
				$path = $link_href;
			} else {
				$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_uk . '/' . $Cmp::Config::prefijo_img_web . $id_comprobante . '.' . $Cmp::Config::ext_img_web;
			}
			$linktag->setproperty('href',  $path ) ;
		}elsif 	( $id_sucursal eq 3)
		{
			$link_href = $Ope::Config::dirimagenes_uy . "/" . $Cmp::Config::prefijo_img_web . $id_comprobante . "." . $Ope::Config::ext_img;
			if (-e $link_href) {
				$path = $link_href;
			} else {
				$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_uy . '/' . $Cmp::Config::prefijo_img_web . $id_comprobante . '.' . $Cmp::Config::ext_img_web;
			}
			$linktag->setproperty('href',  $path ) ;
		}
	} else 
	{
		$Std::Config::debugging_digikol->ShowOnDebug('getBotoneraListado falso: ' . $tipo_listado . ' <br>');
		$linktag->setproperty('href',  $Cmp::Config::cgiabmcomprobantesweb . "?action=view&id_comprobante=" . $id_comprobante ) ;
	}	
	#$linktag->setproperty('href', $Ope::Config::cgiviewimagenes . "?action=view&id=" . $id_imagen);
	$linktag->setproperty('content',$tagimgview->gethtml());
	my $atributos=undef;
	$atributos->{'target'}='_blank';
	$linktag->setproperty('atributos',$atributos);
			
	
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','view');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content',$linktag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	$txt_botonera.="	  </td><td>\n";
	
	### Seteo imagen para el boton Editar
	my $tagimgedit	= Std::HTMLObject->new();
	$tagimgedit->setproperty('tipo','img');
	$tagimgedit->setproperty('name','img_edit');
	$tagimgedit->setproperty('alt','Editar comprobante');

	if ($edicion_activa )
		{$tagimgedit->setproperty('src',$Std::Theme::botoneditar);}
	else
		{$tagimgedit->setproperty('src',$Std::Theme::botoneditarinhab);}
	
	my $atributos=undef;
	$atributos->{'height'}='25';
	$atributos->{'border'}='0';		
	$tagimgedit->setproperty('atributos',$atributos);
			
	# Armo celda de Edicion
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkedit');
	$linktag->setproperty('href',  $Cmp::Config::cgiabmcomprobantesweb . "?action=edit&id_comprobante=" . $id_comprobante );
	$linktag->setproperty('content',$tagimgedit->gethtml());
	
	my $atributos=undef;
	$atributos->{'target'}='_blank';
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','edit');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	
	if ($edicion_activa )
		{$tag->setproperty('content',$linktag->gethtml());}
	else
		{$tag->setproperty('content',$tagimgedit->gethtml());}
		
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	$txt_botonera.="	  </td>\n";	
	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

sub getBotoneraImp {
	my $object 			= shift;
	my $id_comprobante 	= shift;
	my $linea 			= shift;
	my $importe_imp 	= shift;

	my $txt_botonera="";
	
	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	### Seteo imagen para el boton Eliminar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_delete');
	$tagimgview->setproperty('alt','Eliminar Item');
		
	my $atributos=undef;
	$atributos->{'height'}='25';
	$atributos->{'border'}='0';
	$tagimgview->setproperty('src',$Std::Theme::botoneliminar);
	$tagimgview->setproperty('atributos',$atributos);
			
	# Armo celda de Eliminar
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	$linktag->setproperty('href',  $Cmp::Config::cgiabmcomprobantesweb . "?action=removeimp&id_comprobante=" . $id_comprobante . "&linea=" . $linea . "&importe_imp=" . $importe_imp ) ;
	$linktag->setproperty('content',$tagimgview->gethtml());
	my $atributos=undef;
	#$atributos->{'target'}='_blank';
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','remove');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content',$linktag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();
	
	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

sub getBotonera() {
	my $object 	= shift;

	my $txt_botonera="";

	### Seteo imagen para el boton Editar comprobante
	my $tagimgedit 	= Std::HTMLObject->new();
	$tagimgedit->setproperty('tipo','img');
	$tagimgedit->setproperty('name','img_edit');
	$tagimgedit->setproperty('alt','Editar comprobante');

	### Seteo imagen para el boton Editar Inhabilitado
	my $tagimgeditinhab 	= Std::HTMLObject->new();
	$tagimgeditinhab->setproperty('tipo','img');
	$tagimgeditinhab->setproperty('name','img_edit');
	$tagimgeditinhab->setproperty('alt','No se puede editar el comprobante');

	### Seteo imagen para el boton Ver o Consultar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_view');
	$tagimgview->setproperty('alt','Consulta de Cotizaciones');

	### Seteo imagen para el boton Asociar OC
	# my $tagimgasociaroc	= Std::HTMLObject->new();
	# $tagimgasociaroc->setproperty('tipo','img');
	# $tagimgasociaroc->setproperty('name','img_asociaroc');
	# $tagimgasociaroc->setproperty('alt','Asociar a OC');

	# ### Seteo imagen para el boton Asociar Inhabilitado
	# my $tagimgasociarocinhab = Std::HTMLObject->new();
	# $tagimgasociarocinhab->setproperty('tipo','img');
	# $tagimgasociarocinhab->setproperty('name','img_asociarocinhab');
	# $tagimgasociarocinhab->setproperty('alt','No se puede asociar a OC este comprobante');

	### Seteo imagen para el boton Cerrar
	my $tagimgcerrar	= Std::HTMLObject->new();
	$tagimgcerrar->setproperty('tipo','img');
	$tagimgcerrar->setproperty('name','img_cerrar');
	$tagimgcerrar->setproperty('alt','Cerrar esta Operación');

	### Seteo imagen para el boton Cerrar Inhabilitado
	my $tagimgcerrarinhab	= Std::HTMLObject->new();
	$tagimgcerrarinhab->setproperty('tipo','img');
	$tagimgcerrarinhab->setproperty('name','img_cerrarinhab');
	$tagimgcerrarinhab->setproperty('alt','No se puede cerrar esta Operación');

	### Seteo imagen para el boton confirmar
	my $tagimgconfirmar	= Std::HTMLObject->new();
	$tagimgconfirmar->setproperty('tipo','img');
	$tagimgconfirmar->setproperty('name','img_confirmar');
	$tagimgconfirmar->setproperty('alt','confirmar este comprobante');

	### Seteo imagen para el boton confirmar Inhabilitado
	my $tagimgconfirmarinhab	= Std::HTMLObject->new();
	$tagimgconfirmarinhab->setproperty('tipo','img');
	$tagimgconfirmarinhab->setproperty('name','img_confirmarinhab');
	$tagimgconfirmarinhab->setproperty('alt','No se puede confirmar este comprobante');

	### Seteo imagen para el boton descartar
	my $tagimgdescartar	= Std::HTMLObject->new();
	$tagimgdescartar->setproperty('tipo','img');
	$tagimgdescartar->setproperty('name','img_descartar');
	$tagimgdescartar->setproperty('alt','descartar este comprobante');

	### Seteo imagen para el boton descartar Inhabilitado
	my $tagimgdescartarinhab	= Std::HTMLObject->new();
	$tagimgdescartarinhab->setproperty('tipo','img');
	$tagimgdescartarinhab->setproperty('name','img_descartarinhab');
	$tagimgdescartarinhab->setproperty('alt','No se puede descartar este comprobante');

	my $atributos=undef;
	$atributos->{'height'}='25';
	$atributos->{'border'}='0';

	$tagimgedit->setproperty('src',$Std::Theme::botoneditargde);
	$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditargdeinhab);
	# $tagimgasociaroc->setproperty('src',$Std::Theme::botonasociarocgde);
	# $tagimgasociarocinhab->setproperty('src',$Std::Theme::botonasociarocgdeinhab);
	$tagimgconfirmar->setproperty('src',$Std::Theme::botonrevisadogde);
	$tagimgconfirmarinhab->setproperty('src',$Std::Theme::botonrevisadogdeinhab);
	$tagimgdescartar->setproperty('src',$Std::Theme::botondescartargde);
	$tagimgdescartarinhab->setproperty('src',$Std::Theme::botondescartargdeinhab);

	$tagimgedit->setproperty('atributos',$atributos);
	$tagimgeditinhab->setproperty('atributos',$atributos);
	$tagimgview->setproperty('atributos',$atributos);
	# $tagimgasociaroc->setproperty('atributos',$atributos);
	# $tagimgasociarocinhab->setproperty('atributos',$atributos);
	$tagimgconfirmar->setproperty('atributos',$atributos);
	$tagimgconfirmarinhab->setproperty('atributos',$atributos);
	$tagimgdescartar->setproperty('atributos',$atributos);
	$tagimgdescartarinhab->setproperty('atributos',$atributos);

	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";


	# Armo celda de Confirmar (Solo si todavía no fue descartado o ya fue procesado)
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkconfirmar');
	$linktag->setproperty('href', "javascript:confirmaurl('¿Confirma el comprobante " . $object->getProperty('id_comprobante') . "?' ,'" . $Cmp::Config::cgiabmcomprobantesweb . "?action=setenproceso&id_comprobante=" . $object->getProperty('id_comprobante') . "');");
	$linktag->setproperty('content',$tagimgconfirmar->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','confirmar');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	if  (($object->getProperty('operacion'))  && ( $object->getProperty('cod_estado') ne 'PR' ) && ( $object->getProperty('cod_estado') ne 'DE' ) 
							&& ( $object->getProperty('cod_estado') ne 'CA' ) && ( $object->getProperty('cod_estado') ne 'TA' ))
		{$tag->setproperty('content',$linktag->gethtml());}
	else
		{$tag->setproperty('content',$tagimgconfirmarinhab->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();
	
	# Armo celda de Descarte (Solo si todavía no fue descartado)
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkdescartar');
	$linktag->setproperty('href', "javascript:confirmaurl('¿Confirma el descarte del comprobante " . $object->getProperty('id_comprobante') . "?' ,'" . $Cmp::Config::cgiabmcomprobantesweb . "?action=para_descartar&id_comprobante=" . $object->getProperty('id_comprobante') . "');");
	$linktag->setproperty('content',$tagimgdescartar->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','descartar');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	if  (( $object->getProperty('cod_estado') ne 'DE' ) && ( $object->getProperty('cod_estado') ne 'CA' ) && ( $object->getProperty('cod_estado') ne 'TA' ))
		{$tag->setproperty('content',$linktag->gethtml());}
	else
		{$tag->setproperty('content',$tagimgdescartarinhab->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	# Armo celda para Asociar a Orden de Compra
	# my $linktag = Std::HTMLObject->new();
	# $linktag->setproperty('tipo', 'link');
	# $linktag->setproperty('name', 'linkasociaroc');
	# $linktag->setproperty('href', $Cmp::Config::cgiabmcomprobantesweb . "?action=asociaroc&id_comprobante=" . $object->getProperty('id_comprobante'));
	# $linktag->setproperty('content',$tagimgasociaroc->gethtml());
	# my $atributos=undef;
	# $linktag->setproperty('atributos',$atributos);

	# my $tag = Std::HTMLObject->new();
	# $tag->setproperty('tipo','celda');
	# $tag->setproperty('name','asociaroc');
	# $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	# if  (($object->getProperty('operacion')) && ( $object->getProperty('cod_estado') ne 'DE' ) && ( $object->getProperty('cod_estado') ne 'CA' ))
		# {$tag->setproperty('content',$linktag->gethtml());}
	# else
		# {$tag->setproperty('content',$tagimgasociarocinhab->gethtml());}
	# my $atributos=undef;
	# $tag->setproperty('atributos',$atributos);
	# $txt_botonera.=$tag->gethtml();

	# Armo celda de Edición (Solo si está en etapa de comprobante) y es la botonera grande
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkeditar');
	$linktag->setproperty('href', $Cmp::Config::cgiabmcomprobantesweb . "?action=edit&id_comprobante=" . $object->getProperty('id_comprobante'));
	$linktag->setproperty('content',$tagimgedit->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','editar');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	## -- Siempre se puede editar la cabecera de las operaciones!. -- MMQ 28102011
	if  (( $object->getProperty('cod_estado') ne 'DE' ) && ( $object->getProperty('cod_estado') ne 'CA' )
					 && ( $object->getProperty('cod_estado') ne 'TA' ))
		{
		$tag->setproperty('content',$linktag->gethtml());
		}
	else
		{$tag->setproperty('content',$tagimgeditinhab->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

sub descartar {
	my $object = shift;
	my $motivo = shift; 
	my $errores="";

	$Std::Config::debugging_digikol->ShowOnDebug( 'Descarto Comprobante: ' . $object->getProperty('id_comprobante') . ' ....');

	### PREPARO EL LLAMADO AL WEB SERVICE
	my $headers = {'Content-type' => 'application/x-www-form-urlencoded'};
	my $client = REST::Client->new();

	my $usuario_web_aux = Cmp::Usuarios_Web->new();
	$client->addHeader('X-ISA-API-KEY', $usuario_web_aux->setApiKey($object->getProperty('id_sucursal'))); #### IMPORTANTE YA QUE ESTO ES LA CLAVE QUE AUTENTICA
	$client->setHost($usuario_web_aux->setWebService($object->getProperty('id_sucursal')));
	
	use Encode qw(encode);
	$motivo = encode('UTF-8', $motivo);
	### LLAMO AL WEBSERVICE DE ACTUALIZACION DE ESTADO DE COMPROBANTE
	
	my $id_comprobante = $object->getProperty('id_comprobante');
	if ($object->getProperty('id_sucursal') eq 10){
		$id_comprobante = substr($id_comprobante, 1);
	}
	
	$client->POST('/isa_api/CambioEstadoComprobante', 'id_comprobante=' . $id_comprobante . '&cod_estado=DE&motivo=' . $motivo, $headers);

	my $response = &from_json($client->responseContent());
	
	if ($response->{'estado'} eq "error")
	{
		$object->setProperty( 'error_message', $response->{'msg'} );
		return 0;
	}

	#print "<hr>Cambio el estado!!! ";
	#print "---> Respuesta Completa: ";
	#print Dumper($response);			
	
	#===========================================
	# CAMBIO EL ESTADO EN LA BASE
	#===========================================
	my $txtconsulta  = "
						UPDATE cmp_comprobantes_web
							SET cod_estado	= 'DE' , 
							motivo_descarte = '" . $motivo . "' 
							WHERE id_comprobante 	= '" . $object->getProperty('id_comprobante') . "'
					";
	my $query = Std::Query->new( $object->{'CONEXION'} );
	$query->ejecuta($txtconsulta);	
	
	$object->setProperty('motivo_descarte', $motivo ) ;
	
	##&mandoMail( $object);
	
	return 1;
}
sub setentango {
	my $object = shift;
		
	#===========================================
	# CAMBIO EL ESTADO EN LA BASE
	#===========================================
	my $txtconsulta  = "
						UPDATE cmp_comprobantes_web
							SET cod_estado	= 'TA' 
						WHERE id_comprobante 	= '" . $object->getProperty('id_comprobante') . "'
					";
	$Std::Config::debugging_digikol->ShowOnDebug( 'Comprobantes_Web.pm: setentango -- 
								actualizo a estado (EN TANGO - TA ) --> ' . $txtconsulta . ' -- ' );
	my $query = Std::Query->new( $object->{'CONEXION'} );
	$query->ejecuta($txtconsulta);	
	
	return 1;
}

sub borraImpuesto {
	my $object 			= shift;
	my $linea_aux 		= shift;
	my $importe_imp 	= shift;
	
	my $errores="";

	$Std::Config::debugging_digikol->ShowOnDebug( 'Borro linea de impuesto comprobante: ' . $object->getProperty('id_comprobante') . ' linea: ' . $linea_aux . ' ....');

	### PREPARO EL LLAMADO AL WEB SERVICE
	my $headers = {'Content-type' => 'application/x-www-form-urlencoded'};
	my $client = REST::Client->new();

	my $usuario_web_aux = Cmp::Usuarios_Web->new();
	$client->addHeader('X-ISA-API-KEY', $usuario_web_aux->setApiKey($object->getProperty('id_sucursal'))); #### IMPORTANTE YA QUE ESTO ES LA CLAVE QUE AUTENTICA
	$client->setHost($usuario_web_aux->setWebService($object->getProperty('id_sucursal')));
	
	my $id_comprobante = $object->getProperty('id_comprobante');
	if ($object->getProperty('id_sucursal') eq 10){
		$id_comprobante = substr($id_comprobante, 1);
	}
	

	### LLAMO AL WEBSERVICE DE ACTUALIZACION DE ESTADO DE COMPROBANTE
	$client->POST('/isa_api/BajaImpComprobante', 'id_comprobante=' . $id_comprobante . '&linea=' . $linea_aux, $headers);

	my $response = &from_json($client->responseContent());
	
	if ($response->{'estado'} eq "error")
	{
		$object->setProperty( 'error_message', $response->{'msg'} );
		return $response->{'msg'};
	}
	#===========================================
	# CAMBIO EL ESTADO EN LA BASE
	#===========================================
	my $txtconsulta  = "
						DELETE FROM cmp_imp_comprobantes_web
							WHERE id_comprobante 	= '" . $object->getProperty('id_comprobante') . "'
							  AND linea = " . $linea_aux . "
					";

	my $query = Std::Query->new( $object->{'CONEXION'} );
	$query->ejecuta($txtconsulta);	
	
	##UPDATE IMPORTE TOTAL
	##my $txtconsulta  = "
	##					UPDATE cmp_comprobantes_web
	##					set importe_total = importe_total - " . $importe_imp . "
	##					WHERE id_comprobante = '" . $object->getProperty('id_comprobante') . "';
	##						";
	##
	##$query->ejecuta($txtconsulta);	
	return 1;
}

sub setenproceso {
	my $object = shift;
	my $errores="";

	$Std::Config::debugging_digikol->ShowOnDebug( 'Seteo en proceso comprobante: ' . $object->getProperty('id_comprobante') . ' ....');

	if ( $object->getProperty('cod_estado') ne 'TA')
	{
		### PREPARO EL LLAMADO AL WEB SERVICE
		my $headers = {'Content-type' => 'application/x-www-form-urlencoded'};
		my $client = REST::Client->new();

		my $usuario_web_aux = Cmp::Usuarios_Web->new();
		$client->addHeader('X-ISA-API-KEY', $usuario_web_aux->setApiKey($object->getProperty('id_sucursal'))); #### IMPORTANTE YA QUE ESTO ES LA CLAVE QUE AUTENTICA
		$client->setHost($usuario_web_aux->setWebService($object->getProperty('id_sucursal')));

		my $id_comprobante = $object->getProperty('id_comprobante');
		if ($object->getProperty('id_sucursal') eq 10){
			$id_comprobante = substr($id_comprobante, 1);
		}
		
		my $id_comprobante_ws = $id_comprobante;
		$id_comprobante_ws =~ s/c//gi;
	
		### LLAMO AL WEBSERVICE DE ACTUALIZACION DE ESTADO DE COMPROBANTE
		$client->POST('/isa_api/CambioEstadoComprobante', 'id_comprobante=' . $id_comprobante_ws . '&cod_estado=PR', $headers);

		my $response = &from_json($client->responseContent());
	
		# print "<hr>Cambio el estado!!! ";
		# print "---> Respuesta Completa: ";
		# print Dumper($response);	
	
		if ($response->{'estado'} eq "error")
		{
			$object->setProperty( 'error_message', $response->{'msg'} );
			return 0;
		}
	}
	#print "<hr>Cambio el estado!!! ";
	#print "---> Respuesta Completa: ";
	#print Dumper($response);			
	
	#===========================================
	# CAMBIO EL ESTADO EN LA BASE
	#===========================================
	my $txtconsulta  = "
						UPDATE isa_comprobantes.dbo.cmp_comprobantes_web
							SET cod_estado	= 'PR' 
							WHERE id_comprobante 	= '" . $object->getProperty('id_comprobante') . "'
					";

	my $query = Std::Query->new( $object->{'CONEXION'} );
	$query->ejecuta($txtconsulta);	
	
	return 1;
}

sub actualizoComprobante {
	my $object = shift;
	my $errores="";

	$Std::Config::debugging_digikol->ShowOnDebug( 'Actualizando comprobante: ' . $object->getProperty('id_comprobante') . ' ....');

	### PREPARO EL LLAMADO AL WEB SERVICE
	my $headers = {'Content-type' => 'application/x-www-form-urlencoded'};
	my $client = REST::Client->new();

	my $usuario_web_aux = Cmp::Usuarios_Web->new();
	$client->addHeader('X-ISA-API-KEY', $usuario_web_aux->setApiKey($object->getProperty('id_sucursal'))); #### IMPORTANTE YA QUE ESTO ES LA CLAVE QUE AUTENTICA
	$client->setHost($usuario_web_aux->setWebService($object->getProperty('id_sucursal')));

	$Std::Config::debugging_digikol->ShowOnDebug( 'Webservice seteado: ' .  $usuario_web_aux->setWebService($object->getProperty('id_sucursal')));

	my $fechaaux = Std::Fecha->new($object->getProperty('fecha_emision'));
	
	$Std::Config::debugging_digikol->ShowOnDebug( 'Actualizando comprobante: ' .  $fechaaux->getFecha("%Y-%m-%d") . ' ....');

	### LLAMO AL WEBSERVICE DE ACTUALIZACION DE ESTADO DE COMPROBANTE
	
	use Encode qw(encode);
	my $observaciones = encode('UTF-8', $object->getProperty('observaciones'));

	my $id_comprobante = $object->getProperty('id_comprobante');
	if ($object->getProperty('id_sucursal') eq 10){
		$id_comprobante = substr($id_comprobante, 1);
	}
	
	my $parametros =  'id_comprobante=' 		. $id_comprobante .
					 '&cod_tipo_comprobante=' 	. $object->getProperty('cod_tipo_comprobante') . 
					 '&id_tipo_comp_afip=' 		. $object->getProperty('id_tipo_comp_afip') . 
					 '&nro_comprobante='	 	. $object->getProperty('nro_comprobante') . 
					 '&fecha_emision=' 			. $fechaaux->getFecha("%Y-%m-%d") . 
					 '&buque=' 					. $object->getProperty('buque') . 
					 '&importe_total=' 			. $object->getProperty('importe_total') . 
					 '&cotizacion=' 			. $object->getProperty('cotizacion') . 
					 '&observaciones=' 			. $observaciones . 
					 '&id_moneda=' 				. $object->getProperty('id_moneda');
	
	
	$client->POST('/isa_api/ModificacionCabComprobante', $parametros, $headers);

	#$client->POST('/isa_api/ModificacionCabComprobante', 'id_comprobante=' . $object->getProperty('id_comprobante') . '&cod_estado=DE&motivo=' . $motivo, $headers);

	my $response = &from_json($client->responseContent());
	
	##print "<hr>Cambio el estado!!! ";
	##print "---> Respuesta Completa: ";
	##print Dumper($response);
	
	if ($response->{'estado'} eq "error")
	{
		$object->setProperty( 'error_message', $response->{'msg'} );
		return 0;
	}

	#===========================================
	# CAMBIO EL ESTADO EN LA BASE
	#===========================================
	my $txtconsulta  = "
						UPDATE cmp_comprobantes_web
							SET nro_comprobante = '" . 	$object->getProperty('nro_comprobante') . "',
								fecha_emision = '" . 	$object->getProperty('fecha_emision') . "',
								buque = '" . 			$object->getProperty('buque') . "',
								operacion = '" . 		$object->getProperty('operacion') . "',
								observaciones = '" . 	$observaciones . "',
								importe_total = '" . 	$object->getProperty('importe_total') . "',
								cotizacion = '" . 		$object->getProperty('cotizacion') . "',
								cod_tipo_comprobante = '" . $object->getProperty('cod_tipo_comprobante') . "',
								id_tipo_comp_afip 		= '" . $object->getProperty('id_tipo_comp_afip') . "',
								id_moneda = " . 		$object->getProperty('id_moneda') . ",
								cod_provee = '" . 		$object->getProperty('cod_provee') . "'
						WHERE id_comprobante = '" . 		$object->getProperty('id_comprobante')."'" ;


	my $query = Std::Query->new( $object->{'CONEXION'} );
	$Std::Config::debugging_digikol->ShowOnDebug( 'Actualizando comprobante en Base de comprobantes -->  ' . $txtconsulta . ' ....');																															  
	$query->ejecuta($txtconsulta);	
	
	return;
}

sub addImpuesto {
	my $object = shift;
	my $tipo_imp = shift;
	my $importe_imp = shift;
	my $obs_imp = shift;

	my $errores="";

	###my $v_combo_tipo_imp	= $object->ArmoComboTiposImpuestos();
	
	my @array_tipo_imp 	= split(',', $tipo_imp);
	my @array_importe 	= split(',', $importe_imp);
	my @array_obs		= split(',', $obs_imp);
												
	  
																						
												   
					  
													

	for my $i (0 .. $#array_importe) {
		
		
		my $tipo_imp 	= $array_tipo_imp[$i];
		my $importe_imp = $array_importe[$i];
		my $obs_imp 	= $array_obs[$i];
			
		if ($importe_imp){
		

			my $queryst =" SELECT nombre_tipo_impuesto
							FROM isa_comprobantes.dbo.cmp_tipoimpuestos 
							WHERE id_tipo_impuesto = " . $tipo_imp . " 
						";
			my $query = Std::Query->new( $object->{'CONEXION'} );					
			my $reg_impuestos = $query->queryrecord($queryst);
			#TRAIGO PROXIMA LINEA
			my $siguiente_linea = $object->siguienteLineaImp();
		
			### PREPARO EL LLAMADO AL WEB SERVICE
			my $headers = {'Content-type' => 'application/x-www-form-urlencoded'};
			my $client = REST::Client->new();
		
			my $usuario_web_aux = Cmp::Usuarios_Web->new();
			$client->addHeader('X-ISA-API-KEY', $usuario_web_aux->setApiKey($object->getProperty('id_sucursal'))); #### IMPORTANTE YA QUE ESTO ES LA CLAVE QUE AUTENTICA
			$client->setHost($usuario_web_aux->setWebService($object->getProperty('id_sucursal')));
		
			### LLAMO AL WEBSERVICE DE ACTUALIZACION DE ESTADO DE COMPROBANTE
			my $id_comprobante_sin_c = $object->getProperty('id_comprobante');
			$id_comprobante_sin_c =~ s/C//g;

			my $parametros =  'id_comprobante=' 	. $id_comprobante_sin_c .
							'&linea=' 				. $siguiente_linea . 
							'&tipo_imp='			. $tipo_imp . 
							'&importe_imp=' 		. $importe_imp . 
							'&obs_imp=' 			. $obs_imp;
			$client->getUseragent()->ssl_opts(verify_hostname => 0);
			$client->POST('/isa_api/AltaImpComprobante', $parametros, $headers);
		
			my $response = &from_json($client->responseContent());
			
			if ($response->{'estado'} eq "error")
			{
				$object->setProperty( 'error_message', $response->{'msg'} );
				return 0;
			}					  
			
			#===========================================
			# CAMBIO EL ESTADO EN LA BASE
			#===========================================
			my $txtconsulta  = "
								INSERT INTO cmp_imp_comprobantes_web
									(
										id_comprobante,
										linea,
										id_tipo_impuesto,
										nombre_tipo_impuesto,
										importe,
										observaciones
									) VALUES (
										'" . $object->getProperty('id_comprobante') . "',
													" . $siguiente_linea . ",
										'" . $tipo_imp . "',
										'" .$reg_impuestos->{'nombre_tipo_impuesto'} . "',
										'" . $importe_imp . "',
										'" . $obs_imp . "'
									);
									
									";
		
			my $query = Std::Query->new( $object->{'CONEXION'} );
			$query->ejecuta($txtconsulta);	
			
			##UPDATE IMPORTE TOTAL
			##my $txtconsulta  = "
			##					UPDATE cmp_comprobantes_web
			##					set importe_total = importe_total + " . $importe_imp . "
			##					WHERE id_comprobante = '" . $object->getProperty('id_comprobante') . "';
			##						";
			##
			##$query->ejecuta($txtconsulta);	
		}
	}
	
														 
										 
								   
										 
								
 
																	 

													   
 
									  
  
																							 
		   
		 
 
											 
							  
											 
					 
										  
		
					   
			  
						 
							 
				
					 
				 
																					 
																				  
							
																					   
							   
						  
		
		 

													  
								
 
	return;
}


sub siguienteLineaImp {
	my $object = shift;

	my $next = 1;
	
	my $queryst="";
	$queryst.=" 
				SELECT max(linea) as maximo			
					FROM cmp_imp_comprobantes_web
					WHERE id_comprobante = '" . $object->getProperty('id_comprobante') . "' 
			  ";

	my $query = Std::Query->new( $object->{'CONEXION'} );
	my $query_rec = $query->queryrecord($queryst);

	if ($query_rec->{'maximo'})
		{$next = $query_rec->{'maximo'} + 1;}
		
	return $next;
}

sub TraigoComboOperaciones {
	my $object 			= shift;
	my $campo_tipo		= shift;
	my $tipo_selected 	= shift;
	
	#===========================================
	# Traigo Operaciones
	#===========================================
	my $queryst="";
	$queryst.="
				SELECT 	isa_buques.nombre as nom_buque, 
						isa_operaciones_cab.id_buque,
						isa_operaciones_cab.nro_ext_operacion, 
						isa_operaciones_cab.id_operacion
				FROM isa_operaciones_cab,
					 isa_buques,
					 isa_operaciones_evolucion
				WHERE isa_operaciones_cab.id_buque			= isa_buques.id_buque
					AND isa_operaciones_cab.id_operacion	= isa_operaciones_evolucion.id_operacion
					AND isa_operaciones_cab.id_sucursal		= " . $object->getProperty('id_sucursal') . " 
					AND isa_operaciones_evolucion.fecha 	= (SELECT MAX(fecha)
																FROM isa_operaciones_evolucion evo 
																WHERE id_operacion = isa_operaciones_cab.id_operacion
																)
					AND isa_operaciones_evolucion.id_estado IN ( 'OC', 'SB')	
				ORDER BY nom_buque, nro_ext_operacion
			   ";
	
	$Std::Config::debugging_digikol->ShowOnDebug( 'Comprobante_Web.pm --> : TraigoComboOperaciones --> consulta : ' . $queryst . ' ....');	
	
	my $queryops	= Std::Query->new($object->{'CONEXION'});
	$queryops->querymultiple($queryst);		
	my $arregloops	= $queryops->getfilas();		   
	my $cantops  = $queryops->getcantfilas();
	$Std::Config::debugging_digikol->ShowOnDebug( 'Comprobante_Web.pm --> : TraigoComboOperaciones --> consulta : ' . $cantops . ' ....');	
	
	my $txt_combo = '';
	$txt_combo .= '<select style="width: 150px;" name="' . $campo_tipo . '" id="' . $campo_tipo . '">';
	
	
	$Std::Config::debugging_digikol->ShowOnDebug( 'Comprobante_Web.pm --> : TraigoComboOperaciones --> SELECTED : ' . $tipo_selected . ' ....');	
	my $x_ops;
	$txt_combo	.="	<option value=\"\"></option>\n";
    for ($x_ops=0; $x_ops<$cantops; $x_ops++)
	 {
		my $buque = $arregloops->[$x_ops]{'nom_buque'};
		$buque =~ s/^\s+|\s+$//g;
		
		my $nro = $arregloops->[$x_ops]{'nro_ext_operacion'};
		$nro =~ s/^\s+|\s+$//g;
		
		if ( $tipo_selected && $tipo_selected eq $arregloops->[$x_ops]{'id_operacion'} ) 
		{
			$txt_combo .= '<option value="' . $arregloops->[$x_ops]{'id_operacion'} . '" SELECTED>' . $buque . ' - ' . 
								$nro .  '</option>';
		}						
		else 
		{
			$txt_combo .= '<option value="' . $arregloops->[$x_ops]{'id_operacion'} . '">' . $buque . ' - ' . 
								$nro .  '</option>';
		}						
								
	 }
	 
	$txt_combo .= "</select>";
	
	return $txt_combo;
}

sub getDescOperacion {
	my $object = shift;
	my $id_operacion = shift;
	
	#===========================================
	# Traigo Operaciones
	#===========================================
	
	if (!$id_operacion)
		{
			return "";
		}
	
	my $queryst="";
	$queryst.="
				SELECT isa_buques.nombre as nom_buque, isa_operaciones_cab.id_buque, isa_operaciones_cab.nro_ext_operacion, isa_operaciones_cab.id_operacion
					FROM isa_operaciones_cab
					LEFT JOIN isa_buques ON isa_operaciones_cab.id_buque = isa_buques.id_buque
				WHERE id_operacion = '" . $id_operacion . "'";

	#print $queryst; exit;
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_rec = $query->queryrecord($queryst);
	
	my $buque = $query_rec->{'nom_buque'};
	$buque =~ s/^\s+|\s+$//g;
	
	my $nro = $query_rec->{'nro_ext_operacion'};
	$nro =~ s/^\s+|\s+$//g;
		
	return 	$buque . ' - ' . $nro;
}

sub ArmoComboTipoCompAfip {
	my $object			= shift;
	my $campo_tipo		= shift;
	my $tipo_selected 	= shift;
	

	#===========================================
	# Traigo Tipos de contenedor
	#===========================================
	my $queryst="";
	$queryst.="SELECT * ";
	$queryst.=" FROM isa_comprobantes.dbo.cmp_tipo_comp_afip ";
	
	my $query_tipos	= Std::Query->new( $object->{'CONEXION'} );
	$query_tipos->querymultiple($queryst);		
	my $arreglo	= $query_tipos->getfilas();		   
	my $cant   	= $query_tipos->getcantfilas();

	my $combotipo= Std::ComboOpciones->new($campo_tipo, $tipo_selected); 

    for (my $x=0; $x<$cant; $x++)
	 {
		$combotipo->addopcion($arreglo->[$x]{'id_tipo_comp_afip'},$arreglo->[$x]{'tipo_comp_afip'});
	 }
	 
	return $combotipo;
}

sub ArmoComboTipoComp {
	my $object = shift;
	my $cod_selected = shift;

	my $combotipo= Std::ComboOpciones->new('tipocomp',$cod_selected); 

	$combotipo->addopcion('FAC','Factura');
	$combotipo->addopcion('NC','Nota de Crédito');
	$combotipo->addopcion('ND','Nota de Débito');
	
	return $combotipo;
}

sub ArmoComboTiposImpuestos {
	my $object = shift;
	my $cod_selected = shift;

	my $combotipo= Std::ComboOpciones->new('tipo_impuesto',$cod_selected); 

	$combotipo->addopcion('1','IVA');
	$combotipo->addopcion('2','IIBB');
	$combotipo->addopcion('2','Impuestos Internos');
	
	return $combotipo;
}

sub ArmoComboEstados {
	my $object = shift;
	my $cod_selected = shift;

	my $combotipo= Std::ComboOpciones->new('cod_estado',$cod_selected); 

	###$combotipo->addopcion('PE','Borrador');
	###$combotipo->addopcion('CA','Cancelado');
	$combotipo->addopcion('RE','1.Recibido');
	$combotipo->addopcion('PR','2.En Proceso');
	$combotipo->addopcion('DE','3.Descartado');
	$combotipo->addopcion('TA','4.En Tango');
	
	return $combotipo;
}

sub ArmoComboMonedas {
	my $object = shift;
	my $cod_selected = shift;

	my $combotipo= Std::ComboOpciones->new('moneda',$cod_selected); 

	$combotipo->addopcion('1','ARS');
	$combotipo->addopcion('2','USD');
	
	return $combotipo;
}

sub imprimoComprobantesExcel{
	my $object = shift;


	my $arreglo_listado	= shift;
	my $cantoperaciones	= shift;
	
    my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "ComprobantesWeb.xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/Comprobantes_web.log ";


	my $v_combo_comprobantes	= $object->ArmoComboTipoComp();
	my $v_combo_estados 		= $object->ArmoComboEstados();
	my $v_combo_monedas			= $object->ArmoComboMonedas();
				
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	    # Create a new workbook and add a worksheet
		my $archivo   = $Cmp::Config::dirarchivosexcel  .  $file_name;

	    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	    my $worksheet = $workbook->add_worksheet();

	    # Set the column width for columns 1, 2, 3 and 4
		$worksheet->set_column(0, 0, 40);
	    $worksheet->set_column(1, 1, 18);
		$worksheet->set_column(2, 2, 40);
		$worksheet->set_column(3, 3, 20);
	    $worksheet->set_column(4, 4, 13);
	    $worksheet->set_column(5, 5, 20);
		$worksheet->set_column(6, 6, 22);
		$worksheet->set_column(7, 7, 40);
		$worksheet->set_column(8, 8, 20);
		$worksheet->set_column(9, 9, 15);
		$worksheet->set_column(10, 10, 12);
		$worksheet->set_column(11, 11, 15);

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
		$worksheet->write($head_line, 0, 'EMPRESA', 		$header);
	    $worksheet->write($head_line, 1, 'COD_PROVEE', 		$header);
		$worksheet->write($head_line, 2, 'NOMBRE PROVEE',	$header);
		$worksheet->write($head_line, 3, 'CUIT' , 			$header);
	    $worksheet->write($head_line, 4, 'TIPO COMP', 		$header);
		$worksheet->write($head_line, 5, 'NRO. COMP', 		$header);
		$worksheet->write($head_line, 6, 'FECHA DE EMISION', 	$header);		
		$worksheet->write($head_line, 7, 'BUQUE', 		$header);		
		$worksheet->write($head_line, 8, 'ESTADO', 		$header);		
		$worksheet->write($head_line, 9, 'MONEDA', 		$header);		
		$worksheet->write($head_line, 10, 'IMPORTE', 	$header);		
		$worksheet->write($head_line, 11, 'COTIZACION', 	$header);		
		
		$listado_html .= "</tr>\n";		
		
		
	my $rec_line = $head_line + 1;	
	for (my $x_operaciones=0; $x_operaciones < $cantoperaciones; $x_operaciones++)
	{
		# Armo Linea
	    $worksheet->write($rec_line, 0, $arreglo_listado->[$x_operaciones]{'empresa'} ,		 	$f_text);
		$worksheet->write($rec_line, 1, $arreglo_listado->[$x_operaciones]{'cod_provee'}, 	  	$f_text);
		$worksheet->write($rec_line, 2, $arreglo_listado->[$x_operaciones]{'NOM_PROVEE'},  		$f_text);
		$worksheet->write($rec_line, 3, $arreglo_listado->[$x_operaciones]{'N_CUIT'},  		  	$f_text);
		$worksheet->write($rec_line, 4, $v_combo_comprobantes->getdescripcion($arreglo_listado->[$x_operaciones]{'cod_tipo_comprobante'}),	   	$f_text); 
		$worksheet->write($rec_line, 5, $arreglo_listado->[$x_operaciones]{'nro_comprobante'}, 	  	$f_text); 		
		$worksheet->write($rec_line, 6, $arreglo_listado->[$x_operaciones]{'fecha_emision'}, 	  	$f_date); 		
		$worksheet->write($rec_line, 7, $arreglo_listado->[$x_operaciones]{'buque'}, 	  	$f_text); 		
		$worksheet->write($rec_line, 8, $v_combo_estados->getdescripcion($arreglo_listado->[$x_operaciones]{'cod_estado'}),  	$f_text); 		
		$worksheet->write($rec_line, 9, $v_combo_monedas->getdescripcion($arreglo_listado->[$x_operaciones]{'id_moneda'}), 	  	$f_text); 		
		$worksheet->write($rec_line, 10, $arreglo_listado->[$x_operaciones]{'importe_total'}, 	  	$f_price); 		
		$worksheet->write($rec_line, 11, $arreglo_listado->[$x_operaciones]{'cotizacion'}, 	  	$f_price); 		
			
		$rec_line += 1;
	} # Fin del detalle de movimientos
		
		$rec_line += 1;
	    
		# Cierro el Archivo Excel 
		$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución comprobantes.pm \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;
 } # Fin imprimoListadoComprobantes
 
sub mandoMail(){
	my $object				= shift;

	
	### OBtengo el mail del primer usuario del proveedor en cuestión.
	my $queryst="";
	$queryst.="
				SELECT email_usuario
				from cmp_comprobantes_web c , cmp_usuarios_prov u 
				where u.id_usuario_prov = c.id_user_alta
				and c.id_comprobante = '" . $object->getProperty('id_comprobante')."'";
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_rec = $query->queryrecord($queryst);

	my $user_prov = "adm-web\@isa-agents.com.ar";
	if ( $query_rec->{'email_usuario'} ) 
	{
		$user_prov = $query_rec->{'email_usuario'};
	}
	my %mail = (
         from => 'adm-web@isa-agents.com.ar',
         to => $user_prov,
		 cc => 'adm-web@isa-agents.com.ar',
		
		 subject => 'ISA Proveedores :  Comprobante descartado!!' ,
    );


	my $boundary = "====" . time() . "====";
	$mail{'content-type'} = "multipart/mixed; boundary=\"$boundary\"";

	my $message = "\nEstimado Proveedor, \n\nLe informamos que hemos DESCARTADO el comprobante nro. " . $object->getProperty('cod_tipo_comprobante') 
					. " " . $object->getProperty('nro_comprobante') 
					.  " , recibido a través de nuestra página web debido al siguiente motivo:\n\n  " . $object->getProperty('motivo_descarte') 
					. ". \n\nSolicitamos volver a ingresarlo.\n\n"
					. "Atte.\n\n\nBest regards, \n\n"
					. "ADM. WEB \n" ;
	
	$boundary = '--'.$boundary;
$mail{body} = <<END_OF_BODY;
$boundary
Content-Type: text/plain; charset="iso-8859-1"
$message
$boundary
$mail{body};
$boundary--
END_OF_BODY


$mail{Smtp} = '10.32.2.4';
sendmail(%mail) || print "Error: $mail::Sendmail::error\n";

} 

sub getComboCompPend {
	my $object			= shift;
	my $id_operacion	= shift;
	my $cod_provee		= shift;

	#===========================================
	# ComprobantesPendientes x Operacion
	#===========================================
	my $queryst="";
	$queryst.="
				SELECT 	id_comprobante, cod_tipo_comprobante, nro_comprobante
					FROM isa_comprobantes.dbo.cmp_comprobantes_web 
					WHERE 	cod_estado  = 'PR'
						AND operacion 	= " . $id_operacion . "
						AND cod_provee 	= '" . $cod_provee . "' 
			  ";
	
	$Std::Config::debugging_digikol->ShowOnDebug( 'Comprobante_Web.pm --> : getComboCompPend --> consulta : ' . $queryst . ' ....');	
	
	my $queryops	= Std::Query->new($object->{'CONEXION'});
	$queryops->querymultiple($queryst);		
	my $arregloops	= $queryops->getfilas();		   
	my $cantops  = $queryops->getcantfilas();
	$Std::Config::debugging_digikol->ShowOnDebug( 'Comprobante_Web.pm --> : TraigoComboOperaciones --> cant_comprobantes : ' . $cantops . ' ....');	
	
	my $txt_combo = '';
	$txt_combo .= '<select style="width: 150px;" name="id_comprobante" id="id_comprobante">';
	
	
	
	my $x_ops;
	$txt_combo	.="	<option value=\"\"></option>\n";
    for ($x_ops=0; $x_ops<$cantops; $x_ops++)
	 {
		my $tipocomp = $arregloops->[$x_ops]{'cod_tipo_comprobante'};
		$tipocomp =~ s/^\s+|\s+$//g;
		
		my $nro = $arregloops->[$x_ops]{'nro_comprobante'};
		$nro =~ s/^\s+|\s+$//g;
		
		#if ( $tipo_selected eq $arregloops->[$x_ops]{'id_operacion'} ) 
		#{
		#	$txt_combo .= '<option value="' . $arregloops->[$x_ops]{'id_operacion'} . '" SELECTED>' . $buque . ' - ' . 
		#						$nro .  '</option>';
		#}						
		#else 
		#{
			$txt_combo .= '<option value="' . $arregloops->[$x_ops]{'id_comprobante'} . '">' . $tipocomp . ' - ' . 
								$nro .  '</option>';
		#}						
								
	 }
	 
	$txt_combo .= "</select>";
	
	return $txt_combo;
	
}	

sub getIdOperacion {
	my $object		= shift;
	my $nro_ext_operacion	= shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" 
				SELECT id_operacion 
					FROM isa.dbo.isa_operaciones_cab
					WHERE nro_ext_operacion = '" . $nro_ext_operacion . "' 
			  ";

	$Std::Config::debugging_digikol->ShowOnDebug('Comprobantes_Web.pm : getDatosComprobanteWeb --Query -> ' . $queryst . '<br>');

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	my $id_operacion;
	if ($query_rec->{'id_operacion'}){
		$id_operacion = $query_rec->{'id_operacion'};
	}else{
		$id_operacion = "NULL";
	}
	return $id_operacion;
}
1;
