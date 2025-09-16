#!/usr/bin/perl 
##############################################################################
# Nombre Clase: 	Certificado
# Ubicación:		Ope
# Descripción: 		Administra Certificados
#
# Version:			1.00
# Fecha de Release:	30/07/2019
# Autor:			Alvaro Lazaro
##############################################################################
package Ope::Certificado;
use strict;
use Std::Numero;
use Ope::Config;

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_buque		= shift;
	my $id_certificado 	= shift;

	my $object = {};
	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ($id_buque ne "" ) {
		$object->getDatosCertificado($id_buque, $id_certificado);
	}
	else {
		$object->inicializoCertificado();
	}

	return $object;
}

sub getDatosCertificado {
	my $object      	= shift;
	my $id_buque		= shift;
	my $id_certificado 	= shift;
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $queryst="";
	$queryst.=" SELECT * ";
	$queryst.=" FROM isa_buques_certificados ";
	$queryst.=" WHERE id_buque = '" . $id_buque . "' ";
	$queryst.=" AND id_certificado = '" . $id_certificado . "' ";	


	$Std::Config::debugging_digikol->ShowOnDebug('Query Certificado : ' 
						. $queryst . " --- "  . '<br>');

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_certificado',				$query_rec->{'id_certificado'} );
	$object->setProperty('id_buque',					$query_rec->{'id_buque'} );
	$object->setProperty('id_tipo_certificado', 		$query_rec->{'id_tipo_certificado'} );
	$object->setProperty('archivo',   					$query_rec->{'archivo'} );
	$object->setProperty('observacion', 				$query_rec->{'observacion'} );
	$object->setProperty('fecha', 						$query_rec->{'fecha'} );
	$object->setProperty('usuario',		 				$query_rec->{'usuario'} );

	return 1;
}

sub inicializoCertificado{
	my $object = shift;

	$object->setProperty('id_certificado',			'' );
	$object->setProperty('id_buque',			'' );
	$object->setProperty('id_tipo_certificado', 	  	'' );
	$object->setProperty('archivo', 	  	'' );
	$object->setProperty('observacion', 		'' );
	$object->setProperty('fecha', 			  	'' );
	$object->setProperty('usuario',		 	'' );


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

sub graboCertificado {
	my $object        = shift;
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	
	#===========================================
	# Grabo el certificado
	#===========================================

	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_buques_certificados ( ";
	$txtconsulta .= "  id_buque,  ";
	$txtconsulta .= "  id_tipo_certificado,  ";
	$txtconsulta .= "  archivo,  ";
	$txtconsulta .= "  observacion,  ";
	$txtconsulta .= "  fecha,  ";
	$txtconsulta .= "  usuario  ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= " '" . $object->getProperty('id_buque') . "', ";
	$txtconsulta .= " '" . $object->getProperty('id_tipo_certificado')  . "', ";
	$txtconsulta .= " '" . $object->getProperty('archivo')  . "', ";
	$txtconsulta .= " '" . $object->getProperty('observacion')  . "', ";
	$txtconsulta .= "   " 	. 'getdate()'					 	. " , ";
	$txtconsulta .= " '" . $object->getProperty('usuario')  . "' ";
	$txtconsulta .= " ) ";

	my $txt_errores = $query->ejecuta($txtconsulta);

	$Std::Config::debugging_digikol->ShowOnDebug('Insert Certificado : (' . $txtconsulta . ") --- "  . '<br>');
	return $txt_errores;
}

sub borroCertificado{ 
	my $object		= shift; 
	my $query 		= Std::Query->new($object->{'CONEXION'});
	my $id_buque		= shift;
	my $id_certificado 	= shift; 
	
	#===========================================	 
	# Borro tabla  
	#===========================================	 
	my $query_stmt   = ""; 
	$query_stmt   .= "DELETE FROM isa_buques_certificados  "; 
	$query_stmt   .= "  WHERE id_buque = '" . $id_buque . "' ";
	$query_stmt   .= "  AND id_certificado = '" . $id_certificado . "' " ;  

	my $txt_errores = $query->ejecuta($query_stmt); 

	return $txt_errores; 
}
sub getTablaCertificados(){

	my $object = shift;
	my $action = shift;
	my $tipo   = shift;
	my $id_buque = shift;

	#===========================================
	# Recorro la tabla de certificados
	#===========================================

	my $queryst="";
	$queryst ="SELECT * ";
	$queryst.="FROM isa_buques_certificados ";
	$queryst.=" WHERE id_buque 		= '" .  $id_buque . "' ";
	$Std::Config::debugging_digikol->ShowOnDebug('query certificados:' . $queryst  . ' <br>');

	my $querycertificados		= Std::Query->new($object->{'CONEXION'});
	
	$querycertificados->querymultiple($queryst);
	my $arreglocertificados		= $querycertificados->getfilas();
	my $cantcertificados   		= $querycertificados->getcantfilas();
	$Std::Config::debugging_digikol->ShowOnDebug('Recorro registros:' . $queryst  . ' <br>');	

    my $listado_html	="";
    my $validaciones	="";	

	$listado_html .= "<table border=\"1\" cellpadding=\"2\" cellspacing=\"2\" width=\"95%\">\n";
	$listado_html .= "<tr>\n";

	#==== Header de la Columna del tipo del certificado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_certificado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Certificado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna observacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_observacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Observacion');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna fecha
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna usuario
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_usuario');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Usuario');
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
		
	my $arreglo_listado;

	if ($cantcertificados > 0){
	for (my $x_certificados=0; $x_certificados<$cantcertificados; $x_certificados++)
	{

		my $certificado_aux = Ope::Certificado->new( $object->{'CONEXION'}, 
						$arreglocertificados->[$x_certificados]{'id_buque'},
						$arreglocertificados->[$x_certificados]{'id_certificado'});


		my $tipo_certificado = $arreglocertificados->[$x_certificados]{'id_tipo_certificado'};
		my $query_stmt  = "";
		my $query      = Std::Query->new( $object->{'CONEXION'} );
		$query_stmt   = "  SELECT descripcion"; 
		$query_stmt   .= " FROM  isa_tipo_certificados ";
		$query_stmt   .= " WHERE  id_tipo_certificado = " . $tipo_certificado ;
		my $certificado_rec = $query->queryrecord($query_stmt);
		my $certificado_name = $certificado_rec->{'descripcion'};
				
		my $fecha = $arreglocertificados->[$x_certificados]{'fecha'};
		$listado_html .= "<tr>\n";
						
		#==== Detalle de la Columna Certificado
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','id_tipo_certificado_' . $x_certificados);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content', $certificado_name);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna observacion
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','observacion' . $x_certificados);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglocertificados->[$x_certificados]{'observacion'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna fecha
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fecha' . $x_certificados);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content', substr($fecha,0,19));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la Columna usuario
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','usuario' . $x_certificados);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$arreglocertificados->[$x_certificados]{'usuario'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Detalle de la columna acciones
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_certificados);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content', $certificado_aux->getBotoneraCertificados());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		$listado_html .= "</tr>\n";	

	}
	}else {
		$listado_html .= "<tr>\n";
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','no_registros');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content', 'El buque no posee certificados.');
		my $atributos=undef;
		$atributos->{'colspan'}='5';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		$listado_html .= "</tr>\n";	

	}		
		$listado_html .= "</table>\n";	


	return $listado_html;	
	
}

sub armoboton {
	my $object = shift;
	my $txtdelboton = shift;
	my $accionespecial = shift;
	my $id_buque = shift;

	my $botoncompleto;
	$botoncompleto="<input type=\"button\" onclick=\"window.location.href='$Ope::Config::cgibuques?action=view&id_buque=$id_buque'\" name=\"boton\" value=\"Ver Buque\" class=\"botonform\">";

	#. $Ope::Config::cgibuques . '?action=view&id_buque=' . $id_buque .

	return $botoncompleto;
}



sub getBotoneraCertificados() {
	my $object 			= shift;
	my $permisos		= shift;
	my $botoneraparam 	= shift;
	my $tipo 			= shift;

	my $txt_botonera="";


	### Seteo imagen para el boton Ver o Consultar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_view');
	$tagimgview->setproperty('alt','Ver Imagen');

	### Seteo imagen para el boton Eliminar
	my $tagimgdelete	= Std::HTMLObject->new();
	$tagimgdelete->setproperty('tipo','img');
	$tagimgdelete->setproperty('name','img_delete');
	$tagimgdelete->setproperty('alt','Eliminar buque');

	my $atributos=undef;
	if ($tipo eq "GRANDE")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';
			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminar);
			$tagimgview->setproperty('src',$Std::Theme::botonconsultargde);
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';
			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminar);
			$tagimgview->setproperty('src',		$Std::Theme::botonfacturaasociadaOC);
		}

	$tagimgview->setproperty('atributos',$atributos);

	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	# Armo celda de Visualizacion
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	$linktag->setproperty( 'href',  $Ope::Config::dirarchivoscertificados  . $object->getProperty('archivo')   );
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

	# Armo celda de Delete
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkdelete');
	$linktag->setproperty('href', $Ope::Config::cgicargarcertificados . "?action=delete&id_buque=" . $object->getProperty('id_buque') . "&id_certificado=" . $object->getProperty('id_certificado') );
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




1;
