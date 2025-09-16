#!/usr/bin/perl 
##############################################################################
# Nombre Clase: 	Buque
# Ubicación:		Ope
# Descripción: 		Administra Buques
#
# Version:				1.00
# Fecha de Release:		05/09/2007
# Autor:				Diego Arcusin
##############################################################################
package Ope::Buque;
use strict;
use Std::Numero;
use Number::Format;
use Seg::Permisos;
use POSIX qw(ceil floor);

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_buque		= shift;	

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ($id_buque ne "") {
		$object->getDatosBuque($id_buque);
	}
	else {
		$object->inicializoBuque();
	}

	return $object;
}

sub getDatosBuque {
	my $object       = shift;
	my $id_buque = shift;
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT * ";
	$queryst.=" FROM isa_buques ";
	$queryst.=" WHERE id_buque = " . $id_buque . " ";
	$Std::Config::debugging_digikol->ShowOnDebug('BUQUE.pm --> getDatosBuque  consulta :  ' .  $queryst. '  <br>');
	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_buque',	$query_rec->{'id_buque'} );
	$object->setProperty('nombre', 	  	$query_rec->{'nombre'} );
	$object->setProperty('eslora', 		$query_rec->{'eslora'} );
	$object->setProperty('manga', 		$query_rec->{'manga'} );
	$object->setProperty('puntal', 	  	$query_rec->{'puntal'} );
	$object->setProperty('calado',  	$query_rec->{'calado'} );
	$object->setProperty('tonel', 	 	ceil($query_rec->{'tonel'}) );
	$object->setProperty('tonel_bruto',	ceil($query_rec->{'tonel_bruto'}) );
	$object->setProperty('bandera',   	$query_rec->{'bandera'} );
	$object->setProperty('tipo_buque', 	$query_rec->{'tipo_buque'} );
	$object->setProperty('id_estado', 	$query_rec->{'id_estado'} );
	$object->setProperty('cargo_holds', $query_rec->{'cargo_holds'} );
	$object->setProperty('call_sign', 	$query_rec->{'call_sign'} );
	$object->setProperty('dwt', 		ceil($query_rec->{'dwt'}) );
	$object->setProperty('imo', 		ceil($query_rec->{'imo'}) );
	$object->setProperty('size', 		$query_rec->{'size'} );
	$object->setProperty('coeficiente_fiscal', 		$query_rec->{'dwt'} );

	my $cf=($object->getProperty('manga') * $object->getProperty('puntal') * $object->getProperty('eslora')) / 800;
	my $numero = Std::Numero->new($cf);
	# my $numero_format =  Number::Format->new();
	# $numero_format->round($cf, 0);
	# $Std::Config::debugging_digikol->ShowOnDebug('BUQUE.pm --> getDatosBuque :  ' . $numero_format->round($cf, 0) . '  <br>');
	
	$object->setProperty('coeficiente_fiscal', $numero->ceiling());
	##$object->setProperty('coeficiente_fiscal', $numero_format->round($cf, 0));

	return 1;
}

## armo consulta para traer solo el dato del nombre de buque cotización. MMQT - 05112023

sub getNombreBuqueCotizacion {

	my $object 			= shift;
	my $id_operacion	= shift;
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $queryst="";
	$queryst.=" SELECT nombre_buque ";
	$queryst.=" FROM isa_operaciones_buques ";
	$queryst.=" WHERE id_operacion = " . $id_operacion . " ";
	$Std::Config::debugging_digikol->ShowOnDebug('BUQUE.pm --> getDatosBuque consulta : ' .$queryst);
	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('nombre', 	  	$query_rec->{'nombre_buque'} );
	
	return 1;

}



sub getDatosBuqueCotizacion {

	my $object 		= shift;
	my $id_operacion	= shift;
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT * ";
	$queryst.=" FROM isa_operaciones_buques ";
	$queryst.=" WHERE id_operacion = " . $id_operacion . " ";
	$Std::Config::debugging_digikol->ShowOnDebug('BUQUE.pm --> getDatosBuque consulta : ' .$queryst);
	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_buque_op',	$query_rec->{'id_buque_op'} );
	$object->setProperty('nombre', 	  	$query_rec->{'nombre_buque'} );
	$object->setProperty('dwt', 	  	$query_rec->{'dwt'} );
	$object->setProperty('eslora', 		$query_rec->{'eslora'} );
	$object->setProperty('manga', 		$query_rec->{'manga'} );
	$object->setProperty('puntal', 	  	$query_rec->{'puntal'} );
	$object->setProperty('calado',  	$query_rec->{'calado'} );
	$object->setProperty('tonel', 	 	$query_rec->{'tonel'} );
	$object->setProperty('tonel_bruto',	$query_rec->{'tonel_bruto'} );
	$object->setProperty('tipo_buque', 	$query_rec->{'tipo_buque'} );
	$object->setProperty('size', 		$query_rec->{'size'} );
	
	my $cf=($object->getProperty('manga') * $object->getProperty('puntal') * $object->getProperty('eslora')) / 800;
	$Std::Config::debugging_digikol->ShowOnDebug('BUQUE.pm --> getDatosBuque - cf :  ' . $cf . '  <br>');
	my $numero = Std::Numero->new($cf);
	# my $numero_format =  Number::Format->new();
	# $numero_format->round($cf, 0);
	# $Std::Config::debugging_digikol->ShowOnDebug('BUQUE.pm --> getDatosBuque :  ' . $numero_format->round($cf, 0) . '  <br>');
	
	$object->setProperty('coeficiente_fiscal', $numero->ceiling());
	##$object->setProperty('coeficiente_fiscal', $numero_format->round($cf, 0));

	return 1;

}

sub inicializoBuque{
	my $object = shift;

	$object->setProperty('id_buque',	'' );
	$object->setProperty('nombre', 	  	'' );
	$object->setProperty('eslora', 		'' );
	$object->setProperty('manga', 		'' );
	$object->setProperty('puntal', 	  	'' );
	$object->setProperty('calado',  	'' );
	$object->setProperty('tonel', 	 	'' );
	$object->setProperty('tonel_bruto',	'' );
	$object->setProperty('bandera',   	'' );
	$object->setProperty('tipo_buque', 	'' );
	$object->setProperty('id_estado', 	'' );
	$object->setProperty('cargo_holds', '' );
	$object->setProperty('call_sign', 	'' );
	$object->setProperty('dwt', 		'' );
	$object->setProperty('imo', 		'' );
	$object->setProperty('size', 		'' );
	$object->setProperty('coeficiente_fiscal', 	'' );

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

sub getBotoneraPopUp {
	my $object 			= shift;
	my $permisos		= shift;
	my $botoneraparam 	= shift;
	my $tipo 			= shift;

	my $txtbotonera="";

   	

	my $cgiaux=$Seg::Config::cgiabmgen;
	
	$Std::Config::debugging_digikol->ShowOnDebug("En botonera <br>");
	
	if ($botoneraparam eq "INICIAL")
	    {
			$txtbotonera.="<table width=\"0\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
			$txtbotonera.=" <tr> \n";
			$txtbotonera.=" <td><a href=\"" .$Ope::Config::cgibuques . "?action=edit&id_buque=" . $object->getProperty('id_buque') . "\" target=\"_blank\"><img src=\"" . $Seg::Config::botoneditargde . "\" width=\"100\" border=\"0\" alt=\"Editar\"></a></td>\n";
			$txtbotonera.=" </tr>\n";
			$txtbotonera.="</table>\n";
		    }
	}

sub getBotonera {
	my $object 			= shift;
	my $permisos		= shift;
	my $botoneraparam 	= shift;
	my $tipo 			= shift;

	my $txtbotonera="";

   	

	my $cgiaux=$Seg::Config::cgiabmgen;
	
	$Std::Config::debugging_digikol->ShowOnDebug("En botonera <br>");
	
	if ($botoneraparam eq "FULL")
	{
			$txtbotonera.="<table width=\"0\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
			$txtbotonera.=" <tr> \n";


			if ($object->getProperty('id_buque') > 1)
			{
				## Verifico la existencia de operaciones ...
				my $query		= Std::Query->new( $object->{'CONEXION'});
				my $ope_tiene_operaciones = $query->queryrecord( " SELECT distinct 'Y' as tiene FROM isa_buques bu "
																	. "INNER JOIN isa_operaciones_cab oc ON bu.id_buque = oc.id_buque" 
																	." WHERE bu.id_buque = " . $object->getProperty('id_buque') );
				$Std::Config::debugging_digikol->ShowOnDebug('Tiene Operacion : ' . $ope_tiene_operaciones->{'tiene'} . '  <br>');

				# Accion Alta
				if (!$permisos->tienepermiso('alta'))
				{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botonagregargdeinhab . "\" width=\"100\" border=\"0\" alt=\"No se puede agregar\"></td>\n";}
				else
				{$txtbotonera.="  <td><a href=\"" . $Ope::Config::cgibuques . "?action=alta\"><img src=\"" . $Seg::Config::botonagregargde . "\" width=\"100\" border=\"0\" alt=\"Agregar\"></a></td>\n";}

				# Accion Modificacion
				if (!$permisos->tienepermiso('modificacion'))
					{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneditargdeinhab . "\" width=\"100\" border=\"0\" alt=\"No se puede agregar\"></td>\n";}
				else
					{$txtbotonera.="  <td><a href=\"" .$Ope::Config::cgibuques . "?action=edit&id_buque=" . $object->getProperty('id_buque') . " \"><img src=\"" . $Seg::Config::botoneditargde . "\" width=\"100\" border=\"0\" alt=\"Editar\"></a></td>\n";}	
				# Acci�n baja
				if ($ope_tiene_operaciones->{'tiene'} eq 'Y')
					{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" width=\"100\" border=\"0\" alt=\"No se puede eliminar\"></td>\n";}
				else
					{
						# Accion baja
					if (!$permisos->tienepermiso('baja'))
						{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" width=\"100\" border=\"0\" alt=\"No se puede agregar\"></td>\n";}
					else
						{$txtbotonera.="  <td><a href=\"" .$Ope::Config::cgibuques . "?action=delete&id_buque=". $object->getProperty('id_buque') . " \"><img src=\"" . $Seg::Config::botoneliminargde . "\" width=\"100\" border=\"0\" alt=\"Borrar\"></a></td>\n";}
				}
				$txtbotonera.="  <td><a href=\"" . $Ope::Config::cgibuques . "?action=consulta\"><img src=\"" . $Seg::Config::botonconsultargde . "\" width=\"100\" border=\"0\" alt=\"Consultar\"></a></td>\n";
				$txtbotonera.="  <td><a href=\"" . $Ope::Config::cgicargarcertificados . "?action=view&id_buque=" . $object->getProperty('id_buque') . " \"><img src=\"" . $Std::Theme::botonadjuntogde . "\" width=\"100\" border=\"0\" alt=\"Consultar\"></a></td>\n";
				$txtbotonera.=" </tr>\n";
				$txtbotonera.="</table>\n";																				
			}else{
				# Accion Alta
				if (!$permisos->tienepermiso('alta'))
				{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botonagregargdeinhab . "\" width=\"100\" border=\"0\" alt=\"No se puede agregar\"></td>\n";}
				else
				{$txtbotonera.="  <td><a href=\"" . $Ope::Config::cgibuques . "?action=alta\"><img src=\"" . $Seg::Config::botonagregargde . "\" width=\"100\" border=\"0\" alt=\"Agregar\"></a></td>\n";}

				# Acci�n modificaci�n
				$txtbotonera.="  <td><a href=\"" .$Ope::Config::cgibuques . "?action=edit&id_buque=" . $object->getProperty('id_buque') . " \"><img src=\"" . $Seg::Config::botoneditargde . "\" width=\"100\" border=\"0\" alt=\"Editar\"></a></td>\n";
				# Acci�n baja
				$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" width=\"100\" border=\"0\" alt=\"No se puede eliminar\"></td>\n";
				# Accion Consulta
				$txtbotonera.="  <td><a href=\"" . $Ope::Config::cgibuques . "?action=consulta\"><img src=\"" . $Seg::Config::botonconsultargde . "\" width=\"100\" border=\"0\" alt=\"Consultar\"></a></td>\n";
				$txtbotonera.=" </tr>\n";
				$txtbotonera.="</table>\n";
			    }
	   	}
	elsif ($botoneraparam eq "INICIAL")
	 {	    	
		
				$Std::Config::debugging_digikol->ShowOnDebug("voy por la botonera inicial <br>");
				$txtbotonera.="<table width=\"0\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
				$txtbotonera.=" <tr> \n";

			 	 
				# Accion Alta
				if (!$permisos->tienepermiso('alta'))
				{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botonagregargdeinhab . "\" width=\"100\" border=\"0\" alt=\"No se puede agregar\"></td>\n";}
				else
				{$txtbotonera.="  <td><a href=\"" . $Ope::Config::cgibuques . "?action=alta\"><img src=\"" . $Seg::Config::botonagregargde . "\" width=\"100\" border=\"0\" alt=\"Agregar\"></a></td>\n";}

				$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneditargdeinhab . "\" width=\"100\" border=\"0\" alt=\"Editar\"></td>\n";
				$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></td>\n";
				$txtbotonera.="  <td><a href=\"" .   $Ope::Config::cgibuques . "?action=consulta\"><img src=\"" . $Seg::Config::botonconsultargde . "\" width=\"100\" border=\"0\" alt=\"Consultar\"></a></td>\n";

				$txtbotonera.=" </tr>\n";
				$txtbotonera.="</table>\n";


	}else
	{

	### Seteo imagen para el boton Editar Buque
	my $tagimgedit 	= Std::HTMLObject->new();
	$tagimgedit->setproperty('tipo','img');
	$tagimgedit->setproperty('name','img_edit');
	$tagimgedit->setproperty('alt','Editar buque');

	### Seteo imagen para el boton Editar Inhabilitado
	my $tagimgeditinhab 	= Std::HTMLObject->new();
	$tagimgeditinhab->setproperty('tipo','img');
	$tagimgeditinhab->setproperty('name','img_edit');
	$tagimgeditinhab->setproperty('alt','No se puede editar el buque');

	### Seteo imagen para el boton Ver o Consultar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_view');
	if ($tipo eq "GRANDE")
		{$tagimgview->setproperty('alt','Consulta de Buques');}
	else
		{$tagimgview->setproperty('alt','Ver buque');}

	### Seteo imagen para el boton Eliminar
	my $tagimgdelete	= Std::HTMLObject->new();
	$tagimgdelete->setproperty('tipo','img');
	$tagimgdelete->setproperty('name','img_delete');
	$tagimgdelete->setproperty('alt','Eliminar buque');

	### Seteo imagen para el boton Eliminar Inhabilitado
	my $tagimgdeleteinhab	= Std::HTMLObject->new();
	$tagimgdeleteinhab->setproperty('tipo','img');
	$tagimgdeleteinhab->setproperty('name','img_delete');
	$tagimgdeleteinhab->setproperty('alt','No se puede eliminar el buque');

	###  Adjuntos
	my $tagimgadjunto	= Std::HTMLObject->new();
	$tagimgadjunto->setproperty('tipo','img');
	$tagimgadjunto->setproperty('name','img_adjuntos');
	$tagimgadjunto->setproperty('alt','Cargar Documento');

	my $atributos=undef;

	
	$atributos->{'height'}='25';
	$atributos->{'border'}='0';

	$tagimgedit->setproperty('src',$Std::Theme::botoneditar);
	$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditarinhab);
	$tagimgview->setproperty('src',$Std::Theme::botonconsultar);
	$tagimgdelete->setproperty('src',$Std::Theme::botoneliminar);
	$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminarinhab);
	$tagimgadjunto->setproperty('src',$Std::Theme::botonadjunto);


	$tagimgedit->setproperty('atributos',$atributos);
	$tagimgeditinhab->setproperty('atributos',$atributos);
	$tagimgview->setproperty('atributos',$atributos);
	$tagimgdelete->setproperty('atributos',$atributos);
	$tagimgdeleteinhab->setproperty('atributos',$atributos);
	$tagimgadjunto->setproperty('atributos',$atributos);

	$txtbotonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txtbotonera.="	<tr>\n";

	if ($object->getProperty('id_buque') > 1)
	{

		## Verifico la existencia de operaciones ...
		my $query		= Std::Query->new( $object->{'CONEXION'});
		my $ope_tiene_operaciones = $query->queryrecord( " SELECT distinct 'Y' as tiene FROM isa_buques bu "
															. "INNER JOIN isa_operaciones_cab oc ON bu.id_buque = oc.id_buque" 
															." WHERE bu.id_buque = " . $object->getProperty('id_buque') );
		$Std::Config::debugging_digikol->ShowOnDebug('Tiene Operacion : ' . $ope_tiene_operaciones->{'tiene'} . '  <br>');    
	 
			# Armo celda de View	
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkview');
			$linktag->setproperty('href', $Ope::Config::cgibuques . "?action=view&id_buque=" . $object->getProperty('id_buque'));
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
			$txtbotonera.=$tag->gethtml();

			# Armo celda de Edit
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkeditar');
			$linktag->setproperty('href', $Ope::Config::cgibuques . "?action=edit&id_buque=" . $object->getProperty('id_buque'));
			$linktag->setproperty('content',$tagimgedit->gethtml());
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','edit');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			if ( $permisos->tienepermiso('modificacion'))
				{$tag->setproperty('content', $linktag->gethtml());
			} else
				{ $tag->setproperty('content',$tagimgeditinhab->gethtml());}
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$txtbotonera.=$tag->gethtml();

			# Armo celda de Delete
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkdelete');
			$linktag->setproperty('href', $Ope::Config::cgibuques . "?action=delete&id_buque=" . $object->getProperty('id_buque'));
			$linktag->setproperty('content',$tagimgdelete->gethtml());
			my $atributos=undef;
			$linktag->setproperty('atributos',$atributos);

			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','delete');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			if ( $ope_tiene_operaciones->{'tiene'} eq 'Y' )
				{$tag->setproperty('content',$tagimgdeleteinhab->gethtml());}
			else
				{
					if ( $permisos->tienepermiso('baja'))
						{$tag->setproperty('content', $linktag->gethtml());
					} else
					{ $tag->setproperty('content',$tagimgdeleteinhab->gethtml());}
					}
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$txtbotonera.=$tag->gethtml();

			if ($permisos->tienepermiso('alta'))
			{
				# Armo celda de Adjuntos	
				my $linktag = Std::HTMLObject->new();
				$linktag->setproperty('tipo', 'link');
				$linktag->setproperty('name', 'linkadjunto');
				$linktag->setproperty('href', $Ope::Config::cgicargarcertificados . "?action=view&id_buque=" . $object->getProperty('id_buque') );
				$linktag->setproperty('content',$tagimgadjunto->gethtml());
				my $atributos=undef;
				$linktag->setproperty('atributos',$atributos);

				my $tag = Std::HTMLObject->new();
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','adjuntar');
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$linktag->gethtml());
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$txtbotonera.=$tag->gethtml();
			}	
		
	}	

	$txtbotonera.="	</tr>\n";
	$txtbotonera.="</table>\n";

}

	return $txtbotonera;
}



sub buscoSize {

	my $object  = shift;
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );

	#### Busco el size del buque, si tiene se grabara con su id_size.. si no grabara Nulo
	my $size_consulta = "";
	$size_consulta .= " SELECT pm.id_size id_size";
    $size_consulta .= " FROM isa_tipo_buques tb, isa_param_buques pm";
	$size_consulta .= " WHERE '" . $object->getProperty('tipo_buque')  . "' = tb.id_tipo_buque"; 
    $size_consulta .= " AND tb.id_clase = pm.id_clase";
    $size_consulta .= " AND '" . $object->getProperty('eslora')  . "' BETWEEN pm.eslora_desde and pm.eslora_hasta ";
    $size_consulta .= " AND '" . $object->getProperty('manga')  . "' BETWEEN pm.manga_desde and pm.manga_hasta ";
    $size_consulta .= " AND '" . $object->getProperty('puntal')  . "' BETWEEN pm.puntal_desde and pm.puntal_hasta ";
    $size_consulta .= " AND '" . $object->getProperty('calado')  . "' BETWEEN pm.calado_desde and pm.calado_hasta ";
    $size_consulta .= " AND '" . $object->getProperty('tonel')  . "' BETWEEN pm.tonel_desde and pm.tonel_hasta ";
    $size_consulta .= " AND '" . $object->getProperty('tonel_bruto')  . "' BETWEEN pm.gross_desde and pm.gross_hasta ";
    $size_consulta .= " AND '" . $object->getProperty('dwt')  . "' BETWEEN pm.dwt_desde and pm.dwt_hasta ; ";

    my $size_rec = $query->queryrecord($size_consulta);
    my $size_new = $size_rec->{'id_size'};
	
	$Std::Config::debugging_digikol->ShowOnDebug('buque Size: ' . $size_consulta . '  <br>'); 
	
	return $size_new;

}

sub graboBuque {

	my $object   = shift;
	
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );

	##Si el cargo_holds viene vacío, le asigno null para que no grabe 0 en la base
	my $cargo_holds = $object->getProperty('cargo_holds');
	if ($cargo_holds eq ""){
		$cargo_holds = "NULL";
	}
	#### Asigna el id_buque
	my $buq = "";
	$buq .="SELECT max(id_buque) + 1 new_buque ";
	$buq .=" FROM isa_buques ";
	my $buque_rec = $query->queryrecord($buq);
	my $buque_new = $buque_rec->{'new_buque'};

	#### Calcula el coeficiente fiscal
	my $cf=($object->getProperty('manga') * $object->getProperty('puntal') * $object->getProperty('eslora')) / 800;
	my $numero = Std::Numero->new($cf);

	#### Si tiene size, lo trae
	my $size_new = shift;
	my $size = $object->buscoSize($size_new);

	#### Inserto el buque en la base de datos
	my $txtconsulta = "";
	$txtconsulta .= " INSERT INTO isa_buques ( id_buque, nombre, eslora, manga, puntal, ";
    $txtconsulta .= "                         calado, tonel, tonel_bruto, bandera, tipo_buque, ";
	$txtconsulta .= "                         id_estado, cargo_holds, call_sign, dwt, coeficiente_fiscal, size, imo, id_usuario )"; 
    $txtconsulta .= " VALUES ( ";
    $txtconsulta .= " '" .  $buque_new  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('nombre')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('eslora')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('manga')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('puntal')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('calado')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('tonel')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('tonel_bruto')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('bandera')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('tipo_buque')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('id_estado')  . "' ";
	$txtconsulta .= ", "  . $cargo_holds  . " ";
	$txtconsulta .= ", '" . $object->getProperty('call_sign')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('dwt')  . "' ";
	$txtconsulta .= ", '" . $object->setProperty('coeficiente_fiscal', $numero->ceiling()). "' ";
	$txtconsulta .= ", '" . $size . "'  ";
 	$txtconsulta .= ", '" . $object->getProperty('imo')  . "'  ";
 	$txtconsulta .= ", '" . $object->getProperty('id_usuario')  . "');  ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('Insert isa_buquess : ' . $txtconsulta . '  <br>'); 
	
	my $txt_errores = $query->ejecuta($txtconsulta);

	$object->setProperty('id_buque',	$buque_new);

	return $txt_errores;
}

sub actualizoBuque {

	my $object  = shift;

	my $cf=($object->getProperty('manga') * $object->getProperty('puntal') * $object->getProperty('eslora')) / 800;
	my $numero = Std::Numero->new($cf);

	##Si el cargo_holds viene vacío, le asigno null para que no grabe 0 en la base
	my $cargo_holds = $object->getProperty('cargo_holds');
	if ($cargo_holds eq ""){
		$cargo_holds = "NULL";
	}
	
	my $size_new = shift;
	my $size = $object->buscoSize($size_new);
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= " UPDATE isa_buques ";
	$txtconsulta .= "   SET  nombre 			= 	'" . $object->getProperty('nombre')  	. "' ";
	$txtconsulta .= ",       eslora 			= 	" . $object->getProperty('eslora')  	. " ";
	$txtconsulta .= ", 		 manga				= 	" . $object->getProperty('manga') 		 . " ";
	$txtconsulta .= ", 		 puntal				= 	" . $object->getProperty('puntal')  	. " ";
	$txtconsulta .= ", 		 coeficiente_fiscal	=	'" .  $object->setProperty('coeficiente_fiscal', $numero->ceiling())  		. "' ";
	$txtconsulta .= ", 		 calado 			= 	" . $object->getProperty('calado')  . " ";
	$txtconsulta .= ", 		 tonel 				= 	" . $object->getProperty('tonel')  		. " ";
	$txtconsulta .= ", 		 tonel_bruto 		= 	" . $object->getProperty('tonel_bruto')  . " ";
	$txtconsulta .= ",		 bandera 			= 	'" . $object->getProperty('bandera')  	. "' ";
	$txtconsulta .= ", 		 tipo_buque			=	'" . $object->getProperty('tipo_buque')  		. "' ";
	$txtconsulta .= ", 		 id_estado			=	'" . $object->getProperty('id_estado'). "' ";
	$txtconsulta .= ", 		 cargo_holds		=	" . $cargo_holds. " ";
	$txtconsulta .= ", 		 call_sign			=	'" . $object->getProperty('call_sign'). "' ";
	$txtconsulta .= ", 		 dwt 				=	" . $object->getProperty('dwt'). " ";
	$txtconsulta .= ", 		 size 				=	'" . $size. "' ";
	$txtconsulta .= ", 		 imo 				=	" . $object->getProperty('imo'). " ";
	$txtconsulta .= ", 		 id_usuario 		=	'" . $object->getProperty('id_usuario'). "' ";
	$txtconsulta .= ", 		 fecha_modificacion	=	getdate() ";

    $txtconsulta .= " WHERE  id_buque 		= " . $object->getProperty('id_buque')  				. "; ";

	$Std::Config::debugging_digikol->ShowOnDebug('Update isa_buques : ' . $txtconsulta . '  <br>'); 
	
	my $txt_errores = $query->ejecuta($txtconsulta);
	
	return $txt_errores;

} 
sub obtengoInfoBuque{

	my $object			= shift;
	my $forminput  		= shift;
	my $sucur_def		= shift;
	
	#### Obtengo info del buque si la opcion es listar
    my $queryst = "";
    $queryst.="SELECT  * ";
    $queryst.="FROM  ";
    $queryst.="	isa_buques ";
    $queryst.="	WHERE 1 = 1 ";
	if ($forminput->getfield('imo') ne "")
		{$queryst.="  AND imo = '" . $forminput->getfield('imo') . "' " ;}

	if ($forminput->getfield('nombre') ne "")
		{$queryst.="  AND id_buque = '" . $forminput->getfield('nombre') . "' " ;}		

	if ($forminput->getfield('eslora') ne "")
		{$queryst.="  AND eslora = " . $forminput->getfield('eslora') . " " ;}	

	if ($forminput->getfield('manga') ne "")
		{$queryst.="  AND manga = " . $forminput->getfield('manga') . " " ;}

	if ($forminput->getfield('puntal') ne "")
		{$queryst.="  AND puntal = " . $forminput->getfield('puntal') . " " ;}

	if ($forminput->getfield('coeficiente_fiscal') ne "")
		{$queryst.="  AND coeficiente_fiscal BETWEEN " .  $forminput->getfield('coeficiente_fiscal') ." " . "AND" ." " . $forminput->getfield('coeficiente_fiscal_hasta') . " " ;}

	if ($forminput->getfield('calado') ne "")
		{$queryst.="  AND calado = " . $forminput->getfield('calado') . " " ;}

	if ($forminput->getfield('tonel') ne "")
		{$queryst.="  AND tonel = " . $forminput->getfield('tonel') . " " ;}
		
	if ($forminput->getfield('tonel_bruto') ne "")
		{$queryst.="  AND tonel_bruto = " . $forminput->getfield('tonel_bruto') . " " ;}

	if ($forminput->getfield('bandera') ne "")
		{$queryst.="  AND bandera = '" . $forminput->getfield('bandera') . "' " ;}
	
	if ($sucur_def == '7')
		{$queryst.="  AND tipo_buque = 'CRU' " ;}
	elsif($forminput->getfield('tipo_buque') ne "")
		{$queryst.="  AND tipo_buque = '" . $forminput->getfield('tipo_buque') . "' " ;}

	if ($forminput->getfield('size') ne "")
		{$queryst.="  AND size IN  (" . $forminput->getfield('size') . ") " ;}

	if ($forminput->getfield('dwt') ne "")
		{$queryst.="  AND dwt = " . $forminput->getfield('dwt') . " " ;}

	if ($forminput->getfield('id_estado') ne "")
		{$queryst.="  AND id_estado = '" . $forminput->getfield('id_estado') . "' " ;}				

	if ($forminput->getfield('cargo_holds') ne "")
		{$queryst.="  AND cargo_holds = '" . $forminput->getfield('cargo_holds') . "' " ;}				

 	if ($forminput->getfield('call_sign') ne "")
		{$queryst.="  AND call_sign = '" . $forminput->getfield('call_sign') . "' " ;}		
  
	   		
	$Std::Config::debugging_digikol->ShowOnDebug('Listado de buques : ' . $queryst . '  <br>');                         
	my $querybuques	= Std::Query->new($object->{'CONEXION'});
	$querybuques->querymultiple($queryst);

	return $querybuques->getfilas(), $querybuques->getcantfilas();

	$object->setProperty('arreglobuques', $querybuques->getfilas());
	$object->setProperty('cantbuques',	   $querybuques->getcantfilas());
	
}
sub borroBuque{ 
	my $object		= shift; 
	my $query = Std::Query->new($object->{'CONEXION'}); 
	
	#===========================================	 
	# Borro tabla  
	#===========================================	 
	my $query_stmt   = ""; 
	$query_stmt   .= "DELETE FROM isa_buques  "; 
	$query_stmt   .= "  WHERE id_buque = " . $object->getProperty('id_buque') ; 

	my $txt_errores = $query->ejecuta($query_stmt); 

	return $txt_errores; 
}
sub existeImo{

	my $object			= shift;
	my $forminput  		= shift;
	my $id_buque_input  = shift;

	#### Consulto si existe IMO
	my $queryst = "";
	$queryst .="SELECT nombre ";
	$queryst .=" FROM isa_buques " ;
	$queryst .="  WHERE imo = '" . $forminput->getfield('imo') . "' and id_estado = 'OK' "  ;
	
	if ($id_buque_input){
		$queryst .="  and id_buque <> '".$id_buque_input."' "  ;
	}
	
	my $query	= Std::Query->new($object->{'CONEXION'});
	my $imo_rec = $query->queryrecord($queryst);
	my $imo_exist = $imo_rec->{'nombre'};
	return $imo_exist;
 }
 
sub existeCallSign{

	my $object			= shift;
	my $forminput  		= shift;
	my $id_buque_input  = shift;

	my $queryst = "";
	$queryst .="SELECT distinct 'R' as tiene ";
	$queryst .=" FROM isa_buques " ;
	$queryst .="  WHERE call_sign = '" . $forminput->getfield('call_sign') . "' and id_estado = 'OK'  "  ;
	
	if ($id_buque_input){
		$queryst .="  and id_buque <> '".$id_buque_input."' "  ;
	}
	
	my $query	= Std::Query->new($object->{'CONEXION'});
	my $call_sign_rec = $query->queryrecord($queryst);
	my $call_sign_exist = $call_sign_rec->{'tiene'};
	return $call_sign_exist;
 }
 sub buscoImo{
 	my $object 			= shift;

 	my $query = Std::Query->new($object->{'CONEXION'});

 	#### Busco el imo ingresado
 	my $queryst = "";
 	$queryst .="SELECT imo";
 	$queryst .=" FROM isa_buques";
 	$queryst .=" WHERE id_buque = '" . $object->getProperty('id_buque') . " '";

 	my $imo_rec = $query->queryrecord($queryst);
 	my $imo = $imo_rec->{'imo'};

 	return $imo;
 }

 sub buscoCallSign{
	 
 	my $object 			= shift;

 	my $query = Std::Query->new($object->{'CONEXION'});

 	#### Busco el call_sign ingresado
 	my $queryst = "";
 	$queryst .="SELECT call_sign";
 	$queryst .=" FROM isa_buques";
 	$queryst .=" WHERE id_buque = '" . $object->getProperty('id_buque') . " '";

 	my $call_sign_rec = $query->queryrecord($queryst);
 	my $call_sign = $call_sign_rec->{'call_sign'};

 	return $call_sign;
 }

sub existeBuque{
 
	my $object			= shift;
	my $forminput  		= shift;
	my $id_buque_input  = shift;

	#### Consulto si existe Buque
	my $queryst = "";
	$queryst .="SELECT distinct 'R' as tiene ";
	$queryst .=" FROM isa_buques " ;
	$queryst .=" WHERE imo 	= " . $forminput->getfield('imo') ;
	$queryst .=" AND eslora 	= " . $forminput->getfield('eslora') ;
	$queryst .=" AND manga 	= " . $forminput->getfield('manga') ;
	$queryst .=" AND puntal 	= " . $forminput->getfield('puntal') ;
	$queryst .=" AND calado 	= " . $forminput->getfield('calado') ;
	$queryst .=" AND tonel 	= " . $forminput->getfield('tonel') ;
	$queryst .=" AND tonel_bruto = " . $forminput->getfield('tonel_bruto') ;
	$queryst .=" AND dwt 		= " . $forminput->getfield('dwt') ;
	$queryst .="  and id_estado = 'OK' ";
	
	if ($id_buque_input){
		$queryst .="  and id_buque <> '".$id_buque_input."' "  ;
	}
	
	my $query	= Std::Query->new($object->{'CONEXION'});
	my $buque_rec = $query->queryrecord($queryst);
	my $buque_nuevo = $buque_rec->{'tiene'};

	return $buque_nuevo;
 }
 
sub checkBuqueName{ 

	my $object	= shift;
	my $name  	= shift;

	#### Consulto si existe Buque
	my $queryst = "";
	$queryst .="SELECT top 1 b.id_buque, b.nombre, b.eslora, b.manga, b.puntal, b.calado, b.coeficiente_fiscal, b.dwt, tb.descripcion as tipo_buque, p.nombre as pais ";
	$queryst .=" FROM isa_buques b " ;
	$queryst .=" LEFT JOIN isa_tipo_buques tb on b.tipo_buque = tb.id_tipo_buque " ;
	$queryst .=" LEFT JOIN isa_paises p on b.bandera = p.id_pais " ;
	
	

	$queryst .=" WHERE ltrim(rtrim(b.nombre)) = ltrim(rtrim('".$name."'))  " ;
	$queryst .="  and id_estado = 'OK' ";
	##$queryst .=" ORDER BY LEN(nombre) ASC  ";

	
	my $query	= Std::Query->new($object->{'CONEXION'});
	my $buque_rec = $query->queryrecord($queryst);

	return $buque_rec;


}


sub tableParamBuques () {
	my $object		= shift;
	my $id_item 	= shift;
	my $forminput 	= shift;
	my $id_sucursal	= shift;
	my $disabled	= shift;

	my $arreglosize;
	my $cantaparams = 0;

	#=== Cargo el Array de Puertos
	my $query_params= Std::Query->new($object->{'CONEXION'});
	my $txt_query = "SELECT * from isa_param_buques ";
	##Si la sucursal es navi, agrego sus puertos

	$query_params->querymultiple($txt_query );
	$arreglosize	= $query_params->getfilas();
	$cantaparams   	= $query_params->getcantfilas(); 
	 

    my $listado_html	="";
    my $validaciones	="";
    $listado_html .= "<table border=1 cellpadding=2 cellspacing=0>\n";
	
	
	#==== Headers =======
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_clase');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Clase');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_eslora_desde');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Eslora desde');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_eslora_hasta');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Eslora hasta');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_manga_desde');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Manga desde');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_manga_hasta');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Manga Hasta');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_puntal_desde');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Puntal desde');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_puntal_hasta');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Puntal hasta');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_calado_desde');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Calado desde');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_calado_hasta');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Calada hasta');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_tonel_desde');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Tonel desde');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_tonel_hasta');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Tonel hasta');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_gross_desde');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Gross desde');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_gross_hasta');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Gross hasta');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_dwt_desde');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','DWT desde');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_dwt_hasta');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','DWT hasta');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Campo cantidad de registros
	my $tag2 = Std::HTMLObject->new();	
	$tag2->setproperty('tipo','hidden');
	$tag2->setproperty('name','cant_size');
	$tag2->setproperty('value',$cantaparams);
	my $atributos=undef;
	$tag2->setproperty('atributos',$atributos);
	$listado_html.=$tag2->gethtml();


	
    for (my $x_params=0; $x_params<$cantaparams; $x_params++)
	{
	 	my $id_size	= $arreglosize->[$x_params]{'id_size'};
	 	my $desc	= $arreglosize->[$x_params]{'descripcion'};

		$listado_html .= "<tr>\n";
		#==== Detalle de la Columna Puerto
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','size_' . $id_size);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$desc);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','id_size_' . $id_size);
		$tag->setproperty('id','id_size_' . $id_size);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('value',$id_size);
		my $atributos=undef;
		$atributos->{'disabled'}='true';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $eslora_desde;  	
		my $eslora_hasta; 	
		my $manga_desde; 	
		my $manga_hasta; 	
		my $puntal_desde; 	
		my $puntal_hasta; 	
		my $calado_desde; 	
		my $calado_hasta; 	
		my $tonel_desde; 	
		my $tonel_hasta; 	
		my $gross_desde; 	
		my $gross_hasta; 	
		my $dwt_desde; 		
		my $dwt_hasta; 		
	
		if ($forminput){
			if ($forminput->getfield('precio_unitario_'.$id_size)){
				$eslora_desde 	= $forminput->getfield('eslora_desde_'.$id_size);
				$eslora_hasta 	= $forminput->getfield('eslora_hasta_'.$id_size);
				$manga_desde 	= $forminput->getfield('manga_desde_'.$id_size);
				$manga_hasta 	= $forminput->getfield('manga_hasta_'.$id_size);
				$puntal_desde 	= $forminput->getfield('puntal_desde_'.$id_size);
				$puntal_hasta 	= $forminput->getfield('puntal_hasta_'.$id_size);
				$calado_desde 	= $forminput->getfield('calado_desde_'.$id_size);
				$calado_hasta 	= $forminput->getfield('calado_hasta_'.$id_size);
				$tonel_desde 	= $forminput->getfield('tonel_desde_'.$id_size);
				$tonel_hasta 	= $forminput->getfield('tonel_hasta_'.$id_size);
				$gross_desde 	= $forminput->getfield('gross_desde_'.$id_size);
				$gross_hasta 	= $forminput->getfield('gross_hasta_'.$id_size);
				$dwt_desde 		= $forminput->getfield('dwt_desde_'.$id_size);
				$dwt_hasta 		= $forminput->getfield('dwt_hasta_'.$id_size);
				
			}
		}
		
		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name', 'eslora_desde_'.$id_size);
		$campoaux->setproperty('value',int($arreglosize->[$x_params]{'eslora_desde'}));
		my $atributos=undef;
		$atributos->{'size'}='5';
		$atributos->{'maxlength'}='10';
		$atributos->{'disabled'}='true';
		$atributos->{'style'}='background-color: #d1d1d1';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		my $content= $campoaux->gethtml();
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','eslora_desde'.$id_size);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name', 'eslora_hasta_'.$id_size);
		$campoaux->setproperty('value',int($arreglosize->[$x_params]{'eslora_hasta'}));
		my $atributos=undef;
		$atributos->{'size'}='5';
		$atributos->{'maxlength'}='10';
		$atributos->{'disabled'}='true';
		$atributos->{'style'}='background-color: #d1d1d1';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		my $content= $campoaux->gethtml();
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','eslora_hasta'.$id_size);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name', 'manga_desde_'.$id_size);
		$campoaux->setproperty('value',int($arreglosize->[$x_params]{'manga_desde'}));
		my $atributos=undef;
		$atributos->{'size'}='5';
		$atributos->{'maxlength'}='10';
		$atributos->{'disabled'}='true';
		$atributos->{'style'}='background-color: #d1d1d1';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		my $content= $campoaux->gethtml();
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','manga_desde'.$id_size);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name', 'manga_hasta_'.$id_size);
		$campoaux->setproperty('value',int($arreglosize->[$x_params]{'manga_hasta'}));
		my $atributos=undef;
		$atributos->{'size'}='5';
		$atributos->{'maxlength'}='10';
		$atributos->{'disabled'}='true';
		$atributos->{'style'}='background-color: #d1d1d1';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		my $content= $campoaux->gethtml();
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','manga_hasta'.$id_size);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name', 'puntal_desde_'.$id_size);
		$campoaux->setproperty('value',int($arreglosize->[$x_params]{'puntal_desde'}));
		my $atributos=undef;
		$atributos->{'size'}='5';
		$atributos->{'maxlength'}='10';
		$atributos->{'disabled'}='true';
		$atributos->{'style'}='background-color: #d1d1d1';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		my $content= $campoaux->gethtml();
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','puntal_desde'.$id_size);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name', 'puntal_hasta_'.$id_size);
		$campoaux->setproperty('value',int($arreglosize->[$x_params]{'puntal_hasta'}));
		my $atributos=undef;
		$atributos->{'size'}='5';
		$atributos->{'maxlength'}='10';
		$atributos->{'disabled'}='true';
		$atributos->{'style'}='background-color: #d1d1d1';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		my $content= $campoaux->gethtml();
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','puntal_hasta'.$id_size);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name', 'calado_desde_'.$id_size);
		$campoaux->setproperty('value',int($arreglosize->[$x_params]{'calado_desde'}));
		my $atributos=undef;
		$atributos->{'size'}='5';
		$atributos->{'maxlength'}='10';
		$atributos->{'disabled'}='true';
		$atributos->{'style'}='background-color: #d1d1d1';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		my $content= $campoaux->gethtml();
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','calado_desde'.$id_size);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name', 'calado_hasta_'.$id_size);
		$campoaux->setproperty('value',int($arreglosize->[$x_params]{'calado_hasta'}));
		my $atributos=undef;
		$atributos->{'size'}='5';
		$atributos->{'maxlength'}='10';
		$atributos->{'disabled'}='true';
		$atributos->{'style'}='background-color: #d1d1d1';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		my $content= $campoaux->gethtml();
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','calado_hasta'.$id_size);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name', 'tonel_desde_'.$id_size);
		$campoaux->setproperty('value',int($arreglosize->[$x_params]{'tonel_desde'}));
		my $atributos=undef;
		$atributos->{'size'}='5';
		$atributos->{'maxlength'}='10';
		$atributos->{'disabled'}='true';
		$atributos->{'style'}='background-color: #d1d1d1';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		my $content= $campoaux->gethtml();
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tonel_desde'.$id_size);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name', 'tonel_hasta_'.$id_size);
		$campoaux->setproperty('value',int($arreglosize->[$x_params]{'tonel_hasta'}));
		my $atributos=undef;
		$atributos->{'size'}='5';
		$atributos->{'maxlength'}='10';
		$atributos->{'disabled'}='true';
		$atributos->{'style'}='background-color: #d1d1d1';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		my $content= $campoaux->gethtml();
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tonel_hasta'.$id_size);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name', 'gross_desde_'.$id_size);
		$campoaux->setproperty('value',int($arreglosize->[$x_params]{'gross_desde'}));
		my $atributos=undef;
		$atributos->{'size'}='5';
		$atributos->{'maxlength'}='10';
		$atributos->{'disabled'}='true';
		$atributos->{'style'}='background-color: #d1d1d1';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		my $content= $campoaux->gethtml();
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','gross_desde'.$id_size);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name', 'gross_hasta_'.$id_size);
		$campoaux->setproperty('value',int($arreglosize->[$x_params]{'gross_hasta'}));
		my $atributos=undef;
		$atributos->{'size'}='5';
		$atributos->{'maxlength'}='10';
		$atributos->{'disabled'}='true';
		$atributos->{'style'}='background-color: #d1d1d1';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		my $content= $campoaux->gethtml();
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','gross_hasta'.$id_size);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name', 'dwt_desde_'.$id_size);
		$campoaux->setproperty('value',int($arreglosize->[$x_params]{'dwt_desde'}));
		my $atributos=undef;
		$atributos->{'size'}='5';
		$atributos->{'maxlength'}='10';
		$atributos->{'disabled'}='true';
		$atributos->{'style'}='background-color: #d1d1d1';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		my $content= $campoaux->gethtml();
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','dwt_desde'.$id_size);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name', 'dwt_hasta_'.$id_size);
		$campoaux->setproperty('value',int($arreglosize->[$x_params]{'dwt_hasta'}));
		my $atributos=undef;
		$atributos->{'size'}='5';
		$atributos->{'maxlength'}='10';
		$atributos->{'disabled'}='true';
		$atributos->{'style'}='background-color: #d1d1d1';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		my $content= $campoaux->gethtml();
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','dwt_hasta'.$id_size);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		$listado_html.="  <td><a href='#' onclick='edit_size(".$id_size.");return false;' id='edit_size' ><img src=\"" . $Seg::Config::botoneditar . "\"alt=\"Editar\"></a></td>\n";
		
		$listado_html .= "</tr>\n";
	 }

   $listado_html .= "<tr>\n";

   $listado_html .= "</table>\n";

   return $listado_html, $validaciones;
}	
	
	
sub updateParamBuques {
	my $object 		= shift;
	my $query_tran	= shift;
	my $id_size		= shift;
	my $forminput	= shift;
	
	my $query = Std::Query->new( $object->{'CONEXION'} );

	#===========================================
	# Grabo la Tabla Detalle Voucher
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE isa_param_buques
		SET 
		eslora_desde = '".$forminput->getfield('eslora_desde_'.$id_size)."'
		,eslora_hasta = '".$forminput->getfield('eslora_hasta_'.$id_size)."'
		,manga_desde 	= '".$forminput->getfield('manga_desde_'.$id_size)."'
		,manga_hasta 	= '".$forminput->getfield('manga_hasta_'.$id_size)."'
		,puntal_desde = '".$forminput->getfield('puntal_desde_'.$id_size)."'
		,puntal_hasta = '".$forminput->getfield('puntal_hasta_'.$id_size)."'
		,calado_desde = '".$forminput->getfield('calado_desde_'.$id_size)."'
		,calado_hasta = '".$forminput->getfield('calado_hasta_'.$id_size)."'
		,tonel_desde 	= '".$forminput->getfield('tonel_desde_'.$id_size)."'
		,tonel_hasta 	= '".$forminput->getfield('tonel_hasta_'.$id_size)."'
		,gross_desde 	= '".$forminput->getfield('gross_desde_'.$id_size)."'
		,gross_hasta 	= '".$forminput->getfield('gross_hasta_'.$id_size)."'
		WHERE id_size = '".$id_size."' ";
		
	$Std::Config::debugging_digikol->ShowOnDebug(' graboDetalleVoucher  -> ' .	$txtconsulta . ' <br>');
	my $txt_errores = $query_tran->ejecutatran($txtconsulta);

	return $txt_errores;

}
 
1;
