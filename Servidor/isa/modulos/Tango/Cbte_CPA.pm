#!/usr/bin/perl
##############################################################################
# Nombre Clase: 	Cbte_CPA
# Ubicación:	Tango
# Descripción: 	Despliega info de un comprobante de compras
#
# Version:				1.00
# Fecha de Release:		24/05/2019
# Autor:				Martha Quinteros
##############################################################################
package Tango::Cbte_CPA;
use strict;

use Sys::Hostname;
use Std::Fecha;
use Std::Hora;
use Seg::Permisos;
use Ope::Config;


# Creación del objeto
sub new {
	my $class        		= shift;
	my $conexion   		  	= shift;
	my $id_sucursal			= shift;
	my $t_comp				= shift;
	my $n_comp				= shift;
	my $cod_provee			= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $id_sucursal	ne "" && $t_comp ne "" && $n_comp ne "" && $cod_provee ne "") {
		$object->getCbte_CTA($id_sucursal, $t_comp, $n_comp, $cod_provee);
	}
	
	return $object;
}

sub getCbte_CTA() {
	my $object			= shift;
	my $id_sucursal		= shift;
	my $t_comp			= shift;
	my $n_comp			= shift;
	my $cod_provee		= shift;
	
	
	my $fechaaux = Std::Fecha->new();
	
	
	
    
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	
	my $sucursal_aux	= Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal);
	$queryst.="SELECT ID_CPA04, COD_CLASIF, COD_PROVEE, T_COMP, N_COMP, TCOMP_IN_C, NCOMP_IN_C,   ";
	$queryst.= $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.= $fechaaux->getSqlServerSelect('FECHA_VTO', 'FECHA_VTO') . ", ";
	$queryst.= " ESTADO, ";
	$queryst.=" MON_CTE, UNIDADES, IMPORTE_TO, ESTADO_AUT, COTIZACION ";
	$queryst.=" FROM ";
	$queryst.= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacomprobantescpa;
	$queryst.=" WHERE T_COMP	 = '" 	. $t_comp 		. "' ";
	$queryst.="   AND N_COMP 	 =  '" 	. $n_comp 		. "' ";
	$queryst.="   AND COD_PROVEE = '" 	. $cod_provee 	. "' ";
	
	##$Std::Config::debugging_digikol->ShowOnDebug('Cbte_CPA.pm --> getCbte_CTA : ' . $queryst . " --- "  . '<br>');
	my $comprec 			= $query->queryrecord($queryst);
	
	$object->setProperty('COD_CLASIF'		, $comprec->{'COD_CLASIF'});
	$object->setProperty('id_sucursal'		, $id_sucursal );
	$object->setProperty('nombre_sucursal'	, $sucursal_aux->getProperty('nombre_sucursal') );
	$object->setProperty('COD_PROVEE'		, $comprec->{'COD_PROVEE'});
	$object->setProperty('T_COMP'			, $comprec->{'T_COMP'});
	$object->setProperty('N_COMP'			, $comprec->{'N_COMP'});
	$object->setProperty('TCOMP_IN_C'		, $comprec->{'TCOMP_IN_C'});
	$object->setProperty('NCOMP_IN_C'		, $comprec->{'NCOMP_IN_C'});
	$object->setProperty('FECHA_EMIS'		, $comprec->{'FECHA_EMIS'});
	$object->setProperty('FECHA_VTO'		, $comprec->{'FECHA_VTO'});
	$object->setProperty('MON_CTE'			, $comprec->{'MON_CTE'});
	$object->setProperty('UNIDADES'			, $comprec->{'UNIDADES'});
	$object->setProperty('IMPORTE_TO'		, $comprec->{'IMPORTE_TO'});
	$object->setProperty('ESTADO_AUT'		, $comprec->{'ESTADO_AUT'});
	$object->setProperty('ESTADO'			, $comprec->{'ESTADO'});
	$object->setProperty('COTIZACION'		, $comprec->{'COTIZACION'});
	$object->setProperty('ID_CPA04'			, $comprec->{'ID_CPA04'});
	$object->setProperty('sucursal_dblink'	, $sucursal_aux->getProperty('dblink'));
	
	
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

sub getLineProperty {
	my $object = shift;
	my $campo  = shift;
	my $linea   = shift; 

	return $object->{$campo}->{$linea};
}



sub existeFactura() {
	my $object			= shift;
	
    
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $result = "";

	$queryst.="SELECT 'Y' existe ";
	$queryst.=" FROM ";
	$queryst.= $object->getProperty('sucursal_dblink') . $Tango::Config::tablacomprobantescpa;
	$queryst.=" WHERE T_COMP	 = '" . $object->getProperty('T_COMP') . "' ";
	$queryst.="   AND N_COMP 	 =  '" . $object->getProperty('N_COMP') . "' ";
	$queryst.="   AND COD_PROVEE = '" . $object->getProperty('COD_PROVEE') . "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Existe esta factura ??? : ' . $queryst . " --- "  . '<br>');
	my $existe_rec 			= $query->queryrecord($queryst);
	
	return $existe_rec->{'existe'} ;
	
}
	

sub getImagen {
	my $object			= shift;
	
    
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $result = "";

	$queryst.="SELECT id_imagen ";
	$queryst.=" FROM ";
	$queryst.="  isa_operaciones_imagenes ";
	$queryst.=" WHERE T_COMP		= '" 	. 	$object->getProperty('T_COMP') . "' ";
	$queryst.="   AND N_COMP 	 	=  '" 	. 	$object->getProperty('N_COMP') . "' ";
	$queryst.="   AND COD_PROVEE 	= '"	. 	$object->getProperty('COD_PROVEE') . "' ";
	$queryst.="   AND id_sucursal 	= '" 	. 	$object->getProperty('id_sucursal') . "' ";
	
	
	$Std::Config::debugging_digikol->ShowOnDebug('Existe imagen ??? : ' . $queryst . " --- "  . '<br>');
	my $existe_rec 			= $query->queryrecord($queryst);
	
	if ( !$existe_rec->{'id_imagen'} )
	{
	
		$queryst ="SELECT id_imagen ";
		$queryst.=" FROM ";
		$queryst.="  isa_comprobantes.dbo.cmp_comprobantes c";
		$queryst.=" WHERE c.tipo_comp		= '" 	. 	$object->getProperty('T_COMP') . "' ";
		$queryst.="   AND c.nro_comp 	 	= '" 	. 	$object->getProperty('N_COMP') . "' ";
		$queryst.="   AND c.cod_provee 		= '"	. 	$object->getProperty('COD_PROVEE') . "' ";
			
		$Std::Config::debugging_digikol->ShowOnDebug('Existe imagen en comprobantes ??? : ' . $queryst . " --- "  . '<br>');
		$existe_rec 			= $query->queryrecord($queryst);
		
	}
	
	return $existe_rec->{'id_imagen'} ;
}

sub getBotonera() {
	my $object 			= shift;
	my $tipo			= shift;
	my $permisos		= shift;
	my $programa		= shift;
	

	my $txt_botonera	= "";
	my $id_imagen 		= "";
	
	$id_imagen = $object->getImagen();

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
	
	### Seteo imagen para el boton Reclamo
	my $tagimgreclamo	= Std::HTMLObject->new();
	$tagimgreclamo->setproperty('tipo','img');
	$tagimgreclamo->setproperty('name','img_delete');
	$tagimgreclamo->setproperty('alt','Crear Reclamo');

	### Seteo imagen para el boton Desaprobar
	my $tagimgdesaprobar	= Std::HTMLObject->new();
	$tagimgdesaprobar->setproperty('tipo','img');
	$tagimgdesaprobar->setproperty('name','img_desaprobar');
	$tagimgdesaprobar->setproperty('alt','Desaprobar');
	
	### Seteo imagen para el boton Reclamo Inhabilitado
	my $tagimgreclamoinhab	= Std::HTMLObject->new();
	$tagimgreclamoinhab->setproperty('tipo','img');
	$tagimgreclamoinhab->setproperty('name','img_delete_inhab');
	$tagimgreclamoinhab->setproperty('alt','No puede crear el reclamo');
	
	### Seteo imagen para el boton quitar Reclamo
	my $tagimgquitarreclamo	= Std::HTMLObject->new();
	$tagimgquitarreclamo->setproperty('tipo','img');
	$tagimgquitarreclamo->setproperty('name','img_quitar');
	$tagimgquitarreclamo->setproperty('alt','Cancelar Reclamo');

	my $atributos=undef;
	if ($tipo eq "GRANDE")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';
			$tagimgreclamo->setproperty('src',$Std::Theme::botonreclamogde);
			$tagimgreclamoinhab->setproperty('src',$Std::Theme::botonareclamogdeinhab);
			$tagimgquitarreclamo->setproperty('src',$Std::Theme::botonquitarreclamo);
			$tagimgview->setproperty('src',$Std::Theme::botonconsultargde);
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';
			$tagimgreclamo->setproperty('src',$Std::Theme::botonreclamo);
			$tagimgreclamoinhab->setproperty('src',$Std::Theme::botonareclamoinhab);
			$tagimgdesaprobar->setproperty('src',$Std::Theme::botondesaprobar);
			$tagimgview->setproperty('src',		$Std::Theme::botonfacturaasociadaOC);
			$tagimgquitarreclamo->setproperty('src',$Std::Theme::botonquitarreclamo);
			$tagimgviewinhab->setproperty('src',$Std::Theme::botonfacturaasociadaOCinhab);
		}

	$tagimgreclamo->setproperty('atributos',$atributos);
	$tagimgreclamoinhab->setproperty('atributos',$atributos);
	$tagimgdesaprobar->setproperty('atributos',$atributos);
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
		my $new_path = Ope::Documento->getImgRouteView($id_imagen);
		$linktag->setproperty('href',  $new_path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 2)
	{
		$link_href = $Ope::Config::dirimagenes_uk . "/" . $id_imagen . "." . $Ope::Config::ext_img;
		if (-e $link_href) {
			$path = $link_href;
		} else {
			$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_uk . '/' .  $id_imagen . "." . $Ope::Config::ext_img;
		}
		$linktag->setproperty('href',  $path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 3)
	{
		$link_href = $Ope::Config::dirimagenes_uy . "/" . $id_imagen . "." . $Ope::Config::ext_img;
		if (-e $link_href) {
			$path = $link_href;
		} else {
			$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_uy . '/' .  $id_imagen . "." . $Ope::Config::ext_img;
		}
		$linktag->setproperty('href',  $path ) ;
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
	if  ( $id_imagen  )
		{$tag->setproperty('content',$linktag->gethtml());}
	else
		{$tag->setproperty('content',$tagimgviewinhab->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();
	
	if ( $programa ne 'lispagos')
	{
		
		if ( $object->getProperty('ESTADO_AUT') ne 'A' )
		{
			# Armo celda de Reclamo
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkdelete');
			$linktag->setproperty('href', "javascript:reclama('" . $object->getProperty('T_COMP') . '-' . 
															  $object->getProperty('N_COMP')  . "','" . 
							$Ope::Config::cgicargarcomprobantes . '?action=cargar_reclamo&programa='.$programa.'&id_sucursal=' . 
							$object->getProperty('id_sucursal') . 	"&tcomp=" 		. $object->getProperty('T_COMP') . 
																	"&ncomp=" 		. $object->getProperty('N_COMP') .
																	"&cod_provee=" 	. $object->getProperty('COD_PROVEE') . "');");
			$linktag->setproperty('content',$tagimgreclamo->gethtml());					
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);
		
			

			if ( $object->getProperty('ESTADO_AUT') ne 'R' and $object->getProperty('ESTADO') ne 'IMP' and $object->getProperty('ESTADO') ne 'CAN'){
				$tag->setproperty('content', $linktag->gethtml());
			} elsif ( $object->getProperty('ESTADO_AUT') eq 'R')  { 
			
			if ($programa ne 'lisfacsproveexope' and $programa ne 'liscomprobantes'){

				# Armo celda de Reclamo
				my $linktag = Std::HTMLObject->new();
				$linktag->setproperty('tipo', 'link');
				$linktag->setproperty('name', 'linkdelete');
				$linktag->setproperty('href', "javascript:reclama_delete('" . $object->getProperty('T_COMP') . '-' . 
				$object->getProperty('N_COMP')  . "','" . 
				$Ope::Config::cgicargarcomprobantes . '?action=cargar_reclamo&programa='.$programa.'&id_sucursal=' . 
				$object->getProperty('id_sucursal') . 	"&tcomp=" 		. $object->getProperty('T_COMP') . 
																"&ncomp=" 		. $object->getProperty('N_COMP') ."&desreclamar=1&cod_provee=" 	. $object->getProperty('COD_PROVEE') . "&nro_operacion=" 	. $object->getProperty('COD_CLASIF') . "');");
																
				
				$linktag->setproperty('content',$tagimgquitarreclamo->gethtml());					
				my $atributos=undef;
				$linktag->setproperty('atributos',$atributos);
				$tag->setproperty('content', $linktag->gethtml());
			}else{
				# Armo celda de Reclamo
					my $linktag = Std::HTMLObject->new();
					$linktag->setproperty('tipo', 'link');
					$linktag->setproperty('name', 'linkdelete');
					$linktag->setproperty('href', "javascript:advertencia_reclamos();");
																
				
				$linktag->setproperty('content',$tagimgquitarreclamo->gethtml());					
				my $atributos=undef;
				$linktag->setproperty('atributos',$atributos);
				$tag->setproperty('content', $linktag->gethtml());
			}				
				
			} else {
				$tag->setproperty('content',$tagimgreclamoinhab->gethtml());
			}
			
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$txt_botonera.=$tag->gethtml();
		} 
		else {

			if ($programa eq 'aprobaciones') {
				# Armo celda de Desaprobar
				my $linktag = Std::HTMLObject->new();
				$linktag->setproperty('tipo', 'link');
				$linktag->setproperty('name', 'linkdelete');
				$linktag->setproperty('href', "javascript:desaprobar('" . 	$object->getProperty('T_COMP') . '-' . 
																			$object->getProperty('N_COMP')  . "','" . 
									$Ope::Config::cgiaprobaciones . '?action=desaprobar&id_sucursal=' . 
												$object->getProperty('id_sucursal') . 	"&tipocomp=" 	  . 
												$object->getProperty('T_COMP') . 		"&nro=" 	  . 
												$object->getProperty('N_COMP') .		"&cod_provee=" 	. 
												$object->getProperty('COD_PROVEE') . "');");
				$linktag->setproperty('content',$tagimgdesaprobar->gethtml());					
				my $atributos=undef;
				$linktag->setproperty('atributos',$atributos);
			
				
				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','desaprobar');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $linktag->gethtml());
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$txt_botonera.=$tag->gethtml();	
			} else {
				
				$tag->setproperty('content',$tagimgreclamoinhab->gethtml());
				$txt_botonera.=$tag->gethtml();
			}
		}
	}

	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}


sub equal {
    my ($A, $B, $dp) = @_;

    return sprintf("%.${dp}g", $A) eq sprintf("%.${dp}g", $B);
}
1;
