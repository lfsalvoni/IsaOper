 #!/usr/bin/perl
##############################################################################
# Nombre Clase: 	Container
# Ubicación:		Cnt
# Descripción: 		Administra Contenedores
#
# Version:				1.00
# Fecha de Release:		11/12/2009
# Autor:				Martha Quinteros
##############################################################################
package Cnt::Booking;
use strict;
use Std::Solapas;
use Cnt::Config;
use Std::Config;
use Std::Fecha;

use Cnt::Container;


sub new {
	my $class        = shift;
	my $conexion     = shift;
	my $booking = shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $booking ne "" ) {
		$object->getInfoBooking($booking);
		
	}
	else {
		$object->inicializoBooking();
	}

	return $object;
}

sub getInfoBooking {
	my $object       = shift;
	my $booking = shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	$query_stmt = "SELECT  ";
	$query_stmt .= "    b.booking, ";
	$query_stmt .= "    b.id_client, ";
	$query_stmt .= "    b.id_trader, ";
	$query_stmt .= "    c2.descripcion desc_trader, ";
	$query_stmt .= "    c.descripcion desc_client, ";
	$query_stmt .= "    b.id_viaje, ";
	$query_stmt .= "    v.codigo_viaje, ";
	$query_stmt .= "    bq.nombre desc_buque, ";
	$query_stmt .= "    b.create_date, ";
	$query_stmt .= "    b.cant_containers, ";
	$query_stmt .= "    b.type_code, ";
	$query_stmt .= "    b.cargo_code, ";
	$query_stmt .= "    b.booking_externo, ";
	$query_stmt .= "    b.content_descrip ";
	$query_stmt .= " FROM cnt_clients c, cnt_clients c2, cnt_bookings b ";
	$query_stmt .= "		left join cnt_viajes v 	ON v.id_viaje 	= b.id_viaje ";
	$query_stmt .= "		left join cnt_buques bq ON bq.id_buque 	= v.id_buque	";
	$query_stmt .= " WHERE booking 		= '" . $booking . "' ";
	$query_stmt .= " AND  b.id_client 	= c.id_client ";
	$query_stmt .= " AND  b.id_trader 	= c2.id_client ";
	
	my $query_rec = $query->queryrecord($query_stmt);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty( 'booking',   		$query_rec->{'booking'} );
	$object->setProperty( 'id_client', 		$query_rec->{'id_client'} );
	$object->setProperty( 'id_trader', 		$query_rec->{'id_trader'} );
	$object->setProperty( 'desc_client', 	$query_rec->{'desc_client'} );
	$object->setProperty( 'desc_trader', 	$query_rec->{'desc_trader'} );
	$object->setProperty( 'id_viaje', 		$query_rec->{'id_viaje'} );
	$object->setProperty( 'codigo_viaje',	$query_rec->{'codigo_viaje'} );
	$object->setProperty( 'desc_buque',		$query_rec->{'desc_buque'} );
	$object->setProperty( 'cant_containers',$query_rec->{'cant_containers'} );
	$object->setProperty( 'type_code', 		$query_rec->{'type_code'} );
	$object->setProperty( 'cargo_code', 	$query_rec->{'cargo_code'} );
	$object->setProperty( 'booking_externo',$query_rec->{'booking_externo'} );
	$object->setProperty( 'create_date',	$query_rec->{'create_date'} );
	$object->setProperty( 'content_descrip',	$query_rec->{'content_descrip'} );
	
	return 1;
}


sub graboBooking {
	my $object = shift;

	
	#=======================================
	# Grabo Container
	#=======================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO cnt_bookings ( ";
	$txtconsulta .= "   booking, ";
	$txtconsulta .= "   id_client, ";
	$txtconsulta .= "   id_trader, ";
	$txtconsulta .= "   id_viaje, ";
	$txtconsulta .= "   create_date, ";
	$txtconsulta .= "   cant_containers, ";
	$txtconsulta .= "   type_code, ";
	$txtconsulta .= "   cargo_code, ";
	$txtconsulta .= "   booking_externo, ";
	$txtconsulta .= "   content_descrip ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "   '" 	. $object->getProperty('booking') 			. "' ,";
	$txtconsulta .= "   " 	. $object->getProperty('id_client') 		. " ,";
	$txtconsulta .= "   " 	. $object->getProperty('id_trader') 		. " ,";
	if ( $object->getProperty('id_viaje') eq " "  or !$object->getProperty('id_viaje') ){
		$txtconsulta .= "   NULL ,";
	}else{
		
		$txtconsulta .= "   " 	. $object->getProperty('id_viaje') 			. " ,";
	}	
	$txtconsulta .= "   getdate() ,";
	$txtconsulta .= "   " 	. $object->getProperty('cant_containers') . " ,";
	$txtconsulta .= "   '" 	. $object->getProperty('type_code') . "' ,";
	$txtconsulta .= "   '" 	. $object->getProperty('cargo_code') . "' ,";
	$txtconsulta .= "   '" 	. $object->getProperty('booking_externo') 	. "', "		;
	$txtconsulta .= "   '" 	. $object->getProperty('content_descrip') 	. "' "		;
	$txtconsulta .= " ) ";

	$Std::Config::debugging_digikol->ShowOnDebug('query booking ' . $txtconsulta . ' <br>');
	return $query->ejecutatran($txtconsulta);

}

sub cantidadBooking {

	my $object = shift;
	
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	
	$txtconsulta .= " SELECT count(1) as cant_cont " ;
	$txtconsulta .= " FROM cnt_mov_containers_det " ;
	$txtconsulta .= " WHERE booking = '"  . $object->getProperty('booking') . "' ";
	$Std::Config::debugging_digikol->ShowOnDebug('Consulto cantidad  booking ' . $txtconsulta . ' <br>');
	my $query_rec = $query->queryrecord($txtconsulta);

	return $query_rec->{'cant_cont'};
	
}
	
sub eliminoBooking {
	my $object = shift;

	
	#=======================================
	# Grabo Container
	#=======================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	
	my $txtconsulta = "";
	$txtconsulta .= "DELETE FROM  cnt_bookings  ";
	$txtconsulta .= " WHERE booking = '" . $object->getProperty('booking') . "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Elimino booking ' . $txtconsulta . ' <br>');
	return $query->ejecutatran($txtconsulta);

}

sub updateBooking {
	my $object = shift;

	
	#=======================================
	# Grabo Container
	#=======================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE cnt_bookings  ";
	$txtconsulta .= "  SET id_client = " . $object->getProperty('id_client') . ", ";
	$txtconsulta .= "   id_trader = " . $object->getProperty('id_trader') . " ,";
	$txtconsulta .= "   id_viaje = ";
	if ( $object->getProperty('id_viaje') eq " "  or !$object->getProperty('id_viaje') ){
		$txtconsulta .= "   NULL ,";
	}else{
		
		$txtconsulta .= "   " 	. $object->getProperty('id_viaje') 			. " ,";
	}
	$txtconsulta .= "   cant_containers = " . $object->getProperty('cant_containers') . " ,";
	$txtconsulta .= "   type_code 		= '" . $object->getProperty('type_code') . "' ,";
	$txtconsulta .= "   cargo_code 		= '" . $object->getProperty('cargo_code') . "' ,";
	$txtconsulta .= "   booking_externo = '" . $object->getProperty('booking_externo') . "', ";
	$txtconsulta .= "   content_descrip = '" . $object->getProperty('content_descrip') . "' ";
	$txtconsulta .= " WHERE ";
	$txtconsulta .= "   booking = '" 	. $object->getProperty('booking') 			. "'";

	$Std::Config::debugging_digikol->ShowOnDebug('query booking ' . $txtconsulta . ' <br>');
	return $query->ejecutatran($txtconsulta);
}

sub inicializoBooking {
	my $object = shift;

	$object->setProperty( 'booking',      		'' );
	$object->setProperty( 'id_client',          '' );
	$object->setProperty( 'id_trader',          '' );
	$object->setProperty( 'id_viaje', 			'' );
	$object->setProperty( 'create_date', 		'' );
	$object->setProperty( 'cant_containers',  	'' );
	$object->setProperty( 'type_code', 	        '' );
	$object->setProperty( 'cargo_code',         '' );
	$object->setProperty( 'booking_externo',  	'' );
	$object->setProperty( 'content_descrip',  	'' );
	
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


sub getBotonera() {
	my $object 	= shift;
	my $tipo 	= shift;

	my $txt_botonera="";

	### Seteo imagen para el boton Editar cotización
	my $tagimgedit 	= Std::HTMLObject->new();
	$tagimgedit->setproperty('tipo','img');
	$tagimgedit->setproperty('name','img_edit');
	$tagimgedit->setproperty('alt','Editar Booking');

	### Seteo imagen para el boton Editar Inhabilitado
	my $tagimgeditinhab 	= Std::HTMLObject->new();
	$tagimgeditinhab->setproperty('tipo','img');
	$tagimgeditinhab->setproperty('name','img_edit');
	$tagimgeditinhab->setproperty('alt','No se puede editar el booking');

	### Seteo imagen para el boton Ver o Consultar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_view');
	if ($tipo eq "GRANDE")
		{$tagimgview->setproperty('alt','Consulta de Bookings');}
	else
		{$tagimgview->setproperty('alt','Ver booking');}

	### Seteo imagen para el boton Eliminar
	my $tagimgdelete	= Std::HTMLObject->new();
	$tagimgdelete->setproperty('tipo','img');
	$tagimgdelete->setproperty('name','img_delete');
	$tagimgdelete->setproperty('alt','Eliminar booking');

	### Seteo imagen para el boton Eliminar Inhabilitado
	my $tagimgdeleteinhab	= Std::HTMLObject->new();
	$tagimgdeleteinhab->setproperty('tipo','img');
	$tagimgdeleteinhab->setproperty('name','img_delete');
	$tagimgdeleteinhab->setproperty('alt','No se puede eliminar el booking');

	
	
	my $atributos=undef;
	if ($tipo eq "GRANDE")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgedit->setproperty('src',$Std::Theme::botoneditargde);
			$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditargdeinhab);
			$tagimgview->setproperty('src',$Std::Theme::botonconsultargde);
			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminargde);
			$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminargdeinhab);
			
			
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgedit->setproperty('src',$Std::Theme::botoneditar);
			$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditarinhab);
			$tagimgview->setproperty('src',$Std::Theme::botonconsultar);
			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminar);
			$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminarinhab);
			
		}

	$tagimgedit->setproperty('atributos',$atributos);
	$tagimgeditinhab->setproperty('atributos',$atributos);
	$tagimgview->setproperty('atributos',$atributos);
	$tagimgdelete->setproperty('atributos',$atributos);
	$tagimgdeleteinhab->setproperty('atributos',$atributos);
	
	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	# Armo celda de Visualizacion
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	if ($tipo eq "GRANDE")
		{$linktag->setproperty('href', $Cnt::Config::cgilisbookings);}
	else
		{$linktag->setproperty('href', $Cnt::Config::cgibookings . "?action=view&id=" . $object->getProperty('booking'));}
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

	# Armo celda de Edición (Solo si está en etapa de Cotización) y es la botonera grande
	#if ($tipo eq "GRANDE")
	#	{
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkeditar');
			$linktag->setproperty('href', $Cnt::Config::cgibookings . "?action=edit&id=" . $object->getProperty('booking'));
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
	#}

	# Armo celda de Eliminación (VERIFICAR QUE SOLO SE PUEDA BORRAR SI NO TIENE MOVIMIENTOS )
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkdelete');
	$linktag->setproperty('href', "javascript:elimina('eliminar Booking','" . $Cnt::Config::cgibookings . "?action=delete&id=" . $object->getProperty('booking') . "');");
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

sub obtengoContenedores{

	my $object	= shift;
	my $queryst="";

	my $fechaaux	= Std::Fecha->new();
	
	$queryst =" SELECT  ";
	$queryst.="		c.id_container,";
	$queryst.="		c.id_type,";
	$queryst.="		tp.type_name as type_name,";
	$queryst.="		md.id_cargo,";
	$queryst.="		cc.cargo_name, ";
	$queryst.="		convert(char(10), min(md.fecha_ingreso), 105) as fecha_ingreso ";
	$queryst.=" FROM 	cnt_containers c, cnt_containers_types tp, cnt_containers_cargo cc, ";
	$queryst.="			cnt_mov_containers_det md ";
	$queryst.=" WHERE   md.id_container = c.id_container";
	$queryst.="		AND c.id_type = tp.id_type";
	$queryst.="		AND md.id_cargo = cc.id_cargo";
	$queryst.="		AND md.booking = '" . $object->getProperty('booking') . "' ";
	$queryst.="	group by c.id_container, c.id_type,";
	$queryst.="		tp.type_name ,";
	$queryst.="		md.id_cargo,";
	$queryst.="		cc.cargo_name ";

	

	$Std::Config::debugging_digikol->ShowOnDebug('Containers del booking: ' . $queryst . '<br>');
	my $queryitems		= Std::Query->new($object->{'CONEXION'});
	$queryitems->querymultiple($queryst);
	my $arregloitems	= $queryitems->getfilas();
	my $cantitems   	= $queryitems->getcantfilas();

    my $listado_html	="";
    
    $listado_html .= "<table border=\"1\" cellpadding=\"1\" cellspacing=\"1\" width = \"100%\">\n";

    #==== Header de la Columna Id Container
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_idcontainer');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Container');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Tipo
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_tipo');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Tipo');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Carga
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_carga');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Carga');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna fecha
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha_ing');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha Ingreso');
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
	
		
    for (my $x_items=0; $x_items<$cantitems; $x_items++)
	{
        $listado_html .= "<tr>\n";
	
		#==== Detalle de la Columna container
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','container_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arregloitems->[$x_items]{'id_container'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna tipo contenedor
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tipo_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arregloitems->[$x_items]{'type_name'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna cargo name
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','carga_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arregloitems->[$x_items]{'cargo_name'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Detalle de la Columna Fecha Ing name
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fecha_ing_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$arregloitems->[$x_items]{'fecha_ingreso'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		# Acciones		
		my $containeraux	= Cnt::Container->new($object->{'CONEXION'},$arregloitems->[$x_items]{'id_container'});
		my $permite_delete = 'Y';
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$containeraux->getBotonera());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
	}

   #==== Imprimo Fila Final
   if ($cantitems == 0)
   	{
		#==== Movimiento sin contenedores
	   $listado_html .= "<tr>\n";

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','no_hay_items');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Booking aun no tiene contenedores asociados.');
		my $atributos=undef;
		$atributos->{'colspan'}='4';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
   	}
   else
	{
        $listado_html .= "<tr>\n";

		#====  Pie de la Columna Containers
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_cont');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#====  Pie de la Columna tipo
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_tipo');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#====  Pie de la Columna tipo
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_carga');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#====  Pie de la Columna Fecha Ing
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_fecha_ing');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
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

   return $listado_html	;
	
}




1;
