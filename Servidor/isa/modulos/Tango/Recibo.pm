#!/usr/bin/perl
##############################################################################
# Nombre Clase: 	Recibo
# Ubicación:		Tango
# Descripción: 		Administra los Recibos de Tango
#
# Version:				1.00
# Fecha de Release:		05/09/2007
# Autor:				Diego Arcusin
##############################################################################
package Tango::Recibo;
use strict;

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_sucursal		= shift;
	my $t_comp			= shift;
	my $nro_recibo		= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $id_sucursal ne "" && $nro_recibo ne ""  && $t_comp ne "") {
		$object->getDatosRecibo($id_sucursal, $t_comp, $nro_recibo);
		$object->setEstado();
	}
	else {
		$object->inicializoRecibo();
	}

	return $object;
}

sub getDatosRecibo {
	my $object    	= shift;
	my $id_sucursal	= shift;
	my $t_comp		= shift;
	my $nro_recibo	= shift;

	my $fechaaux = Std::Fecha->new();
	
	my $sucursal_aux = Ope::Sucursal->new( $object->{'CONEXION'}, $id_sucursal);
	
	

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" 	ID_GVA12, ";
	$queryst.=" 	UNIDADES, ";
	$queryst.= $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.="     COD_CLIENT, ";
	$queryst.=" 	TCOMP_IN_V,  ";
	$queryst.=" 	T_COMP,  ";
	$queryst.=" 	N_COMP ";
	$queryst.=" FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablarecibos;
	$queryst.=" WHERE T_COMP	 	= '" . $t_comp . "' ";
	$queryst.="   AND N_COMP	 	= '" . $nro_recibo . "'";

	 $Std::Config::debugging_digikol->ShowOnDebug('QUERY RECIBOS' .  $queryst . '............. <br>');
	my $query_rec = $query->queryrecord($queryst);

	$object->setProperty('ID_GVA12',	$query_rec->{'ID_GVA12'} );
	$object->setProperty('TCOMP_IN_V',	$query_rec->{'TCOMP_IN_V'} );
	$object->setProperty('T_COMP',		$query_rec->{'T_COMP'} );
	$object->setProperty('N_COMP',		$query_rec->{'N_COMP'} );
	$object->setProperty('UNIDADES',	$query_rec->{'UNIDADES'} );
	$object->setProperty('FECHA_EMIS',	$query_rec->{'FECHA_EMIS'} );
	$object->setProperty('COD_CLIENT',	$query_rec->{'COD_CLIENT'} );
	$object->setProperty('id_sucursal',	$id_sucursal );

	return 1;
}

sub setEstado {
	my $object    	= shift;

	my $fechaaux = Std::Fecha->new();

	$object->setProperty('estado', 'SIN');
	$object->setProperty('desc_estado', 'Sin Aplicar');
	$object->setProperty('fecha_aplicacion', '');
	$object->setProperty('fecha_descarte', '');
	$object->setProperty('id_operacion', '');
	$object->setProperty('usuario_alta', '');
	$object->setProperty('id_imagen', '');
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" 	t_comp, ";
	$queryst.=" 	nro_comp, ";
	$queryst.=" 	id_operacion, ";
	$queryst.=" 	id_imagen, ";
	$queryst.=" 	usuario_alta, ";
	$queryst.= $fechaaux->getSqlServerSelect('fecha_aplicacion', 'fecha_aplicacion') . " ";
	$queryst.=" FROM isa_comprobantes_aplicados ";
	$queryst.=" WHERE ( t_comp	 	= '" . $Tango::Config::tipo_comp_rec . "' OR t_comp = '" . $Tango::Config::tipo_comp_nci . "' ) ";
	$queryst.="   AND nro_comp	 	= '" . $object->getProperty('N_COMP') . "'";
	$queryst.="   AND id_sucursal	 = " . $object->getProperty('id_sucursal') . "";

	my $query_rec = $query->queryrecord($queryst);
	if ($query_rec->{'nro_comp'})
		{
			$object->setProperty('estado', 'APL' );
			$object->setProperty('fecha_aplicacion', $query_rec->{'fecha_aplicacion'});
			$object->setProperty('id_operacion', $query_rec->{'id_operacion'});
			$object->setProperty('id_imagen', $query_rec->{'id_imagen'});
			$object->setProperty('usuario_alta', $query_rec->{'usuario_alta'});
			$object->setProperty('desc_estado', 'Aplicado el ' . $query_rec->{'fecha_aplicacion'});
			
		}
	else
		{
			my $query      = Std::Query->new( $object->{'CONEXION'} );
			my $query_stmt = "";
			my $queryst="";
			$queryst.=" SELECT ";
			$queryst.=" 	t_comp, ";
			$queryst.=" 	nro_comp, ";
			$queryst.=" 	usuario_alta, ";
			$queryst.=" 	id_imagen, ";
			$queryst.= $fechaaux->getSqlServerSelect('fecha_descarte', 'fecha_descarte') . " ";
			$queryst.=" FROM isa_comprobantes_descartados ";
			$queryst.=" WHERE ( t_comp	 = '" . $Tango::Config::tipo_comp_rec . "' OR t_comp = '" . $Tango::Config::tipo_comp_nci . "' ) ";
			$queryst.="   AND nro_comp	 = '" . $object->getProperty('N_COMP') . "'";
			$queryst.="   AND id_sucursal	 = " . $object->getProperty('id_sucursal') . "";
			
			my $query_rec = $query->queryrecord($queryst);
	
			if ($query_rec->{'nro_comp'})
				{
					$object->setProperty('estado', 'DES' );
					$object->setProperty('usuario_alta', $query_rec->{'usuario_alta'});
					$object->setProperty('id_imagen', $query_rec->{'id_imagen'});
					$object->setProperty('fecha_descarte', $query_rec->{'fecha_descarte'});		
					$object->setProperty('desc_estado', 'Descartado el ' . $query_rec->{'fecha_descarte'});
				}
		}				

	return 1;
}

sub inicializoRecibo{
	my $object = shift;

	$object->setProperty('ID_GVA12',	'' );
	$object->setProperty('TCOMP_IN_V',	'' );
	$object->setProperty('T_COMP',		'' );
	$object->setProperty('N_COMP',		'' );
	$object->setProperty('UNIDADES',	'' );
	$object->setProperty('id_sucursal',	'' );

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

sub Aplico() {
	my $object				= shift;
	my $id_operacion		= shift;
	my $id_imagen		= shift;
	my $usuario				= shift;

	#=========================================
	# Grabo la Tabla de Aplicación de Recibos
	#=========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_comprobantes_aplicados ( ";
	$txtconsulta .= "   tcomp_in_v, ";
	$txtconsulta .= "   t_comp, ";
	$txtconsulta .= "   nro_comp, ";
	$txtconsulta .= "   id_operacion, ";
	$txtconsulta .= "   id_imagen, ";
	$txtconsulta .= "   fecha_aplicacion,  ";
	$txtconsulta .= "   usuario_alta, ";
	$txtconsulta .= "   id_sucursal ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "   '" . $object->getProperty('TCOMP_IN_V') . "',";
	$txtconsulta .= "   '" . $object->getProperty('T_COMP')     . "',";
	$txtconsulta .= "   '" . $object->getProperty('N_COMP')     . "',";
	$txtconsulta .= "    " . $id_operacion					 	. " , ";
	$txtconsulta .= "   '" . $id_imagen						 	. "', ";
	$txtconsulta .= "    " . 'getdate()'					 	. " , ";
	$txtconsulta .= "   '" . $usuario					 	    . "',  ";
	$txtconsulta .= "   " . $object->getProperty('id_sucursal')   . "  ";
	$txtconsulta .= " ) ";

	$Std::Config::debugging_digikol->ShowOnDebug('QUERY APLICO COMPROBANTES: ' . $txtconsulta . '  <br>');  
	$query->ejecuta($txtconsulta);

	return;
}

sub DesAplico() {
	my $object				= shift;

	#=========================================
	# Grabo la Tabla de Aplicación de Recibos
	#=========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "DELETE FROM isa_comprobantes_aplicados ";
	$txtconsulta .= "   WHERE  nro_comp  	= '" . $object->getProperty('N_COMP')	  . "' ";
	$txtconsulta .= "   AND  t_comp  		= '" . $object->getProperty('T_COMP')	  . "' ";
	$txtconsulta .= "   AND  tcomp_in_v  	= '" . $object->getProperty('TCOMP_IN_V')	  . "' ";
	$txtconsulta .= "   AND  id_sucursal  	= '" . $object->getProperty('id_sucursal')	  . "' ";
	$query->ejecuta($txtconsulta);

	return;
}

sub Rehabilito() {
	my $object				= shift;

	#=========================================
	# Grabo la Tabla de Aplicación de Recibos
	#=========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "DELETE FROM isa_comprobantes_descartados ";
	$txtconsulta .= "   WHERE  nro_comp  	= '" . $object->getProperty('N_COMP')	  . "' ";
	$txtconsulta .= "   AND  t_comp  		= '" . $object->getProperty('T_COMP')	  . "' ";
	$txtconsulta .= "   AND  tcomp_in_v  	= '" . $object->getProperty('TCOMP_IN_V')	  . "' ";
	$txtconsulta .= "   AND  id_sucursal  	= '" . $object->getProperty('id_sucursal')	  . "' ";
	
	$query->ejecuta($txtconsulta);

	return;
}

sub Descarto() {
	my $object				= shift;
	my $usuario				= shift;
	my $id_imagen			= shift;

	#=========================================
	# Grabo la Tabla de Aplicación de Recibos
	#=========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_comprobantes_descartados ( ";
	$txtconsulta .= "   tcomp_in_v, ";
	$txtconsulta .= "   t_comp, ";
	$txtconsulta .= "   nro_comp, ";
	$txtconsulta .= "   fecha_descarte, ";
	$txtconsulta .= "   id_imagen, ";
	$txtconsulta .= "   usuario_alta, ";
	$txtconsulta .= "   id_sucursal ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "   '" . $object->getProperty('TCOMP_IN_V')     . "',";
	$txtconsulta .= "   '" . $object->getProperty('T_COMP')     . "',";
	$txtconsulta .= "   '" . $object->getProperty('N_COMP')     . "',";
	$txtconsulta .= "    " . 'getdate()'					 	. ",  ";
	$txtconsulta .= "    '" . $id_imagen					 	. "',  ";
	$txtconsulta .= "   '" . $usuario						 	. "',  ";
	$txtconsulta .= "   " . $object->getProperty('id_sucursal'). "  ";
	$txtconsulta .= " ) ";

	$query->ejecuta($txtconsulta);

	return;
}

sub getImporteRecibosAplicados() {
    
    my $object              = shift;
    my $id_operacion        = shift;
    
    
    my $queryst = "";
    
    # $queryst.="SELECT ";
	# $queryst.=" sum(isa_recibos_tango.UNIDADES)	as importe_total ";
	# $queryst.=" FROM ";
	# $queryst.="  isa_recibos_tango, ";
	# $queryst.="  isa_comprobantes_aplicados ";
	# $queryst.=" WHERE isa_recibos_tango.TCOMP_IN_V	 = isa_comprobantes_aplicados.tcomp_in_v COLLATE Latin1_General_BIN ";
	# $queryst.="   AND isa_recibos_tango.T_COMP	 = isa_comprobantes_aplicados.t_comp COLLATE Latin1_General_BIN ";
	# $queryst.="   AND isa_recibos_tango.N_COMP		 = isa_comprobantes_aplicados.nro_comp ";
	# $queryst.="   AND isa_comprobantes_aplicados.id_operacion = " . $id_operacion;
	# $queryst.="  GROUP BY isa_comprobantes_aplicados.id_operacion ";
	
	$queryst.=" SELECT *";
	$queryst.=" FROM  isa_comprobantes_aplicados ";
	$queryst.=" WHERE isa_comprobantes_aplicados.id_operacion = " . $id_operacion;
	$queryst.=" ORDER BY id_sucursal ASC "; 

	$Std::Config::debugging_digikol->ShowOnDebug('RECIBOS.PM : Consulta comprobantes aplicados -->' . 
													$queryst . '............. <br>');
	my $queryrecibos		= Std::Query->new($object->{'CONEXION'});
	$queryrecibos->querymultiple($queryst);
	my $arreglocompaplicados	= $queryrecibos->getfilas();
	my $cantcompaplicados   	= $queryrecibos->getcantfilas();
	
	my $importe = 0;
	my $suc_ant = -1;
	my $sucursal_aux;
	my $importe_suc = 0;
	
	for (my $x_recibos=0; $x_recibos<$cantcompaplicados; $x_recibos++)
	{ 	
	
		$Std::Config::debugging_digikol->ShowOnDebug('RECIBOS.PM : Entré al for.... <br>');
		$Std::Config::debugging_digikol->ShowOnDebug('RECIBOS.PM : Primera suc --> ' . 
														$arreglocompaplicados->[$x_recibos]{'id_sucursal'} . '.... <br>');
		if ( $arreglocompaplicados->[$x_recibos]{'id_sucursal'} ne $suc_ant)
		{
		
			$Std::Config::debugging_digikol->ShowOnDebug('RECIBOS.PM : Importe Suc  -->' . 
													$importe_suc . '............. <br>');
			$importe = $importe + $importe_suc;
			$importe_suc = 0;
			$suc_ant = $arreglocompaplicados->[$x_recibos]{'id_sucursal'};
			$sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $suc_ant);
		}
		
		
		my $queryst ="SELECT ";
		$queryst.=" isa_recibos_tango.UNIDADES as importe_recibo ";
		$queryst.=" FROM ";
	    $queryst.= $sucursal_aux->getProperty('dblink') . $Tango::Config::tablarecibos . "  isa_recibos_tango ";
	    $queryst.=" WHERE isa_recibos_tango.TCOMP_IN_V	 = '" . $arreglocompaplicados->[$x_recibos]{'tcomp_in_v'} . "' ";
		$queryst.="   AND isa_recibos_tango.T_COMP	 	 = '" . $arreglocompaplicados->[$x_recibos]{'t_comp'}     . "' ";
		$queryst.="   AND isa_recibos_tango.N_COMP		 = '" . $arreglocompaplicados->[$x_recibos]{'nro_comp'}   . "' ";
		
		$Std::Config::debugging_digikol->ShowOnDebug('RECIBOS.PM : Cada recibo  -->' . 
													$queryst . '............. <br>');
		my $query       = Std::Query->new( $object->{'CONEXION'} );
		my $recibo_rec  = $query->queryrecord($queryst);
		$importe_suc = $importe_suc + $recibo_rec->{'importe_recibo'};
		
	}
	$importe = $importe + $importe_suc;
	
	return $importe;
}	

sub getImagen {
	my $object			= shift;
	
    
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $result = "";

	$queryst.="SELECT id_imagen ";
	$queryst.=" FROM ";
	$queryst.="  isa_comprobantes_aplicados ";
	$queryst.=" WHERE t_comp	 = '" . 	$object->getProperty('T_COMP') . "' ";
	$queryst.="   AND nro_comp 	 =  '" . 	$object->getProperty('N_COMP') . "' ";
	$queryst.="   AND id_sucursal=  '" . 	$object->getProperty('id_sucursal') . "' ";
	$queryst.=" UNION ALL ";
	$queryst.="SELECT id_imagen ";
	$queryst.=" FROM ";
	$queryst.="  isa_comprobantes_descartados ";
	$queryst.=" WHERE t_comp	 = '" . 	$object->getProperty('T_COMP') . "' ";
	$queryst.="   AND nro_comp 	 =  '" . 	$object->getProperty('N_COMP') . "' ";
	$queryst.="   AND id_sucursal=  '" . 	$object->getProperty('id_sucursal') . "' ";
	
	
	$Std::Config::debugging_digikol->ShowOnDebug('Existe imagen ??? : ' . $queryst . " --- "  . '<br>');
	my $existe_rec 			= $query->queryrecord($queryst);
	
	return $existe_rec->{'id_imagen'} ;
}

sub RevisoDupImagen 
{
	my $object			= shift;
	my $imagen			= shift;
	
    
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $result = "";

	$queryst.="SELECT 'Y' as existe ";
	$queryst.=" FROM ";
	$queryst.="  isa_comprobantes_aplicados ";
	$queryst.=" WHERE id_imagen	 = '" . 	$imagen . "' ";
	##$queryst.="  AND id_sucursal	 = " . 	$object->getProperty('id_sucursal') . " ";
	$queryst.=" UNION ALL ";
	$queryst.="SELECT 'Y' as existe";
	$queryst.=" FROM ";
	$queryst.="  isa_comprobantes_descartados ";
	$queryst.=" WHERE id_imagen	 = '" . 	$imagen . "' ";
	##$queryst.=" AND id_sucursal	 = " . 	$object->getProperty('id_sucursal') . " ";
	
	
	
	$Std::Config::debugging_digikol->ShowOnDebug('Existe imagen ya aplicada a recibos ??? : ' . $queryst . " --- "  . '<br>');
	my $existe_rec 			= $query->queryrecord($queryst);
	
	return $existe_rec->{'existe'} ;
}

sub getBotonera() {
	my $object 	= shift;
	my $tipo 	= shift;

	my $txt_botonera="";
	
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

	### Seteo imagen para el botón de desaplicar recibo.
	my $tagimgdesaplicar	= Std::HTMLObject->new();
	$tagimgdesaplicar->setproperty('tipo','img');
	$tagimgdesaplicar->setproperty('name','img_desaplicar');
	$tagimgdesaplicar->setproperty('alt','Desaplicar');

	my $tagimgrehabilitar	= Std::HTMLObject->new();
	$tagimgrehabilitar->setproperty('tipo','img');
	$tagimgrehabilitar->setproperty('name','img_rehabilitar');
	$tagimgrehabilitar->setproperty('alt','Rehabilitar');

	my $tagimgdescartar	= Std::HTMLObject->new();
	$tagimgdescartar->setproperty('tipo','img');
	$tagimgdescartar->setproperty('name','img_descartar');
	$tagimgdescartar->setproperty('alt','Descartar');

	my $atributos=undef;

	if ($tipo eq "GRANDE")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgdesaplicar->setproperty('src',$Std::Theme::botoneliminargde);
			$tagimgrehabilitar->setproperty('src',$Std::Theme::botonnominargde);
			$tagimgdescartar->setproperty('src',$Std::Theme::botondescartargde);
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgdesaplicar->setproperty('src',$Std::Theme::botoneliminar);
			$tagimgrehabilitar->setproperty('src',$Std::Theme::botonnominar);
			$tagimgdescartar->setproperty('src',$Std::Theme::botondescartar);
			$tagimgview->setproperty('src',		$Std::Theme::botonfacturaasociadaOC);
			$tagimgviewinhab->setproperty('src',$Std::Theme::botonfacturaasociadaOCinhab);
		}

	$tagimgdesaplicar->setproperty('atributos',$atributos);
	$tagimgrehabilitar->setproperty('atributos',$atributos);
	$tagimgdescartar->setproperty('atributos',$atributos);
	$tagimgview->setproperty('atributos',$atributos);
	$tagimgviewinhab->setproperty('atributos',$atributos);

	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	
	# Armo celda de Visualizacion
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	##$linktag->setproperty('href',  $Ope::Config::dirimagenes . "/" . $id_imagen . "." . $Ope::Config::ext_img ) ;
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
			$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_uk . '/' .   $id_imagen . "." . $Ope::Config::ext_img;
		}
		$linktag->setproperty('href',  $path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 3)
	{
		$link_href = $Ope::Config::dirimagenes_uy . "/" . $id_imagen . "." . $Ope::Config::ext_img;
		if (-e $link_href) {
			$path = $link_href;
		} else {
			$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_uy . '/' .   $id_imagen . "." . $Ope::Config::ext_img;
		}
		$linktag->setproperty('href',  $path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 4)
	{
		$link_href = $Ope::Config::dirimagenes_ch . "/" . $id_imagen . "." . $Ope::Config::ext_img;
		if (-e $link_href) {
			$path = $link_href;
		} else {
			$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_ch . '/' .   $id_imagen . "." . $Ope::Config::ext_img;
		}
		$linktag->setproperty('href',  $path ) ;
	} elsif 	( $object->getProperty('id_sucursal') eq 5)
	{
		$link_href = $Ope::Config::dirimagenes_idx . "/" . $id_imagen . "." . $Ope::Config::ext_img;
		if (-e $link_href) {
			$path = $link_href;
		} else {
			$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_idx . '/' .   $id_imagen . "." . $Ope::Config::ext_img;
		}
		$linktag->setproperty('href',  $path ) ;
	}elsif 	( $object->getProperty('id_sucursal') eq 6)
	{
		$link_href = $Ope::Config::dirimagenes_uy . "/" . $id_imagen . "." . $Ope::Config::ext_img;
		if (-e $link_href) {
			$path = $link_href;
		} else {
			$path = $Cmp::Config::url_img_isauyapps . "/" . $Cmp::Config::carpeta_uy . '/' .   $id_imagen . "." . $Ope::Config::ext_img;
		}
		$linktag->setproperty('href',  $path ) ;
	}
	else {
		my $new_path = Ope::Documento->getImgRouteView($id_imagen);
		$linktag->setproperty('href',  $new_path) ;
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
	
	
	# Armo celda de Desaplicar
	if ($object->getProperty('estado') eq "APL")
		{
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkdesaplicar');
			$linktag->setproperty('href', "javascript:confirmaurl('¿Confirma la Desaplicación del Comprobante " . 
									$object->getProperty('T_COMP') . "." . $object->getProperty('N_COMP') . "?' ,'" . 
									$Ope::Config::cgiaplicar_vtas  . "?action=desaplicar&id_sucursal=" .
									$object->getProperty('id_sucursal') . "&t_comp=" . 
									$object->getProperty('T_COMP') . "&nro_comp=" . 
									$object->getProperty('N_COMP') . "&operacion=" . 
									$object->getProperty('id_operacion') . "');");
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
		}

	# Armo celda de Rehabilitar
	if ($object->getProperty('estado') eq "DES")
		{
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkrehabilitar');
			$linktag->setproperty('href', "javascript:confirmaurl('¿Confirma la Rehabilitación del Comprobante " . 
									$object->getProperty('T_COMP') . "." . $object->getProperty('N_COMP') . "?' ,'" . 
									$Ope::Config::cgiaplicar_vtas . "?action=rehabilitar&id_sucursal=" . 
									$object->getProperty('id_sucursal') . "&t_comp=" .
									$object->getProperty('T_COMP') . "&nro_comp=" .
									$object->getProperty('N_COMP') . "');");
			$linktag->setproperty('content',$tagimgrehabilitar->gethtml());
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);
		
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','rehabilitar');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$linktag->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$txt_botonera.=$tag->gethtml();
		}

	# Armo celda de Descarte
	if ($object->getProperty('estado') eq "SIN")
		{
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkdescartar');
			$linktag->setproperty('href', "javascript:confirmaurl('¿Confirma el Descarte del comprobante " . 
									$object->getProperty('T_COMP') . "." .$object->getProperty('N_COMP') . "?' ,'" . 
									$Ope::Config::cgiaplicar_vtas . "?action=descartar&id_sucursal=" . 
									$object->getProperty('id_sucursal') . "&t_comp=" .
									$object->getProperty('T_COMP') . "&nro_comp=" .
									$object->getProperty('N_COMP') . "');");
			$linktag->setproperty('content',$tagimgdescartar->gethtml());
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);
		
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','descartar');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content',$linktag->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$txt_botonera.=$tag->gethtml();
		}
		
		
				
	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

1;
