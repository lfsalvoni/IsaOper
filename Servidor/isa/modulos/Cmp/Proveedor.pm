 #!/usr/bin/perl
##############################################################################
# Nombre Clase: 	Proveedor
# Ubicación:		Cmp
# Descripción: 		Administra Proveedores
#
# Version:				1.00
# Fecha de Release:		10/06/2012
# Autor:				Martha Quinteros
##############################################################################
package Cmp::Proveedor;
use strict;
use Std::Solapas;
use Cnt::Config;
use Std::Config;
use Std::Fecha;


sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $empresa			= shift;
	my $cod_provee 		= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $empresa ne "" and $cod_provee ne "" ) {
		$object->getInfoProveedor($empresa, $cod_provee);
		
	}
	else {
		$object->inicializoProveedor();
	}

	return $object;
}

sub getInfoProveedor {
	my $object       = shift;
	my $id_empresa	 = shift;
	my $cod_provee	 = shift;

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	$query_stmt = "SELECT  ";
	$query_stmt .= "    cod_provee, ";
	$query_stmt .= "    nom_provee, ";
	$query_stmt .= "    CUIT ";
	$query_stmt .= " FROM isa_proveedoresNoTango ";
	$query_stmt .= " WHERE cod_provee = '" . $cod_provee . "' ";
	my $query_rec = $query->queryrecord($query_stmt);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	#$object->setProperty( 'id_empresa',   	$id_empresa );
	$object->setProperty( 'cod_provee', 	$query_rec->{'cod_provee'} );
	$object->setProperty( 'nom_provee', 	$query_rec->{'nom_provee'} );
	$object->setProperty( 'CUIT', 			$query_rec->{'CUIT'} );
	
	return 1;
}

sub existeContainer {

	my $object 	= shift;
	
	my $queryst="";
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $result = "";
	my $existe_rec;

	
	if ( $object->getProperty('id_container') ne ""  ){
		$queryst.="SELECT 'Y' existe ";
		$queryst.=" FROM ";
		$queryst.="  cnt_containers ";
		$queryst.=" WHERE id_container	 = '" . $object->getProperty('id_container') . "' ";
		$existe_rec 			= $query->queryrecord($queryst);
		
		if ( !$existe_rec->{'existe'})
		{
			return 'N';
		}	
	}else{
		return  'N';
	}
	
	return $existe_rec->{'existe'} ;

}

sub graboProveedor {
	my $object = shift;

	
	#=======================================
	# Grabo Container
	#=======================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_proveedoresNoTango ( ";
	$txtconsulta .= "   cod_provee, ";
	$txtconsulta .= "   nom_provee, ";
	$txtconsulta .= "   n_CUIT ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "   '" . $object->getProperty('cod_provee') . "' ,";
	$txtconsulta .= "   '" . $object->getProperty('nom_provee')	. "' ,";
	$txtconsulta .= "   '" . $object->getProperty('CUIT') 		. "' ";
	$txtconsulta .= " ) ";

	$Std::Config::debugging_digikol->ShowOnDebug('Inserto contenedor : ' . $txtconsulta . " --- "  . '<br>');
	return $query->ejecutatran($txtconsulta);

	#=======================================
	# Grabo el nuevo Mov del Container
	#=======================================
	#$object->GraboMovContainer('NEW');
}

sub update {
	my $object = shift;

	
	#=======================================
	# Modifico proveedor.
	#=======================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE isa_proveedoresNoTango  ";
	$txtconsulta .= " SET nom_provee	=   " . $object->getProperty('nom_provee') 		. " , ";
	$txtconsulta .= "   nCUIT			= '" . $object->getProperty('CUIT') 		. "' ";
	$txtconsulta .= "WHERE  ";
	$txtconsulta .= "   cod_provee = '" . $object->getProperty('cod_provee') 	. "' ";
	$Std::Config::debugging_digikol->ShowOnDebug('Update : ' . $txtconsulta . " --- "  . '<br>');
	return $query->ejecutatran($txtconsulta);
	
}




sub inicializoProveedor {
	my $object = shift;

	$object->setProperty( 'id_empresa',     '1' );
	$object->setProperty( 'cod_provee',     '' );
	$object->setProperty( 'nom_provee', 	'' );
	$object->setProperty( 'CUIT',  			'' );
	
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
	my $object 		= shift;
	my $tipo 		= shift;
	my $es_popup	= shift;
	my $arreglomov	= shift;

	my $txt_botonera="";

	### Seteo imagen para el boton Editar cotización
	my $tagimgedit 	= Std::HTMLObject->new();
	$tagimgedit->setproperty('tipo','img');
	$tagimgedit->setproperty('name','img_edit');
	$tagimgedit->setproperty('alt','Editar Contenedor');

	### Seteo imagen para el boton Editar Inhabilitado
	my $tagimgeditinhab 	= Std::HTMLObject->new();
	$tagimgeditinhab->setproperty('tipo','img');
	$tagimgeditinhab->setproperty('name','img_edit');
	$tagimgeditinhab->setproperty('alt','No se puede editar el contenedor');

	### Seteo imagen para el boton Ver o Consultar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_view');
	if ($tipo eq "GRANDE")
		{$tagimgview->setproperty('alt','Consulta de Contenedores');}
	else
		{$tagimgview->setproperty('alt','Ver contenedor');}

	### Seteo imagen para el boton Eliminar
	my $tagimgdelete	= Std::HTMLObject->new();
	$tagimgdelete->setproperty('tipo','img');
	$tagimgdelete->setproperty('name','img_delete');
	$tagimgdelete->setproperty('alt','Eliminar contenedor');

	### Seteo imagen para el boton Eliminar Inhabilitado
	my $tagimgdeleteinhab	= Std::HTMLObject->new();
	$tagimgdeleteinhab->setproperty('tipo','img');
	$tagimgdeleteinhab->setproperty('name','img_delete');
	$tagimgdeleteinhab->setproperty('alt','No se puede eliminar El contenedor');

	### Seteo imagen para el boton Agregar Movimiento
	my $tagimgsubmitir	= Std::HTMLObject->new();
	$tagimgsubmitir->setproperty('tipo','img');
	$tagimgsubmitir->setproperty('name','img_addmovcontainer');
	$tagimgsubmitir->setproperty('alt','Agregar Movimiento');

	### Seteo imagen para el boton  Agregar movimiento Inhabilitado
	my $tagimgsubmitirinhab	= Std::HTMLObject->new();
	$tagimgsubmitirinhab->setproperty('tipo','img');
	$tagimgsubmitirinhab->setproperty('name','img_addmovcontainerinahb');
	$tagimgsubmitirinhab->setproperty('alt','No se puede agregar Movimiento');

	### Seteo imagen para el boton Listar Movimientos
	my $tagimgnominar	= Std::HTMLObject->new();
	$tagimgnominar->setproperty('tipo','img');
	$tagimgnominar->setproperty('name','img_lismovcontainer');
	$tagimgnominar->setproperty('alt','Listar Movimientos del contenedor');

	### Seteo imagen para el boton listar Movimientos Inhabilitado
	my $tagimgnominarinhab	= Std::HTMLObject->new();
	$tagimgnominarinhab->setproperty('tipo','img');
	$tagimgnominarinhab->setproperty('name','img_lismovcontainerinhab');
	$tagimgnominarinhab->setproperty('alt','No se puede listar movimientos de este contenedor');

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
			$tagimgnominar->setproperty('src',$Std::Theme::botonnominargde);
			$tagimgnominarinhab->setproperty('src',$Std::Theme::botonnominargdeinhab);
			$tagimgsubmitir->setproperty('src',$Std::Theme::botonsubmitirgde);
			$tagimgsubmitirinhab->setproperty('src',$Std::Theme::botonsubmitirgdeinhab);
			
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
			$tagimgnominar->setproperty('src',$Std::Theme::botonnominar);
			$tagimgnominarinhab->setproperty('src',$Std::Theme::botonnominarinhab);
			$tagimgsubmitir->setproperty('src',$Std::Theme::botonsubmitir);
			$tagimgsubmitirinhab->setproperty('src',$Std::Theme::botonsubmitirinhab);
			
		}

	$tagimgedit->setproperty('atributos',$atributos);
	$tagimgeditinhab->setproperty('atributos',$atributos);
	$tagimgview->setproperty('atributos',$atributos);
	$tagimgdelete->setproperty('atributos',$atributos);
	$tagimgdeleteinhab->setproperty('atributos',$atributos);
	$tagimgnominar->setproperty('atributos',$atributos);
	$tagimgnominarinhab->setproperty('atributos',$atributos);
	$tagimgsubmitir->setproperty('atributos',$atributos);
	$tagimgsubmitirinhab->setproperty('atributos',$atributos);
	
	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	# Armo celda de Visualizacion
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	if ($tipo eq "GRANDE")
		{$linktag->setproperty('href', $Cnt::Config::cgiliscontenedores);}
	else
		{$linktag->setproperty('href', $Cnt::Config::cgiabmcontenedores . "?action=view&id=" . $object->getProperty('id_container'));}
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

	
	# Armo celda de Nominación (Solo si ya fue proformada.)
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linklismov');
	$linktag->setproperty('href', $Cnt::Config::cgilismovimientos . "?action=listar&id_cont=" . $object->getProperty('id_container'));
	$linktag->setproperty('content',$tagimgnominar->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','listarMovs');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content',$linktag->gethtml());
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	# Armo celda de Agregar movimientos al contenedor
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkaddmov');
	$linktag->setproperty('href', $Ope::Config::cgiabmcontainers . "?action=addmov&id=" . $object->getProperty('id_container'));
	$linktag->setproperty('content',$tagimgsubmitir->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','AgregarMovimiento');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	
	# Armo celda de Edición (Solo si está en etapa de Cotización) y es la botonera grande
	if ($tipo eq "GRANDE")
		{
			my $linktag = Std::HTMLObject->new();
			$linktag->setproperty('tipo', 'link');
			$linktag->setproperty('name', 'linkeditar');
			$linktag->setproperty('href', $Cnt::Config::cgiabmcontainers . "?action=edit&id=" . $object->getProperty('id_container'));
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
	}
	$Std::Config::debugging_digikol->ShowOnDebug('tipoMov Botonera : ' . $arreglomov->[0]{'tipo_mov'} . " --- "  . '<br>');
	if($es_popup eq 'popup') {
		if ( $arreglomov->[0]{'tipo_mov'} eq 'DAM_PEDAUT'){
			$txt_botonera.="  <td><a href=\"javascript:SeleccionoDelHelpMovimientos('" . 
						$object->getProperty('id_container') . "','" . 
						$object->getProperty('desc_estado')  . "','" . 
						$arreglomov->[0]{'id_depot'} . "','" . 
						$arreglomov->[0]{'value_real'}  . "','" . 
						$arreglomov->[0]{'value_usd'}  . "','" . 
						$arreglomov->[0]{'remarks'}  . "');\"><img src=\"" 
						. $Seg::Config::botondevolver . "\" height=\"25\" border=\"0\" alt=\"Seleccionar y Volver\"></a></td>\n";
		}else{				
			$txt_botonera.="  <td><a href=\"javascript:SeleccionoDelHelp('" . $object->getProperty('id_container') . "','" . $object->getProperty('desc_estado') . "');\"><img src=\"" 
						. $Seg::Config::botondevolver . "\" height=\"25\" border=\"0\" alt=\"Seleccionar y Volver\"></a></td>\n";				
		}				
	 }
		
	# Armo celda de Eliminación (VERIFICAR QUE SOLO SE PUEDA BORRAR SI NO TIENE MOVIMIENTOS )
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkdelete');
	$linktag->setproperty('href', "javascript:elimina('eliminar Contenedor','" . $Cnt::Config::cgiabmcontainers . "?action=delete&id=" . $object->getProperty('id_container') . "');");
	$linktag->setproperty('content',$tagimgdelete->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','delete');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();

	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}






1;
