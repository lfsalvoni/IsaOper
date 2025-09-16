#!/usr/bin/perl 
##############################################################################
# Nombre Clase: 	Uruware
# Ubicación:		Cmp
# Descripción: 		Administra el envío de datos de tango para el webservice de uruware
#
# Version:				1.00
# Fecha de Release:		09/2020
# Autor:				Luciano Salvoni
##############################################################################
package Urw::Uruware;
use strict;
use Std::Numero;
use Number::Format;
use Seg::Permisos;
use File::Copy;
use Mail::Sendmail;
use PDF::API2;

my $conexionbd = Std::BD->conecto(); 
my $fechaaux = Std::Fecha->new();

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	return $object;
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


##recorro la tabla de interfaz uruware y devuelvo los datos en un array
sub recInterfazUru {

	my $object			= shift;

    my $queryst = ""; 
    $queryst.="SELECT   id_proceso, id_gva12, n_comp, t_comp ";
    $queryst.="FROM  ";
    $queryst.="	".$object->getProperty('BASE')."interfaz_uruware ";
    $queryst.="	WHERE 1 = 1 and procesado = 0 ";
	
	$queryst.="	order by id_proceso ";

	$Std::Config::debugging_digikol->ShowOnDebug('Listado comprobantes a procesar : ' . $queryst . '  <br>');                         
	my $query	= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);

	return $query->getfilas(), $query->getcantfilas();

}


sub getComprobante {
	my $object     	= shift;
	my $id_gva12	= shift;

	my $result = ""; 

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	
	my $query_tango="";
	$query_tango.="Select a.t_comp, a.n_comp, b.n_impuesto as cuit, b.razon_soci, b.cod_provin as cod_pais, b.domicilio, b.localidad, b.c_postal, a.talonario, case when a.mon_cte = '0' then a.unidades else a.importe end as importe_total, a.mon_cte as moneda, a.cotiz, 'VESSEL: '+d.leyenda_5 + ' /' + d.leyenda_3 + '/ ' + d.leyenda_2 as adenda

	from ".$object->getProperty('BASE').$Tango::Config::tablarecibos." as a
	join ".$object->getProperty('BASE').$Tango::Config::tablaclientes." b on a.cod_client = b.cod_client
	left join ".$object->getProperty('BASE').$Tango::Config::tablapedidosfacturas." c on a.t_comp = c.t_comp and a.n_comp = c.n_comp
	left join ".$object->getProperty('BASE').$Tango::Config::tablapedidoscab." d on c.nro_pedido = d.nro_pedido
	
	where id_gva12 = ".$id_gva12." ";

	$Std::Config::debugging_digikol->ShowOnDebug('Uruware.pm --> getComprobante consulta :  ' .  $query_tango. '  <br>');
	
	my $cmp = $query->queryrecord($query_tango);
        
	return $cmp;

}
 

sub getLineasComprobante {

	my $object		= shift;
	my $t_comp		= shift;
	my $n_comp		= shift;

    my $queryst = ""; 
    $queryst.="select a.n_rengl_v, a.cod_articu, a.cantidad,
		case when C.[DESC] IS NOT NULL then c.[DESC]+c.DESC_ADIC ELSE b.descripcio+b.DESC_ADIC END as descripcion,
		a.PRECIO_NET/a.cantidad as precio_unitario,  
		a.PRECIO_NET as precio_total
	from ".$object->getProperty('BASE').$Tango::Config::tabla_lineas_comprobantes." a   
	join ".$object->getProperty('BASE').$Tango::Config::tablaarticulos." b on a.cod_articu = b.cod_articu
	LEFT JOIN ".$object->getProperty('BASE').$Tango::Config::tablapedidosdetDescripciones." c on a.n_rengl_v = c.n_renglon and c.n_comp = a.n_comp and c.t_comp = a.t_comp

	where a.T_COMP = '".$t_comp."' and a.N_COMP = '".$n_comp."' ";

	$Std::Config::debugging_digikol->ShowOnDebug('Query de lineas del comprobante : ' . $queryst . '  <br>');                         
	my $query	= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);

	return $query->getfilas(), $query->getcantfilas(); 

}



sub getReferenciasComprobante { 

	my $object		= shift;
	my $t_comp		= shift;
	my $n_comp		= shift;
	
    my $queryst = ""; 
    $queryst.="select a.t_comp, a.n_comp, b.fecha_emis

	from ".$object->getProperty('BASE')."gva07 a
	left join ".$object->getProperty('BASE').$Tango::Config::tablarecibos." as b on a.t_comp = b.t_comp and a.n_comp = b.n_comp
	where a.T_COMP_CAN = '".$t_comp."' and a.N_COMP_CAN = '".$n_comp."' ";

	$Std::Config::debugging_digikol->ShowOnDebug('Query referencias del comprobante : ' . $queryst . '  <br>');                         
	my $query	= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);

	return $query->getfilas(), $query->getcantfilas();

}


##Para updetear los comp alcanzados por el proceso en la tabla de interfaz 
sub updateInterfazProc {
	
	my $object		= shift;   
	my $id_proceso 	= shift;
	
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );

	my $txtconsulta .= " UPDATE ".$object->getProperty('BASE')."interfaz_uruware  ";
	$txtconsulta .= "   SET  	 procesado	 =  '1',";
	$txtconsulta .= "    	 	 fecha_procesado = GETDATE() ";

    $txtconsulta .= " WHERE  id_proceso 		=  '".$id_proceso."'  ";

	$Std::Config::debugging_digikol->ShowOnDebug('Update query interfaz: ' . $txtconsulta . '  <br>'); 
	
	my $txt_errores = $query->ejecuta($txtconsulta);

	return $txt_errores; 
}

##Para traer los comprobantes de la tabla de interfaz que aun no tienen cargada la respuesta de uruware
sub getCompPendientes {

	my $object		= shift;

    my $queryst = ""; 
    $queryst.="SELECT   id_gva12 ";
    $queryst.="FROM  ";
    $queryst.="	".$object->getProperty('BASE')."interfaz_uruware ";
    $queryst.="	WHERE 1 = 1 and error_uruware is null ";
	
	$queryst.="	order by id_proceso ";

	$Std::Config::debugging_digikol->ShowOnDebug('Query de lineas del comprobante : ' . $queryst . '  <br>');                         
	my $query	= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);

	return $query->getfilas(), $query->getcantfilas();

}


##Actualiza la tabla de interfaz con los datos que vuelven del server linux que contiene la respuesta de uruware.
sub updateInterfazUruWS {
	
	my $object				= shift; 
	my $id_gva12 			= shift;
	my $error_uruware 		= shift;
	my $respuesta_uruware 	= shift;
	my $t_comp			 	= shift;
	my $n_comp			 	= shift;
	my $empresa_nombre	 	= shift;


	##Le saco las comillas a esta variable, que hacían que pinche el mensaje
	$respuesta_uruware =~ s/[\p{Pi}\p{Pf}'"]//g;
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );

	$query->inittran(); 

	my $query_stmt = "";
	my $query_stmt .= " UPDATE ".$object->getProperty('BASE')."interfaz_uruware  ";
	$query_stmt .= "   SET  	 error_uruware	 	= '".$error_uruware."',";
	$query_stmt .= "    	 	 respuesta_uruware 	= '".$respuesta_uruware."' ";

    $query_stmt .= " WHERE  id_gva12 = '".$id_gva12."'  ";

	my $txt_errores .= $query->ejecutatran($query_stmt);

	$Std::Config::debugging_digikol->ShowOnDebug('Update query interfaz: ' . $query_stmt . '  <br>'); 
	
	my $estado = "";
	if ($error_uruware eq "1"){
		mailErrorUrw($t_comp,$n_comp,$respuesta_uruware,$empresa_nombre); 
		$estado = 'R';
	}else{
		$estado = 'A';
		
				
		my $query_stmt = "";
		$query_stmt .= " UPDATE ".$object->getProperty('BASE')."GVA12  ";
		$query_stmt .= "   SET  	 CAICAE='11111111111111', CAICAE_VTO = FECHA_EMIS ";
		$query_stmt .= " WHERE  T_COMP 	= '".$t_comp."' and  N_COMP =  '".$n_comp."' ";
	
		$Std::Config::debugging_digikol->ShowOnDebug('Update query gva12: ' . $query_stmt . '  <br>'); 
	
		$txt_errores .= $query->ejecutatran($query_stmt);

	}
	
	
	my $query_stmt = "";
	$query_stmt .= " UPDATE ".$object->getProperty('BASE')."GVA12DE  ";
	$query_stmt .= "   SET  	 ESTADO_DE  =  '".$estado."', ";
	$query_stmt .= "    	 	 MO_RECHAZO =  '".$respuesta_uruware."' ";
    $query_stmt .= " WHERE  T_COMP 	= '".$t_comp."' and  N_COMP =  '".$n_comp."' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Update query interfaz  error : ' . $query_stmt . '  <br>'); 
	
	my $txt_errores .= $query->ejecutatran($query_stmt);
	
	
	
	if ($txt_errores){
		$query->rollbacktran();
	}else{
		$query->committran(); 
	} 

	return $txt_errores; 
}


##Envia mail de aviso de error de carga del comprobante.
sub mailErrorUrw {
	
	my $t_comp 			= shift;
	my $n_comp 			= shift;
	my $error_uruware	= shift;
	my $empresa_nombre	= shift;
	
	my $mail_cc = 'receivable@isa-agents.com.ar';
	
	if ($empresa_nombre eq 'NAVIJET_UY'){
		$mail_cc = 'nina@navijetagents.com.ar';
		
	}	
		
my %mail = (
			from => 'desarrolloisa@isa-agents.com.ar',
			to => 'desarrolloisa@isa-agents.com.ar',
			cc => $mail_cc,
			###from => 'mmq@digikol.com.ar',
			###to => 'mmq@digikol.com.ar',
			subject => 'Error al enviar comprobante a Uruware - '.$empresa_nombre.' ',
		);
	
		my 	$message = "\nEstimado, el comprobante ".$t_comp." ".$n_comp." ha sido rechazado por Uruware con el siguiente mensaje de error: \n" ;
			$message .= " ".$error_uruware." " ;
			$message .= " \n Se ha interrumpido el proceso de envio a Uruware. Para resumirlo, debe ingresar a Tango, anular el comprobante rechazado por uruware, y volver a confeccionarlo. \n" ;
		
$mail{body} = <<END_OF_BODY;
$message
$mail{body} 
END_OF_BODY
##server nuevo: isauy-ex01.isa-agents.com.ar
##server viejo: isaglobal-ex01.isa-agents.com.ar
$mail{Smtp} = '10.32.2.4';
sendmail(%mail) || print "Error: $Mail::Sendmail::error\n";
}


##Envia mail de aviso de error de carga del comprobante.
sub mailErrorProceso {
	my $object = shift;
	
	
	my $mail_cc = 'receivable@isa-agents.com.ar';
	
	if ($$object->getProperty('BASE') eq 'Tsolis_URU'){
		$mail_cc = 'nina@navijetagents.com.ar';
		
	}	
	
my %mail = (
			from => 'desarrolloisa@isa-agents.com.ar',
			to => 'desarrolloisa@isa-agents.com.ar',
			cc => $mail_cc,
			###from => 'mmq@digikol.com.ar',
			###to => 'mmq@digikol.com.ar',
			subject => 'Error al enviar comprobante a Uruware - '.$object->getProperty('BASE').' ',
		);
		my 	$message = "\nEstimado, ocurrio un error de codificacion al enviar un comprobante, comuniquese con el administrador. \n" ;
		
$mail{body} = <<END_OF_BODY;
$message
$mail{body} 
END_OF_BODY
##server nuevo: isauy-ex01.isa-agents.com.ar
##server viejo: isaglobal-ex01.isa-agents.com.ar
$mail{Smtp} = '10.32.2.4';
sendmail(%mail) || print "Error: $Mail::Sendmail::error\n";
}

sub getEmpresasUruware () {
	my $object		 = shift;

	my $query = Std::Query->new($object->{'CONEXION'});
	my $queryst="";
	$queryst.=" SELECT * 
				FROM empresas_uruware 
				";
	
	$query->querymultiple($queryst);
	
	my $arreglo	= $query->getfilas();
	my $cant  	= $query->getcantfilas();	
	
	return $arreglo, $cant;
	
}

1;
