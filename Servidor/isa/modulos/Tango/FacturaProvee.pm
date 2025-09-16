#!/usr/bin/perl
##############################################################################
# Nombre Clase: 	FacturaProvee
# Ubicación:		Tango
# Descripción: 		Administra las Facturas de Tango de los proveedores
#
# Version:				1.00
# Fecha de Release:		30/11/2007
# Autor:				Martha Quinteros
##############################################################################
package Tango::FacturaProvee;
use strict;

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $cod_provee		= shift;
	my $nro_factura		= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $nro_factura	ne "" ) {
		$object->getDatosFactura($cod_provee, $nro_factura);
		$object->setEstado();
	}
	else {
		$object->inicializoFactura();
	}

	return $object;
}

sub getDatosFactura {
	my $object    	= shift;
	my $cod_provee  = shift;
	my $nro_factura	= shift;

	my $fechaaux = Std::Fecha->new();

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";

	$queryst.=" SELECT ";
	$queryst.=" 	ID_CPA04, ";
	$queryst.=" 	UNIDADES, ";
	$queryst.= $fechaaux->getSqlServerSelect('FECHA_EMIS', 'FECHA_EMIS') . ", ";
	$queryst.="     COD_PROVEE, ";
	$queryst.=" 	N_COMP ";
	$queryst.=" FROM " . $Tango::Config::tablafact_prov;
	$queryst.=" WHERE T_COMP	 = '" . $Tango::Config::tipo_comp_factura . "' ";
	$queryst.="   AND N_COMP = '" . $nro_factura . "'";
	$queryst.="   AND COD_PROVEE = '" . $cod_provee . "'";

    $Std::Config::debugging_digikol->ShowOnDebug('Consulta: ' . $queryst . "<br>");

	my $query_rec = $query->queryrecord($queryst);

    $Std::Config::debugging_digikol->ShowOnDebug('Comprobante: ' . $query_rec->{'N_COMP'} . "<br>");

	$object->setProperty('ID_CPA04',	$query_rec->{'ID_CPA04'} );
	$object->setProperty('N_COMP',		$query_rec->{'N_COMP'} );
	$object->setProperty('FECHA_EMIS',	$query_rec->{'FECHA_EMIS'} );
	$object->setProperty('COD_PROVEE',	$query_rec->{'COD_PROVEE'} );

	return 1;
}

sub setEstado {
	my $object    	= shift;

	my $fechaaux = Std::Fecha->new();

	$object->setProperty('estado', 'SIN');
	$object->setProperty('desc_estado', 'Sin Liquidar');
	$object->setProperty('fecha_preliquidacion', '');
	$object->setProperty('id_operacion', '');

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" 	det.tipo_comp, ";
	$queryst.=" 	det.nro_comp, ";
	$queryst.=" 	cab.id_operacion, ";
	$queryst.= $fechaaux->getSqlServerSelect('fecha_preliquidacion', 'fecha_preliquidacion') . " ";
	$queryst.=" FROM isa_preliquidaciones_det det, ";
	$queryst.="      isa_preliquidaciones_cab cab ";
	$queryst.=" WHERE det.tipo_comp	 = '" . $Tango::Config::tipo_comp_factura . "' ";
	$queryst.="   AND det.nro_comp	 = '" . $object->getProperty('N_COMP') . "'";
	$queryst.="   AND det.cod_provee = '" . $object->getProperty('COD_PROVEE') . "'";
	$queryst.="   AND det.id_preliquidacion = cab.id_preliquidacion ";
	
	my $query_rec = $query->queryrecord($queryst);
	if ($query_rec->{'nro_comp'})
		{
			$object->setProperty('estado', 'LIQ' );
			$object->setProperty('fecha_preliquidacion', $query_rec->{'fecha_liquidacion'});
			$object->setProperty('id_operacion', $query_rec->{'id_operacion'});
			$object->setProperty('desc_estado', 'Liquidado el ' . $query_rec->{'fecha_preliquidacion'});
		}
	return 1;
}

sub inicializoFactura{
	my $object = shift;

	$object->setProperty('ID_CPA04',	'' );
	$object->setProperty('COD_PROVEE',		'' );
	$object->setProperty('N_COMP',		'' );
	$object->setProperty('UNIDADES',	'' );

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
# Se paso este codigo al objet Preliquidacion
#sub Aplico() {
#	my $object				= shift;
#	my $id_operacion		= shift;
#
##=========================================
#	# Grabo la Tabla de Aplicación de Recibos
#	#=========================================
#	my $query       = Std::Query->new( $object->{'CONEXION'} );
#	my $txtconsulta = "";
#	$txtconsulta .= "INSERT INTO isa_preliquidaciones_det ( ";
#	$txtconsulta .= "   id_preliquidacion, ";
#	$txtconsulta .= "   cod_provee, ";
#	$txtconsulta .= "   tipo_comp, ";
#	$txtconsulta .= "   nro_comp ";
#	$txtconsulta .= ") VALUES ( ";
#	$txtconsulta .= "    " . $id_liquidacion . ", "; 
#	$txtconsulta .= "   '" . $object->getProperty('COD_PROVEE')     . "',";
#	$txtconsulta .= "   '" . $Tango::Config::tipo_comp_factura   . "',";
#	$txtconsulta .= "   '" . $object->getProperty('N_COMP')     . "' ";
##	$txtconsulta .= " ) ";
#
#	$query->ejecuta($txtconsulta);
##
#	return;
#}

sub DesAplico() {
	my $object				= shift;

	#=========================================
	# Grabo la Tabla de Aplicación de Recibos
	#=========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "DELETE FROM isa_comprobantes_aplicados ";
	$txtconsulta .= "   WHERE tipo_comp = '" . $Tango::Config::tipo_comp_recibo   . "' ";
	$txtconsulta .= "     AND nro_comp  = '" . $object->getProperty('N_COMP')	  . "' ";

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
	$txtconsulta .= "   WHERE tipo_comp = '" . $Tango::Config::tipo_comp_recibo   . "' ";
	$txtconsulta .= "     AND nro_comp  = '" . $object->getProperty('N_COMP')	  . "' ";

	$query->ejecuta($txtconsulta);

	return;
}

sub Descarto() {
	my $object				= shift;

	#=========================================
	# Grabo la Tabla de Aplicación de Recibos
	#=========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_comprobantes_descartados ( ";
	$txtconsulta .= "   tipo_comp, ";
	$txtconsulta .= "   nro_comp, ";
	$txtconsulta .= "   fecha_descarte ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "   '" . $Tango::Config::tipo_comp_recibo   . "',";
	$txtconsulta .= "   '" . $object->getProperty('N_COMP')     . "',";
	$txtconsulta .= "    " . 'getdate()'					 	. "  ";
	$txtconsulta .= " ) ";

	$query->ejecuta($txtconsulta);

	return;
}

sub getBotonera() {
	my $object 	= shift;
	my $tipo 	= shift;

	my $txt_botonera="";

	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	
	if ($object->getProperty('estado') eq "SIN")
		{
#	        my $tag = Std::HTMLObject->new();	
#	        $tag->setproperty('tipo','checkbox');
#	        $tag->setproperty('name','liquidar');
#	        $tag->setproperty('value','N');
	        my $atributos=undef;
#	        #$atributos->{'onclick'}='inhabilito_operacion(this);';
#	        $atributos->{'maxlength'}='10';
#	        $tag->setproperty('atributos',$atributos);
#	        $txt_botonera.=$tag->gethtml();
			
			
		}

	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

1;
